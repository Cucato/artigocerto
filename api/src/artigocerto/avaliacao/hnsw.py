"""O índice HNSW contra a busca exata: recall@20 e latência por `ef_search` (issue #72).

Núcleo do RAG (CLAUDE.md, "Regra de aprendizado"); o conceito está em docs/conceitos/hnsw.md e
a decisão, no ADR 0007.
"""

import json
import re
import time
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from datetime import datetime
from enum import StrEnum
from pathlib import Path

from psycopg import AsyncConnection, sql

from artigocerto.avaliacao.consultas import DescricaoDaIndexacao
from artigocerto.avaliacao.metricas import percentil
from artigocerto.avaliacao.relatorio import (
    ResultadoJaExiste,
    descrever_chunking,
    formatar_distancia,
)
from artigocerto.busca.consultas import (
    IndexacaoAtiva,
    TrechoSimilar,
    buscar_similares,
    comando_do_indice_hnsw,
    consulta_de_similares,
    nome_do_indice_hnsw,
)
from artigocerto.busca.embedding import Vetores

M = 16
"""Vizinhos por nó do grafo HNSW: o padrão do pgvector."""
EF_CONSTRUCTION = 64
"""Candidatos examinados ao ligar cada Trecho no grafo, na construção: o padrão do pgvector."""
EF_SEARCH_PADRAO = 40
"""O `hnsw.ef_search` do pgvector quando ninguém o muda."""
MAXIMO_EF_SEARCH = 1000
"""O maior `hnsw.ef_search` que o pgvector aceita."""

TOLERANCIA_EMPATE = 1e-6
"""Dois Trechos a menos que isto de distância um do outro estão empatados."""

ARQUIVO_JSON = "hnsw.json"
ARQUIVO_MD = "hnsw.md"


def recall_contra_exata(
    exatos: Sequence[TrechoSimilar], aproximados: Sequence[TrechoSimilar]
) -> float | None:
    """Fração dos Trechos da busca exata que a busca aproximada também devolveu.

    - O denominador é o que a busca exata devolveu: numa Indexação com menos Trechos que o
      limite, são todos eles. Sem nenhum, não há o que medir (None).
    - Um Trecho aproximado fora da lista exata conta como achado se empata com o último dela:
      com dois Trechos à mesma distância na fronteira, qualquer um dos dois está certo. Mas só
      no lugar de um Trecho empatado que o HNSW deixou de fora: um empate não cobre a falta de
      um Trecho mais próximo.
    - Se o HNSW devolve menos Trechos que a busca exata, os que faltam contam como perdidos.
    """
    if not exatos:
        return None
    fronteira = exatos[-1].distancia

    def empata(trecho: TrechoSimilar) -> bool:
        return abs(trecho.distancia - fronteira) <= TOLERANCIA_EMPATE

    ids_exatos = {e.trecho_id for e in exatos}
    devolvidos = aproximados[: len(exatos)]
    ids_devolvidos = {a.trecho_id for a in devolvidos}
    em_comum = len(ids_exatos & ids_devolvidos)
    empatados_a_mais = sum(1 for a in devolvidos if a.trecho_id not in ids_exatos and empata(a))
    empatados_perdidos = sum(1 for e in exatos if e.trecho_id not in ids_devolvidos and empata(e))
    return (em_comum + min(empatados_a_mais, empatados_perdidos)) / len(exatos)


class Plano(StrEnum):
    """Como a medição deixa o PostgreSQL escolher o caminho da consulta."""

    EXATA = "exata"
    """Índices desligados (`enable_indexscan = off`): a busca exata, a referência.

    O plano troca o `Index Scan` em `trecho_por_indexacao` da API por um `Bitmap Heap Scan` no
    mesmo índice: os mesmos Trechos, a mesma conta de distâncias."""
    HNSW = "hnsw"
    """Ordenação desligada (`enable_sort = off`): o único plano que não ordena é o do HNSW."""
    PLANEJADOR = "planejador"
    """Nada forçado: o que o planejador escolheria, pelo custo, se a API tivesse o índice."""


