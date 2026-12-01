"""Cadastro de cliente com os pets (RF06, RF02, RN01), pet novo e as edições dos dois.

As janelas de editar são as mesmas do cadastro, já preenchidas: as regras dos campos
são as mesmas (validacao.cliente e validacao.pet).
"""

from PySide6.QtCore import QTimer, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLineEdit,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from petville import config, servicos, validacao
from petville.erros import ErroValidacao
from petville.ui.componentes import (
    CampoRotulado,
    JanelaFormulario,
    SeletorOpcoes,
    botao,
    marcar_erro,
    mostrar_erro,
    rotulo,
)


def _campo(dica, mascara=None):
    campo = QLineEdit()
    if mascara:
        campo.setInputMask(mascara)  # a máscara já mostra o formato esperado
    else:
        campo.setPlaceholderText(dica)
    campo.textEdited.connect(lambda _texto: marcar_erro(campo, False))
    return campo


class FormularioPet(QFrame):
    """Bloco com os dados de um pet. O formulário de cliente pode ter vários."""

    remover = Signal(object)

    def __init__(self, numero, removivel=False):
        super().__init__()
        self.setProperty("caixa", True)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 14)
        layout.setSpacing(10)

        topo = QHBoxLayout()
        self.titulo = rotulo(f"Pet {numero}", "subsecao")
        topo.addWidget(self.titulo)
        topo.addStretch()
        if removivel:
            tirar = botao("Remover", "perigo", "pequeno")
            tirar.clicked.connect(lambda: self.remover.emit(self))
            topo.addWidget(tirar)
        layout.addLayout(topo)

        self.nome = _campo("Ex.: Thor")
        self.especie = SeletorOpcoes([("cao", "Cão"), ("gato", "Gato")], "cao")
        self.porte = SeletorOpcoes([("pequeno", "Pequeno"), ("medio", "Médio"), ("grande", "Grande")])
        self.raca = _campo("Ex.: Shih Tzu")
        self.nascimento = _campo("dd/mm/aaaa", "00/00/0000;_")
        self.nascimento.setFixedWidth(150)
        self.porte.mudou.connect(lambda _v: marcar_erro(self.porte, False))

        grade = QGridLayout()
        grade.setHorizontalSpacing(12)
        grade.setVerticalSpacing(10)
        grade.addWidget(CampoRotulado("Nome do pet *", self.nome), 0, 0, 1, 2)
        grade.addWidget(CampoRotulado("Espécie *", self.especie), 0, 2)
        grade.addWidget(CampoRotulado("Porte *", self.porte), 1, 0)
        grade.addWidget(CampoRotulado("Raça (opcional)", self.raca), 1, 1)
        grade.addWidget(CampoRotulado("Nascimento (opcional)", self.nascimento), 1, 2)
        grade.setColumnStretch(1, 1)
        layout.addLayout(grade)

    def numerar(self, numero):
        self.titulo.setText(f"Pet {numero}")

    def preencher(self, pet):
        """Edição: os campos já vêm com os dados do pet."""
        self.nome.setText(pet["nome"])
        self.especie.marcar(pet["especie"])
        self.porte.marcar(pet["porte"])
        self.raca.setText(pet["raca"] or "")
        if pet["data_nascimento"]:
            self.nascimento.setText(pet["data_nascimento"].strftime("%d/%m/%Y"))

    def dados(self):
        return {"nome": self.nome.text(), "especie": self.especie.valor(), "porte": self.porte.valor(),
                "raca": self.raca.text(), "data_nascimento": self.nascimento.text()}

    def vazio(self):
        return not (self.nome.text().strip() or self.raca.text().strip() or self.porte.valor()
                    or validacao.so_digitos(self.nascimento.text()))

    def campo(self, nome):
        return {"nome": self.nome, "especie": self.especie, "porte": self.porte, "raca": self.raca,
                "data_nascimento": self.nascimento}[nome]


