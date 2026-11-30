"""Regras do MVP conferidas no banco de verdade (banco separado: petville_teste).

Precisam do MySQL ligado. Sem ele, o pytest mostra os testes como pulados.
"""

from datetime import datetime, time

import pytest

from petville import repositorio, seguranca, servicos
from petville.db import ErroIntegridade, consultar, consultar_um
from petville.erros import ErroAcesso, ErroRegra, ErroValidacao

pytestmark = pytest.mark.integracao

SENHA = "petville123"


def _agora():
    return datetime.combine(datetime.now().date(), time(11, 20))  # os dados fictícios usam o dia de hoje


@pytest.fixture
def lider(conn):
    return servicos.entrar(conn, "fernanda.rocha@example.com", SENHA)


@pytest.fixture
def atendente(conn):
    return servicos.entrar(conn, "patricia.gomes@example.com", SENHA)


def _status(conn, id_agendamento):
    return consultar_um(conn, "SELECT status FROM agendamento WHERE id_agendamento = %s", (id_agendamento,))["status"]


def _um_agendamento_de_hoje(conn, status):
    return consultar_um(conn, "SELECT id_agendamento FROM agendamento WHERE status = %s "
                              "AND DATE(data_hora_inicio) = CURDATE() ORDER BY id_agendamento LIMIT 1",
                        (status,))["id_agendamento"]


# ---------------------------------------------------------------- acesso

def test_login_do_lider_e_da_atendente(lider, atendente):
    assert lider["lider"] is True and servicos.cargo(lider) == "Atendente líder"
    assert atendente["lider"] is False and servicos.cargo(atendente) == "Atendente"
    assert "senha_hash" not in lider and "sal" not in lider


def test_login_com_senha_errada(conn):
    with pytest.raises(ErroAcesso):
        servicos.entrar(conn, "fernanda.rocha@example.com", "outra-senha")


def test_funcionario_desativado_nao_entra(conn, lider):
    tosador = repositorio.funcionario_por_email(conn, "renato.sousa@example.com")
    servicos.desativar_funcionario(conn, tosador, lider)
    with pytest.raises(ErroAcesso):
        servicos.entrar(conn, "renato.sousa@example.com", SENHA)


# ---------------------------------------------------------------- agenda

def test_agenda_tem_uma_coluna_por_tosador(conn):
    agenda = servicos.montar_agenda(conn, _agora().date(), _agora())
    assert [c["nome"] for c in agenda["colunas"]] == ["João Batista", "Carla Mendes", "Renato Sousa", "Aline Ferreira"]
    assert agenda["total"] == 27
    assert agenda["linha_atual"] == (11 * 60 - 8 * 60) // 30  # a faixa de 11:00 fica marcada


def test_encaixes_nao_comecam_antes_de_agora(conn):
    agenda = servicos.montar_agenda(conn, _agora().date(), _agora())
    inicios = [inicio for c in agenda["colunas"] for inicio, _fim in c["livres"]]
    assert inicios and min(inicios) >= 11 * 60 + 30


def test_confirmacoes_agrupadas_por_tutor(conn):
    grupos = servicos.confirmacoes_do_dia(conn, _agora().date())
    leonardo = next(g for g in grupos if g["tutor"] == "Leonardo Vieira")
    assert len(leonardo["itens"]) == 3  # três pets, uma ligação só


def test_confirmar_grava_no_historico(conn, atendente):
    id_ag = _um_agendamento_de_hoje(conn, "agendado")
    assert servicos.confirmar(conn, [id_ag], atendente) == 1
    assert _status(conn, id_ag) == "confirmado"
    ultimo = consultar_um(conn, "SELECT * FROM historico_agendamento WHERE id_agendamento = %s "
                                "ORDER BY id_historico DESC LIMIT 1", (id_ag,))
    assert (ultimo["status_anterior"], ultimo["status_novo"]) == ("agendado", "confirmado")
    assert ultimo["id_funcionario"] == atendente["id_funcionario"]


