# 4. Dados fictícios

Pedido para a apresentação: **3 atendentes (apenas um líder), 4 tosadores, 1 veterinário e 70 clientes**. Tudo está em [`petville/sql/dados_ficticios.sql`](../petville/sql/dados_ficticios.sql), que é importado **depois** do `esquema.sql`.

Nenhum dado é real: nomes, telefones e CPFs foram inventados. Os CPFs só seguem a regra dos dígitos verificadores (podem coincidir com um CPF real por acaso). Os e-mails usam `example.com`, domínio reservado para testes.

## 4.1 Equipe

Todos entram com a senha **`petville123`**. Cada um tem o seu sal, então os resumos gravados são diferentes.

| id | Nome | Função | Observação |
|---|---|---|---|
| 1 | Fernanda Rocha | Atendente | **Líder da recepção** (a única) |
| 2 | Patrícia Gomes | Atendente | |
| 3 | Lucas Martins | Atendente | |
| 4 | João Batista | Tosador | |
| 5 | Carla Mendes | Tosador | |
| 6 | Renato Sousa | Tosador | |
| 7 | Aline Ferreira | Tosador | |
| 8 | Camila Araújo | Veterinário | Cadastrada, mas fora da agenda no MVP |

O login é `nome.sobrenome@example.com` (sem acento), por exemplo `fernanda.rocha@example.com`.

**Análise feita antes de gerar:**
- Fernanda e João já aparecem na transcrição da reunião. Fernanda fala da rotina da agenda, por isso ficou como a líder (e-mail 02: "apenas uma pessoa costuma ficar responsável pela agenda").
- João diz que "o banho e a tosa disputam a mesma equipe". Por isso não existe "banhista": os 4 tosadores fazem os dois serviços.
- O veterinário foi pedido na lista, mas o MVP só agenda banho e tosa. Ele fica cadastrado para não perder a informação, sem receber agendamentos.

## 4.2 Clientes e pets

| Dado | Quantidade | Por quê |
|---|---|---|
| Clientes | 70 | Pedido da apresentação |
| Com CPF | 33 | CPF é opcional (dados antigos incompletos) |
| Com e-mail | 27 | E-mail é opcional |
| Pets | 118 (87 cães, 31 gatos) | |
| Clientes com 1 / 2 / 3 / 4 pets | 38 / 20 / 8 / 4 | E-mail 02: muitos clientes têm mais de um pet; Fernanda: tutor com 3 ou 4 animais |
| Pets sem raça | 15 | Dado antigo incompleto |
| Pets sem data de nascimento | 39 | Dado antigo incompleto |
| Porte pequeno / médio / grande | 69 / 36 / 13 | Raças comuns no bairro, com o porte coerente com a raça |

Os blocos de clientes e pets saem do script [`ferramentas/gerar_dados_ficticios.py`](../ferramentas/gerar_dados_ficticios.py). Ele usa uma semente fixa (2026), então gera sempre os mesmos dados.

## 4.3 Agenda de exemplo

As datas são relativas ao dia da importação (`CURDATE()`): a agenda sempre aparece cheia no dia em que o banco é importado.

**Hoje: 27 agendamentos** para os 4 tosadores.

| Status | Quantidade |
|---|---|
| Agendado (falta confirmar) | 7 |
| Confirmado | 12 |
| Faltou | 2 |
| Concluído | 6 |

**Histórico (dias anteriores): 10 agendamentos**, escritos para contar uma história:

| Caso | O que mostra |
|---|---|
| **Leonardo Vieira** (3 pets, todos às 13:00 de hoje, cada um com um tosador diferente) | Cancelamento com motivo ("Tutor viajou"), remarcação, falta e atendimentos concluídos, incluindo um "Remarcado de". Mostra RN02, RN04, RN05, RN06 e RF09 |
| **Daniela Batista** | 3 faltas nos últimos 90 dias: primeira da lista "Mais faltaram" (RF04) |
| **Letícia Santos** e **Igor Cunha** | 2 faltas cada (contando as de hoje) |

O histórico tem **75 registros**: cada agendamento tem a linha de criação e uma linha para cada mudança de status, sempre com o funcionário que fez a mudança.

## 4.4 Como conferir

No VS Code, pela extensão **Database Client** (ou no MySQL Workbench), com o banco `petville` selecionado:

```sql
SELECT funcao, lider, COUNT(*) FROM funcionario GROUP BY funcao, lider;
SELECT COUNT(*) FROM cliente;                          -- 70
SELECT COUNT(*) FROM pet;                              -- 118
SELECT * FROM vw_faltas_por_cliente ORDER BY total_faltas DESC;
```
