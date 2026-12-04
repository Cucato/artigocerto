"""Chunking: os Dispositivos vigentes de um artigo → Trechos para a busca por similaridade.

Ponto de encaixe do núcleo do RAG: o Luan implementa (CLAUDE.md, "Regra de aprendizado").
Leia antes docs/conceitos/chunking.md.
"""

from collections.abc import Callable
from dataclasses import dataclass

from artigocerto.normas.modelos import Dispositivo

ESTRATEGIA = "v1"
LIMITE_ARTIGO_TOKENS = 800
TAMANHO_JANELA_TOKENS = 400


@dataclass(frozen=True)
class ArtigoParaChunking:
    norma_nome_oficial: str
    norma_apelido: str
    """Ex.: "CDC". Só para o cabeçalho do Trecho, que ajuda a busca a casar o nome popular."""
    artigo: Dispositivo
    """O Dispositivo do tipo artigo (rótulo "Art. 49.", contexto hierárquico)."""
    dispositivos: tuple[Dispositivo, ...]
    """Os Dispositivos vigentes do artigo, em ordem de leitura, começando pelo caput."""


@dataclass(frozen=True)
class TrechoNovo:
    texto: str
    """O texto que vai para o embedding (com o cabeçalho de contexto)."""
    dispositivos: tuple[str, ...]
    """Os `id_local` dos Dispositivos que este Trecho cobre."""


def dividir_em_trechos(
    artigo: ArtigoParaChunking,
    contar_tokens: Callable[[str], int],
    limite_artigo: int = LIMITE_ARTIGO_TOKENS,
    tamanho_janela: int = TAMANHO_JANELA_TOKENS,
) -> list[TrechoNovo]:
    """Divide um artigo em Trechos (chunking v1, issue #5).

    O que precisa garantir:

    - Um Trecho por artigo quando o artigo cabe em `limite_artigo` tokens.
    - Artigos maiores viram janelas de Dispositivos consecutivos de até ~`tamanho_janela`
      tokens, cada uma começando pelo caput.
    - Nunca corta um Dispositivo; um inciso com suas alíneas é indivisível.
    - Cabeçalho de contexto no início do texto (Norma › hierarquia › artigo).
    - Cada Trecho informa os Dispositivos que cobre (`id_local`), porque é isso que permite
      validar as Citações.

    `contar_tokens` conta tokens no tokenizer do modelo de embedding (`Embedder.contar_tokens`).
    """
    raise NotImplementedError("chunking v1: issue #5, implementado pelo Luan")
