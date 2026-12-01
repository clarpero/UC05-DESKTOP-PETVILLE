"""Painel "A confirmar hoje": os botões valem só para os pets marcados no cartão do tutor."""

from datetime import datetime, time

import pytest
from PySide6.QtWidgets import QInputDialog

from petville import config, servicos
from petville.db import consultar
from petville.ui.pagina_agenda import CartaoConfirmacao, PaginaAgenda


def _grupo(*pets):
    inicio = datetime(2026, 12, 1, 13, 0)
    itens = [{"id_agendamento": i, "pet": pet, "servico": "Banho", "profissional": "João Batista",
              "data_hora_inicio": inicio} for i, pet in enumerate(pets, start=1)]
    return {"id_cliente": 9, "tutor": "Leonardo Vieira", "telefone": "86918549145", "itens": itens}


def _ouvir(sinal):
    recebidos = []
    sinal.connect(lambda itens: recebidos.append([item["id_agendamento"] for item in itens]))
    return recebidos


def test_comeca_com_todos_os_pets_marcados(qapp):
    cartao = CartaoConfirmacao(_grupo("Belinha", "Billy", "Nina"))
    confirmados = _ouvir(cartao.confirmar)
    cartao.botoes["confirmar"].click()
    assert confirmados == [[1, 2, 3]]  # uma ligação confirma todos, como antes


def test_confirmar_so_os_pets_marcados(qapp):
    cartao = CartaoConfirmacao(_grupo("Belinha", "Billy", "Nina"))
    confirmados, cancelados = _ouvir(cartao.confirmar), _ouvir(cartao.cancelar)
    cartao.caixas[3].setChecked(False)  # a Nina está doente
    cartao.botoes["confirmar"].click()
    cartao.botoes["cancelar"].click()
    assert confirmados == [[1, 2]]
    assert cancelados == [[1, 2]]


def test_sem_pet_marcado_os_botoes_ficam_desligados(qapp):
    cartao = CartaoConfirmacao(_grupo("Belinha", "Billy"))
    for caixa in cartao.caixas.values():
        caixa.setChecked(False)
    assert not any(b.isEnabled() for b in cartao.botoes.values())
    cartao.caixas[2].setChecked(True)
    assert all(b.isEnabled() for b in cartao.botoes.values())


def test_um_agendamento_so_nao_tem_caixa(qapp):
    cartao = CartaoConfirmacao(_grupo("Estrela"))
    confirmados = _ouvir(cartao.confirmar)
    assert cartao.caixas == {}
    cartao.botoes["confirmar"].click()
    assert confirmados == [[1]]


# ---------------------------------------------------------------- na agenda, com o banco de teste

@pytest.fixture
def pagina(qapp, conn, monkeypatch):
    monkeypatch.setattr(config, "AGORA_FIXA", datetime.combine(datetime.now().date(), time(11, 20)))
    atendente = servicos.entrar(conn, "patricia.gomes@example.com", "petville123")
    pagina = PaginaAgenda(conn, atendente)
    pagina.atualizar()
    return pagina


def _cartao(pagina, tutor):
    for i in range(pagina.lay_cartoes.count()):
        widget = pagina.lay_cartoes.itemAt(i).widget()
        if isinstance(widget, CartaoConfirmacao) and widget.itens[0]["tutor"] == tutor:
            return widget
    return None


def _status_do_leonardo(conn):
    linhas = consultar(conn, "SELECT p.nome, a.status FROM agendamento a JOIN pet p ON p.id_pet = a.id_pet "
                             "JOIN cliente c ON c.id_cliente = p.id_cliente WHERE c.nome = 'Leonardo Vieira' "
                             "AND DATE(a.data_hora_inicio) = CURDATE()")
    return {linha["nome"]: linha["status"] for linha in linhas}


@pytest.mark.integracao
def test_confirmar_dois_pets_e_cancelar_o_terceiro(pagina, conn, monkeypatch):
    cartao = _cartao(pagina, "Leonardo Vieira")
    nina = next(item["id_agendamento"] for item in cartao.itens if item["pet"] == "Nina")
    cartao.caixas[nina].setChecked(False)
    cartao.botoes["confirmar"].click()
    assert _status_do_leonardo(conn) == {"Belinha": "confirmado", "Billy": "confirmado", "Nina": "agendado"}

    perguntas = []
    def responder(_pai, _titulo, texto):
        perguntas.append(texto)
        return "Pet doente", True
    monkeypatch.setattr(QInputDialog, "getText", responder)
    cartao = _cartao(pagina, "Leonardo Vieira")  # o cartão foi refeito: só a Nina continua a confirmar
    assert [item["pet"] for item in cartao.itens] == ["Nina"]
    cartao.botoes["cancelar"].click()
    assert "Nina" in perguntas[0] and "Belinha" not in perguntas[0]
    assert _status_do_leonardo(conn) == {"Belinha": "confirmado", "Billy": "confirmado", "Nina": "cancelado"}
    assert _cartao(pagina, "Leonardo Vieira") is None
