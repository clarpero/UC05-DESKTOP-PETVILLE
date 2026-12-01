# 2. Requisitos do MVP

O MVP (produto mínimo viável) é a menor versão que já resolve o problema principal da PetVille: **agenda de banho e tosa com confirmação de horário e controle de faltas**. Tudo o que não ataca esse problema ficou para depois, porque o orçamento da primeira etapa caiu cerca de 40%.

Este documento tem três partes: a primeira versão escrita pela dupla, a revisão feita sobre ela e a versão final (a que está no Google Docs e que o código segue).

---

## 2.1 Primeira versão (da dupla)

```
RF01 - Caixa de pesquisa (cliente, telefone, pet)
RF02 - O pet precisa ter dono (cliente), precisa ter nome, precisa ter idade, porte e raça
RF03 - O agendamento precisa ter também possibilidade de encaixe em caso de faltas ou remarcações, preciso do horário disponível.
RF04 - Agendamento preciso de confirmação, remarcação e histórico de falta (cliente)
RF05 - Preciso ver quais funcionários estão disponíveis durante o turno para não haver conflito de horários ou indisponibilidade de atendimento
RF06 - Cadastro de clientes precisa ter identificadores como nome, cpf, telefone, email (opcional), nome do pet (aba de cadastro caso exista mais de 1 pet)

RNF01 - Sistema leve devido a idade do pc
RNF02 - Sistema limpo e intuitivo, sem muitas telas

Melhorias futuras: mensagens automáticas com integração WhatsApp (solicitado),
telas de pagamento (dúvida), tolerância de atraso (dúvida)
```

## 2.2 Revisão: o que mudou e por quê

| Item | Problema encontrado | Correção |
|---|---|---|
| RF02 | "Idade" muda todo ano; faltava a espécie | Guardar **data de nascimento** (a idade é calculada) e a **espécie** (cão ou gato) |
| RF02 e RF06 | Dados antigos incompletos (risco da Sprint 03) | **CPF, e-mail, raça e nascimento opcionais**. Nome e telefone do tutor continuam obrigatórios: o telefone é a principal forma de busca e de contato |
| RF03 | Misturava "encaixe" com "ver horário" | Visualizar a **agenda do dia por horário**, mostrando os **horários livres** para encaixe |
| RF04 | Faltava a lista de quem mais falta (e-mail 02) | Histórico de faltas por cliente, com a **lista dos que mais faltaram** |
| RF05 | Escala de turnos é outro sistema (e saiu do orçamento) | **Impedir dois agendamentos no mesmo horário para o mesmo profissional** |
| RF06 | "Aba caso exista mais de 1 pet" é detalhe de tela | O cliente pode ter **vários pets vinculados** (RF02) |
| Novo RF07 | O agendamento não dizia o que seria feito | Registrar o **serviço**: banho, tosa ou banho + tosa |
| Novo RF08 | "Não quero que qualquer pessoa apague" (Mariana) | Agendamento **não é apagado, só cancelado**, com quem cancelou e quando |
| Novo RF09 | "Esquecemos de remarcar todos" (Fernanda) | Mostrar os **outros agendamentos do mesmo cliente no dia**, para tratar todos os pets juntos |
| Novo RNF03 | Faltava a plataforma | Inicialmente "web, pelo navegador". **Depois mudou para desktop** (ver abaixo) |
| Regras de negócio | Não existiam | RN01 a RN06 (abaixo) |
| Tolerância de atraso | Não é melhoria: é uma pergunta | Movida para **Dúvidas para a cliente** |
| Telas de pagamento | A cliente não pediu | Fora do MVP |

## 2.3 Versão final

### Requisitos funcionais

| Código | Requisito |
|---|---|
| RF01 | Caixa de pesquisa (nome do tutor, telefone ou nome do pet) |
| RF02 | O pet precisa ter dono (cliente), nome, espécie (cão ou gato), data de nascimento, porte e raça |
| RF03 | Visualizar a agenda do dia por horário, mostrando os horários livres para encaixe em caso de faltas ou remarcações |
| RF04 | O agendamento precisa ter confirmação, remarcação e histórico de faltas por cliente, com a lista dos clientes que mais faltaram |
| RF05 | Impedir dois agendamentos no mesmo horário para o mesmo profissional de banho e tosa |
| RF06 | Cadastro de clientes com nome, telefone, CPF (opcional) e e-mail (opcional). O cliente pode ter vários pets vinculados |
| RF07 | O agendamento deve registrar o serviço: banho, tosa ou banho + tosa |
| RF08 | O agendamento não pode ser apagado, apenas cancelado, registrando quem cancelou e quando |
| RF09 | Ao remarcar, mostrar os outros agendamentos do mesmo cliente no mesmo dia, para remarcar todos os pets juntos |

### Requisitos não funcionais

| Código | Requisito |
|---|---|
| RNF01 | Sistema leve, que rode sem travar no computador da recepção, que não é novo |
| RNF02 | Sistema limpo e intuitivo, sem muitas telas |
| RNF03 | ~~Sistema web, usado pelo navegador~~ → **Aplicação desktop (Python + PySide6) instalada no computador da recepção**, sem aplicativo mobile no MVP |

