"""Primeira vez que o programa abre: a janela de conexão e a criação do banco."""

import pytest
from conftest import erro_mysql
from PySide6.QtWidgets import QDialog, QMessageBox

from petville import config, db, instalacao
from petville.ui.dialogo_conexao import DialogoConexao

ACEITO = QDialog.DialogCode.Accepted.value


def _mysql_que_aceita(senha_certa):
    def testar(_usuario, senha):
        if senha != senha_certa:
            raise erro_mysql(1045)
    return testar


def test_senha_errada_mostra_o_erro_e_a_janela_continua(qapp, env_temporario, monkeypatch):
    monkeypatch.setattr(instalacao, "testar_acesso", _mysql_que_aceita("certa"))
    janela = DialogoConexao()

    janela.senha.setText("errada")
    janela.salvar()
    assert janela.result() != ACEITO
    assert "incorretos" in janela.erro.text()
    assert not env_temporario.exists()  # nada é gravado com a senha errada

    janela.senha.setText("certa")
    janela.salvar()
    assert janela.result() == ACEITO
    assert "PETVILLE_DB_SENHA=certa" in env_temporario.read_text(encoding="utf-8")


def test_mysql_desligado(qapp, env_temporario, monkeypatch):
    def desligado(_usuario, _senha):
        raise erro_mysql(2003)

    monkeypatch.setattr(instalacao, "testar_acesso", desligado)
    janela = DialogoConexao()
    janela.salvar()
    assert "não respondeu" in janela.erro.text()


def test_senha_guardada_errada_avisa_logo_ao_abrir(qapp):
    assert "recusou" in DialogoConexao(senha_errada=True).erro.text()


@pytest.mark.integracao
def test_programa_cria_o_banco_sozinho_na_primeira_vez(qapp, conn, monkeypatch):
    import main

    nome = "petville_primeira_vez"
    monkeypatch.setitem(config.BANCO, "database", nome)
    avisos = []
    monkeypatch.setattr(main.QMessageBox, "question", lambda *_a, **_k: QMessageBox.StandardButton.Yes)
    monkeypatch.setattr(main.QMessageBox, "information", lambda _pai, _titulo, texto: avisos.append(texto))
    try:
        conexao = main.preparar_banco()
        assert conexao is not None
        assert db.consultar_um(conexao, "SELECT COUNT(*) AS n FROM cliente")["n"] == 70
        conexao.close()
        assert "70 clientes" in avisos[0]
    finally:
        admin = db.conectar_sem_banco()
        db.executar_script(admin, f"DROP DATABASE IF EXISTS {nome};")
        admin.close()
