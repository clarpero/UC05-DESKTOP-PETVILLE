"""Gera o executável do PetVille com o PyInstaller.

Uso: tarefa "PetVille: gerar o executável" do VS Code, ou no terminal:

    python -m pip install -r requirements-executavel.txt
    python ferramentas/gerar_executavel.py

Resultado: dist/PetVille.exe no Windows (dist/PetVille no Linux). Um arquivo só, que
roda sem o Python instalado. O executável não leva o .env nem o banco: na primeira
vez, ele pede a senha do MySQL, grava o .env ao lado dele e cria o banco.

O PyInstaller gera o executável para o sistema em que roda: para ter o .exe, rode
este script no Windows.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from petville import __version__  # noqa: E402
from petville.recursos import DADOS_DO_EXECUTAVEL  # noqa: E402

NOME = "PetVille"
ICONE = RAIZ / "petville" / "ui" / "imagens" / "logo.ico"
PASTA_SAIDA = RAIZ / "dist"
PASTA_TRABALHO = RAIZ / "build"


def argumentos():
    """As opções do PyInstaller. Tudo o que o programa lê do disco vai com --add-data."""
    args = [
        str(RAIZ / "main.py"),
        "--name", NOME,
        "--onefile",       # um arquivo só, fácil de copiar para o computador da recepção
        "--windowed",      # sem a janela preta do terminal atrás do programa
        "--noconfirm",     # substitui o executável anterior sem perguntar
        "--clean",
        "--distpath", str(PASTA_SAIDA),
        "--workpath", str(PASTA_TRABALHO),
        "--specpath", str(PASTA_TRABALHO),  # o .spec fica em build/, fora do Git
        "--icon", str(ICONE),
    ]
    for origem, destino in DADOS_DO_EXECUTAVEL:
        args += ["--add-data", f"{RAIZ / origem}{os.pathsep}{destino}"]
    return args


def caminho_do_executavel():
    return PASTA_SAIDA / (f"{NOME}.exe" if sys.platform == "win32" else NOME)


def main():
    try:
        import PyInstaller.__main__ as pyinstaller
    except ImportError:
        print("O PyInstaller não está instalado. Instale com:\n"
              "    python -m pip install -r requirements-executavel.txt")
        return 1

    print(f"Gerando o PetVille {__version__}...")
    pyinstaller.run(argumentos())
    executavel = caminho_do_executavel()
    if not executavel.exists():
        print("O executável não foi gerado. Veja as mensagens do PyInstaller acima.")
        return 1

    print("\nConferindo o executável (PetVille --verificar):")
    resultado = subprocess.run([str(executavel), "--verificar"], check=False)
    tamanho = executavel.stat().st_size / 1024 / 1024
    print(f"\nPronto: {executavel} ({tamanho:.0f} MB)")
    print("Para entregar: copie só esse arquivo para uma pasta do computador da recepção "
          "(por exemplo, C:\\PetVille). O .env e o petville.log vão aparecer ao lado dele.")
    if shutil.which("mysql") is None and sys.platform == "win32":
        print("Lembre: o computador da recepção também precisa do MySQL instalado e ligado.")
    return resultado.returncode


if __name__ == "__main__":
    sys.exit(main())
