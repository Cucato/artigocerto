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


def nome_do_indice_hnsw(indexacao_id: int) -> str:
    return f"trecho_hnsw_indexacao_{indexacao_id}"


# Busca exata: sem índice vetorial, o PostgreSQL calcula a distância para todo Trecho da
# Indexação e guarda só os `limite` menores (top-N heapsort). A #72 mediu o índice HNSW e
# decidiu ficar com ela (ADR 0007, docs/conceitos/hnsw.md).
#
# A consulta continua pronta para o índice: a expressão `embedding::vector(N)` e o filtro
# `indexacao_id = X` são os mesmos do `CREATE INDEX` abaixo. O PostgreSQL só usa um índice de
# expressão quando a consulta escreve a mesma expressão, e só usa um índice parcial quando
# prova que o filtro da consulta é o do índice. Por isso os dois entram como literais, nunca
# como parâmetro: num plano genérico (consulta preparada), `indexacao_id = $1` não prova nada,
# e o índice seria ignorado em silêncio.
_SIMILARES = sql.SQL("""
SELECT id, embedding::vector({dimensao}) <=> %(pergunta)s AS distancia
FROM trecho
WHERE indexacao_id = {indexacao}
ORDER BY distancia
LIMIT %(limite)s
""")

_INDICE_HNSW = sql.SQL("""
CREATE INDEX {nome} ON trecho
USING hnsw ((embedding::vector({dimensao})) vector_cosine_ops)
WITH (m = {m}, ef_construction = {ef_construction})
WHERE indexacao_id = {indexacao}
""")


def consulta_de_similares(indexacao: IndexacaoAtiva) -> sql.Composed:
    """A consulta de `buscar_similares`, com os parâmetros `pergunta` e `limite`."""
    # Inteiros da própria Indexação: o modificador de tipo não aceita parâmetro, e o filtro
    # precisa ser literal para casar com o índice parcial (ver o comentário acima).
    return _SIMILARES.format(
        dimensao=sql.Literal(indexacao.dimensao), indexacao=sql.Literal(indexacao.id)
    )


def comando_do_indice_hnsw(indexacao: IndexacaoAtiva, m: int, ef_construction: int) -> sql.Composed:
    """O `CREATE INDEX` do HNSW parcial de uma Indexação, com a expressão da consulta.

    A API não tem esse índice (ADR 0007); o `medir-hnsw` o constrói numa transação desfeita.
    """
    return _INDICE_HNSW.format(
        nome=sql.Identifier(nome_do_indice_hnsw(indexacao.id)),
        dimensao=sql.Literal(indexacao.dimensao),
        m=sql.Literal(m),
        ef_construction=sql.Literal(ef_construction),
        indexacao=sql.Literal(indexacao.id),
    )


def _conferir_dimensao(indexacao: IndexacaoAtiva, vetor_pergunta: Vetores) -> None:
    if vetor_pergunta.shape != (indexacao.dimensao,):
        # Pergunta vetorizada com outro modelo que o da Indexação: melhor falhar aqui, com
        # mensagem clara, que num erro de tipo do banco (ADR 0005).
        raise ValueError(
            f"vetor da Pergunta com forma {vetor_pergunta.shape}, "
            f"mas a Indexação {indexacao.id} tem dimensão {indexacao.dimensao}"
        )


async def buscar_similares(
    conexao: AsyncConnection,
    indexacao: IndexacaoAtiva,
    vetor_pergunta: Vetores,
    limite: int = 20,
) -> list[TrechoSimilar]:
    """Os `limite` Trechos da Indexação mais próximos da Pergunta, do mais próximo ao mais longe.

    Núcleo do RAG (issue #6). Conceitos em docs/conceitos/embeddings-e-cosseno.md,
    docs/conceitos/busca-exata.md e docs/conceitos/hnsw.md.

    - Busca exata por distância de cosseno: a #72 mediu o HNSW e ficou com ela (ADR 0007).
    - Só Trechos de `indexacao.id`.
    - A coluna `trecho.embedding` é `vector` sem dimensão (ADR 0004): a expressão de distância
      usa o cast para `vector(indexacao.dimensao)`, a mesma expressão do índice HNSW parcial
      de `comando_do_indice_hnsw`.
    - `vetor_pergunta` é um vetor numpy normalizado; a conexão já tem o adaptador do pgvector
      registrado (`register_vector_async`), então ele pode ir direto como parâmetro.
    """
    _conferir_dimensao(indexacao, vetor_pergunta)
    cursor = await conexao.execute(
        consulta_de_similares(indexacao), {"pergunta": vetor_pergunta, "limite": limite}
    )
    return [TrechoSimilar(*linha) for linha in await cursor.fetchall()]


