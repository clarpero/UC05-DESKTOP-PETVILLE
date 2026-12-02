# Guia dos arquivos

O que é cada arquivo do projeto, em poucas palavras. Para saber **como** o projeto foi construído, veja o [README](README.md); para os detalhes técnicos das camadas, veja [docs/08-arquitetura.md](docs/08-arquitetura.md).

---

## Tipos de arquivo

| Extensão | O que é |
|---|---|
| `.py` | Código em Python. É o programa em si |
| `.sql` | Comandos para o banco de dados MySQL (criar tabelas, inserir dados) |
| `.md` | Texto em Markdown: o GitHub e o VS Code mostram com títulos, listas e tabelas |
| `.json` | Configuração em formato de chaves e valores (usado pelo VS Code) |
| `.qss` | Folha de estilo do Qt, parecida com CSS: cores, bordas e tamanhos das telas |
| `.svg` | Imagem desenhada por linhas (ícones). Fica nítida em qualquer tamanho |
| `.png` | Imagem comum (logo e prints das telas) |
| `.ico` | Ícone do Windows (o desenho do `PetVille.exe` no Explorador de Arquivos) |
| `.ttf` | Arquivo de fonte (tipo de letra) |
| `.toml`, `.ini` | Arquivos de configuração de ferramentas do Python |
| `.txt` | Texto simples |

---

## Raiz do projeto

| Arquivo | O que é |
|---|---|
| `main.py` | **Ponto de entrada:** é o arquivo que abre o programa. Liga o log de erros, a tradução dos botões do Qt e o tema; na primeira vez, pede a senha do MySQL e cria o banco; depois abre a tela de login e a janela principal. Com `--verificar`, só confere se acha os próprios arquivos, se o Qt entende o estilo e se o MySQL responde, e sai (usado para testar o executável). Os avisos do Qt vão para o `petville.log` |
| `README.md` | A "capa" do projeto no GitHub: como rodar e o roteiro de construção, etapa por etapa |
| `ARQUIVOS.md` | Este guia: o que é cada arquivo |
| `MANUAL.md` | Manual para quem usa o programa no balcão da recepção, sem detalhes de programação |
| `CHANGELOG.md` | Lista do que mudou em cada versão do projeto (1.0.0, 1.1.0...) |
| `LICENSE` | A licença do código (MIT): diz o que outras pessoas podem fazer com ele |
| `.gitignore` | Lista de arquivos e pastas que o Git deve **ignorar** ao fazer um commit, como a `.venv`, o `.env` com a senha, o `petville.log`, os arquivos `__pycache__` e qualquer cópia do banco de dados (`.sql` exportado, `.db`, `.sqlite`) |
| `.env.example` | **Modelo** da conexão com o MySQL (endereço, porta, usuário, senha e nome do banco). Na primeira vez, o programa copia este modelo para o `.env`, que é o arquivo de verdade, e coloca a sua senha nele (no executável, que não tem este arquivo ao lado, o modelo vem de dentro do programa) |
| `requirements.txt` | Lista das bibliotecas que o projeto usa, com as versões: PySide6 (telas), PyMySQL (banco) e pytest (testes). O `pip install -r requirements.txt` instala todas |
| `requirements-executavel.txt` | As mesmas bibliotecas e mais o **PyInstaller**, que só é preciso para gerar o executável |
| `pyproject.toml` | Identidade do projeto (nome, versão, Python mínimo) e a configuração do **Ruff**, que confere o estilo do código |
| `pytest.ini` | Configuração dos testes: onde eles estão e o marcador `integracao` para os testes que usam o MySQL |

---

## `.vscode/` — configuração do VS Code

O VS Code lê esta pasta quando você abre o projeto.

