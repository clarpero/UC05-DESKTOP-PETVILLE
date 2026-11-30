"""Regras dos campos digitados (RF02 e RF06)."""

from datetime import date

import pytest

from petville import validacao
from petville.erros import ErroValidacao


def test_obrigatorio_tira_espacos_repetidos():
    assert validacao.obrigatorio("  Maria   da  Silva ", "nome", "Nome") == "Maria da Silva"


def test_obrigatorio_vazio_aponta_o_campo():
    with pytest.raises(ErroValidacao) as erro:
        validacao.obrigatorio("   ", "nome", "Nome completo")
    assert erro.value.campo == "nome"
    assert "Nome completo" in str(erro.value)


@pytest.mark.parametrize("digitado", ["(86) 91234-5678", "86912345678", "(86) 3221-4455"])
def test_telefone_aceita_fixo_e_celular_com_ddd(digitado):
    assert validacao.telefone(digitado) == validacao.so_digitos(digitado)


@pytest.mark.parametrize("digitado", ["", "91234-5678", "(86) 9123", "(__) _____-____"])
def test_telefone_sem_ddd_ou_incompleto_e_recusado(digitado):
    with pytest.raises(ErroValidacao):
        validacao.telefone(digitado)


def test_cpf_valido_com_mascara():
    assert validacao.cpf_opcional("529.982.247-25") == "52998224725"


def test_cpf_vazio_vira_nulo_porque_e_opcional():
    assert validacao.cpf_opcional("___.___.___-__") is None


@pytest.mark.parametrize("cpf", ["111.111.111-11", "529.982.247-24", "123"])
def test_cpf_invalido_e_recusado(cpf):
    with pytest.raises(ErroValidacao) as erro:
        validacao.cpf_opcional(cpf)
    assert erro.value.campo == "cpf"


def test_email_opcional_e_minusculo():
    assert validacao.email("  Ana.Souza@Example.com ") == "ana.souza@example.com"
    assert validacao.email("") is None


def test_email_exigido_e_formato():
    with pytest.raises(ErroValidacao):
        validacao.email("", exigido=True)
    with pytest.raises(ErroValidacao):
        validacao.email("ana@exemplo")


def test_data_de_nascimento(hoje):
    assert validacao.data_opcional("10/03/2020", "nasc", hoje) == date(2020, 3, 10)
    assert validacao.data_opcional("__/__/____", "nasc", hoje) is None


@pytest.mark.parametrize("texto", ["31/02/2020", "01/01/2099", "01/01/1950"])
def test_data_de_nascimento_invalida(texto, hoje):
    with pytest.raises(ErroValidacao):
        validacao.data_opcional(texto, "nasc", hoje)


def test_cliente_com_obrigatorios_e_opcionais_em_branco():
    limpo = validacao.cliente({"nome": "Ana Souza", "telefone": "(86) 91234-5678", "cpf": "", "email": ""})
    assert limpo == {"nome": "Ana Souza", "telefone": "86912345678", "cpf": None, "email": None}


def test_pet_usa_prefixo_para_apontar_o_formulario_certo(hoje):
    with pytest.raises(ErroValidacao) as erro:
        validacao.pet({"nome": "Thor", "especie": "cao"}, hoje, prefixo="pet1.")
    assert erro.value.campo == "pet1.porte"


def test_pet_completo(hoje):
    pet = validacao.pet({"nome": "Thor", "especie": "cao", "porte": "medio", "raca": " Shih  Tzu ",
                         "data_nascimento": ""}, hoje)
    assert pet == {"nome": "Thor", "especie": "cao", "porte": "medio", "raca": "Shih Tzu", "data_nascimento": None}


def test_funcionario_senha_curta():
    with pytest.raises(ErroValidacao) as erro:
        validacao.funcionario({"nome": "Juliana", "email": "j@ex.com", "funcao": "tosador", "senha": "1234567"})
    assert erro.value.campo == "senha"


def test_funcionario_sem_funcao():
    with pytest.raises(ErroValidacao) as erro:
        validacao.funcionario({"nome": "Juliana", "email": "j@ex.com", "funcao": None, "senha": "12345678"})
    assert erro.value.campo == "funcao"
