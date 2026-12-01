"""Janela principal: cabeçalho (logo, abas, busca, usuário) e as páginas.

A tela de Funcionários só existe para o líder da recepção.
"""

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from petville import formatacao, servicos
from petville.ui import ARQUIVO_LOGO
from petville.ui.componentes import Avatar, botao, icone, rotulo
from petville.ui.pagina_agenda import PaginaAgenda
from petville.ui.pagina_clientes import PaginaClientes
from petville.ui.pagina_funcionarios import PaginaFuncionarios


class JanelaPrincipal(QMainWindow):
    def __init__(self, conn, funcionario):
        super().__init__()
        self.conn = conn
        self.funcionario = funcionario
        self.saiu = False  # True quando a pessoa clicou em Sair (volta para o login)
        self.setWindowIcon(QIcon(str(ARQUIVO_LOGO)))
        self.setMinimumSize(1200, 660)

        self.agenda = PaginaAgenda(conn, funcionario)
        self.clientes = PaginaClientes(conn, funcionario)
        self.paginas_lista = [self.agenda, self.clientes]
        if funcionario["lider"]:
            self.funcionarios = PaginaFuncionarios(conn, funcionario)
            self.funcionarios.lideranca_passada.connect(self.lideranca_passada)
            self.paginas_lista.append(self.funcionarios)

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._montar_cabecalho())
        self.paginas = QStackedWidget()
        for pagina in self.paginas_lista:
            self.paginas.addWidget(pagina)
        layout.addWidget(self.paginas, 1)
        self.setCentralWidget(central)

        self.clientes.pedir_busca.connect(self.buscar_por)
        self.mostrar(0)

    def _montar_cabecalho(self):
        cabecalho = QFrame()
        cabecalho.setObjectName("cabecalho")
        cabecalho.setFixedHeight(56)
        h = QHBoxLayout(cabecalho)
        h.setContentsMargins(24, 0, 24, 0)
        h.setSpacing(24)

        logo = QLabel()
        logo.setPixmap(QPixmap(str(ARQUIVO_LOGO)).scaledToHeight(44, Qt.TransformationMode.SmoothTransformation))
        h.addWidget(logo)

        abas = QHBoxLayout()
        abas.setSpacing(4)
        self.grupo_abas = QButtonGroup(self)
        self.botoes_abas = []
        for indice, pagina in enumerate(self.paginas_lista):
            b = QPushButton(pagina.titulo)
            b.setProperty("aba", True)
            b.setCheckable(True)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _=False, i=indice: self.mostrar(i))
            self.grupo_abas.addButton(b)
            self.botoes_abas.append(b)
            abas.addWidget(b)
        h.addLayout(abas)

        self.busca = QLineEdit()
        self.busca.setObjectName("busca")
        self.busca.setPlaceholderText("Buscar por tutor, telefone ou pet")
        self.busca.setClearButtonEnabled(True)
        self.busca.addAction(icone("busca"), QLineEdit.ActionPosition.LeadingPosition)
        self._espera = QTimer(self)  # espera a pessoa parar de digitar antes de buscar
        self._espera.setSingleShot(True)
        self._espera.setInterval(350)
        self._espera.timeout.connect(self.buscar)
        self.busca.textEdited.connect(lambda _t: self._espera.start())
        self.busca.returnPressed.connect(self.buscar)
        h.addWidget(self.busca, 1)

        usuario = QHBoxLayout()
        usuario.setSpacing(10)
        usuario.addWidget(Avatar(formatacao.iniciais(self.funcionario["nome"]), 32))
        textos = QVBoxLayout()
        textos.setSpacing(0)
        textos.addWidget(rotulo(self.funcionario["nome"], "nome_usuario"))
        textos.addWidget(rotulo(servicos.cargo(self.funcionario), "ajuda"))
        usuario.addLayout(textos)
        sair = botao("Sair", "secundario", "pequeno")
        sair.clicked.connect(self.sair)
        usuario.addWidget(sair)
        h.addLayout(usuario)
        return cabecalho

    def mostrar(self, indice):
        pagina = self.paginas_lista[indice]
        self.botoes_abas[indice].setChecked(True)
        self.paginas.setCurrentWidget(pagina)
        self.setWindowTitle(f"PetVille — {pagina.titulo}")
        pagina.atualizar()

    def buscar(self):
        """RF01: a busca do cabeçalho funciona de qualquer tela e abre os resultados em Clientes."""
        self._espera.stop()
        self.clientes.definir_termo(self.busca.text())
        self.mostrar(self.paginas_lista.index(self.clientes))

    def buscar_por(self, termo):
        self.busca.setText(termo)
        self.buscar()

    def lideranca_passada(self, novo_lider):
        """Quem passou a liderança perde a aba Funcionários: volta para o login com o acesso novo."""
        QMessageBox.information(self, "Liderança passada",
                                f"{novo_lider} agora é o líder da recepção. Você continua como atendente.\n\n"
                                "Entre de novo para continuar.")
        self.sair()

    def sair(self):
        self.saiu = True
        self.close()
