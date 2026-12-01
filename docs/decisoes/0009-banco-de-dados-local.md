# 0009. Banco de dados só local; scripts dentro do programa

**Situação:** aceita

## Contexto

O repositório tinha uma pasta chamada `banco_de_dados/`, com os dois scripts que criam o banco. O nome dava a impressão de que o banco estava no GitHub. Na verdade, os dados ficam no MySQL de cada computador.

Existe um risco real: exportar o banco (um *dump* `.sql` com clientes, telefones e CPFs) para a pasta do projeto e fazer o commit sem perceber.

## Decisão

- O banco é **local**: fica no MySQL do computador e nunca vai para o Git. Cada computador cria o seu no primeiro `F5` (decisão 0008).
- Os scripts são **código do programa**: saem de `banco_de_dados/` e vão para `petville/sql/`, junto do `db.py` que os executa. É o mesmo papel do `schema.sql` no App Biblioteca.
- O `.gitignore` ignora **todo** arquivo `.sql`, com exceção dos dois scripts do programa, e também bancos em arquivo e backups (`.db`, `.sqlite`, `.sqlite3`, `.dump`, `.bak`).

## Consequências

- Uma cópia do banco salva na pasta do projeto não entra num commit por acidente.
- Para versionar um novo script `.sql` do programa, é preciso acrescentar uma exceção (`!petville/sql/novo.sql`) no `.gitignore`.
- O primeiro `F5` continua criando o banco sozinho, porque os scripts vão junto com o programa (inclusive no executável, que leva os scripts dentro dele).