# Busca léxica (#107), medida contra a vetorial (docs/conceitos/busca-lexica-e-rrf.md).
#
# - O `tsvector` é calculado na própria consulta, sem coluna nem índice: o experimento não muda o
#   esquema. Com 4.739 Trechos, acrescenta uns 500 ms à busca; numa coluna gerada com índice
#   GIN, a mesma consulta leva uns 20 ms (ADR 0011).
# - A consulta é o OU dos lexemas da Pergunta (seção 3): o `plainto_tsquery` normaliza e tira as
#   palavras vazias, e a troca de ' & ' por ' | ' no texto dele só troca os operadores, porque
#   cada lexema vem entre aspas e nenhum tem espaço. O E de todos os termos de uma Pergunta longa
#   não casaria nenhum Trecho.
# - A ordem é o `ts_rank` com a normalização 1 (divide por 1 + log do tamanho do Trecho), sem IDF:
#   não é BM25 (seção 4). O id desfaz o empate, para a lista ser sempre a mesma.
# - Cada Trecho sai com a distância vetorial até a Pergunta, para o corte de similaridade valer
#   também para ele (seção 6). Dimensão e Indexação são literais, como em `_SIMILARES`.
_LEXICOS = sql.SQL("""
WITH consulta AS (
    SELECT replace(plainto_tsquery('portuguese', %(texto)s)::text, ' & ', ' | ')::tsquery AS q
)
SELECT t.id, t.embedding::vector({dimensao}) <=> %(pergunta)s AS distancia
FROM trecho t
CROSS JOIN consulta
CROSS JOIN LATERAL to_tsvector('portuguese', t.texto) AS documento
WHERE t.indexacao_id = {indexacao} AND documento @@ consulta.q
ORDER BY ts_rank(documento, consulta.q, 1) DESC, t.id
LIMIT %(limite)s
""")


async def buscar_lexicos(
    conexao: AsyncConnection,
    indexacao: IndexacaoAtiva,
    texto_pergunta: str,
    vetor_pergunta: Vetores,
    limite: int = 20,
) -> list[TrechoSimilar]:
    """Os `limite` Trechos da Indexação com mais palavras da Pergunta, do mais ao menos relevante.

    Núcleo do RAG (#107). Conceito em docs/conceitos/busca-lexica-e-rrf.md.

    - Palavras pela configuração `portuguese` do PostgreSQL: minúsculas, sem palavras vazias e
      reduzidas ao radical. Junta flexões ("fiadores" e "fiador"), não sinônimos.
    - Uma Pergunta sem nenhuma palavra do Acervo, ou só com palavras vazias, dá uma lista vazia,
      sem erro (o PostgreSQL só avisa, num NOTICE, que a consulta ficou vazia).
    - A `distancia` de cada Trecho é a de cosseno até `vetor_pergunta`, como em
      `buscar_similares`; a ordem não é por ela.
    """
    _conferir_dimensao(indexacao, vetor_pergunta)
    consulta = _LEXICOS.format(
        dimensao=sql.Literal(indexacao.dimensao), indexacao=sql.Literal(indexacao.id)
    )
    cursor = await conexao.execute(
        consulta, {"texto": texto_pergunta, "pergunta": vetor_pergunta, "limite": limite}
    )
    return [TrechoSimilar(*linha) for linha in await cursor.fetchall()]


# Reescrita da Pergunta (#108): o corte vale pela distância até a Pergunta original, também para
# os Trechos que a busca achou com o texto reescrito (docs/conceitos/reescrita-da-pergunta.md,
# seção 6). Dimensão e Indexação são literais, como em `_SIMILARES`.
_DISTANCIAS = sql.SQL("""
SELECT id, embedding::vector({dimensao}) <=> %(pergunta)s AS distancia
FROM trecho
WHERE indexacao_id = {indexacao} AND id = ANY(%(ids)s)
""")


async def distancias_ate(
    conexao: AsyncConnection,
    indexacao: IndexacaoAtiva,
    vetor_pergunta: Vetores,
    trechos: list[TrechoSimilar],
) -> list[TrechoSimilar]:
    """Os mesmos Trechos, na mesma ordem, com a distância de cosseno até `vetor_pergunta`.

    Um Trecho que não é da Indexação é erro de quem chama: `ValueError`.
    """
    _conferir_dimensao(indexacao, vetor_pergunta)
    if not trechos:
        return []
    consulta = _DISTANCIAS.format(
        dimensao=sql.Literal(indexacao.dimensao), indexacao=sql.Literal(indexacao.id)
    )
    cursor = await conexao.execute(
        consulta, {"pergunta": vetor_pergunta, "ids": [t.trecho_id for t in trechos]}
    )
    distancias: dict[int, float] = dict(await cursor.fetchall())
    if faltam := [t.trecho_id for t in trechos if t.trecho_id not in distancias]:
        raise ValueError(f"Trechos fora da Indexação {indexacao.id}: {faltam}")
    return [TrechoSimilar(t.trecho_id, distancias[t.trecho_id]) for t in trechos]


@dataclass(frozen=True)
class TextoDoTrecho:
    """O que o reranker lê de um Trecho (#109)."""

    artigo_id: int
    texto: str
    """O texto gravado na Indexação, com o cabeçalho: o mesmo que foi vetorizado."""


async def textos_dos_trechos(conexao: AsyncConnection, ids: list[int]) -> dict[int, TextoDoTrecho]:
    """O texto e o artigo de cada Trecho, pelo id; um id que não existe fica de fora."""
    cursor = await conexao.execute(
        "SELECT id, artigo_id, texto FROM trecho WHERE id = ANY(%s)", (ids,)
    )
    return {
        trecho_id: TextoDoTrecho(artigo_id, texto)
        for trecho_id, artigo_id, texto in await cursor.fetchall()
    }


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