**Por que o RNF03 mudou:** a unidade curricular (UC05) pede uma aplicação desktop. Isso também combina com o RNF01: um programa instalado não depende de navegador nem de servidor web ligado. A decisão está registrada em [decisoes/0001-desktop-pyside6.md](decisoes/0001-desktop-pyside6.md).

### Regras de negócio

| Código | Regra |
|---|---|
| RN01 | Todo pet pertence a um cliente |
| RN02 | Cada agendamento é de um único pet (cliente com 3 pets = 3 agendamentos) |
| RN03 | Um profissional não pode ter dois agendamentos no mesmo horário |
| RN04 | Um agendamento não pode ser excluído, só cancelado, com registro de quem cancelou e quando |
| RN05 | Status do agendamento: agendado, confirmado, remarcado, faltou, cancelado ou concluído |
| RN06 | Histórico de atendimento do cliente (remarcado, faltou, cancelado ou concluído) |

**Observação sobre a RN06:** ela descreve uma função do sistema (mostrar o histórico), não uma regra. Fica melhor como requisito funcional (por exemplo, "RF10 - Mostrar o histórico de atendimentos do cliente"). Foi mantida com o código RN06 para não mudar a numeração já apresentada.

### Regras que surgiram depois (cadastro de funcionários)

Vieram do e-mail da Sprint 02 ("apenas uma pessoa costuma ficar responsável pela agenda") e da lista de funcionários fictícios pedida para a apresentação.

| Regra | Onde é garantida |
|---|---|
| Só existe **um líder da recepção**, e ele precisa ser **atendente** | No banco (coluna `lider_unico` com UNIQUE e um CHECK) e no `servicos.py` |
| Só o líder **cadastra, edita ou desativa** funcionários | `servicos.exigir_lider` e a aba Funcionários, que só aparece para ele |
| Funcionário não é excluído: é **desativado** e perde o acesso | `servicos.desativar_funcionario` |
| O líder e o próprio usuário **não podem ser desativados** | `servicos.pode_desativar` |
| Só **tosadores ativos** recebem agendamentos (o banho e a tosa são da mesma equipe) | `repositorio.tosadores_ativos` |
| O **veterinário** fica cadastrado, mas não recebe agendamentos no MVP | Fora da agenda |

### Restrições do MVP

- Sem aplicativo mobile.
- Sem integração automática com WhatsApp.
- Pouco tempo para treinamento da recepção.
- Orçamento da primeira etapa cerca de 40% menor.

### Melhorias futuras

- Mensagens automáticas com integração WhatsApp (pedido da cliente).
- Telas de pagamento (não pedido pela cliente, fora do MVP).
- Controle de turnos e escala dos funcionários (fora do MVP por causa do corte de orçamento).

### Dúvidas para a cliente

- **Tolerância de atraso:** quantos minutos de atraso são aceitos antes de o horário contar como falta?
- **Horário de funcionamento:** o sistema usa 08:00 às 18:00 (constantes em `petville/config.py`). Sábado tem outro horário?
- **Duração dos serviços:** o banco usa 60 min para banho, 60 min para tosa e 90 min para banho + tosa. São esses os tempos reais? O porte do pet muda a duração?

---

## 2.4 O que esta etapa entrega

| Requisito | Situação | Onde |
|---|---|---|
| RF01 | Pronto | Busca no cabeçalho, resultado na aba Clientes |
| RF02, RF06, RN01 | Pronto | Janela **Novo cliente** (com vários pets) e **Novo pet** |
| RF03 | Pronto | Aba Agenda: horários livres tracejados; janela **Novo agendamento** com só os horários livres, inclusive pelo encaixe |
| RF04 | Pronto | Confirmação no painel "A confirmar hoje"; falta e concluído pelo bloco da agenda, depois do horário; lista "Mais faltaram" e faltas na ficha do cliente; janela **Remarcar** (o antigo fica como remarcado e o novo aponta para ele) |
| RF05, RN03 | Pronto | Uma coluna por tosador; ao agendar, o choque de horário é conferido para o tosador e para o pet, numa transação |
| RF07 | Pronto | Serviço escolhido ao agendar (Banho, Tosa, Banho + tosa), com a duração de cada um |
| RF08, RN04 | Pronto | Cancelar pede o motivo e grava no histórico; não existe "apagar" |
| RF09 | Pronto | Cartões agrupados por tutor, com uma caixa por pet: confirmar, remarcar e cancelar valem só para os pets marcados. A remarcação mostra os pets marcados juntos e grava todos ou nenhum |
| RN05 | Pronto | Cores e nomes de status na agenda e no histórico |
| RN06 | Pronto | Histórico de atendimentos na ficha do cliente |
| Login e funcionários | Pronto | Tela de login e aba Funcionários (só para o líder): cadastrar, editar, senha nova, desativar, reativar e passar a liderança |
| Edição de cliente e pet | Pronto | **Editar dados** e **Editar** de cada pet, na ficha, com as mesmas regras do cadastro |
| Entrega | Pronto | `PetVille.exe` gerado pelo PyInstaller: roda sem o Python; precisa do MySQL ligado no computador |
