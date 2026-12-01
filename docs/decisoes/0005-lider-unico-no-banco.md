# 0005. Líder único garantido pelo banco

**Situação:** aceita

## Contexto

O e-mail da Sprint 02 diz que apenas uma pessoa cuida da agenda, e a equipe fictícia pedida tem "3 atendentes (apenas um líder)". O líder é quem cadastra e desativa funcionários. Se a regra ficasse só na tela, um cadastro feito direto no banco (ou um erro na tela) criaria dois líderes.

## Decisão

Garantir no banco:

```sql
lider_unico TINYINT GENERATED ALWAYS AS (IF(lider, 1, NULL)) STORED,
CONSTRAINT uq_funcionario_lider UNIQUE (lider_unico),
CONSTRAINT ck_funcionario_lider CHECK (lider = FALSE OR funcao = 'atendente')
```

A coluna gerada vale 1 para o líder e `NULL` para os outros. O `UNIQUE` aceita vários `NULL`, então só **um** funcionário pode ter o valor 1. O `CHECK` impede líder que não seja atendente.

O `servicos.py` confere a mesma regra antes de gravar, para mostrar uma mensagem clara na tela.

## Consequências

- Dois testes de integração gravam direto no banco e confirmam que ele recusa.
- Trocar de líder exige duas mudanças na mesma transação (tirar do atual, dar ao novo). Feito na Etapa 34, no "Editar" (ver a [0010](0010-troca-de-lider.md)).
- O `CHECK` só é respeitado a partir do MySQL 8.0.16 e do MariaDB 10.2. O projeto usa o MySQL 8.
