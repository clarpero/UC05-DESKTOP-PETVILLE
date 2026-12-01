"""Peças de tela reaproveitadas em todo o PetVille.

São as mesmas peças do protótipo no Figma (componentes "Botão", "Campo",
"Opção", "Badge de status"...), feitas com widgets do Qt.
"""

import logging
from datetime import timedelta

from PySide6.QtCore import QLocale, Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QButtonGroup,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from petville import formatacao
from petville.erros import ErroPetVille
from petville.formatacao import NOMES_STATUS
from petville.ui import PASTA_ICONES
from petville.ui.tema import TOKENS

log = logging.getLogger(__name__)


def icone(nome):
    return QIcon(str(PASTA_ICONES / f"{nome}.svg"))


def polir(widget):
    """Reaplica o estilo depois de mudar uma propriedade usada no QSS."""
    widget.style().unpolish(widget)
    widget.style().polish(widget)


def marcar_erro(widget, erro=True):
    widget.setProperty("erro", erro)
    polir(widget)
    for filho in widget.findChildren(QPushButton):  # seletor de opções
        filho.setProperty("erro", erro)
        polir(filho)


def rotulo(texto, papel=None, quebra=False, centro=False):
    label = QLabel(texto)
    if papel:
        label.setProperty("papel", papel)
    label.setWordWrap(quebra)
    if centro:
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    return label


def botao(texto, tipo="primario", tamanho=None):
    b = QPushButton(texto)
    if tipo:
        b.setProperty("tipo", tipo)
    if tamanho:
        b.setProperty("tamanho", tamanho)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    return b


def botao_icone(nome_icone, dica):
    b = QPushButton()
    b.setProperty("icone", True)
    b.setIcon(icone(nome_icone))
    b.setToolTip(dica)
    b.setAccessibleName(dica)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    return b


def separador():
    linha = QFrame()
    linha.setProperty("separador", True)
    return linha


def limpar_layout(layout):
    while layout.count():
        item = layout.takeAt(0)
        if item.widget():
            item.widget().hide()  # some da tela já; o Qt apaga o objeto depois
            item.widget().deleteLater()
        elif item.layout():
            limpar_layout(item.layout())


class Cartao(QFrame):
    """Superfície branca com borda e cantos arredondados."""

    def __init__(self, propriedade="cartao"):
        super().__init__()
        self.setProperty(propriedade, True)


class Etiqueta(QLabel):
    """Badge: amarelo, ou a cor de um status (RN05)."""

    def __init__(self, texto, tipo="amarelo"):
        super().__init__(texto)
        self.setProperty("etiqueta", True)
        self.setProperty("badge", tipo)
        self.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)


def etiqueta_status(status):
    return Etiqueta(NOMES_STATUS[status], status)


class Avatar(QLabel):
    """Círculo amarelo com as iniciais da pessoa."""

    def __init__(self, iniciais, tamanho=36):
        super().__init__(iniciais)
        self.setFixedSize(tamanho, tamanho)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet(
            f"background-color: {TOKENS['amarelo']}; color: {TOKENS['marrom_900']};"
            f"border-radius: {tamanho // 2}px; font-weight: 800; font-size: {12 if tamanho <= 32 else 13}px;"
        )


class TextoCortado(QLabel):
    """Texto de uma linha que termina em "…" quando não cabe (o texto inteiro vai na dica)."""

    def __init__(self, texto="", papel=None):
        super().__init__()
        self._texto = texto
        if papel:
            self.setProperty("papel", papel)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.setMinimumWidth(20)
        super().setText(texto)

    def setText(self, texto):  # noqa: N802 (nome do Qt)
        self._texto = texto
        self._cortar()

    def resizeEvent(self, evento):  # noqa: N802
        super().resizeEvent(evento)
        self._cortar()

    def _cortar(self):
        cortado = self.fontMetrics().elidedText(self._texto, Qt.TextElideMode.ElideRight, max(self.width(), 20))
        super().setText(cortado)
        self.setToolTip(self._texto if cortado != self._texto else "")


