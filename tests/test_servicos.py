"""Regras de negócio que não dependem do banco."""

from datetime import datetime

import pytest

from petville import servicos
from petville.erros import ErroAcesso, ErroValidacao

ABRE, FECHA = 8 * 60, 18 * 60


def test_proximo_horario_arredonda_para_a_linha_seguinte():
    assert servicos.proximo_horario(11 * 60 + 20) == 11 * 60 + 30
    assert servicos.proximo_horario(11 * 60) == 11 * 60


def test_horarios_livres_acha_lacunas_de_uma_hora():
    ocupados = [(480, 540), (540, 630), (690, 750)]  # 8h-9h, 9h-10h30, 11h30-12h30
    assert servicos.horarios_livres(ocupados, ABRE, FECHA, 60) == [(630, 690), (750, FECHA)]


def test_lacuna_menor_que_o_minimo_nao_e_encaixe():
    ocupados = [(480, 600), (630, 1080)]  # sobra só 10h-10h30
    assert servicos.horarios_livres(ocupados, ABRE, FECHA, 60) == []


def test_horario_que_ja_passou_nao_vira_encaixe():
    ocupados = [(600, 660)]  # 10h-11h
    livres = servicos.horarios_livres(ocupados, ABRE, FECHA, 60, a_partir=11 * 60 + 20)
    assert livres == [(690, FECHA)]  # começa em 11:30, não às 8h


def test_agenda_vazia_e_um_unico_encaixe():
    assert servicos.horarios_livres([], ABRE, FECHA, 60) == [(ABRE, FECHA)]


def test_agrupar_por_tutor_mantem_a_ordem():
    ags = [
        {"id_cliente": 7, "tutor": "Leonardo", "telefone": "86", "pet": "Belinha"},
        {"id_cliente": 3, "tutor": "Karina", "telefone": "86", "pet": "Estrela"},
        {"id_cliente": 7, "tutor": "Leonardo", "telefone": "86", "pet": "Nina"},
    ]
    grupos = servicos.agrupar_por_tutor(ags)
    assert [g["tutor"] for g in grupos] == ["Leonardo", "Karina"]
    assert [i["pet"] for i in grupos[0]["itens"]] == ["Belinha", "Nina"]


def _linha(status, **extra):
    base = {"status": status, "registro_status": status, "registro_por": "Patrícia Gomes",
            "registro_data": datetime(2026, 11, 19, 10, 0), "registro_motivo": None,
            "data_origem": None, "data_nova": None}
    base.update(extra)
    return base


def test_texto_do_registro_conta_quem_fez_o_que():
    assert servicos.texto_do_registro(_linha("cancelado", registro_motivo="Tutor viajou")) == \
        "Cancelado por Patrícia Gomes · motivo: Tutor viajou"
    assert servicos.texto_do_registro(_linha("faltou")) == "Falta registrada por Patrícia Gomes"
    assert servicos.texto_do_registro(_linha("remarcado", data_nova=datetime(2026, 11, 13, 9))) == \
        "Remarcado para 13/11 às 09:00 por Patrícia Gomes"
    assert servicos.texto_do_registro(_linha("remarcado", data_nova=datetime(2026, 11, 13, 9),
                                             registro_motivo="Pedido do tutor")) == \
        "Remarcado para 13/11 às 09:00 por Patrícia Gomes · motivo: Pedido do tutor"
    assert servicos.texto_do_registro(_linha("concluido", data_origem=datetime(2026, 10, 30, 9))) == \
        "Remarcado de 30/10"
    assert servicos.texto_do_registro(_linha("confirmado")) == "Confirmado por Patrícia Gomes em 19/11"


def test_pode_desativar():
    lider = {"id_funcionario": 1, "lider": True, "ativo": True}
    tosador = {"id_funcionario": 4, "lider": False, "ativo": True}
    inativo = {"id_funcionario": 5, "lider": False, "ativo": False}
    assert servicos.pode_desativar(tosador, lider)
    assert not servicos.pode_desativar(lider, lider)       # o líder não sai
    assert not servicos.pode_desativar(inativo, lider)     # já está desativado
    assert not servicos.pode_desativar(tosador, tosador)   # ninguém desativa a si mesmo


def test_so_o_lider_passa():
    servicos.exigir_lider({"lider": True})
    with pytest.raises(ErroAcesso):
        servicos.exigir_lider({"lider": False})


def test_cliente_sem_pet_e_recusado_antes_de_ir_ao_banco(hoje):
    with pytest.raises(ErroValidacao) as erro:
        servicos.cadastrar_cliente(None, {"nome": "Ana Souza", "telefone": "86912345678"}, [], hoje)
    assert erro.value.campo == "pet0.nome"


def test_cargo():
    assert servicos.cargo({"lider": True, "funcao": "atendente"}) == "Atendente líder"
    assert servicos.cargo({"lider": False, "funcao": "tosador"}) == "Tosador"


# ---------------------------------------------------------------- horários para agendar (RF03, RN03)

def _horas(minutos):
    return [f"{m // 60:02d}:{m % 60:02d}" for m in minutos]


def test_agenda_vazia_aceita_de_meia_em_meia_hora_ate_caber():
    livres = servicos.inicios_livres([], 60, ABRE, FECHA)
    assert _horas(livres)[:3] == ["08:00", "08:30", "09:00"]
    assert _horas(livres)[-1] == "17:00"  # 17:00 + 60 min = 18:00, o fechamento
    assert _horas(servicos.inicios_livres([], 90, ABRE, FECHA))[-1] == "16:30"


def test_horario_que_cruza_outro_atendimento_nao_aparece():
    ocupados = [(600, 690)]  # 10:00 às 11:30
    livres = _horas(servicos.inicios_livres(ocupados, 60, ABRE, FECHA))
    assert "09:00" in livres         # termina 10:00, quando o outro começa: pode
    assert "09:30" not in livres     # 09:30 às 10:30 cruza
    assert "11:00" not in livres
    assert "11:30" in livres         # começa quando o outro termina: pode


def test_so_horarios_que_ainda_nao_comecaram():
    livres = _horas(servicos.inicios_livres([], 60, ABRE, FECHA, depois_de=11 * 60 + 20))
    assert livres[0] == "11:30"
    assert _horas(servicos.inicios_livres([], 60, ABRE, FECHA, depois_de=11 * 60 + 30))[0] == "12:00"


# ---------------------------------------------------------------- ações do bloco da agenda

def _ag(status, hora):
    return {"status": status, "data_hora_inicio": datetime(2026, 12, 1, hora, 0)}


AGORA = datetime(2026, 12, 1, 11, 20)


def test_antes_do_horario_confirmar_remarcar_e_cancelar():
    assert servicos.acoes_possiveis(_ag("agendado", 13), AGORA) == ["confirmar", "remarcar", "cancelar"]
    assert servicos.acoes_possiveis(_ag("confirmado", 13), AGORA) == ["remarcar", "cancelar"]


def test_depois_do_horario_concluir_ou_registrar_falta():
    assert servicos.acoes_possiveis(_ag("confirmado", 10), AGORA) == ["concluir", "faltou"]
    assert servicos.acoes_possiveis(_ag("agendado", 10), AGORA) == ["concluir", "faltou"]


@pytest.mark.parametrize("status", ["concluido", "faltou", "cancelado", "remarcado"])
def test_status_final_nao_tem_acao(status):
    assert servicos.acoes_possiveis(_ag(status, 10), AGORA) == []
    assert servicos.acoes_possiveis(_ag(status, 13), AGORA) == []