| Arquivo | O que é |
|---|---|
| `extensions.json` | Extensões que o VS Code **sugere instalar** ao abrir o projeto: Python, Python Debugger, Ruff e Database Client |
| `tasks.json` | **Tarefas** prontas (`Ctrl+Shift+P` → Tasks: Run Task): instalar as bibliotecas, abrir o programa, rodar os testes, recriar o banco com a agenda de hoje, gerar os prints e gerar o executável. São atalhos: nenhuma é obrigatória |
| `launch.json` | Configurações do **F5**: abrir o programa, recriar o banco ou gerar os prints, com o depurador ligado |
| `settings.json` | Ajustes do VS Code só para este projeto: arquivos em UTF-8, ativa a `.venv` no terminal, liga a aba de testes com o pytest e esconde as pastas de cache |

---

## `petville/` — o programa

Esta pasta é um **pacote** Python: um conjunto de arquivos que o `main.py` importa. Cada arquivo tem uma responsabilidade só.

| Arquivo | O que é |
|---|---|
| `__init__.py` | Marca a pasta como pacote Python e guarda o número da versão do programa |
| `config.py` | **Configurações:** lê o `.env` (endereço e senha do MySQL) e define o horário da agenda (08:00 às 18:00, linhas de 30 minutos). Sabe se está rodando pelo executável: aí o `.env` e o log ficam na pasta do `.exe` |
| `db.py` | **Conexão com o MySQL:** abre a conexão, faz consultas, agrupa comandos numa transação (grava tudo ou nada) e executa os scripts `.sql` |
| `instalacao.py` | **Primeira execução:** descobre o que falta para o programa abrir (senha do MySQL errada, banco que não existe, MySQL desligado), grava o `.env` e cria o banco com os scripts. Não tem nada de tela |
| `recursos.py` | **Arquivos que o programa lê do disco** (scripts `.sql`, estilo, ícones, fontes e logo) e a lista do que o executável precisa levar junto |
| `repositorio.py` | **Todo o SQL do programa.** É o único arquivo que conversa com as tabelas: buscar clientes, montar a agenda, gravar um cadastro ou um agendamento (conferindo o choque de horário), mudar um status |
| `servicos.py` | **Regras de negócio** do MVP: quem pode entrar, horários livres, agendar (pet, serviço, tosador ativo, horário dentro do expediente), confirmações por tutor, cancelar só com motivo e antes do horário, falta e concluído só depois do horário, só o líder cadastra funcionários. A tela chama este arquivo, nunca o SQL direto |
| `validacao.py` | **Confere o que foi digitado:** campos obrigatórios, telefone com DDD, CPF pelos dígitos verificadores, e-mail e data de nascimento |
| `formatacao.py` | **Como os dados aparecem na tela:** telefone com parênteses e traço, CPF mascarado, datas, idade calculada e os nomes dos status |
| `seguranca.py` | **Proteção das senhas:** transforma a senha num resumo (hash) com sal. A senha de verdade nunca é guardada |
| `erros.py` | Os **tipos de erro** do programa: erro de validação (diz qual campo), erro de regra e erro de acesso |

### `petville/sql/` — scripts que criam o banco

| Arquivo | O que é |
|---|---|
| `esquema.sql` | **Cria o banco** `petville` do zero: as 6 tabelas (cliente, pet, serviço, funcionário, agendamento e histórico), as regras do banco (chaves, líder único), as 2 visões e os 3 serviços (Banho, Tosa, Banho + tosa). No fim, tem consultas de exemplo comentadas. **Atenção:** apaga o banco antes de criar |
| `dados_ficticios.sql` | **Dados de exemplo** para testar e apresentar: 8 funcionários, 70 clientes, 118 pets e uma agenda com datas relativas ao dia de hoje. Precisa rodar **depois** do `esquema.sql` |

Eles **não são o banco**: o banco fica no MySQL do computador e nunca vai para o Git. O programa roda os dois sozinho na primeira vez, quando o banco ainda não existe. Para rodar de novo (recriar o banco), use a tarefa **PetVille: recriar o banco (agenda de exemplo de hoje)** ou o `ferramentas/criar_banco.py`.

