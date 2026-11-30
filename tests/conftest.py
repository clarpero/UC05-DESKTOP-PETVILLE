"""Configuração comum dos testes.

Os testes de unidade não precisam de banco. Os de integração criam um banco
separado (petville_teste) a partir dos dois scripts da pasta petville/sql e
são pulados se o MySQL não estiver ligado ou se a senha do .env estiver errada.
"""

import os
from datetime import date

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")  # testes de tema não abrem janela

BANCO_TESTE = "petville_teste"


@pytest.fixture
def hoje():
    return date(2026, 11, 27)


@pytest.fixture(scope="session")
def qapp():
    """Uma QApplication para os testes de tela (sem abrir janela)."""
    from PySide6.QtWidgets import QApplication

    from petville.ui import tema

    app = QApplication.instance() or QApplication([])
    tema.aplicar(app)
    return app


@pytest.fixture
def env_temporario(tmp_path, monkeypatch):
    """Um .env numa pasta temporária: o teste nunca mexe no .env de verdade nem na conexão em uso."""
    from petville import config

    arquivo = tmp_path / ".env"
    monkeypatch.setattr(config, "ARQUIVO_ENV", arquivo)
    for chave in ("user", "password"):
        monkeypatch.setitem(config.BANCO, chave, config.BANCO[chave])
    for chave in ("PETVILLE_DB_USUARIO", "PETVILLE_DB_SENHA"):
        monkeypatch.setenv(chave, os.environ.get(chave, ""))  # o monkeypatch devolve o valor original no fim
    return arquivo


def erro_mysql(codigo):
    """Um erro de conexão igual ao que o PyMySQL levanta (1045 senha, 1049 banco, 2003 servidor)."""
    import pymysql

    return pymysql.err.OperationalError(codigo, "mensagem do MySQL")


@pytest.fixture
def conn():
    """Banco recriado do zero para cada teste: um teste não interfere no outro."""
    from petville import db

    try:
        admin = db.conectar_sem_banco()
    except db.ErroConexao:
        pytest.skip("MySQL indisponível: ligue o MySQL e confira a senha no .env para rodar os testes de "
                    "integração.")
    try:
        for arquivo in ("esquema.sql", "dados_ficticios.sql"):
            db.executar_script(admin, db.ler_script(arquivo, BANCO_TESTE))
    finally:
        admin.close()

    conexao = db.conectar(database=BANCO_TESTE)
    yield conexao
    conexao.close()
