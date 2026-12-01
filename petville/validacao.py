"""Regras dos dados digitados: obrigatórios, telefone, CPF, e-mail e datas.

Cada função devolve o valor limpo (pronto para gravar) ou levanta
ErroValidacao com o nome do campo e uma mensagem para a tela.
"""

import re
from datetime import datetime

from petville.erros import ErroValidacao

ESPECIES = ("cao", "gato")
PORTES = ("pequeno", "medio", "grande")
FUNCOES = ("atendente", "tosador", "veterinario")
SENHA_MINIMA = 8
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def so_digitos(texto):
    return "".join(ch for ch in (texto or "") if ch.isdigit())


def obrigatorio(valor, campo, rotulo):
    limpo = " ".join((valor or "").split())  # tira espaços repetidos
    if not limpo:
        raise ErroValidacao(campo, f"Preencha o campo {rotulo}.")
    return limpo


def opcional(valor):
    limpo = " ".join((valor or "").split())
    return limpo or None


def telefone(texto, campo="telefone"):
    digitos = so_digitos(texto)
    if len(digitos) not in (10, 11):
        raise ErroValidacao(campo, "Telefone inválido: use DDD e número, como (86) 91234-5678.")
    return digitos


def cpf_valido(digitos):
    if len(digitos) != 11 or len(set(digitos)) == 1:
        return False
    for tamanho in (9, 10):
        soma = sum(int(d) * peso for d, peso in zip(digitos[:tamanho], range(tamanho + 1, 1, -1), strict=True))
        verificador = (soma * 10) % 11 % 10
        if verificador != int(digitos[tamanho]):
            return False
    return True


def cpf_opcional(texto, campo="cpf"):
    """RF06: o CPF é opcional (dados antigos incompletos), mas se vier precisa ser válido."""
    digitos = so_digitos(texto)
    if not digitos:
        return None
    if not cpf_valido(digitos):
        raise ErroValidacao(campo, "CPF inválido. Confira os números ou deixe em branco: ele é opcional.")
    return digitos


def email(texto, campo="email", exigido=False):
    limpo = (texto or "").strip().lower()
    if not limpo:
        if exigido:
            raise ErroValidacao(campo, "Preencha o e-mail.")
        return None
    if not _EMAIL.match(limpo):
        raise ErroValidacao(campo, "E-mail inválido. Use o formato nome@exemplo.com.")
    return limpo


def data_opcional(texto, campo, hoje):
    """Data no formato dd/mm/aaaa. Vazia vira None (nascimento é opcional)."""
    if not so_digitos(texto):
        return None
    try:
        data = datetime.strptime(texto.strip(), "%d/%m/%Y").date()
    except ValueError:
        raise ErroValidacao(campo, "Data inválida: use dd/mm/aaaa.") from None
    if data > hoje:
        raise ErroValidacao(campo, "A data de nascimento não pode estar no futuro.")
    if data.year < 1990:
        raise ErroValidacao(campo, "Confira o ano de nascimento.")
    return data


def escolha(valor, opcoes, campo, rotulo):
    if valor not in opcoes:
        raise ErroValidacao(campo, f"Escolha {rotulo}.")
    return valor


def cliente(dados):
    """RF06: nome e telefone obrigatórios; CPF e e-mail opcionais."""
    return {
        "nome": obrigatorio(dados.get("nome"), "nome", "Nome completo"),
        "telefone": telefone(dados.get("telefone")),
        "cpf": cpf_opcional(dados.get("cpf")),
        "email": email(dados.get("email")),
    }


def pet(dados, hoje, prefixo=""):
    """RF02: nome, espécie e porte obrigatórios; raça e nascimento opcionais."""
    return {
        "nome": obrigatorio(dados.get("nome"), prefixo + "nome", "Nome do pet"),
        "especie": escolha(dados.get("especie"), ESPECIES, prefixo + "especie", "a espécie do pet"),
        "porte": escolha(dados.get("porte"), PORTES, prefixo + "porte", "o porte do pet"),
        "raca": opcional(dados.get("raca")),
        "data_nascimento": data_opcional(dados.get("data_nascimento"), prefixo + "data_nascimento", hoje),
    }


def funcionario(dados, senha_obrigatoria=True):
    """Cadastro: a senha inicial é obrigatória. Edição: vazia mantém a senha; preenchida, redefine."""
    senha = dados.get("senha") or ""
    if senha_obrigatoria and len(senha) < SENHA_MINIMA:
        raise ErroValidacao("senha", f"A senha inicial precisa ter pelo menos {SENHA_MINIMA} caracteres.")
    if not senha_obrigatoria and senha and len(senha) < SENHA_MINIMA:
        raise ErroValidacao("senha", f"A nova senha precisa ter pelo menos {SENHA_MINIMA} caracteres. "
                                     "Deixe em branco para manter a senha atual.")
    return {
        "nome": obrigatorio(dados.get("nome"), "nome", "Nome completo"),
        "email": email(dados.get("email"), exigido=True),
        "funcao": escolha(dados.get("funcao"), FUNCOES, "funcao", "a função"),
        "senha": senha,
        "lider": bool(dados.get("lider")),
    }
