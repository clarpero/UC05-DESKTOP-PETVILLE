# 6. Do protótipo ao desktop com PySide6

## 6.1 As telas são possíveis com PySide6?

Sim. Tudo o que o protótipo usa existe no Qt Widgets: abas, tabelas com células mescladas, cartões, etiquetas coloridas e janelas de formulário. O visual do Figma (cores, cantos arredondados, bordas tracejadas) é feito com **QSS**, a folha de estilo do Qt, parecida com CSS.

O que muda em relação a uma página web:
- Não existe sombra suave nem degradê com o mesmo resultado do Figma; usamos bordas e fundos de cor.
- O QSS **não tem variáveis**. O `tema.py` resolve isso trocando marcadores (`$marrom_700`) pelos valores dos tokens antes de aplicar o estilo.
- A janela segue o sistema operacional: barra de título, ordem dos botões (Salvar, Cancelar) e janelas modais.

## 6.2 Do Figma para o Qt

| Elemento no protótipo | Widget no PySide6 | Arquivo |
|---|---|---|
| Abas Agenda / Clientes / Funcionários | `QPushButton` marcáveis num `QButtonGroup` + `QStackedWidget` | `janela_principal.py` |
| Busca no cabeçalho | `QLineEdit` com ícone, botão de limpar e espera de 350 ms (`QTimer`) | `janela_principal.py` |
| Grade da agenda | `QTableWidget`: uma linha por 30 min, uma coluna por tosador | `pagina_agenda.py` |
| Bloco do agendamento | `QFrame` colocado com `setCellWidget` e esticado com `setSpan` pela duração | `pagina_agenda.py` |
| "+ Livre para encaixe" | `QPushButton` com borda tracejada | `pagina_agenda.py` |
| Faixa do horário atual | Célula da hora em laranja | `pagina_agenda.py` |
| Cartões "A confirmar hoje" | `QFrame` dentro de `QScrollArea` | `pagina_agenda.py` |
| Lista de clientes | `QListWidget` com um widget por linha | `pagina_clientes.py` |
| Etiquetas (status, "Líder", "3 pets") | `QLabel` com propriedade dinâmica estilizada no QSS | `componentes.py` |
| Escolha Cão/Gato, porte, função | Botões marcáveis exclusivos (`SeletorOpcoes`) | `componentes.py` |
| Campo de senha com olho | `QLineEdit` + `addAction` | `componentes.py` |
| Telefone, CPF e data | `QLineEdit.setInputMask` | `dialogo_cliente.py` |
| Janelas "Novo cliente" e "Novo funcionário" | `QDialog` modal (`JanelaFormulario`) | `componentes.py` |
| Fonte Nunito | Arquivos `.ttf` junto com o programa (`QFontDatabase`) | `tema.py` |

## 6.3 Banco de dados: por que PyMySQL

O Qt tem o próprio acesso a banco (`QSqlDatabase`), mas o driver do MySQL (**QMYSQL**) normalmente **não vem** no PySide6 instalado pelo `pip`. Fazê-lo funcionar exige compilar o driver ou copiar bibliotecas do MySQL na mão, e isso varia de computador para computador.

O **PyMySQL** é escrito só em Python: `pip install` e pronto, no Windows, Linux ou macOS. Ver [decisoes/0002-pymysql.md](decisoes/0002-pymysql.md).

## 6.4 Prints para a documentação

As imagens de [07-telas.md](07-telas.md) são geradas por [`ferramentas/capturar_telas.py`](../ferramentas/capturar_telas.py):

- abre o programa **sem mostrar janela** (`QT_QPA_PLATFORM=offscreen`) e fotografa cada tela com `grab()`;
- fixa o relógio em 11:20 de hoje (`config.AGORA_FIXA`), para os prints saírem sempre iguais;
- desenha uma barra de título no estilo do Windows e coloca as janelas de formulário por cima da tela principal.

Para gerar de novo, com o banco importado:

```
python ferramentas/capturar_telas.py
```
