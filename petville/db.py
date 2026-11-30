"""Conexão com o MySQL e transações.

Este módulo não sabe nada das tabelas: só abre a conexão, executa comandos
e garante que uma transação grava tudo ou nada.
"""

from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path

import pymysql
from pymysql.constants import CLIENT
from pymysql.cursors import DictCursor

from petville import config

PASTA_SCRIPTS = Path(__file__).resolve().parent / "sql"  # scripts que criam o banco (o banco fica no MySQL)

ErroConexao = pymysql.err.OperationalError
ErroIntegridade = pymysql.err.IntegrityError


def conectar(**alteracoes):
    """Abre a conexão. `alteracoes` troca opções de config.BANCO (usado nos testes)."""
    opcoes = dict(config.BANCO, charset="utf8mb4", cursorclass=DictCursor, autocommit=True)
    if config.SOCKET:
        opcoes["unix_socket"] = config.SOCKET
    opcoes.update(alteracoes)
    return pymysql.connect(**opcoes)


def manter_viva(conn):
    """O MySQL derruba conexões paradas por muito tempo; se caiu, abre de novo."""
    try:
        conn.ping()
    except pymysql.err.Error:
        conn.connect()


def consultar(conn, sql, params=()):
    manter_viva(conn)
    with conn.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def consultar_um(conn, sql, params=()):
    linhas = consultar(conn, sql, params)
    return linhas[0] if linhas else None


def executar(conn, sql, params=()):
    """Executa um comando que grava e devolve o id gerado (se houver)."""
    manter_viva(conn)
    with conn.cursor() as cur:
        cur.execute(sql, params)
        return cur.lastrowid


@contextmanager
def transacao(conn):
    """Agrupa vários comandos: se um falhar, nenhum fica gravado."""
    manter_viva(conn)
    conn.begin()
    try:
        with conn.cursor() as cur:
            yield cur
        conn.commit()
    except Exception:
        conn.rollback()
        raise


def limites_do_dia(dia):
    """Início e fim de um dia, para buscar por data sem usar DATE() na coluna (usa o índice)."""
    inicio = datetime.combine(dia, datetime.min.time())
    return inicio, inicio + timedelta(days=1)


# ---------------------------------------------------------------- scripts .sql


def conectar_sem_banco():
    """Conexão para rodar os scripts: sem banco escolhido e aceitando vários comandos de uma vez."""
    return conectar(database=None, client_flag=CLIENT.MULTI_STATEMENTS)


def ler_script(nome_arquivo, banco="petville"):
    """Lê um script de petville/sql/. Com outro `banco`, troca o nome petville nos comandos."""
    texto = (PASTA_SCRIPTS / nome_arquivo).read_text(encoding="utf-8")
    if banco != "petville":
        for original, troca in (("DATABASE IF EXISTS petville;", f"DATABASE IF EXISTS {banco};"),
                                ("CREATE DATABASE petville", f"CREATE DATABASE {banco}"),
                                ("USE petville;", f"USE {banco};")):
            texto = texto.replace(original, troca)
    return texto


def executar_script(conn, texto):
    """Executa um script inteiro (a conexão precisa vir de conectar_sem_banco)."""
    with conn.cursor() as cur:
        cur.execute(texto)
        while cur.nextset():  # consome o resultado de cada comando do script
            pass
