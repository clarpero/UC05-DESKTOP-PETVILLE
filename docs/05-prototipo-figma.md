# 5. Protótipo no Figma

Arquivo: [PetVille no Figma](https://www.figma.com/design/7V5MLJaQcuShfL6LdWFflp/Untitled?node-id=0-1)

O protótipo passou por três momentos: as telas originais da dupla, a avaliação delas contra o MVP e a modelagem, e as telas revisadas. A partir daí, as telas foram construídas direto no PySide6 (ver [06-desktop-pyside6.md](06-desktop-pyside6.md)).

---

## 5.1 Telas originais

**Login:** foto de fundo com acessórios de pet, logo no alto, campos "CPF/E-mail" e "Senha" (com o olho para mostrar a senha), link "Esqueci minha senha", botão **Entrar** e link **Cadastre-se**.

![Trecho do login original](imagens/figma/original-login-formulario.png)

**Principal:** quatro abas no alto (Área de procura, Área cliente, Área agendamento, Área funcionário), uma área central reservada "às informações selecionadas acima ou ao lado" e, à direita, seis cartões "Área de confirmação".

> As telas originais completas não estão no repositório porque o fundo é uma imagem de banco de imagens ainda com a marca-d'água de prévia. Para usar uma foto no programa, é preciso a licença ou trocar por uma imagem livre.

## 5.2 Avaliação

| Ponto | Problema | Relação com o MVP | Proposta |
|---|---|---|---|
| Login: "Cadastre-se" | Qualquer pessoa criaria a própria conta num sistema interno | Só o líder cadastra funcionários | Remover. Texto: "Esqueceu a senha? Peça ao líder da recepção" |
| Login: "Esqueci minha senha" | Precisa de servidor de e-mail, fora do orçamento | Restrição de orçamento | Mesmo texto acima |
| Login: "CPF/E-mail" | Dois identificadores para o mesmo campo confundem | RNF02 | Só **e-mail** |
| Login: foto de fundo | Rótulos brancos sobre foto: pouco contraste. Imagem pesada e com marca-d'água | RNF01 (computador antigo) | Fundo liso nas cores da marca, cartão branco no centro |
| Principal: "Área de procura" como aba | A busca é a ação mais comum ao telefone; numa aba, fica a um clique de distância | RF01, RNF02 | Busca **sempre visível** no cabeçalho |
| Principal: área central genérica | Não mostra a agenda, que é a prioridade nº 1 | RF03 | A **agenda do dia** é a tela inicial |
| Agenda | Não há divisão por profissional | RF05, RN03 | **Uma coluna por tosador**, linhas de 30 min |
| Agenda | Não há onde encaixar | RF03 | **Horários livres** tracejados ("+ Livre para encaixe") |
| Cartões de confirmação | Seis cartões soltos, sem tutor nem horário | RF04, RF09 | "A confirmar hoje" **agrupado por tutor**, com telefone e os pets juntos |
| Faltas | Não aparecem | RF04 | Lista "Mais faltaram · últimos 90 dias" |
| Status | Não aparecem | RN05 | Cor + nome do status em cada bloco, com legenda |
| Quatro abas | Muitas telas para o balcão | RNF02 | Três abas: **Agenda, Clientes, Funcionários** (esta só para o líder) |

## 5.3 Telas revisadas

As telas foram refeitas no Figma com variáveis de cor (coleção "PetVille"), as mesmas que depois viraram os tokens do `tema.py`.

**Login**

![Login revisado](imagens/figma/revisada-01-login.png)

**Agenda (tela inicial)**

![Agenda revisada](imagens/figma/revisada-02-agenda.png)

**Clientes:** lista à esquerda (resultado da busca) e ficha do cliente à direita, com pets, faltas e o histórico de atendimentos (RN06). O CPF aparece mascarado.

![Clientes revisada](imagens/figma/revisada-03-clientes.png)

**Funcionários (só o líder):** filtros por função, situação ativo/inativo, e "Desativar" no lugar de "Excluir".

![Funcionários revisada](imagens/figma/revisada-04-funcionarios.png)

**Novo cliente:** tutor e pets na mesma janela, com "+ Adicionar outro pet" (RF06, RN01).

![Novo cliente revisada](imagens/figma/revisada-05-novo-cliente.png)

**Novo funcionário:** a opção "Líder da recepção" só fica disponível para atendente e quando ainda não existe líder.

![Novo funcionário revisada](imagens/figma/revisada-06-novo-funcionario.png)

## 5.4 Por que o Figma parou aqui

A revisão para desktop (janela do Windows, botões na ordem Salvar/Cancelar, tamanhos de 1366×768) foi interrompida pelo limite de uso do plano gratuito do Figma. Como as telas entrariam no projeto apenas como imagem para a documentação, a dupla decidiu construir direto no PySide6 e usar **prints do programa funcionando** ([07-telas.md](07-telas.md)). Assim a documentação mostra o que o programa realmente faz, e não um desenho que pode ficar diferente dele.
