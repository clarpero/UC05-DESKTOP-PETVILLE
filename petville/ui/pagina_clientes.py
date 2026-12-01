"""Clientes: busca (RF01), ficha do tutor (RF06), pets (RF02) e histórico (RN04, RN05, RN06)."""

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from petville import config, formatacao, servicos
from petville.ui.componentes import (
    Cartao,
    Etiqueta,
    LinhaCliente,
    TextoCortado,
    botao,
    etiqueta_status,
    limpar_layout,
    mostrar_erro,
    rotulo,
)
from petville.ui.dialogo_agendamento import DialogoAgendamento
from petville.ui.dialogo_cliente import DialogoCliente, DialogoPet

COLUNAS_HISTORICO = (("Data e hora", 112), ("Pet", 90), ("Serviço", 112), ("Profissional", 130), ("Status", 110),
                     ("Registro", 0))


class CaixaInformacao(QFrame):
    def __init__(self, titulo, valor):
        super().__init__()
        self.setProperty("caixa", True)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(2)
        layout.addWidget(rotulo(titulo, "ajuda"))
        layout.addWidget(TextoCortado(valor, "info_valor"))


class CartaoPet(Cartao):
    def __init__(self, pet, ao_editar):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(3)
        topo = QHBoxLayout()
        topo.addWidget(TextoCortado(pet["nome"], "pet_nome"), 1)
        editar = botao("Editar", "secundario", "pequeno")
        editar.clicked.connect(ao_editar)
        topo.addWidget(editar)
        layout.addLayout(topo)
        especie = f"{formatacao.NOMES_ESPECIE[pet['especie']]} · {formatacao.NOMES_PORTE[pet['porte']]}"
        layout.addWidget(rotulo(especie, "pet_tipo"))
        layout.addWidget(TextoCortado(f"Raça: {pet['raca'] or 'não informada'}", "ajuda"))
        layout.addWidget(TextoCortado(pet["texto_nascimento"], "ajuda"))