### `petville/ui/` — as telas

| Arquivo | O que é |
|---|---|
| `__init__.py` | Marca a pasta como pacote e guarda os caminhos do estilo, dos ícones, das fontes e do logo |
| `tema.py` | **Cores do programa** (as mesmas do protótipo do Figma) e as cores de cada status. Também carrega as fontes, aplica o estilo e confere se o Qt entendeu o estilo inteiro |
| `estilo.qss` | **Visual das telas:** botões, campos, abas, tabelas, etiquetas, menus e blocos da agenda. Usa marcadores como `$marrom_700`, que o `tema.py` troca pelas cores |
| `componentes.py` | **Peças reaproveitadas** em várias telas: campo com rótulo, campo de senha com o olho, botões de escolha (Cão/Gato), o dia com as setas (`SeletorDia`), etiquetas, avatar, a linha da lista de clientes e a janela de formulário padrão |
| `dialogo_conexao.py` | **Janela "Conexão com o MySQL"**, que aparece na primeira vez (ou se a senha guardada parar de funcionar). Só grava a senha quando o MySQL aceita |
| `login.py` | **Tela de login** (e-mail e senha, até 5 tentativas) |
| `janela_principal.py` | **Janela principal:** cabeçalho com o logo, as abas, a busca e o usuário, e a área onde cada página aparece |
| `pagina_agenda.py` | **Aba Agenda:** uma coluna por tosador, horários livres, "A confirmar hoje" (um cartão por tutor, com uma linha de marcar por pet, que começa desmarcada: Confirmar, Remarcar e Cancelar valem só para os marcados) e "Mais faltaram". Os botões "+ Novo agendamento" e "+ Livre para encaixe" abrem a janela de agendamento. Clicar num bloco abre o menu com concluir, registrar falta, confirmar, remarcar e cancelar. O "Remarcar" (do cartão e do menu) abre a janela de remarcação |
| `dialogo_agendamento.py` | **Janela "Novo agendamento":** busca o cliente, escolhe pet, serviço, tosador e dia, e mostra só os horários livres. Abre vazia, com o cliente (pela ficha) ou com o tosador e o horário (pelo encaixe) |
| `dialogo_remarcacao.py` | **Janela "Remarcar":** um dia novo e, para cada pet marcado, o tosador e o horário. Os horários antigos contam como livres, e o horário escolhido para um pet some da lista do outro. Grava tudo junto ou nada |
| `pagina_clientes.py` | **Aba Clientes:** lista com o resultado da busca e a ficha do cliente (pets, faltas e histórico). O "+ Novo agendamento" da ficha abre a janela já com o cliente; "Editar dados" e o "Editar" de cada pet abrem as janelas de edição |
| `dialogo_cliente.py` | **Janelas "Novo cliente"** (tutor com um ou mais pets) e **"Novo pet"**. As mesmas janelas, já preenchidas, servem para **editar** o cliente e o pet |
| `pagina_funcionarios.py` | **Aba Funcionários** (só o líder vê): lista com filtros, Editar, Desativar e Reativar. Avisa a janela principal quando a liderança passa para outra pessoa |
| `dialogo_funcionario.py` | **Janelas "Novo funcionário" e "Editar funcionário"**: na edição, a senha em branco mantém a atual, e marcar "Líder da recepção" num atendente passa a liderança |

| Pasta | O que tem |
|---|---|
| `fontes/` | A fonte **Nunito** em 4 pesos (`.ttf`) e a licença dela (`OFL.txt`). Vai junto com o programa para não depender da fonte instalada no computador |
| `icones/` | Ícones `.svg`: busca, olho aberto e fechado (senha), telefone, as setas da agenda e o "visto" da caixa de marcar |
| `imagens/` | O logo da PetVille (`logo.png`), recortado do protótipo do Figma, e o mesmo logo como ícone do Windows (`logo.ico`), usado no executável |

---

## `ferramentas/` — programas de apoio