_FORCAR = {
    Plano.EXATA: "SET LOCAL enable_indexscan = off",
    Plano.HNSW: "SET LOCAL enable_sort = off",
    # Um SET sem efeito, para pagar as mesmas idas e voltas ao banco que os outros dois.
    Plano.PLANEJADOR: "SET LOCAL enable_sort = on",
}


@dataclass(frozen=True)
class Variante:
    plano: Plano
    ef_search: int | None
    """None na busca exata, que não usa lista de candidatos."""

    @property
    def rotulo(self) -> str:
        return self.plano.value if self.ef_search is None else f"{self.plano}-{self.ef_search}"


@dataclass(frozen=True)
class LinhaDaMedicao:
    plano: Plano
    ef_search: int | None
    recall_medio: float | None
    """None na busca exata: ela é a referência."""
    recall_minimo: float | None
    perguntas_completas: int | None
    """Perguntas em que a variante devolveu todos os Trechos da busca exata."""
    latencia_p50_ms: float
    latencia_p95_ms: float


@dataclass(frozen=True)
class MedidaDoBanco:
    """O que `medir_hnsw` mede no banco."""

    trechos: int
    m: int
    ef_construction: int
    construcao_s: float
    """Quanto o `CREATE INDEX` levou, dentro da transação desfeita no fim."""
    tamanho_indice_bytes: int
    planos: dict[str, str]
    """`Plano` → EXPLAIN ANALYZE da consulta da API, com o `ef_search` padrão do pgvector."""
    linhas: list[LinhaDaMedicao]
    """A busca exata, o HNSW forçado com cada `ef_search` e, por último, o planejador."""
    recalls: dict[str, list[float | None]]
    """Rótulo da variante (`hnsw-40`) → recall@limite de cada Pergunta, na ordem dos vetores."""


@dataclass(frozen=True)
class MedicaoDoHnsw:
    """Uma execução do `medir-hnsw`: a medida e o que identifica o que foi medido."""

    quando: datetime
    conjunto: str
    hash_conjunto: str
    perguntas: list[str]
    """Ids das Perguntas, na ordem de `medida.recalls`."""
    indexacao: DescricaoDaIndexacao
    limite: int
    repeticoes: int
    condicoes: dict[str, str]
    """Onde a latência foi medida: CPUs, sistema, versões do PostgreSQL e do pgvector."""
    medida: MedidaDoBanco


async def _configurar(conexao: AsyncConnection, plano: Plano, ef_search: int) -> None:
    await conexao.execute(_FORCAR[plano])
    await conexao.execute(sql.SQL("SET LOCAL hnsw.ef_search = {}").format(sql.Literal(ef_search)))
    # Ligada, a varredura iterativa (pgvector 0.8) passaria do `ef_search` que se quer medir.
    await conexao.execute("SET LOCAL hnsw.iterative_scan = off")


async def _buscar(
    conexao: AsyncConnection,
    indexacao: IndexacaoAtiva,
    vetor: Vetores,
    limite: int,
    variante: Variante,
) -> tuple[list[TrechoSimilar], float]:
    """A consulta da API (`buscar_similares`) com o plano e o `ef_search` da variante, e quanto
    ela levou, em ms.

    Os `SET LOCAL` vivem num savepoint desfeito no fim: a próxima variante começa do zero. O
    cronômetro só pega a consulta, sem o savepoint e os `SET`.
    """
    async with conexao.transaction(force_rollback=True):
        await _configurar(conexao, variante.plano, variante.ef_search or EF_SEARCH_PADRAO)
        inicio = time.perf_counter()
        similares = await buscar_similares(conexao, indexacao, vetor, limite)
        return similares, (time.perf_counter() - inicio) * 1000


_VETOR_NO_PLANO = re.compile(r"'\[[^\]]*\]'::vector")