class PaginaClientes(QWidget):
    titulo = "Clientes"
    pedir_busca = Signal(str)  # a janela principal coloca o texto na busca do cabeçalho

    def __init__(self, conn, funcionario):
        super().__init__()
        self.conn = conn
        self.funcionario = funcionario
        self.termo = ""
        self.id_selecionado = None
        self.linhas = []

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)
        layout.addWidget(self._montar_lista())
        self.detalhe = Cartao()
        self.lay_detalhe = QVBoxLayout(self.detalhe)
        self.lay_detalhe.setContentsMargins(16, 16, 16, 16)
        self.lay_detalhe.setSpacing(12)
        layout.addWidget(self.detalhe, 1)

    def _montar_lista(self):
        cartao = Cartao()
        cartao.setFixedWidth(380)
        v = QVBoxLayout(cartao)
        v.setContentsMargins(14, 16, 14, 16)
        v.setSpacing(10)

        topo = QHBoxLayout()
        titulos = QVBoxLayout()
        titulos.setSpacing(0)
        titulos.addWidget(rotulo("Clientes", "titulo2"))
        self.lbl_total = rotulo("", "ajuda")
        titulos.addWidget(self.lbl_total)
        topo.addLayout(titulos)
        topo.addStretch()
        novo = botao("+ Novo cliente", "primario", "pequeno")
        novo.clicked.connect(self.novo_cliente)
        topo.addWidget(novo)
        v.addLayout(topo)

        linha_busca = QHBoxLayout()
        self.lbl_busca = rotulo("", "forte")
        linha_busca.addWidget(self.lbl_busca, 1)
        self.limpar = QLabel('<a href="#">Limpar busca</a>')
        self.limpar.linkActivated.connect(lambda _link: self.pedir_busca.emit(""))
        linha_busca.addWidget(self.limpar)
        v.addLayout(linha_busca)
        self.dica = rotulo("A busca procura no nome do tutor, no telefone e no nome do pet. Cada resultado mostra o "
                           "tutor e o telefone, porque vários pets têm o mesmo nome.", "ajuda", quebra=True)
        v.addWidget(self.dica)

        self.lista = QListWidget()
        self.lista.setSpacing(2)
        self.lista.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.lista.currentRowChanged.connect(self._ao_mudar_linha)
        v.addWidget(self.lista, 1)
        return cartao

    # ------------------------------------------------------------ busca e lista

    def definir_termo(self, termo):
        self.termo = (termo or "").strip()

    def atualizar(self):
        try:
            self._preencher_lista()
        except Exception as erro:
            mostrar_erro(self, erro)

    def _preencher_lista(self):
        self.linhas = servicos.buscar_clientes(self.conn, self.termo)
        self.lbl_total.setText(f"{servicos.total_clientes(self.conn)} cadastrados")
        buscando = bool(self.termo)
        resultados = formatacao.plural(len(self.linhas), "resultado", "resultados")
        self.lbl_busca.setText(f"Busca: “{self.termo}” · {resultados}" if buscando
                               else "Todos os clientes, em ordem alfabética")
        self.limpar.setVisible(buscando)
        self.dica.setVisible(buscando)

        self.lista.blockSignals(True)
        self.lista.clear()
        alvo = 0
        for i, linha in enumerate(self.linhas):
            item = QListWidgetItem()
            widget = LinhaCliente(linha)
            item.setSizeHint(QSize(widget.sizeHint().width(), 58))
            self.lista.addItem(item)
            self.lista.setItemWidget(item, widget)
            if linha["id_cliente"] == self.id_selecionado:
                alvo = i
        self.lista.blockSignals(False)
        if self.linhas:
            self.lista.setCurrentRow(alvo)
            self._ao_mudar_linha(alvo)
        else:
            self.id_selecionado = None
            self._mostrar_vazio("Nenhum cliente encontrado. Confira a busca ou cadastre um novo cliente.")

    def _ao_mudar_linha(self, indice):
        for i in range(self.lista.count()):
            widget = self.lista.itemWidget(self.lista.item(i))
            if widget:
                widget.selecionar(i == indice)
        if 0 <= indice < len(self.linhas):
            self.id_selecionado = self.linhas[indice]["id_cliente"]
            self.mostrar_cliente(self.id_selecionado)

    # ------------------------------------------------------------ ficha

    def _mostrar_vazio(self, texto):
        limpar_layout(self.lay_detalhe)
        self.lay_detalhe.addStretch()
        self.lay_detalhe.addWidget(rotulo(texto, "suave", quebra=True, centro=True))
        self.lay_detalhe.addStretch()

    def mostrar_cliente(self, id_cliente):
        try:
            ficha = servicos.ficha_do_cliente(self.conn, id_cliente, config.agora().date())
        except Exception as erro:
            mostrar_erro(self, erro)
            return
        cliente = ficha["cliente"]
        limpar_layout(self.lay_detalhe)

        topo = QHBoxLayout()
        nome = QVBoxLayout()
        nome.setSpacing(6)
        nome.addWidget(rotulo(cliente["nome"], "titulo"))
        etiquetas = QHBoxLayout()
        etiquetas.setSpacing(6)
        etiquetas.addWidget(Etiqueta(formatacao.plural(len(ficha["pets"]), "pet", "pets")))
        if ficha["agendamentos_hoje"]:
            etiquetas.addWidget(Etiqueta(formatacao.plural(ficha["agendamentos_hoje"], "agendamento hoje",
                                                           "agendamentos hoje"), "agendado"))
        if ficha["faltas"]:
            etiquetas.addWidget(Etiqueta(formatacao.plural(ficha["faltas"], "falta", "faltas")
                                         + " nos últimos 90 dias", "faltou"))
        etiquetas.addStretch()
        nome.addLayout(etiquetas)
        topo.addLayout(nome, 1)
        editar = botao("Editar dados", "secundario")
        editar.clicked.connect(lambda: self.editar_cliente(cliente))
        agendar = botao("+ Novo agendamento")
        agendar.clicked.connect(lambda: self.novo_agendamento(cliente))
        topo.addWidget(editar)
        topo.addWidget(agendar)
        self.lay_detalhe.addLayout(topo)

        dados = QHBoxLayout()
        dados.setSpacing(12)
        dados.addWidget(CaixaInformacao("Telefone", formatacao.telefone(cliente["telefone"])))
        dados.addWidget(CaixaInformacao("CPF (opcional)", formatacao.cpf_mascarado(cliente["cpf"])))
        dados.addWidget(CaixaInformacao("E-mail (opcional)", cliente["email"] or "não informado"))
        self.lay_detalhe.addLayout(dados)

        cabecalho_pets = QHBoxLayout()
        cabecalho_pets.addWidget(rotulo(f"Pets ({len(ficha['pets'])})", "secao"))
        cabecalho_pets.addWidget(rotulo("Cada pet pertence a um único tutor.", "ajuda"))
        cabecalho_pets.addStretch()
        adicionar = botao("+ Adicionar pet", "secundario", "pequeno")
        adicionar.clicked.connect(lambda: self.adicionar_pet(cliente))
        cabecalho_pets.addWidget(adicionar)
        self.lay_detalhe.addLayout(cabecalho_pets)
        grade = QGridLayout()
        grade.setSpacing(12)
        colunas = max(1, min(4, len(ficha["pets"])))
        for i, pet in enumerate(ficha["pets"]):
            grade.addWidget(CartaoPet(pet, lambda _=False, p=pet: self.editar_pet(cliente, p)), i // 4, i % 4)
        for c in range(colunas):
            grade.setColumnStretch(c, 1)
        if not ficha["pets"]:
            grade.addWidget(rotulo("Nenhum pet cadastrado.", "ajuda"), 0, 0)
        self.lay_detalhe.addLayout(grade)

        cabecalho_hist = QHBoxLayout()
        cabecalho_hist.addWidget(rotulo("Histórico de atendimentos", "secao"))
        cabecalho_hist.addWidget(rotulo("Nada é apagado: faltas, remarcações e cancelamentos ficam registrados.",
                                        "ajuda"))
        cabecalho_hist.addStretch()
        self.lay_detalhe.addLayout(cabecalho_hist)
        self.lay_detalhe.addWidget(self._tabela_historico(ficha["historico"]), 1)

    def _tabela_historico(self, historico):
        tabela = QTableWidget(len(historico), len(COLUNAS_HISTORICO))
        tabela.setObjectName("historico")
        tabela.setHorizontalHeaderLabels([c[0] for c in COLUNAS_HISTORICO])
        tabela.verticalHeader().hide()
        tabela.verticalHeader().setDefaultSectionSize(32)
        tabela.setShowGrid(False)
        tabela.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        tabela.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        tabela.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        cabecalho = tabela.horizontalHeader()
        cabecalho.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        for i, (_titulo, largura) in enumerate(COLUNAS_HISTORICO):
            if largura:
                cabecalho.setSectionResizeMode(i, QHeaderView.ResizeMode.Fixed)
                cabecalho.resizeSection(i, largura)
            else:
                cabecalho.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)
        for linha, h in enumerate(historico):
            valores = (f"{formatacao.dia_mes(h['data_hora_inicio'])} {formatacao.hora(h['data_hora_inicio'])}",
                       h["pet"], h["servico"], h["profissional"])
            for coluna, valor in enumerate(valores):
                tabela.setItem(linha, coluna, QTableWidgetItem(valor))
            caixa = QWidget()
            caixa_layout = QHBoxLayout(caixa)
            caixa_layout.setContentsMargins(8, 0, 0, 0)
            caixa_layout.addWidget(etiqueta_status(h["status"]))
            caixa_layout.addStretch()
            tabela.setCellWidget(linha, 4, caixa)
            registro = QTableWidgetItem(h["registro"])
            registro.setToolTip(h["registro"])
            tabela.setItem(linha, 5, registro)
        return tabela

    # ------------------------------------------------------------ ações

    def novo_agendamento(self, cliente):
        """RF03: agendamento já com o cliente da ficha; depois, a ficha mostra o horário novo."""
        dialogo = DialogoAgendamento(self.conn, self.funcionario, self, cliente=cliente)
        if dialogo.exec():
            self.mostrar_cliente(cliente["id_cliente"])

    def novo_cliente(self):
        dialogo = DialogoCliente(self.conn, self)
        if dialogo.exec():
            self.id_selecionado = dialogo.id_cliente
            self.pedir_busca.emit(dialogo.nome_cliente)  # mostra o cliente novo na lista

    def adicionar_pet(self, cliente):
        if DialogoPet(self.conn, cliente, self).exec():
            self.mostrar_cliente(cliente["id_cliente"])
            self._preencher_lista()

    def editar_cliente(self, cliente):
        """RF06: os dados do tutor. A lista e a ficha mostram o que mudou."""
        dialogo = DialogoCliente(self.conn, self, cliente=cliente)
        if dialogo.exec():
            self.id_selecionado = cliente["id_cliente"]
            self._preencher_lista()
            if all(linha["id_cliente"] != cliente["id_cliente"] for linha in self.linhas):
                self.pedir_busca.emit(dialogo.nome_cliente)  # o nome mudou e saiu da busca atual

    def editar_pet(self, cliente, pet):
        if DialogoPet(self.conn, cliente, self, pet=pet).exec():
            self.id_selecionado = cliente["id_cliente"]
            self._preencher_lista()
