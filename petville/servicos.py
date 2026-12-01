"""Regras de negócio do PetVille.

A interface chama só este módulo. Ele valida os dados (validacao.py),
aplica as regras do MVP e usa o repositorio.py para ler e gravar.
"""

from datetime import timedelta

from petville import config, formatacao, repositorio, seguranca, validacao
from petville.db import ErroIntegridade
from petville.erros import ErroAcesso, ErroRegra, ErroValidacao

# ---------------------------------------------------------------- acesso


def entrar(conn, email, senha):
    """Login por e-mail e senha. Só funcionários ativos entram."""
    email = (email or "").strip().lower()
    if not email or not senha:
        raise ErroAcesso("Informe o e-mail e a senha.")
    funcionario = repositorio.funcionario_por_email(conn, email)
    if funcionario is None or not seguranca.conferir_senha(senha, funcionario["senha_hash"], funcionario["sal"]):
        raise ErroAcesso("E-mail ou senha incorretos.")
    if not funcionario["ativo"]:
        raise ErroAcesso("Seu acesso está desativado. Fale com o líder da recepção.")
    return _sem_senha(funcionario)


def _sem_senha(funcionario):
    return {
        "id_funcionario": funcionario["id_funcionario"],
        "nome": funcionario["nome"],
        "funcao": funcionario["funcao"],
        "email": funcionario["email"],
        "lider": bool(funcionario["lider"]),
        "ativo": bool(funcionario["ativo"]),
    }


def exigir_lider(funcionario):
    if not funcionario.get("lider"):
        raise ErroAcesso("Só o líder da recepção pode fazer isso.")


def cargo(funcionario):
    if funcionario.get("lider"):
        return "Atendente líder"
    return formatacao.NOMES_FUNCAO[funcionario["funcao"]]


# ---------------------------------------------------------------- agenda


