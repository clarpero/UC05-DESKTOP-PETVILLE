"""Senhas: só o resumo (hash) com sal é guardado."""

from petville import seguranca


def test_hash_confere_com_a_senha_certa():
    senha_hash, sal = seguranca.gerar_hash("petville123")
    assert len(senha_hash) == 64 and len(sal) == 32  # cabem em CHAR(64) e CHAR(32)
    assert seguranca.conferir_senha("petville123", senha_hash, sal)
    assert not seguranca.conferir_senha("petville124", senha_hash, sal)


def test_mesma_senha_gera_resumos_diferentes():
    a, sal_a = seguranca.gerar_hash("petville123")
    b, sal_b = seguranca.gerar_hash("petville123")
    assert sal_a != sal_b and a != b


def test_senha_nunca_aparece_no_resumo():
    senha_hash, sal = seguranca.gerar_hash("petville123")
    assert "petville123" not in senha_hash + sal