async def _plano(
    conexao: AsyncConnection, indexacao: IndexacaoAtiva, vetor: Vetores, limite: int, plano: Plano
) -> str:
    """O EXPLAIN ANALYZE da consulta da API, sem os números do vetor da Pergunta."""
    async with conexao.transaction(force_rollback=True):
        await _configurar(conexao, plano, EF_SEARCH_PADRAO)
        cursor = await conexao.execute(
            sql.SQL("EXPLAIN ANALYZE ") + consulta_de_similares(indexacao),
            {"pergunta": vetor, "limite": limite},
        )
        linhas = [str(linha[0]) for linha in await cursor.fetchall()]
    return _VETOR_NO_PLANO.sub("'[vetor da Pergunta]'::vector", "\n".join(linhas))


MAXIMO_M = 100
MAXIMO_EF_CONSTRUCTION = 1000
MAXIMO_DIMENSOES = 2000
"""O HNSW do tipo `vector` não indexa mais dimensões que isto (o `halfvec` vai até 4.000)."""


def validar_medicao(
    efs_search: Sequence[int],
    repeticoes: int,
    limite: int,
    m: int,
    ef_construction: int,
    dimensao: int,
) -> None:
    """`ValueError` com o motivo, para o que o pgvector recusaria ou a medição não mediria."""
    if not efs_search:
        raise ValueError("nenhum ef_search para medir")
    if len(set(efs_search)) != len(efs_search):
        raise ValueError("ef_search repetido")
    if min(efs_search) < limite:
        # O HNSW nunca devolve mais Trechos que a sua lista de candidatos.
        raise ValueError(f"ef_search abaixo do limite ({limite}): o HNSW devolveria menos")
    if max(efs_search) > MAXIMO_EF_SEARCH:
        raise ValueError(f"ef_search acima de {MAXIMO_EF_SEARCH}, o máximo do pgvector")
    if repeticoes < 1:
        raise ValueError("pelo menos uma rodada de latência")
    if not 2 <= m <= MAXIMO_M:
        raise ValueError(f"m fora de 2 a {MAXIMO_M}, o que o pgvector aceita")
    if not 2 * m <= ef_construction <= MAXIMO_EF_CONSTRUCTION:
        raise ValueError(
            f"ef_construction fora de 2 vezes m ({2 * m}) a {MAXIMO_EF_CONSTRUCTION},"
            " o que o pgvector aceita"
        )
    if dimensao > MAXIMO_DIMENSOES:
        raise ValueError(f"{dimensao} dimensões: o HNSW de `vector` vai até {MAXIMO_DIMENSOES}")


async def medir_hnsw(
    conexao: AsyncConnection,
    indexacao: IndexacaoAtiva,
    vetores: Vetores,
    efs_search: Sequence[int],
    repeticoes: int,
    limite: int = 20,
    m: int = M,
    ef_construction: int = EF_CONSTRUCTION,
) -> MedidaDoBanco:
    """Mede o HNSW contra a busca exata, para cada `ef_search`, com os vetores das Perguntas.

    Tudo roda numa transação desfeita no fim: o índice é construído só para a medição, e o
    banco termina como estava. Enquanto isso, o `CREATE INDEX` segura escritas em `trecho`
    (leituras seguem livres).

    - Variantes: a busca exata (referência), o HNSW forçado com cada `ef_search` e o que o
      planejador escolheria sozinho, com o índice e o `ef_search` padrão. Forçar é preciso
      porque, com poucos Trechos, o planejador pode preferir a busca exata, e aí a linha não
      mediria o HNSW.
    - Sem consulta preparada: o psycopg prepara uma consulta repetida, e o PostgreSQL pode
      guardar um plano genérico que não muda mais com os `SET LOCAL` das variantes.
    - Recall: uma passada por Pergunta e variante, contra a busca exata.
    - Latência: `repeticoes` rodadas; em cada uma, todas as variantes, Pergunta por Pergunta.
      Intercalar as variantes espalha igualmente entre elas o que mais estiver usando a CPU. A
      passada do recall aquece o cache antes das rodadas medidas.
    """
    validar_medicao(efs_search, repeticoes, limite, m, ef_construction, indexacao.dimensao)
    if len(vetores) == 0:
        raise ValueError("nenhuma Pergunta para medir")
    variantes = [
        Variante(Plano.EXATA, None),
        *(Variante(Plano.HNSW, ef) for ef in efs_search),
        Variante(Plano.PLANEJADOR, EF_SEARCH_PADRAO),
    ]
    preparar = conexao.prepare_threshold
    conexao.prepare_threshold = None
    try:
        return await _medir(
            conexao, indexacao, vetores, variantes, repeticoes, limite, m, ef_construction
        )
    finally:
        conexao.prepare_threshold = preparar


