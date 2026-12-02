# Manual da recepção: PetVille

Este manual é para quem trabalha no balcão. Ele explica o uso do programa no dia a dia, sem detalhes de programação.

## 1. Entrar no programa

1. Confira se o **MySQL** está ligado. No Windows, ele roda como serviço e normalmente liga sozinho com o computador; se não ligar, peça ao suporte.
2. Abra o **PetVille** (dois cliques no `PetVille.exe`, ou no atalho que o suporte criou).
3. Digite o seu **e-mail** e a sua **senha** e clique em **Entrar**.

**Primeira vez neste computador** (normalmente feito por quem instala o programa):
- Copie o `PetVille.exe` para uma pasta só dele, por exemplo `C:\PetVille`. Não precisa instalar o Python. Se quiser, crie um atalho na área de trabalho (botão direito no arquivo → **Enviar para** → **Área de trabalho**).
- Aparece a janela **Conexão com o MySQL**: digite a senha do MySQL do computador e clique em **Conectar**. Se a senha estiver errada, a janela avisa e pede de novo.
- Depois o programa pergunta se pode **criar o banco** com os dados de exemplo: clique em **Sim**. No fim, mostra quantos clientes e agendamentos foram criados e abre o login.

Esqueceu a senha? Peça ao **líder da recepção**: ele cria uma senha nova para você. Depois de 5 tentativas erradas o programa fecha.

Na pasta do PetVille aparecem dois arquivos ao lado do `PetVille.exe`: o `.env` (a conexão com o MySQL, com a senha: não apague e não envie para ninguém) e o `petville.log` (o registro de erros, para o suporte). Para atualizar o programa, basta copiar o `PetVille.exe` novo por cima do antigo: a conexão e os dados continuam.

No alto da janela ficam as abas (**Agenda**, **Clientes** e, para o líder, **Funcionários**), a busca, o seu nome e o botão **Sair**. O Sair volta para a tela de login, para outra pessoa entrar.

## 2. Ver a agenda do dia

A aba **Agenda** abre sozinha. Cada coluna é um tosador; cada linha vale 30 minutos.

- Use **<** e **>** para ir para o dia anterior ou o seguinte, e **Hoje** para voltar.
- O horário de agora aparece em **laranja** na coluna das horas.
- Cada bloco mostra o pet, o serviço, o tutor e o status: **Agendado**, **Confirmado**, **Concluído** ou **Faltou**.
- **"+ Livre para encaixe"** mostra onde cabe pelo menos 1 hora de atendimento. Clique nele para agendar naquele horário (veja a seção 3). Clique num **bloco** para concluir, registrar falta, remarcar ou cancelar (seções 5 e 6).

## 3. Agendar um horário

Há três caminhos para abrir a janela **Novo agendamento**:
- **+ Novo agendamento**, no alto da agenda;
- **+ Livre para encaixe**, na agenda: a janela já vem com o tosador e o horário daquele espaço;
- **+ Novo agendamento**, na ficha do cliente (aba **Clientes**): a janela já vem com o cliente.

Na janela:
1. **Cliente:** digite parte do nome, do telefone ou do nome do pet e clique no cliente da lista.
2. **Pet:** clique no pet. Cada agendamento é de um pet só; para dois pets, faça dois agendamentos.
3. **Serviço:** Banho, Tosa ou Banho + tosa (a duração aparece embaixo).
4. **Tosador** e **Dia:** use **<** e **>** para trocar o dia.
5. **Horário livre:** só aparecem os horários em que o tosador e o pet estão livres e o serviço termina até as 18:00. Clique em um.
6. Se precisar, escreva uma **observação** (por exemplo, "tem medo do secador") e clique em **Agendar**.

O agendamento novo aparece na agenda e em **A confirmar hoje** (ou no dia dele), com o seu nome no histórico do cliente.

## 4. Confirmar os horários do dia

À direita fica **A confirmar hoje**: os agendamentos que ainda não foram confirmados, **um cartão por tutor**.

1. Ligue para o telefone do cartão.
2. Quando o tutor tem mais de um pet no dia, cada pet tem uma linha com uma **caixa de marcar**. Elas começam **desmarcadas**. Clique na linha do pet (na caixa ou no texto) para marcar; a linha marcada fica amarela, e o cartão mostra quantos pets estão marcados. **Marcar todos** marca os pets de uma vez.
3. Se o tutor confirmar, marque os pets dele e clique em **Confirmar**: só os pets marcados são confirmados.
4. Se o tutor desistir, marque só os pets que vão ser cancelados, clique em **Cancelar** e escreva o motivo (por exemplo, "Tutor viajou"). A janela mostra quais pets vão ser cancelados.
5. Se o tutor pedir outro horário, marque os pets que vão mudar e clique em **Remarcar** (veja a seção 6).

