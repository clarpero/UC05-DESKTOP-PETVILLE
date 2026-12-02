"""Agenda do dia (RF03, RF05) e painel de confirmações (RF04, RF09).

A agenda é uma QTableWidget com uma linha a cada 30 minutos e uma coluna por
tosador. Um agendamento de 60 minutos ocupa 2 linhas e um de 90 ocupa 3
(setSpan). Cancelados e remarcados não aparecem: eles liberam o horário.
"""

from datetime import timedelta
from math import ceil

from PySide6.QtCore import QLocale, QPoint, Qt, Signal
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QMenu,
    QMessageBox,
    QScrollArea,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from petville import config, formatacao, servicos
from petville.erros import ErroPetVille
from petville.formatacao import NOMES_STATUS
from petville.ui.componentes import (
    Cartao,
    Etiqueta,
    TextoCortado,
    botao,
    botao_icone,
    icone,
    limpar_layout,
    mostrar_erro,
    polir,
    rotulo,
    separador,
)
from petville.ui.dialogo_agendamento import DialogoAgendamento
from petville.ui.dialogo_remarcacao import DialogoRemarcacao
from petville.ui.tema import STATUS, TOKENS

ALTURA_LINHA = 24
LARGURA_HORAS = 60
_LOCAL = QLocale(QLocale.Language.Portuguese, QLocale.Country.Brazil)


class BlocoAgendamento(QFrame):
    """Um agendamento na agenda: pet e serviço em cima, tutor e status embaixo.

    Clicar no bloco abre o menu com o que dá para fazer com ele (concluir, falta, cancelar...).
    """

    clicado = Signal(dict, QPoint)  # o agendamento e onde abrir o menu

    def __init__(self, ag):
        super().__init__()
        self.ag = ag
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setProperty("bloco_agenda", True)
        self.setProperty("bloco", ag["status"])
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 3, 8, 3)
        layout.setSpacing(0)
        layout.addWidget(TextoCortado(f"{ag['pet']} · {ag['servico']}", "b1"))
        linha = QHBoxLayout()
        linha.setSpacing(6)
        linha.addWidget(TextoCortado(ag["tutor"], "b2"), 1)
        linha.addWidget(rotulo(NOMES_STATUS[ag["status"]], "b3"))
        layout.addLayout(linha)
        layout.addStretch()
        fim = ag["data_hora_inicio"] + timedelta(minutes=ag["duracao_minutos"])
        self.setToolTip(
            f"{formatacao.hora(ag['data_hora_inicio'])} às {formatacao.hora(fim)} · {ag['pet']} ({ag['servico']})\n"
            f"Tutor: {ag['tutor']} · {formatacao.telefone(ag['telefone'])}\n"
            f"Status: {NOMES_STATUS[ag['status']]}\n"
            "Clique para ver o que dá para fazer"
        )

    def mousePressEvent(self, evento):  # noqa: N802
        if evento.button() == Qt.MouseButton.LeftButton:
            self.clicado.emit(self.ag, evento.globalPosition().toPoint())
        super().mousePressEvent(evento)


def _com_margem(widget):
    """Deixa um respiro entre o bloco e as linhas da tabela."""
    caixa = QWidget()
    layout = QHBoxLayout(caixa)
    layout.setContentsMargins(3, 2, 3, 2)
    layout.addWidget(widget)
    return caixa


