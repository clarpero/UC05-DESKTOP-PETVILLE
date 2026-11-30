"""Como os dados aparecem na tela."""

from datetime import date, datetime

from petville import formatacao


def test_telefone_celular_e_fixo():
    assert formatacao.telefone("86918549145") == "(86) 91854-9145"
    assert formatacao.telefone("8632214455") == "(86) 3221-4455"


def test_cpf_aparece_mascarado():
    assert formatacao.cpf_mascarado("41012345674") == "410.***.***-74"
    assert formatacao.cpf_mascarado(None) == "não informado"


def test_iniciais_e_primeiro_nome():
    assert formatacao.iniciais("Fernanda Rocha") == "FR"
    assert formatacao.iniciais("Camila de Araújo") == "CA"
    assert formatacao.iniciais("Nina") == "N"
    assert formatacao.primeiro_nome("Leonardo Vieira") == "Leonardo"


def test_plural():
    assert formatacao.plural(1, "pet", "pets") == "1 pet"
    assert formatacao.plural(3, "pet", "pets") == "3 pets"


def test_horas():
    assert formatacao.hora(datetime(2026, 11, 27, 9, 5)) == "09:05"
    assert formatacao.minutos(13 * 60 + 30) == "13:30"


def test_idade(hoje):
    assert formatacao.idade(date(2020, 11, 27), hoje) == "6 anos"
    assert formatacao.idade(date(2025, 11, 28), hoje) == "11 meses"
    assert formatacao.idade(date(2026, 10, 27), hoje) == "1 mês"
    assert formatacao.idade(date(2026, 11, 20), hoje) == "menos de 1 mês"


def test_nascimento(hoje):
    assert formatacao.nascimento(None, hoje) == "Nascimento: não informado"
    assert formatacao.nascimento(date(2021, 3, 10), hoje) == "Nascimento: 10/03/2021 · 5 anos"


def test_todo_status_tem_nome():
    assert set(formatacao.NOMES_STATUS) == {"agendado", "confirmado", "remarcado", "faltou", "cancelado", "concluido"}