Sem nenhum pet marcado, os três botões ficam cinza e não fazem nada. Com um pet só no cartão, não há caixa: os botões valem para ele.

Exemplo: o tutor confirma a Belinha e o Billy, mas a Nina está doente. Marque a Belinha e o Billy e clique em **Confirmar**. A Nina continua no cartão; depois, clique em **Cancelar** para ela, com o motivo "Pet doente".

O agendamento nunca é apagado. O cancelamento fica no histórico do cliente, com o seu nome e o motivo.

Abaixo dos cartões, **Mais faltaram** mostra os clientes com mais faltas nos últimos 90 dias. Vale confirmar esses com mais atenção.

## 5. Durante o dia: concluir, registrar falta e cancelar

Clique no **bloco** do agendamento na agenda. Abre um menu só com o que dá para fazer naquele momento:

- **Antes do horário:** **Confirmar** (se ainda não foi), **Remarcar** e **Cancelar** (pede o motivo). Use o **Cancelar** daqui para um agendamento que já tinha sido confirmado.
- **Depois que o horário começou:**
  - o pet foi atendido: **Concluir atendimento**;
  - o tutor não trouxe o pet: **Registrar falta** (o programa pergunta antes, porque a falta conta no histórico do cliente e em **Mais faltaram**).
- **Concluído ou falta:** não muda mais.

Registre as faltas no mesmo dia: é assim que a lista de quem mais falta fica confiável.

## 6. Remarcar

Abre pelo **Remarcar** do cartão (os pets marcados do tutor) ou pelo menu do **bloco** (um agendamento só), sempre antes do horário.

1. **Novo dia:** use as setas. Vale para todos os pets da janela.
2. Para cada pet, escolha o **tosador** (já vem o de antes) e clique no **horário**. Só aparecem horários livres. O horário antigo também aparece, porque ele vai ficar livre.
3. Se dois pets ficarem com o mesmo tosador, o horário escolhido para um some da lista do outro.
4. Se quiser, escreva o **motivo** (por exemplo, "Pedido do tutor") e clique em **Remarcar**.

Tudo é gravado junto: se um dos horários não der, nenhum pet muda, e a janela avisa qual foi o problema. Depois de remarcar, a agenda mostra o dia novo. O horário antigo fica no histórico do cliente como **Remarcado**, com o seu nome e o motivo.

## 7. Achar um cliente

Digite na **busca** do alto da janela: parte do **nome do tutor**, do **telefone** ou do **nome do pet**. Não precisa apertar Enter: o resultado aparece na aba **Clientes**.

Clique no cliente da lista para ver a ficha:
- telefone, CPF (só o começo e o fim aparecem) e e-mail;
- os pets, com espécie, porte, raça e idade;
- quantas faltas teve nos últimos 90 dias;
- o **histórico de atendimentos**: o que foi feito, quando e por quem.

Para voltar à lista completa, clique em **Limpar busca**.

**Corrigir um cadastro:** na ficha, **Editar dados** muda o nome, o telefone, o CPF e o e-mail do tutor. Cada pet tem o seu **Editar** (nome, espécie, porte, raça e nascimento). O pet continua com o mesmo tutor.

## 8. Cadastrar um cliente novo

1. Na aba **Clientes**, clique em **+ Novo cliente**.
2. Preencha **nome completo** e **telefone** (obrigatórios). CPF e e-mail são opcionais.
3. Em **Pet 1**, preencha o **nome**, escolha a **espécie** (Cão ou Gato) e o **porte**. Raça e nascimento são opcionais.
4. Tem mais de um pet? Clique em **+ Adicionar outro pet**.
5. Clique em **Salvar cliente**.

Para adicionar um pet a um cliente que já existe, abra a ficha e clique em **+ Adicionar pet**.

## 9. Funcionários (só o líder da recepção)

A aba **Funcionários** só aparece para o líder.

