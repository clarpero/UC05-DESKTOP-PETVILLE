"""Ferramenta de criar ou recriar o banco pelo terminal (ferramentas/criar_banco.py)."""

import importlib.util

import pytest
from conftest import erro_mysql

from petville import config, instalacao


def _ferramenta():
    caminho = config.RAIZ / "ferramentas" / "criar_banco.py"
    especificacao = importlib.util.spec_from_file_location("criar_banco", caminho)
    modulo = importlib.util.module_from_spec(especificacao)
    especificacao.loader.exec_module(modulo)
    return modulo


def _mysql_que_aceita(senha_certa):
    def testar(_usuario, senha):
        if senha != senha_certa:
            raise erro_mysql(1045)
    return testar


def test_senha_errada_pergunta_de_novo_e_grava_a_certa(env_temporario, monkeypatch, capsys):
    criar_banco = _ferramenta()
    monkeypatch.setitem(config.BANCO, "password", "")
    monkeypatch.setattr(instalacao, "testar_acesso", _mysql_que_aceita("certa"))
    monkeypatch.setattr("builtins.input", lambda _texto: "")  # Enter: mantém o usuário root
    senhas = iter(["errada", "certa"])
    monkeypatch.setattr(criar_banco.getpass, "getpass", lambda _texto: next(senhas))

    assert criar_banco.garantir_acesso() is True
    assert "incorretos" in capsys.readouterr().out
    assert "PETVILLE_DB_SENHA=certa" in env_temporario.read_text(encoding="utf-8")


def test_senha_certa_nao_pergunta_nada(env_temporario, monkeypatch):
    criar_banco = _ferramenta()
    monkeypatch.setattr(instalacao, "testar_acesso", lambda _usuario, _senha: None)
    monkeypatch.setattr(criar_banco.getpass, "getpass", lambda _texto: pytest.fail("não devia perguntar"))
    assert criar_banco.garantir_acesso() is True
    assert not env_temporario.exists()


def test_desiste_depois_de_tres_tentativas(env_temporario, monkeypatch, capsys):
    criar_banco = _ferramenta()
    monkeypatch.setattr(instalacao, "testar_acesso", _mysql_que_aceita("nunca"))
    monkeypatch.setattr("builtins.input", lambda _texto: "")
    monkeypatch.setattr(criar_banco.getpass, "getpass", lambda _texto: "errada")
    assert criar_banco.garantir_acesso() is False
    assert "Muitas tentativas" in capsys.readouterr().out
    assert not env_temporario.exists()


def test_cancelar_nao_mexe_no_banco(monkeypatch, capsys):
    criar_banco = _ferramenta()
    monkeypatch.setattr(instalacao, "testar_acesso", lambda _usuario, _senha: None)
    monkeypatch.setattr(instalacao, "criar_banco", lambda **_: pytest.fail("não devia criar"))
    monkeypatch.setattr("builtins.input", lambda _texto: "n")
    assert criar_banco.main([]) == 1
    assert "Nada foi alterado" in capsys.readouterr().out


@pytest.mark.integracao
def test_cria_o_banco_completo(conn, monkeypatch, capsys):
    criar_banco = _ferramenta()
    monkeypatch.setitem(config.BANCO, "database", "petville_teste")  # nunca mexe no banco petville
    assert criar_banco.main(["--sim"]) == 0
    assert "8 funcionários, 70 clientes, 118 pets e 27 agendamentos hoje" in capsys.readouterr().out
