"""Gera os prints das telas para a documentação (docs/imagens/telas).

Roda sem abrir janela (plataforma "offscreen" do Qt), com o banco de
demonstração importado e com o relógio parado às 11:20 de hoje, para os
prints saírem sempre iguais. Uso, na pasta do projeto:

    python ferramentas/capturar_telas.py

O print não tem a barra de título do Windows (ela é desenhada pelo sistema).
Esta ferramenta desenha uma barra simples por cima, só para a documentação.
"""

import os
import sys
from datetime import datetime, time
from pathlib import Path
from time import monotonic, sleep

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from PySide6.QtCore import QEvent, QPoint, QRect, Qt  # noqa: E402
from PySide6.QtGui import QColor, QFont, QImage, QPainter, QPen, QPixmap  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from petville import config, db, servicos  # noqa: E402
from petville.ui import ARQUIVO_LOGO, tema  # noqa: E402
from petville.ui.dialogo_agendamento import DialogoAgendamento  # noqa: E402
from petville.ui.dialogo_cliente import DialogoCliente  # noqa: E402
from petville.ui.dialogo_conexao import DialogoConexao  # noqa: E402
from petville.ui.dialogo_funcionario import DialogoFuncionario  # noqa: E402
from petville.ui.dialogo_remarcacao import DialogoRemarcacao  # noqa: E402
from petville.ui.janela_principal import JanelaPrincipal  # noqa: E402
from petville.ui.login import DialogoLogin  # noqa: E402
from petville.ui.pagina_agenda import CartaoConfirmacao  # noqa: E402

SAIDA = RAIZ / "docs" / "imagens" / "telas"
LARGURA, ALTURA = 1366, 696  # área útil de uma janela maximizada num monitor 1366x768
BARRA = 32
EMAIL_LIDER = "fernanda.rocha@example.com"


def esperar(app, vezes=8):
    for _ in range(vezes):
        app.processEvents()
        app.sendPostedEvents(None, QEvent.Type.DeferredDelete.value)


def esperar_animacoes(app, segundos=0.5):
    """O botão de limpar da busca aparece com uma animação curta: espera ela terminar."""
    fim = monotonic() + segundos
    while monotonic() < fim:
        esperar(app, 1)
        sleep(0.02)


def com_barra_de_titulo(imagem, titulo, maximizar=True):
    """Desenha a barra de título da janela (só para o print)."""
    final = QImage(imagem.width(), imagem.height() + BARRA, QImage.Format.Format_ARGB32)
    final.fill(QColor(tema.TOKENS["superficie"]))
    p = QPainter(final)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.drawImage(0, BARRA, imagem)
    p.setPen(QColor(tema.TOKENS["borda"]))
    p.drawLine(0, BARRA - 1, final.width(), BARRA - 1)
    logo = QPixmap(str(ARQUIVO_LOGO)).scaledToHeight(18, Qt.TransformationMode.SmoothTransformation)
    p.drawPixmap(10, 7, logo)
    fonte = QFont("Nunito")
    fonte.setPixelSize(12)
    p.setFont(fonte)
    p.setPen(QColor(tema.TOKENS["marrom_900"]))
    p.drawText(QRect(10 + logo.width() + 8, 0, 600, BARRA), Qt.AlignmentFlag.AlignVCenter, titulo)
    p.setPen(QPen(QColor(tema.TOKENS["marrom_900"]), 1.4))
    x = final.width() - 46
    cx, cy = x + 23, BARRA // 2  # fechar
    p.drawLine(cx - 5, cy - 5, cx + 5, cy + 5)
    p.drawLine(cx + 5, cy - 5, cx - 5, cy + 5)
    if maximizar:
        x -= 46
        p.drawRect(x + 18, cy - 5, 10, 10)
    x -= 46
    p.drawLine(x + 18, cy, x + 28, cy)  # minimizar
    p.end()
    return final


