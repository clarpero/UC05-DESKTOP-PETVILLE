"""Cadastro e edição de funcionário: só o líder faz; só pode haver um líder, e ele precisa ser atendente.

Na edição, a senha em branco mantém a atual (preenchida, redefine a senha de quem
esqueceu) e marcar "Líder da recepção" num atendente passa a liderança para ele.
"""

from PySide6.QtWidgets import QCheckBox, QFrame, QLineEdit, QVBoxLayout

from petville import servicos
from petville.erros import ErroRegra, ErroValidacao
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
    """Novo funcionário ou, com `alvo`, a edição do cadastro (e a troca de líder)."""

    def __init__(self, conn, responsavel, pai=None, alvo=None):
        super().__init__("Editar funcionário" if alvo else "Novo funcionário", 560, pai)
        self.conn = conn
        self.responsavel = responsavel
        self.alvo = alvo
        self.passou_lideranca = False
        lp = self.layout_principal
        if alvo:
            lp.addWidget(rotulo("Campos com * são obrigatórios. Só o líder da recepção edita funcionários.",
                                "ajuda", quebra=True))
        else:
            lp.addWidget(rotulo("Campos com * são obrigatórios. Só o líder da recepção faz este cadastro. "
                                "O funcionário começa como ativo.", "ajuda", quebra=True))

        self.nome = QLineEdit()
        self.nome.setPlaceholderText("Ex.: Juliana Costa")
        self.email = QLineEdit()
        self.email.setPlaceholderText("nome@exemplo.com")
        self.funcao = SeletorOpcoes([("atendente", "Atendente"), ("tosador", "Tosador"),
                                     ("veterinario", "Veterinário")])
        self.senha = CampoSenha("Deixe em branco para manter a senha atual" if alvo else "Mínimo de 8 caracteres")
        for campo in (self.nome, self.email, self.senha):
            campo.textEdited.connect(lambda _t, c=campo: marcar_erro(c, False))

        lp.addWidget(CampoRotulado("Nome completo *", self.nome))
        lp.addWidget(CampoRotulado("E-mail de acesso *", self.email,
                                   "Usado para entrar no sistema. Não pode repetir o e-mail de outro funcionário."))
        self.campo_funcao = CampoRotulado("Função *", self.funcao, AJUDA_FUNCAO[None])
        lp.addWidget(self.campo_funcao)
        if alvo:
            lp.addWidget(CampoRotulado("Nova senha (opcional)", self.senha,
                                       "Para quem esqueceu a senha: mínimo de 8 caracteres. Entregue a senha nova à "
                                       "pessoa pessoalmente."))
        else:
            lp.addWidget(CampoRotulado("Senha inicial *", self.senha,
                                       "Mínimo de 8 caracteres. Entregue a senha ao funcionário pessoalmente."))

        caixa = QFrame()
        caixa.setProperty("caixa", True)
        caixa_layout = QVBoxLayout(caixa)
        caixa_layout.setContentsMargins(12, 10, 12, 10)
        caixa_layout.setSpacing(4)
        self.lider = QCheckBox("Líder da recepção")
        self.lider_atual = servicos.lider_atual(conn)
        self.ajuda_lider = rotulo("", "ajuda", quebra=True)
        caixa_layout.addWidget(self.lider)
        caixa_layout.addWidget(self.ajuda_lider)
        lp.addWidget(caixa)

        if alvo:
            self.nome.setText(alvo["nome"])
            self.email.setText(alvo["email"])
            self.funcao.marcar(alvo["funcao"])
            self.lider.setChecked(bool(alvo["lider"]))
        self._ao_mudar_funcao(self.funcao.valor())
        self.funcao.mudou.connect(self._ao_mudar_funcao)
        self.lider.toggled.connect(lambda _m: self._ao_mudar_funcao(self.funcao.valor()))

        self.fechar_formulario("Salvar alterações" if alvo else "Salvar funcionário")

    def _ao_mudar_funcao(self, funcao):
        marcar_erro(self.funcao, False)
        self.campo_funcao.ajuda.setText(AJUDA_FUNCAO[funcao])
        if self.alvo and self.alvo["lider"]:
            # o líder continua líder: a troca é feita marcando o novo líder no cadastro dele
            self.funcao.setEnabled(False)
            self.lider.setEnabled(False)
            self.campo_funcao.ajuda.setText("O líder precisa ser atendente. Para mudar a função, passe a liderança "
                                            "antes.")
            self.ajuda_lider.setText(f"{self.alvo['nome']} é o líder. Para trocar, edite o novo líder (um atendente "
                                     "ativo) e marque esta opção.")
        else:
            ativo = self.alvo is None or bool(self.alvo["ativo"])
            pode_ser_lider = funcao == "atendente" and ativo and (self.alvo is not None or self.lider_atual is None)
            self.lider.setEnabled(pode_ser_lider)
            if not pode_ser_lider:
                self.lider.setChecked(False)
            self.ajuda_lider.setText(self._texto_lider(funcao, ativo))
        if self.isVisible():
            self.ajustar_altura()

    def _texto_lider(self, funcao, ativo):
        lider = self.lider_atual
        if self.alvo is None:
            if lider:
                return f"Já existe um líder: {lider['nome']}. Só pode haver um, e ele precisa ser atendente."
            return "Só pode haver um líder, e ele precisa ser atendente."
        if not ativo:
            return "Só um atendente ativo pode ser líder. Reative o cadastro antes."
        if funcao != "atendente":
            return "Só pode haver um líder, e ele precisa ser atendente."
        if self.lider.isChecked() and lider:
            return (f"Ao salvar, a liderança passa de {lider['nome']} para {self.alvo['nome']}. "
                    f"{lider['nome']} continua como atendente.")
        quem = f"Hoje o líder é {lider['nome']}. " if lider else ""
        return quem + "Marque para passar a liderança para este atendente. Só pode haver um líder."

    def salvar(self):
        dados = {"nome": self.nome.text(), "email": self.email.text(), "funcao": self.funcao.valor(),
                 "senha": self.senha.text(), "lider": self.lider.isChecked()}
        try:
            if self.alvo:
                self.passou_lideranca = servicos.editar_funcionario(self.conn, self.alvo["id_funcionario"], dados,
                                                                    self.responsavel)
            else:
                servicos.cadastrar_funcionario(self.conn, dados, self.responsavel)
        except ErroValidacao as erro:
            campos = {"nome": self.nome, "email": self.email, "funcao": self.funcao, "senha": self.senha}
            self.mostrar_validacao(erro, campos.get(erro.campo))
            return
        except ErroRegra as erro:
            self.mostrar_validacao(erro, None)
            return
        except Exception as erro:
            mostrar_erro(self, erro)
            return
        self.accept()
