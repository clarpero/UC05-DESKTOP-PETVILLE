"""Remarcação (RF04, RF09): serviço e janela, ligados ao banco de teste (petville_teste).

Nos dados de exemplo, o Leonardo Vieira tem três pets às 13:00 de hoje, cada um com um
tosador: Billy com a Carla, Nina com o Renato e Belinha com o João. O relógio fica parado
às 11:20, como nos outros testes.
"""

from datetime import datetime, time, timedelta

import pytest
from PySide6.QtWidgets import QDialog

from petville import config, repositorio, servicos
from petville.db import consultar, consultar_um
from petville.erros import ErroRegra, ErroValidacao
from petville.ui.dialogo_remarcacao import DialogoRemarcacao

pytestmark = pytest.mark.integracao

ACEITO = QDialog.DialogCode.Accepted.value
AGORA = datetime.combine(datetime.now().date(), time(11, 20))


@pytest.fixture
def atendente(conn):
    return servicos.entrar(conn, "patricia.gomes@example.com", "petville123")


@pytest.fixture
def relogio(monkeypatch):
    monkeypatch.setattr(config, "AGORA_FIXA", AGORA)


def _tosador(conn, email):
    return repositorio.funcionario_por_email(conn, email)["id_funcionario"]


def _leonardo(conn):
    """Os três agendamentos do Leonardo hoje, pelo nome do pet."""
    linhas = consultar(conn, repositorio.SELECT_AGENDAMENTO + "WHERE c.nome = 'Leonardo Vieira' "
                       "AND DATE(a.data_hora_inicio) = CURDATE() ORDER BY p.nome")
    return {linha["pet"]: linha for linha in linhas}


def _as(dia, hora, minuto=0):
    return datetime.combine(dia, time(hora, minuto))


def _status(conn, id_agendamento):
    return consultar_um(conn, "SELECT status FROM agendamento WHERE id_agendamento = %s",
                        (id_agendamento,))["status"]


# ---------------------------------------------------------------- serviço

def test_remarcar_os_tres_pets_para_amanha(conn, atendente):
    ags = _leonardo(conn)
    amanha = AGORA.date() + timedelta(days=1)
    trocas = [{"id_agendamento": ag["id_agendamento"], "id_profissional": ag["id_profissional"],
               "inicio": _as(amanha, 9)} for ag in ags.values()]
    novos = servicos.remarcar(conn, trocas, atendente, AGORA, "  Tutor   viajou ")
    assert len(novos) == 3

    for ag in ags.values():  # o antigo continua no banco, como remarcado (RN04: nada é apagado)
        assert _status(conn, ag["id_agendamento"]) == "remarcado"
        historico = consultar_um(conn, "SELECT status_anterior, status_novo, motivo, id_funcionario "
                                       "FROM historico_agendamento WHERE id_agendamento = %s "
                                       "ORDER BY id_historico DESC LIMIT 1", (ag["id_agendamento"],))
        assert historico == {"status_anterior": "agendado", "status_novo": "remarcado", "motivo": "Tutor viajou",
                             "id_funcionario": atendente["id_funcionario"]}

    gravados = consultar(conn, "SELECT id_agendamento_origem, id_pet, id_servico, id_profissional, status, "
                               "data_hora_inicio FROM agendamento WHERE id_agendamento IN (%s, %s, %s)", tuple(novos))
    origens = {ag["id_agendamento"]: ag for ag in ags.values()}
    for novo in gravados:
        antigo = origens[novo["id_agendamento_origem"]]
        assert novo["status"] == "agendado" and novo["data_hora_inicio"] == _as(amanha, 9)
        assert (novo["id_pet"], novo["id_servico"], novo["id_profissional"]) == \
            (antigo["id_pet"], antigo["id_servico"], antigo["id_profissional"])


