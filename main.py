"""Ponto de entrada do PetVille: tema, banco (criado na primeira vez), login e janela principal."""

import logging
import sys

from PySide6.QtCore import QLibraryInfo, QLocale, Qt, QtMsgType, QTranslator, qInstallMessageHandler
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox

import petville
from petville import config, instalacao, recursos
from petville.ui import ARQUIVO_LOGO, tema
from petville.ui.componentes import icone
from petville.ui.dialogo_conexao import DialogoConexao
from petville.ui.janela_principal import JanelaPrincipal
from petville.ui.login import DialogoLogin

log = logging.getLogger("petville")


def configurar_log():
    """O detalhe técnico das falhas vai para petville.log (o programa nunca escreve senhas no log).

    O arquivo fica na pasta do programa (no executável, ao lado do PetVille.exe), e não na
    pasta de onde ele foi aberto.
    """
    logging.basicConfig(filename=str(config.ARQUIVO_LOG), level=logging.INFO, encoding="utf-8",
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    qInstallMessageHandler(registrar_aviso_do_qt)


def registrar_aviso_do_qt(tipo, _contexto, texto):
    """Os avisos do próprio Qt (por exemplo, "Could not parse application stylesheet") vão para o log.

    No executável não existe terminal: sem isso, esses avisos se perdiam.
    """
    if tipo != QtMsgType.QtDebugMsg:
        logging.getLogger("qt").warning(texto)


def _situacao_do_banco():
    textos = {
        instalacao.SEM_ACESSO: "o MySQL recusou o usuário ou a senha do .env (o programa pede de novo ao abrir)",
        instalacao.SEM_SERVIDOR: f"não respondeu em {config.BANCO['host']}:{config.BANCO['port']} (está ligado?)",
        instalacao.SEM_BANCO: "o banco ainda não existe (o programa oferece criar ao abrir)",
    }
    try:
        estado, conn = instalacao.verificar()
    except Exception as erro:  # o detalhe vai para o log
        log.exception("Falha ao verificar o banco")
        return f"erro inesperado ({erro.__class__.__name__})"
    if conn is None:
        return textos[estado]
    conn.close()
    return "banco pronto, com " + instalacao.resumo(instalacao.totais())


def verificar():
    """`PetVille --verificar`: confere se o programa acha os próprios arquivos e o MySQL, e sai.

    Serve para testar o executável recém-gerado sem abrir as janelas: os arquivos internos
    existem, o Qt consegue usar as fontes, os ícones .svg e a tradução, e o MySQL responde.
    O resultado aparece no terminal e fica no petville.log. Devolve 0 se está tudo certo.
    """
    app = QApplication.instance() or QApplication(sys.argv)
    linhas = [f"PetVille {petville.__version__}" + (" (executável)" if config.EMPACOTADO else ""),
              f"Pasta do programa: {config.RAIZ}"]
    tudo_certo = True

    def conferir(ok, texto, obrigatorio=True):
        nonlocal tudo_certo
        tudo_certo &= ok or not obrigatorio
        linhas.append(f"[{'ok' if ok else ('FALTA' if obrigatorio else 'aviso')}] {texto}")

    for nome, caminho in recursos.arquivos_internos().items():
        conferir(caminho.exists(), f"{nome}: {caminho}")
    fontes = tema.carregar_fontes()
    conferir(bool(fontes) and -1 not in fontes, f"Fontes carregadas pelo Qt: {len(fontes)}")
    conferir(not icone("marcado").pixmap(16, 16).isNull(), "Ícones .svg (plugin do Qt)")
    conferir(not QPixmap(str(ARQUIVO_LOGO)).isNull(), "Logo aberto pelo Qt (PNG)")
    conferir(tema.estilo_entendido(app), "Estilo das telas entendido pelo Qt (.qss)")
    conferir(traduzir(app), "Botões do Qt em português (Sim, Não, Cancelar)", obrigatorio=False)
    linhas.append("MySQL: " + _situacao_do_banco())
    for linha in linhas:
        print(linha)
        log.info(linha)
    return 0 if tudo_certo else 1


def tratar_falha(tipo, valor, rastro):
    log.critical("Falha não tratada", exc_info=(tipo, valor, rastro))
    QMessageBox.critical(None, "PetVille", "Aconteceu um erro inesperado. O detalhe técnico foi salvo em petville.log.")


def traduzir(app):
    """Botões padrão do Qt (Sim, Não, OK, Cancelar) em português. Devolve False se não achou a tradução."""
    tradutor = QTranslator(app)
    pasta = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    if tradutor.load(QLocale(QLocale.Language.Portuguese, QLocale.Country.Brazil), "qtbase", "_", pasta):
        return app.installTranslator(tradutor)
    return False


def criar_banco():
    """Cria o banco com os dados de exemplo, mostrando a ampulheta enquanto trabalha."""
    QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
    try:
        return instalacao.criar_banco()
    finally:
        QApplication.restoreOverrideCursor()


def preparar_banco():
    """Antes do login: conexão com o MySQL e banco criado, como o SQLite faz sozinho no App Biblioteca.

    - Usuário ou senha do MySQL errados (ou ainda não informados): pede na tela e grava o .env.
    - O banco ainda não existe: pergunta e cria com os dados de exemplo.
    - O MySQL não responde: explica e fecha.
    """
    nome = config.BANCO["database"]
    for _ in range(10):  # cada volta resolve uma situação; 10 evita ficar preso num caso inesperado
        try:
            estado, conn = instalacao.verificar()
        except instalacao.ErroConexao:
            log.exception("Erro do MySQL ao abrir o banco")
            QMessageBox.critical(None, "PetVille", "O MySQL recusou a conexão. O detalhe técnico foi salvo em "
                                 "petville.log.")
            return None

        if estado == instalacao.PRONTO:
            return conn
        if estado == instalacao.SEM_SERVIDOR:
            QMessageBox.critical(None, "PetVille", f"O MySQL não respondeu em {config.BANCO['host']}:"
                                 f"{config.BANCO['port']}.\n\nConfira se o serviço do MySQL está ligado e abra o "
                                 "programa de novo.")
            return None
        if estado == instalacao.SEM_ACESSO:
            janela = DialogoConexao(senha_errada=config.ARQUIVO_ENV.exists())
            if janela.exec() != QDialog.DialogCode.Accepted:
                return None
            continue

        # SEM_BANCO: o MySQL respondeu, mas o banco ainda não existe
        resposta = QMessageBox.question(
            None, "PetVille — Primeira vez",
            f"O banco '{nome}' ainda não existe no MySQL.\n\nCriar agora, com os dados de exemplo "
            "(8 funcionários, 70 clientes e a agenda de hoje)?")
        if resposta != QMessageBox.StandardButton.Yes:
            return None
        try:
            numeros = criar_banco()
        except Exception:  # qualquer falha do MySQL no meio dos scripts
            log.exception("Erro ao criar o banco")
            QMessageBox.critical(None, "PetVille", "Não foi possível criar o banco. O detalhe técnico foi salvo "
                                 "em petville.log.")
            return None
        QMessageBox.information(None, "PetVille", f"Banco '{nome}' criado: {instalacao.resumo(numeros)}.\n\n"
                                "Para entrar: fernanda.rocha@example.com, senha petville123.")
    return None


def main():
    configurar_log()
    if "--verificar" in sys.argv:
        return verificar()
    app = QApplication(sys.argv)
    app.setApplicationName("PetVille")
    app.setWindowIcon(QIcon(str(ARQUIVO_LOGO)))
    traduzir(app)
    tema.aplicar(app)
    sys.excepthook = tratar_falha

    conn = preparar_banco()
    if conn is None:
        return 1

    while True:  # Sair volta para o login; fechar a janela encerra o programa
        login = DialogoLogin(conn)
        if login.exec() != QDialog.DialogCode.Accepted:
            return 0
        janela = JanelaPrincipal(conn, login.funcionario)
        janela.showMaximized()
        app.exec()
        if not janela.saiu:
            return 0


if __name__ == "__main__":
    sys.exit(main())