async def _medir(
    conexao: AsyncConnection,
    indexacao: IndexacaoAtiva,
    vetores: Vetores,
    variantes: list[Variante],
    repeticoes: int,
    limite: int,
    m: int,
    ef_construction: int,
) -> MedidaDoBanco:
    nome = nome_do_indice_hnsw(indexacao.id)
    exata = variantes[0]
    async with conexao.transaction(force_rollback=True):
        cursor = await conexao.execute("SELECT to_regclass(%s) IS NOT NULL", (nome,))
        if (await cursor.fetchone() or (False,))[0]:
            # Com dois índices, o HNSW forçado poderia usar o outro, de outros parâmetros.
            raise ValueError(f"{nome} já existe; a medição constrói o seu próprio índice")
        inicio = time.perf_counter()
        await conexao.execute(comando_do_indice_hnsw(indexacao, m, ef_construction))
        construcao_s = time.perf_counter() - inicio
        cursor = await conexao.execute(
            "SELECT pg_relation_size(to_regclass(%s)),"
            " (SELECT count(*) FROM trecho WHERE indexacao_id = %s)",
            (nome, indexacao.id),
        )
        tamanho, trechos = await cursor.fetchone() or (0, 0)

        exatos = [(await _buscar(conexao, indexacao, v, limite, exata))[0] for v in vetores]
        recalls: dict[str, list[float | None]] = {}
        for variante in variantes[1:]:
            recalls[variante.rotulo] = [
                recall_contra_exata(
                    exato, (await _buscar(conexao, indexacao, v, limite, variante))[0]
                )
                for exato, v in zip(exatos, vetores, strict=True)
            ]

        tempos: dict[str, list[float]] = {v.rotulo: [] for v in variantes}
        for _ in range(repeticoes):
            for variante in variantes:
                for v in vetores:
                    _, ms = await _buscar(conexao, indexacao, v, limite, variante)
                    tempos[variante.rotulo].append(ms)

        planos = {p.value: await _plano(conexao, indexacao, vetores[0], limite, p) for p in Plano}

    return MedidaDoBanco(
        trechos=trechos,
        m=m,
        ef_construction=ef_construction,
        construcao_s=construcao_s,
        tamanho_indice_bytes=tamanho,
        planos=planos,
        linhas=[_linha(v, recalls.get(v.rotulo, []), tempos[v.rotulo]) for v in variantes],
        recalls=recalls,
    )


def _linha(variante: Variante, recalls: list[float | None], tempos: list[float]) -> LinhaDaMedicao:
    medidos = [r for r in recalls if r is not None]
    return LinhaDaMedicao(
        plano=variante.plano,
        ef_search=variante.ef_search,
        recall_medio=sum(medidos) / len(medidos) if medidos else None,
        recall_minimo=min(medidos) if medidos else None,
        perguntas_completas=sum(r == 1 for r in medidos) if medidos else None,
        latencia_p50_ms=percentil(tempos, 50),
        latencia_p95_ms=percentil(tempos, 95),
    )


