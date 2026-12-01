"""Regras do MVP conferidas no banco de verdade (banco separado: petville_teste).

Precisam do MySQL ligado. Sem ele, o pytest mostra os testes como pulados.
"""

from datetime import datetime, time, timedelta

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


def _um_agendamento_de_hoje(conn, status, ja_comecou=None):
    """Um agendamento de hoje com o status pedido; com ja_comecou, antes ou depois das 11:20."""
    filtro = {None: "", True: "AND data_hora_inicio <= %s ", False: "AND data_hora_inicio > %s "}[ja_comecou]
    parametros = (status,) if ja_comecou is None else (status, _agora())
    return consultar_um(conn, "SELECT id_agendamento FROM agendamento WHERE status = %s "
                              "AND DATE(data_hora_inicio) = CURDATE() " + filtro +
                              "ORDER BY id_agendamento LIMIT 1", parametros)["id_agendamento"]


# ---------------------------------------------------------------- acesso

def test_login_do_lider_e_da_atendente(lider, atendente):
    assert lider["lider"] is True and servicos.cargo(lider) == "Atendente líder"
    assert atendente["lider"] is False and servicos.cargo(atendente) == "Atendente"
    assert "senha_hash" not in lider and "sal" not in lider


def test_login_com_senha_errada(conn):
    with pytest.raises(ErroAcesso):
        servicos.entrar(conn, "fernanda.rocha@example.com", "outra-senha")


def test_funcionario_desativado_nao_entra(conn, lider):
    veterinaria = repositorio.funcionario_por_email(conn, "camila.araujo@example.com")
    servicos.desativar_funcionario(conn, veterinaria, lider)
    with pytest.raises(ErroAcesso):
        servicos.entrar(conn, "camila.araujo@example.com", SENHA)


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
    id_ag = _um_agendamento_de_hoje(conn, "confirmado", ja_comecou=False)
    with pytest.raises(ErroValidacao) as erro:
        servicos.cancelar(conn, [id_ag], "   ", atendente, _agora())
    assert erro.value.campo == "motivo"
    assert _status(conn, id_ag) == "confirmado"


def test_cancelar_nao_apaga(conn, atendente):
    total_antes = repositorio.contar_agendamentos(conn)
    id_ag = _um_agendamento_de_hoje(conn, "confirmado", ja_comecou=False)
    servicos.cancelar(conn, [id_ag], "Tutor pediu por telefone", atendente, _agora())
    assert repositorio.contar_agendamentos(conn) == total_antes  # RN04: nada é excluído
    assert _status(conn, id_ag) == "cancelado"
    ultimo = consultar_um(conn, "SELECT motivo FROM historico_agendamento WHERE id_agendamento = %s "
                                "ORDER BY id_historico DESC LIMIT 1", (id_ag,))
    assert ultimo["motivo"] == "Tutor pediu por telefone"


def test_atendimento_concluido_nao_pode_ser_cancelado(conn, atendente):
    id_ag = _um_agendamento_de_hoje(conn, "concluido")
    with pytest.raises(ErroRegra):
        servicos.cancelar(conn, [id_ag], "Engano", atendente, _agora())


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


def _tosador_novo(conn, lider):
    """Um tosador sem nenhum agendamento (os da equipe de exemplo têm horários hoje)."""
    servicos.cadastrar_funcionario(conn, _novo(nome="Diego Lima", email="diego.lima@example.com",
                                               funcao="tosador"), lider)
    return repositorio.funcionario_por_email(conn, "diego.lima@example.com")


def test_desativar_e_reativar_mantem_o_cadastro(conn, lider):
    tosador = _tosador_novo(conn, lider)
    total = len(servicos.listar_funcionarios(conn))
    servicos.desativar_funcionario(conn, tosador, lider)
    assert len(servicos.listar_funcionarios(conn)) == total
    nomes_agenda = [t["nome"] for t in repositorio.tosadores_ativos(conn)]
    assert "Diego Lima" not in nomes_agenda
    servicos.reativar_funcionario(conn, tosador, lider)
    assert "Diego Lima" in [t["nome"] for t in repositorio.tosadores_ativos(conn)]


