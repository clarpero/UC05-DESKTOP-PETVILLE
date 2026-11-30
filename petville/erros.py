"""Erros do PetVille.

A interface mostra a mensagem destes erros para quem está usando o sistema.
Qualquer outro erro é inesperado: vai para o arquivo petville.log.
"""


class ErroPetVille(Exception):
    """Base de todos os erros previstos do sistema."""


class ErroValidacao(ErroPetVille):
    """Dado digitado errado. `campo` diz qual campo a tela deve destacar."""

    def __init__(self, campo, mensagem):
        super().__init__(mensagem)
        self.campo = campo


class ErroRegra(ErroPetVille):
    """Ação que quebra uma regra de negócio (RN)."""


class ErroAcesso(ErroPetVille):
    """Login recusado ou ação sem permissão."""
