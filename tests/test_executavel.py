"""Executável (PyInstaller): o que ele leva junto, onde ficam o .env e o log, e o --verificar.

Gerar o executável de verdade leva tempo e depende do sistema; aqui conferimos as peças
que fazem ele funcionar. A geração completa é feita pela tarefa "PetVille: gerar o
executável" (ferramentas/gerar_executavel.py), que já roda o --verificar no final.
"""

import importlib.util
import os
from pathlib import Path

import main
from petville import config, instalacao, recursos


def _gerar_executavel():
    caminho = config.RAIZ / "ferramentas" / "gerar_executavel.py"
    especificacao = importlib.util.spec_from_file_location("gerar_executavel", caminho)
    modulo = importlib.util.module_from_spec(especificacao)
    especificacao.loader.exec_module(modulo)
    return modulo


def test_no_executavel_o_env_e_o_log_ficam_ao_lado_do_exe(tmp_path):
    exe = tmp_path / "PetVille" / "PetVille.exe"
    assert config.pasta_do_programa(empacotado=True, executavel=str(exe)) == exe.parent
    assert config.pasta_do_programa(empacotado=False) == Path(main.__file__).resolve().parent
    assert config.ARQUIVO_LOG.parent == config.RAIZ


def test_executavel_leva_todos_os_arquivos_internos():
    origens = [config.RAIZ / origem for origem, _destino in recursos.DADOS_DO_EXECUTAVEL]
    assert all(origem.exists() for origem in origens)
    for nome, caminho in recursos.arquivos_internos().items():
        assert caminho.exists(), nome
        assert any(caminho == origem or origem in caminho.parents for origem in origens), nome


def test_destino_dentro_do_executavel_e_o_mesmo_caminho_do_projeto():
    """O código acha os arquivos pelo caminho do módulo; dentro do executável, a pasta é a mesma."""
    for origem, destino in recursos.DADOS_DO_EXECUTAVEL:
        caminho = Path(origem)
        esperado = caminho if (config.RAIZ / origem).is_dir() else caminho.parent
        assert Path(destino) == esperado


def test_opcoes_do_pyinstaller():
    gerar = _gerar_executavel()
    args = gerar.argumentos()
    assert {"--onefile", "--windowed"} <= set(args)
    assert Path(args[args.index("--icon") + 1]).exists()
    dados = [args[i + 1] for i, arg in enumerate(args) if arg == "--add-data"]
    assert len(dados) == len(recursos.DADOS_DO_EXECUTAVEL)
    assert all(os.pathsep in item for item in dados)
    assert "build" in Path(args[args.index("--specpath") + 1]).parts  # o .spec fica fora da raiz


def test_primeira_vez_no_executavel_cria_o_env_sem_o_exemplo(env_temporario, tmp_path, monkeypatch):
    """Ao lado do PetVille.exe não existe .env.example: o .env sai do modelo interno."""
    monkeypatch.setattr(config, "RAIZ", tmp_path)
    instalacao.salvar_conexao("root", "S3nha#forte")
    texto = env_temporario.read_text(encoding="utf-8")
    assert "PETVILLE_DB_HOST=localhost" in texto and "PETVILLE_DB_NOME=petville" in texto
    assert "PETVILLE_DB_SENHA=S3nha#forte" in texto


def test_verificar_acha_os_arquivos_e_nao_abre_janela(qapp, capsys):
    assert main.verificar() == 0
    saida = capsys.readouterr().out
    assert "FALTA" not in saida
    assert "Ícones .svg" in saida and "MySQL:" in saida