Não fazem parte do programa da recepção; ajudam no desenvolvimento.

| Arquivo | O que é |
|---|---|
| `criar_banco.py` | **Recria o banco** pelo terminal, rodando o `esquema.sql` e o `dados_ficticios.sql`: serve para deixar a agenda de exemplo no dia de hoje. Não é preciso na primeira vez (o programa cria sozinho). Se o MySQL recusar a senha, pede de novo; sempre pergunta antes de apagar |
| `gerar_executavel.py` | **Gera o executável** (`dist/PetVille.exe`) com o PyInstaller: um arquivo só, sem a janela do terminal, com o ícone e os arquivos internos. No fim, roda o `PetVille --verificar` |
| `capturar_telas.py` | **Gera os prints** das telas em `docs/imagens/telas`, sem abrir janela e com o relógio parado às 11:20. Recrie o banco antes (`criar_banco.py --sim`), para a agenda estar como nos dados de exemplo |
| `gerar_dados_ficticios.py` | **Gera os clientes e pets fictícios** (sempre os mesmos, por causa da semente fixa). Foi usado para montar o `dados_ficticios.sql` |

---

## `tests/` — testes automáticos

Rodam com o `pytest` (aba Testes do VS Code). Cada arquivo testa uma parte do programa.

| Arquivo | O que testa |
|---|---|
| `conftest.py` | Não é um teste: é a **preparação** usada pelos outros. Cria o banco separado `petville_teste` do zero antes de cada teste de integração, um `.env` temporário (para nunca mexer no seu) e o Qt sem janela para os testes de tela |
| `test_validacao.py` | Campos digitados: telefone, CPF, e-mail, datas, cliente, pet e funcionário |
| `test_formatacao.py` | Telefone, CPF mascarado, iniciais, horas e idade |
| `test_seguranca.py` | Senhas: o resumo confere com a senha certa e nunca guarda a senha |
| `test_servicos.py` | Regras sem banco: horários livres na agenda e para agendar (de 30 em 30 min, sem cruzar outro atendimento), agrupar por tutor, texto do histórico, quem pode ser desativado e quais ações cada bloco da agenda mostra |
| `test_tema.py` | O estilo não tem marcador sobrando, os ícones existem (inclusive o "visto"), o contraste das cores é suficiente para leitura, o estilo base é o Fusion em todo sistema e o estilo funciona com espaço e acento na pasta do projeto |
| `test_config.py` | Leitura do `.env` e dos scripts `.sql` |
| `test_ferramentas.py` | A ferramenta de recriar o banco: pede a senha de novo quando erra, desiste depois de 3 tentativas, não apaga nada se você cancelar e cria o banco completo |
| `test_executavel.py` | **Executável:** o `.env` e o log ficam ao lado do `.exe`, tudo o que o programa lê está na lista do PyInstaller, as opções do PyInstaller, o `.env` criado sem o `.env.example` e o `--verificar` |
| `test_instalacao.py` | A primeira execução: cada erro do MySQL vira a situação certa (senha, banco, servidor), o `.env` é gravado sem perder as outras linhas, e banco inexistente ou vazio é reconhecido |
| `test_primeira_vez.py` | A janela de conexão (senha errada não fecha nem grava; MySQL desligado avisa) e o programa criando o banco sozinho |
| `test_integracao.py` | **Regras no banco de verdade:** login, confirmar e cancelar com histórico, busca, cadastro de cliente, CPF repetido, líder único, desativar funcionário (tosador com agendamentos em aberto não sai) e o **agendamento** (horário livre aceito, choque do tosador e do pet recusado, cancelamento liberando a vaga, campos inválidos), e falta, concluído e cancelamento no horário certo |
| `test_tela_agenda.py` | O menu do bloco da agenda: ações antes e depois do horário, falta (com a pergunta antes), concluir, cancelar um confirmado e remarcar (a agenda vai para o dia novo) |
| `test_tela_confirmacao.py` | O cartão "A confirmar hoje": começa sem pets marcados, clique na linha e na caixa (com o mouse de verdade), "Marcar todos", envia só os pets marcados, desliga os botões sem nenhum marcado, e na agenda confirma dois pets e cancela o terceiro sem mexer nos outros; clicar no pet de baixo e Cancelar cancela só ele |
| `test_tela_agendamento.py` | A janela "Novo agendamento": encaixe já com o tosador e o horário, agendamento completo pela janela, aviso sem cliente e sem horário livre |
| `test_edicoes.py` | **Edições e troca de líder:** cliente (CPF de outro, telefone inválido), pet (tutor mantido), senha mantida e redefinida, e-mail repetido, só o líder edita, passar a liderança (e um erro no meio que desfaz tudo), quem não pode ser líder, e as janelas já preenchidas |
| `test_remarcacao.py` | **Remarcação** no banco e na janela: os três pets de um tutor para amanhã (antigo como remarcado, novo apontando para ele), horário antigo livre, troca de tosadores, horários novos que se cruzam, choque com outro atendimento sem mudar nenhum, horário que já começou ou já passou, e a janela tirando o horário escolhido para o outro pet |

