"""Primeira vez (ou senha errada): usuário e senha do MySQL.

A janela só fecha com sucesso quando o MySQL aceita a senha. Aí a conexão é
gravada no arquivo .env, e o programa não pergunta de novo.
"""

from PySide6.QtWidgets import QLineEdit

from petville import config, instalacao
from petville.ui.componentes import CampoRotulado, CampoSenha, JanelaFormulario, marcar_erro, rotulo


class DialogoConexao(JanelaFormulario):
    def __init__(self, senha_errada=False, pai=None):
        super().__init__("PetVille — Conexão com o MySQL", 480, pai)
        lp = self.layout_principal
        lp.addWidget(rotulo("Conexão com o MySQL", "titulo2"))
        lp.addWidget(rotulo("O PetVille guarda os dados no MySQL deste computador. Informe o usuário e a senha "
                            "do MySQL (os mesmos do MySQL Workbench ou da instalação). Isso só é pedido uma vez.",
                            "ajuda", quebra=True))

        self.usuario = QLineEdit(config.BANCO["user"])
        self.senha = CampoSenha("Senha do MySQL")
        for campo in (self.usuario, self.senha):
            campo.textEdited.connect(lambda _t, c=campo: marcar_erro(c, False))
        lp.addWidget(CampoRotulado("Usuário do MySQL", self.usuario))
        lp.addWidget(CampoRotulado("Senha do MySQL", self.senha,
                                   "Fica guardada só neste computador, no arquivo .env (fora do Git)."))
        banco = config.BANCO
        lp.addWidget(rotulo(f"Servidor {banco['host']}:{banco['port']} · banco {banco['database']}. "
                            "Para mudar, edite o arquivo .env.", "ajuda", quebra=True))
        self.fechar_formulario("Conectar")

        if senha_errada:  # o .env já existe, mas o MySQL recusou a senha guardada
            self.erro.setText("O MySQL recusou o usuário ou a senha guardados. Digite de novo.")
            self.erro.show()
        self.senha.setFocus()

    def salvar(self):
        usuario = self.usuario.text().strip() or "root"
        senha = self.senha.text()
        try:
            instalacao.testar_acesso(usuario, senha)
        except instalacao.ErroConexao as erro:
            estado = instalacao.situacao(erro)
            if estado == instalacao.SEM_ACESSO:
                self.mostrar_validacao("Usuário ou senha incorretos. Confira e tente de novo.", self.senha)
                self.senha.selectAll()
            elif estado == instalacao.SEM_SERVIDOR:
                self.mostrar_validacao(f"O MySQL não respondeu em {config.BANCO['host']}:{config.BANCO['port']}. "
                                       "Confira se o serviço do MySQL está ligado.", None)
            else:
                self.mostrar_validacao(f"O MySQL recusou a conexão: {erro.args[-1]}", None)
            return
        instalacao.salvar_conexao(usuario, senha)
        self.accept()