def test_tosador_com_agendamentos_em_aberto_nao_e_desativado(conn, lider):
    """Os horários dele sumiriam da agenda (uma coluna por tosador ativo) e ficariam sem ninguém."""
    joao = repositorio.funcionario_por_email(conn, "joao.batista@example.com")
    with pytest.raises(ErroRegra, match="em aberto"):
        servicos.desativar_funcionario(conn, joao, lider)
    assert "João Batista" in [t["nome"] for t in repositorio.tosadores_ativos(conn)]


def test_historico_nunca_fica_sem_responsavel(conn):
    sem_dono = consultar(conn, "SELECT COUNT(*) AS n FROM historico_agendamento WHERE id_funcionario IS NULL")
    assert sem_dono[0]["n"] == 0


def test_conexao_que_caiu_e_reaberta(conn):
    conn.close()  # simula o MySQL derrubando a conexão parada
    assert servicos.total_clientes(conn) == 70


# ---------------------------------------------------------------- cadastro de agendamento (RF03, RF07, RN03)

def _inicio(hora, minuto=0):
    return datetime.combine(_agora().date(), time(hora, minuto))


def _pet_livre_hoje(conn):
    """Um pet sem nenhum agendamento hoje, para não esbarrar nos dados de exemplo."""
    return consultar_um(conn, "SELECT id_pet, nome FROM pet WHERE id_pet NOT IN (SELECT id_pet FROM agendamento "
                              "WHERE DATE(data_hora_inicio) = CURDATE()) ORDER BY id_pet LIMIT 1")


def _servico(conn, nome):
    return consultar_um(conn, "SELECT id_servico FROM servico WHERE nome = %s", (nome,))["id_servico"]


def _tosador(conn, email):
    return repositorio.funcionario_por_email(conn, email)["id_funcionario"]


def test_agendar_em_horario_livre_grava_agenda_e_historico(conn, atendente):
    pet = _pet_livre_hoje(conn)
    joao = _tosador(conn, "joao.batista@example.com")
    novo = servicos.agendar(conn, {"id_pet": pet["id_pet"], "id_servico": _servico(conn, "Banho"),
                                   "id_profissional": joao, "inicio": _inicio(16, 30),
                                   "observacao": "  medo   do secador "}, atendente, _agora())
    gravado = consultar_um(conn, "SELECT status, observacao FROM agendamento WHERE id_agendamento = %s", (novo,))
    assert gravado == {"status": "agendado", "observacao": "medo do secador"}
    historico = consultar_um(conn, "SELECT status_anterior, status_novo, id_funcionario FROM historico_agendamento "
                                   "WHERE id_agendamento = %s", (novo,))
    assert historico == {"status_anterior": None, "status_novo": "agendado",
                         "id_funcionario": atendente["id_funcionario"]}
    a_confirmar = [item["id_agendamento"] for grupo in servicos.confirmacoes_do_dia(conn, _agora().date())
                   for item in grupo["itens"]]
    assert novo in a_confirmar  # entra direto em "A confirmar hoje"


def test_horario_do_tosador_ocupado_e_recusado(conn, atendente):
    pet = _pet_livre_hoje(conn)
    joao = _tosador(conn, "joao.batista@example.com")
    antes = repositorio.contar_agendamentos(conn)
    with pytest.raises(ErroRegra, match="João Batista já atende"):
        servicos.agendar(conn, {"id_pet": pet["id_pet"], "id_servico": _servico(conn, "Banho"),
                                "id_profissional": joao, "inicio": _inicio(12, 0)}, atendente, _agora())
    assert repositorio.contar_agendamentos(conn) == antes  # nada gravado


