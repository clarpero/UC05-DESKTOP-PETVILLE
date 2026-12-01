"""Primeira execução: conexão com o MySQL (.env) e criação do banco.

O main.py usa este módulo antes do login. Se o usuário ou a senha do MySQL
estiverem errados (ou ainda não informados), a tela pede a conexão e grava o
.env. Se o banco ainda não existe, ele é criado com os scripts da pasta
petville/sql, como o App Biblioteca faz sozinho com o arquivo do SQLite.
O banco em si fica só no MySQL deste computador: ele nunca vai para o Git.

A ferramenta ferramentas/criar_banco.py usa as mesmas funções pelo terminal.
"""

import os

from petville import config, db

PRONTO = "pronto"
SEM_ACESSO = "sem_acesso"      # usuário ou senha do MySQL errados
SEM_SERVIDOR = "sem_servidor"  # MySQL desligado, ou endereço e porta errados
SEM_BANCO = "sem_banco"        # MySQL respondeu, mas o banco não existe ou está vazio

# Códigos de erro do MySQL que o programa sabe resolver
_SITUACOES = {
    1045: SEM_ACESSO,    # Access denied
    1049: SEM_BANCO,     # Unknown database
    2003: SEM_SERVIDOR,  # Can't connect to MySQL server
}

DADOS_DE_EXEMPLO = ("esquema.sql", "dados_ficticios.sql")

ErroConexao = db.ErroConexao  # para as telas tratarem o erro sem importar o db

# Modelo do .env quando não há .env.example por perto (no executável, só existe o PetVille.exe)
MODELO_ENV = """# Conexão do PetVille com o MySQL. Gravado pelo programa na primeira vez.
# Fica só neste computador: não envie este arquivo para ninguém (tem a senha do MySQL).
PETVILLE_DB_HOST=localhost
PETVILLE_DB_PORTA=3306
PETVILLE_DB_USUARIO=root
PETVILLE_DB_SENHA=
PETVILLE_DB_NOME=petville
"""


def situacao(erro):
    """Traduz um erro de conexão numa das situações acima (None se for outro erro)."""
    codigo = erro.args[0] if erro.args else None
    return _SITUACOES.get(codigo)


def verificar():
    """Tenta abrir o banco. Devolve (situação, conexão); a conexão só vem quando está PRONTO."""
    try:
        conn = db.conectar()
    except db.ErroConexao as erro:
        estado = situacao(erro)
        if estado is None:
            raise
        return estado, None
    if not tem_tabelas(conn):
        conn.close()
        return SEM_BANCO, None
    return PRONTO, conn


def tem_tabelas(conn):
    """O banco existe, mas pode estar vazio (criado à mão, sem rodar o esquema.sql)."""
    linha = db.consultar_um(conn, "SELECT COUNT(*) AS n FROM information_schema.tables "
                                  "WHERE table_schema = DATABASE() AND table_name = 'funcionario'")
    return linha["n"] > 0


def testar_acesso(usuario, senha):
    """Confere usuário e senha no MySQL, sem escolher banco. Levanta db.ErroConexao se falhar."""
    db.conectar(database=None, user=usuario, password=senha).close()


def _valor_env(texto):
    """Espaços no começo ou no fim, ou aspas nas pontas, precisam de aspas no .env."""
    if texto != texto.strip() or texto[:1] in "\"'":
        return f'"{texto}"'
    return texto


def salvar_conexao(usuario, senha, arquivo=None):
    """Grava usuário e senha no .env e passa a usá-los na hora.

    Se o .env não existe, ele é criado a partir do .env.example (ou do MODELO_ENV,
    no executável). As outras linhas (servidor, porta, nome do banco) ficam como estão.
    """
    arquivo = arquivo or config.ARQUIVO_ENV
    exemplo = config.RAIZ / ".env.example"
    if arquivo.exists():
        base = arquivo.read_text(encoding="utf-8")
    elif exemplo.exists():
        base = exemplo.read_text(encoding="utf-8")
    else:
        base = MODELO_ENV
    novos = {"PETVILLE_DB_USUARIO": usuario, "PETVILLE_DB_SENHA": senha}
    linhas, gravados = [], set()
    for linha in base.splitlines():
        chave = linha.split("=", 1)[0].strip()
        if chave in novos and not linha.lstrip().startswith("#"):
            linha = f"{chave}={_valor_env(novos[chave])}"
            gravados.add(chave)
        linhas.append(linha)
    linhas += [f"{chave}={_valor_env(valor)}" for chave, valor in novos.items() if chave not in gravados]
    arquivo.write_text("\n".join(linhas) + "\n", encoding="utf-8")

    config.BANCO["user"] = usuario
    config.BANCO["password"] = senha
    os.environ.update(novos)


def criar_banco(com_dados=True):
    """Roda o esquema.sql (e os dados de exemplo). Apaga o banco antes, se ele existir."""
    nome = config.BANCO["database"]
    arquivos = DADOS_DE_EXEMPLO if com_dados else DADOS_DE_EXEMPLO[:1]
    conn = db.conectar_sem_banco()
    try:
        for arquivo in arquivos:
            db.executar_script(conn, db.ler_script(arquivo, nome))
    finally:
        conn.close()
    return totais()


def totais():
    """Quantos registros o banco tem: para mostrar o resumo depois de criar."""
    conn = db.conectar()
    try:
        return db.consultar_um(conn, """
            SELECT (SELECT COUNT(*) FROM funcionario) AS funcionarios,
                   (SELECT COUNT(*) FROM cliente) AS clientes,
                   (SELECT COUNT(*) FROM pet) AS pets,
                   (SELECT COUNT(*) FROM agendamento WHERE DATE(data_hora_inicio) = CURDATE()) AS hoje""")
    finally:
        conn.close()


def resumo(numeros):
    return (f"{numeros['funcionarios']} funcionários, {numeros['clientes']} clientes, {numeros['pets']} pets "
            f"e {numeros['hoje']} agendamentos hoje")
