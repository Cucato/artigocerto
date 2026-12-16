"""Indexação: Acervo → Trechos (chunking) → embeddings → nova Indexação (ADR 0004)."""

import json
from collections.abc import Callable
from dataclasses import asdict, dataclass, field

import psycopg
from pgvector.psycopg import register_vector
from psycopg.pq import TransactionStatus
from psycopg.rows import dict_row

from artigocerto.busca.chunking import (
    V1,
    ArtigoParaChunking,
    Chunking,
    ChunkingIngenuo,
    ChunkingPorArtigo,
    TrechoNovo,
    dividir_em_janelas,
    dividir_em_trechos,
)
from artigocerto.busca.embedding import Vetores, Vetorizador
from artigocerto.normas.modelos import Dispositivo, Situacao, TipoDispositivo

Divisor = Callable[[ArtigoParaChunking, Callable[[str], int], int, int], list[TrechoNovo]]
"""Chunking por artigo: (artigo, contar_tokens, limite_artigo, tamanho_janela) → Trechos."""


class TrechoInvalido(Exception):
    """O chunking devolveu um Trecho vazio, ou que cobre ou aponta algo fora do que recebeu."""


@dataclass(frozen=True)
class RelatorioIndexacao:
    indexacao_id: int
    artigos: int
    trechos: int


@dataclass
class _ArtigoDoAcervo:
    norma_id: int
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
    artigo_id_banco: int
    dispositivo_ids_banco: tuple[int, ...]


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
                    linha["norma_id"],
                    linha["nome_oficial"],
                    linha["apelido"],
                    dispositivo,
                    linha["id_banco"],
                )
            elif chave in artigos:
                artigos[chave].dispositivos.append(dispositivo)
                artigos[chave].ids_banco[dispositivo.id_local] = linha["id_banco"]
    return [a for a in artigos.values() if a.dispositivos]


def _validar(trecho: TrechoNovo, artigos: list[_ArtigoDoAcervo], onde: str) -> _TrechoValidado:
    """Confere o Trecho contra os artigos que o chunking recebeu e resolve os ids do banco.

    No chunking por artigo, `artigos` é só o artigo dividido, e o Trecho não precisa dizer o
    artigo. No ingênuo, são os da Norma, e o Trecho diz de qual deles é: um artigo que tenha
    algum Dispositivo coberto por ele.
    """
    if not trecho.texto.strip() or not trecho.dispositivos:
        raise TrechoInvalido(f"{onde}: Trecho vazio")
    cobriveis = {i: id_banco for a in artigos for i, id_banco in a.ids_banco.items()}
    fora = set(trecho.dispositivos) - set(cobriveis)
    if fora:
        raise TrechoInvalido(f"{onde}: Dispositivos de fora: {sorted(fora)}")
    por_id = {a.artigo.id_local: a for a in artigos}
    if trecho.artigo is None and len(artigos) == 1:
        artigo = artigos[0]
    elif trecho.artigo is not None and trecho.artigo in por_id:
        artigo = por_id[trecho.artigo]
    else:
        raise TrechoInvalido(f"{onde}: artigo do Trecho de fora: {trecho.artigo}")
    if not set(trecho.dispositivos) & set(artigo.ids_banco):
        raise TrechoInvalido(f"{onde}: o Trecho não cobre nada do artigo {trecho.artigo}")
    return _TrechoValidado(
        trecho, artigo.artigo_id_banco, tuple(cobriveis[i] for i in trecho.dispositivos)
    )


def _por_artigo(
    artigos: list[_ArtigoDoAcervo],
    vetorizador: Vetorizador,
    chunking: ChunkingPorArtigo,
    dividir: Divisor | None,
) -> list[_TrechoValidado]:
    def v1(
        artigo: ArtigoParaChunking, contar: Callable[[str], int], limite: int, janela: int
    ) -> list[TrechoNovo]:
        return dividir_em_trechos(artigo, contar, limite, janela, cabecalho=chunking.cabecalho)

    divisor = dividir or v1
    return [
        _validar(trecho, [artigo], artigo.artigo.id_local)
        for artigo in artigos
        for trecho in divisor(
            artigo.para_chunking(),
            vetorizador.contar_tokens,
            chunking.limite_artigo,
            chunking.tamanho_janela,
        )
    ]


def _em_janelas(
    artigos: list[_ArtigoDoAcervo], vetorizador: Vetorizador, chunking: ChunkingIngenuo
) -> list[_TrechoValidado]:
    """O ingênuo corta cada Norma inteira: uma janela nunca junta duas Normas."""
    normas: dict[int, list[_ArtigoDoAcervo]] = {}
    for artigo in artigos:
        normas.setdefault(artigo.norma_id, []).append(artigo)
    return [
        _validar(trecho, da_norma, da_norma[0].norma_apelido)
        for da_norma in normas.values()
        for trecho in dividir_em_janelas(
            [a.para_chunking() for a in da_norma],
            vetorizador.posicoes_dos_tokens,
            chunking.tamanho_janela,
            chunking.sobreposicao,
        )
    ]


def indexar(
    conexao: psycopg.Connection,
    vetorizador: Vetorizador,
    dividir: Divisor | None = None,
    ativar: bool = True,
    chunking: Chunking = V1,
) -> RelatorioIndexacao:
    """Gera uma nova Indexação e, com `ativar`, a põe no lugar da ativa.

    Sem `ativar`, a nova fica ao lado (ADR 0004): a API continua com a ativa, e a avaliação mede
    a nova pelo id, como nas comparações de modelos (#69) e de estratégias de chunking (#70).

    `chunking` é a estratégia, com os parâmetros que a Indexação registra. `dividir` troca a
    função do chunking por artigo por outra (os testes usam uma falsa); o ingênuo o ignora.

    A conexão precisa estar em autocommit: a escrita acontece numa única transação no fim, e o
    cálculo dos embeddings (lento) não pode segurar uma transação aberta antes dela.
    """
    if conexao.info.transaction_status is not TransactionStatus.IDLE or not conexao.autocommit:
        raise ValueError("indexar precisa de uma conexão em autocommit, fora de transação")
    register_vector(conexao)
    artigos = _artigos_do_acervo(conexao)
    if isinstance(chunking, ChunkingIngenuo):
        validados = _em_janelas(artigos, vetorizador, chunking)
    else:
        validados = _por_artigo(artigos, vetorizador, chunking, dividir)
    vetores = vetorizador.vetorizar_trechos([v.trecho.texto for v in validados])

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
                "estrategia": chunking.estrategia,
                "parametros": json.dumps(chunking.parametros),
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
                v.artigo_id_banco,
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
            (trecho_id, dispositivo_id)
            for trecho_id, v in zip(trecho_ids, validados, strict=True)
            for dispositivo_id in v.dispositivo_ids_banco
        ],
    )
