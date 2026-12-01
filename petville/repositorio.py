"""Todo o SQL do PetVille. Só este módulo conhece as tabelas.

As regras de negócio (quem pode fazer o quê, quais status podem mudar)
ficam em servicos.py. Aqui ficam só consultas e gravações, sempre com
parâmetros (%s), nunca com texto do usuário colado no SQL.
"""

from petville.db import consultar, consultar_um, executar, limites_do_dia, transacao

# ---------------------------------------------------------------- funcionários


def funcionario_por_email(conn, email):
    return consultar_um(conn, "SELECT * FROM funcionario WHERE email = %s", (email,))


def listar_funcionarios(conn):
    return consultar(
        conn,
        "SELECT id_funcionario, nome, funcao, email, lider, ativo FROM funcionario "
        "ORDER BY ativo DESC, FIELD(funcao, 'atendente', 'tosador', 'veterinario'), lider DESC, nome",
    )


def funcionario_por_id(conn, id_funcionario):
    return consultar_um(conn, "SELECT id_funcionario, nome, funcao, email, lider, ativo FROM funcionario "
                              "WHERE id_funcionario = %s", (id_funcionario,))


def tosadores_ativos(conn):
    return consultar(
        conn,
        "SELECT id_funcionario, nome FROM funcionario "
        "WHERE funcao = 'tosador' AND ativo ORDER BY id_funcionario",
    )


def lider_atual(conn):
    return consultar_um(conn, "SELECT id_funcionario, nome FROM funcionario WHERE lider")


def inserir_funcionario(conn, nome, funcao, email, senha_hash, sal, lider=False):
    return executar(
        conn,
        "INSERT INTO funcionario (nome, funcao, email, senha_hash, sal, lider) VALUES (%s, %s, %s, %s, %s, %s)",
        (nome, funcao, email, senha_hash, sal, lider),
    )


def definir_ativo(conn, id_funcionario, ativo):
    executar(conn, "UPDATE funcionario SET ativo = %s WHERE id_funcionario = %s", (ativo, id_funcionario))


def atualizar_funcionario(conn, id_funcionario, nome, funcao, email, senha=None, tornar_lider=False):
    """Edita o cadastro. `senha` é (hash, sal) quando o líder redefine a senha.

    Troca de líder: na mesma transação, primeiro tira o líder atual e depois marca o novo.
    Na ordem inversa o banco recusa, porque só pode haver um líder (uq_funcionario_lider).
    """
    campos = "nome = %s, funcao = %s, email = %s"
    valores = [nome, funcao, email]
    if senha:
        campos += ", senha_hash = %s, sal = %s"
        valores += list(senha)
    if tornar_lider:
        campos += ", lider = TRUE"
    with transacao(conn) as cur:
        if tornar_lider:
            cur.execute("UPDATE funcionario SET lider = FALSE WHERE lider AND id_funcionario <> %s",
                        (id_funcionario,))
        cur.execute(f"UPDATE funcionario SET {campos} WHERE id_funcionario = %s", (*valores, id_funcionario))


def agendamentos_em_aberto(conn, id_profissional):
    """Agendados ou confirmados do tosador (de hoje ou de outro dia): ainda precisam de alguém."""
    return consultar_um(conn, "SELECT COUNT(*) AS total FROM agendamento WHERE id_profissional = %s "
                              "AND status IN ('agendado', 'confirmado')", (id_profissional,))["total"]


# ---------------------------------------------------------------- agenda

SELECT_AGENDAMENTO = (
    "SELECT a.id_agendamento, a.data_hora_inicio, a.status, a.id_profissional, a.id_pet, a.id_servico, "
    "a.observacao, "
    "s.nome AS servico, s.duracao_minutos, p.nome AS pet, c.id_cliente, c.nome AS tutor, c.telefone, "
    "f.nome AS profissional "
    "FROM agendamento a "
    "JOIN pet p ON p.id_pet = a.id_pet "
    "JOIN cliente c ON c.id_cliente = p.id_cliente "
    "JOIN servico s ON s.id_servico = a.id_servico "
    "JOIN funcionario f ON f.id_funcionario = a.id_profissional "
)


