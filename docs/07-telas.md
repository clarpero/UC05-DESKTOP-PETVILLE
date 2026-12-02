# 7. Telas do programa

Prints do programa funcionando, com os dados fictícios e o relógio parado em 11:20 (ver [06-desktop-pyside6.md](06-desktop-pyside6.md)). Resolução de 1366×768, a mais comum em computadores de recepção.

## Primeira vez: conexão com o MySQL

![Conexão com o MySQL](imagens/telas/07-conexao.png)

- Aparece só na **primeira vez** (sem o arquivo `.env`) ou se a senha guardada parar de funcionar.
- O botão **Conectar** testa a senha no MySQL. Se estiver errada, a mensagem aparece em cima dos botões e a janela continua aberta. A senha só é gravada no `.env` quando o MySQL aceita.
- Em seguida, se o banco `petville` ainda não existe, o programa pergunta se pode criá-lo com os dados de exemplo e mostra o resumo no fim.

## Login

![Login](imagens/telas/01-login.png)

- Entra com **e-mail e senha**. Não existe "Cadastre-se": quem cadastra é o líder da recepção.
- Depois de 5 tentativas erradas a janela fecha.
- Funcionário desativado não entra.

## Agenda (tela inicial)

![Agenda](imagens/telas/02-agenda.png)

- **Uma coluna por tosador ativo** (RF05), com o total de cada um no cabeçalho.
- Linhas de 30 minutos, das 08:00 às 18:00. A faixa do horário atual fica em laranja.
- Cada bloco mostra o pet, o serviço, o tutor e o **status escrito** (RN05). A cor reforça, mas não é a única informação.
- **"+ Livre para encaixe"** onde cabe pelo menos 1 hora, só a partir de agora (RF03).
- **A confirmar hoje:** cartões **agrupados por tutor** (RF09). O Leonardo Vieira tem 3 pets, cada um numa linha de marcar que começa desmarcada. No print, a atendente marcou Belinha e Billy (as linhas amarelas); a Nina fica de fora. A linha inteira marca (não só a caixa), o cartão mostra "2 de 3 pets marcados" e **Marcar todos** marca de uma vez. **Confirmar**, **Remarcar** e **Cancelar** valem só para os pets marcados e ficam cinza sem nenhum marcado.
- **Cancelar** mostra quais pets vão ser cancelados, pede o motivo e grava no histórico (RF08, RN04).
- **Clicar num bloco** abre um menu com as ações daquele momento: antes do horário, confirmar, remarcar e cancelar; depois que o horário começou, **concluir atendimento** e **registrar falta** (RF04). Concluído e falta não mudam mais.
- **Mais faltaram · últimos 90 dias** (RF04).

## Novo agendamento

![Novo agendamento](imagens/telas/08-novo-agendamento.png)

- Abre por **+ Novo agendamento** (na agenda ou na ficha do cliente) ou por **+ Livre para encaixe**. No print, foi aberta pelo encaixe do Renato às 11:30: o tosador e o horário já vieram marcados.
- **Cliente:** a mesma busca da aba Clientes (tutor, telefone ou pet). Com um resultado só, o cliente já fica escolhido.
- **Pet, serviço e tosador** em botões. Os tosadores aparecem pelo primeiro nome; o nome completo fica na dica.
- **Horário livre:** só os horários em que o tosador e o pet estão livres e o serviço termina até as 18:00, de 30 em 30 minutos (RF03, RN03). Mudar o pet, o serviço, o tosador ou o dia atualiza a lista.
- Na hora de gravar, tudo é conferido de novo, porque outro atendente pode ter pegado o horário: se pegou, a mensagem aparece e a lista se atualiza.

## Remarcar

![Remarcar](imagens/telas/09-remarcar.png)

- Abre pelo **Remarcar** do cartão "A confirmar hoje" (os pets marcados do tutor) ou pelo menu do bloco (um agendamento). No print, os três pets do Leonardo vão para amanhã (RF04, RF09).
- **Um dia novo para todos**, com as setas; para cada pet, o **tosador** (já vem o de antes) e o **horário livre**. A linha "Marcado para" lembra o horário de agora.
- Os horários antigos contam como livres. Quando dois pets ficam com o mesmo tosador, o horário escolhido para um some da lista do outro.
- Com muitos pets, a lista rola e a janela continua cabendo em telas de 768 px de altura.
- **Tudo ou nada:** se um horário não der, nenhum muda. O antigo fica no histórico como "Remarcado para 02/12 às 09:00 por ...", com o motivo, e o novo como "Remarcado de 01/12" (RN04, RN06).

## Clientes

![Clientes](imagens/telas/03-clientes.png)

- A busca do cabeçalho procura no **nome do tutor, no telefone e no nome do pet** (RF01). Aqui, a busca "Nina" achou 5 tutores; cada linha mostra o telefone e qual pet bateu, porque vários tutores têm pets com o mesmo nome.
- Ficha do cliente: quantidade de pets, agendamentos de hoje, faltas nos últimos 90 dias, telefone, **CPF mascarado** (só o começo e o fim) e e-mail.
- Cartões dos pets com espécie, porte, raça e idade calculada pela data de nascimento.
- **Histórico de atendimentos** (RN06): cada linha diz quem fez a última mudança ("Cancelado por Fernanda Rocha · motivo: Tutor viajou", "Remarcado de 30/10", "Remarcado para 02/12 às 09:00 por Patrícia Gomes").

## Novo cliente

![Novo cliente](imagens/telas/04-novo-cliente.png)

- Tutor e pets na mesma janela (RF06, RN01). "+ Adicionar outro pet" abre mais um bloco.
- Obrigatórios com `*`: nome, telefone, nome do pet, espécie e porte. CPF, e-mail, raça e nascimento são opcionais (dados antigos incompletos).
- Telefone, CPF e data com máscara. CPF conferido pelos dígitos verificadores.
- Se algo estiver errado, a mensagem aparece em cima dos botões e o cursor vai para o campo, mesmo que seja no segundo pet. Tudo é gravado junto: se um pet falhar, o tutor não fica gravado pela metade.

## Funcionários (só o líder)

![Funcionários](imagens/telas/05-funcionarios.png)

- A aba só aparece para o líder da recepção.
- Filtros por função e por situação, com a quantidade de cada um.
- **Desativar** em vez de excluir: a pessoa perde o acesso e o histórico continua registrado.
- O líder e o próprio usuário não têm o botão Desativar.

## Novo funcionário

![Novo funcionário](imagens/telas/06-novo-funcionario.png)

- Nome, e-mail de acesso (não pode repetir), função e senha inicial (mínimo de 8 caracteres).
- A ajuda abaixo da função explica o que cada uma faz no sistema.
- "Líder da recepção" só fica disponível para atendente e quando ainda não existe líder. Aqui está desligado porque a Fernanda já é a líder.

## Editar funcionário (e passar a liderança)

![Editar funcionário](imagens/telas/10-editar-funcionario.png)

- A mesma janela do cadastro, já preenchida. **Nova senha** é opcional: em branco, mantém a atual; preenchida, redefine a senha de quem esqueceu.
- **Líder da recepção** num atendente ativo passa a liderança. A ajuda diz de quem para quem ("a liderança passa de Fernanda Rocha para Patrícia Gomes"). Quem passou volta para o login, já sem a aba Funcionários.
- No cadastro do próprio líder, a caixa e a função ficam travadas: para deixar de ser líder, é preciso passar a liderança.
- **Editar dados** do cliente e **Editar** de cada pet (na ficha) usam as janelas de cadastro do mesmo jeito, já preenchidas.
