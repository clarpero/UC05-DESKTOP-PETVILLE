"""Configuração do PetVille: conexão com o MySQL, horário da agenda e relógio.

A conexão vem do arquivo .env na pasta do projeto (copie o .env.example e
preencha a senha do seu MySQL). Uma variável de ambiente com o mesmo nome
tem prioridade sobre o .env. Sem .env, vale o padrão: localhost:3306,
usuário root, sem senha, banco petville.
"""

import os
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO_ENV = RAIZ / ".env"


def carregar_env(arquivo=ARQUIVO_ENV):
    """Lê linhas CHAVE=valor do .env. Linhas vazias e comentários (#) são ignorados."""
    if not arquivo.exists():
        return
    for linha in arquivo.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        chave, valor = linha.split("=", 1)
        valor = valor.strip()
        if len(valor) >= 2 and valor[0] == valor[-1] and valor[0] in "\"'":
            valor = valor[1:-1]  # aceita valor entre aspas
        os.environ.setdefault(chave.strip(), valor)


carregar_env()

BANCO = {
    "host": os.environ.get("PETVILLE_DB_HOST", "localhost"),
    "port": int(os.environ.get("PETVILLE_DB_PORTA", "3306")),
    "user": os.environ.get("PETVILLE_DB_USUARIO", "root"),
    "password": os.environ.get("PETVILLE_DB_SENHA", ""),
    "database": os.environ.get("PETVILLE_DB_NOME", "petville"),
}
SOCKET = os.environ.get("PETVILLE_DB_SOCKET")  # opcional, só no Linux/macOS

# Horário da agenda, em minutos desde 00:00. O horário real de funcionamento
# ainda é uma dúvida em aberto com a cliente; por enquanto, 08:00 às 18:00.
ABERTURA = 8 * 60
FECHAMENTO = 18 * 60
INTERVALO = 30          # cada linha da agenda vale 30 minutos
ENCAIXE_MINIMO = 60     # só mostra "livre" quando cabe o serviço mais curto

# Usado só pelo capturar_telas.py, para os prints saírem sempre iguais.
AGORA_FIXA = None


def agora():
    return AGORA_FIXA or datetime.now()
