# 1. Estudo de caso: PetVille

**Autores:** Claudio Rodrigues e Paulo Victor
**Curso:** Técnico em Análise e Desenvolvimento de Software, Senac PI
**Escolha do projeto:** entre uma escola e um pet shop, a dupla escolheu o pet shop, pela facilidade do domínio.

Este é o material de partida, recebido em três sprints. A versão original fica no Google Docs do projeto ("DocPetVille"); aqui está a cópia usada para extrair os requisitos.

---

## E-mail 01: o problema

**De:** Mariana Lima, proprietária da PetVille
**Assunto:** Precisamos organizar os agendamentos do banho e tosa

> A PetVille é um petshop de bairro que cresceu rápido nos últimos meses. O principal problema é que muitos clientes esquecem o horário do banho e tosa, causando buracos na agenda, atrasos e perda de faturamento. Hoje os agendamentos ficam em um caderno na recepção e também em mensagens de WhatsApp. Uma funcionária tenta confirmar os horários manualmente, mas nem sempre consegue. A dona quer algo simples para organizar agenda, clientes, pets e confirmações. Ela comentou que gostaria de integração automática com WhatsApp no futuro, mas o orçamento atual não permite começar por algo muito complexo.

## Sprint 02: a rotina da recepção

**Assunto:** Mais detalhes sobre a rotina da recepção

> Bom dia, equipe. Lembrei de alguns pontos importantes. Temos três atendentes, mas apenas uma pessoa costuma ficar responsável pela agenda. Aos sábados, a demanda dobra e é quando mais ocorrem faltas e encaixes. Muitos clientes têm mais de um pet, então às vezes um único cliente ocupa dois ou três horários. Hoje não temos uma lista confiável de quem faltou mais vezes. Também preciso que a solução seja simples, porque não posso parar a recepção por muitos dias para treinamento. Antes de pensar em sistema, preciso que entendam esse fluxo.

## Sprint 03: a primeira versão

**Assunto:** Definição da primeira versão da agenda da PetVille

> Bom dia, equipe da Nexus. O levantamento das Sprints anteriores ajudou a esclarecer melhor nossa rotina. Agora preciso que vocês transformem tudo isso em uma direção de produto. Ainda não quero telas bonitas nem uma lista enorme de funcionalidades. Quero entender qual primeira versão faz sentido para resolver o problema de agenda e confirmação de horários. Também tivemos uma revisão financeira e o orçamento da primeira etapa foi reduzido em aproximadamente 40%. Por isso, precisamos começar menor, com foco no que realmente gera valor. Em anexo deixei a transcrição de uma reunião com a equipe. Usem esse material para extrair requisitos funcionais, requisitos não funcionais, restrições e possíveis regras de negócio. Quero ver uma proposta objetiva de MVP para controle de agendamentos, tutores, pets e confirmações.

## Transcrição da reunião (Dossiê Sprint 03)

| Quem | Fala |
|---|---|
| Mariana | O ponto principal é que a agenda precisa parar de depender só do caderno. Quando o cliente liga, a recepção precisa encontrar rapidamente o tutor e os pets dele. |
| Fernanda | Tem tutor com três ou quatro animais, e hoje a gente anota tudo junto. Quando muda um horário, às vezes esquecemos de remarcar todos. |
| João | Aos sábados precisamos ver a agenda por horário, porque o banho e a tosa disputam a mesma equipe. |
| Mariana | Eu preciso saber quem confirmou, quem faltou e quem pediu remarcação. Não quero que qualquer pessoa apague um agendamento sem registro. |
| Fernanda | O sistema precisa ser fácil, porque no balcão não dá tempo de ficar procurando muitas telas. |
| João | Seria bom pesquisar pelo nome do tutor, telefone ou nome do pet. |
| Mariana | WhatsApp automático pode ficar depois. Agora eu quero controlar agenda, cliente, pet, confirmação e histórico de faltas. Também preciso que funcione bem no computador da recepção, que não é novo. |

## Informações de apoio

- **Problema aparente:** faltas e confusão na agenda de banho e tosa geram perda de faturamento.
- **Objetivo inicial informado:** planejar um sistema web simples para agenda, clientes, pets e confirmação de horários. (Mais tarde a disciplina pediu desktop; ver [06-desktop-pyside6.md](06-desktop-pyside6.md).)

| Restrições | Prioridades | Riscos iniciais |
|---|---|---|
| Não desenvolver aplicativo mobile no MVP | Agenda de banho e tosa | Cliente pedir automações avançadas sem orçamento |
| Integração automática com WhatsApp fica para evolução | Cadastro de cliente e pet | Recepção continuar usando caderno |
| Equipe da recepção tem pouco tempo para treinamento | Confirmação de horário | Dados antigos incompletos |

---

## Leitura como analista: de cada fala, o que virou requisito

| Fonte | O que diz | Virou |
|---|---|---|
| Mariana | Encontrar rápido o tutor e os pets quando o cliente liga | RF01 (busca) e RF06 (cadastro do tutor com pets) |
| Fernanda | Tutor com 3 ou 4 animais; esquecem de remarcar todos | RN02 (um pet por agendamento) e RF09 (agendamentos do mesmo tutor juntos) |
| João | Agenda por horário; banho e tosa disputam a mesma equipe | RF03 (agenda do dia por horário), RF05 e RN03 (sem choque de horário por profissional) |
| Mariana | Saber quem confirmou, faltou e pediu remarcação | RF04 e RN05 (status do agendamento) |
| Mariana | Ninguém apaga agendamento sem registro | RF08 e RN04 (cancelar com motivo, nunca excluir) |
| Fernanda | Fácil, sem muitas telas | RNF02 |
| João | Pesquisar por tutor, telefone ou pet | RF01 |
| Mariana | Computador da recepção não é novo | RNF01 |
| E-mail 02 | Uma pessoa cuida da agenda | Papel de **líder da recepção** (único) no cadastro de funcionários |
| E-mail 02 | Sem lista confiável de quem faltou | RF04: lista de quem mais faltou |
| Risco | Dados antigos incompletos | CPF, e-mail, raça e nascimento opcionais (RF02, RF06) |
| Sprint 03 | Orçamento 40% menor | Escopo mínimo: sem WhatsApp, sem pagamento, sem escala de turnos |

O resultado dessa leitura está em [02-requisitos-mvp.md](02-requisitos-mvp.md).
