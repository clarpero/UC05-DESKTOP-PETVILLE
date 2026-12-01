"""Novo agendamento (RF03, RF07, RN02, RN03): cliente, pet, serviço, tosador, dia e horário livre.

Os horários que aparecem já são só os livres: o tosador não tem outro atendimento
cruzando, o pet também não, e o serviço termina até o fechamento. Mesmo assim, o
servicos.agendar confere tudo de novo na hora de gravar, porque outro atendente pode
ter pegado o horário enquanto esta janela estava aberta.
"""

from datetime import datetime, time, timedelta

from PySide6.QtCore import QLocale, QSize, Qt, QTimer
from PySide6.QtWidgets import (
    QAbstractItemView,
    QButtonGroup,
    QGridLayout,
    QHBoxLayout,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from petville import config, formatacao, servicos
from petville.erros import ErroRegra, ErroValidacao
from petville.ui.componentes import (
    CampoRotulado,
    JanelaFormulario,
    LinhaCliente,
    SeletorOpcoes,
    botao_icone,
    icone,
    limpar_layout,
    marcar_erro,
    mostrar_erro,
    rotulo,
)

_LOCAL = QLocale(QLocale.Language.Portuguese, QLocale.Country.Brazil)
COLUNAS_HORARIOS = 5
ALTURA_LINHA_CLIENTE = 58


class DialogoAgendamento(JanelaFormulario):
    """Abre vazio (+ Novo agendamento), com o cliente (ficha) ou com o tosador e o horário (encaixe)."""

    def __init__(self, conn, funcionario, pai=None, cliente=None, id_profissional=None, dia=None, minuto=None):
        super().__init__("Novo agendamento", 820, pai)
        self.conn = conn
        self.funcionario = funcionario
        self.id_agendamento = None
        self.cliente = cliente
        self.pet = None  # SeletorOpcoes dos pets do cliente escolhido
        self.linhas_clientes = []
        hoje = config.agora().date()
        self.hoje = hoje
        self.dia = max(dia or hoje, hoje)
        self.minuto_escolhido = minuto  # o horário pedido (encaixe) ou clicado

        lp = self.layout_principal
        lp.addWidget(rotulo("Campos com * são obrigatórios. Cada agendamento é de um pet só: para dois pets do "
                            "mesmo tutor, faça dois agendamentos (RN02).", "ajuda", quebra=True))
        colunas = QHBoxLayout()
        colunas.setSpacing(24)
        colunas.addLayout(self._coluna_cliente(), 1)
        colunas.addLayout(self._coluna_horario(), 1)
        lp.addLayout(colunas)

        self.observacao = QLineEdit()
        self.observacao.setPlaceholderText("Ex.: pet tem medo do secador")
        self.observacao.setMaxLength(255)
        lp.addWidget(CampoRotulado("Observação (opcional)", self.observacao))
        self.fechar_formulario("Agendar")

        if id_profissional is not None and id_profissional in self.tosador.botoes:
            self.tosador.marcar(id_profissional)
        if cliente:
            self._mostrar_pets()
        else:
            self._buscar()
        self._mostrar_dia()

    # ------------------------------------------------------------ montagem

    def _coluna_cliente(self):
        v = QVBoxLayout()
        v.setSpacing(14)
        if self.cliente:
            texto = f"{self.cliente['nome']} · {formatacao.telefone(self.cliente['telefone'])}"
            self.campo_cliente = rotulo(texto, "forte")
            v.addWidget(CampoRotulado("Cliente", self.campo_cliente))
        else:
            caixa = QWidget()
            caixa_layout = QVBoxLayout(caixa)
            caixa_layout.setContentsMargins(0, 0, 0, 0)
            caixa_layout.setSpacing(6)
            self.busca = QLineEdit()
            self.busca.setPlaceholderText("Buscar por tutor, telefone ou pet")
            self.busca.addAction(icone("busca"), QLineEdit.ActionPosition.LeadingPosition)
            self.busca.setClearButtonEnabled(True)
            self._espera = QTimer(self)
            self._espera.setSingleShot(True)
            self._espera.setInterval(300)
            self._espera.timeout.connect(self._buscar)
            self.busca.textEdited.connect(lambda _t: self._espera.start())
            self.lista = QListWidget()
            self.lista.setSpacing(2)
            self.lista.setFixedHeight(2 * ALTURA_LINHA_CLIENTE + 16)
            self.lista.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
            self.lista.currentRowChanged.connect(self._escolher_cliente)
            caixa_layout.addWidget(self.busca)
            caixa_layout.addWidget(self.lista)
            self.campo_cliente = self.busca
            v.addWidget(CampoRotulado("Cliente *", caixa))

        self.caixa_pet = QVBoxLayout()
        self.caixa_pet.setContentsMargins(0, 0, 0, 0)
        pets = QWidget()
        pets.setLayout(self.caixa_pet)
        self.campo_pet = CampoRotulado("Pet *", pets)
        v.addWidget(self.campo_pet)

        servicos_db = servicos.listar_servicos(self.conn)
        self.duracoes = {s["id_servico"]: s["duracao_minutos"] for s in servicos_db}
        self.servico = SeletorOpcoes([(s["id_servico"], s["nome"]) for s in servicos_db])
        self.servico.mudou.connect(self._ao_mudar)
        duracoes = " · ".join(f"{s['nome']}: {s['duracao_minutos']} min" for s in servicos_db)
        v.addWidget(CampoRotulado("Serviço *", self.servico, duracoes))
        v.addStretch()
        return v

    def _coluna_horario(self):
        v = QVBoxLayout()
        v.setSpacing(14)
        tosadores = servicos.tosadores_ativos(self.conn)
        self.tosador = SeletorOpcoes([(t["id_funcionario"], formatacao.primeiro_nome(t["nome"])) for t in tosadores])
        for t in tosadores:
            self.tosador.botoes[t["id_funcionario"]].setToolTip(t["nome"])
        self.tosador.mudou.connect(self._ao_mudar)
        v.addWidget(CampoRotulado("Tosador *", self.tosador, "Banho e tosa são feitos pela mesma equipe."))

        dia = QHBoxLayout()
        dia.setSpacing(8)
        self.bt_dia_anterior = botao_icone("seta_esquerda", "Dia anterior")
        self.bt_dia_anterior.clicked.connect(lambda: self._mudar_dia(-1))
        proximo = botao_icone("seta_direita", "Próximo dia")
        proximo.clicked.connect(lambda: self._mudar_dia(1))
        self.lbl_dia = rotulo("", "forte")
        dia.addWidget(self.bt_dia_anterior)
        dia.addWidget(self.lbl_dia, 1, Qt.AlignmentFlag.AlignCenter)
        dia.addWidget(proximo)
        caixa_dia = QWidget()
        caixa_dia.setLayout(dia)
        dia.setContentsMargins(0, 0, 0, 0)
        v.addWidget(CampoRotulado("Dia *", caixa_dia))

        self.grade_horarios = QWidget()
        self.grade = QGridLayout(self.grade_horarios)
        self.grade.setContentsMargins(0, 0, 0, 0)
        self.grade.setSpacing(6)
        for coluna in range(COLUNAS_HORARIOS):  # colunas iguais, mesmo com poucos horários
            self.grade.setColumnStretch(coluna, 1)
        self.grupo_horarios = QButtonGroup(self)
        self.grupo_horarios.setExclusive(True)
        self.campo_horario = CampoRotulado("Horário livre *", self.grade_horarios, " ")
        v.addWidget(self.campo_horario)
        v.addStretch()
        return v

    # ------------------------------------------------------------ cliente e pet

    def buscar(self, texto):
        """Busca o cliente pelo texto, como se a pessoa tivesse digitado (usado nos prints e nos testes)."""
        self.busca.setText(texto)
        self._buscar()

    def _buscar(self):
        self._espera.stop()
        try:
            self.linhas_clientes = servicos.buscar_clientes(self.conn, self.busca.text())
        except Exception as erro:
            mostrar_erro(self, erro)
            return
        self.lista.blockSignals(True)
        self.lista.clear()
        for linha in self.linhas_clientes:
            item = QListWidgetItem()
            widget = LinhaCliente(linha)
            item.setSizeHint(QSize(widget.sizeHint().width(), ALTURA_LINHA_CLIENTE))
            self.lista.addItem(item)
            self.lista.setItemWidget(item, widget)
        self.lista.blockSignals(False)
        self.cliente = None
        if len(self.linhas_clientes) == 1:  # um resultado só: já escolhe
            self.lista.setCurrentRow(0)
        else:
            self._mostrar_pets()

    def _escolher_cliente(self, indice):
        marcar_erro(self.busca, False)
        for i in range(self.lista.count()):
            widget = self.lista.itemWidget(self.lista.item(i))
            if widget:
                widget.selecionar(i == indice)
        self.cliente = self.linhas_clientes[indice] if 0 <= indice < len(self.linhas_clientes) else None
        self._mostrar_pets()

    def _mostrar_pets(self):
        limpar_layout(self.caixa_pet)
        self.pet = None
        if not self.cliente:
            self.caixa_pet.addWidget(rotulo("Escolha o cliente para ver os pets dele.", "ajuda"))
            self._ao_mudar()
            return
        pets = servicos.pets_do_cliente(self.conn, self.cliente["id_cliente"])
        if not pets:
            self.caixa_pet.addWidget(rotulo("Este cliente ainda não tem pet cadastrado.", "ajuda"))
            self._ao_mudar()
            return
        escolhido = pets[0]["id_pet"] if len(pets) == 1 else None
        self.pet = SeletorOpcoes([(p["id_pet"], p["nome"]) for p in pets], escolhido)
        self.pet.mudou.connect(self._ao_mudar)
        self.caixa_pet.addWidget(self.pet)
        self._ao_mudar()

    # ------------------------------------------------------------ dia e horários

    def _mudar_dia(self, dias):
        self.dia = max(self.dia + timedelta(days=dias), self.hoje)
        self._mostrar_dia()

    def _mostrar_dia(self):
        texto = _LOCAL.toString(self.dia, "dddd, d 'de' MMMM")
        self.lbl_dia.setText(("Hoje, " + texto) if self.dia == self.hoje else texto[0].upper() + texto[1:])
        self.bt_dia_anterior.setEnabled(self.dia > self.hoje)
        self._ao_mudar()

    def _ao_mudar(self, _valor=None):
        for campo in (self.servico, self.tosador, self.grade_horarios):
            marcar_erro(campo, False)
        if self.pet:
            marcar_erro(self.pet, False)
        self._mostrar_horarios()

    def _mostrar_horarios(self):
        limpar_layout(self.grade)
        for b in self.grupo_horarios.buttons():
            self.grupo_horarios.removeButton(b)
        id_servico, id_tosador = self.servico.valor(), self.tosador.valor()
        if id_servico is None or id_tosador is None:
            self._aviso_horarios("Escolha o serviço e o tosador para ver os horários livres.")
            return
        id_pet = self.pet.valor() if self.pet else None
        try:
            livres = servicos.horarios_para_agendar(self.conn, self.dia, id_tosador, self.duracoes[id_servico],
                                                    config.agora(), id_pet)
        except Exception as erro:
            mostrar_erro(self, erro)
            return
        if not livres:
            nome = self.tosador.botoes[id_tosador].toolTip()
            self._aviso_horarios(f"Nenhum horário livre para {nome} neste dia. Tente outro tosador ou outro dia.")
            return
        duracao = self.duracoes[id_servico]
        self._aviso_horarios(f"{formatacao.plural(len(livres), 'horário livre', 'horários livres')} para "
                             f"{duracao} min, de 30 em 30 minutos.")
        for i, minuto in enumerate(livres):
            b = QPushButton(formatacao.minutos(minuto))
            b.setProperty("opcao", True)
            b.setCheckable(True)
            b.setMinimumHeight(40)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setToolTip(f"Das {formatacao.minutos(minuto)} às {formatacao.minutos(minuto + duracao)}")
            b.clicked.connect(lambda _=False, m=minuto: self._escolher_horario(m))
            self.grupo_horarios.addButton(b, minuto)
            self.grade.addWidget(b, i // COLUNAS_HORARIOS, i % COLUNAS_HORARIOS)
            if minuto == self.minuto_escolhido:
                b.setChecked(True)
        if self.isVisible():
            self.ajustar_altura()

    def _aviso_horarios(self, texto):
        self.campo_horario.ajuda.setText(texto)
        self.campo_horario.ajuda.setVisible(True)

    def _escolher_horario(self, minuto):
        self.minuto_escolhido = minuto
        marcar_erro(self.grade_horarios, False)

    def horario_marcado(self):
        botao = self.grupo_horarios.checkedButton()
        return self.grupo_horarios.id(botao) if botao else None

    # ------------------------------------------------------------ gravar

    def salvar(self):
        if not self.cliente:
            self.mostrar_validacao("Escolha o cliente na lista.", self.campo_cliente)
            return
        if self.pet is None:
            self.mostrar_validacao("Este cliente ainda não tem pet cadastrado. Cadastre o pet na ficha do cliente.",
                                   None)
            return
        minuto = self.horario_marcado()
        dados = {
            "id_pet": self.pet.valor() if self.pet else None,
            "id_servico": self.servico.valor(),
            "id_profissional": self.tosador.valor(),
            "inicio": datetime.combine(self.dia, time(minuto // 60, minuto % 60)) if minuto is not None else None,
            "observacao": self.observacao.text(),
        }
        try:
            self.id_agendamento = servicos.agendar(self.conn, dados, self.funcionario, config.agora())
        except ErroValidacao as erro:
            campos = {"pet": self.pet or self.campo_cliente, "servico": self.servico, "profissional": self.tosador,
                      "hora": self.grade_horarios}
            self.mostrar_validacao(erro, campos.get(erro.campo))
            return
        except ErroRegra as erro:  # outro atendente pegou o horário enquanto a janela estava aberta
            self._mostrar_horarios()
            self.mostrar_validacao(erro, self.grade_horarios)
            return
        except Exception as erro:
            mostrar_erro(self, erro)
            return
        self.accept()
