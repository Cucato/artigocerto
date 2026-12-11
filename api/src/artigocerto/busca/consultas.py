"""Consultas da busca: Indexação ativa, similaridade (núcleo do RAG) e hidratação dos Trechos."""

from collections import defaultdict
from dataclasses import dataclass

from psycopg import AsyncConnection, sql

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


# Busca exata: sem índice vetorial, o PostgreSQL calcula a distância para todo Trecho da
# Indexação e guarda só os `limite` menores (Seq Scan + top-N heapsort). A expressão
# `embedding::vector(N) <=> pergunta` e o filtro por Indexação são os mesmos do índice HNSW
# parcial da fase 2; com outra expressão, ele seria ignorado em silêncio.
_SIMILARES = sql.SQL("""
SELECT id, embedding::vector({dimensao}) <=> %(pergunta)s AS distancia
FROM trecho
WHERE indexacao_id = %(indexacao)s
ORDER BY distancia
LIMIT %(limite)s
""")


async def buscar_similares(
    conexao: AsyncConnection,
    indexacao: IndexacaoAtiva,
    vetor_pergunta: Vetores,
    limite: int = 20,
) -> list[TrechoSimilar]:
    """Os `limite` Trechos da Indexação mais próximos da Pergunta, do mais próximo ao mais longe.

    Núcleo do RAG (issue #6). Conceitos em docs/conceitos/embeddings-e-cosseno.md e
    docs/conceitos/busca-exata.md.

    - Busca exata por distância de cosseno (sem índice vetorial na fase 1).
    - Só Trechos de `indexacao.id`.
    - A coluna `trecho.embedding` é `vector` sem dimensão (ADR 0004): a expressão de distância
      usa o cast para `vector(indexacao.dimensao)`, a mesma expressão que o índice HNSW da
      fase 2 vai usar.
    - `vetor_pergunta` é um vetor numpy normalizado; a conexão já tem o adaptador do pgvector
      registrado (`register_vector_async`), então ele pode ir direto como parâmetro.
    """
    if vetor_pergunta.shape != (indexacao.dimensao,):
        # Pergunta vetorizada com outro modelo que o da Indexação: melhor falhar aqui, com
        # mensagem clara, que num erro de tipo do banco (ADR 0005).
        raise ValueError(
            f"vetor da Pergunta com forma {vetor_pergunta.shape}, "
            f"mas a Indexação {indexacao.id} tem dimensão {indexacao.dimensao}"
        )
    # A dimensão é um inteiro da própria Indexação; o modificador de tipo não aceita parâmetro.
    consulta = _SIMILARES.format(dimensao=sql.Literal(indexacao.dimensao))
    cursor = await conexao.execute(
        consulta,
        {"pergunta": vetor_pergunta, "indexacao": indexacao.id, "limite": limite},
    )
    return [TrechoSimilar(*linha) for linha in await cursor.fetchall()]


_HIDRATAR = """
SELECT t.id, n.urn, n.nome_oficial, n.slug, a.id_local, a.rotulo, a.contexto,
       d.id_local, d.tipo, d.rotulo, d.texto_vigente, d.ordem
FROM trecho t
JOIN dispositivo a ON a.id = t.artigo_id
JOIN norma n ON n.id = a.norma_id
JOIN trecho_dispositivo td ON td.trecho_id = t.id
JOIN dispositivo d ON d.id = td.dispositivo_id
WHERE t.id = ANY(%s)
ORDER BY t.id, d.ordem
"""


@dataclass(frozen=True)
class _Cabecalho:
    """O que um Trecho recuperado herda do seu artigo e da sua Norma."""

    norma_urn: str
    norma_nome_oficial: str
    artigo_id_citavel: str
    artigo_rotulo: str
    contexto: str


async def hidratar_trechos(
    conexao: AsyncConnection, similares: list[TrechoSimilar]
) -> list[TrechoRecuperado]:
    """Monta os Trechos recuperados, com seus Dispositivos, na mesma ordem de `similares`."""
    cursor = await conexao.execute(_HIDRATAR, ([s.trecho_id for s in similares],))
    cabecalhos: dict[int, _Cabecalho] = {}
    dispositivos: dict[int, list[DispositivoRecuperado]] = defaultdict(list)
    for (
        trecho_id,
        urn,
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
        cabecalhos[trecho_id] = _Cabecalho(
            urn, nome_oficial, f"{slug}:{artigo_id_local}", artigo_rotulo, contexto
        )
        dispositivos[trecho_id].append(
            DispositivoRecuperado(f"{slug}:{id_local}", tipo, rotulo, texto, ordem)
        )
    return [
        TrechoRecuperado(
            trecho_id=s.trecho_id,
            norma_urn=cabecalhos[s.trecho_id].norma_urn,
            norma_nome_oficial=cabecalhos[s.trecho_id].norma_nome_oficial,
            artigo_id_citavel=cabecalhos[s.trecho_id].artigo_id_citavel,
            artigo_rotulo=cabecalhos[s.trecho_id].artigo_rotulo,
            contexto=cabecalhos[s.trecho_id].contexto,
            dispositivos=tuple(dispositivos[s.trecho_id]),
            distancia=s.distancia,
        )
        for s in similares
        if s.trecho_id in cabecalhos
    ]