def test_pet_nao_fica_em_dois_atendimentos_ao_mesmo_tempo(conn, atendente):
    pet = _pet_livre_hoje(conn)
    banho = _servico(conn, "Banho")
    servicos.agendar(conn, {"id_pet": pet["id_pet"], "id_servico": banho,
                            "id_profissional": _tosador(conn, "joao.batista@example.com"),
                            "inicio": _inicio(16, 30)}, atendente, _agora())
    with pytest.raises(ErroRegra, match="Um pet não pode estar em dois atendimentos"):
        servicos.agendar(conn, {"id_pet": pet["id_pet"], "id_servico": banho,
                                "id_profissional": _tosador(conn, "aline.ferreira@example.com"),
                                "inicio": _inicio(17, 0)}, atendente, _agora())


def test_cancelamento_libera_o_horario(conn, atendente):
    renato = _tosador(conn, "renato.sousa@example.com")
    ocupado = consultar_um(conn, "SELECT id_agendamento, data_hora_inicio FROM agendamento WHERE id_profissional = %s "
                                 "AND status IN ('agendado', 'confirmado') AND data_hora_inicio > %s "
                                 "ORDER BY data_hora_inicio LIMIT 1", (renato, _agora()))
    pet = _pet_livre_hoje(conn)
    dados = {"id_pet": pet["id_pet"], "id_servico": _servico(conn, "Banho"), "id_profissional": renato,
             "inicio": ocupado["data_hora_inicio"]}
    with pytest.raises(ErroRegra):
        servicos.agendar(conn, dados, atendente, _agora())
    servicos.cancelar(conn, [ocupado["id_agendamento"]], "Tutor desistiu", atendente, _agora())
    assert servicos.agendar(conn, dados, atendente, _agora())  # a vaga voltou (RN03)


@pytest.mark.parametrize("ajuste,campo", [
    ({"inicio": None}, "hora"),
    ({"inicio": "passado"}, "hora"),
    ({"inicio": "termina_tarde"}, "hora"),
    ({"inicio": "quebrado"}, "hora"),
    ({"email": "camila.araujo@example.com"}, "profissional"),
    ({"id_pet": None}, "pet"),
    ({"id_servico": None}, "servico"),
])
def test_dados_invalidos_apontam_o_campo(conn, atendente, ajuste, campo):
    pet = _pet_livre_hoje(conn)
    horarios = {None: None, "passado": _inicio(9), "termina_tarde": _inicio(17), "quebrado": _inicio(15, 10)}
    dados = {"id_pet": pet["id_pet"], "id_servico": _servico(conn, "Banho + tosa"),
             "id_profissional": _tosador(conn, ajuste.get("email", "aline.ferreira@example.com")),
             "inicio": horarios[ajuste["inicio"]] if "inicio" in ajuste else _inicio(16)}
    dados.update({chave: valor for chave, valor in ajuste.items() if chave in ("id_pet", "id_servico")})
    with pytest.raises(ErroValidacao) as erro:
        servicos.agendar(conn, dados, atendente, _agora())
    assert erro.value.campo == campo


def test_tosador_desativado_nao_recebe_agendamento(conn, lider, atendente):
    tosador = _tosador_novo(conn, lider)
    servicos.desativar_funcionario(conn, tosador, lider)
    pet = _pet_livre_hoje(conn)
    with pytest.raises(ErroValidacao) as erro:
        servicos.agendar(conn, {"id_pet": pet["id_pet"], "id_servico": _servico(conn, "Banho"),
                                "id_profissional": tosador["id_funcionario"], "inicio": _inicio(16)},
                         atendente, _agora())
    assert erro.value.campo == "profissional"


