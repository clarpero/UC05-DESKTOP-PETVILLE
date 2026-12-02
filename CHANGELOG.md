# Changelog

## [1.7.2] - 2026-12-02

### Corrigido
- O estilo das telas deixava de valer quando a pasta do projeto tem espaço ou acento (por exemplo,
  "Área de Trabalho"): o caminho do "visto" ia sem aspas no `estilo.qss`, e o Qt ignorava tudo o que
  vinha depois. Era a causa das caixas que pareciam desmarcadas, dos cartões cinza, das etiquetas e
  dos blocos sem cor e do menu sem estilo. O caminho agora vai entre aspas (`tema.caminho_no_qss`).

### Adicionado
- `PetVille --verificar` confere se o Qt entendeu o estilo inteiro (`tema.estilo_entendido`).
- Os avisos do próprio Qt vão para o `petville.log`.
- Testes do estilo com espaço, acento, parênteses e apóstrofo na pasta, e do caso relatado (clicar
  no pet de baixo e Cancelar cancela só ele): 203 no total.
## [1.7.1] - 2026-12-02

### Corrigido
- Cartão "A confirmar hoje" (relatado no Windows): não dava para marcar cada pet, e Confirmar e
  Cancelar agiam em todos. O programa passa a usar o estilo base **Fusion** em todo sistema. (A
  causa principal foi achada depois, na 1.7.2.)
- A linha inteira do pet marca e desmarca (não só a caixa), e a linha marcada fica amarela.
- Botões desligados ficam cinza, em vez de parecerem iguais aos ligados.

### Alterado
- As linhas dos pets começam **desmarcadas**; o cartão mostra quantos pets estão marcados e tem
  "Marcar todos". Assim nenhum pet é confirmado ou cancelado sem a atendente escolher.
- Print `02-agenda.png` com Belinha e Billy marcados.
## [1.7.0] - 2026-12-01

### Adicionado
- Executável: `ferramentas/gerar_executavel.py` gera o `dist/PetVille.exe` com o PyInstaller
  (`--onefile`, `--windowed`, ícone `logo.ico`), e a tarefa **PetVille: gerar o executável** do
  VS Code instala o PyInstaller (`requirements-executavel.txt`) e roda o script. ADR 0011.
- `petville/recursos.py`: a lista do que o programa lê do disco e o executável leva junto.
- `PetVille --verificar`: confere arquivos internos, fontes, ícones `.svg`, logo, tradução e MySQL,
  sem abrir janelas. O script de geração roda essa verificação no fim.
- Testes do executável: 197 no total.

### Alterado
- No executável, o `.env` e o `petville.log` ficam na pasta do `.exe` (`config.pasta_do_programa`).
  Fora dele, o log passa a ficar sempre na pasta do projeto, e não na pasta de onde o programa foi aberto.
- Sem `.env.example` por perto, o `.env` da primeira vez sai de um modelo interno (`instalacao.MODELO_ENV`).
- Comentário do `.env.example`: o programa cria o `.env` sozinho, não é preciso copiar.
## [1.6.0] - 2026-12-01

### Adicionado
- **Editar dados** do cliente e **Editar** de cada pet, na ficha: as janelas de cadastro já
  preenchidas, com as mesmas regras (`servicos.editar_cliente`, `servicos.editar_pet`).
- **Editar funcionário** (só o líder): nome, e-mail, função e **nova senha** opcional, para quem
  esqueceu (`servicos.editar_funcionario`).
- **Troca de líder:** marcar "Líder da recepção" num atendente ativo passa a liderança.
  `repositorio.atualizar_funcionario` tira o líder atual e marca o novo na mesma transação; quem
  passou a liderança volta para o login. Decisão registrada na ADR 0010.
- Print `docs/imagens/telas/10-editar-funcionario.png`; seções no manual.
- Testes das edições e da troca de líder: 191 no total.

### Alterado
- Tosador com agendamentos em aberto (agendado ou confirmado) não pode ser desativado nem mudar de
  função: os horários dele sumiriam da agenda.
- Regras de negócio na janela de funcionário aparecem dentro da janela, em vez de numa caixa de aviso.

### Removido
- O aviso "próxima etapa" (`componentes.aviso_proxima_etapa`): todos os botões funcionam.
## [1.5.0] - 2026-12-01

