# 3. Modelagem de dados

O banco é MySQL 8 (o mesmo script também roda no MariaDB). O script completo está em [`petville/sql/esquema.sql`](../petville/sql/esquema.sql), com um comentário em cada tabela dizendo qual requisito ela atende.

## 3.1 Diagrama entidade-relacionamento

```mermaid
erDiagram
    CLIENTE ||--|{ PET : "tem (RN01)"
    PET ||--o{ AGENDAMENTO : "recebe (RN02)"
    SERVICO ||--o{ AGENDAMENTO : "define a duração (RF07)"
    FUNCIONARIO ||--o{ AGENDAMENTO : "atende (tosador)"
    AGENDAMENTO |o--o| AGENDAMENTO : "remarcado de"
    AGENDAMENTO ||--|{ HISTORICO_AGENDAMENTO : "registra (RN04)"
    FUNCIONARIO ||--o{ HISTORICO_AGENDAMENTO : "fez a mudança"

    CLIENTE {
        int id_cliente PK
        varchar nome "obrigatório"
        varchar telefone "obrigatório, só números"
        char cpf "opcional, único"
        varchar email "opcional"
        datetime criado_em
    }
    PET {
        int id_pet PK
        int id_cliente FK
        varchar nome
        enum especie "cao, gato"
        enum porte "pequeno, medio, grande"
        varchar raca "opcional"
        date data_nascimento "opcional"
    }
    SERVICO {
        int id_servico PK
        varchar nome "único"
        smallint duracao_minutos "maior que zero"
    }
    FUNCIONARIO {
        int id_funcionario PK
        varchar nome
        enum funcao "atendente, tosador, veterinario"
        varchar email "único, login"
        char senha_hash "PBKDF2-SHA256"
        char sal
        boolean lider
        boolean ativo
        tinyint lider_unico "gerada, única"
    }
    AGENDAMENTO {
        int id_agendamento PK
        int id_pet FK
        int id_servico FK
        int id_profissional FK
        datetime data_hora_inicio
        enum status "RN05"
        int id_agendamento_origem FK "único"
        varchar observacao
    }
    HISTORICO_AGENDAMENTO {
        int id_historico PK
        int id_agendamento FK
        int id_funcionario FK
        enum status_anterior
        enum status_novo
        datetime data_hora
        varchar motivo
    }
```

## 3.2 Entidades

| Entidade | O que guarda | Requisitos |
|---|---|---|
| `cliente` | O tutor. Nome e telefone obrigatórios; CPF e e-mail opcionais (dados antigos incompletos) | RF01, RF06 |
| `pet` | Cada animal, sempre ligado a um cliente | RF02, RN01 |
| `servico` | Banho, Tosa e Banho + tosa, com a duração de cada um | RF07, RF03 |
| `funcionario` | Atendentes, tosadores e veterinário, com login e o papel de líder | RF05, login |
| `agendamento` | Um pet, um serviço, um tosador, um horário e o status | RF03, RF04, RN02, RN05 |
| `historico_agendamento` | Cada mudança de status: quem fez, quando e o motivo | RF08, RN04, RN06 |

Duas visões ajudam nas consultas: `vw_faltas_por_cliente` (RF04) e `vw_historico_cliente` (RN06).

## 3.3 Relacionamentos

| Relação | Cardinalidade | Por quê |
|---|---|---|
| cliente → pet | 1 para N | Tutor com 3 ou 4 animais (Fernanda). Todo pet tem dono (RN01), e o cadastro pede pelo menos um pet |
| pet → agendamento | 1 para N | Cada agendamento é de um pet só (RN02). O cliente vem do pet, sem repetir a coluna |
| servico → agendamento | 1 para N | A duração vem do serviço, não do agendamento |
| funcionario → agendamento | 1 para N | O profissional é sempre um tosador ativo (validado na aplicação) |
| agendamento → agendamento | 0 ou 1 | Remarcação: o novo horário aponta para o antigo em `id_agendamento_origem` (único: cada horário só é remarcado uma vez) |
| agendamento → historico | 1 para N | Toda mudança de status gera uma linha (RN04) |
| funcionario → historico | 1 para N | Quem confirmou, cancelou ou registrou a falta |

## 3.4 Decisões de modelagem

- **Nada é apagado.** Todas as chaves estrangeiras usam `ON DELETE RESTRICT`. Cancelar e remarcar mudam o status e geram histórico (RN04). Funcionário sai com `ativo = FALSE`.
- **Remarcar não altera o horário antigo.** O antigo fica `remarcado` e um novo agendamento é criado apontando para ele. Assim o histórico mostra "Remarcado de 30/10".
- **A falta é do cliente, não do pet.** A visão `vw_faltas_por_cliente` soma as faltas de todos os pets do tutor (e-mail 02: "lista de quem faltou mais").
- **Idade não é guardada.** Guardamos `data_nascimento` e calculamos a idade na tela (`formatacao.idade`).
- **ENUMs sem acento** (`cao`, `medio`, `concluido`): evitam erro de codificação entre o banco e o Python. A tela mostra "Cão", "Médio", "Concluído".
- **Um líder só, garantido pelo banco.** A coluna gerada `lider_unico` vale 1 para o líder e `NULL` para os outros. Como o `UNIQUE` aceita vários `NULL`, o banco recusa um segundo líder mesmo que alguém grave direto no banco. O `CHECK (lider = FALSE OR funcao = 'atendente')` garante que o líder é atendente. Ver [decisoes/0005-lider-unico-no-banco.md](decisoes/0005-lider-unico-no-banco.md).
- **Senha nunca é guardada.** Só o resumo PBKDF2-SHA256 (`senha_hash`) e o sal. Ver [decisoes/0003-senhas-pbkdf2.md](decisoes/0003-senhas-pbkdf2.md).
- **Choque de horário (RN03) na aplicação.** Um `UNIQUE (id_profissional, data_hora_inicio)` não serve: um horário cancelado continuaria bloqueando a vaga, e serviços de durações diferentes se sobrepõem sem começar no mesmo minuto. A consulta de conferência está no fim do `esquema.sql`. Ver [decisoes/0006-rn03-na-aplicacao.md](decisoes/0006-rn03-na-aplicacao.md).
- **Índices para a busca (RF01):** `cliente.nome`, `cliente.telefone` e `pet.nome`. Para a agenda: `agendamento (data_hora_inicio)` e `(id_profissional, data_hora_inicio)`.

## 3.5 Evolução do modelo

O modelo mudou três vezes (etapas 4, 5 e 10 do roteiro no README).

| Versão | O que mudou | Motivo |
|---|---|---|
| v1 | Primeira modelagem a partir do MVP. `funcionario.funcao` com `atendente`, `banhista` e `tosador`; sem líder e sem login | Leitura inicial: banho e tosa por profissionais diferentes |
| v2 | Funções passam a ser `atendente`, `tosador` e `veterinario`. Entram `lider`, `lider_unico` e o `CHECK` do líder | Fala do João ("banho e tosa disputam a **mesma** equipe"), e-mail 02 (uma pessoa cuida da agenda) e a equipe fictícia pedida: 3 atendentes (1 líder), 4 tosadores e 1 veterinário |
| v3 | Entram `email`, `senha_hash` e `sal` em `funcionario`, e a agenda de exemplo nos dados fictícios | O programa desktop precisa de login, e as telas precisam de uma agenda para mostrar |

Depois disso, só uma correção: `SET NAMES utf8mb4` no começo dos dois scripts, porque a importação pelo terminal trocava os acentos ("JoÃ£o").