def sobrepor(fundo, janela, borda=1):
    """Coloca a janela do formulário no meio da janela principal, como no Windows."""
    final = QImage(fundo)
    p = QPainter(final)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    origem = QPoint((fundo.width() - janela.width()) // 2, max(BARRA + 8, (fundo.height() - janela.height()) // 2))
    for i in range(12, 0, -1):  # sombra simples
        p.fillRect(QRect(origem.x() - i + 4, origem.y() - i + 8, janela.width() + 2 * i - 8,
                         janela.height() + 2 * i - 8), QColor(74, 42, 18, 6))
    p.drawImage(origem, janela)
    p.setPen(QColor(tema.TOKENS["borda_campo"]))
    p.drawRect(QRect(origem, janela.size()).adjusted(0, 0, -borda, -borda))
    p.end()
    return final


def capturar(widget, app):
    widget.show()
    esperar(app)
    return widget.grab().toImage()


def main():
    config.AGORA_FIXA = datetime.combine(datetime.now().date(), time(11, 20))
    app = QApplication(sys.argv)
    tema.aplicar(app)
    conn = db.conectar()
    SAIDA.mkdir(parents=True, exist_ok=True)

    login = DialogoLogin(conn)
    com_barra_de_titulo(capturar(login, app), "PetVille — Entrar", maximizar=False).save(str(SAIDA / "01-login.png"))
    login.close()

    conexao = DialogoConexao()  # primeira vez: o programa pede a senha do MySQL
    conexao.usuario.setText("root")
    com_barra_de_titulo(capturar(conexao, app), "PetVille — Conexão com o MySQL", maximizar=False).save(
        str(SAIDA / "07-conexao.png"))
    conexao.close()

    lider = servicos._sem_senha(db.consultar_um(conn, "SELECT * FROM funcionario WHERE email = %s", (EMAIL_LIDER,)))
    janela = JanelaPrincipal(conn, lider)
    janela.resize(LARGURA, ALTURA)
    # no cartão do Leonardo, a atendente marcou Belinha e Billy (a Nina fica de fora)
    cartao = next(c for c in janela.findChildren(CartaoConfirmacao) if c.itens[0]["tutor"] == "Leonardo Vieira")
    for linha, item in zip(cartao.linhas, cartao.itens, strict=True):
        linha.caixa.setChecked(item["pet"] in ("Belinha", "Billy"))
    agenda = com_barra_de_titulo(capturar(janela, app), "PetVille — Agenda")
    agenda.save(str(SAIDA / "02-agenda.png"))

    # encaixe: clique no "+ Livre para encaixe" do Renato às 11:30
    renato = db.consultar_um(conn, "SELECT id_funcionario FROM funcionario WHERE nome = 'Renato Sousa'")
    banho = db.consultar_um(conn, "SELECT id_servico FROM servico WHERE nome = 'Banho'")
    dialogo = DialogoAgendamento(conn, lider, janela, id_profissional=renato["id_funcionario"], minuto=11 * 60 + 30)
    dialogo.buscar("Leonardo Vieira")
    billy = next(valor for valor, b in dialogo.pet.botoes.items() if b.text() == "Billy")
    dialogo.pet.marcar(billy)
    dialogo.servico.marcar(banho["id_servico"])
    imagem = capturar(dialogo, app)
    sobrepor(agenda, com_barra_de_titulo(imagem, "Novo agendamento", maximizar=False)).save(
        str(SAIDA / "08-novo-agendamento.png"))
    dialogo.close()

    # remarcar: os três pets do Leonardo (13:00), marcados no cartão "A confirmar hoje"
    grupos = servicos.confirmacoes_do_dia(conn, config.agora().date())
    grupo = next(g for g in grupos if g["tutor"] == "Leonardo Vieira")
    dialogo = DialogoRemarcacao(conn, lider, grupo["itens"], janela)
    dialogo.seletor_dia.mudar(1)
    for linha, minuto in zip(dialogo.linhas, (9 * 60, 9 * 60, 10 * 60), strict=True):
        linha.grupo.button(minuto).click()
    dialogo.motivo.setText("Tutor pediu para amanhã")
    imagem = capturar(dialogo, app)
    sobrepor(agenda, com_barra_de_titulo(imagem, "Remarcar", maximizar=False)).save(str(SAIDA / "09-remarcar.png"))
    dialogo.close()

    janela.buscar_por("Nina")
    esperar(app)
    linhas = janela.clientes.linhas
    alvo = next(i for i, linha in enumerate(linhas) if linha["nome"] == "Leonardo Vieira")
    janela.clientes.lista.setCurrentRow(alvo)
    esperar_animacoes(app)
    clientes = com_barra_de_titulo(janela.grab().toImage(), "PetVille — Clientes")
    clientes.save(str(SAIDA / "03-clientes.png"))

    dialogo = DialogoCliente(conn, janela)
    imagem = capturar(dialogo, app)
    sobrepor(clientes, com_barra_de_titulo(imagem, "Novo cliente", maximizar=False)).save(
        str(SAIDA / "04-novo-cliente.png"))
    dialogo.close()

    janela.mostrar(2)
    esperar(app)
    funcionarios = com_barra_de_titulo(janela.grab().toImage(), "PetVille — Funcionários")
    funcionarios.save(str(SAIDA / "05-funcionarios.png"))

    dialogo = DialogoFuncionario(conn, lider, janela)
    imagem = capturar(dialogo, app)
    sobrepor(funcionarios, com_barra_de_titulo(imagem, "Novo funcionário", maximizar=False)).save(
        str(SAIDA / "06-novo-funcionario.png"))
    dialogo.close()

    # editar funcionário: a líder passa a liderança para a Patrícia
    patricia = db.consultar_um(conn, "SELECT id_funcionario, nome, funcao, email, lider, ativo FROM funcionario "
                                     "WHERE email = 'patricia.gomes@example.com'")
    dialogo = DialogoFuncionario(conn, lider, janela, alvo=patricia)
    dialogo.lider.setChecked(True)
    imagem = capturar(dialogo, app)
    sobrepor(funcionarios, com_barra_de_titulo(imagem, "Editar funcionário", maximizar=False)).save(
        str(SAIDA / "10-editar-funcionario.png"))
    dialogo.close()
    janela.close()
    print(f"Prints salvos em {SAIDA}")


if __name__ == "__main__":
    main()
