"""Cria (ou recria) o banco do PetVille pelo terminal ou por uma tarefa do VS Code.

Na primeira vez você não precisa dele: o próprio programa (python main.py ou
F5) pede a senha do MySQL e cria o banco sozinho. Use esta ferramenta para:
- recriar o banco com a agenda de exemplo no dia de hoje (antes de uma
  apresentação, por exemplo);
- criar só a estrutura, sem dados de exemplo.

    python ferramentas/criar_banco.py              estrutura + dados de exemplo
    python ferramentas/criar_banco.py --sem-dados  só a estrutura e os serviços
    python ferramentas/criar_banco.py --sim        não pergunta antes de apagar

Se o MySQL recusar a senha, a ferramenta pede de novo (até 3 vezes) e grava a
certa no .env.

Atenção: o esquema.sql apaga o banco e cria de novo. Tudo o que estiver nele
é perdido.
"""

import argparse
import getpass
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from petville import config, instalacao  # noqa: E402

TENTATIVAS = 3


def explicar_falha(erro):
    if instalacao.situacao(erro) == instalacao.SEM_SERVIDOR:
        return (f"O MySQL não respondeu em {config.BANCO['host']}:{config.BANCO['port']}. "
                "Confira se o serviço do MySQL está ligado e a porta no arquivo .env.")
    return f"Erro do MySQL: {erro}"


def garantir_acesso():
    """Testa a conexão. Se o MySQL recusar a senha, pergunta de novo e grava a certa no .env."""
    perguntou = False
    for _ in range(TENTATIVAS + 1):
        try:
            instalacao.testar_acesso(config.BANCO["user"], config.BANCO["password"])
        except instalacao.ErroConexao as erro:
            if instalacao.situacao(erro) != instalacao.SEM_ACESSO:
                print(explicar_falha(erro))
                return False
            if perguntou:
                print("Usuário ou senha do MySQL incorretos. Tente de novo.")
            else:
                print("Informe o usuário e a senha do seu MySQL (só é preciso uma vez).")
            config.BANCO["user"] = input(f"Usuário do MySQL [{config.BANCO['user']}]: ").strip() or config.BANCO["user"]
            config.BANCO["password"] = getpass.getpass("Senha do MySQL (não aparece enquanto digita): ")
            perguntou = True
            continue
        if perguntou:
            instalacao.salvar_conexao(config.BANCO["user"], config.BANCO["password"])
            print(f"Conexão gravada em {config.ARQUIVO_ENV.name}.\n")
        return True
    print("Muitas tentativas erradas. Confira a senha do MySQL e rode de novo.")
    return False


def main(argv=None):
    parser = argparse.ArgumentParser(description="Cria (ou recria) o banco do PetVille.")
    parser.add_argument("--sem-dados", action="store_true", help="só a estrutura e os serviços")
    parser.add_argument("--sim", action="store_true", help="não pergunta antes de apagar o banco")
    args = parser.parse_args(argv)

    if not garantir_acesso():
        return 1
    nome = config.BANCO["database"]
    if not args.sim:
        resposta = input(f"O banco '{nome}' será apagado e criado de novo. Continuar? [s/N] ")
        if resposta.strip().lower() not in ("s", "sim"):
            print("Nada foi alterado.")
            return 1

    try:
        numeros = instalacao.criar_banco(com_dados=not args.sem_dados)
    except instalacao.ErroConexao as erro:
        print(explicar_falha(erro))
        return 1
    print(f"Banco '{nome}' pronto: {instalacao.resumo(numeros)}.")
    if not args.sem_dados:
        print("Para entrar: fernanda.rocha@example.com / petville123")
    return 0


if __name__ == "__main__":
    sys.exit(main())
