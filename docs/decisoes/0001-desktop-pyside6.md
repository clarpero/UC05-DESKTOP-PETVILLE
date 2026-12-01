# 0001. Aplicação desktop com PySide6

**Situação:** aceita (substitui o RNF03 "sistema web" do primeiro MVP)

## Contexto

O primeiro MVP dizia "sistema web, usado pelo navegador". A unidade curricular (UC05) pede uma **aplicação desktop**. A cliente precisa de algo leve para um computador antigo (RNF01) e simples, com poucas telas (RNF02). O protótipo já estava pronto no Figma.

## Decisão

Construir em **Python com PySide6** (Qt Widgets), com o visual do protótipo feito em QSS. O Figma deixou de ser atualizado; a documentação usa prints do programa funcionando.

## Consequências

- Roda no computador da recepção sem navegador nem servidor web.
- O Qt Widgets desenha com os recursos do sistema: leve para máquinas antigas.
- O mesmo código roda no Windows, no Linux e no macOS.
- Cada computador precisa do Python e das bibliotecas, ou do executável gerado com o PyInstaller (Etapa 35, ver a [0011](0011-executavel-pyinstaller.md)).
- Acesso pelo celular fica fora, o que já era uma restrição do MVP.
