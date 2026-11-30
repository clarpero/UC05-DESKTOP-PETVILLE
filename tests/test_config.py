"""Leitura do .env e dos scripts do banco (sem precisar do MySQL)."""

import os

from petville import config, db


def test_env_le_valores_e_respeita_o_ambiente(tmp_path, monkeypatch):
    arquivo = tmp_path / ".env"
    arquivo.write_text("# comentário\n"
                       "PETVILLE_TESTE_A=um\n"
                       'PETVILLE_TESTE_B="dois # três"\n'
                       "\n"
                       "PETVILLE_TESTE_C=do arquivo\n", encoding="utf-8")
    for chave in ("PETVILLE_TESTE_A", "PETVILLE_TESTE_B"):
        monkeypatch.delenv(chave, raising=False)
    monkeypatch.setenv("PETVILLE_TESTE_C", "do ambiente")
    try:
        config.carregar_env(arquivo)
        assert os.environ["PETVILLE_TESTE_A"] == "um"
        assert os.environ["PETVILLE_TESTE_B"] == "dois # três"   # aspas tiradas, # dentro do valor fica
        assert os.environ["PETVILLE_TESTE_C"] == "do ambiente"   # o ambiente tem prioridade
    finally:
        for chave in ("PETVILLE_TESTE_A", "PETVILLE_TESTE_B"):
            os.environ.pop(chave, None)


def test_sem_env_nada_acontece(tmp_path):
    config.carregar_env(tmp_path / "nao_existe.env")


def test_script_com_outro_nome_de_banco():
    texto = db.ler_script("esquema.sql", "outro_banco")
    assert "DROP DATABASE IF EXISTS outro_banco;" in texto
    assert "CREATE DATABASE outro_banco" in texto
    assert "USE outro_banco;" in texto
    assert "petville;" not in texto


def test_exemplo_do_env_tem_todas_as_chaves():
    exemplo = (config.RAIZ / ".env.example").read_text(encoding="utf-8")
    for chave in ("HOST", "PORTA", "USUARIO", "SENHA", "NOME"):
        assert f"PETVILLE_DB_{chave}=" in exemplo
