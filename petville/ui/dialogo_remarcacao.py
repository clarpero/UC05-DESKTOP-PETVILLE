"""Remarcação (RF04, RF09): novo dia, tosador e horário para os pets marcados de um tutor.

Abre pelo "Remarcar" do cartão "A confirmar hoje" (os pets marcados) ou pelo menu do
bloco da agenda (um agendamento). Os horários antigos contam como livres, e os
horários já escolhidos para os outros pets entram como ocupados. Na hora de gravar,
servicos.remarcar confere tudo de novo e grava tudo junto: se um não der, nenhum muda.
"""

from datetime import datetime, time

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QGridLayout,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from petville import config, formatacao, servicos
from petville.erros import ErroRegra, ErroValidacao
from petville.ui.componentes import (
    CampoRotulado,
    JanelaFormulario,
    SeletorDia,
    SeletorOpcoes,
    limpar_layout,
    marcar_erro,
    mostrar_erro,
    rotulo,
)

COLUNAS_HORARIOS = 8
ALTURA_LISTA = 300  # cabe em telas de 768 px de altura; com mais pets, a lista rola


class LinhaRemarcacao(QFrame):
    """Um agendamento: tosador e horário novo."""

    mudou = Signal(object, bool)  # esta linha; True se mudou o tosador, False se mudou só o horário

    def __init__(self, ag, tosadores):
        super().__init__()
        self.setProperty("caixa", True)
        self.ag = ag
        self.minuto = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(8)
        layout.addWidget(rotulo(f"{ag['pet']} · {ag['servico']} ({ag['duracao_minutos']} min)", "forte"))
        layout.addWidget(rotulo(f"Marcado para {formatacao.dia_mes(ag['data_hora_inicio'])} às "
                                f"{formatacao.hora(ag['data_hora_inicio'])} com "
                                f"{formatacao.primeiro_nome(ag['profissional'])}", "ajuda"))
        ids = [t["id_funcionario"] for t in tosadores]
        atual = ag["id_profissional"] if ag["id_profissional"] in ids else None
        self.tosador = SeletorOpcoes([(t["id_funcionario"], formatacao.primeiro_nome(t["nome"])) for t in tosadores],
                                     atual)
        self.nomes = {t["id_funcionario"]: t["nome"] for t in tosadores}
        for t in tosadores:
            self.tosador.botoes[t["id_funcionario"]].setToolTip(t["nome"])
        self.tosador.mudou.connect(self._ao_mudar_tosador)
        layout.addWidget(self.tosador)

        self.grade_horarios = QWidget()
        self.grade = QGridLayout(self.grade_horarios)
        self.grade.setContentsMargins(0, 0, 0, 0)
        self.grade.setSpacing(6)
        for coluna in range(COLUNAS_HORARIOS):
            self.grade.setColumnStretch(coluna, 1)
        self.grupo = QButtonGroup(self)
        layout.addWidget(self.grade_horarios)
        self.aviso = rotulo("", "ajuda", quebra=True)
        layout.addWidget(self.aviso)

    def mostrar(self, livres):
        """Refaz os botões de horário. Mantém o escolhido, se ele continuar livre."""
        limpar_layout(self.grade)
        for b in self.grupo.buttons():
            self.grupo.removeButton(b)
        if self.minuto not in livres:
            self.minuto = None
        if not livres:
            self.aviso.setText(f"Nenhum horário livre para {self.nomes[self.tosador.valor()]} neste dia. "
                               "Tente outro tosador ou outro dia.")
            return
        self.aviso.setText(formatacao.plural(len(livres), "horário livre", "horários livres"))
        duracao = self.ag["duracao_minutos"]
        for i, minuto in enumerate(livres):
            b = QPushButton(formatacao.minutos(minuto))
            b.setProperty("opcao", True)
            b.setCheckable(True)
            b.setMinimumHeight(40)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setToolTip(f"Das {formatacao.minutos(minuto)} às {formatacao.minutos(minuto + duracao)}")
            b.setChecked(minuto == self.minuto)
            b.clicked.connect(lambda _=False, m=minuto: self._escolher(m))
            self.grupo.addButton(b, minuto)
            self.grade.addWidget(b, i // COLUNAS_HORARIOS, i % COLUNAS_HORARIOS)

    def sem_tosador(self):
        self.minuto = None
        limpar_layout(self.grade)
        self.aviso.setText("Escolha o tosador para ver os horários livres.")

    def _ao_mudar_tosador(self, _id):
        marcar_erro(self.tosador, False)
        self.mudou.emit(self, True)

    def _escolher(self, minuto):
        self.minuto = minuto
        marcar_erro(self.grade_horarios, False)
        self.mudou.emit(self, False)

    def intervalo(self):
        """O horário novo escolhido, em minutos (início, fim), ou None."""
        if self.minuto is None:
            return None
        return self.minuto, self.minuto + self.ag["duracao_minutos"]


class DialogoRemarcacao(JanelaFormulario):
    def __init__(self, conn, funcionario, itens, pai=None):
        super().__init__("Remarcar", 760, pai)
        self.conn = conn
        self.funcionario = funcionario
        self.itens = list(itens)
        self.ids_antigos = [item["id_agendamento"] for item in self.itens]
        self.ids_novos = []
        hoje = config.agora().date()
        self.dia = max(self.itens[0]["data_hora_inicio"].date(), hoje)

        lp = self.layout_principal
        quantos = formatacao.plural(len(self.itens), "agendamento", "agendamentos")
        lp.addWidget(rotulo(f"Remarcar {quantos} de {self.itens[0]['tutor']}", "titulo2"))
        lp.addWidget(rotulo("Os horários antigos ficam livres. Tudo é gravado junto: se um horário não der, "
                            "nenhum muda.", "ajuda", quebra=True))

        self.seletor_dia = SeletorDia(self.dia, hoje)
        self.seletor_dia.mudou.connect(self._ao_mudar_dia)
        lp.addWidget(CampoRotulado("Novo dia *", self.seletor_dia))

        tosadores = servicos.tosadores_ativos(conn)
        lista = QWidget()
        lista_layout = QVBoxLayout(lista)
        lista_layout.setContentsMargins(0, 0, 8, 0)
        lista_layout.setSpacing(10)
        self.linhas = []
        for item in self.itens:
            linha = LinhaRemarcacao(item, tosadores)
            linha.mudou.connect(self._ao_mudar_linha)
            lista_layout.addWidget(linha)
            self.linhas.append(linha)
        lista_layout.addStretch()
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        area.setFrameShape(QFrame.Shape.NoFrame)
        area.setWidget(lista)
        area.setFixedHeight(ALTURA_LISTA)
        lp.addWidget(area)

        self.motivo = QLineEdit()
        self.motivo.setPlaceholderText("Ex.: pedido do tutor (fica no histórico do cliente)")
        self.motivo.setMaxLength(255)
        lp.addWidget(CampoRotulado("Motivo (opcional)", self.motivo))
        self.fechar_formulario("Remarcar")
        self._atualizar()

    # ------------------------------------------------------------ horários

    def _ao_mudar_dia(self, dia):
        self.dia = dia
        self._atualizar()

    def _ao_mudar_linha(self, origem, mudou_tosador):
        """Mudou o tosador de uma linha: refaz todas. Mudou só o horário: refaz as outras."""
        self.erro.hide()
        self._atualizar(None if mudou_tosador else origem)

    def _atualizar(self, origem=None):
        agora = config.agora()
        for linha in self.linhas:
            if linha is origem:
                continue
            id_tosador = linha.tosador.valor()
            if id_tosador is None:
                linha.sem_tosador()
                continue
            extras = [outra.intervalo() for outra in self.linhas
                      if outra is not linha and outra.intervalo()
                      and (outra.tosador.valor() == id_tosador or outra.ag["id_pet"] == linha.ag["id_pet"])]
            try:
                livres = servicos.horarios_para_agendar(self.conn, self.dia, id_tosador, linha.ag["duracao_minutos"],
                                                        agora, linha.ag["id_pet"], ignorar=self.ids_antigos,
                                                        extras=extras)
            except Exception as erro:
                mostrar_erro(self, erro)
                return
            linha.mostrar(livres)
        if self.isVisible():
            self.ajustar_altura()

    # ------------------------------------------------------------ gravar

    def salvar(self):
        trocas = []
        for linha in self.linhas:
            if linha.tosador.valor() is None:
                self.mostrar_validacao(f"Escolha o tosador de {linha.ag['pet']}.", linha.tosador)
                return
            if linha.minuto is None:
                self.mostrar_validacao(f"Escolha o horário novo de {linha.ag['pet']}.", linha.grade_horarios)
                return
            trocas.append({"id_agendamento": linha.ag["id_agendamento"], "id_profissional": linha.tosador.valor(),
                           "inicio": datetime.combine(self.dia, time(linha.minuto // 60, linha.minuto % 60))})
        try:
            self.ids_novos = servicos.remarcar(self.conn, trocas, self.funcionario, config.agora(),
                                               self.motivo.text())
        except ErroValidacao as erro:
            self.mostrar_validacao(erro, None)
            return
        except ErroRegra as erro:  # outro atendente mexeu nesses horários enquanto a janela estava aberta
            self._atualizar()
            self.mostrar_validacao(erro, None)
            return
        except Exception as erro:
            mostrar_erro(self, erro)
            return
        self.accept()