### Adicionado
- Remarcação (RF04, RF09): janela **Remarcar** (`petville/ui/dialogo_remarcacao.py`), aberta pelo
  "Remarcar" do cartão "A confirmar hoje" (os pets marcados) e pelo menu do bloco da agenda. Um dia
  novo para todos e, para cada pet, o tosador e o horário livre. Depois de remarcar, a agenda vai
  para o dia novo.
- `servicos.remarcar` e `repositorio.remarcar`: tudo numa transação, tudo ou nada. O antigo vira
  `remarcado` (com o motivo no histórico) e o novo aponta para ele em `id_agendamento_origem`.
- `servicos.horarios_para_agendar` aceita os agendamentos a ignorar (os antigos ficam livres) e os
  horários já escolhidos para os outros pets.
- `SeletorDia` em `componentes.py`, usado pelas janelas de agendar e de remarcar.
- Print `docs/imagens/telas/09-remarcar.png` e seção "Remarcar" no manual da recepção.
- Testes da remarcação (serviço, banco e janela): 169 no total.

### Alterado
- O histórico do cliente mostra a hora e o motivo da remarcação ("Remarcado para 02/12 às 09:00
  por ... · motivo: ...").

### Corrigido
- A borda amarela do foco espremia o texto do botão principal ("Remarcar" aparecia cortado).
## [1.4.0] - 2026-12-01

### Adicionado
- Menu no bloco da agenda (clicar no bloco): antes do horário, **Confirmar**, **Remarcar** e
  **Cancelar**; depois que o horário começou, **Concluir atendimento** e **Registrar falta**.
- `servicos.acoes_possiveis`, `servicos.registrar_falta` e `servicos.concluir`. A falta pede
  confirmação e passa a contar em "Mais faltaram" e na ficha do cliente.
- Cancelar um agendamento já confirmado (pelo menu do bloco).
- Testes do menu, da falta e do concluído: 155 no total.

### Alterado
- `servicos.cancelar` recusa cancelar depois que o horário começou e recebe a hora atual.

## [1.3.1] - 2026-12-01

### Corrigido
- "A confirmar hoje": **Confirmar**, **Remarcar** e **Cancelar** agiam em todos os pets do cartão do
  tutor. Agora cada pet tem uma caixa de marcar (já marcada) e os botões valem só para os marcados.
  Sem nenhum marcado, os botões ficam desligados; o cancelamento lista os pets que vão ser cancelados.
- A caixa de marcar ganhou o ícone de "visto" (`icones/marcado.svg`), para não depender só da cor.

### Adicionado
- Testes do cartão e da agenda confirmando dois pets e cancelando o terceiro (138 no total).

## [1.3.0] - 2026-12-01

### Adicionado
- Cadastro de agendamento: janela **Novo agendamento** (`petville/ui/dialogo_agendamento.py`), aberta
  por "+ Novo agendamento" (agenda e ficha do cliente) e por "+ Livre para encaixe" (já com o tosador e
  o horário). Busca o cliente, escolhe pet, serviço, tosador e dia, e mostra só os horários livres.
- `servicos.inicios_livres`, `servicos.horarios_para_agendar` e `servicos.agendar`.
- `repositorio.inserir_agendamento`: trava o tosador e o pet, confere o choque de horário (RN03) e
  grava o agendamento com a primeira linha do histórico, na mesma transação.
- Regra nova: um pet não pode estar em dois atendimentos ao mesmo tempo.
- Print da janela (`docs/imagens/telas/08-novo-agendamento.png`) e seção no manual da recepção.
- Testes do agendamento (regras, banco e janela): 133 no total.

### Alterado
- `SeletorOpcoes` aceita valores numéricos (ids) e ganhou `botoes` e `marcar`.
- A linha da lista de clientes (`LinhaCliente`) foi para `componentes.py`, porque a janela de
  agendamento também usa.

## [1.2.1] - 2026-11-30

### Alterado
- Os scripts que criam o banco foram de `banco_de_dados/` para `petville/sql/`: são parte do programa.
  O banco de dados em si fica só no MySQL de cada computador e nunca vai para o Git.
- O `.gitignore` ignora qualquer cópia do banco (`.sql` exportado, `.db`, `.sqlite`, `.dump`, `.bak`),
  menos os dois scripts do programa.
- README sem links para commits: o repositório recomeçou sem o histórico anterior. O roteiro continua
  descrevendo todas as etapas.
- Decisão 0009 no registro de decisões.

## [1.2.0] - 2026-11-30

### Adicionado
- Primeira execução automática: antes do login, o programa pede a senha do MySQL (janela
  **Conexão com o MySQL**) e cria o banco com os dados de exemplo, sem nenhuma etapa antes do `F5`.
- `petville/instalacao.py` (situações de conexão, gravação do `.env`, criação do banco) e
  `petville/ui/dialogo_conexao.py`.
- Print da janela de conexão (`docs/imagens/telas/07-conexao.png`) e decisão 0008.
- Testes da primeira execução, da janela de conexão e da ferramenta (112 no total).

### Alterado
- A senha só é gravada no `.env` depois que o MySQL aceita. Senha errada não estraga mais o `.env`.
- `ferramentas/criar_banco.py` virou "recriar o banco" e pede a senha de novo quando o MySQL
  recusa (até 3 vezes). A tarefa do VS Code mudou de nome para
  "PetVille: recriar o banco (agenda de exemplo de hoje)".

## [1.1.0] - 2026-11-30

### Alterado
- O projeto não usa mais o XAMPP: roda com o MySQL 8 instalado e o VS Code.
- A conexão vem do arquivo `.env` (modelo no `.env.example`), que fica fora do Git.
- A mensagem de falha de conexão aponta para o `.env` e para a criação do banco.

### Adicionado
- `ferramentas/criar_banco.py`: cria o banco e importa os dados fictícios; na primeira vez, cria o `.env`.
- Pasta `.vscode`: tarefas, execução com `F5`, aba de testes e extensões recomendadas.
- Testes da leitura do `.env`, dos scripts e da ferramenta de criação do banco (97 no total).
- Decisão 0007 no registro de decisões.

### Conferido
- Os 97 testes passam no MySQL 8.0 com senha e com o modo `ONLY_FULL_GROUP_BY`.

## [1.0.0] - 2026-11-27

### Adicionado
- Estudo de caso, requisitos do MVP revisados (RF01 a RF09, RNF01 a RNF03, RN01 a RN06),
  modelagem de dados, avaliação e revisão do protótipo no Figma e registro de decisões.
- Banco MySQL com cliente, pet, serviço, funcionário, agendamento e histórico; visões de
  faltas e de histórico; líder único e atendente garantidos pelo banco.
- Dados fictícios: 8 funcionários (1 líder), 70 clientes, 118 pets e agenda de exemplo com
  datas relativas ao dia da importação.
- Login por e-mail e senha (PBKDF2-SHA256 com sal), com limite de tentativas.
- Agenda do dia com uma coluna por tosador, horários livres para encaixe, faixa do horário
  atual, confirmação agrupada por tutor, cancelamento com motivo e lista de quem mais faltou.
- Busca por tutor, telefone ou pet; ficha do cliente com pets, faltas, CPF mascarado e
  histórico de atendimentos.
- Cadastro de cliente com vários pets numa transação, e de pet para cliente existente.
- Tela de funcionários só para o líder: cadastro, desativação e reativação.
- Tema com os tokens do Figma, fonte Nunito embutida, ícones SVG e componentes do Qt em
  português.
- Tratamento central de falhas com `petville.log`.
- Suíte pytest com 89 testes (unidade e integração com banco de teste separado).
- Ferramenta de prints das telas e gerador de dados fictícios com semente.

### Corrigido
- Reconexão com o MySQL sem o argumento `reconnect`, descontinuado no PyMySQL.
- Acentos trocados ao importar os scripts SQL pelo terminal (`SET NAMES utf8mb4`).
- Botão de horário livre que não ocupava todo o espaço da coluna.
- Ficha do cliente anterior que continuava na tela por um instante ao trocar de cliente.
- Campos espremidos nas janelas de formulário com textos de ajuda.

### Limitações conhecidas
- Cadastro de agendamento, remarcação, registro de falta e edições entram na próxima etapa
  (os botões mostram um aviso).
- A tela não se atualiza sozinha quando outro computador muda a agenda.
- CPFs dos dados fictícios podem coincidir com CPFs reais por acaso.
- O logo foi recortado do protótipo do Figma e deve ser trocado pelo arquivo oficial.
