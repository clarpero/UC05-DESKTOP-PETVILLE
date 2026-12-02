# 8. Arquitetura

O programa é dividido em **camadas**. Cada camada só conversa com a de baixo. Assim, uma mudança na tela não quebra o banco, e uma regra nova não exige mexer na tela.

## 8.1 Camadas

```mermaid
flowchart TD
    main["main.py<br/>tema, banco, login, janela"] --> ui
    main --> instalacao["instalacao.py<br/>primeira execução: .env e criação do banco"]
    instalacao --> db
    subgraph ui["petville/ui — telas (só Qt)"]
        login.py
        janela_principal.py
        paginas["pagina_agenda.py<br/>pagina_clientes.py<br/>pagina_funcionarios.py"]
        dialogos["dialogo_cliente.py<br/>dialogo_agendamento.py<br/>dialogo_funcionario.py<br/>dialogo_conexao.py"]
        visual["componentes.py · tema.py · estilo.qss"]
    end
    ui --> servicos["servicos.py<br/>regras de negócio (RF, RN)"]
    servicos --> validacao["validacao.py<br/>campos digitados"]
    servicos --> seguranca["seguranca.py<br/>senhas"]
    servicos --> repositorio["repositorio.py<br/>todo o SQL"]
    ui --> formatacao["formatacao.py<br/>como os dados aparecem"]
    repositorio --> db["db.py<br/>conexão e transação"]
    db --> mysql[("MySQL 8")]
```

| Camada | Arquivo | Pode usar | Não pode usar |
|---|---|---|---|
| Conexão | `db.py` | PyMySQL, `config.py` | Nome de tabela, Qt |
| Dados | `repositorio.py` | `db.py` | Regras, Qt |
| Regras | `servicos.py` | repositório, validação, segurança | Qt |
| Primeira execução | `instalacao.py` | `db.py`, `config.py` | Qt |
| Campos | `validacao.py` | `erros.py` | Banco, Qt |
| Telas | `petville/ui/*` | serviços, formatação, instalação | SQL |

Conferência: dentro de `petville/`, só a pasta `ui` importa `PySide6`, e nenhum arquivo de `petville/ui` importa `repositorio` ou `db`.

## 8.2 Pastas

```
UC05-DESKTOP-PETVILLE/
├── main.py                  ponto de entrada
├── requirements.txt         versões das bibliotecas
├── .env.example             modelo da conexão (o .env fica fora do Git)
├── .vscode/                 tarefas, F5, testes e extensões recomendadas
├── petville/                o programa
│   ├── config.py            conexão (lida do .env) e horário da agenda
│   ├── erros.py             ErroValidacao, ErroRegra, ErroAcesso
│   ├── db.py                conexão, consultas, transação e scripts .sql
│   ├── instalacao.py        primeira execução: grava o .env e cria o banco
│   ├── sql/                 esquema.sql e dados_ficticios.sql (criam o banco)
│   ├── repositorio.py       todo o SQL
│   ├── validacao.py         regras dos campos
│   ├── formatacao.py        telefone, CPF mascarado, datas, idade
│   ├── seguranca.py         resumo das senhas (PBKDF2)
│   ├── servicos.py          regras de negócio
│   └── ui/                  telas, componentes, tema, fontes, ícones e logo
├── tests/                   pytest: unidade e integração
├── ferramentas/             recriar o banco, prints das telas e gerador de dados
└── docs/                    documentação do processo
```

## 8.3 Primeira execução

O `main.py` chama `instalacao.verificar()` antes do login e trata cada situação:

| Situação | Erro do MySQL | O que o programa faz |
|---|---|---|
| Pronto | nenhum | Abre o login |
| Senha errada ou não informada | 1045 | Abre a janela **Conexão com o MySQL**; grava o `.env` só quando o MySQL aceita a senha |
| Banco não existe | 1049 (ou banco sem tabelas) | Pergunta e cria o banco com os dois scripts, mostrando o resumo |
| MySQL desligado | 2003 | Explica o que conferir e fecha |

Cada situação resolvida volta para a verificação, até ficar **pronto**. A ferramenta `ferramentas/criar_banco.py` usa as mesmas funções pelo terminal.

