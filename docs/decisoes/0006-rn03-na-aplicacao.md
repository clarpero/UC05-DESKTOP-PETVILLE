# 0006. Choque de horário (RN03) conferido na aplicação

**Situação:** aceita

## Contexto

RN03: um profissional não pode ter dois agendamentos no mesmo horário. A primeira ideia foi `UNIQUE (id_profissional, data_hora_inicio)`, mas ela falha em dois casos:

1. Um horário **cancelado** ou com **falta** continuaria ocupando a vaga, e o encaixe (RF03) ficaria impossível.
2. Serviços têm durações diferentes. Um banho + tosa das 10:00 às 11:30 choca com um banho às 11:00, e os dois não começam no mesmo minuto.

## Decisão

Conferir na aplicação, antes de salvar, com a consulta que está no fim do `esquema.sql`: conta os agendamentos `agendado` ou `confirmado` do mesmo profissional cujo intervalo cruza o novo intervalo.

A agenda já usa a mesma ideia para mostrar os horários livres (`servicos.horarios_livres`).

## Consequências

- Falta, cancelamento e remarcação liberam a vaga automaticamente.
- A conferência e a gravação precisam acontecer na mesma transação, travando as linhas do profissional (`SELECT ... FOR UPDATE`), para dois atendentes não pegarem o mesmo horário ao mesmo tempo. Implementado na versão 1.3.0: `repositorio.inserir_agendamento` trava o tosador e o pet, procura o choque e só então grava. O choque também é conferido para o **pet**, que não pode estar em dois atendimentos ao mesmo tempo.
