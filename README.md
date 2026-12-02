# PetVille: agenda de banho e tosa

Aplicação desktop para a recepção da PetVille, um pet shop de bairro: agenda de banho e tosa por profissional, cadastro de tutores e pets, confirmação de horários e controle de faltas.

Projeto da UC05 (Desenvolvimento de Aplicativo Desktop) do Curso Técnico em Análise e Desenvolvimento de Software, Senac PI. Feito com **Python**, **PySide6** (telas) e **MySQL**, desenvolvido e executado no **VS Code**.

**Autores:** Claudio Rodrigues e Paulo Victor

> Aplicativo desenvolvido em sala de aula, na matéria Aplicação Desktop. Todas as informações e documentos contidos neste repositório são fictícios.

Este README é um **roteiro**: cada etapa mostra **o que foi feito** e **por quê**, na ordem em que o projeto foi construído. Primeiro vem o [roteiro resumido](#roteiro-resumido), numa tabela; depois, cada etapa explicada. No fim, [ideias para depois do MVP](#ideias-para-depois-do-mvp). A documentação completa do processo está em [`docs/`](docs/README.md), e o que é cada arquivo do projeto está no [guia dos arquivos](ARQUIVOS.md).

![Agenda do dia](docs/imagens/telas/02-agenda.png)

---

## Como rodar (VS Code + MySQL)

**Precisa de:** Python 3.10 ou mais novo, **MySQL 8** instalado e com o serviço ligado, e o **VS Code**.

### 1. Abrir no VS Code

1. **Arquivo → Abrir Pasta** e escolha a pasta do projeto.
2. O VS Code sugere as **extensões recomendadas** do projeto (`.vscode/extensions.json`). Instale todas:

| Extensão | Para quê |
|---|---|
| **Python** (Microsoft) | Rodar o programa, escolher o ambiente e rodar os testes |
| **Python Debugger** (Microsoft) | Abrir o programa com `F5` |
| **Ruff** | Aponta erros e imports sobrando enquanto você digita |
| **Database Client** (Weijan Chen) | Ver as tabelas e rodar consultas no MySQL sem sair do VS Code |

3. **Criar o ambiente:** `Ctrl+Shift+P` → **Python: Create Environment** → **Venv** → marque `requirements.txt`. O VS Code cria a pasta `.venv`, instala as bibliotecas e passa a usar esse Python.

### 2. Abrir o programa

Aperte `F5` (configuração **PetVille**) ou `Ctrl+Shift+B` (tarefa **PetVille: abrir o programa**).

**Na primeira vez**, o programa prepara tudo sozinho, como o App Biblioteca faz com o SQLite:
1. Abre a janela **Conexão com o MySQL**: digite a senha do seu MySQL e clique em **Conectar**. Se errar, ele avisa e pede de novo; só grava a senha (no arquivo `.env`) quando o MySQL aceita.
2. Pergunta se pode **criar o banco** `petville` com os dados de exemplo: clique em **Sim**.
3. Mostra o resumo (8 funcionários, 70 clientes, 118 pets e 27 agendamentos hoje) e abre o login.

Da segunda vez em diante, o programa vai direto para o login.

### Recriar o banco (agenda de exemplo de hoje)

A agenda de exemplo usa a **data do dia em que o banco foi criado**. Para vê-la cheia em outro dia (antes de uma apresentação, por exemplo):

`Ctrl+Shift+P` → **Tasks: Run Task** → **PetVille: recriar o banco (agenda de exemplo de hoje)** → confirme com `s`.

Isso **apaga** o banco e cria de novo. É opcional: o programa funciona sem esta etapa.

### O arquivo `.env`

Guarda a conexão com o MySQL. O programa cria este arquivo na primeira vez, a partir do modelo `.env.example`. Ele **não vai para o Git** (está no `.gitignore`), então a senha fica só no seu computador:

```
PETVILLE_DB_HOST=localhost
PETVILLE_DB_PORTA=3306
PETVILLE_DB_USUARIO=root
PETVILLE_DB_SENHA=sua_senha
PETVILLE_DB_NOME=petville
```

Para trocar a senha ou o usuário, edite o `.env` no próprio VS Code, ou apague o arquivo: o programa pede de novo ao abrir. Se a senha guardada parar de funcionar, a janela de conexão também volta sozinha.

### Onde fica o banco de dados

O banco é **local**: fica no MySQL deste computador, não na pasta do projeto, e **nunca vai para o Git**. Cada computador cria o seu no primeiro `F5`.

No repositório ficam só os **scripts** que criam o banco (`petville/sql/esquema.sql` e `petville/sql/dados_ficticios.sql`). O `.gitignore` deixa de fora qualquer outro `.sql`, como uma cópia do banco exportada pelo Workbench, e bancos em arquivo (`.db`, `.sqlite`).

### Ver as tabelas no VS Code

Na extensão **Database Client** (ícone de banco de dados na barra lateral): **+** → **MySQL** → host `localhost`, porta `3306`, usuário e senha do seu MySQL → **Connect**. O banco `petville` aparece com as tabelas e as visões.

### Pelo terminal do VS Code (sem as tarefas)

```
.venv\Scripts\activate
python main.py
```

Para recriar o banco pelo terminal: `python ferramentas/criar_banco.py`.

No Linux ou macOS, a ativação é `source .venv/bin/activate`.

### Login de teste

| Quem | E-mail | Senha |
|---|---|---|
| Fernanda Rocha (líder da recepção: vê a aba Funcionários) | `fernanda.rocha@example.com` | `petville123` |
| Patrícia Gomes (atendente) | `patricia.gomes@example.com` | `petville123` |

Todos os funcionários fictícios usam a mesma senha. A lista completa está em [docs/04-dados-ficticios.md](docs/04-dados-ficticios.md).

### Testes

Aba **Testes** do VS Code (ícone do frasco), tarefa **PetVille: testes**, ou `pytest` no terminal.

Os testes de integração usam a conexão do `.env`, criam um banco separado (`petville_teste`) e não mexem no banco `petville`. Sem o MySQL ligado, eles aparecem como pulados.

### Gerar o executável (para a recepção)

`Ctrl+Shift+P` → **Tasks: Run Task** → **PetVille: gerar o executável**. A tarefa instala o PyInstaller (`requirements-executavel.txt`), gera **`dist/PetVille.exe`** e confere o resultado com `PetVille --verificar`.

- É **um arquivo só**, que roda sem o Python. Copie para uma pasta do computador da recepção (por exemplo, `C:\PetVille`).
- O computador da recepção precisa do **MySQL ligado**. Na primeira vez, o PetVille pede a senha do MySQL e cria o banco, como no `F5`. O `.env` e o `petville.log` aparecem **ao lado do `.exe`**.
- O PyInstaller gera o executável do sistema em que roda: para ter o `.exe`, gere no Windows.
- As pastas `build/` e `dist/` ficam fora do Git.

---

## Telas

| Login | Clientes |
|---|---|
| ![Login](docs/imagens/telas/01-login.png) | ![Clientes](docs/imagens/telas/03-clientes.png) |
| **Novo cliente** | **Funcionários** (só o líder) |
| ![Novo cliente](docs/imagens/telas/04-novo-cliente.png) | ![Funcionários](docs/imagens/telas/05-funcionarios.png) |
| **Novo agendamento** | **Remarcar** (os pets marcados do tutor) |
| ![Novo agendamento](docs/imagens/telas/08-novo-agendamento.png) | ![Remarcar](docs/imagens/telas/09-remarcar.png) |
| **Editar funcionário** (passar a liderança) | **Primeira vez:** conexão com o MySQL |
| ![Editar funcionário](docs/imagens/telas/10-editar-funcionario.png) | ![Conexão com o MySQL](docs/imagens/telas/07-conexao.png) |

Explicação de cada tela em [docs/07-telas.md](docs/07-telas.md).

---

## Organização dos arquivos

Cada arquivo tem uma única responsabilidade. A descrição de **todos** os arquivos, um por um, está no [guia dos arquivos](ARQUIVOS.md); as camadas estão em [docs/08-arquitetura.md](docs/08-arquitetura.md).

| Arquivo | Responsabilidade |
|---|---|
| `main.py` | Liga tudo: log, tradução, tema, banco (criado na primeira vez), login e janela principal |
| `petville/config.py` | Conexão (lida do `.env`) e horário da agenda |
| `petville/db.py` | Conexão com o MySQL, consultas, transação e execução dos scripts `.sql` |
| `petville/sql/esquema.sql` | Script que cria o banco: tabelas, restrições, visões e os 3 serviços |
| `petville/sql/dados_ficticios.sql` | Script com a equipe, 70 clientes, 118 pets e a agenda de exemplo |
| `petville/instalacao.py` | Primeira execução: descobre o que falta (senha ou banco), grava o `.env` e cria o banco |
| `petville/recursos.py` | Arquivos que o programa lê do disco e que o executável leva junto |
| `petville/repositorio.py` | Todo o SQL do programa. Só ele conversa com as tabelas |
| `petville/validacao.py` | Regras dos campos digitados (telefone, CPF, e-mail, datas) |
| `petville/formatacao.py` | Como os dados aparecem na tela (telefone, CPF mascarado, idade) |
| `petville/seguranca.py` | Resumo das senhas (PBKDF2) |
| `petville/servicos.py` | Regras de negócio (RF e RN do MVP) |
| `petville/erros.py` | Erros com significado: validação, regra e acesso |
| `petville/ui/tema.py`, `estilo.qss` | Cores (tokens do Figma) e estilo das telas |
| `petville/ui/componentes.py` | Peças reaproveitadas: campos, etiquetas, seletor, janela de formulário |
| `petville/ui/dialogo_conexao.py` | Janela "Conexão com o MySQL", da primeira vez |
| `petville/ui/login.py` | Tela de login |
| `petville/ui/janela_principal.py` | Cabeçalho (abas, busca, usuário) e as páginas |
| `petville/ui/pagina_agenda.py` | Agenda do dia, confirmações e faltas |
| `petville/ui/dialogo_agendamento.py` | Janela "Novo agendamento": cliente, pet, serviço, tosador, dia e horário livre |
| `petville/ui/dialogo_remarcacao.py` | Janela "Remarcar": novo dia, tosador e horário para cada pet marcado |
| `petville/ui/pagina_clientes.py`, `dialogo_cliente.py` | Busca, ficha do cliente, cadastro e edição de cliente e pet |
| `petville/ui/pagina_funcionarios.py`, `dialogo_funcionario.py` | Funcionários (só o líder): cadastro, edição, senha nova e troca de líder |
| `tests/` | Testes de unidade e de integração |
| `ferramentas/criar_banco.py` | Recria o banco pelo terminal (agenda de exemplo no dia de hoje) |
| `ferramentas/gerar_executavel.py`, `requirements-executavel.txt` | Gera o `PetVille.exe` com o PyInstaller e confere com `--verificar` |
| `ferramentas/` (outros) | Prints das telas e gerador de dados fictícios |
| `.env.example` | Modelo da conexão com o MySQL. O programa cria o `.env` a partir dele (o `.env` fica fora do Git) |
| `.vscode/` | Tarefas, execução com `F5`, testes e extensões recomendadas |
| `docs/` | Documentação de todo o processo |

---

## Roteiro resumido

O caminho inteiro numa tabela, na ordem em que aconteceu. A explicação de cada etapa (o que foi feito e por quê) está logo abaixo, em **Roteiro de construção**.

| Parte | Etapa | O que foi feito |
|---|---|---|
| Análise | 1 | Ambiente: `requirements.txt` e `.gitignore` |
| Análise | 2 | Estudo de caso: e-mails, reunião e o que cada fala virou |
| Análise | 3 | Requisitos do MVP revisados (RF01 a RF09, RNF, RN01 a RN06) |
| Banco | 4 | Esquema v1: seis tabelas, histórico e nada apagado |
| Banco | 5 | Esquema v2: líder único, tosadores e veterinário |
| Banco | 6 | Dados fictícios: 8 funcionários, 70 clientes, 118 pets |
| Protótipo | 7 | Avaliação das telas originais do Figma |
| Protótipo | 8 | Telas revisadas no Figma |
| Protótipo | 9 | Decisão pelo desktop com PySide6 e PyMySQL |
| Banco | 10 | Esquema v3: login e agenda de exemplo |
| Camadas | 11 | Conexão, repositório (todo o SQL) e senhas |
| Camadas | 12 | Validação dos campos e regras de negócio |
| Camadas | 13 | Testes de unidade e de integração |
| Camadas | 14 | Correção: reconexão com o MySQL |
| Telas | 15 | Tema, fontes e componentes |
| Telas | 16 | Login |
| Telas | 17 | Agenda do dia e janela principal |
| Telas | 18 | Cadastro de cliente com vários pets |
| Telas | 19 | Clientes: busca, ficha e histórico |
| Telas | 20 | Funcionários (só o líder) |
| Ajustes | 21 | Correção: acentos na importação |
| Ajustes | 22 | Prints das telas |
| Ajustes | 23 a 25 | Correções encontradas nos prints |
| Ajustes | 26 | Documentação final, README, manual e changelog |
| Ambiente | 27 | MySQL e VS Code, sem XAMPP: `.env`, criação do banco e tarefas |
| Ambiente | 28 | Primeira vez: o programa pede a senha e cria o banco sozinho |
| Ambiente | 29 | Banco de dados só local: scripts dentro do programa e cópias do banco fora do Git |
| Agendamento | 30 | Cadastro de agendamento: só horários livres, sem choque de horário para o tosador nem para o pet |
| Agendamento | 31 | Correção: confirmar e cancelar só os pets marcados no cartão do tutor |
| Agendamento | 32 | Menu no bloco da agenda: concluir, registrar falta e cancelar no horário certo |
| Agendamento | 33 | Remarcação: os pets marcados do tutor ganham dia, tosador e horário novos, tudo ou nada |
| Cadastros | 34 | Editar cliente, pet e funcionário; senha nova; troca de líder numa transação |
| Entrega | 35 | Executável: um `PetVille.exe` que roda sem o Python, com o `.env` e o log ao lado dele |
| Agendamento | 36 | Correção: marcar cada pet no cartão "A confirmar hoje" (no Windows também) |
| Telas | 37 | Correção: o estilo deixava de valer quando a pasta do projeto tem espaço ou acento |

---

# Roteiro de construção

## Parte 1 — Análise

### Etapa 1 — Repositório, ambiente e `.gitignore`

**O que foi feito:** repositório criado, `requirements.txt` com as versões das bibliotecas e `.gitignore`.

**Por quê:** o `requirements.txt` permite instalar as mesmas versões em outra máquina. O `.gitignore` deixa fora do Git o que não é código: a `.venv`, os arquivos compilados e o `petville.log`.

### Etapa 2 — Estudo de caso

**O que foi feito:** os e-mails da cliente (três sprints), a transcrição da reunião e as informações de apoio foram organizados em [docs/01-estudo-de-caso.md](docs/01-estudo-de-caso.md), com uma tabela ligando cada fala ao requisito que ela gerou.

**Por quê:** a transcrição não traz requisitos prontos. Ler como analista é separar o que é função do sistema, qualidade esperada, restrição, regra de negócio e risco.

### Etapa 3 — Requisitos do MVP

**O que foi feito:** a primeira lista da dupla foi revisada e virou o MVP: RF01 a RF09, RNF01 a RNF03, RN01 a RN06, restrições, melhorias futuras e dúvidas para a cliente ([docs/02-requisitos-mvp.md](docs/02-requisitos-mvp.md)).

**Por quê:**
- **Idade virou data de nascimento:** idade muda todo ano; a data não.
- **CPF, e-mail, raça e nascimento opcionais:** os dados antigos estão incompletos (risco da Sprint 03).
- **RF08 (cancelar, nunca apagar):** "não quero que qualquer pessoa apague um agendamento sem registro".
- **RF09 (agendamentos do tutor juntos):** "quando muda um horário, às vezes esquecemos de remarcar todos".
- **Tolerância de atraso saiu das melhorias:** é uma pergunta para a cliente, não uma função.

---

## Parte 2 — Banco de dados

### Etapa 4 — Esquema do banco (v1)

**O que foi feito:** `esquema.sql` com `cliente`, `pet`, `servico`, `funcionario`, `agendamento` e `historico_agendamento`, as visões de faltas e de histórico e os três serviços.

**Por quê:**
- **Um pet por agendamento (RN02):** cliente com 3 pets ocupa 3 horários, como no e-mail 02.
- **Histórico em tabela própria:** cada mudança de status guarda quem fez, quando e por quê (RN04).
- **`ON DELETE RESTRICT` em todas as chaves:** o banco recusa apagar o que tem histórico.
- **Remarcação aponta para o horário antigo** (`id_agendamento_origem`), que fica com status `remarcado`.

### Etapa 5 — Líder único, tosadores e veterinário (v2)

**O que foi feito:** as funções passaram a ser atendente, tosador e veterinário. Entraram `lider`, a coluna gerada `lider_unico` (única) e um `CHECK` que exige que o líder seja atendente.

**Por quê:**
- **Sem "banhista":** o João disse que banho e tosa "disputam a mesma equipe".
- **Líder:** o e-mail 02 diz que uma pessoa cuida da agenda. O banco garante que só existe um, mesmo que alguém grave direto no banco ([decisão 0005](docs/decisoes/0005-lider-unico-no-banco.md)).
- **Veterinário cadastrado, fora da agenda:** foi pedido na equipe, mas o MVP só agenda banho e tosa.

### Etapa 6 — Dados fictícios

**O que foi feito:** `dados_ficticios.sql` com 3 atendentes (Fernanda é a líder), 4 tosadores, 1 veterinário, 70 clientes e 118 pets. Os clientes e pets saem de `ferramentas/gerar_dados_ficticios.py`.

**Por quê:**
- **Volume real:** busca, lista e agenda só são bem testadas com muitos registros.
- **Semente fixa:** o gerador produz sempre os mesmos dados.
- **Dados incompletos de propósito:** parte dos clientes sem CPF e parte dos pets sem raça ou nascimento, como os dados antigos da PetVille.
- **Nada real:** CPFs só com dígitos verificadores válidos e e-mails em `example.com`.

---

## Parte 3 — Protótipo

### Etapa 7 — Avaliação das telas do Figma

**O que foi feito:** as telas originais (login e principal) foram avaliadas contra o MVP e a modelagem ([docs/05-prototipo-figma.md](docs/05-prototipo-figma.md)).

**Por quê:**
- **"Cadastre-se" saiu:** num sistema interno, quem cadastra funcionário é o líder.
- **Busca sempre visível:** é a ação mais comum quando o cliente liga (RF01).
- **A agenda é a tela inicial:** é a prioridade nº 1 da cliente.

### Etapa 8 — Telas revisadas no Figma

**O que foi feito:** login, agenda, clientes, funcionários, novo cliente e novo funcionário refeitos com variáveis de cor.

**Por quê:** cada requisito ganhou um lugar na tela: colunas por tosador (RF05), horários livres (RF03), confirmações por tutor (RF09), quem mais faltou (RF04) e o histórico do cliente (RN06).

### Etapa 9 — Decisão pelo desktop com PySide6

**O que foi feito:** o RNF03 mudou de "web" para **desktop**. A documentação ganhou [docs/06-desktop-pyside6.md](docs/06-desktop-pyside6.md) e o [registro de decisões](docs/decisoes/README.md).

**Por quê:**
- **A UC05 pede desktop**, e um programa instalado é leve para o computador antigo da recepção (RNF01).
- **PyMySQL no lugar do driver do Qt:** o driver QMYSQL normalmente não vem no PySide6 do `pip` ([decisão 0002](docs/decisoes/0002-pymysql.md)).
- **Prints no lugar do Figma:** o plano gratuito do Figma chegou ao limite, e o print mostra o que o programa realmente faz.

### Etapa 10 — Login e agenda de exemplo no banco (v3)

**O que foi feito:** `funcionario` ganhou `email`, `senha_hash` e `sal`. Os dados fictícios ganharam senha e uma agenda de exemplo com 37 agendamentos e 75 registros de histórico.

**Por quê:**
- **Senha nunca é guardada:** só o resumo PBKDF2 e o sal ([decisão 0003](docs/decisoes/0003-senhas-pbkdf2.md)).
- **Datas relativas a hoje (`CURDATE()`):** a agenda aparece cheia no dia da importação.
- **Uma história nos dados:** o Leonardo Vieira tem cancelamento, remarcação, falta e atendimentos concluídos; a Daniela Batista é quem mais faltou.

---

## Parte 4 — Camadas do programa

### Etapa 11 — Conexão, repositório e senhas

**O que foi feito:** pacote `petville` com `config.py`, `erros.py`, `db.py`, `repositorio.py` e `seguranca.py`.

**Por quê:**
- **Todo o SQL num arquivo só** (`repositorio.py`): a tela não sabe SQL.
- **SQL parametrizado (`%s`):** o valor digitado nunca é colado no comando, o que evita injeção de SQL.
- **`transacao()`:** cliente com pets, ou status com histórico, é gravado inteiro ou não é gravado.
- **`SELECT ... FOR UPDATE`** ao mudar status: dois atendentes não mudam o mesmo agendamento ao mesmo tempo.
- **Conexão por variáveis de ambiente:** a senha do banco não fica no código.

### Etapa 12 — Validação e regras de negócio

**O que foi feito:** `validacao.py` (campos), `formatacao.py` (como os dados aparecem) e `servicos.py` (regras do MVP).

**Por quê:**
- **`ErroValidacao(campo, mensagem)`:** a tela sabe qual campo está errado e leva o cursor até ele.
- **Horários livres (RF03)** calculados numa função pura, `horarios_livres`, fácil de testar.
- **Confirmações agrupadas por tutor (RF09)** e **cancelar exige motivo (RF08)**.
- **Permissões no serviço, não só na tela:** só o líder cadastra e desativa funcionários; o líder e o próprio usuário não são desativados.

### Etapa 13 — Testes

**O que foi feito:** testes com `pytest` para validação, formatação, senhas e regras, e testes de integração que criam o banco `petville_teste` a partir dos dois scripts. Configuração do `ruff` no `pyproject.toml`.

**Por quê:** as regras do MVP são conferidas de verdade no banco: login, confirmação gravando histórico, cancelamento sem motivo recusado, CPF repetido, segundo líder recusado (pelo serviço e pelo banco). O banco de teste é recriado a cada teste, então um não interfere no outro.

### Etapa 14 — Correção: reconexão sem `reconnect`

**O que foi feito:** `db.manter_viva` testa a conexão com `ping()` e, se ela caiu, abre de novo.

**Por quê:** os testes mostraram um aviso: o PyMySQL descontinuou `ping(reconnect=True)`. Um teste novo fecha a conexão e confere que o programa se recupera.

---

## Parte 5 — Telas

### Etapa 15 — Tema, fontes e componentes

**O que foi feito:** `tema.py` com os tokens de cor do Figma, `estilo.qss` com marcadores (`$marrom_700`), fonte Nunito junto com o programa, ícones SVG e `componentes.py` com as peças reaproveitadas.

**Por quê:**
- **O QSS não tem variáveis:** o `tema.py` troca cada marcador pelo valor do token. Mudar uma cor é mudar uma linha.
- **Contraste testado:** um teste confere que o texto comum tem pelo menos 4,5:1 com o fundo, inclusive nas cores de status.
- **Fonte junto com o programa:** o computador da recepção não precisa ter a Nunito instalada.
- **`JanelaFormulario`:** todas as janelas de cadastro têm o aviso de obrigatórios, a mensagem de erro e os botões Salvar e Cancelar no mesmo lugar.

### Etapa 16 — Tela de login

**O que foi feito:** login por e-mail e senha, com o olho para mostrar a senha e limite de 5 tentativas.

**Por quê:** sem "Cadastre-se" nem "Esqueci minha senha": quem cria e troca senhas é o líder. O funcionário desativado não entra.

### Etapa 17 — Agenda do dia e janela principal

**O que foi feito:** janela principal com cabeçalho e a aba **Agenda**: uma coluna por tosador, blocos esticados pela duração do serviço, horários livres, faixa do horário atual, painel "A confirmar hoje" e "Mais faltaram". O `main.py` passou a abrir a janela depois do login (o Sair volta para o login), a gravar as falhas em `petville.log` e a traduzir os botões padrão do Qt (Sim, Não, Cancelar).

**Por quê:**
- **`QTableWidget` com `setSpan`:** um banho + tosa de 90 min ocupa 3 linhas, como no papel.
- **Status escrito no bloco**, além da cor (RN05): a informação não depende só da cor.
- **Confirmar pelo cartão do tutor:** uma ligação confirma todos os pets (RF09).
- **Botões da próxima etapa já no lugar** (Novo agendamento, Remarcar): mostram um aviso em vez de sumir.

### Etapa 18 — Cadastro de cliente com vários pets

**O que foi feito:** janela **Novo cliente** com o tutor e quantos pets forem precisos, e janela **Novo pet** para um cliente existente.

**Por quê:**
- **Tudo numa transação:** se um pet tiver erro, o tutor não fica gravado pela metade.
- **Máscaras** no telefone, CPF e data: menos erro de digitação.
- **O erro de um pet aponta para o pet certo** (`pet1.porte`, por exemplo).

### Etapa 19 — Tela de clientes

**O que foi feito:** aba **Clientes** com a lista (todos ou o resultado da busca) e a ficha: pets, faltas, agendamentos de hoje, CPF mascarado e o histórico de atendimentos. A busca do cabeçalho funciona de qualquer aba.

**Por quê:**
- **Busca por tutor, telefone ou pet (RF01)**, com o pet que bateu na linha, porque muitos tutores têm pets com o mesmo nome.
- **CPF mascarado:** só o começo e o fim, o suficiente para conferir com o cliente.
- **Histórico com quem fez cada mudança (RN06):** "Cancelado por Fernanda Rocha · motivo: Tutor viajou".

### Etapa 20 — Tela de funcionários (só o líder)

**O que foi feito:** aba **Funcionários**, que só aparece para o líder, com filtros, cadastro, desativar e reativar.

**Por quê:**
- **Desativar em vez de excluir:** a pessoa perde o acesso e o histórico continua.
- **"Líder da recepção" só disponível para atendente e quando não há líder:** a tela segue a mesma regra do banco.

---

## Parte 6 — Ajustes e documentação

### Etapa 21 — Correção: acentos trocados na importação

**O que foi feito:** `SET NAMES utf8mb4` no começo dos dois scripts SQL.

**Por quê:** importando pelo terminal, o MySQL lia o arquivo como latin1 e gravava "JoÃ£o" no lugar de "João".

### Etapa 22 — Prints das telas

**O que foi feito:** `ferramentas/capturar_telas.py` abre o programa sem mostrar janela, com o relógio parado às 11:20, e salva os prints em `docs/imagens/telas`. A documentação das telas está em [docs/07-telas.md](docs/07-telas.md).

**Por quê:** o print mostra o que o programa realmente faz, e sai igual toda vez que é gerado.

### Etapas 23 a 25 — Correções encontradas nos prints

**O que foi feito:**
- O botão "+ Livre para encaixe" passou a ocupar todo o espaço livre da coluna.
- Ao trocar de cliente, a ficha anterior é escondida na hora, antes de o Qt apagá-la.
- As janelas de formulário calculam a altura pela largura, e os botões de opção têm a altura dos campos (antes ficavam espremidos pela ajuda embaixo).

**Por quê:** olhar os prints com calma mostrou detalhes que passavam despercebidos usando o programa.

### Etapa 26 — Documentação final

**O que foi feito:** modelagem de dados com o diagrama, dados fictícios, arquitetura, este roteiro, o [manual da recepção](MANUAL.md), o [changelog](CHANGELOG.md) e a licença.

**Por quê:** a documentação conta o caminho inteiro, do e-mail da cliente ao programa funcionando.

---

## Parte 7 — Ambiente

### Etapa 27 — MySQL e VS Code, sem XAMPP

**O que foi feito:** o projeto passou a usar só o **MySQL instalado** e o **VS Code**.
- A conexão vem do arquivo `.env` (modelo no `.env.example`), lido pelo `config.py`.
- `ferramentas/criar_banco.py` cria o banco e importa os dados fictícios. Na primeira vez, pede a senha e cria o `.env`.
- A pasta `.vscode` traz as tarefas (criar o banco, abrir o programa, testes, prints), a execução com `F5`, a aba de testes e as extensões recomendadas.
- `db.py` ganhou `ler_script` e `executar_script`, usados pela ferramenta e pelos testes (antes, essa parte ficava só no `conftest.py`).

**Por quê:**
- **O MySQL instalado tem senha** no usuário `root` (o do XAMPP não tinha). A senha vai no `.env`, fora do código e fora do Git.
- **Importar pelo Python, não pelo terminal do MySQL:** o script lê os arquivos em UTF-8 e não depende do `mysql` no PATH nem do PowerShell, que não aceita o `<` e pode trocar os acentos.
- **Tudo dentro do VS Code:** criar o banco, abrir o programa, rodar os testes e ver as tabelas sem sair do editor.
- **Conferido no MySQL 8:** os 97 testes passam no MySQL 8.0 com senha e com o modo `ONLY_FULL_GROUP_BY`, que vem ligado no MySQL e desligado no MariaDB.

### Etapa 28 — O programa cria o banco sozinho na primeira vez

**O que foi feito:** antes do login, o `main.py` confere o banco com o `petville/instalacao.py` e resolve o que falta:
- **Senha do MySQL errada ou ainda não informada:** abre a janela **Conexão com o MySQL** (`dialogo_conexao.py`). Ela testa a senha no MySQL e só grava o `.env` quando ele aceita; se errar, avisa e pede de novo.
- **Banco que não existe (ou vazio):** pergunta e cria o banco com os dados de exemplo, mostrando o resumo no fim.
- **MySQL desligado:** explica o que conferir e fecha.

A tarefa de criar o banco virou **recriar o banco**: só é usada para refazer a agenda de exemplo no dia de hoje. Pelo terminal, ela também passou a pedir a senha de novo quando o MySQL recusa (até 3 vezes).

**Por quê:**
- **Mesma experiência do App Biblioteca:** lá o SQLite cria o arquivo do banco sozinho. Com o MySQL o banco fica no servidor, então o programa precisa da senha e de criar o banco; agora ele faz isso no primeiro `F5`, sem uma etapa antes.
- **Errar a senha não estraga nada:** a senha só é gravada depois de o MySQL aceitar.
- **A regra fica fora da tela:** `instalacao.py` não usa Qt; a janela e a ferramenta do terminal usam as mesmas funções.
- **Testado:** os casos de senha errada, MySQL desligado, banco inexistente e banco vazio, e a criação completa pelo próprio programa (112 testes no MySQL 8.0).

### Etapa 29 — Banco de dados só local

**O que foi feito:**
- Os scripts que criam o banco saíram da pasta `banco_de_dados/` e foram para dentro do programa, em `petville/sql/`. Eles são parte do código, como o `schema.sql` do App Biblioteca.
- O `.gitignore` ganhou uma seção para o banco: **qualquer** arquivo `.sql` fica fora do Git (cópias do banco exportadas pelo Workbench ou pela extensão do VS Code), menos os dois scripts do programa. Bancos em arquivo (`.db`, `.sqlite`) e backups (`.dump`, `.bak`) também ficam de fora.
- Nova seção **Onde fica o banco de dados** neste README.

**Por quê:**
- **O banco é de cada computador.** Os dados ficam no MySQL local e nunca vão para o GitHub. O nome `banco_de_dados/` dava a impressão de que o banco estava no repositório.
- **Proteção contra engano:** uma cópia do banco com dados reais exportada para a pasta do projeto não entra num commit por acidente.
- **O primeiro `F5` continua criando tudo:** os scripts seguem junto com o programa.

## Parte 8 — Agendamento

### Etapa 30 — Cadastro de agendamento

**O que foi feito:** a janela **Novo agendamento** (`dialogo_agendamento.py`) ligada nos três lugares que antes mostravam o aviso "próxima etapa":
- **+ Novo agendamento**, na agenda: abre vazia, no dia que está na tela;
- **+ Livre para encaixe**, na agenda: já abre com o tosador e o horário daquele espaço livre;
- **+ Novo agendamento**, na ficha do cliente: já abre com o cliente.

Na janela, a recepção busca o cliente (pelo nome, telefone ou pet), escolhe o pet, o serviço, o tosador e o dia, e **só aparecem os horários livres**, de 30 em 30 minutos.

Por trás:
- `servicos.inicios_livres` calcula os horários em que o serviço cabe sem cruzar outro atendimento e termina até 18:00; `servicos.horarios_para_agendar` busca o que já está ocupado no dia.
- `servicos.agendar` confere tudo de novo antes de gravar: pet, serviço, tosador ativo, horário dentro do expediente e que ainda não passou.
- `repositorio.inserir_agendamento` grava numa transação: trava o tosador e o pet (`SELECT ... FOR UPDATE`), procura choque de horário e só então grava o agendamento e a primeira linha do histórico.

**Por quê:**
- **RN03 garantida na hora de gravar:** a janela mostra só horários livres, mas outro atendente pode ter pegado o horário enquanto ela estava aberta. A trava faz o segundo esperar o primeiro terminar; aí ele encontra o choque e recebe a mensagem, e a lista de horários se atualiza.
- **Um pet não fica em dois lugares:** além do tosador, o choque também é conferido para o pet. É a mesma ideia da RN02 (um pet por agendamento) aplicada ao horário.
- **Falta, cancelamento e remarcação liberam a vaga:** só agendado e confirmado ocupam o horário, como na consulta de choque que já estava no `esquema.sql` (decisão 0006).
- **O histórico começa na criação:** a primeira linha diz quem agendou, e o agendamento entra direto em "A confirmar hoje".
- **Testado:** horários livres, choque do tosador, choque do pet, vaga liberada pelo cancelamento, campos inválidos, tosador desativado e a janela completa (133 testes no MySQL 8.0).

### Etapa 31 — Correção: confirmar e cancelar só os pets marcados

**O problema:** no painel "A confirmar hoje", cada cartão junta os pets de um tutor, e **Confirmar**, **Remarcar** e **Cancelar** agiam em **todos** os pets do cartão. Se o tutor confirmava dois pets e desistia do terceiro, não havia como registrar; e cancelar um pet cancelava os três, com o mesmo motivo.

**O que foi feito:**
- Cada pet do cartão ganhou uma **caixa de marcar**, que já começa marcada. Os três botões agem **só nos pets marcados**.
- Sem nenhum pet marcado, os botões ficam desligados. Com um agendamento só, o cartão não mostra caixa.
- O pedido de motivo do cancelamento **lista os pets** que vão ser cancelados.
- A caixa marcada ganhou o ícone de "visto" (`icones/marcado.svg`), para não depender só da cor.

**Por quê:**
- **O RF09 pede para mostrar os pets do tutor juntos**, para ninguém esquecer de algum na ligação, e não para obrigar a tratar todos do mesmo jeito. Na primeira versão, eu tinha lido como "tudo ou nada".
- **Confirmar todos continua sendo um clique**, porque as caixas já vêm marcadas.
- **Testado:** o cartão envia só os marcados; e, na agenda com o banco de teste, confirmar Belinha e Billy deixa a Nina a confirmar, e cancelar a Nina não mexe nos outros dois (138 testes).

### Etapa 32 — Falta, concluído e cancelar pelo bloco da agenda

**O problema:** os agendamentos novos ficavam "agendado" ou "confirmado" para sempre, mesmo depois do horário. Não havia como registrar a falta, então o controle de faltas (RF04), um dos principais problemas da cliente, não funcionava para eles. E um agendamento já confirmado não podia ser cancelado.

**O que foi feito:** clicar num bloco da agenda abre um menu com o que dá para fazer com ele, conforme o status e o horário (`servicos.acoes_possiveis`):

| Quando | Ações |
|---|---|
| Antes do horário | **Confirmar** (se ainda não foi), **Remarcar** e **Cancelar** |
| Depois que o horário começou | **Concluir atendimento** e **Registrar falta** |
| Concluído ou falta | Nada: o status não muda mais |

- `servicos.registrar_falta` e `servicos.concluir` só aceitam agendamentos cujo horário já começou. A falta pede confirmação, porque conta em "Mais faltaram".
- `servicos.cancelar` passou a recusar cancelar depois que o horário começou: aí o certo é concluir ou registrar a falta.
- Todas as mudanças passam pelo `repositorio.mudar_status`, que grava o histórico na mesma transação (RN04).

**Por quê:**
- **Sem registrar a falta, não existe controle de faltas.** Agora a falta entra no histórico do cliente, na etiqueta da ficha e na lista "Mais faltaram".
- **Cada ação no seu momento:** não dá para registrar falta de quem ainda nem chegou na hora, nem cancelar um atendimento que já começou. As regras ficam no `servicos.py`; a tela só mostra o que é permitido.
- **Testado:** as ações por status e horário, a falta entrando em "Mais faltaram", concluir, cancelar um confirmado e as recusas fora de hora (155 testes).

### Etapa 33 — Remarcação em grupo

**O problema:** o botão **Remarcar** (no cartão do tutor e no menu do bloco) só mostrava o aviso "próxima etapa". Quando o tutor pedia outro horário, a atendente tinha de cancelar e agendar de novo, pet por pet, e o histórico não mostrava que era o mesmo atendimento mudado de dia.

**O que foi feito:**
- Janela **Remarcar** (`ui/dialogo_remarcacao.py`): um dia novo para todos e, para cada pet marcado, o tosador (começa com o de antes) e o horário. Aparecem só os horários livres.
- **Os horários antigos contam como livres** (o pet pode ir para outro horário do mesmo dia, ou dois pets podem trocar de tosador), e o horário escolhido para um pet **some da lista do outro** quando é o mesmo tosador.
- `servicos.remarcar` confere tudo de novo: o agendamento ainda está agendado ou confirmado, o horário antigo ainda não começou, o tosador está ativo, o horário novo é válido e diferente do antigo, e os horários novos não se cruzam entre si.
- `repositorio.remarcar` grava **tudo numa transação só**: trava o tosador e o pet, confere se outro atendente não mexeu nesses agendamentos, confere o choque de horário (RN03) ignorando os antigos, muda o antigo para `remarcado` (com o motivo no histórico) e cria o novo apontando para ele em `id_agendamento_origem`.
- Depois de remarcar, a agenda vai para o dia novo.
- `SeletorDia` (o dia com as setas) saiu da janela de agendamento para os componentes, porque as duas janelas usam.
- O botão principal ganhou uma borda transparente, para a borda amarela do foco não espremer o texto.

**Por quê:**
- **Tudo ou nada:** se o horário de um pet não der, nenhum muda. Assim o tutor não fica com metade dos pets num dia e metade no outro sem saber.
- **Nada é apagado (RN04):** o horário antigo continua no histórico do cliente como "Remarcado", e o novo sabe de onde veio.
- **A conferência é feita de novo ao gravar**, porque outro atendente pode ter ocupado o horário enquanto a janela estava aberta.
- **Testado:** os três pets do Leonardo para amanhã, o horário antigo livre, a troca de tosadores entre dois pets, horários novos que se cruzam, choque com outro atendimento sem mudar nenhum, horário que já começou, horário passado, remarcar o que já foi remarcado e a janela completa (169 testes).

## Parte 9 — Cadastros

### Etapa 34 — Edições e troca de líder

**O problema:** os botões **Editar** (dados do cliente, cada pet e cada funcionário) só mostravam o aviso "próxima etapa". Um telefone trocado ou um porte errado não tinha conserto; quem esquecia a senha ficava sem entrar; e não havia como trocar o líder da recepção.

**O que foi feito:**
- **Editar cliente** e **Editar pet** reaproveitam as janelas de cadastro, já preenchidas, com as mesmas regras (`validacao.cliente` e `validacao.pet`). O pet continua com o mesmo tutor (RN01). Na janela do cliente, os pets ficam de fora: cada um tem o seu **Editar** na ficha.
- **Editar funcionário** (só o líder): nome, e-mail e função. **Nova senha** é opcional: em branco, mantém a atual; preenchida (mínimo de 8 caracteres), redefine a senha de quem esqueceu.
- **Troca de líder:** no cadastro de um atendente ativo, o líder marca **Líder da recepção**. A janela explica o que vai acontecer ("a liderança passa de Fernanda Rocha para Patrícia Gomes"). `repositorio.atualizar_funcionario` faz tudo numa transação: **primeiro tira o líder atual, depois marca o novo**. Quem passou a liderança volta para o login, porque perdeu a aba Funcionários.
- No cadastro do líder, a caixa e a função ficam travadas: o líder só deixa de ser líder passando a liderança para outra pessoa.
- **Tosador com agendamentos em aberto** (agendado ou confirmado) não pode ser desativado nem mudar de função: a agenda tem uma coluna por tosador ativo, e os horários dele sumiriam sem ninguém para atender. A mensagem pede para remarcar, concluir ou registrar a falta antes.
- O aviso "próxima etapa" saiu do programa: todos os botões funcionam.

**Por quê:**
- **A ordem da troca importa:** o banco aceita um líder só (`uq_funcionario_lider`). Marcar o novo antes de tirar o atual daria erro; e, se qualquer passo falhar (um e-mail repetido, por exemplo), a transação desfaz tudo e o líder continua o mesmo.
- **Reaproveitar as janelas de cadastro** mantém as mesmas regras e o mesmo visual no cadastro e na edição, sem código duplicado.
- **Senha nova pelo líder:** ninguém vê a senha de ninguém (ADR 0003); quem esqueceu recebe uma nova.
- **Testado:** editar cliente (CPF de outro cliente, telefone inválido), editar pet (tutor mantido, nascimento no futuro), senha mantida e redefinida, e-mail repetido, só o líder edita, troca de líder (e erro no meio sem mudar nada), tosador e atendente inativo não viram líder, líder não muda de função, tosador com agendamentos e as janelas (191 testes).

## Parte 10 — Entrega

### Etapa 35 — Executável

**O problema:** para usar o PetVille, o computador da recepção precisava do Python, das bibliotecas e do VS Code. Na recepção, isso é instalação demais e risco de alguém mexer no código sem querer.

**O que foi feito:**
- `ferramentas/gerar_executavel.py` chama o **PyInstaller** com `--onefile` (um arquivo só), `--windowed` (sem a janela preta do terminal) e o ícone `logo.ico`. A tarefa **PetVille: gerar o executável** instala o PyInstaller (`requirements-executavel.txt`) e roda o script.
- `petville/recursos.py` lista o que o programa lê do disco (scripts `.sql`, estilo, ícones, fontes e logo). O script usa essa lista no `--add-data`, com o **mesmo caminho** do projeto, então o código acha tudo do mesmo jeito dentro do executável.
- `config.pasta_do_programa`: no executável, o `.env` e o `petville.log` ficam **na pasta do `.exe`**, e não na pasta temporária onde o executável abre os arquivos internos (que é apagada ao fechar).
- Sem `.env.example` por perto (no executável só existe o `.exe`), o `.env` da primeira vez sai de um modelo dentro do programa (`instalacao.MODELO_ENV`).
- **`PetVille --verificar`**: confere, sem abrir janelas, se os arquivos internos existem, se o Qt carrega as fontes, os ícones `.svg`, o logo e a tradução, e como está o MySQL. O script roda essa verificação logo depois de gerar.

**Por quê:**
- **Um arquivo só** é o mais simples de entregar e atualizar: copiar o `.exe` novo por cima do antigo. O `.env` e o banco ficam fora dele, então atualizar o programa não perde a conexão nem os dados.
- **A lista de arquivos num lugar só** (`recursos.py`) evita o erro mais comum do PyInstaller: o executável abrir sem o estilo ou sem os ícones porque um `--add-data` ficou de fora. Um teste confere que tudo o que o programa lê está na lista.
- **O `--verificar`** pega esse tipo de problema na hora de gerar, e não no computador da recepção.
- **Testado:** pasta do `.env` e do log no executável, todos os arquivos internos na lista, as opções do PyInstaller, o `.env` criado sem o `.env.example` e o `--verificar` (197 testes). O executável foi gerado e aberto no Linux (69 MB): achou todos os arquivos, criou o `petville.log` ao lado dele e ficou na tela de login esperando.

---

## Parte 11 — Ajustes depois da entrega

### Etapa 36 — Correção: marcar cada pet no cartão "A confirmar hoje"

**O problema (relatado no uso, no Windows):** num tutor com dois ou mais pets, não dava para marcar a caixa de cada pet, e **Confirmar** e **Cancelar** continuavam agindo em todos. A agenda central funcionava normalmente. No Linux, com o mouse de verdade nos testes, as caixas mudavam; a diferença estava no Windows e no jeito de usar:
- A primeira suspeita foi o estilo nativo do Windows 11 (o programa não escolhia o estilo base do Qt). O vídeo do problema mostrou a causa de verdade, corrigida na **Etapa 37**: o estilo inteiro deixava de valer quando a pasta do projeto tem espaço ou acento.
- As caixas começavam **todas marcadas**. Quem clica para "selecionar" um pet, na verdade, desmarca. E quem não consegue ver a caixa mudar aperta Confirmar com todas marcadas: confirma tudo.
- Só a caixa de 18 px recebia o clique; clicar no nome do pet não fazia nada.

**O que foi feito:**
- `tema.aplicar` usa o estilo **Fusion** em todo sistema: ele obedece ao `.qss` por inteiro, e o Windows fica igual aos prints e aos testes.
- Cada pet virou uma **linha de marcar** (`LinhaPet`): a linha inteira recebe o clique, e a linha marcada fica **amarela**, então o estado não depende só do desenho da caixa.
- As linhas **começam desmarcadas**. O cartão mostra "2 de 3 pets marcados" e tem **Marcar todos** (que vira "Desmarcar todos").
- Sem nenhum pet marcado, os botões ficam **cinza** (antes, desligados, pareciam iguais aos ligados).

**Por quê:**
- **Nada é confirmado sem querer:** começar desmarcado faz a atendente escolher os pets da ligação. Para confirmar todos, continua fácil: "Marcar todos" e "Confirmar".
- **Três sinais do que está marcado** (caixa, linha amarela e contagem), para funcionar mesmo se um deles não aparecer bem em algum computador.
- **Testado:** o cartão começa sem nenhum marcado, clicar no texto e na caixa com o mouse marca (e a caixa não marca duas vezes), "Marcar todos", os botões desligados, o estilo Fusion, e na agenda confirmar Belinha e Billy deixa a Nina a confirmar (200 testes).

---

### Etapa 37 — Correção: estilo quebrado com espaço ou acento na pasta

**O problema:** o vídeo do cartão "A confirmar hoje" no Windows mostrou mais do que a caixa de marcar: os cartões estavam cinza, sem borda; o "2 pets" sem a etiqueta amarela; os blocos da agenda sem cor; o menu do bloco sem estilo. E as caixas apareciam vazias, embora começassem **marcadas**. Por isso a atendente desmarcava sem ver: ao clicar no pet de baixo para cancelar, ele era desmarcado, e o Cancelar cancelava o de cima.

A causa: o "visto" da caixa marcada (Etapa 31) entrou no `estilo.qss` como `url(caminho/marcado.svg)`, **sem aspas**, com o caminho da pasta do projeto. Numa pasta com espaço ou acento (por exemplo, `C:/Users/.../Área de Trabalho/...`), o Qt não entende a linha, avisa "Could not parse application stylesheet" num lugar que ninguém vê e **ignora tudo o que vem depois** no arquivo: a própria caixa marcada, os cartões, as etiquetas, os blocos e o menu. Os testes não pegavam porque a pasta do projeto aqui não tem espaço. Reproduzido copiando o projeto para `/tmp/Área de Trabalho/UC05 PetVille (Senac) D'Ávila`: o cartão ficou igual ao do vídeo.

**O que foi feito:**
- O caminho vai **entre aspas** no `.qss` (`url("...")`), e `tema.caminho_no_qss` protege aspas e barras dentro dele.
- `tema.estilo_entendido(app)` aplica o estilo e confere se o Qt entendeu tudo. O **`PetVille --verificar`** passou a mostrar essa linha: com o erro antigo, ela aparece como `[FALTA]`.
- Os **avisos do próprio Qt** vão para o `petville.log`. No executável não existe terminal, e esse aviso se perdia.

**Por quê:**
- Na recepção, o projeto (ou o `PetVille.exe`, que abre os arquivos na pasta temporária do usuário do Windows) pode estar em qualquer pasta, com qualquer nome. O programa tem de funcionar do mesmo jeito.
- Um erro de estilo não derruba o programa, só deixa as telas erradas. Por isso ele precisa ser **visto**: no `--verificar` e no log.
- **Testado:** o estilo com uma pasta com espaço, acento, parênteses e apóstrofo (o cartão sai branco, como no `.qss`), um estilo quebrado de propósito é percebido, e o caso relatado: clicar no pet de baixo com o mouse e Cancelar cancela só ele (203 testes). O teste do estilo falha com o `.qss` antigo.

---

## Regras do sistema (resumo)

| Regra | Onde fica no código |
|---|---|
| RF01 Busca por tutor, telefone ou pet | `repositorio.buscar_clientes` |
| RF02, RF06, RN01 Cadastro de cliente e pets | `validacao.cliente`, `validacao.pet`, `servicos.cadastrar_cliente` |
| RF03 Horários livres (mínimo de 1 hora, só a partir de agora) | `servicos.horarios_livres`, `config.ENCAIXE_MINIMO` |
| RF04 Confirmação e quem mais faltou (90 dias) | `servicos.confirmar`, `servicos.mais_faltaram` |
| RF05 Uma coluna por tosador ativo | `servicos.montar_agenda` |
| RF03, RF07 Agendar: pet, serviço, tosador e só horários livres | `servicos.horarios_para_agendar`, `servicos.agendar` |
| RN03 Sem choque de horário para o tosador (nem para o pet) | `repositorio.inserir_agendamento` |
| RF08, RN04 Cancelar com motivo, nunca apagar, só antes do horário | `servicos.cancelar`, `repositorio.mudar_status` |
| RF04 Falta e atendimento concluído, só depois do horário | `servicos.registrar_falta`, `servicos.concluir`, `servicos.acoes_possiveis` |
| RF09 Agendamentos agrupados por tutor; os botões valem para os pets marcados | `servicos.agrupar_por_tutor`, `CartaoConfirmacao.marcados` |
| RF04, RF09, RN04 Remarcar os pets marcados, tudo ou nada, sem apagar o antigo | `servicos.remarcar`, `repositorio.remarcar` |
| RN05 Status com nome e cor | `formatacao.NOMES_STATUS`, `tema.STATUS` |
| RN06 Histórico do cliente | `repositorio.historico_do_cliente`, `servicos.texto_do_registro` |
| Líder único e atendente | banco (`lider_unico`, `CHECK`) e `servicos.cadastrar_funcionario` |
| Editar cliente e pet com as regras do cadastro | `servicos.editar_cliente`, `servicos.editar_pet` |
| Troca de líder numa transação (tira o atual, marca o novo) e senha nova | `servicos.editar_funcionario`, `repositorio.atualizar_funcionario` |
| Tosador com agendamentos em aberto não é desativado nem muda de função | `servicos.desativar_funcionario`, `repositorio.agendamentos_em_aberto` |
| Só o líder mexe em funcionários | `servicos.exigir_lider` |
| Horário da agenda: 08:00 às 18:00, linhas de 30 min | `petville/config.py` |

## Ideias para depois do MVP

Todas as telas do MVP funcionam e o programa já pode ser entregue como executável. Sugestões para uma próxima versão, seguindo as mesmas camadas (SQL no `repositorio.py`, regra no `servicos.py`, tela em `petville/ui` e um teste para cada regra):

- **Agenda que se atualiza sozinha** (a cada minuto, ou ao voltar para a janela), para dois computadores na recepção ao mesmo tempo. Hoje é preciso trocar de aba ou de dia ([limites conhecidos](docs/08-arquitetura.md#87-limites-conhecidos)).
- **Horário de funcionamento real:** 08:00 às 18:00 ainda é uma dúvida em aberto com a cliente. Basta mudar `ABERTURA` e `FECHAMENTO` no `config.py`.
- **Relatórios** para o líder: atendimentos por tosador e faltas por mês.
- **Instalador** (Inno Setup, por exemplo) com atalho na área de trabalho, no lugar de copiar o `.exe` à mão.

## Licenças

- Código: [MIT](LICENSE).
- Fonte **Nunito**: SIL Open Font License ([OFL.txt](petville/ui/fontes/OFL.txt)).
- Logo da PetVille: recortado do protótipo do Figma; trocar pelo arquivo oficial da marca quando houver.