- **+ Novo funcionário:** nome, e-mail de acesso, função e uma senha inicial (mínimo de 8 caracteres). Entregue a senha pessoalmente.
- **Editar:** muda nome, e-mail e função. **Quem esqueceu a senha:** escreva uma senha nova em **Nova senha** e entregue pessoalmente. Em branco, a senha continua a mesma.
- **Desativar:** a pessoa perde o acesso, mas tudo o que ela fez continua no histórico. Ninguém é excluído. Um tosador com horários marcados só sai depois que esses horários forem remarcados para outro tosador, concluídos ou marcados como falta.
- **Reativar:** devolve o acesso.
- Só pode haver **um líder**, e ele precisa ser atendente. O líder e você mesmo não podem ser desativados.

**Passar a liderança** (por exemplo, nas férias do líder):
1. Clique em **Editar** no cadastro do atendente que vai ser o novo líder.
2. Marque **Líder da recepção**. A janela mostra de quem para quem a liderança passa.
3. Clique em **Salvar alterações**. Você continua como atendente e volta para a tela de entrada; a aba Funcionários passa a aparecer só para o novo líder.

## 10. O que fazer em cada mensagem

| Mensagem | O que fazer |
|---|---|
| E-mail ou senha incorretos. | Confira o e-mail e a senha (letras maiúsculas contam na senha). |
| Seu acesso está desativado. Fale com o líder da recepção. | Peça ao líder para reativar o seu acesso. |
| Preencha o campo ... | Preencha o campo indicado. O cursor já está nele. |
| Telefone inválido: use DDD e número | Digite o DDD e o número, como (86) 91234-5678. |
| CPF inválido. Confira os números ou deixe em branco | Confira o documento. Se o cliente não quiser informar, deixe em branco. |
| Já existe um cliente com este CPF. | O cliente já está cadastrado. Procure pelo nome ou telefone na busca. |
| Informe o motivo do cancelamento. | Escreva por que o horário foi cancelado. |
| Nenhum agendamento foi cancelado ... | O horário já foi atendido, cancelado ou remarcado. Nada a fazer. |
| (tosador) já atende (pet) das ... às ... | Outra pessoa agendou esse horário enquanto a janela estava aberta. A lista de horários já foi atualizada: escolha outro. |
| (pet) já tem (serviço) com (tosador) das ... às ... | O pet já está em outro atendimento nesse horário. Escolha outro horário. |
| Esse horário já passou. | Escolha um horário mais tarde ou outro dia. |
| O horário de (pet) já começou: em vez de cancelar, conclua o atendimento ou registre a falta. | Depois do horário, não se cancela: use **Concluir atendimento** ou **Registrar falta** no bloco da agenda. |
| (pet) está marcado para as ...: a falta só pode ser registrada depois desse horário. | Espere o horário do atendimento. Se o tutor avisou que não vem, use **Cancelar**. |
| Nenhum horário livre para (tosador) neste dia. | Tente outro tosador, outro dia ou um serviço mais curto. |
| Escolha o horário novo de (pet). | Na janela **Remarcar**, falta clicar no horário desse pet. |
| Os horários novos de (pet) e (pet) se cruzam. | Os dois ficaram com o mesmo tosador (ou é o mesmo pet) em horários que se encostam. Escolha outro horário para um deles. |
| Um dos agendamentos já foi atendido, cancelado ou remarcado. Nada foi alterado. | Outra pessoa mexeu nesse agendamento enquanto a janela estava aberta. Feche a janela e confira a agenda. |
| (tosador) tem ... agendamentos em aberto ... | Remarque os horários desse tosador para outro, conclua os atendimentos ou registre as faltas. Depois, tente de novo. |
| A nova senha precisa ter pelo menos 8 caracteres. | Escreva uma senha maior, ou deixe o campo em branco para manter a senha atual. |
| Só pode haver um líder, e ele precisa ser um atendente ativo. | O novo líder precisa ser atendente e estar ativo. Reative o cadastro ou escolha outro atendente. |
| O MySQL não respondeu em localhost:3306. | O MySQL está desligado. Ligue o serviço do MySQL (ou peça ao suporte) e abra o programa de novo. |
| Usuário ou senha incorretos. (janela Conexão com o MySQL) | A senha do **MySQL** foi digitada errada. Digite de novo. Não é a sua senha de entrada no PetVille. |
| O MySQL recusou o usuário ou a senha guardados. | A senha do MySQL mudou. Digite a nova na janela que abriu. |
| O banco 'petville' ainda não existe no MySQL. Criar agora? | É a primeira vez neste computador. Clique em **Sim** para criar o banco. |
| Aconteceu um erro inesperado. | Anote o que estava fazendo e avise o suporte. O detalhe técnico foi salvo em `petville.log`. |
