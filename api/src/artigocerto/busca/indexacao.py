"""Indexação: Acervo → Trechos (chunking) → embeddings → nova Indexação (ADR 0004)."""

import json
from collections.abc import Callable
from dataclasses import asdict, dataclass, field

import psycopg
from pgvector.psycopg import register_vector
from psycopg.pq import TransactionStatus
from psycopg.rows import dict_row

from artigocerto.busca.chunking import (
    ESTRATEGIA,
    LIMITE_ARTIGO_TOKENS,
    TAMANHO_JANELA_TOKENS,
    ArtigoParaChunking,
    TrechoNovo,
    dividir_em_trechos,
)
from artigocerto.busca.embedding import Vetores, Vetorizador
from artigocerto.normas.modelos import Dispositivo, Situacao, TipoDispositivo

Divisor = Callable[[ArtigoParaChunking, Callable[[str], int], int, int], list[TrechoNovo]]


class TrechoInvalido(Exception):
    """O chunking devolveu um Trecho vazio ou que cobre algo além dos Dispositivos do artigo."""


@dataclass(frozen=True)
class RelatorioIndexacao:
    indexacao_id: int
    artigos: int
    trechos: int


@dataclass
class _ArtigoDoAcervo:
    norma_nome_oficial: str
    norma_apelido: str
    artigo: Dispositivo
    artigo_id_banco: int
    dispositivos: list[Dispositivo] = field(default_factory=list)
    ids_banco: dict[str, int] = field(default_factory=dict)
    """id_local → id no banco, só dos Dispositivos que um Trecho pode cobrir (não o artigo)."""

    def para_chunking(self) -> ArtigoParaChunking:
        return ArtigoParaChunking(
            self.norma_nome_oficial, self.norma_apelido, self.artigo, tuple(self.dispositivos)
        )


@dataclass(frozen=True)
class _TrechoValidado:
    trecho: TrechoNovo
    artigo: _ArtigoDoAcervo


_DISPOSITIVOS_VIGENTES = """
SELECT n.id AS norma_id, n.nome_oficial, n.apelido, d.id AS id_banco, d.id_local, d.tipo,
       d.rotulo, d.texto_vigente, d.situacao, d.ordem, d.contexto, d.pai, d.artigo,
       d.notas_alteracao
FROM dispositivo d
JOIN norma n ON n.id = d.norma_id
WHERE d.situacao = 'vigente'
ORDER BY n.id, d.ordem
"""


def _artigos_do_acervo(conexao: psycopg.Connection) -> list[_ArtigoDoAcervo]:
    """Cada artigo vigente com seus Dispositivos vigentes, em ordem de leitura."""
    artigos: dict[tuple[int, str], _ArtigoDoAcervo] = {}
    with conexao.cursor(row_factory=dict_row) as cursor:
        for linha in cursor.execute(_DISPOSITIVOS_VIGENTES):
            dispositivo = Dispositivo(
                id_local=linha["id_local"],
                tipo=TipoDispositivo(linha["tipo"]),
                rotulo=linha["rotulo"],
                texto_vigente=linha["texto_vigente"],
                situacao=Situacao(linha["situacao"]),
                ordem=linha["ordem"],
                contexto=linha["contexto"],
                pai=linha["pai"],
                artigo=linha["artigo"],
                notas_alteracao=linha["notas_alteracao"],
            )
            chave = (linha["norma_id"], linha["artigo"])
            if dispositivo.tipo is TipoDispositivo.ARTIGO:
                artigos[chave] = _ArtigoDoAcervo(
                    linha["nome_oficial"], linha["apelido"], dispositivo, linha["id_banco"]
                )
            elif chave in artigos:
                artigos[chave].dispositivos.append(dispositivo)
                artigos[chave].ids_banco[dispositivo.id_local] = linha["id_banco"]
    return [a for a in artigos.values() if a.dispositivos]


def _validar(trecho: TrechoNovo, artigo: _ArtigoDoAcervo) -> None:
    if not trecho.texto.strip() or not trecho.dispositivos:
        raise TrechoInvalido(f"{artigo.artigo.id_local}: Trecho vazio")
    fora = set(trecho.dispositivos) - set(artigo.ids_banco)
    if fora:
        raise TrechoInvalido(f"{artigo.artigo.id_local}: Dispositivos de fora: {sorted(fora)}")


