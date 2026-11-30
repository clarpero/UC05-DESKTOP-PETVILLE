# 0008. O programa cria o banco na primeira execução

**Situação:** aceita (complementa a [0007](0007-mysql-e-vscode-sem-xampp.md))

## Contexto

Com a decisão 0007, era preciso rodar uma tarefa do VS Code (ou o `criar_banco.py`) **antes** do primeiro `F5`, para gravar a senha do MySQL no `.env` e criar o banco. No App Biblioteca, que usa SQLite, essa etapa não existe: o banco é um arquivo, e o programa cria esse arquivo sozinho.

Com o MySQL, o banco fica no servidor. O programa precisa de duas coisas que o SQLite não pede: a **senha** do MySQL e o **banco criado** no servidor. Além disso, errar a senha na tarefa gravava a senha errada no `.env`.

## Decisão

O próprio programa prepara o banco antes do login (`petville/instalacao.py`, chamado pelo `main.py`):

| Situação | O que acontece |
|---|---|
| MySQL recusa usuário ou senha (erro 1045) | Abre a janela **Conexão com o MySQL**. Ela testa a senha e só grava o `.env` quando o MySQL aceita |
| Banco não existe (erro 1049) ou não tem tabelas | Pergunta e cria o banco com `esquema.sql` e `dados_ficticios.sql` |
| MySQL desligado (erro 2003) | Explica o que conferir e fecha |

O `instalacao.py` não usa Qt: a janela (`dialogo_conexao.py`) e a ferramenta do terminal (`criar_banco.py`) usam as mesmas funções. A ferramenta virou **recriar o banco**, para deixar a agenda de exemplo no dia de hoje, e também passou a pedir a senha de novo quando erra.

## Consequências

- O primeiro uso é igual ao do App Biblioteca: abrir o projeto, criar o ambiente e apertar `F5`.
- Errar a senha não deixa o `.env` estragado.
- Se a senha do MySQL mudar, a janela de conexão volta sozinha, avisando que a senha guardada foi recusada.
- O banco é criado **com os dados de exemplo**, porque o login precisa de pelo menos um funcionário. Um banco "de verdade", sem dados de exemplo, vai precisar de uma tela para cadastrar o primeiro líder (próximas etapas).
- Recriar o banco continua sendo uma ação separada e confirmada, porque apaga tudo.
