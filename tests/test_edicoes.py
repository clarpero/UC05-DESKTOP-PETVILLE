"""Edições (cliente, pet e funcionário) e troca de líder, ligadas ao banco de teste (petville_teste)."""

from datetime import date, datetime, time

import pytest
from PySide6.QtWidgets import QDialog

from petville import config, repositorio, servicos
from petville.db import consultar_um
from petville.erros import ErroAcesso, ErroRegra, ErroValidacao
from petville.ui.dialogo_cliente import DialogoCliente, DialogoPet
from petville.ui.dialogo_funcionario import DialogoFuncionario
from petville.ui.pagina_funcionarios import PaginaFuncionarios

pytestmark = pytest.mark.integracao

SENHA = "petville123"
HOJE = date.today()
ACEITO = QDialog.DialogCode.Accepted.value


@pytest.fixture
def lider(conn):
    return servicos.entrar(conn, "fernanda.rocha@example.com", SENHA)


@pytest.fixture
def atendente(conn):
    return servicos.entrar(conn, "patricia.gomes@example.com", SENHA)


@pytest.fixture
def relogio(monkeypatch):
    monkeypatch.setattr(config, "AGORA_FIXA", datetime.combine(HOJE, time(11, 20)))


def _leonardo(conn):
    return repositorio.obter_cliente(conn, servicos.buscar_clientes(conn, "Leonardo Vieira")[0]["id_cliente"])


def _pet(conn, cliente, nome):
    return next(p for p in repositorio.pets_do_cliente(conn, cliente["id_cliente"]) if p["nome"] == nome)


def _funcionario(conn, email):
    return repositorio.funcionario_por_id(conn, repositorio.funcionario_por_email(conn, email)["id_funcionario"])


def _dados(funcionario, **mudancas):
    base = {"nome": funcionario["nome"], "email": funcionario["email"], "funcao": funcionario["funcao"],
            "senha": "", "lider": bool(funcionario["lider"])}
    base.update(mudancas)
    return base


# ---------------------------------------------------------------- cliente e pet

def test_editar_cliente(conn):
    cliente = _leonardo(conn)
    servicos.editar_cliente(conn, cliente["id_cliente"], {"nome": "  Leonardo   Vieira Lima ",
                                                          "telefone": "(86) 99999-0000", "cpf": "", "email": ""})
    gravado = repositorio.obter_cliente(conn, cliente["id_cliente"])
    assert (gravado["nome"], gravado["telefone"], gravado["cpf"]) == ("Leonardo Vieira Lima", "86999990000", None)


def test_editar_cliente_com_cpf_de_outro(conn):
    cliente = _leonardo(conn)
    outro = consultar_um(conn, "SELECT cpf FROM cliente WHERE cpf IS NOT NULL AND id_cliente <> %s LIMIT 1",
                         (cliente["id_cliente"],))
    with pytest.raises(ErroValidacao) as erro:
        servicos.editar_cliente(conn, cliente["id_cliente"], {"nome": cliente["nome"],
                                                              "telefone": cliente["telefone"], "cpf": outro["cpf"]})
    assert erro.value.campo == "cpf"


def test_editar_cliente_com_telefone_invalido(conn):
    cliente = _leonardo(conn)
    with pytest.raises(ErroValidacao) as erro:
        servicos.editar_cliente(conn, cliente["id_cliente"], {"nome": cliente["nome"], "telefone": "123"})
    assert erro.value.campo == "telefone"


def test_editar_pet_mantem_o_tutor(conn):
    cliente = _leonardo(conn)
    nina = _pet(conn, cliente, "Nina")
    servicos.editar_pet(conn, nina["id_pet"], {"nome": "Nina", "especie": "gato", "porte": "pequeno",
                                               "raca": "SRD", "data_nascimento": "10/02/2022"}, HOJE)
    gravado = _pet(conn, cliente, "Nina")
    assert (gravado["especie"], gravado["porte"], gravado["raca"], gravado["data_nascimento"]) == \
        ("gato", "pequeno", "SRD", date(2022, 2, 10))
    assert gravado["id_cliente"] == cliente["id_cliente"]