---

## `docs/` — documentação do processo

| Arquivo | O que é |
|---|---|
| `README.md` | Índice da documentação |
| `01-estudo-de-caso.md` | Os e-mails da cliente, a transcrição da reunião e o que cada fala virou |
| `02-requisitos-mvp.md` | Requisitos funcionais (RF), não funcionais (RNF), regras de negócio (RN), restrições e dúvidas |
| `03-modelagem-de-dados.md` | Diagrama do banco, tabelas, relacionamentos e como o modelo evoluiu |
| `04-dados-ficticios.md` | Quem são os funcionários e clientes de exemplo e a história da agenda |
| `05-prototipo-figma.md` | Avaliação das telas originais do Figma e as telas revisadas |
| `06-desktop-pyside6.md` | Por que desktop com PySide6 e como cada parte do Figma virou um componente do Qt |
| `07-telas.md` | Prints do programa funcionando, tela por tela |
| `08-arquitetura.md` | As camadas do programa e as boas práticas usadas |
| `decisoes/` | **Registro de decisões:** um arquivo por decisão importante (contexto, decisão e consequências), de 0001 a 0011, com um índice no `README.md` da pasta |
| `imagens/figma/` | Imagens do protótipo no Figma |
| `imagens/telas/` | Prints do programa, gerados pelo `capturar_telas.py` |

---

## Arquivos que aparecem no seu computador, mas não vão para o Git

Estão no `.gitignore`. São criados ao usar o projeto e cada computador tem os seus.

| Arquivo ou pasta | O que é |
|---|---|
| `.venv/` | **Ambiente virtual:** o Python e as bibliotecas só deste projeto. É recriado com o `requirements.txt` |
| `.env` | **Sua conexão com o MySQL, com a senha.** O programa cria na primeira vez. Não vai para o GitHub para a senha não ficar pública |
| `petville.log` | Registro técnico dos erros inesperados do programa, para ajudar a descobrir o problema. No executável, fica ao lado do `PetVille.exe` |
| `build/`, `dist/` | Criadas ao gerar o executável: `build/` é o rascunho do PyInstaller e `dist/` tem o `PetVille.exe` pronto |
| `__pycache__/` | Versões já traduzidas dos `.py`, que o Python cria para abrir mais rápido |
| `.pytest_cache/`, `.ruff_cache/` | Memória do pytest e do Ruff entre uma execução e outra |
| **O banco de dados** | Fica dentro do **MySQL** deste computador (não na pasta do projeto). Cada computador cria o seu no primeiro `F5` |
| Cópias do banco (`.sql`, `.db`, `.sqlite`, `.dump`, `.bak`) | Se você exportar o banco para a pasta do projeto, o Git ignora. Só os dois scripts de `petville/sql/` vão para o Git |