def gravar_medicao(destino: Path, medicao: MedicaoDoHnsw) -> None:
    """Grava `hnsw.json` e `hnsw.md` num diretório novo; nunca sobrescreve um resultado."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    try:
        destino.mkdir()
    except FileExistsError as erro:
        raise ResultadoJaExiste(str(destino)) from erro
    (destino / ARQUIVO_JSON).write_text(
        json.dumps(asdict(medicao), ensure_ascii=False, indent=2, default=str) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    (destino / ARQUIVO_MD).write_text(tabela_da_medicao(medicao), encoding="utf-8", newline="\n")


_NOME_DO_PLANO = {
    Plano.EXATA: "exata",
    Plano.HNSW: "HNSW (forçado)",
    Plano.PLANEJADOR: "planejador (com o índice, nada forçado)",
}


def tabela_da_medicao(medicao: MedicaoDoHnsw) -> str:
    indexacao, medida = medicao.indexacao, medicao.medida
    perguntas = len(medicao.perguntas)
    k = medicao.limite
    linhas = [
        f"# HNSW contra a busca exata, {medicao.quando:%Y-%m-%d %H:%M}",
        "",
        f"- Indexação {indexacao.id}: {indexacao.modelo}, chunking {descrever_chunking(indexacao)}"
        f", {_milhar(medida.trechos)} Trechos de {indexacao.dimensao} dimensões",
        f"- Conjunto: `{medicao.conjunto}` ({perguntas} Perguntas, sha256"
        f" {medicao.hash_conjunto[:12]}): o vetor de cada Pergunta é uma consulta",
        f"- Índice: `hnsw`, `vector_cosine_ops`, m = {medida.m}, ef_construction ="
        f" {medida.ef_construction}; construído em {_decimal(medida.construcao_s, 1)} s, só"
        " para a medição, numa transação desfeita no fim;"
        f" {_decimal(medida.tamanho_indice_bytes / 2**20, 1)} MB",
        f"- recall@{k}: dos {k} Trechos da busca exata, a fração que a variante também devolveu"
        " (empate na fronteira conta como achado)",
        "- Latência: só a consulta de similaridade (`buscar_similares`), medida no cliente,"
        f" {medicao.repeticoes} rodadas de {perguntas} Perguntas"
        f" ({medicao.repeticoes * perguntas} amostras por linha), com as variantes intercaladas",
        "- Condições: " + ", ".join(f"{c}: {v}" for c, v in medicao.condicoes.items()),
        "",
        "## Recall e latência por `ef_search`",
        "",
        f"| Busca | ef_search | recall@{k} médio | recall@{k} mínimo | Perguntas com todos"
        " | p50 (ms) | p95 (ms) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for linha in medida.linhas:
        if linha.plano is Plano.EXATA:
            celulas = [_NOME_DO_PLANO[linha.plano], "—", "1,000 (referência)", "—", "—"]
        else:
            celulas = [
                _NOME_DO_PLANO[linha.plano],
                str(linha.ef_search),
                formatar_distancia(linha.recall_medio),
                formatar_distancia(linha.recall_minimo),
                f"{linha.perguntas_completas} de {perguntas}",
            ]
        celulas += [_decimal(linha.latencia_p50_ms, 1), _decimal(linha.latencia_p95_ms, 1)]
        linhas.append("| " + " | ".join(celulas) + " |")
    rotulos = list(medida.recalls)
    linhas += [
        "",
        f"## recall@{k} por Pergunta",
        "",
        "Só as Perguntas em que alguma variante perdeu Trecho da busca exata.",
        "",
        "| Pergunta | " + " | ".join(rotulos) + " |",
        "| --- | " + " | ".join("---:" for _ in rotulos) + " |",
    ]
    perdas = 0
    for i, pergunta in enumerate(medicao.perguntas):
        valores = [medida.recalls[r][i] for r in rotulos]
        if all(v is None or v == 1 for v in valores):
            continue
        perdas += 1
        linhas.append(
            f"| {pergunta} | " + " | ".join(formatar_distancia(v) for v in valores) + " |"
        )
    if not perdas:
        linhas.append("| nenhuma | " + " | ".join("—" for _ in rotulos) + " |")
    linhas += [
        "",
        "## Plano da consulta",
        "",
        "EXPLAIN ANALYZE da consulta da API com a primeira Pergunta e"
        f" `hnsw.ef_search = {EF_SEARCH_PADRAO}`.",
    ]
    for plano in Plano:
        linhas += [
            "",
            f"{_NOME_DO_PLANO[plano]}:",
            "",
            "```text",
            medida.planos[plano.value],
            "```",
        ]
    return "\n".join(linhas) + "\n"


def _decimal(valor: float, casas: int) -> str:
    return f"{valor:.{casas}f}".replace(".", ",")


def _milhar(valor: int) -> str:
    return f"{valor:,}".replace(",", ".")
