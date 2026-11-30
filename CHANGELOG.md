# Changelog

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