## 8.4 Como um clique vira um registro

Exemplo: **Cancelar** um agendamento na agenda.

1. `pagina_agenda.py` pede o motivo (`QInputDialog`) e chama `servicos.cancelar(conn, ids, motivo, funcionario)`.
2. `servicos.cancelar` limpa o motivo. Se estiver vazio, levanta `ErroValidacao("motivo", ...)` (RF08).
3. Chama `repositorio.mudar_status(..., "cancelado", aceitos=("agendado", "confirmado"), ...)`.
4. `mudar_status` abre **uma transação**: trava a linha (`SELECT ... FOR UPDATE`), muda o status e grava o histórico. Se algo falhar, nada fica gravado (RN04).
5. Se nenhum agendamento mudou (já concluído, por exemplo), o serviço levanta `ErroRegra`.
6. A tela mostra a mensagem do erro, ou recarrega a agenda.

## 8.5 Boas práticas aplicadas

- **SQL parametrizado** (`%s`): o valor digitado nunca é colado no comando, o que evita injeção de SQL.
- **Transações** para tudo que grava mais de uma linha: cliente com pets, mudança de status com histórico, remarcação de vários pets (tudo ou nada) e troca de líder (tira o atual, marca o novo).
- **Erros com significado:** `ErroValidacao` traz o nome do campo (a tela leva o cursor até ele), `ErroRegra` explica a regra, `ErroAcesso` cuida do login e das permissões.
- **Tratamento central de falhas:** erro inesperado mostra uma mensagem simples e grava o detalhe técnico em `petville.log` (`sys.excepthook` e `componentes.mostrar_erro`). O programa nunca escreve senhas no log.
- **Configuração fora do código:** a conexão vem do arquivo `.env` (`PETVILLE_DB_*`), que fica fora do Git. Uma variável de ambiente com o mesmo nome tem prioridade.
- **Tokens de cor num lugar só** (`tema.py`), com contraste conferido por teste (texto comum com pelo menos 4,5:1).
- **Componentes reaproveitados** (`componentes.py`): campos rotulados, seletor de opções, etiquetas, janela de formulário.
- **Testes** de unidade (regras puras) e de integração (banco de teste separado, recriado a cada teste).
- **Lint** com o `ruff` (configuração no `pyproject.toml`).
- **Conexão que se recupera:** o MySQL derruba conexões paradas; `db.manter_viva` reabre antes de cada comando.

## 8.6 Executável

O `ferramentas/gerar_executavel.py` empacota o programa com o PyInstaller (ADR 0011). Duas regras fazem o mesmo código rodar igual pelo `F5` e pelo `PetVille.exe`:

- **Arquivos internos** (scripts `.sql`, estilo, ícones, fontes e logo) são achados pelo caminho do próprio módulo (`Path(__file__)`). O executável leva cada um para o mesmo caminho relativo, a partir da lista de `petville/recursos.py`.
- **Arquivos do computador** (`.env` e `petville.log`) ficam em `config.RAIZ`: a pasta do projeto, ou a pasta do `.exe` quando `sys.frozen` existe.

`PetVille --verificar` confere as duas coisas sem abrir janelas, e também se o Qt entendeu o `.qss` inteiro.

**Caminhos dentro do `.qss`:** o "visto" da caixa marcada usa o caminho da pasta do programa, que pode ter espaço ou acento (no executável, é a pasta temporária do usuário do Windows). O caminho vai sempre entre aspas (`url("...")`); sem elas, o Qt ignora o resto do estilo sem dar erro.

## 8.7 Limites conhecidos

- **Um computador por vez é o cenário testado.** O MySQL aceita vários, mas a tela não se atualiza sozinha quando outro computador muda a agenda: é preciso trocar de aba ou de dia.
- **Fuso horário:** o programa usa a hora do computador e o banco usa `CURDATE()` só nos dados fictícios. Os dois precisam estar com a data certa.
- **O cabeçalho mostra o nome de quem entrou.** Se o líder editar o próprio nome, o cabeçalho só muda na próxima entrada.
