"""Interface do PetVille (PySide6). Só esta pasta conhece o Qt."""

from pathlib import Path

PASTA_UI = Path(__file__).resolve().parent
ARQUIVO_ESTILO = PASTA_UI / "estilo.qss"
PASTA_ICONES = PASTA_UI / "icones"
PASTA_FONTES = PASTA_UI / "fontes"
ARQUIVO_LOGO = PASTA_UI / "imagens" / "logo.png"