class LinhaPet(QFrame):
    """Um pet no cartão "A confirmar hoje": a linha inteira marca e desmarca, não só a caixa.

    A linha marcada fica destacada (fundo amarelo), para o estado não depender só do
    desenho da caixa de marcar.
    """

    mudou = Signal()

    def __init__(self, texto):
        super().__init__()
        self.setProperty("linha_pet", True)
        self.setProperty("marcada", False)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip("Clique para marcar ou desmarcar este pet")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(6, 4, 6, 4)
        layout.setSpacing(8)
        self.caixa = QCheckBox()
        self.caixa.setAccessibleName(texto)
        self.caixa.setCursor(Qt.CursorShape.PointingHandCursor)
        self.caixa.toggled.connect(self._ao_mudar)
        layout.addWidget(self.caixa)
        layout.addWidget(TextoCortado(texto), 1)

    def mousePressEvent(self, evento):  # noqa: N802 (nome do Qt)
        evento.accept()  # fica com o clique, para receber a soltura do botão

    def mouseReleaseEvent(self, evento):  # noqa: N802
        # clique no texto ou no espaço da linha; o clique na própria caixa ela mesma trata
        if evento.button() == Qt.MouseButton.LeftButton and self.rect().contains(evento.position().toPoint()):
            self.caixa.toggle()
        super().mouseReleaseEvent(evento)

    def _ao_mudar(self, marcada):
        self.setProperty("marcada", marcada)
        polir(self)
        self.mudou.emit()


class CartaoConfirmacao(QFrame):
    """Um tutor com os agendamentos do dia ainda não confirmados.

    RF09: os pets do mesmo tutor aparecem juntos, para tratar todos numa ligação só.
    Com mais de um agendamento, cada pet é uma linha de marcar, e as linhas começam
    desmarcadas: a atendente marca os pets que o tutor respondeu (ou "Marcar todos").
    Confirmar, Remarcar e Cancelar agem só nos pets marcados e ficam desligados sem
    nenhum marcado. Os sinais enviam os agendamentos marcados (dicionários com id, pet...).
    """

    confirmar = Signal(list)
    remarcar = Signal(list)
    cancelar = Signal(list)

    def __init__(self, grupo):
        super().__init__()
        self.setProperty("cartao_confirmacao", True)
        self.itens = grupo["itens"]
        self.caixas = {}  # id_agendamento -> caixa de marcar (só quando há mais de um agendamento)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(6)

        topo = QHBoxLayout()
        topo.addWidget(TextoCortado(grupo["tutor"], "subsecao"), 1)
        pets = len({item["pet"] for item in self.itens})
        if pets > 1:
            topo.addWidget(Etiqueta(f"{pets} pets"))
        layout.addLayout(topo)

        telefone = QHBoxLayout()
        telefone.setSpacing(6)
        figura = QLabel()
        figura.setPixmap(icone("telefone").pixmap(14, 14))
        telefone.addWidget(figura)
        telefone.addWidget(rotulo(formatacao.telefone(grupo["telefone"]), "ajuda"))
        telefone.addStretch()
        layout.addLayout(telefone)

        varios = len(self.itens) > 1
        self.linhas = []
        for item in self.itens:
            texto = (f"{formatacao.hora(item['data_hora_inicio'])} · {item['pet']} · {item['servico']} · "
                     f"{formatacao.primeiro_nome(item['profissional'])}")
            if varios:
                linha = LinhaPet(texto)
                linha.mudou.connect(self._atualizar_botoes)
                self.caixas[item["id_agendamento"]] = linha.caixa
                self.linhas.append(linha)
                layout.addWidget(linha)
            else:
                layout.addWidget(TextoCortado(texto))

        self.aviso = rotulo("", "ajuda", quebra=True)
        self.todos = botao("Marcar todos", "secundario", "pequeno")
        self.todos.clicked.connect(self._marcar_todos)
        if varios:
            dica = QHBoxLayout()
            dica.setSpacing(6)
            dica.addWidget(self.aviso, 1)
            dica.addWidget(self.todos, 0, Qt.AlignmentFlag.AlignTop)
            layout.addLayout(dica)

        acoes = QHBoxLayout()
        acoes.setSpacing(6)
        self.botoes = {}
        for nome, texto, tipo, sinal in (("confirmar", "Confirmar", "primario", self.confirmar),
                                         ("remarcar", "Remarcar", "secundario", self.remarcar),
                                         ("cancelar", "Cancelar", "perigo", self.cancelar)):
            b = botao(texto, tipo, "pequeno")
            b.clicked.connect(lambda _=False, s=sinal: s.emit(self.marcados()))
            self.botoes[nome] = b
            acoes.addWidget(b)
        acoes.addStretch()
        layout.addLayout(acoes)
        self._atualizar_botoes()

    def marcados(self):
        """Os agendamentos marcados. Com um só no cartão, é ele."""
        if not self.caixas:
            return list(self.itens)
        return [item for item in self.itens if self.caixas[item["id_agendamento"]].isChecked()]

    def _marcar_todos(self):
        marcar = len(self.marcados()) < len(self.itens)  # se já estão todos, o botão desmarca
        for caixa in self.caixas.values():
            caixa.setChecked(marcar)

    def _atualizar_botoes(self):
        if not self.caixas:
            return
        quantos = len(self.marcados())
        for b in self.botoes.values():
            b.setEnabled(quantos > 0)
        self.todos.setText("Desmarcar todos" if quantos == len(self.itens) else "Marcar todos")
        if quantos == 0:
            self.aviso.setText("Marque os pets que o tutor respondeu.")
        else:
            self.aviso.setText(f"{quantos} de {len(self.itens)} pets marcados.")


