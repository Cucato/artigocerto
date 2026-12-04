"""Consultas da busca: Indexação ativa, similaridade (núcleo do RAG) e hidratação dos Trechos."""

from collections import defaultdict
from dataclasses import dataclass

from psycopg import AsyncConnection

from artigocerto.busca.embedding import Vetores
from artigocerto.busca.modelos import DispositivoRecuperado, TrechoRecuperado


@dataclass(frozen=True)
class IndexacaoAtiva:
    id: int
    dimensao: int


@dataclass(frozen=True)
class TrechoSimilar:
    trecho_id: int
    distancia: float


async def obter_indexacao_ativa(conexao: AsyncConnection) -> IndexacaoAtiva | None:
    cursor = await conexao.execute("SELECT id, dimensao FROM indexacao WHERE ativa")
    linha = await cursor.fetchone()
    return IndexacaoAtiva(*linha) if linha else None


async def buscar_similares(
    conexao: AsyncConnection,
    indexacao: IndexacaoAtiva,
    vetor_pergunta: Vetores,
    limite: int = 20,
) -> list[TrechoSimilar]:
    """Os `limite` Trechos da Indexação mais próximos da Pergunta, do mais próximo ao mais longe.

    Ponto de encaixe do núcleo do RAG (issue #6): o Luan escreve o SQL. Leia antes
    docs/conceitos/embeddings-e-cosseno.md e docs/conceitos/busca-exata.md.

    - Busca exata por distância de cosseno (sem índice vetorial na fase 1).
    - Só Trechos de `indexacao.id`.
    - A coluna `trecho.embedding` é `vector` sem dimensão (ADR 0004): a expressão de distância
      usa o cast para `vector(indexacao.dimensao)`, a mesma expressão que o índice HNSW da
      fase 2 vai usar.
    - `vetor_pergunta` é um vetor numpy normalizado; a conexão já tem o adaptador do pgvector
      registrado (`register_vector_async`), então ele pode ir direto como parâmetro.
    """
    raise NotImplementedError("consulta de similaridade: issue #6, implementada pelo Luan")


_HIDRATAR = """
SELECT t.id, n.nome_oficial, n.slug, a.id_local, a.rotulo, a.contexto,
       d.id_local, d.tipo, d.rotulo, d.texto_vigente, d.ordem
FROM trecho t
JOIN dispositivo a ON a.id = t.artigo_id
JOIN norma n ON n.id = a.norma_id
JOIN trecho_dispositivo td ON td.trecho_id = t.id
JOIN dispositivo d ON d.id = td.dispositivo_id
WHERE t.id = ANY(%s)
ORDER BY t.id, d.ordem
"""


async def hidratar_trechos(
    conexao: AsyncConnection, similares: list[TrechoSimilar]
) -> list[TrechoRecuperado]:
    """Monta os Trechos recuperados, com seus Dispositivos, na mesma ordem de `similares`."""
    cursor = await conexao.execute(_HIDRATAR, ([s.trecho_id for s in similares],))
    cabecalhos: dict[int, tuple[str, str, str, str]] = {}
    dispositivos: dict[int, list[DispositivoRecuperado]] = defaultdict(list)
    for (
        trecho_id,
        nome_oficial,
        slug,
        artigo_id_local,
        artigo_rotulo,
        contexto,
        id_local,
        tipo,
        rotulo,
        texto,
        ordem,
    ) in await cursor.fetchall():
        cabecalhos[trecho_id] = (nome_oficial, f"{slug}:{artigo_id_local}", artigo_rotulo, contexto)
        dispositivos[trecho_id].append(
            DispositivoRecuperado(f"{slug}:{id_local}", tipo, rotulo, texto, ordem)
        )
    return [
        TrechoRecuperado(
            trecho_id=s.trecho_id,
            norma_nome_oficial=cabecalhos[s.trecho_id][0],
            artigo_id_citavel=cabecalhos[s.trecho_id][1],
            artigo_rotulo=cabecalhos[s.trecho_id][2],
            contexto=cabecalhos[s.trecho_id][3],
            dispositivos=tuple(dispositivos[s.trecho_id]),
            distancia=s.distancia,
        )
        for s in similares
        if s.trecho_id in cabecalhos
    ]
