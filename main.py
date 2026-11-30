"""Ponto de entrada do PetVille: tema, banco (criado na primeira vez), login e janela principal."""

import logging
import sys

from PySide6.QtCore import QLibraryInfo, QLocale, Qt, QTranslator
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox

from petville import config, instalacao
from petville.ui import ARQUIVO_LOGO, tema
from petville.ui.dialogo_conexao import DialogoConexao
from petville.ui.janela_principal import JanelaPrincipal
from petville.ui.login import DialogoLogin

log = logging.getLogger("petville")


def configurar_log():
    """O detalhe técnico das falhas vai para petville.log (o programa nunca escreve senhas no log)."""
    logging.basicConfig(filename="petville.log", level=logging.INFO, encoding="utf-8",
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")


def tratar_falha(tipo, valor, rastro):
    log.critical("Falha não tratada", exc_info=(tipo, valor, rastro))
    QMessageBox.critical(None, "PetVille", "Aconteceu um erro inesperado. O detalhe técnico foi salvo em petville.log.")


def traduzir(app):
    """Botões padrão do Qt (Sim, Não, OK, Cancelar) em português."""
    tradutor = QTranslator(app)
    pasta = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    if tradutor.load(QLocale(QLocale.Language.Portuguese, QLocale.Country.Brazil), "qtbase", "_", pasta):
        app.installTranslator(tradutor)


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
