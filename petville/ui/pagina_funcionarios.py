"""Equipe: só o líder vê esta tela. Ninguém é excluído; quem sai é desativado."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QAbstractItemView,
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from petville import formatacao, servicos
from petville.ui.componentes import (
    Avatar,
    Cartao,
    Etiqueta,
    botao,
    mostrar_erro,
    rotulo,
)
from petville.ui.dialogo_funcionario import DialogoFuncionario
from petville.ui.tema import TOKENS

COLUNAS = (("Funcionário", 320), ("Função", 150), ("E-mail de acesso", 290), ("No sistema", 250), ("Situação", 110),
           ("Ações", 0))
FILTROS = (
    ("todos", "Todos", lambda f: True),
    ("atendente", "Atendentes", lambda f: f["funcao"] == "atendente" and f["ativo"]),
    ("tosador", "Tosadores", lambda f: f["funcao"] == "tosador" and f["ativo"]),
    ("veterinario", "Veterinário", lambda f: f["funcao"] == "veterinario" and f["ativo"]),
    ("inativos", "Inativos", lambda f: not f["ativo"]),
)


def papel_no_sistema(funcionario):
    if not funcionario["ativo"]:
        return "Sem acesso ao sistema"
    if funcionario["lider"]:
        return "Gerencia a agenda e a equipe"
    return {"atendente": "Agenda e confirma horários", "tosador": "Recebe agendamentos",
            "veterinario": "Fora do MVP: sem agendamentos"}[funcionario["funcao"]]


class PaginaFuncionarios(QWidget):
    titulo = "Funcionários"
    lideranca_passada = Signal(str)  # o nome do novo líder; a janela principal volta para o login

    def __init__(self, conn, funcionario):
        super().__init__()
        self.conn = conn
        self.responsavel = funcionario
        self.filtro = "todos"
        self.funcionarios = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        cartao = Cartao()
        layout.addWidget(cartao)
        v = QVBoxLayout(cartao)
        v.setContentsMargins(16, 16, 16, 16)
        v.setSpacing(10)

        topo = QHBoxLayout()
        titulos = QVBoxLayout()
        titulos.setSpacing(0)
        titulos.addWidget(rotulo("Funcionários", "titulo"))
        self.lbl_total = rotulo("", "ajuda")
        titulos.addWidget(self.lbl_total)
        topo.addLayout(titulos)
        topo.addStretch()
        novo = botao("+ Novo funcionário")
        novo.clicked.connect(self.novo_funcionario)
        topo.addWidget(novo)
        v.addLayout(topo)

        aviso = QFrame()
        aviso.setObjectName("aviso")
        aviso_layout = QHBoxLayout(aviso)
        aviso_layout.setContentsMargins(14, 10, 14, 10)
        aviso_layout.addWidget(rotulo("Só o líder da recepção cadastra, edita ou desativa funcionários. Ninguém é "
                                      "excluído: quem é desativado perde o acesso, mas o histórico de agendamentos "
                                      "continua registrado.", "forte", quebra=True))
        v.addWidget(aviso)

        filtros = QHBoxLayout()
        filtros.setSpacing(4)
        self.grupo = QButtonGroup(self)
        self.botoes_filtro = {}
        for chave, _texto, _regra in FILTROS:
            b = QPushButton()
            b.setProperty("aba", True)
            b.setCheckable(True)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _=False, c=chave: self.filtrar(c))
            self.grupo.addButton(b)
            self.botoes_filtro[chave] = b
            filtros.addWidget(b)
        filtros.addStretch()
        v.addLayout(filtros)

        self.tabela = QTableWidget(0, len(COLUNAS))
        self.tabela.setHorizontalHeaderLabels([c[0] for c in COLUNAS])
        self.tabela.verticalHeader().hide()
        self.tabela.verticalHeader().setDefaultSectionSize(46)
        self.tabela.setShowGrid(False)
        self.tabela.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabela.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.tabela.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        cabecalho = self.tabela.horizontalHeader()
        cabecalho.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        for i, (_titulo, largura) in enumerate(COLUNAS):
            if largura:
                cabecalho.setSectionResizeMode(i, QHeaderView.ResizeMode.Fixed)
                cabecalho.resizeSection(i, largura)
            else:
                cabecalho.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)
        v.addWidget(self.tabela, 1)
        v.addWidget(rotulo("Só pode haver um líder, e ele precisa ser atendente. Para trocar, use Editar no cadastro "
                           "do novo líder. O líder atual não pode ser desativado.", "ajuda", quebra=True))

    def atualizar(self):
        try:
            self.funcionarios = servicos.listar_funcionarios(self.conn)
        except Exception as erro:
            mostrar_erro(self, erro)
            return
        ativos = sum(1 for f in self.funcionarios if f["ativo"])
        self.lbl_total.setText(f"{len(self.funcionarios)} cadastrados · {ativos} ativos")
        for chave, texto, regra in FILTROS:
            quantidade = sum(1 for f in self.funcionarios if regra(f))
            self.botoes_filtro[chave].setText(f"{texto} ({quantidade})")
        self.filtrar(self.filtro)

    def filtrar(self, chave):
        self.filtro = chave
        self.botoes_filtro[chave].setChecked(True)
        regra = next(r for c, _t, r in FILTROS if c == chave)
        visiveis = [f for f in self.funcionarios if regra(f)]
        self.tabela.setRowCount(0)
        self.tabela.setRowCount(len(visiveis))
        for linha, f in enumerate(visiveis):
            self._preencher_linha(linha, f)

    def _preencher_linha(self, linha, f):
        pessoa = QWidget()
        pl = QHBoxLayout(pessoa)
        pl.setContentsMargins(10, 0, 0, 0)
        pl.setSpacing(10)
        pl.addWidget(Avatar(formatacao.iniciais(f["nome"]), 32))
        pl.addWidget(rotulo(f["nome"], "nome_lista"))
        if f["lider"]:
            pl.addWidget(Etiqueta("Líder"))
        pl.addStretch()
        self.tabela.setCellWidget(linha, 0, pessoa)
        self.tabela.setCellWidget(linha, 1, self._etiqueta_na_celula(formatacao.NOMES_FUNCAO[f["funcao"]], "agendado"))
        self.tabela.setItem(linha, 2, QTableWidgetItem(f["email"]))
        papel = QTableWidgetItem(papel_no_sistema(f))
        papel.setForeground(QColor(TOKENS["texto_suave"]))
        self.tabela.setItem(linha, 3, papel)
        situacao = ("Ativo", "confirmado") if f["ativo"] else ("Inativo", "cancelado")
        self.tabela.setCellWidget(linha, 4, self._etiqueta_na_celula(*situacao))

        acoes = QWidget()
        al = QHBoxLayout(acoes)
        al.setContentsMargins(8, 0, 0, 0)
        al.setSpacing(6)
        editar = botao("Editar", "secundario", "pequeno")
        editar.clicked.connect(lambda _=False, alvo=f: self.editar(alvo))
        al.addWidget(editar)
        if servicos.pode_desativar(f, self.responsavel):
            desativar = botao("Desativar", "perigo", "pequeno")
            desativar.clicked.connect(lambda _=False, alvo=f: self.desativar(alvo))
            al.addWidget(desativar)
        elif not f["ativo"]:
            reativar = botao("Reativar", "secundario", "pequeno")
            reativar.clicked.connect(lambda _=False, alvo=f: self.reativar(alvo))
            al.addWidget(reativar)
        al.addStretch()
        self.tabela.setCellWidget(linha, 5, acoes)

    @staticmethod
    def _etiqueta_na_celula(texto, tipo):
        caixa = QWidget()
        layout = QHBoxLayout(caixa)
        layout.setContentsMargins(8, 0, 0, 0)
        layout.addWidget(Etiqueta(texto, tipo))
        layout.addStretch()
        return caixa

    def novo_funcionario(self):
        if DialogoFuncionario(self.conn, self.responsavel, self).exec():
            self.atualizar()

    def editar(self, alvo):
        dialogo = DialogoFuncionario(self.conn, self.responsavel, self, alvo=alvo)
        if not dialogo.exec():
            return
        if dialogo.passou_lideranca:
            self.lideranca_passada.emit(" ".join(dialogo.nome.text().split()))
            return
        self.atualizar()

    def desativar(self, alvo):
        resposta = QMessageBox.question(
            self, "Desativar funcionário",
            f"Desativar {alvo['nome']}?\n\nA pessoa perde o acesso ao sistema, mas o histórico de agendamentos "
            "continua registrado. Dá para reativar depois.")
        if resposta != QMessageBox.StandardButton.Yes:
            return
        try:
            servicos.desativar_funcionario(self.conn, alvo, self.responsavel)
        except Exception as erro:
            mostrar_erro(self, erro)
        self.atualizar()

    def reativar(self, alvo):
        try:
            servicos.reativar_funcionario(self.conn, alvo, self.responsavel)
        except Exception as erro:
            mostrar_erro(self, erro)
        self.atualizar()
