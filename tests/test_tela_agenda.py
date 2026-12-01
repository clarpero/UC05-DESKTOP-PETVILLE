"""Menu do bloco da agenda: concluir, registrar falta, confirmar, remarcar e cancelar (banco de teste)."""

from datetime import datetime, time, timedelta

import pytest
from PySide6.QtWidgets import QInputDialog, QMessageBox

from petville import config, repositorio, servicos
from petville.db import consultar_um
from petville.ui import pagina_agenda
from petville.ui.pagina_agenda import PaginaAgenda

pytestmark = pytest.mark.integracao

AGORA = datetime.combine(datetime.now().date(), time(11, 20))


@pytest.fixture
def pagina(qapp, conn, monkeypatch):
    monkeypatch.setattr(config, "AGORA_FIXA", AGORA)
    atendente = servicos.entrar(conn, "patricia.gomes@example.com", "petville123")
    pagina = PaginaAgenda(conn, atendente)
    pagina.atualizar()
    return pagina


def _ag(conn, status, ja_comecou):
    filtro = "<=" if ja_comecou else ">"
    linha = consultar_um(conn, "SELECT id_agendamento FROM agendamento WHERE status = %s AND "
                               f"DATE(data_hora_inicio) = CURDATE() AND data_hora_inicio {filtro} %s "
                               "ORDER BY id_agendamento LIMIT 1", (status, AGORA))
    return repositorio.obter_agendamentos(conn, [linha["id_agendamento"]])[0]


def _textos(menu):
    return [acao.text() for acao in menu.actions() if not acao.isSeparator() and acao.isEnabled()]


def _status(conn, ag):
    return consultar_um(conn, "SELECT status FROM agendamento WHERE id_agendamento = %s",
                        (ag["id_agendamento"],))["status"]


def test_menu_depois_do_horario(pagina, conn):
    assert _textos(pagina.montar_menu(_ag(conn, "confirmado", True))) == ["Concluir atendimento", "Registrar falta…"]


def test_menu_antes_do_horario(pagina, conn):
    assert _textos(pagina.montar_menu(_ag(conn, "agendado", False))) == ["Confirmar", "Remarcar", "Cancelar…"]


def test_menu_de_atendimento_concluido_nao_tem_acao(pagina, conn):
    assert _textos(pagina.montar_menu(_ag(conn, "concluido", True))) == []


def test_registrar_falta_pelo_menu_pergunta_antes(pagina, conn, monkeypatch):
    ag = _ag(conn, "confirmado", True)
    monkeypatch.setattr(QMessageBox, "question", lambda *_a, **_k: QMessageBox.StandardButton.No)
    pagina.executar("faltou", ag)
    assert _status(conn, ag) == "confirmado"  # respondeu Não: nada muda
    monkeypatch.setattr(QMessageBox, "question", lambda *_a, **_k: QMessageBox.StandardButton.Yes)
    pagina.executar("faltou", ag)
    assert _status(conn, ag) == "faltou"


def test_concluir_pelo_menu(pagina, conn):
    ag = _ag(conn, "confirmado", True)
    pagina.executar("concluir", ag)
    assert _status(conn, ag) == "concluido"


def test_cancelar_confirmado_pelo_menu(pagina, conn, monkeypatch):
    ag = _ag(conn, "confirmado", False)
    monkeypatch.setattr(QInputDialog, "getText", lambda *_a, **_k: ("Tutor viajou", True))
    pagina.executar("cancelar", ag)
    assert _status(conn, ag) == "cancelado"


def test_remarcar_pelo_menu_abre_a_janela_e_mostra_o_dia_novo(pagina, conn, monkeypatch):
    ag = _ag(conn, "agendado", False)
    abertas = []

    def escolher_amanha(janela):
        abertas.append([item["id_agendamento"] for item in janela.itens])
        janela.seletor_dia.mudar(1)
        janela.linhas[0].grupo.buttons()[0].click()
        janela.salvar()
        return janela.result()

    monkeypatch.setattr(pagina_agenda.DialogoRemarcacao, "exec", escolher_amanha)
    pagina.executar("remarcar", ag)
    assert abertas == [[ag["id_agendamento"]]]
    assert _status(conn, ag) == "remarcado"
    assert pagina.dia == AGORA.date() + timedelta(days=1)  # a agenda vai para o dia novo
