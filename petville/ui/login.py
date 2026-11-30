"""Tela de login: e-mail e senha do funcionário (só funcionários ativos entram)."""

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QDialog, QFrame, QLabel, QLineEdit, QMessageBox, QVBoxLayout, QWidget

from petville import servicos
from petville.erros import ErroAcesso
from petville.ui import ARQUIVO_LOGO
from petville.ui.componentes import CampoRotulado, CampoSenha, botao, rotulo


class DialogoLogin(QDialog):
    MAXIMO_TENTATIVAS = 5

    def __init__(self, conn, pai=None):
        super().__init__(pai)
        self.conn = conn
        self.funcionario = None
        self.tentativas = 0
        self.setWindowTitle("PetVille — Entrar")
        self.setObjectName("dialogoLogin")
        self.setFixedWidth(440)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        faixa = QFrame()
        faixa.setObjectName("faixaLogo")
        faixa.setFixedHeight(170)
        faixa_layout = QVBoxLayout(faixa)
        logo = QLabel()
        logo.setPixmap(QPixmap(str(ARQUIVO_LOGO)).scaledToHeight(126, Qt.TransformationMode.SmoothTransformation))
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        faixa_layout.addWidget(logo)
        layout.addWidget(faixa)

        corpo = QWidget()
        v = QVBoxLayout(corpo)
        v.setContentsMargins(32, 24, 32, 20)
        v.setSpacing(14)
        v.addWidget(rotulo("Acesso da equipe", "titulo", centro=True))
        v.addWidget(rotulo("Use o e-mail cadastrado pelo líder da recepção.", "suave", quebra=True, centro=True))

        self.email = QLineEdit()
        self.email.setPlaceholderText("Digite seu e-mail")
        self.senha = CampoSenha("Digite sua senha")
        v.addWidget(CampoRotulado("E-mail", self.email))
        v.addWidget(CampoRotulado("Senha", self.senha))

        self.erro = rotulo("", "erro", quebra=True)
        self.erro.hide()
        v.addWidget(self.erro)

        self.entrar = botao("Entrar")
        self.entrar.setDefault(True)
        self.entrar.clicked.connect(self.tentar_entrar)
        v.addWidget(self.entrar)
        v.addWidget(rotulo("Esqueceu a senha? Peça ao líder da recepção para redefinir.", "ajuda", quebra=True,
                           centro=True))
        v.addSpacing(6)
        v.addWidget(rotulo("Sistema interno da PetVille · uso exclusivo da equipe", "ajuda", centro=True))
        layout.addWidget(corpo)

        self.email.returnPressed.connect(self.senha.setFocus)
        self.senha.returnPressed.connect(self.tentar_entrar)

    def tentar_entrar(self):
        try:
            self.funcionario = servicos.entrar(self.conn, self.email.text(), self.senha.text())
        except ErroAcesso as erro:
            self.tentativas += 1
            restantes = self.MAXIMO_TENTATIVAS - self.tentativas
            if restantes <= 0:
                QMessageBox.warning(self, "PetVille", "Muitas tentativas erradas. O programa será fechado.")
                self.reject()
                return
            self.erro.setText(f"{erro} Tentativas restantes: {restantes}.")
            self.erro.show()
            self.senha.clear()
            self.senha.setFocus()
            return
        self.accept()
