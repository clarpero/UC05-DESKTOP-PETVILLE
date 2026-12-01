# 0003. Senhas com PBKDF2-SHA256 e sal

**Situação:** aceita

## Contexto

O programa desktop precisa de login. Guardar a senha como texto exporia todas as senhas a quem abrisse o banco (por exemplo, pelo MySQL Workbench ou por uma extensão do VS Code).

## Decisão

Guardar só o **resumo** da senha:
- `hashlib.pbkdf2_hmac("sha256", ...)` com **200 mil voltas**, para deixar lenta qualquer tentativa de adivinhar;
- um **sal aleatório** de 16 bytes por funcionário (`secrets.token_hex`), para que senhas iguais gerem resumos diferentes;
- comparação com `hmac.compare_digest`, que leva o mesmo tempo acertando ou errando.

Colunas: `senha_hash CHAR(64)` e `sal CHAR(32)`. É a mesma abordagem do projeto anterior da dupla (`seguranca.py`).

## Consequências

- Ninguém, nem o líder, consegue ver a senha de outro funcionário. Quem esquecer recebe uma senha nova do líder, no "Editar" do funcionário (Etapa 34).
- Não precisa de biblioteca extra: tudo é da biblioteca padrão do Python.
- O login demora uma fração de segundo a mais, de propósito.
