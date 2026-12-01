"""Arquivos internos que o programa precisa achar, e que o executável leva junto.

O PyInstaller junta o código Python sozinho, mas não sabe dos arquivos que o
programa lê do disco (o estilo, os ícones, as fontes, o logo e os scripts .sql).
A lista DADOS_DO_EXECUTAVEL diz o que copiar e para onde; os caminhos de destino
são os mesmos do projeto, então o código acha tudo do mesmo jeito.
"""

from petville import db
from petville.ui import ARQUIVO_ESTILO, ARQUIVO_LOGO, PASTA_FONTES, PASTA_ICONES

# (origem no projeto, pasta de destino dentro do executável)
DADOS_DO_EXECUTAVEL = (
    ("petville/sql/esquema.sql", "petville/sql"),
    ("petville/sql/dados_ficticios.sql", "petville/sql"),
    ("petville/ui/estilo.qss", "petville/ui"),
    ("petville/ui/icones", "petville/ui/icones"),
    ("petville/ui/fontes", "petville/ui/fontes"),
    ("petville/ui/imagens", "petville/ui/imagens"),
)


def arquivos_internos():
    """O que o programa lê do disco ao abrir. Usado pelo `--verificar` e pelos testes."""
    return {
        "Script do banco": db.PASTA_SCRIPTS / "esquema.sql",
        "Dados de exemplo": db.PASTA_SCRIPTS / "dados_ficticios.sql",
        "Estilo das telas": ARQUIVO_ESTILO,
        "Ícones": PASTA_ICONES,
        "Fontes": PASTA_FONTES,
        "Logo": ARQUIVO_LOGO,
    }
