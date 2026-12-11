from typing import Literal

from pydantic import BaseModel

MENSAGEM_RECUSA = (
    "Não encontrei base nas normas que o ArtigoCerto conhece para responder isso. "
    "Assuntos de leis estaduais ou municipais não estão incluídos."
)
LINK_ACERVO = "/acervo"


class Recusa(BaseModel):
    """O que o ArtigoCerto devolve quando não há Citação válida para a Pergunta."""

    tipo: Literal["recusa"] = "recusa"
    mensagem: str = MENSAGEM_RECUSA
    link_acervo: str = LINK_ACERVO
    tem_trecho_maria_da_penha: bool
    """Algum Trecho recuperado é da Lei Maria da Penha: a tela mostra os canais de ajuda."""