def test_horarios_para_agendar_tiram_o_tosador_e_o_pet(conn):
    hoje = _agora().date()
    joao = _tosador(conn, "joao.batista@example.com")
    assert [m // 60 * 100 + m % 60 for m in servicos.horarios_para_agendar(conn, hoje, joao, 60, _agora())] == \
        [1630, 1700]
    leonardo = servicos.buscar_clientes(conn, "Leonardo Vieira")[0]
    nina = next(p for p in repositorio.pets_do_cliente(conn, leonardo["id_cliente"]) if p["nome"] == "Nina")
    aline = _tosador(conn, "aline.ferreira@example.com")
    sem_pet = servicos.horarios_para_agendar(conn, hoje, aline, 60, _agora())
    com_nina = servicos.horarios_para_agendar(conn, hoje, aline, 60, _agora(), nina["id_pet"])
    assert set(com_nina) <= set(sem_pet)
    assert all(not (12 * 60 < m < 14 * 60) for m in com_nina)  # Nina tem banho às 13:00 com o Renato
    assert servicos.horarios_para_agendar(conn, hoje - timedelta(days=1), aline, 60, _agora()) == []


# ---------------------------------------------------------------- falta, concluído e cancelar no horário certo

def _status(conn, id_agendamento):
    return consultar_um(conn, "SELECT status FROM agendamento WHERE id_agendamento = %s",
                        (id_agendamento,))["status"]


def test_registrar_falta_conta_em_mais_faltaram(conn, atendente):
    id_ag = _um_agendamento_de_hoje(conn, "confirmado", ja_comecou=True)
    tutor = consultar_um(conn, "SELECT c.nome FROM agendamento a JOIN pet p ON p.id_pet = a.id_pet "
                               "JOIN cliente c ON c.id_cliente = p.id_cliente WHERE a.id_agendamento = %s",
                         (id_ag,))["nome"]

    def faltas():
        linha = consultar_um(conn, "SELECT total_faltas FROM vw_faltas_por_cliente WHERE cliente = %s", (tutor,))
        return linha["total_faltas"] if linha else 0

    antes = faltas()
    assert servicos.registrar_falta(conn, [id_ag], atendente, _agora()) == 1
    assert _status(conn, id_ag) == "faltou"
    assert faltas() == antes + 1
    ultimo = consultar_um(conn, "SELECT status_anterior, status_novo FROM historico_agendamento "
                                "WHERE id_agendamento = %s ORDER BY id_historico DESC LIMIT 1", (id_ag,))
    assert ultimo == {"status_anterior": "confirmado", "status_novo": "faltou"}


def test_falta_e_concluir_so_depois_do_horario(conn, atendente):
    futuro = _um_agendamento_de_hoje(conn, "confirmado", ja_comecou=False)
    with pytest.raises(ErroRegra, match="só pode ser registrada depois"):
        servicos.registrar_falta(conn, [futuro], atendente, _agora())
    with pytest.raises(ErroRegra, match="só pode ser concluído depois"):
        servicos.concluir(conn, [futuro], atendente, _agora())
    assert _status(conn, futuro) == "confirmado"


def test_concluir_atendimento(conn, atendente):
    id_ag = _um_agendamento_de_hoje(conn, "confirmado", ja_comecou=True)
    servicos.concluir(conn, [id_ag], atendente, _agora())
    assert _status(conn, id_ag) == "concluido"
    with pytest.raises(ErroRegra):  # concluído não muda mais
        servicos.registrar_falta(conn, [id_ag], atendente, _agora())


def test_cancelar_um_agendamento_confirmado_antes_do_horario(conn, atendente):
    id_ag = _um_agendamento_de_hoje(conn, "confirmado", ja_comecou=False)
    servicos.cancelar(conn, [id_ag], "Tutor ligou desmarcando", atendente, _agora())
    assert _status(conn, id_ag) == "cancelado"


def test_nao_cancela_depois_que_o_horario_comecou(conn, atendente):
    id_ag = _um_agendamento_de_hoje(conn, "confirmado", ja_comecou=True)
    with pytest.raises(ErroRegra, match="já começou"):
        servicos.cancelar(conn, [id_ag], "Atrasou", atendente, _agora())
    assert _status(conn, id_ag) == "confirmado"
