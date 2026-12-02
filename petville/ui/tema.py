"""Tokens de cor do PetVille e geração da folha de estilo.

As cores são as mesmas do protótipo no Figma (coleção de variáveis "PetVille").
O QSS não tem variáveis. Por isso o arquivo estilo.qss usa marcadores como
$marrom_700, e este módulo troca cada marcador pelo valor do token.
"""

from string import Template

from PySide6.QtGui import QColor, QFont, QFontDatabase, QPalette

from petville.ui import ARQUIVO_ESTILO, PASTA_FONTES, PASTA_ICONES

TOKENS = {
    "marrom_900": "#4A2A12",   # texto principal
    "marrom_700": "#6B3E1E",   # botão principal
    "texto_suave": "#6E5B4A",
    "amarelo": "#FED95C",      # cor da marca
    "amarelo_claro": "#FFF3C9",
    "creme": "#FFF7E6",        # fundo da janela
    "superficie": "#FFFFFF",   # cartões
    "borda": "#E6D9C4",
    "borda_campo": "#9A8566",  # borda de campos: contraste mínimo de 3:1 com o branco
    "grade": "#F1E8DA",
    "agora": "#D9480F",
    "perigo": "#B3261E",
    "livre_borda": "#C4B092",
    "livre_texto": "#7A6650",
    "branco": "#FFFFFF",
}

# RN05: cada status tem fundo, borda e texto próprios. O nome do status também
# aparece escrito, então a informação não depende só da cor.
STATUS = {
    "agendado": {"fundo": "#F4EFE7", "borda": "#B39E80", "texto": "#5E4B37"},
    "confirmado": {"fundo": "#E3F4E8", "borda": "#2F8F52", "texto": "#1E6B3A"},
    "remarcado": {"fundo": "#E6EEF9", "borda": "#5B82C0", "texto": "#1F4E8C"},
    "faltou": {"fundo": "#FDE8E8", "borda": "#D14343", "texto": "#A12626"},
    "cancelado": {"fundo": "#EDEDED", "borda": "#9E9E9E", "texto": "#4D4D4D"},
    "concluido": {"fundo": "#EFF1F4", "borda": "#9AA3AF", "texto": "#4B5563"},
}


def valores():
    """Todos os marcadores que o estilo.qss pode usar."""
    tudo = dict(TOKENS)
    tudo["pasta_icones"] = PASTA_ICONES.as_posix()  # para as imagens do QSS (o "visto" da caixa de marcar)
    for status, cores in STATUS.items():
        for parte, cor in cores.items():
            tudo[f"{status}_{parte}"] = cor
    return tudo


def folha_de_estilo():
    return Template(ARQUIVO_ESTILO.read_text(encoding="utf-8")).substitute(valores())


def carregar_fontes():
    """Nunito vem junto com o programa: o computador da recepção não precisa ter a fonte."""
    return [QFontDatabase.addApplicationFont(str(arquivo)) for arquivo in sorted(PASTA_FONTES.glob("*.ttf"))]


def aplicar(app):
    # O mesmo estilo base no Windows e no Linux. O estilo nativo do Windows 11 nem sempre
    # redesenha a caixa de marcar estilizada pelo .qss depois do clique; o Fusion obedece
    # ao .qss por inteiro, e as telas ficam iguais aos prints e aos testes.
    app.setStyle("Fusion")
    carregar_fontes()
    fonte = QFont("Nunito")
    fonte.setPixelSize(13)
    app.setFont(fonte)
    paleta = app.palette()
    paleta.setColor(QPalette.ColorRole.PlaceholderText, QColor(TOKENS["texto_suave"]))
    paleta.setColor(QPalette.ColorRole.Link, QColor(TOKENS["marrom_700"]))
    app.setPalette(paleta)
    app.setStyleSheet(folha_de_estilo())


def luminancia(cor):
    canais = [int(cor[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lineares = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in canais]
    return 0.2126 * lineares[0] + 0.7152 * lineares[1] + 0.0722 * lineares[2]


def contraste(cor_a, cor_b):
    """Razão de contraste da WCAG (texto comum precisa de pelo menos 4,5:1)."""
    clara, escura = sorted((luminancia(cor_a), luminancia(cor_b)), reverse=True)
    return (clara + 0.05) / (escura + 0.05)
