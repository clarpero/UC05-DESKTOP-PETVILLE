"""O estilo é gerado sem marcadores sobrando e com contraste suficiente."""

import re

import pytest
from PySide6.QtWidgets import QFrame

from petville.ui import PASTA_ICONES, tema


def test_estilo_nao_tem_marcador_sobrando():
    qss = tema.folha_de_estilo()
    assert not re.search(r"\$[a-z_]+", qss)


def test_icones_usados_existem():
    for nome in ("busca", "olho", "olho_fechado", "telefone", "seta_esquerda", "seta_direita", "marcado"):
        assert (PASTA_ICONES / f"{nome}.svg").exists(), nome


@pytest.mark.parametrize("texto,fundo", [
    ("marrom_900", "creme"),
    ("texto_suave", "superficie"),
    ("texto_suave", "creme"),
    ("branco", "marrom_700"),
    ("marrom_900", "amarelo"),
    ("perigo", "superficie"),
])
def test_contraste_de_texto_comum(texto, fundo):
    assert tema.contraste(tema.TOKENS[texto], tema.TOKENS[fundo]) >= 4.5


@pytest.mark.parametrize("status", sorted(tema.STATUS))
def test_contraste_dos_status(status):
    cores = tema.STATUS[status]
    assert tema.contraste(cores["texto"], cores["fundo"]) >= 4.5


def test_borda_do_campo_aparece_no_branco():
    assert tema.contraste(tema.TOKENS["borda_campo"], tema.TOKENS["branco"]) >= 3


def test_mesmo_estilo_base_no_windows_e_no_linux(qapp, monkeypatch):
    """O Fusion obedece ao .qss por inteiro: a caixa de marcar se redesenha igual em todo sistema."""
    estilos = []
    monkeypatch.setattr(qapp, "setStyle", estilos.append)
    tema.aplicar(qapp)
    assert estilos == ["Fusion"]


def test_estilo_funciona_com_espaco_e_acento_na_pasta(qapp, monkeypatch, tmp_path):
    """Pasta como C:/Users/Ana/Área de Trabalho: o Qt precisa entender o estilo inteiro.

    Com o caminho do "visto" sem aspas, o Qt avisava "Could not parse application stylesheet"
    e ignorava o resto do .qss: cartões cinza e caixas marcadas que pareciam desmarcadas.
    """
    pasta = tmp_path / "Área de Trabalho" / "UC05 PetVille (Senac) D'Ávila" / "icones"
    monkeypatch.setattr(tema, "PASTA_ICONES", pasta)
    original = qapp.styleSheet()
    try:
        assert tema.estilo_entendido(qapp)
        cartao = QFrame()  # o estilo do cartão vem DEPOIS do "visto" no .qss
        cartao.setProperty("cartao_confirmacao", True)
        cartao.resize(40, 40)
        cor = cartao.grab().toImage().pixelColor(20, 20).name()
    finally:
        qapp.setStyleSheet(original)
    assert cor.lower() == tema.TOKENS["superficie"].lower()


def test_estilo_quebrado_e_percebido(qapp, monkeypatch):
    """O `--verificar` precisa perceber quando o Qt ignora o estilo."""
    monkeypatch.setattr(tema, "folha_de_estilo", lambda: "QFrame { image: url(C:/pasta com espaço/x.svg); }")
    original = qapp.styleSheet()
    try:
        assert not tema.estilo_entendido(qapp)
    finally:
        qapp.setStyleSheet(original)
