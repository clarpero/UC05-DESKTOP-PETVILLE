"""Cadastro de funcionário: só o líder faz; só pode haver um líder, e ele precisa ser atendente."""

from PySide6.QtWidgets import QCheckBox, QFrame, QLineEdit, QVBoxLayout

from petville import servicos
from petville.erros import ErroValidacao
from petville.ui.componentes import (
    CampoRotulado,
    CampoSenha,
    JanelaFormulario,
    SeletorOpcoes,
    marcar_erro,
    mostrar_erro,
    rotulo,
)

AJUDA_FUNCAO = {
    None: "Tosadores recebem agendamentos de banho e tosa. O veterinário fica cadastrado, mas não recebe "
          "agendamentos no MVP.",
    "atendente": "Atendentes agendam, confirmam horários e registram faltas.",
    "tosador": "Tosadores recebem agendamentos de banho e tosa.",
    "veterinario": "O veterinário fica cadastrado, mas não recebe agendamentos no MVP.",
}


class DialogoFuncionario(JanelaFormulario):
    def __init__(self, conn, responsavel, pai=None):
        super().__init__("Novo funcionário", 560, pai)
        self.conn = conn
        self.responsavel = responsavel
        lp = self.layout_principal
        lp.addWidget(rotulo("Campos com * são obrigatórios. Só o líder da recepção faz este cadastro. "
                            "O funcionário começa como ativo.", "ajuda", quebra=True))

        self.nome = QLineEdit()
        self.nome.setPlaceholderText("Ex.: Juliana Costa")
        self.email = QLineEdit()
        self.email.setPlaceholderText("nome@exemplo.com")
        self.funcao = SeletorOpcoes([("atendente", "Atendente"), ("tosador", "Tosador"),
                                     ("veterinario", "Veterinário")])
        self.senha = CampoSenha("Mínimo de 8 caracteres")
        for campo in (self.nome, self.email, self.senha):
            campo.textEdited.connect(lambda _t, c=campo: marcar_erro(c, False))

        lp.addWidget(CampoRotulado("Nome completo *", self.nome))
        lp.addWidget(CampoRotulado("E-mail de acesso *", self.email,
                                   "Usado para entrar no sistema. Não pode repetir o e-mail de outro funcionário."))
        self.campo_funcao = CampoRotulado("Função *", self.funcao, AJUDA_FUNCAO[None])
        lp.addWidget(self.campo_funcao)
        lp.addWidget(CampoRotulado("Senha inicial *", self.senha,
                                   "Mínimo de 8 caracteres. Entregue a senha ao funcionário pessoalmente."))

        caixa = QFrame()
        caixa.setProperty("caixa", True)
        caixa_layout = QVBoxLayout(caixa)
        caixa_layout.setContentsMargins(12, 10, 12, 10)
        caixa_layout.setSpacing(4)
        self.lider = QCheckBox("Líder da recepção")
        lider = servicos.lider_atual(conn)
        self._existe_lider = lider is not None
        self.ajuda_lider = rotulo("", "ajuda", quebra=True)
        if lider:
            self.ajuda_lider.setText(f"Já existe um líder: {lider['nome']}. Só pode haver um, e ele precisa ser "
                                     "atendente.")
        else:
            self.ajuda_lider.setText("Só pode haver um líder, e ele precisa ser atendente.")
        caixa_layout.addWidget(self.lider)
        caixa_layout.addWidget(self.ajuda_lider)
        lp.addWidget(caixa)
        self._ao_mudar_funcao(None)
        self.funcao.mudou.connect(self._ao_mudar_funcao)

        self.fechar_formulario("Salvar funcionário")

    def _ao_mudar_funcao(self, funcao):
        marcar_erro(self.funcao, False)
        self.campo_funcao.ajuda.setText(AJUDA_FUNCAO[funcao])
        pode_ser_lider = funcao == "atendente" and not self._existe_lider
        self.lider.setEnabled(pode_ser_lider)
        if not pode_ser_lider:
            self.lider.setChecked(False)
        if self.isVisible():
            self.ajustar_altura()

    def salvar(self):
        dados = {"nome": self.nome.text(), "email": self.email.text(), "funcao": self.funcao.valor(),
                 "senha": self.senha.text(), "lider": self.lider.isChecked()}
        try:
            servicos.cadastrar_funcionario(self.conn, dados, self.responsavel)
        except ErroValidacao as erro:
            campos = {"nome": self.nome, "email": self.email, "funcao": self.funcao, "senha": self.senha}
            self.mostrar_validacao(erro, campos.get(erro.campo))
            return
        except Exception as erro:
            mostrar_erro(self, erro)
            return
        self.accept()
