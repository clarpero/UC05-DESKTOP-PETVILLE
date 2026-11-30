"""Como os dados aparecem na tela: nomes, telefone, CPF mascarado, datas e idades."""

NOMES_STATUS = {
    "agendado": "Agendado",
    "confirmado": "Confirmado",
    "remarcado": "Remarcado",
    "faltou": "Faltou",
    "cancelado": "Cancelado",
    "concluido": "Concluído",
}
NOMES_FUNCAO = {"atendente": "Atendente", "tosador": "Tosador", "veterinario": "Veterinário"}
NOMES_ESPECIE = {"cao": "Cão", "gato": "Gato"}
NOMES_PORTE = {"pequeno": "Pequeno", "medio": "Médio", "grande": "Grande"}


def telefone(digitos):
    if len(digitos) == 11:
        return f"({digitos[:2]}) {digitos[2:7]}-{digitos[7:]}"
    if len(digitos) == 10:
        return f"({digitos[:2]}) {digitos[2:6]}-{digitos[6:]}"
    return digitos


def cpf_mascarado(cpf):
    """Mostra só o começo e o fim: o suficiente para conferir com o cliente (LGPD)."""
    if not cpf:
        return "não informado"
    return f"{cpf[:3]}.***.***-{cpf[9:]}"


def iniciais(nome):
    partes = nome.split()
    letras = partes[0][0] + (partes[-1][0] if len(partes) > 1 else "")
    return letras.upper()


def primeiro_nome(nome):
    return nome.split()[0]


def plural(quantidade, singular, plural_):
    return f"{quantidade} {singular if quantidade == 1 else plural_}"


def hora(momento):
    return momento.strftime("%H:%M")


def minutos(total):
    return f"{total // 60:02d}:{total % 60:02d}"


def dia_mes(momento):
    return momento.strftime("%d/%m")


def data(dia):
    return dia.strftime("%d/%m/%Y")


def idade(nascimento, hoje):
    meses = (hoje.year - nascimento.year) * 12 + hoje.month - nascimento.month
    if hoje.day < nascimento.day:
        meses -= 1
    if meses >= 12:
        return plural(meses // 12, "ano", "anos")
    if meses >= 1:
        return plural(meses, "mês", "meses")
    return "menos de 1 mês"


def nascimento(dia_nascimento, hoje):
    if dia_nascimento is None:
        return "Nascimento: não informado"
    return f"Nascimento: {data(dia_nascimento)} · {idade(dia_nascimento, hoje)}"
