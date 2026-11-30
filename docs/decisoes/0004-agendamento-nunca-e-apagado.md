# 0004. Agendamento nunca é apagado

**Situação:** aceita

## Contexto

Na reunião, a dona disse: "Não quero que qualquer pessoa apague um agendamento sem registro". Ela também quer saber quem confirmou, quem faltou e quem remarcou (RF04, RF08, RN04).

## Decisão

- Não existe "excluir" agendamento. **Cancelar** muda o status para `cancelado` e exige um motivo.
- Toda mudança de status grava uma linha em `historico_agendamento` com o status anterior, o novo, o funcionário, a hora e o motivo, **na mesma transação** da mudança.
- **Remarcar** não altera o horário antigo: ele fica `remarcado` e um novo agendamento aponta para ele (`id_agendamento_origem`).
- As chaves estrangeiras usam `ON DELETE RESTRICT`: o banco recusa apagar um pet, cliente ou funcionário que tenha agendamentos.
- Funcionário que sai é **desativado** (`ativo = FALSE`).

## Consequências

- O histórico do cliente (RN06) e a lista de quem mais faltou (RF04) saem direto do banco.
- O banco cresce sempre; para o volume de um pet shop de bairro isso não é problema.
- Corrigir um erro de digitação também deixa rastro: cancela e agenda de novo.