def agenda_do_dia(conn, dia):
    """Agendamentos que ocupam horário. Cancelados e remarcados liberam a vaga."""
    inicio, fim = limites_do_dia(dia)
    return consultar(
        conn,
        SELECT_AGENDAMENTO + "WHERE a.data_hora_inicio >= %s AND a.data_hora_inicio < %s "
        "AND a.status NOT IN ('cancelado', 'remarcado') ORDER BY a.data_hora_inicio, p.nome",
        (inicio, fim),
    )


def obter_agendamentos(conn, ids):
    if not ids:
        return []
    marcadores = ", ".join(["%s"] * len(ids))
    return consultar(conn, SELECT_AGENDAMENTO + f"WHERE a.id_agendamento IN ({marcadores})", tuple(ids))


def agendamentos_a_confirmar(conn, dia):
    inicio, fim = limites_do_dia(dia)
    return consultar(
        conn,
        SELECT_AGENDAMENTO + "WHERE a.data_hora_inicio >= %s AND a.data_hora_inicio < %s "
        "AND a.status = 'agendado' ORDER BY a.data_hora_inicio, c.nome, p.nome",
        (inicio, fim),
    )


def mais_faltaram(conn, dias, limite):
    return consultar(
        conn,
        "SELECT c.id_cliente, c.nome, COUNT(*) AS faltas "
        "FROM agendamento a JOIN pet p ON p.id_pet = a.id_pet "
        "JOIN cliente c ON c.id_cliente = p.id_cliente "
        "WHERE a.status = 'faltou' AND a.data_hora_inicio >= CURDATE() - INTERVAL %s DAY "
        "GROUP BY c.id_cliente, c.nome ORDER BY faltas DESC, c.nome LIMIT %s",
        (dias, limite),
    )


def mudar_status(conn, ids, novo, aceitos, id_funcionario, motivo=None):
    """Muda o status e grava no histórico na mesma transação (RN04).

    Só muda os agendamentos que estão em um dos status `aceitos`.
    Devolve quantos foram alterados.
    """
    alterados = 0
    with transacao(conn) as cur:
        for id_agendamento in ids:
            cur.execute("SELECT status FROM agendamento WHERE id_agendamento = %s FOR UPDATE", (id_agendamento,))
            atual = cur.fetchone()
            if atual is None or atual["status"] not in aceitos:
                continue
            cur.execute("UPDATE agendamento SET status = %s WHERE id_agendamento = %s", (novo, id_agendamento))
            cur.execute(
                "INSERT INTO historico_agendamento "
                "(id_agendamento, id_funcionario, status_anterior, status_novo, motivo) VALUES (%s, %s, %s, %s, %s)",
                (id_agendamento, id_funcionario, atual["status"], novo, motivo),
            )
            alterados += 1
    return alterados


def listar_servicos(conn):
    return consultar(conn, "SELECT id_servico, nome, duracao_minutos FROM servico ORDER BY duracao_minutos, nome")


def obter_servico(conn, id_servico):
    return consultar_um(conn, "SELECT id_servico, nome, duracao_minutos FROM servico WHERE id_servico = %s",
                        (id_servico,))


# RN03: só agendado e confirmado ocupam a vaga (falta, cancelamento e remarcação liberam).
# Dois intervalos se cruzam quando um começa antes de o outro terminar, e vice-versa.
_OCUPA = "a.status IN ('agendado', 'confirmado') "
_FIM = "DATE_ADD(a.data_hora_inicio, INTERVAL s.duracao_minutos MINUTE)"


def ocupados_do_dia(conn, dia, id_profissional, id_pet=None):
    """Horários já tomados no dia pelo tosador ou pelo pet (um pet não fica em dois lugares)."""
    inicio, fim = limites_do_dia(dia)
    return consultar(
        conn,
        "SELECT a.id_agendamento, a.data_hora_inicio, s.duracao_minutos FROM agendamento a "
        "JOIN servico s ON s.id_servico = a.id_servico "
        "WHERE a.data_hora_inicio >= %s AND a.data_hora_inicio < %s AND " + _OCUPA +
        "AND (a.id_profissional = %s OR a.id_pet = %s)",
        (inicio, fim, id_profissional, id_pet),
    )