class LinhaCliente(QFrame):
    """Uma linha da lista de clientes: avatar, nome, telefone (ou o pet encontrado) e faltas."""

    def __init__(self, linha):
        super().__init__()
        self.setProperty("linha_cliente", True)
        self.setProperty("selecionada", False)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(10)
        layout.addWidget(Avatar(formatacao.iniciais(linha["nome"])))
        textos = QVBoxLayout()
        textos.setSpacing(1)
        textos.addWidget(TextoCortado(linha["nome"], "nome_lista"))
        textos.addWidget(TextoCortado(linha["detalhe"], "ajuda"))
        layout.addLayout(textos, 1)
        if linha["faltas"]:
            layout.addWidget(Etiqueta(formatacao.plural(linha["faltas"], "falta", "faltas"), "faltou"))

    def selecionar(self, marcado):
        self.setProperty("selecionada", marcado)
        polir(self)


class CampoRotulado(QWidget):
    """Rótulo em cima, campo embaixo e, se precisar, uma ajuda curta."""

    def __init__(self, texto, campo, ajuda=None):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        self.rotulo = rotulo(texto, "rotulo")
        if isinstance(campo, QLineEdit):
            self.rotulo.setBuddy(campo)
        layout.addWidget(self.rotulo)
        layout.addWidget(campo)
        self.ajuda = rotulo(ajuda or "", "ajuda", quebra=True)
        self.ajuda.setVisible(bool(ajuda))
        layout.addWidget(self.ajuda)


class CampoSenha(QLineEdit):
    """Campo de senha com o olho para mostrar ou esconder o que foi digitado."""

    def __init__(self, dica=""):
        super().__init__()
        self.setPlaceholderText(dica)
        self.setEchoMode(QLineEdit.EchoMode.Password)
        self._acao = self.addAction(icone("olho"), QLineEdit.ActionPosition.TrailingPosition)
        self._acao.setToolTip("Mostrar senha")
        self._acao.triggered.connect(self._alternar)

    def _alternar(self):
        escondida = self.echoMode() == QLineEdit.EchoMode.Password
        self.setEchoMode(QLineEdit.EchoMode.Normal if escondida else QLineEdit.EchoMode.Password)
        self._acao.setIcon(icone("olho_fechado" if escondida else "olho"))
        self._acao.setToolTip("Esconder senha" if escondida else "Mostrar senha")


class SeletorOpcoes(QWidget):
    """Botões lado a lado em que só um fica marcado (espécie, porte, função)."""

    mudou = Signal(object)  # o valor da opção: texto (espécie, porte) ou número (id do pet, do tosador)

    def __init__(self, opcoes, selecionado=None):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        self._grupo = QButtonGroup(self)
        self._grupo.setExclusive(True)
        self._botoes = {}
        for valor, texto in opcoes:
            b = QPushButton(texto)
            b.setProperty("opcao", True)
            b.setCheckable(True)
            b.setMinimumHeight(40)  # mesma altura dos campos de texto
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.toggled.connect(lambda marcado, v=valor: marcado and self.mudou.emit(v))
            self._grupo.addButton(b)
            self._botoes[valor] = b
            layout.addWidget(b)
        layout.addStretch()
        if selecionado:
            self._botoes[selecionado].setChecked(True)

    @property
    def botoes(self):
        """Os botões de cada opção, pelo valor (para dica, ou para marcar um deles)."""
        return self._botoes

    def valor(self):
        for valor, b in self._botoes.items():
            if b.isChecked():
                return valor
        return None

    def marcar(self, valor):
        if valor in self._botoes:
            self._botoes[valor].setChecked(True)

    def focar(self):
        next(iter(self._botoes.values())).setFocus()


