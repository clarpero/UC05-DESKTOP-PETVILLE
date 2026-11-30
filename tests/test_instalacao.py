"""Primeira execução: situações de conexão, gravação do .env e criação do banco."""

import os

import pytest
from conftest import erro_mysql

from petville import config, db, instalacao


@pytest.mark.parametrize("codigo,estado", [
    (1045, instalacao.SEM_ACESSO),
    (1049, instalacao.SEM_BANCO),
    (2003, instalacao.SEM_SERVIDOR),
])
def test_verificar_traduz_o_erro_do_mysql(monkeypatch, codigo, estado):
    def falhar(**_opcoes):
        raise erro_mysql(codigo)

    monkeypatch.setattr(db, "conectar", falhar)
    assert instalacao.verificar() == (estado, None)


def test_outro_erro_do_mysql_nao_e_escondido(monkeypatch):
    def falhar(**_opcoes):
        raise erro_mysql(1226)  # limite de conexões: não é uma situação que a tela resolve

    monkeypatch.setattr(db, "conectar", falhar)
    with pytest.raises(db.ErroConexao):
        instalacao.verificar()


def test_primeira_vez_cria_o_env_a_partir_do_exemplo(env_temporario):
    instalacao.salvar_conexao("aluno", "S3nha#forte")
    texto = env_temporario.read_text(encoding="utf-8")
    assert "PETVILLE_DB_USUARIO=aluno" in texto
    assert "PETVILLE_DB_SENHA=S3nha#forte" in texto
    assert "PETVILLE_DB_HOST=localhost" in texto  # o resto vem do .env.example
    assert (config.BANCO["user"], config.BANCO["password"]) == ("aluno", "S3nha#forte")


def test_trocar_a_senha_mantem_as_outras_linhas(env_temporario):
    env_temporario.write_text("PETVILLE_DB_PORTA=3307\nPETVILLE_DB_SENHA=velha\n", encoding="utf-8")
    instalacao.salvar_conexao("root", "nova")
    texto = env_temporario.read_text(encoding="utf-8")
    assert "PETVILLE_DB_PORTA=3307" in texto
    assert "PETVILLE_DB_SENHA=nova" in texto and "velha" not in texto
    assert "PETVILLE_DB_USUARIO=root" in texto


def test_senha_com_espacos_volta_igual(env_temporario, monkeypatch):
    instalacao.salvar_conexao("root", " com espaço ")
    monkeypatch.delenv("PETVILLE_DB_SENHA")
    config.carregar_env(env_temporario)
    assert os.environ["PETVILLE_DB_SENHA"] == " com espaço "


@pytest.mark.integracao
def test_banco_pronto(conn, monkeypatch):
    monkeypatch.setitem(config.BANCO, "database", "petville_teste")
    estado, conexao = instalacao.verificar()
    assert estado == instalacao.PRONTO
    conexao.close()


@pytest.mark.integracao
def test_banco_que_nao_existe(conn, monkeypatch):
    monkeypatch.setitem(config.BANCO, "database", "petville_nao_existe")
    assert instalacao.verificar() == (instalacao.SEM_BANCO, None)


@pytest.mark.integracao
def test_banco_vazio_conta_como_sem_banco(conn, monkeypatch):
    admin = db.conectar_sem_banco()
    try:
        db.executar_script(admin, "DROP DATABASE IF EXISTS petville_vazio; CREATE DATABASE petville_vazio;")
        monkeypatch.setitem(config.BANCO, "database", "petville_vazio")
        assert instalacao.verificar() == (instalacao.SEM_BANCO, None)
    finally:
        db.executar_script(admin, "DROP DATABASE IF EXISTS petville_vazio;")
        admin.close()
