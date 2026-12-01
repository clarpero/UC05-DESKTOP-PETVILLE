"""Janela "Novo agendamento", ligada ao banco de teste (petville_teste)."""

from datetime import datetime, time

import pytest
from PySide6.QtWidgets import QDialog

from petville import config, repositorio, servicos
from petville.db import consultar_um
from petville.ui.dialogo_agendamento import DialogoAgendamento

pytestmark = pytest.mark.integracao

ACEITO = QDialog.DialogCode.Accepted.value


@pytest.fixture
def relogio(monkeypatch):
    """A janela usa config.agora(): fica parado às 11:20 de hoje, como nos dados de exemplo."""
    monkeypatch.setattr(config, "AGORA_FIXA", datetime.combine(datetime.now().date(), time(11, 20)))


@pytest.fixture
def atendente(conn):
    return servicos.entrar(conn, "patricia.gomes@example.com", "petville123")


def _id(conn, email):
    return repositorio.funcionario_por_email(conn, email)["id_funcionario"]


def _banho(conn):
    return consultar_um(conn, "SELECT id_servico FROM servico WHERE nome = 'Banho'")["id_servico"]


def test_encaixe_abre_com_o_tosador_e_o_horario(qapp, conn, relogio, atendente):
    renato = _id(conn, "renato.sousa@example.com")
    janela = DialogoAgendamento(conn, atendente, id_profissional=renato, minuto=11 * 60 + 30)
    assert janela.tosador.valor() == renato
    janela.servico.marcar(_banho(conn))  # os horários aparecem quando o serviço é escolhido
    assert janela.horario_marcado() == 11 * 60 + 30


def test_agendar_pela_janela(qapp, conn, relogio, atendente):
    janela = DialogoAgendamento(conn, atendente, id_profissional=_id(conn, "renato.sousa@example.com"),
                                minuto=11 * 60 + 30)
    janela.buscar("Leonardo Vieira")  # um resultado só: o cliente já fica escolhido
    assert janela.cliente["nome"] == "Leonardo Vieira"
    billy = next(valor for valor, b in janela.pet.botoes.items() if b.text() == "Billy")
    janela.pet.marcar(billy)
    janela.servico.marcar(_banho(conn))
    janela.salvar()
    assert janela.result() == ACEITO
    gravado = consultar_um(conn, "SELECT id_pet, data_hora_inicio, status FROM agendamento WHERE id_agendamento = %s",
                           (janela.id_agendamento,))
    assert gravado["id_pet"] == billy and gravado["status"] == "agendado"
    assert gravado["data_hora_inicio"].time() == time(11, 30)


def test_sem_cliente_a_janela_avisa_e_nao_fecha(qapp, conn, relogio, atendente):
    janela = DialogoAgendamento(conn, atendente)
    janela.salvar()
    assert janela.result() != ACEITO
    assert "Escolha o cliente" in janela.erro.text()


def test_pela_ficha_o_cliente_ja_vem_escolhido(qapp, conn, relogio, atendente):
    cliente = servicos.buscar_clientes(conn, "Leonardo Vieira")[0]
    janela = DialogoAgendamento(conn, atendente, cliente=repositorio.obter_cliente(conn, cliente["id_cliente"]))
    assert sorted(b.text() for b in janela.pet.botoes.values()) == ["Belinha", "Billy", "Nina"]


def test_sem_horario_livre_explica(qapp, conn, relogio, atendente):
    janela = DialogoAgendamento(conn, atendente, id_profissional=_id(conn, "carla.mendes@example.com"))
    servico = consultar_um(conn, "SELECT id_servico FROM servico WHERE nome = 'Banho + tosa'")["id_servico"]
    janela.servico.marcar(servico)  # a Carla só tem 1 hora livre hoje: Banho + tosa (90 min) não cabe
    assert "Nenhum horário livre" in janela.campo_horario.ajuda.text()
