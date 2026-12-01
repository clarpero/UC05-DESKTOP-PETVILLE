# Registro de decisões

Cada arquivo registra uma decisão importante do projeto: o contexto, o que foi decidido e as consequências. Uma decisão não é apagada quando muda; ela ganha um novo registro que a substitui.

| Nº | Decisão | Situação |
|---|---|---|
| [0001](0001-desktop-pyside6.md) | Aplicação desktop com PySide6 no lugar de sistema web | Aceita |
| [0002](0002-pymysql.md) | MySQL acessado pelo PyMySQL, não pelo driver QMYSQL do Qt | Aceita |
| [0003](0003-senhas-pbkdf2.md) | Senhas guardadas como resumo PBKDF2-SHA256 com sal | Aceita |
| [0004](0004-agendamento-nunca-e-apagado.md) | Agendamento nunca é apagado: muda de status e gera histórico | Aceita |
| [0005](0005-lider-unico-no-banco.md) | Líder único garantido pelo banco, não só pela tela | Aceita |
| [0006](0006-rn03-na-aplicacao.md) | Choque de horário (RN03) conferido na aplicação | Aceita |
| [0007](0007-mysql-e-vscode-sem-xampp.md) | MySQL instalado e VS Code no lugar do XAMPP | Aceita (complementada pela 0008) |
| [0008](0008-banco-criado-na-primeira-execucao.md) | O programa pede a senha e cria o banco na primeira execução | Aceita |
| [0009](0009-banco-de-dados-local.md) | Banco de dados só local; scripts dentro do programa | Aceita |
| [0010](0010-troca-de-lider.md) | Troca de líder pelo "Editar", numa transação; quem passa a liderança volta para o login | Aceita |
| [0011](0011-executavel-pyinstaller.md) | Executável de um arquivo só, com o PyInstaller; `.env` e log ao lado do `.exe` | Aceita |