class PaginaAgenda(QWidget):
    titulo = "Agenda"

    def __init__(self, conn, funcionario):
        super().__init__()
        self.conn = conn
        self.funcionario = funcionario
        self.dia = config.agora().date()

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)
        layout.addWidget(self._montar_agenda(), 1)
        layout.addWidget(self._montar_painel())

    # ------------------------------------------------------------ montagem

    def _montar_agenda(self):
        cartao = Cartao()
        v = QVBoxLayout(cartao)
        v.setContentsMargins(12, 12, 12, 12)
        v.setSpacing(8)

        topo = QHBoxLayout()
        topo.setSpacing(8)
        anterior = botao_icone("seta_esquerda", "Dia anterior")
        anterior.clicked.connect(lambda: self.mudar_dia(-1))
        proximo = botao_icone("seta_direita", "Próximo dia")
        proximo.clicked.connect(lambda: self.mudar_dia(1))
        self.lbl_dia = rotulo("", "titulo2")
        self.bt_hoje = botao("Hoje", "secundario", "pequeno")
        self.bt_hoje.clicked.connect(self.ir_para_hoje)
        self.lbl_resumo = rotulo("", "suave")
        novo = botao("+ Novo agendamento")
        novo.clicked.connect(lambda: self.novo_agendamento())
        for w in (anterior, self.lbl_dia, proximo, self.bt_hoje):
            topo.addWidget(w)
        topo.addStretch()
        topo.addWidget(self.lbl_resumo)
        topo.addWidget(novo)
        v.addLayout(topo)

        self.tabela = QTableWidget()
        self.tabela.setObjectName("agenda")
        self.tabela.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabela.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.tabela.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.tabela.verticalHeader().hide()
        self.tabela.verticalHeader().setDefaultSectionSize(ALTURA_LINHA)
        self.tabela.verticalHeader().setMinimumSectionSize(ALTURA_LINHA)
        cabecalho = self.tabela.horizontalHeader()
        cabecalho.setFixedHeight(36)
        cabecalho.setHighlightSections(False)
        cabecalho.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        v.addWidget(self.tabela, 1)
        v.addLayout(self._legenda())
        return cartao

    def _legenda(self):
        legenda = QHBoxLayout()
        legenda.setSpacing(16)
        itens = [(NOMES_STATUS[s] + (" (a confirmar)" if s == "agendado" else ""),
                  f"background:{STATUS[s]['fundo']}; border:2px solid {STATUS[s]['borda']}; border-radius:3px;")
                 for s in ("agendado", "confirmado", "concluido", "faltou")]
        itens.append(("Livre para encaixe", f"border:2px dashed {TOKENS['livre_borda']}; border-radius:3px;"))
        itens.append(("Faixa do horário atual", f"background:{TOKENS['agora']}; border-radius:3px;"))
        for texto, estilo in itens:
            amostra = QLabel()
            amostra.setFixedSize(14, 14)
            amostra.setStyleSheet(estilo)
            par = QHBoxLayout()
            par.setSpacing(6)
            par.addWidget(amostra)
            par.addWidget(rotulo(texto, "ajuda"))
            legenda.addLayout(par)
        legenda.addStretch()
        return legenda

    def _montar_painel(self):
        painel = Cartao()
        painel.setFixedWidth(320)
        v = QVBoxLayout(painel)
        v.setContentsMargins(12, 12, 12, 12)
        v.setSpacing(8)

        titulo = QHBoxLayout()
        self.lbl_confirmar = rotulo("A confirmar hoje", "secao")
        self.etq_confirmar = Etiqueta("0")
        titulo.addWidget(self.lbl_confirmar)
        titulo.addWidget(self.etq_confirmar)
        titulo.addStretch()
        v.addLayout(titulo)
        self.lbl_confirmar_sub = rotulo("", "ajuda", quebra=True)
        v.addWidget(self.lbl_confirmar_sub)

        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        lista = QWidget()
        self.lay_cartoes = QVBoxLayout(lista)
        self.lay_cartoes.setContentsMargins(0, 0, 10, 0)
        self.lay_cartoes.setSpacing(8)
        area.setWidget(lista)
        v.addWidget(area, 1)

        v.addWidget(separador())
        v.addWidget(rotulo("Mais faltaram · últimos 90 dias", "subsecao"))
        self.lay_faltas = QVBoxLayout()
        self.lay_faltas.setSpacing(4)
        v.addLayout(self.lay_faltas)
        return painel

    # ------------------------------------------------------------ dados

    def atualizar(self):
        agora = config.agora()
        try:
            self._preencher_agenda(agora)
            self._preencher_confirmacoes(agora)
            self._preencher_faltas()
        except Exception as erro:  # a tela continua aberta; o detalhe vai para o log
            mostrar_erro(self, erro)

    def mudar_dia(self, dias):
        self.dia += timedelta(days=dias)
        self.atualizar()

    def ir_para_hoje(self):
        self.dia = config.agora().date()
        self.atualizar()

    def _preencher_agenda(self, agora):
        hoje = self.dia == agora.date()
        texto_dia = _LOCAL.toString(self.dia, "dddd, d 'de' MMMM")
        self.lbl_dia.setText(f"Hoje, {texto_dia}" if hoje else texto_dia[0].upper() + texto_dia[1:])
        self.bt_hoje.setVisible(not hoje)

        dados = servicos.montar_agenda(self.conn, self.dia, agora)
        self.lbl_resumo.setText(f"{formatacao.plural(dados['total'], 'agendamento', 'agendamentos')} · "
                                f"{formatacao.plural(dados['livres'], 'horário livre', 'horários livres')}")
        colunas = dados["colunas"]
        linhas = (config.FECHAMENTO - config.ABERTURA) // config.INTERVALO

        t = self.tabela
        t.setRowCount(0)  # remove também os blocos da data anterior
        t.clearSpans()
        t.setColumnCount(1 + len(colunas))
        t.setRowCount(linhas)
        t.setHorizontalHeaderLabels([""] + [f"{c['nome']} ({len(c['agendamentos'])})" for c in colunas])
        cabecalho = t.horizontalHeader()
        cabecalho.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        cabecalho.resizeSection(0, LARGURA_HORAS)
        for coluna in range(1, t.columnCount()):
            cabecalho.setSectionResizeMode(coluna, QHeaderView.ResizeMode.Stretch)

        for linha in range(linhas):
            t.setItem(linha, 0, self._item_hora(linha, linha == dados["linha_atual"]))

        for numero, coluna in enumerate(colunas, start=1):
            for ag in coluna["agendamentos"]:
                self._colocar(linha=(ag["inicio"] - config.ABERTURA) // config.INTERVALO,
                              duracao=min(ag["fim"], config.FECHAMENTO) - ag["inicio"],
                              coluna=numero, widget=self._bloco(ag))
            for inicio, fim in coluna["livres"]:
                livre = botao("+ Livre para encaixe", None)
                livre.setProperty("livre", True)
                livre.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
                livre.setToolTip(f"{coluna['nome']}: livre das {formatacao.minutos(inicio)} às "
                                 f"{formatacao.minutos(fim)}")
                livre.clicked.connect(lambda _=False, t=coluna["id"], m=inicio: self.novo_agendamento(t, m))
                self._colocar((inicio - config.ABERTURA) // config.INTERVALO, fim - inicio, numero, livre)

    def _bloco(self, ag):
        bloco = BlocoAgendamento(ag)
        bloco.clicado.connect(self.abrir_menu)
        return bloco

    def _item_hora(self, linha, atual):
        minuto = config.ABERTURA + linha * config.INTERVALO
        item = QTableWidgetItem(formatacao.minutos(minuto))
        item.setFlags(Qt.ItemFlag.ItemIsEnabled)
        fonte = QFont("Nunito")
        fonte.setPixelSize(11)
        cheia = minuto % 60 == 0
        fonte.setWeight(QFont.Weight.Bold if atual or cheia else QFont.Weight.Normal)
        item.setFont(fonte)
        if atual:
            item.setBackground(QColor(TOKENS["agora"]))
            item.setForeground(QColor(TOKENS["branco"]))
            item.setToolTip("Faixa do horário atual")
        else:
            item.setBackground(QColor(TOKENS["creme"]))
            item.setForeground(QColor(TOKENS["marrom_900"] if cheia else TOKENS["texto_suave"]))
        return item

    def _colocar(self, linha, duracao, coluna, widget):
        if linha < 0 or linha >= self.tabela.rowCount():
            return
        vao = max(1, ceil(duracao / config.INTERVALO))
        vao = min(vao, self.tabela.rowCount() - linha)
        if vao > 1:
            self.tabela.setSpan(linha, coluna, vao, 1)
        self.tabela.setCellWidget(linha, coluna, _com_margem(widget))

    def _preencher_confirmacoes(self, agora):
        grupos = servicos.confirmacoes_do_dia(self.conn, self.dia)
        total = sum(len(g["itens"]) for g in grupos)
        hoje = self.dia == agora.date()
        self.lbl_confirmar.setText("A confirmar hoje" if hoje else f"A confirmar em {formatacao.dia_mes(self.dia)}")
        self.etq_confirmar.setText(str(total))
        if grupos:
            self.lbl_confirmar_sub.setText(f"{formatacao.plural(total, 'agendamento', 'agendamentos')} de "
                                           f"{formatacao.plural(len(grupos), 'cliente', 'clientes')}")
        else:
            self.lbl_confirmar_sub.setText("Nenhum agendamento esperando confirmação.")
        limpar_layout(self.lay_cartoes)
        for grupo in grupos:
            cartao = CartaoConfirmacao(grupo)
            cartao.confirmar.connect(self.confirmar)
            cartao.remarcar.connect(self.remarcar)
            cartao.cancelar.connect(self.cancelar)
            self.lay_cartoes.addWidget(cartao)
        self.lay_cartoes.addStretch()

    def _preencher_faltas(self):
        limpar_layout(self.lay_faltas)
        linhas = servicos.mais_faltaram(self.conn)
        if not linhas:
            self.lay_faltas.addWidget(rotulo("Nenhuma falta nos últimos 90 dias.", "ajuda"))
        for linha in linhas:
            par = QHBoxLayout()
            par.addWidget(TextoCortado(linha["nome"]), 1)
            par.addWidget(Etiqueta(formatacao.plural(linha["faltas"], "falta", "faltas"), "faltou"))
            self.lay_faltas.addLayout(par)

    # ------------------------------------------------------------ ações

    def novo_agendamento(self, id_profissional=None, minuto=None):
        """RF03: + Novo agendamento (vazio) ou + Livre para encaixe (já com o tosador e o horário)."""
        dialogo = DialogoAgendamento(self.conn, self.funcionario, self, id_profissional=id_profissional,
                                     dia=self.dia, minuto=minuto)
        if dialogo.exec():
            self.dia = dialogo.dia  # mostra o dia em que o agendamento foi feito
            self.atualizar()

    ACOES = {
        "confirmar": "Confirmar",
        "remarcar": "Remarcar",
        "cancelar": "Cancelar…",
        "concluir": "Concluir atendimento",
        "faltou": "Registrar falta…",
    }

    def montar_menu(self, ag):
        """O menu do bloco: só as ações que valem para o status e o horário (servicos.acoes_possiveis)."""
        menu = QMenu(self)
        titulo = menu.addAction(f"{formatacao.hora(ag['data_hora_inicio'])} · {ag['pet']} · {ag['tutor']}")
        titulo.setEnabled(False)
        menu.addSeparator()
        acoes = servicos.acoes_possiveis(ag, config.agora())
        for acao in acoes:
            item = menu.addAction(self.ACOES[acao])
            item.triggered.connect(lambda _=False, a=acao: self.executar(a, ag))
        if not acoes:
            texto = {"concluido": "Atendimento concluído", "faltou": "Falta registrada"}.get(ag["status"], "")
            menu.addAction(f"{texto}: nada a fazer").setEnabled(False)
        return menu

    def abrir_menu(self, ag, posicao):
        self.montar_menu(ag).exec(posicao)

    def executar(self, acao, ag):
        if acao == "confirmar":
            self.confirmar([ag])
        elif acao == "remarcar":
            self.remarcar([ag])
        elif acao == "cancelar":
            self.cancelar([ag])
        elif acao == "concluir":
            self._mudar(servicos.concluir, ag)
        elif acao == "faltou":
            resposta = QMessageBox.question(
                self, "Registrar falta",
                f"Registrar a falta de {ag['pet']} ({formatacao.hora(ag['data_hora_inicio'])}, {ag['servico']})?\n\n"
                f"Ela conta no histórico de faltas de {ag['tutor']} e na lista \"Mais faltaram\".")
            if resposta == QMessageBox.StandardButton.Yes:
                self._mudar(servicos.registrar_falta, ag)

    def _mudar(self, funcao, ag):
        try:
            funcao(self.conn, [ag["id_agendamento"]], self.funcionario, config.agora())
        except Exception as erro:
            mostrar_erro(self, erro)
        self.atualizar()

    def confirmar(self, itens):
        """RF04: confirma só os agendamentos marcados no cartão do tutor."""
        try:
            servicos.confirmar(self.conn, [item["id_agendamento"] for item in itens], self.funcionario)
        except Exception as erro:
            mostrar_erro(self, erro)
        self.atualizar()

    def remarcar(self, itens):
        """RF04 e RF09: novo dia, tosador e horário para os marcados (ou para o agendamento do bloco)."""
        try:
            dialogo = DialogoRemarcacao(self.conn, self.funcionario, itens, self)
        except Exception as erro:
            mostrar_erro(self, erro)
            return
        if dialogo.exec():
            self.dia = dialogo.dia  # mostra o dia para onde os agendamentos foram
        self.atualizar()

    def cancelar(self, itens):
        """RF08 e RN04: cancela só os marcados, com motivo; nada é apagado."""
        lista = "\n".join(f"• {formatacao.hora(item['data_hora_inicio'])} · {item['pet']} · {item['servico']}"
                          for item in itens)
        titulo = "Cancelar agendamento" if len(itens) == 1 else f"Cancelar {len(itens)} agendamentos"
        motivo, ok = QInputDialog.getText(
            self, titulo,
            f"Vai ser cancelado:\n{lista}\n\nO agendamento não é apagado: fica no histórico do cliente "
            "como cancelado.\nMotivo do cancelamento:")
        if not ok:
            return
        try:
            servicos.cancelar(self.conn, [item["id_agendamento"] for item in itens], motivo, self.funcionario,
                              config.agora())
        except ErroPetVille as erro:
            mostrar_erro(self, erro)
            return
        except Exception as erro:
            mostrar_erro(self, erro)
        self.atualizar()
