"""Montagem do prompt: Pergunta + Trechos recuperados → mensagens para o LLM.

Ponto de encaixe do núcleo do RAG: o Luan implementa (CLAUDE.md, "Regra de aprendizado").
Leia antes docs/conceitos/montagem-do-prompt.md.
"""

import math
from collections.abc import Callable, Sequence

from artigocerto.busca.modelos import TrechoRecuperado
from artigocerto.resposta.llm import Mensagem

ORCAMENTO_TOKENS_CONTEXTO = 3500


def estimar_tokens(texto: str) -> int:
    """Aproximação grosseira (~4 caracteres por token em português); troque se quiser."""
    return math.ceil(len(texto) / 4)


def montar_prompt(
    pergunta: str,
    trechos: Sequence[TrechoRecuperado],
    orcamento_tokens: int = ORCAMENTO_TOKENS_CONTEXTO,
    contar_tokens: Callable[[str], int] = estimar_tokens,
) -> list[Mensagem]:
    """Monta as mensagens enviadas ao LLM.

    Função pura (sem banco, sem rede). O que ela precisa garantir (issue #8):

    - Agrupa os Trechos por artigo: se várias janelas do mesmo artigo vieram, o artigo aparece
      uma vez, com o caput uma vez só e os Dispositivos em ordem.
    - Preenche no máximo `orcamento_tokens` de contexto, do artigo mais relevante (menor
      distância) para o menos relevante.
    - Rotula cada Dispositivo com o seu `id_citavel`, que é o que o LLM deve devolver nas
      Citações (ver `ESQUEMA_SAIDA_LLM`).
    - Delimita a Pergunta como dado, separada do contexto, nunca como instrução.
    - O prompt de sistema exige: responder só com base no contexto; citar pelos ids; marcar
      `encontrou: false` quando o contexto não responde; 2 a 5 frases em linguagem simples,
      tratando por "você"; não opinar sobre o caso concreto; nunca repetir nomes ou dados
      pessoais da Pergunta.

    Os `trechos` chegam ordenados do mais próximo ao mais distante da Pergunta.
    """
    raise NotImplementedError("montagem do prompt: issue #8, implementada pelo Luan")
