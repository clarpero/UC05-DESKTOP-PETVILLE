"""Gera os clientes e pets fictícios do PetVille (o mesmo resultado sempre).

Uso:
    python ferramentas/gerar_dados_ficticios.py > clientes_e_pets.sql

A semente fixa (2026) faz o script gerar sempre os mesmos 70 clientes e
118 pets que estão em petville/sql/dados_ficticios.sql. A equipe e a
agenda de exemplo daquele arquivo foram escritas à mão, porque precisam
contar uma história (faltas, remarcação, cancelamento).

Os CPFs só seguem a regra dos dígitos verificadores e podem coincidir com
CPFs reais por acaso. Os e-mails usam example.com, domínio reservado para testes.
"""

import random
import unicodedata
from datetime import date, timedelta

random.seed(2026)

NOMES = ["Ana", "Bruno", "Carlos", "Daniela", "Eduardo", "Fabiana", "Gabriel", "Helena",
         "Igor", "Juliana", "Karina", "Leonardo", "Mariana", "Natália", "Otávio", "Paula",
         "Rafael", "Sabrina", "Thiago", "Vanessa", "Wesley", "Yasmin", "Antônio", "Beatriz",
         "Caio", "Débora", "Felipe", "Gabriela", "Henrique", "Isabela", "José", "Larissa",
         "Marcos", "Priscila", "Rodrigo", "Tatiane", "Vinícius", "Letícia", "Diego", "Camila"]
SOBRENOMES = ["Silva", "Santos", "Oliveira", "Souza", "Lima", "Pereira", "Costa", "Carvalho",
              "Almeida", "Ribeiro", "Barbosa", "Nascimento", "Moura", "Cardoso", "Teixeira",
              "Castro", "Freitas", "Monteiro", "Rocha", "Nunes", "Vieira", "Batista", "Cunha",
              "Moreira", "Pinheiro", "Rodrigues", "Fonseca", "Brito", "Sales", "Macedo"]

NOMES_PET = ["Thor", "Mel", "Luna", "Bob", "Max", "Pipoca", "Nina", "Belinha", "Fred", "Mia",
             "Toby", "Lola", "Simba", "Bidu", "Pandora", "Amora", "Zeus", "Pretinha", "Bolinha",
             "Billy", "Lili", "Chico", "Kiara", "Fiona", "Oliver", "Nala", "Paçoca", "Biscoito",
             "Cookie", "Frida", "Duque", "Princesa", "Snow", "Tom", "Bento", "Jade", "Marley",
             "Theo", "Maya", "Rex", "Sushi", "Cacau", "Floquinho", "Hulk", "Estrela"]

# (raça, portes possíveis); "SRD" = sem raça definida
CAES = [("SRD", ["pequeno", "medio", "grande"]), ("Shih Tzu", ["pequeno"]),
        ("Poodle", ["pequeno", "medio"]), ("Yorkshire", ["pequeno"]), ("Lhasa Apso", ["pequeno"]),
        ("Spitz Alemão", ["pequeno"]), ("Pinscher", ["pequeno"]), ("Maltês", ["pequeno"]),
        ("Bulldog Francês", ["pequeno"]), ("Pug", ["pequeno"]), ("Beagle", ["medio"]),
        ("Border Collie", ["medio"]), ("Cocker Spaniel", ["medio"]),
        ("Golden Retriever", ["grande"]), ("Labrador", ["grande"]), ("Pastor Alemão", ["grande"])]
PESO_CAES = [6, 6, 4, 3, 3, 3, 3, 2, 2, 2, 2, 1, 1, 2, 2, 1]
GATOS = [("SRD", ["pequeno", "medio"]), ("Persa", ["pequeno", "medio"]),
         ("Siamês", ["pequeno"]), ("Maine Coon", ["medio"])]
PESO_GATOS = [5, 3, 2, 1]


def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def gerar_cpf(usados):
    while True:
        base = [random.randint(0, 9) for _ in range(9)]
        if len(set(base)) == 1:
            continue
        for n in (10, 11):
            soma = sum(d * p for d, p in zip(base, range(n, 1, -1), strict=True))
            dv = (soma * 10) % 11
            base.append(0 if dv == 10 else dv)
        cpf = "".join(map(str, base))
        if cpf not in usados:
            usados.add(cpf)
            return cpf


def q(v):
    if v is None:
        return "NULL"
    return "'" + str(v).replace("'", "''") + "'"


# Quantos pets cada cliente tem: muitos com mais de um (e-mail da Sprint 02),
# alguns com 3 ou 4 (fala da Fernanda).
qtd_pets = [1] * 38 + [2] * 20 + [3] * 8 + [4] * 4
random.shuffle(qtd_pets)

nomes_usados, tel_usados, cpf_usados = set(), set(), set()
clientes, pets = [], []
for id_cliente in range(1, 71):
    while True:
        nome = f"{random.choice(NOMES)} {random.choice(SOBRENOMES)}"
        if nome not in nomes_usados:
            nomes_usados.add(nome)
            break
    while True:
        tel = "869" + "".join(str(random.randint(0, 9)) for _ in range(8))
        if tel not in tel_usados:
            tel_usados.add(tel)
            break
    cpf = gerar_cpf(cpf_usados) if random.random() < 0.45 else None
    email = None
    if random.random() < 0.4:
        email = sem_acento(nome).lower().replace(" ", ".") + "@example.com"
    clientes.append((id_cliente, nome, tel, cpf, email))

    nomes_pet = random.sample(NOMES_PET, qtd_pets[id_cliente - 1])
    for nome_pet in nomes_pet:
        if random.random() < 0.8:
            especie = "cao"
            raca, portes = random.choices(CAES, PESO_CAES)[0]
        else:
            especie = "gato"
            raca, portes = random.choices(GATOS, PESO_GATOS)[0]
        porte = random.choice(portes)
        if random.random() < 0.1:
            raca = None  # dado antigo incompleto
        nasc = None
        if random.random() < 0.7:
            nasc = date(2011, 1, 1) + timedelta(days=random.randint(0, 5400))
        pets.append((id_cliente, nome_pet, especie, porte, raca, nasc))


def main():
    linhas = ["INSERT INTO cliente (id_cliente, nome, telefone, cpf, email) VALUES"]
    for i, c in enumerate(clientes):
        sep = ";" if i == len(clientes) - 1 else ","
        linhas.append(f"  ({c[0]}, {q(c[1])}, {q(c[2])}, {q(c[3])}, {q(c[4])}){sep}")
    linhas.append("")
    linhas.append("INSERT INTO pet (id_cliente, nome, especie, porte, raca, data_nascimento) VALUES")
    for i, p in enumerate(pets):
        sep = ";" if i == len(pets) - 1 else ","
        linhas.append(f"  ({p[0]}, {q(p[1])}, {q(p[2])}, {q(p[3])}, {q(p[4])}, "
                      f"{q(p[5].isoformat() if p[5] else None)}){sep}")
    print("\n".join(linhas))


if __name__ == "__main__":
    main()
