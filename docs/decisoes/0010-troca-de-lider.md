# 0010. Troca de líder pelo "Editar", numa transação

**Situação:** aceita

## Contexto

Só pode haver um líder da recepção, e o banco garante isso (ver a [0005](0005-lider-unico-no-banco.md)). Mas o líder pode sair de férias, mudar de turno ou deixar a empresa, e a recepção precisa continuar com alguém que cadastre e edite a equipe. Sem uma troca pelo programa, a única saída seria mexer direto no banco.

## Decisão

- A troca é feita no **Editar** do funcionário que vai ser o novo líder: o líder atual marca **Líder da recepção**. Não existe um botão "tirar o líder": o líder só deixa de ser líder passando a liderança para outro atendente ativo.
- `repositorio.atualizar_funcionario` faz a troca numa **transação só**: primeiro `lider = FALSE` no líder atual, depois `lider = TRUE` (com os outros dados) no novo. Na ordem inversa, o `UNIQUE (lider_unico)` recusa.
- Quem passou a liderança **volta para o login**: o acesso dele mudou (perdeu a aba Funcionários), e entrar de novo carrega as permissões certas.

## Consequências

- Se qualquer passo falhar (por exemplo, o e-mail do novo líder repetido), a transação desfaz tudo e o líder continua o mesmo. Um teste confere isso.
- Sempre existe um líder depois da primeira configuração: o programa não oferece um jeito de ficar sem.
- O líder não pode mudar a própria função para tosador ou veterinário (o `CHECK` exige atendente); precisa passar a liderança antes.