def inserir_agendamento(conn, id_pet, id_servico, id_profissional, inicio, fim, id_funcionario, observacao=None):
    """Grava o agendamento e a primeira linha do histórico, se o horário estiver livre (RN03).

    Na mesma transação: trava o tosador e o pet (FOR UPDATE), para dois atendentes não
    pegarem o mesmo horário ao mesmo tempo; procura choque de horário; e só então grava.
    Devolve {"id": novo id, "conflito": None} ou {"id": None, "conflito": agendamento que atrapalha}.
    """
    with transacao(conn) as cur:
        cur.execute("SELECT id_funcionario FROM funcionario WHERE id_funcionario = %s FOR UPDATE", (id_profissional,))
        cur.execute("SELECT id_pet FROM pet WHERE id_pet = %s FOR UPDATE", (id_pet,))
        cur.execute(
            SELECT_AGENDAMENTO + "WHERE " + _OCUPA + "AND (a.id_profissional = %s OR a.id_pet = %s) "
            "AND a.data_hora_inicio < %s AND " + _FIM + " > %s ORDER BY a.data_hora_inicio LIMIT 1",
            (id_profissional, id_pet, fim, inicio),
        )
        conflito = cur.fetchone()
        if conflito:
            return {"id": None, "conflito": conflito}
        cur.execute(
            "INSERT INTO agendamento (id_pet, id_servico, id_profissional, data_hora_inicio, observacao) "
            "VALUES (%s, %s, %s, %s, %s)",
            (id_pet, id_servico, id_profissional, inicio, observacao),
        )
        novo = cur.lastrowid
        cur.execute(
            "INSERT INTO historico_agendamento (id_agendamento, id_funcionario, status_anterior, status_novo) "
            "VALUES (%s, %s, NULL, 'agendado')",
            (novo, id_funcionario),
        )
    return {"id": novo, "conflito": None}


def remarcar(conn, trocas, id_funcionario, motivo=None):
    """RF04 e RF09: troca o horário de um ou mais agendamentos numa transação só.

    `trocas`: lista com id_agendamento (o antigo), id_pet, id_servico, id_profissional,
    inicio, fim e observacao. Para cada uma, o antigo vira 'remarcado' e um novo
    'agendado' é criado apontando para ele (id_agendamento_origem). Os horários antigos
    não contam no choque: eles vão ser liberados. Se algo não puder ser feito, nada muda.
    Devolve {"ids": novos ids} ou {"conflito": agendamento que atrapalha, "troca": a troca}
    ou {"ja_mudou": True} (alguém atendeu, cancelou ou remarcou antes).
    """
    antigos = [t["id_agendamento"] for t in trocas]
    marcadores = ", ".join(["%s"] * len(antigos))
    with transacao(conn) as cur:
        # trava na mesma ordem do inserir_agendamento (tosador, depois pet), para não haver espera cruzada
        for id_profissional in sorted({t["id_profissional"] for t in trocas}):
            cur.execute("SELECT id_funcionario FROM funcionario WHERE id_funcionario = %s FOR UPDATE",
                        (id_profissional,))
        for id_pet in sorted({t["id_pet"] for t in trocas}):
            cur.execute("SELECT id_pet FROM pet WHERE id_pet = %s FOR UPDATE", (id_pet,))
        cur.execute(f"SELECT id_agendamento, status FROM agendamento WHERE id_agendamento IN ({marcadores}) "
                    "FOR UPDATE", tuple(antigos))
        status = {linha["id_agendamento"]: linha["status"] for linha in cur.fetchall()}
        if any(status.get(i) not in ("agendado", "confirmado") for i in antigos):
            return {"ja_mudou": True}
        for t in trocas:
            cur.execute(
                SELECT_AGENDAMENTO + "WHERE " + _OCUPA + "AND (a.id_profissional = %s OR a.id_pet = %s) "
                "AND a.data_hora_inicio < %s AND " + _FIM + f" > %s AND a.id_agendamento NOT IN ({marcadores}) "
                "ORDER BY a.data_hora_inicio LIMIT 1",
                (t["id_profissional"], t["id_pet"], t["fim"], t["inicio"], *antigos),
            )
            conflito = cur.fetchone()
            if conflito:
                return {"conflito": conflito, "troca": t}
        novos = []
        for t in trocas:
            antigo = t["id_agendamento"]
            cur.execute("UPDATE agendamento SET status = 'remarcado' WHERE id_agendamento = %s", (antigo,))
            cur.execute(
                "INSERT INTO historico_agendamento (id_agendamento, id_funcionario, status_anterior, status_novo, "
                "motivo) VALUES (%s, %s, %s, 'remarcado', %s)",
                (antigo, id_funcionario, status[antigo], motivo),
            )
            cur.execute(
                "INSERT INTO agendamento (id_pet, id_servico, id_profissional, data_hora_inicio, observacao, "
                "id_agendamento_origem) VALUES (%s, %s, %s, %s, %s, %s)",
                (t["id_pet"], t["id_servico"], t["id_profissional"], t["inicio"], t["observacao"], antigo),
            )
            novo = cur.lastrowid
            cur.execute(
                "INSERT INTO historico_agendamento (id_agendamento, id_funcionario, status_anterior, status_novo) "
                "VALUES (%s, %s, NULL, 'agendado')",
                (novo, id_funcionario),
            )
            novos.append(novo)
    return {"ids": novos}