def test_editar_pet_com_nascimento_no_futuro(conn):
    nina = _pet(conn, _leonardo(conn), "Nina")
    with pytest.raises(ErroValidacao) as erro:
        servicos.editar_pet(conn, nina["id_pet"], {"nome": "Nina", "especie": "cao", "porte": "medio",
                                                   "data_nascimento": f"01/01/{HOJE.year + 1}"}, HOJE)
    assert erro.value.campo.endswith("data_nascimento")


def test_janela_de_editar_cliente_vem_preenchida(qapp, conn, relogio):
    cliente = _leonardo(conn)
    janela = DialogoCliente(conn, cliente=cliente)
    assert janela.windowTitle() == "Editar cliente"
    assert janela.nome.text() == cliente["nome"]
    assert janela.pets == []  # os pets são editados um por um, na ficha
    janela.email.setText("leo@example.com")
    janela.salvar()
    assert janela.result() == ACEITO
    assert repositorio.obter_cliente(conn, cliente["id_cliente"])["email"] == "leo@example.com"


def test_janela_de_editar_pet_vem_preenchida(qapp, conn, relogio):
    cliente = _leonardo(conn)
    billy = _pet(conn, cliente, "Billy")
    janela = DialogoPet(conn, cliente, pet=billy)
    formulario = janela.formulario
    assert (formulario.nome.text(), formulario.especie.valor(), formulario.porte.valor()) == \
        ("Billy", billy["especie"], billy["porte"])
    formulario.porte.marcar("grande")
    janela.salvar()
    assert janela.result() == ACEITO
    assert _pet(conn, cliente, "Billy")["porte"] == "grande"


# ---------------------------------------------------------------- funcionário

def test_editar_funcionario_sem_senha_mantem_a_senha(conn, lider):
    lucas = _funcionario(conn, "lucas.martins@example.com")
    servicos.editar_funcionario(conn, lucas["id_funcionario"], _dados(lucas, nome="Lucas M. Martins"), lider)
    assert servicos.entrar(conn, "lucas.martins@example.com", SENHA)["nome"] == "Lucas M. Martins"


def test_lider_redefine_a_senha(conn, lider):
    lucas = _funcionario(conn, "lucas.martins@example.com")
    servicos.editar_funcionario(conn, lucas["id_funcionario"], _dados(lucas, senha="nova-senha-1"), lider)
    assert servicos.entrar(conn, "lucas.martins@example.com", "nova-senha-1")
    with pytest.raises(ErroAcesso):
        servicos.entrar(conn, "lucas.martins@example.com", SENHA)


def test_senha_nova_curta(conn, lider):
    lucas = _funcionario(conn, "lucas.martins@example.com")
    with pytest.raises(ErroValidacao) as erro:
        servicos.editar_funcionario(conn, lucas["id_funcionario"], _dados(lucas, senha="123"), lider)
    assert erro.value.campo == "senha"


def test_email_de_outro_funcionario(conn, lider):
    lucas = _funcionario(conn, "lucas.martins@example.com")
    with pytest.raises(ErroValidacao) as erro:
        servicos.editar_funcionario(conn, lucas["id_funcionario"], _dados(lucas, email="patricia.gomes@example.com"),
                                    lider)
    assert erro.value.campo == "email"


def test_so_o_lider_edita(conn, atendente):
    lucas = _funcionario(conn, "lucas.martins@example.com")
    with pytest.raises(ErroAcesso):
        servicos.editar_funcionario(conn, lucas["id_funcionario"], _dados(lucas), atendente)


def test_tosador_com_agendamentos_nao_muda_de_funcao(conn, lider):
    joao = _funcionario(conn, "joao.batista@example.com")
    with pytest.raises(ErroRegra, match="em aberto"):
        servicos.editar_funcionario(conn, joao["id_funcionario"], _dados(joao, funcao="veterinario"), lider)
    assert _funcionario(conn, "joao.batista@example.com")["funcao"] == "tosador"


