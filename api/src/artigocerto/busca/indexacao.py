"""Indexação: Acervo → Trechos (chunking) → embeddings → nova Indexação ativa (ADR 0004)."""

import json
from collections.abc import Callable
from dataclasses import asdict, dataclass

import psycopg
from pgvector.psycopg import register_vector

from artigocerto.busca.chunking import (
    ESTRATEGIA,
    LIMITE_ARTIGO_TOKENS,
    TAMANHO_JANELA_TOKENS,
    ArtigoParaChunking,
    TrechoNovo,
    dividir_em_trechos,
)
from artigocerto.busca.embedding import Vetorizador
from artigocerto.normas.modelos import Dispositivo, Situacao, TipoDispositivo

Divisor = Callable[[ArtigoParaChunking, Callable[[str], int], int, int], list[TrechoNovo]]


class TrechoInvalido(Exception):
    """O chunking devolveu um Trecho vazio ou que cobre Dispositivos de fora do artigo."""


@dataclass(frozen=True)
class RelatorioIndexacao:
    indexacao_id: int
    artigos: int
    trechos: int


_DISPOSITIVOS_VIGENTES = """
SELECT n.id, n.nome_oficial, d.id, d.id_local, d.tipo, d.rotulo, d.texto_vigente, d.situacao,
       d.ordem, d.contexto, d.pai, d.artigo, d.notas_alteracao
FROM dispositivo d
JOIN norma n ON n.id = d.norma_id
WHERE d.situacao = 'vigente'
ORDER BY n.id, d.ordem
"""


def _artigos_do_acervo(
    conexao: psycopg.Connection,
) -> list[tuple[ArtigoParaChunking, dict[str, int]]]:
    """Cada artigo vigente com seus Dispositivos vigentes e o id no banco de cada um."""
    artigos: dict[tuple[int, str], tuple[str, Dispositivo, list[Dispositivo], dict[str, int]]] = {}
    for linha in conexao.execute(_DISPOSITIVOS_VIGENTES).fetchall():
        norma_id, nome_oficial, id_banco, id_local, tipo, rotulo, texto = linha[:7]
        situacao, ordem, contexto, pai, artigo, notas = linha[7:]
        dispositivo = Dispositivo(
            id_local=id_local,
            tipo=TipoDispositivo(tipo),
            rotulo=rotulo,
            texto_vigente=texto,
            situacao=Situacao(situacao),
            ordem=ordem,
            contexto=contexto,
            pai=pai,
            artigo=artigo,
            notas_alteracao=notas,
        )
        chave = (norma_id, artigo)
        if dispositivo.tipo is TipoDispositivo.ARTIGO:
            artigos[chave] = (nome_oficial, dispositivo, [], {id_local: id_banco})
        elif chave in artigos:
            artigos[chave][2].append(dispositivo)
            artigos[chave][3][id_local] = id_banco
    return [
        (ArtigoParaChunking(nome, artigo, tuple(filhos)), ids)
        for nome, artigo, filhos, ids in artigos.values()
        if filhos
    ]


def indexar(
    conexao: psycopg.Connection,
    vetorizador: Vetorizador,
    dividir: Divisor = dividir_em_trechos,
    limite_artigo: int = LIMITE_ARTIGO_TOKENS,
    tamanho_janela: int = TAMANHO_JANELA_TOKENS,
) -> RelatorioIndexacao:
    register_vector(conexao)
    artigos = _artigos_do_acervo(conexao)
    novos: list[tuple[TrechoNovo, dict[str, int], str]] = []
    for artigo, ids in artigos:
        for trecho in dividir(artigo, vetorizador.contar_tokens, limite_artigo, tamanho_janela):
            if not trecho.texto.strip() or not trecho.dispositivos:
                raise TrechoInvalido(f"{artigo.artigo.id_local}: Trecho vazio")
            fora = set(trecho.dispositivos) - set(ids)
            if fora:
                raise TrechoInvalido(f"{artigo.artigo.id_local}: Dispositivos de fora: {fora}")
            novos.append((trecho, ids, artigo.artigo.id_local))
    vetores = vetorizador.vetorizar_trechos([t.texto for t, _, _ in novos])

    identidade = vetorizador.identidade
    parametros = {"limite_artigo": limite_artigo, "tamanho_janela": tamanho_janela}
    with conexao.transaction():
        (indexacao_id,) = conexao.execute(  # type: ignore[misc]
            """
            INSERT INTO indexacao (modelo, runtime, arquivo_modelo, hash_modelo, prompt_pergunta,
                                   prompt_trecho, dimensao, estrategia_chunking, parametros)
            VALUES (%(modelo)s, %(runtime)s, %(arquivo)s, %(hash)s, %(prompt_pergunta)s,
                    %(prompt_trecho)s, %(dimensao)s, %(estrategia)s, %(parametros)s)
            RETURNING id
            """,
            {**asdict(identidade), "estrategia": ESTRATEGIA, "parametros": json.dumps(parametros)},
        ).fetchone()
        for (trecho, ids, artigo_id_local), vetor in zip(novos, vetores, strict=True):
            (trecho_id,) = conexao.execute(  # type: ignore[misc]
                """
                INSERT INTO trecho (indexacao_id, artigo_id, texto, tokens, embedding)
                VALUES (%s, %s, %s, %s, %s) RETURNING id
                """,
                (
                    indexacao_id,
                    ids[artigo_id_local],
                    trecho.texto,
                    vetorizador.contar_tokens(trecho.texto),
                    vetor,
                ),
            ).fetchone()
            with conexao.cursor() as cursor:
                cursor.executemany(
                    "INSERT INTO trecho_dispositivo (trecho_id, dispositivo_id) VALUES (%s, %s)",
                    [(trecho_id, ids[id_local]) for id_local in trecho.dispositivos],
                )
        conexao.execute("UPDATE indexacao SET ativa = false WHERE ativa")
        conexao.execute("UPDATE indexacao SET ativa = true WHERE id = %s", (indexacao_id,))
    return RelatorioIndexacao(indexacao_id, len(artigos), len(novos))
