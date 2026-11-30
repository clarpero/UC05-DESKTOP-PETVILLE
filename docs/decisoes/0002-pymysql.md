# 0002. MySQL pelo PyMySQL

**Situação:** aceita

## Contexto

O banco é MySQL. O Qt tem acesso a banco próprio (`QSqlDatabase`), mas o driver do MySQL (**QMYSQL**) normalmente não vem no PySide6 instalado pelo `pip`. Para funcionar, é preciso compilar o driver ou copiar bibliotecas do cliente MySQL, e o passo muda em cada sistema.

## Decisão

Usar o **PyMySQL**, escrito só em Python, com:
- `DictCursor`: cada linha vem como dicionário (`linha["nome"]`);
- `autocommit=True` para comandos simples e `db.transacao()` quando várias linhas precisam ser gravadas juntas;
- `charset="utf8mb4"`, o mesmo do banco.

## Consequências

- Instala com `pip install -r requirements.txt`, sem passo manual.
- A tela não usa os modelos de tabela do Qt ligados ao banco (`QSqlTableModel`). Os dados passam pelos serviços, o que mantém as regras fora da tela.
- Todo o SQL fica no `repositorio.py`.
