# 0011. Executável de um arquivo só, com o PyInstaller

**Situação:** aceita

## Contexto

O computador da recepção não deveria precisar do Python, das bibliotecas e do VS Code para usar o PetVille (ver a [0001](0001-desktop-pyside6.md)). O programa lê arquivos do disco além do código: os scripts `.sql` que criam o banco, o estilo, os ícones, as fontes e o logo. E guarda dois arquivos que mudam com o uso: o `.env` (conexão com o MySQL) e o `petville.log`.

## Decisão

- **PyInstaller** com `--onefile` (um `PetVille.exe` só) e `--windowed` (sem a janela do terminal). O script `ferramentas/gerar_executavel.py` guarda as opções, para não depender de um comando comprido digitado à mão.
- Os arquivos internos vão com `--add-data`, a partir de uma lista única em `petville/recursos.py`, e com o **mesmo caminho** do projeto. O código continua achando tudo pelo caminho do próprio módulo.
- O `.env` e o `petville.log` ficam **na pasta do `.exe`** (`config.pasta_do_programa`), e não na pasta temporária onde o executável abre os arquivos internos.
- `PetVille --verificar` confere o executável sem abrir janelas, e o script de geração roda essa verificação no fim.

## Consequências

- Entregar e atualizar é copiar um arquivo. A conexão (`.env`) e os dados (no MySQL) ficam fora do executável e não se perdem numa atualização.
- O executável abre um pouco mais devagar que o `F5`, porque descompacta os arquivos internos a cada abertura.
- O PyInstaller gera o executável do sistema em que roda: o `.exe` precisa ser gerado no Windows.
- Antivírus às vezes desconfiam de executáveis do PyInstaller sem assinatura digital. Se acontecer, gerar com `--onedir` (uma pasta em vez de um arquivo) costuma resolver.
- O MySQL continua precisando estar instalado e ligado no computador da recepção.