def indexar(
    conexao: psycopg.Connection,
    vetorizador: Vetorizador,
    dividir: Divisor = dividir_em_trechos,
    limite_artigo: int = LIMITE_ARTIGO_TOKENS,
    tamanho_janela: int = TAMANHO_JANELA_TOKENS,
    ativar: bool = True,
) -> RelatorioIndexacao:
    """Gera uma nova Indexação e, com `ativar`, a põe no lugar da ativa.

    Sem `ativar`, a nova fica ao lado (ADR 0004): a API continua com a ativa, e a avaliação mede
    a nova pelo id, como na comparação de modelos (#69).

    A conexão precisa estar em autocommit: a escrita acontece numa única transação no fim, e o
    cálculo dos embeddings (lento) não pode segurar uma transação aberta antes dela.
    """
    if conexao.info.transaction_status is not TransactionStatus.IDLE or not conexao.autocommit:
        raise ValueError("indexar precisa de uma conexão em autocommit, fora de transação")
    register_vector(conexao)
    artigos = _artigos_do_acervo(conexao)
    validados: list[_TrechoValidado] = []
    for artigo in artigos:
        for trecho in dividir(
            artigo.para_chunking(), vetorizador.contar_tokens, limite_artigo, tamanho_janela
        ):
            _validar(trecho, artigo)
            validados.append(_TrechoValidado(trecho, artigo))
    vetores = vetorizador.vetorizar_trechos([v.trecho.texto for v in validados])

    parametros = {"limite_artigo": limite_artigo, "tamanho_janela": tamanho_janela}
    with conexao.transaction(), conexao.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO indexacao (modelo, runtime, arquivo_modelo, hash_modelo, prompt_pergunta,
                                   prompt_trecho, dimensao, estrategia_chunking, parametros)
            VALUES (%(modelo)s, %(runtime)s, %(arquivo)s, %(hash)s, %(prompt_pergunta)s,
                    %(prompt_trecho)s, %(dimensao)s, %(estrategia)s, %(parametros)s)
            RETURNING id
            """,
            {
                **asdict(vetorizador.identidade),
                "estrategia": ESTRATEGIA,
                "parametros": json.dumps(parametros),
            },
        )
        indexacao_id = cursor.fetchone()[0]  # type: ignore[index]
        if validados:
            _inserir_trechos(cursor, indexacao_id, validados, vetores, vetorizador)
        if ativar:
            cursor.execute("UPDATE indexacao SET ativa = false WHERE ativa")
            cursor.execute("UPDATE indexacao SET ativa = true WHERE id = %s", (indexacao_id,))
    return RelatorioIndexacao(indexacao_id, len(artigos), len(validados))


def _inserir_trechos(
    cursor: psycopg.Cursor,
    indexacao_id: int,
    validados: list[_TrechoValidado],
    vetores: Vetores,
    vetorizador: Vetorizador,
) -> None:
    cursor.executemany(
        """
        INSERT INTO trecho (indexacao_id, artigo_id, texto, tokens, embedding)
        VALUES (%s, %s, %s, %s, %s) RETURNING id
        """,
        [
            (
                indexacao_id,
                v.artigo.artigo_id_banco,
                v.trecho.texto,
                vetorizador.contar_tokens(v.trecho.texto),
                vetor,
            )
            for v, vetor in zip(validados, vetores, strict=True)
        ],
        returning=True,
    )
    trecho_ids = []
    while True:
        trecho_ids.append(cursor.fetchone()[0])  # type: ignore[index]
        if not cursor.nextset():
            break
    cursor.executemany(
        "INSERT INTO trecho_dispositivo (trecho_id, dispositivo_id) VALUES (%s, %s)",
        [
            (trecho_id, v.artigo.ids_banco[id_local])
            for trecho_id, v in zip(trecho_ids, validados, strict=True)
            for id_local in v.trecho.dispositivos
        ],
    )