def contar_agendamentos(conn):
    return consultar_um(conn, "SELECT COUNT(*) AS total FROM agendamento")["total"]


# ---------------------------------------------------------------- clientes e pets

_N_PETS = "(SELECT COUNT(*) FROM pet p WHERE p.id_cliente = c.id_cliente) AS n_pets"
_FALTAS_90 = (
    "(SELECT COUNT(*) FROM agendamento a JOIN pet p ON p.id_pet = a.id_pet "
    "WHERE p.id_cliente = c.id_cliente AND a.status = 'faltou' "
    "AND a.data_hora_inicio >= CURDATE() - INTERVAL 90 DAY) AS faltas"
)


def total_clientes(conn):
    return consultar_um(conn, "SELECT COUNT(*) AS total FROM cliente")["total"]


def buscar_clientes(conn, termo):
    """RF01: procura no nome do tutor, no telefone e no nome do pet."""
    if not termo:
        return consultar(
            conn,
            f"SELECT c.id_cliente, c.nome, c.telefone, {_N_PETS}, {_FALTAS_90}, NULL AS pet_encontrado "
            "FROM cliente c ORDER BY c.nome",
        )
    padrao = f"%{termo}%"
    digitos = "".join(ch for ch in termo if ch.isdigit())
    padrao_telefone = f"%{digitos}%" if digitos else None  # sem números, o telefone fica fora da busca
    return consultar(
        conn,
        f"SELECT c.id_cliente, c.nome, c.telefone, {_N_PETS}, {_FALTAS_90}, "
        "(SELECT CONCAT(p.nome, IF(p.raca IS NULL, '', CONCAT(', ', p.raca))) FROM pet p "
        " WHERE p.id_cliente = c.id_cliente AND p.nome LIKE %s ORDER BY p.nome LIMIT 1) AS pet_encontrado "
        "FROM cliente c WHERE c.nome LIKE %s OR c.telefone LIKE %s "
        "OR EXISTS (SELECT 1 FROM pet p WHERE p.id_cliente = c.id_cliente AND p.nome LIKE %s) "
        "ORDER BY c.nome",
        (padrao, padrao, padrao_telefone, padrao),
    )


def obter_cliente(conn, id_cliente):
    return consultar_um(conn, "SELECT * FROM cliente WHERE id_cliente = %s", (id_cliente,))


def obter_pet(conn, id_pet):
    return consultar_um(
        conn,
        "SELECT p.id_pet, p.nome, p.id_cliente, c.nome AS tutor FROM pet p "
        "JOIN cliente c ON c.id_cliente = p.id_cliente WHERE p.id_pet = %s",
        (id_pet,),
    )


def pets_do_cliente(conn, id_cliente):
    return consultar(conn, "SELECT * FROM pet WHERE id_cliente = %s ORDER BY nome", (id_cliente,))