def test_cancelar_exige_motivo(conn, atendente):
    id_ag = _um_agendamento_de_hoje(conn, "confirmado")
    with pytest.raises(ErroValidacao) as erro:
        servicos.cancelar(conn, [id_ag], "   ", atendente)
    assert erro.value.campo == "motivo"
    assert _status(conn, id_ag) == "confirmado"


def test_cancelar_nao_apaga(conn, atendente):
    total_antes = repositorio.contar_agendamentos(conn)
    id_ag = _um_agendamento_de_hoje(conn, "confirmado")
    servicos.cancelar(conn, [id_ag], "Tutor pediu por telefone", atendente)
    assert repositorio.contar_agendamentos(conn) == total_antes  # RN04: nada é excluído
    assert _status(conn, id_ag) == "cancelado"
    ultimo = consultar_um(conn, "SELECT motivo FROM historico_agendamento WHERE id_agendamento = %s "
                                "ORDER BY id_historico DESC LIMIT 1", (id_ag,))
    assert ultimo["motivo"] == "Tutor pediu por telefone"


def test_atendimento_concluido_nao_pode_ser_cancelado(conn, atendente):
    id_ag = _um_agendamento_de_hoje(conn, "concluido")
    with pytest.raises(ErroRegra):
        servicos.cancelar(conn, [id_ag], "Engano", atendente)


def test_mais_faltaram(conn):
    nomes = [linha["nome"] for linha in servicos.mais_faltaram(conn)]
    assert nomes[0] == "Daniela Batista"


# ---------------------------------------------------------------- clientes

def test_busca_por_nome_do_pet(conn):
    resultados = servicos.buscar_clientes(conn, "Nina")
    assert len(resultados) == 5
    assert all("Nina" in r["detalhe"] for r in resultados)


def test_busca_por_telefone_com_mascara(conn):
    resultados = servicos.buscar_clientes(conn, "91854-9145")
    assert [r["nome"] for r in resultados] == ["Leonardo Vieira"]


def test_ficha_do_cliente(conn):
    id_cliente = servicos.buscar_clientes(conn, "Leonardo Vieira")[0]["id_cliente"]
    ficha = servicos.ficha_do_cliente(conn, id_cliente, _agora().date())
    assert len(ficha["pets"]) == 3
    assert ficha["agendamentos_hoje"] == 3
    assert ficha["faltas"] >= 1
    assert any(linha["registro"].startswith("Cancelado por") for linha in ficha["historico"])


def test_cadastrar_cliente_com_dois_pets(conn):
    hoje = _agora().date()
    id_cliente = servicos.cadastrar_cliente(
        conn,
        {"nome": "Juliana Costa", "telefone": "(86) 99999-0000", "cpf": "", "email": ""},
        [{"nome": "Thor", "especie": "cao", "porte": "grande"},
         {"nome": "Mia", "especie": "gato", "porte": "pequeno", "data_nascimento": "10/03/2022"}],
        hoje,
    )
    assert [p["nome"] for p in repositorio.pets_do_cliente(conn, id_cliente)] == ["Mia", "Thor"]


def test_pet_invalido_nao_grava_o_tutor(conn):
    antes = servicos.total_clientes(conn)
    with pytest.raises(ErroValidacao):
        servicos.cadastrar_cliente(conn, {"nome": "Juliana Costa", "telefone": "86999990000"},
                                   [{"nome": "Thor", "especie": "cao"}], _agora().date())
    assert servicos.total_clientes(conn) == antes


def test_cpf_repetido(conn):
    cpf = consultar_um(conn, "SELECT cpf FROM cliente WHERE cpf IS NOT NULL LIMIT 1")["cpf"]
    with pytest.raises(ErroValidacao) as erro:
        servicos.cadastrar_cliente(conn, {"nome": "Outra Pessoa", "telefone": "86999990000", "cpf": cpf},
                                   [{"nome": "Bob", "especie": "cao", "porte": "medio"}], _agora().date())
    assert erro.value.campo == "cpf"