def test_remarcado_sai_da_agenda_e_libera_o_horario(conn, atendente):
    billy = _leonardo(conn)["Billy"]
    carla = billy["id_profissional"]
    servicos.remarcar(conn, [{"id_agendamento": billy["id_agendamento"], "id_profissional": carla,
                              "inicio": _as(AGORA.date(), 12)}], atendente, AGORA)
    livres = servicos.horarios_para_agendar(conn, AGORA.date(), carla, 60, AGORA)
    assert 13 * 60 in livres and 12 * 60 not in livres
    agenda = repositorio.agenda_do_dia(conn, AGORA.date())
    assert billy["id_agendamento"] not in [ag["id_agendamento"] for ag in agenda]


def test_horario_antigo_conta_como_livre(conn):
    billy = _leonardo(conn)["Billy"]
    carla = billy["id_profissional"]
    sem = servicos.horarios_para_agendar(conn, AGORA.date(), carla, 60, AGORA, billy["id_pet"])
    com = servicos.horarios_para_agendar(conn, AGORA.date(), carla, 60, AGORA, billy["id_pet"],
                                         ignorar=[billy["id_agendamento"]])
    assert 13 * 60 not in sem and 13 * 60 in com
    com_extra = servicos.horarios_para_agendar(conn, AGORA.date(), carla, 60, AGORA, billy["id_pet"],
                                               ignorar=[billy["id_agendamento"]], extras=[(12 * 60, 13 * 60)])
    assert 12 * 60 not in com_extra and 13 * 60 in com_extra


def test_trocar_os_tosadores_entre_os_pets(conn, atendente):
    """Billy vai para o horário do Renato e Nina para o da Carla: os dois horários antigos ficam livres."""
    ags = _leonardo(conn)
    billy, nina = ags["Billy"], ags["Nina"]
    novos = servicos.remarcar(conn, [
        {"id_agendamento": billy["id_agendamento"], "id_profissional": nina["id_profissional"],
         "inicio": billy["data_hora_inicio"]},
        {"id_agendamento": nina["id_agendamento"], "id_profissional": billy["id_profissional"],
         "inicio": nina["data_hora_inicio"]},
    ], atendente, AGORA)
    assert len(novos) == 2


def test_horarios_novos_que_se_cruzam_sao_recusados(conn, atendente):
    ags = _leonardo(conn)
    carla = ags["Billy"]["id_profissional"]
    trocas = [{"id_agendamento": ags[nome]["id_agendamento"], "id_profissional": carla,
               "inicio": _as(AGORA.date(), 12)} for nome in ("Billy", "Nina")]
    with pytest.raises(ErroRegra, match="se cruzam"):
        servicos.remarcar(conn, trocas, atendente, AGORA)
    assert {_status(conn, ags[nome]["id_agendamento"]) for nome in ("Billy", "Nina")} == {"agendado"}


def test_conflito_com_outro_atendimento_nao_muda_nenhum(conn, atendente):
    ags = _leonardo(conn)
    amanha = AGORA.date() + timedelta(days=1)
    renato = _tosador(conn, "renato.sousa@example.com")
    trocas = [  # Belinha vai bem para amanhã, mas Billy cai no horário do Marley com o Renato (14:00)
        {"id_agendamento": ags["Belinha"]["id_agendamento"], "id_profissional": ags["Belinha"]["id_profissional"],
         "inicio": _as(amanha, 10)},
        {"id_agendamento": ags["Billy"]["id_agendamento"], "id_profissional": renato, "inicio": _as(AGORA.date(), 14)},
    ]
    with pytest.raises(ErroRegra, match="Marley"):
        servicos.remarcar(conn, trocas, atendente, AGORA)
    assert _status(conn, ags["Belinha"]["id_agendamento"]) == "agendado"  # tudo ou nada
    assert consultar_um(conn, "SELECT COUNT(*) n FROM agendamento WHERE DATE(data_hora_inicio) = %s",
                        (amanha,))["n"] == 0


def test_horario_que_ja_comecou_nao_e_remarcado(conn, atendente):
    comecou = consultar_um(conn, repositorio.SELECT_AGENDAMENTO + "WHERE a.status = 'confirmado' "
                                 "AND a.data_hora_inicio <= %s AND DATE(a.data_hora_inicio) = CURDATE() LIMIT 1",
                           (AGORA,))
    with pytest.raises(ErroRegra, match="já começou"):
        servicos.remarcar(conn, [{"id_agendamento": comecou["id_agendamento"],
                                  "id_profissional": comecou["id_profissional"],
                                  "inicio": _as(AGORA.date(), 17)}], atendente, AGORA)


