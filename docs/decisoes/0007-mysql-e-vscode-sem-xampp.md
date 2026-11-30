# 0007. MySQL instalado e VS Code no lugar do XAMPP

**Situação:** aceita; complementada pela [0008](0008-banco-criado-na-primeira-execucao.md), que tirou a necessidade da tarefa de criar o banco

## Contexto

O projeto começou com o XAMPP, que traz o MySQL (MariaDB) sem senha e o phpMyAdmin. A dupla já usa o **MySQL** instalado no computador e o **VS Code**, e não quer depender de mais um programa.

Com o MySQL instalado:
- o usuário `root` tem senha, e ela não pode ficar no código nem no GitHub;
- o MySQL 8 liga por padrão o modo `ONLY_FULL_GROUP_BY`, que o MariaDB do XAMPP não usa;
- importar os scripts pelo terminal do VS Code esbarra no PowerShell, que não aceita o `<` e pode trocar os acentos.

## Decisão

- **Conexão no arquivo `.env`** (modelo no `.env.example`), lido pelo `config.py` sem biblioteca extra. O `.env` fica no `.gitignore`. Uma variável de ambiente com o mesmo nome continua tendo prioridade.
- **`ferramentas/criar_banco.py`** cria o banco e importa os dados fictícios pelo próprio Python (PyMySQL), lendo os scripts em UTF-8. Na primeira vez, pede a senha e cria o `.env`.
- **Pasta `.vscode` no Git** com as tarefas, a execução com `F5`, a configuração dos testes e as extensões recomendadas (Python, Python Debugger, Ruff e Database Client).
- Os testes foram rodados no **MySQL 8.0** com senha e com `ONLY_FULL_GROUP_BY`: os 97 passam.

## Consequências

- Tudo é feito de dentro do VS Code: criar o banco, abrir o programa, testar e ver as tabelas.
- Cada computador precisa criar o seu `.env` (a tarefa de criar o banco faz isso na primeira vez).
- A extensão Database Client é só para consultar: o programa e os testes não dependem dela.
- O mesmo script ainda roda no MariaDB, se alguém preferir.