class SeletorDia(QWidget):
    """O dia com as setas < e >. Não volta para antes de `minimo` (hoje, nas janelas de agendar)."""

    mudou = Signal(object)  # o dia novo (date)
    _LOCAL = QLocale(QLocale.Language.Portuguese, QLocale.Country.Brazil)

    def __init__(self, dia, minimo):
        super().__init__()
        self.minimo = minimo
        self.dia = max(dia, minimo)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        self.anterior = botao_icone("seta_esquerda", "Dia anterior")
        self.anterior.clicked.connect(lambda: self.mudar(-1))
        proximo = botao_icone("seta_direita", "Próximo dia")
        proximo.clicked.connect(lambda: self.mudar(1))
        self.rotulo = rotulo("", "forte")
        layout.addWidget(self.anterior)
        layout.addWidget(self.rotulo, 1, Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(proximo)
        self._mostrar()

    def mudar(self, dias):
        self.dia = max(self.dia + timedelta(days=dias), self.minimo)
        self._mostrar()
        self.mudou.emit(self.dia)

    def _mostrar(self):
        texto = self._LOCAL.toString(self.dia, "dddd, d 'de' MMMM")
        self.rotulo.setText(("Hoje, " + texto) if self.dia == self.minimo else texto[0].upper() + texto[1:])
        self.anterior.setEnabled(self.dia > self.minimo)


class JanelaFormulario(QDialog):
    """Janela de formulário: aviso de obrigatórios, conteúdo, erro e botões na ordem do Windows."""

    def __init__(self, titulo, largura, pai=None):
        super().__init__(pai)
        self.setWindowTitle(titulo)
        self.setObjectName("formulario")
        self.setModal(True)
        self.setFixedWidth(largura)
        self.layout_principal = QVBoxLayout(self)
        self.layout_principal.setContentsMargins(24, 20, 24, 20)
        self.layout_principal.setSpacing(14)
        self.erro = rotulo("", "erro", quebra=True)
        self.erro.hide()

    def showEvent(self, evento):  # noqa: N802
        super().showEvent(evento)
        self.ajustar_altura()

    def ajustar_altura(self):
        """Os textos de ajuda quebram linha, então a altura certa depende da largura fixa da janela."""
        layout = self.layout_principal
        if layout.hasHeightForWidth():
            altura = layout.totalHeightForWidth(self.width())
        else:
            altura = self.sizeHint().height()
        self.resize(self.width(), max(altura, self.minimumSizeHint().height()))

    def fechar_formulario(self, texto_salvar):
        self.layout_principal.addWidget(self.erro)
        rodape = QHBoxLayout()
        rodape.addStretch()
        salvar = botao(texto_salvar)
        salvar.setDefault(True)
        salvar.clicked.connect(self.salvar)
        cancelar = botao("Cancelar", "secundario")
        cancelar.clicked.connect(self.reject)
        rodape.addWidget(salvar)
        rodape.addWidget(cancelar)
        self.layout_principal.addLayout(rodape)

    def mostrar_validacao(self, erro, widget):
        self.erro.setText(str(erro))
        self.erro.show()
        self.ajustar_altura()
        if widget is not None:
            marcar_erro(widget, True)
            if isinstance(widget, SeletorOpcoes):
                widget.focar()
            else:
                widget.setFocus()

    def salvar(self):
        raise NotImplementedError


def aviso_proxima_etapa(pai, recurso):
    QMessageBox.information(pai, "Próxima etapa", f"{recurso} entra na próxima etapa do projeto.")


def mostrar_erro(pai, erro):
    """Erros previstos mostram a mensagem; os inesperados vão para o log."""
    if isinstance(erro, ErroPetVille):
        QMessageBox.warning(pai, "Atenção", str(erro))
        return
    log.exception("Erro inesperado", exc_info=erro)
    QMessageBox.critical(pai, "PetVille", "Aconteceu um erro inesperado. O detalhe técnico foi salvo em petville.log.")