# ---------------------------------------------------------------- troca de líder

def test_passar_a_lideranca(conn, lider):
    patricia = _funcionario(conn, "patricia.gomes@example.com")
    assert servicos.editar_funcionario(conn, patricia["id_funcionario"], _dados(patricia, lider=True), lider) is True
    assert servicos.lider_atual(conn)["nome"] == "Patrícia Gomes"
    fernanda = servicos.entrar(conn, "fernanda.rocha@example.com", SENHA)
    assert fernanda["lider"] is False and fernanda["funcao"] == "atendente"  # continua atendente
    assert servicos.entrar(conn, "patricia.gomes@example.com", SENHA)["lider"] is True


def test_troca_de_lider_com_erro_nao_muda_nada(conn, lider):
    """O e-mail repetido falha depois de tirar o líder atual: a transação desfaz tudo."""
    patricia = _funcionario(conn, "patricia.gomes@example.com")
    with pytest.raises(ErroValidacao):
        servicos.editar_funcionario(conn, patricia["id_funcionario"],
                                    _dados(patricia, lider=True, email="lucas.martins@example.com"), lider)
    assert servicos.lider_atual(conn)["nome"] == "Fernanda Rocha"


def test_tosador_nao_vira_lider(conn, lider):
    carla = _funcionario(conn, "carla.mendes@example.com")
    with pytest.raises(ErroRegra, match="atendente ativo"):
        servicos.editar_funcionario(conn, carla["id_funcionario"], _dados(carla, lider=True), lider)


def test_atendente_inativo_nao_vira_lider(conn, lider):
    lucas = _funcionario(conn, "lucas.martins@example.com")
    servicos.desativar_funcionario(conn, lucas, lider)
    with pytest.raises(ErroRegra, match="atendente ativo"):
        servicos.editar_funcionario(conn, lucas["id_funcionario"], _dados(lucas, lider=True), lider)


def test_lider_nao_muda_de_funcao(conn, lider):
    fernanda = _funcionario(conn, "fernanda.rocha@example.com")
    with pytest.raises(ErroRegra, match="precisa ser atendente"):
        servicos.editar_funcionario(conn, fernanda["id_funcionario"], _dados(fernanda, funcao="tosador"), lider)


def test_janela_do_lider_nao_deixa_tirar_a_lideranca(qapp, conn, lider):
    janela = DialogoFuncionario(conn, lider, alvo=_funcionario(conn, "fernanda.rocha@example.com"))
    assert janela.lider.isChecked() and not janela.lider.isEnabled()
    assert not janela.funcao.isEnabled()


def test_janela_passa_a_lideranca(qapp, conn, lider):
    janela = DialogoFuncionario(conn, lider, alvo=_funcionario(conn, "patricia.gomes@example.com"))
    assert janela.lider.isEnabled() and not janela.lider.isChecked()
    janela.lider.setChecked(True)
    assert "passa de Fernanda Rocha para Patrícia Gomes" in janela.ajuda_lider.text()
    janela.funcao.marcar("tosador")  # tosador não pode ser líder: a caixa desmarca e desliga
    assert not janela.lider.isEnabled() and not janela.lider.isChecked()
    janela.funcao.marcar("atendente")
    janela.lider.setChecked(True)
    janela.salvar()
    assert janela.result() == ACEITO and janela.passou_lideranca


def test_pagina_avisa_quando_a_lideranca_passa(qapp, conn, lider, monkeypatch):
    pagina = PaginaFuncionarios(conn, lider)
    avisos = []
    pagina.lideranca_passada.connect(avisos.append)

    def marcar_lider(janela):
        janela.lider.setChecked(True)
        janela.salvar()
        return janela.result()

    monkeypatch.setattr(DialogoFuncionario, "exec", marcar_lider)
    pagina.editar(_funcionario(conn, "patricia.gomes@example.com"))
    assert avisos == ["Patrícia Gomes"]