class DialogoCliente(JanelaFormulario):
    """Novo cliente (com os pets) ou, com `cliente`, a edição dos dados do tutor."""

    def __init__(self, conn, pai=None, cliente=None):
        super().__init__("Editar cliente" if cliente else "Novo cliente", 720, pai)
        self.conn = conn
        self.editando = cliente
        self.id_cliente = cliente["id_cliente"] if cliente else None
        self.nome_cliente = ""
        self.pets = []
        lp = self.layout_principal
        lp.addWidget(rotulo("Campos com * são obrigatórios. O telefone é a principal forma de busca e de contato.",
                            "ajuda", quebra=True))

        lp.addWidget(rotulo("Dados do tutor", "subsecao"))
        self.nome = _campo("Ex.: Maria da Silva")
        self.telefone = _campo("", "(00) 00000-0000;_")
        self.telefone.setFixedWidth(220)
        self.cpf = _campo("", "000.000.000-00;_")
        self.email = _campo("nome@exemplo.com")
        grade = QGridLayout()
        grade.setHorizontalSpacing(12)
        grade.setVerticalSpacing(10)
        grade.addWidget(CampoRotulado("Nome completo *", self.nome), 0, 0)
        grade.addWidget(CampoRotulado("Telefone *", self.telefone), 0, 1)
        dupla = QHBoxLayout()
        dupla.setSpacing(12)
        dupla.addWidget(CampoRotulado("CPF (opcional)", self.cpf))
        dupla.addWidget(CampoRotulado("E-mail (opcional)", self.email))
        grade.addLayout(dupla, 1, 0, 1, 2)
        lp.addLayout(grade)

        if cliente:
            self.nome.setText(cliente["nome"])
            self.telefone.setText(cliente["telefone"])
            self.cpf.setText(cliente["cpf"] or "")
            self.email.setText(cliente["email"] or "")
            lp.addWidget(rotulo("Os pets são editados na ficha do cliente, no botão Editar de cada pet.", "ajuda"))
            self.fechar_formulario("Salvar alterações")
            return

        cabecalho_pets = QHBoxLayout()
        cabecalho_pets.addWidget(rotulo("Pets do tutor", "subsecao"))
        cabecalho_pets.addWidget(rotulo("Cada pet fica vinculado a este tutor. O agendamento é feito por pet.",
                                        "ajuda"))
        cabecalho_pets.addStretch()
        lp.addLayout(cabecalho_pets)

        self.area = QScrollArea()
        self.area.setWidgetResizable(True)
        self.area.setFrameShape(QFrame.Shape.NoFrame)
        lista = QWidget()
        self.lay_pets = QVBoxLayout(lista)
        self.lay_pets.setContentsMargins(0, 0, 0, 0)
        self.lay_pets.setSpacing(10)
        self.lay_pets.addStretch()
        self.area.setWidget(lista)
        lp.addWidget(self.area)

        mais = botao("+ Adicionar outro pet", "secundario", "pequeno")
        mais.clicked.connect(self.adicionar_pet)
        linha_mais = QHBoxLayout()
        linha_mais.addWidget(mais)
        linha_mais.addStretch()
        lp.addLayout(linha_mais)

        self.adicionar_pet()
        self.fechar_formulario("Salvar cliente")

    def adicionar_pet(self):
        formulario = FormularioPet(len(self.pets) + 1, removivel=bool(self.pets))
        formulario.remover.connect(self.remover_pet)
        self.pets.append(formulario)
        self.lay_pets.insertWidget(self.lay_pets.count() - 1, formulario)
        self._ajustar_area()
        if len(self.pets) > 1:
            formulario.nome.setFocus()
            QTimer.singleShot(0, lambda: self.area.ensureWidgetVisible(formulario))

    def remover_pet(self, formulario):
        self.pets.remove(formulario)
        formulario.deleteLater()
        for numero, f in enumerate(self.pets, start=1):
            f.numerar(numero)
        self._ajustar_area()

    def _ajustar_area(self):
        # Um pet aparece inteiro; com mais de um, a área rola em vez de crescer além da tela.
        altura = self.pets[0].sizeHint().height() if self.pets else 0
        self.area.setFixedHeight(altura + (40 if len(self.pets) > 1 else 0))

    def salvar(self):
        preenchidos = [f for f in self.pets if not f.vazio()]
        dados = {"nome": self.nome.text(), "telefone": self.telefone.text(), "cpf": self.cpf.text(),
                 "email": self.email.text()}
        try:
            if self.editando:
                servicos.editar_cliente(self.conn, self.id_cliente, dados)
            else:
                self.id_cliente = servicos.cadastrar_cliente(self.conn, dados, [f.dados() for f in preenchidos],
                                                             config.agora().date())
        except ErroValidacao as erro:
            self.mostrar_validacao(erro, self._widget_do_campo(erro.campo, preenchidos))
            return
        except Exception as erro:
            mostrar_erro(self, erro)
            return
        self.nome_cliente = " ".join(self.nome.text().split())
        self.accept()

    def _widget_do_campo(self, campo, preenchidos):
        if campo.startswith("pet"):
            indice, nome = campo[3:].split(".")
            return preenchidos[int(indice)].campo(nome)
        return {"nome": self.nome, "telefone": self.telefone, "cpf": self.cpf, "email": self.email}.get(campo)


class DialogoPet(JanelaFormulario):
    """Adiciona um pet a um cliente que já existe (RN01: o pet já nasce com dono) ou, com `pet`, edita."""

    def __init__(self, conn, cliente, pai=None, pet=None):
        titulo = f"Editar pet de {cliente['nome']}" if pet else f"Novo pet de {cliente['nome']}"
        super().__init__(titulo, 640, pai)
        self.conn = conn
        self.cliente = cliente
        self.pet = pet
        self.layout_principal.addWidget(rotulo("Campos com * são obrigatórios.", "ajuda"))
        self.formulario = FormularioPet(1)
        self.formulario.titulo.setText(f"Tutor: {cliente['nome']}")
        if pet:
            self.formulario.preencher(pet)
        self.layout_principal.addWidget(self.formulario)
        self.fechar_formulario("Salvar alterações" if pet else "Salvar pet")

    def salvar(self):
        try:
            if self.pet:
                servicos.editar_pet(self.conn, self.pet["id_pet"], self.formulario.dados(), config.agora().date())
            else:
                servicos.adicionar_pet(self.conn, self.cliente["id_cliente"], self.formulario.dados(),
                                       config.agora().date())
        except ErroValidacao as erro:
            self.mostrar_validacao(erro, self.formulario.campo(erro.campo.split(".")[-1]))
            return
        except Exception as erro:
            mostrar_erro(self, erro)
            return
        self.accept()