def resumo_do_cliente(conn, id_cliente, dia):
    inicio, fim = limites_do_dia(dia)
    return consultar_um(
        conn,
        "SELECT "
        "COALESCE(SUM(a.status IN ('agendado', 'confirmado') "
        "    AND a.data_hora_inicio >= %s AND a.data_hora_inicio < %s), 0) AS agendamentos_hoje, "
        "COALESCE(SUM(a.status = 'faltou' AND a.data_hora_inicio >= CURDATE() - INTERVAL 90 DAY), 0) AS faltas "
        "FROM agendamento a JOIN pet p ON p.id_pet = a.id_pet WHERE p.id_cliente = %s",
        (inicio, fim, id_cliente),
    )


def historico_do_cliente(conn, id_cliente):
    """RN06: todos os atendimentos do cliente, com o último registro de cada um."""
    return consultar(
        conn,
        "SELECT a.id_agendamento, a.data_hora_inicio, a.status, p.nome AS pet, s.nome AS servico, "
        "f.nome AS profissional, o.data_hora_inicio AS data_origem, n.data_hora_inicio AS data_nova, "
        "h.status_novo AS registro_status, h.data_hora AS registro_data, h.motivo AS registro_motivo, "
        "hf.nome AS registro_por "
        "FROM agendamento a "
        "JOIN pet p ON p.id_pet = a.id_pet "
        "JOIN servico s ON s.id_servico = a.id_servico "
        "JOIN funcionario f ON f.id_funcionario = a.id_profissional "
        "LEFT JOIN agendamento o ON o.id_agendamento = a.id_agendamento_origem "
        "LEFT JOIN agendamento n ON n.id_agendamento_origem = a.id_agendamento "
        "LEFT JOIN historico_agendamento h ON h.id_historico = ("
        "  SELECT h2.id_historico FROM historico_agendamento h2 WHERE h2.id_agendamento = a.id_agendamento "
        "  ORDER BY h2.data_hora DESC, h2.id_historico DESC LIMIT 1) "
        "LEFT JOIN funcionario hf ON hf.id_funcionario = h.id_funcionario "
        "WHERE p.id_cliente = %s ORDER BY a.data_hora_inicio DESC, p.nome",
        (id_cliente,),
    )


def inserir_cliente_com_pets(conn, cliente, pets):
    """Grava o tutor e os pets juntos: se um pet falhar, nada é gravado (RN01)."""
    with transacao(conn) as cur:
        cur.execute(
            "INSERT INTO cliente (nome, telefone, cpf, email) VALUES (%s, %s, %s, %s)",
            (cliente["nome"], cliente["telefone"], cliente["cpf"], cliente["email"]),
        )
        id_cliente = cur.lastrowid
        for pet in pets:
            _inserir_pet(cur, id_cliente, pet)
    return id_cliente


def atualizar_cliente(conn, id_cliente, cliente):
    executar(conn, "UPDATE cliente SET nome = %s, telefone = %s, cpf = %s, email = %s WHERE id_cliente = %s",
             (cliente["nome"], cliente["telefone"], cliente["cpf"], cliente["email"], id_cliente))


def atualizar_pet(conn, id_pet, pet):
    """O tutor não muda: o pet continua com o mesmo dono (RN01)."""
    executar(conn, "UPDATE pet SET nome = %s, especie = %s, porte = %s, raca = %s, data_nascimento = %s "
                   "WHERE id_pet = %s",
             (pet["nome"], pet["especie"], pet["porte"], pet["raca"], pet["data_nascimento"], id_pet))


def inserir_pet(conn, id_cliente, pet):
    with transacao(conn) as cur:
        return _inserir_pet(cur, id_cliente, pet)


def _inserir_pet(cur, id_cliente, pet):
    cur.execute(
        "INSERT INTO pet (id_cliente, nome, especie, porte, raca, data_nascimento) VALUES (%s, %s, %s, %s, %s, %s)",
        (id_cliente, pet["nome"], pet["especie"], pet["porte"], pet["raca"], pet["data_nascimento"]),
    )
    return cur.lastrowid