def proximo_horario(minuto, intervalo=config.INTERVALO):
    """Arredonda para cima até o próximo início de linha da agenda (ex.: 11:20 -> 11:30)."""
    return -(-minuto // intervalo) * intervalo


def horarios_livres(ocupados, abertura, fechamento, minimo, a_partir=None):
    """RF03: lacunas da agenda de um profissional onde cabe um encaixe.

    `ocupados` é uma lista de (início, fim) em minutos. Só devolve lacunas
    com pelo menos `minimo` minutos. Com `a_partir`, ignora o que já passou.
    """
    livres = []
    cursor = abertura if a_partir is None else max(abertura, proximo_horario(a_partir))
    for inicio, fim in sorted(ocupados):
        if fim <= cursor:
            continue
        if inicio - cursor >= minimo:
            livres.append((cursor, inicio))
        cursor = max(cursor, fim)
    if fechamento - cursor >= minimo:
        livres.append((cursor, fechamento))
    return livres


def inicios_livres(ocupados, duracao, abertura, fechamento, intervalo=config.INTERVALO, depois_de=None):
    """RF03 e RN03: horários (de 30 em 30 min) em que um serviço de `duracao` cabe sem cruzar outro.

    `ocupados` é uma lista de (início, fim) em minutos. Com `depois_de`, só horários que
    ainda não começaram. O serviço precisa terminar até o `fechamento`.
    """
    livres = []
    for inicio in range(abertura, fechamento - duracao + 1, intervalo):
        if depois_de is not None and inicio <= depois_de:
            continue
        fim = inicio + duracao
        if all(fim <= ocupado_inicio or inicio >= ocupado_fim for ocupado_inicio, ocupado_fim in ocupados):
            livres.append(inicio)
    return livres


def montar_agenda(conn, dia, agora):
    """RF03 e RF05: a agenda do dia, uma coluna por tosador ativo."""
    hoje = agora.date()
    minuto_agora = agora.hour * 60 + agora.minute if dia == hoje else None
    agendamentos = repositorio.agenda_do_dia(conn, dia)
    colunas = []
    for tosador in repositorio.tosadores_ativos(conn):
        itens = []
        for ag in agendamentos:
            if ag["id_profissional"] != tosador["id_funcionario"]:
                continue
            inicio = ag["data_hora_inicio"].hour * 60 + ag["data_hora_inicio"].minute
            itens.append({**ag, "inicio": inicio, "fim": inicio + ag["duracao_minutos"]})
        livres = []
        if dia >= hoje:  # dia que já passou não tem encaixe
            livres = horarios_livres([(i["inicio"], i["fim"]) for i in itens], config.ABERTURA,
                                     config.FECHAMENTO, config.ENCAIXE_MINIMO, minuto_agora)
        colunas.append({"id": tosador["id_funcionario"], "nome": tosador["nome"], "agendamentos": itens,
                        "livres": livres})
    linha_atual = None
    if minuto_agora is not None and config.ABERTURA <= minuto_agora < config.FECHAMENTO:
        linha_atual = (minuto_agora - config.ABERTURA) // config.INTERVALO
    return {
        "colunas": colunas,
        "total": sum(len(c["agendamentos"]) for c in colunas),
        "livres": sum(len(c["livres"]) for c in colunas),
        "linha_atual": linha_atual,
    }


def agrupar_por_tutor(agendamentos):
    """RF09: junta os agendamentos do mesmo tutor para confirmar tudo numa ligação só."""
    grupos = {}
    for ag in agendamentos:
        grupo = grupos.setdefault(ag["id_cliente"], {"id_cliente": ag["id_cliente"], "tutor": ag["tutor"],
                                                     "telefone": ag["telefone"], "itens": []})
        grupo["itens"].append(ag)
    return list(grupos.values())  # o dicionário guarda a ordem de chegada (por horário)


def confirmacoes_do_dia(conn, dia):
    return agrupar_por_tutor(repositorio.agendamentos_a_confirmar(conn, dia))


def confirmar(conn, ids, funcionario):
    """RF04: só agendamentos 'agendado' podem ser confirmados."""
    return repositorio.mudar_status(conn, ids, "confirmado", ("agendado",), funcionario["id_funcionario"])


def acoes_possiveis(ag, agora):
    """O que dá para fazer com um agendamento da agenda, pelo status e pelo horário.

    Antes do horário: confirmar (se ainda não foi), remarcar e cancelar.
    Depois que o horário começou: concluir ou registrar a falta.
    Falta, concluído, cancelado e remarcado não mudam mais.
    """
    if ag["status"] not in ("agendado", "confirmado"):
        return []
    if ag["data_hora_inicio"] > agora:
        return (["confirmar"] if ag["status"] == "agendado" else []) + ["remarcar", "cancelar"]
    return ["concluir", "faltou"]


def _exigir_horario(conn, ids, agora, ja_comecou, mensagem):
    """Confere o horário de cada agendamento antes de mudar o status."""
    for ag in repositorio.obter_agendamentos(conn, ids):
        if (ag["data_hora_inicio"] <= agora) != ja_comecou:
            raise ErroRegra(mensagem.format(pet=ag["pet"], hora=formatacao.hora(ag["data_hora_inicio"])))


def cancelar(conn, ids, motivo, funcionario, agora):
    """RN04 e RF08: cancelar não apaga; grava quem cancelou, quando e por quê.

    Só antes do horário: depois que ele começou, o certo é concluir ou registrar a falta.
    """
    motivo = " ".join((motivo or "").split())
    if not motivo:
        raise ErroValidacao("motivo", "Informe o motivo do cancelamento.")
    _exigir_horario(conn, ids, agora, False, "O horário de {pet} ({hora}) já começou: em vez de cancelar, "
                                             "conclua o atendimento ou registre a falta.")
    alterados = repositorio.mudar_status(conn, ids, "cancelado", ("agendado", "confirmado"),
                                         funcionario["id_funcionario"], motivo)
    if alterados == 0:
        raise ErroRegra("Nenhum agendamento foi cancelado: eles já foram atendidos, cancelados ou remarcados.")
    return alterados


def registrar_falta(conn, ids, funcionario, agora):
    """RF04: o tutor não trouxe o pet. Só depois do horário marcado; conta em "Mais faltaram"."""
    _exigir_horario(conn, ids, agora, True, "{pet} está marcado para as {hora}: a falta só pode ser registrada "
                                            "depois desse horário.")
    alterados = repositorio.mudar_status(conn, ids, "faltou", ("agendado", "confirmado"),
                                         funcionario["id_funcionario"])
    if alterados == 0:
        raise ErroRegra("Nenhuma falta foi registrada: o agendamento já foi atendido, cancelado ou remarcado.")
    return alterados


def concluir(conn, ids, funcionario, agora):
    """O atendimento aconteceu. Só depois do horário marcado."""
    _exigir_horario(conn, ids, agora, True, "{pet} está marcado para as {hora}: o atendimento só pode ser "
                                            "concluído depois desse horário.")
    alterados = repositorio.mudar_status(conn, ids, "concluido", ("agendado", "confirmado"),
                                         funcionario["id_funcionario"])
    if alterados == 0:
        raise ErroRegra("Nada foi concluído: o agendamento já foi atendido, cancelado ou remarcado.")
    return alterados


def listar_servicos(conn):
    return repositorio.listar_servicos(conn)


def tosadores_ativos(conn):
    return repositorio.tosadores_ativos(conn)


def pets_do_cliente(conn, id_cliente):
    return repositorio.pets_do_cliente(conn, id_cliente)


def horarios_para_agendar(conn, dia, id_profissional, duracao, agora, id_pet=None):
    """Horários livres do tosador no dia para um serviço de `duracao` minutos (e livres para o pet)."""
    if dia < agora.date():
        return []
    ocupados = []
    for linha in repositorio.ocupados_do_dia(conn, dia, id_profissional, id_pet):
        inicio = linha["data_hora_inicio"].hour * 60 + linha["data_hora_inicio"].minute
        ocupados.append((inicio, inicio + linha["duracao_minutos"]))
    depois_de = agora.hour * 60 + agora.minute if dia == agora.date() else None
    return inicios_livres(ocupados, duracao, config.ABERTURA, config.FECHAMENTO, config.INTERVALO, depois_de)


def agendar(conn, dados, funcionario, agora):
    """RF03, RF07, RN02 e RN03: um pet, um serviço, um tosador e um horário livre.

    `dados`: id_pet, id_servico, id_profissional, inicio (datetime) e observacao (opcional).
    Devolve o id do agendamento novo.
    """
    pet = repositorio.obter_pet(conn, dados.get("id_pet")) if dados.get("id_pet") else None
    if pet is None:
        raise ErroValidacao("pet", "Escolha o pet.")
    servico = repositorio.obter_servico(conn, dados.get("id_servico")) if dados.get("id_servico") else None
    if servico is None:
        raise ErroValidacao("servico", "Escolha o serviço.")
    tosador = (repositorio.funcionario_por_id(conn, dados.get("id_profissional"))
               if dados.get("id_profissional") else None)
    if tosador is None or tosador["funcao"] != "tosador" or not tosador["ativo"]:
        raise ErroValidacao("profissional", "Escolha um tosador ativo: só eles fazem banho e tosa.")
    inicio = dados.get("inicio")
    if inicio is None:
        raise ErroValidacao("hora", "Escolha o horário.")

    minuto = inicio.hour * 60 + inicio.minute
    duracao = servico["duracao_minutos"]
    if (minuto - config.ABERTURA) % config.INTERVALO or minuto < config.ABERTURA \
            or minuto + duracao > config.FECHAMENTO:
        raise ErroValidacao("hora", f"Escolha um horário entre {formatacao.minutos(config.ABERTURA)} e "
                                    f"{formatacao.minutos(config.FECHAMENTO)}, de 30 em 30 minutos, em que o "
                                    f"serviço termine até {formatacao.minutos(config.FECHAMENTO)}.")
    if inicio <= agora:
        raise ErroValidacao("hora", "Esse horário já passou. Escolha outro.")

    fim = inicio + timedelta(minutes=duracao)
    observacao = " ".join((dados.get("observacao") or "").split()) or None
    resultado = repositorio.inserir_agendamento(conn, pet["id_pet"], servico["id_servico"], tosador["id_funcionario"],
                                                inicio, fim, funcionario["id_funcionario"], observacao)
    conflito = resultado["conflito"]
    if conflito:
        termina = conflito["data_hora_inicio"] + timedelta(minutes=conflito["duracao_minutos"])
        periodo = f"das {formatacao.hora(conflito['data_hora_inicio'])} às {formatacao.hora(termina)}"
        if conflito["id_pet"] == pet["id_pet"]:
            raise ErroRegra(f"{pet['nome']} já tem {conflito['servico']} com {conflito['profissional']} {periodo}. "
                            "Um pet não pode estar em dois atendimentos ao mesmo tempo.")
        raise ErroRegra(f"{tosador['nome']} já atende {conflito['pet']} ({conflito['servico']}) {periodo}. "
                        "Escolha outro horário ou outro tosador.")
    return resultado["id"]


def mais_faltaram(conn, dias=90, limite=3):
    return repositorio.mais_faltaram(conn, dias, limite)


# ---------------------------------------------------------------- clientes e pets


def total_clientes(conn):
    return repositorio.total_clientes(conn)


def buscar_clientes(conn, termo):
    linhas = repositorio.buscar_clientes(conn, (termo or "").strip())
    for linha in linhas:
        complemento = linha["pet_encontrado"] or formatacao.plural(linha["n_pets"], "pet", "pets")
        linha["detalhe"] = f"{formatacao.telefone(linha['telefone'])} · {complemento}"
    return linhas


def texto_do_registro(linha):
    """RN04 e RN06: frase que conta quem fez a última mudança do agendamento."""
    por = linha.get("registro_por") or "a equipe"
    status = linha.get("registro_status") or linha["status"]
    if status == "cancelado":
        motivo = linha.get("registro_motivo")
        return f"Cancelado por {por}" + (f" · motivo: {motivo}" if motivo else "")
    if status == "remarcado":
        nova = linha.get("data_nova")
        return f"Remarcado para {formatacao.dia_mes(nova)} por {por}" if nova else f"Remarcado por {por}"
    if status == "faltou":
        return f"Falta registrada por {por}"
    if linha.get("data_origem"):
        return f"Remarcado de {formatacao.dia_mes(linha['data_origem'])}"
    if status == "confirmado":
        return f"Confirmado por {por} em {formatacao.dia_mes(linha['registro_data'])}"
    if status == "concluido":
        return f"Concluído · registrado por {por}"
    return f"Agendado por {por} em {formatacao.dia_mes(linha['registro_data'])}"


def ficha_do_cliente(conn, id_cliente, hoje):
    cliente = repositorio.obter_cliente(conn, id_cliente)
    if cliente is None:
        raise ErroRegra("Cliente não encontrado.")
    pets = repositorio.pets_do_cliente(conn, id_cliente)
    for pet in pets:
        pet["texto_nascimento"] = formatacao.nascimento(pet["data_nascimento"], hoje)
    historico = repositorio.historico_do_cliente(conn, id_cliente)
    for linha in historico:
        linha["registro"] = texto_do_registro(linha)
    resumo = repositorio.resumo_do_cliente(conn, id_cliente, hoje)
    return {
        "cliente": cliente,
        "pets": pets,
        "historico": historico,
        "agendamentos_hoje": int(resumo["agendamentos_hoje"]),
        "faltas": int(resumo["faltas"]),
    }


def cadastrar_cliente(conn, dados, pets, hoje):
    """RF06, RF02 e RN01: grava o tutor com os pets numa transação."""
    cliente = validacao.cliente(dados)
    if not pets:
        raise ErroValidacao("pet0.nome", "Cadastre pelo menos um pet: todo cliente chega com o seu animal.")
    pets_limpos = [validacao.pet(pet, hoje, prefixo=f"pet{i}.") for i, pet in enumerate(pets)]
    try:
        return repositorio.inserir_cliente_com_pets(conn, cliente, pets_limpos)
    except ErroIntegridade:
        raise ErroValidacao("cpf", "Já existe um cliente com este CPF.") from None


def adicionar_pet(conn, id_cliente, dados, hoje):
    return repositorio.inserir_pet(conn, id_cliente, validacao.pet(dados, hoje, prefixo="pet0."))


# ---------------------------------------------------------------- funcionários


def listar_funcionarios(conn):
    return repositorio.listar_funcionarios(conn)


def lider_atual(conn):
    return repositorio.lider_atual(conn)


def pode_desativar(alvo, responsavel):
    """Quem não pode ser desativado: o líder (ficaria sem líder) e o próprio usuário."""
    return bool(alvo["ativo"]) and not alvo["lider"] and alvo["id_funcionario"] != responsavel["id_funcionario"]


def cadastrar_funcionario(conn, dados, responsavel):
    exigir_lider(responsavel)
    funcionario = validacao.funcionario(dados)
    if funcionario["lider"] and (funcionario["funcao"] != "atendente" or repositorio.lider_atual(conn)):
        raise ErroRegra("Só pode haver um líder, e ele precisa ser atendente.")
    senha_hash, sal = seguranca.gerar_hash(funcionario["senha"])
    try:
        return repositorio.inserir_funcionario(conn, funcionario["nome"], funcionario["funcao"], funcionario["email"],
                                               senha_hash, sal, funcionario["lider"])
    except ErroIntegridade:
        raise ErroValidacao("email", "Já existe um funcionário com este e-mail.") from None


def desativar_funcionario(conn, alvo, responsavel):
    """Ninguém é excluído: quem é desativado perde o acesso e o histórico continua."""
    exigir_lider(responsavel)
    if alvo["id_funcionario"] == responsavel["id_funcionario"]:
        raise ErroRegra("Você não pode desativar o seu próprio acesso.")
    if alvo["lider"]:
        raise ErroRegra("O líder da recepção não pode ser desativado. Troque a liderança antes.")
    repositorio.definir_ativo(conn, alvo["id_funcionario"], False)


def reativar_funcionario(conn, alvo, responsavel):
    exigir_lider(responsavel)
    repositorio.definir_ativo(conn, alvo["id_funcionario"], True)