# ---------------------------------------------------------------- funcionários

def _novo(**dados):
    base = {"nome": "Juliana Costa", "email": "juliana.costa@example.com", "funcao": "atendente",
            "senha": "senha-forte", "lider": False}
    base.update(dados)
    return base


def test_lider_cadastra_funcionario_que_consegue_entrar(conn, lider):
    servicos.cadastrar_funcionario(conn, _novo(), lider)
    assert servicos.entrar(conn, "juliana.costa@example.com", "senha-forte")["funcao"] == "atendente"


def test_so_o_lider_cadastra(conn, atendente):
    with pytest.raises(ErroAcesso):
        servicos.cadastrar_funcionario(conn, _novo(), atendente)


def test_nao_pode_haver_segundo_lider(conn, lider):
    with pytest.raises(ErroRegra):
        servicos.cadastrar_funcionario(conn, _novo(lider=True), lider)


def test_email_repetido(conn, lider):
    with pytest.raises(ErroValidacao) as erro:
        servicos.cadastrar_funcionario(conn, _novo(email="patricia.gomes@example.com"), lider)
    assert erro.value.campo == "email"


def test_banco_tambem_barra_segundo_lider(conn):
    """Mesmo se alguém gravar direto no banco, a coluna lider_unico impede dois líderes."""
    senha_hash, sal = seguranca.gerar_hash(SENHA)
    with pytest.raises(ErroIntegridade):
        repositorio.inserir_funcionario(conn, "Outro Líder", "atendente", "outro.lider@example.com",
                                        senha_hash, sal, lider=True)


def test_banco_barra_lider_que_nao_e_atendente(conn):
    pymysql = pytest.importorskip("pymysql")
    conn.cursor().execute("UPDATE funcionario SET lider = FALSE")
    senha_hash, sal = seguranca.gerar_hash(SENHA)
    with pytest.raises((pymysql.err.OperationalError, ErroIntegridade)):  # CHECK lider -> atendente
        repositorio.inserir_funcionario(conn, "Tosador Líder", "tosador", "tosador.lider@example.com",
                                        senha_hash, sal, lider=True)


def test_lider_e_o_proprio_usuario_nao_sao_desativados(conn, lider, atendente):
    with pytest.raises(ErroRegra):
        servicos.desativar_funcionario(conn, lider, lider)
    alvo_lider = repositorio.funcionario_por_email(conn, "fernanda.rocha@example.com")
    with pytest.raises(ErroRegra):
        servicos.desativar_funcionario(conn, {**alvo_lider, "id_funcionario": alvo_lider["id_funcionario"]},
                                       {**lider, "id_funcionario": 0})


def test_desativar_e_reativar_mantem_o_cadastro(conn, lider):
    total = len(servicos.listar_funcionarios(conn))
    tosador = repositorio.funcionario_por_email(conn, "joao.batista@example.com")
    servicos.desativar_funcionario(conn, tosador, lider)
    assert len(servicos.listar_funcionarios(conn)) == total
    nomes_agenda = [t["nome"] for t in repositorio.tosadores_ativos(conn)]
    assert "João Batista" not in nomes_agenda
    servicos.reativar_funcionario(conn, tosador, lider)
    assert "João Batista" in [t["nome"] for t in repositorio.tosadores_ativos(conn)]


def test_historico_nunca_fica_sem_responsavel(conn):
    sem_dono = consultar(conn, "SELECT COUNT(*) AS n FROM historico_agendamento WHERE id_funcionario IS NULL")
    assert sem_dono[0]["n"] == 0


def test_conexao_que_caiu_e_reaberta(conn):
    conn.close()  # simula o MySQL derrubando a conexão parada
    assert servicos.total_clientes(conn) == 70