def test_mesmo_horario_e_mesmo_tosador_nao_e_remarcacao(conn, atendente):
    billy = _leonardo(conn)["Billy"]
    with pytest.raises(ErroValidacao, match="horário novo"):
        servicos.remarcar(conn, [{"id_agendamento": billy["id_agendamento"],
                                  "id_profissional": billy["id_profissional"],
                                  "inicio": billy["data_hora_inicio"]}], atendente, AGORA)


def test_remarcado_nao_e_remarcado_de_novo(conn, atendente):
    billy = _leonardo(conn)["Billy"]
    troca = {"id_agendamento": billy["id_agendamento"], "id_profissional": billy["id_profissional"],
             "inicio": _as(AGORA.date(), 12)}
    servicos.remarcar(conn, [troca], atendente, AGORA)
    with pytest.raises(ErroRegra, match="já foi"):
        servicos.remarcar(conn, [dict(troca, inicio=_as(AGORA.date(), 17))], atendente, AGORA)


def test_horario_passado_e_recusado(conn, atendente):
    billy = _leonardo(conn)["Billy"]
    with pytest.raises(ErroValidacao, match="Billy: Esse horário já passou"):
        servicos.remarcar(conn, [{"id_agendamento": billy["id_agendamento"],
                                  "id_profissional": billy["id_profissional"],
                                  "inicio": _as(AGORA.date(), 11)}], atendente, AGORA)


# ---------------------------------------------------------------- janela

def _horarios(linha):
    return [linha.grupo.id(b) for b in linha.grupo.buttons()]


def test_janela_tira_o_horario_escolhido_para_o_outro_pet(qapp, conn, relogio, atendente):
    ags = _leonardo(conn)
    janela = DialogoRemarcacao(conn, atendente, [ags["Billy"], ags["Nina"]])
    billy, nina = janela.linhas
    assert billy.tosador.valor() == ags["Billy"]["id_profissional"]  # começa com o tosador de antes
    assert 13 * 60 in _horarios(billy)  # o horário antigo aparece como livre

    nina.tosador.marcar(ags["Billy"]["id_profissional"])  # os dois com a Carla
    billy.grupo.button(12 * 60).click()
    assert 12 * 60 not in _horarios(nina)  # a Carla já fica com o Billy das 12:00 às 13:00
    nina.grupo.button(13 * 60).click()
    janela.salvar()
    assert janela.result() == ACEITO
    assert len(janela.ids_novos) == 2
    assert {_status(conn, ag["id_agendamento"]) for ag in (ags["Billy"], ags["Nina"])} == {"remarcado"}


def test_janela_sem_horario_avisa_e_nao_fecha(qapp, conn, relogio, atendente):
    janela = DialogoRemarcacao(conn, atendente, [_leonardo(conn)["Belinha"]])
    janela.salvar()
    assert janela.result() != ACEITO
    assert "Escolha o horário novo de Belinha" in janela.erro.text()


def test_janela_muda_de_dia(qapp, conn, relogio, atendente):
    janela = DialogoRemarcacao(conn, atendente, [_leonardo(conn)["Belinha"]])
    linha = janela.linhas[0]
    hoje = _horarios(linha)
    assert min(hoje) >= 11 * 60 + 30  # hoje, só depois das 11:20
    janela.seletor_dia.mudar(1)
    assert janela.dia == AGORA.date() + timedelta(days=1)
    assert min(_horarios(linha)) == 8 * 60  # amanhã, desde a abertura
    linha.grupo.button(8 * 60).click()
    janela.salvar()
    assert janela.result() == ACEITO
    novo = consultar_um(conn, "SELECT data_hora_inicio FROM agendamento WHERE id_agendamento = %s",
                        (janela.ids_novos[0],))
    assert novo["data_hora_inicio"] == _as(AGORA.date() + timedelta(days=1), 8)
