"""Roda cada Pergunta do Conjunto de avaliação pelo mesmo caminho da API e guarda o que saiu."""

import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field, replace

from psycopg import AsyncConnection

from artigocerto.avaliacao.conjunto import PerguntaDeAvaliacao
from artigocerto.avaliacao.consultas import (
    DescricaoDaIndexacao,
    descrever_indexacao,
    descrever_indexacao_ativa,
    ids_fora_do_acervo,
    prompts_da_indexacao,
    textos_de_dispositivos,
)
from artigocerto.busca.chunking import ChunkingIngenuo
from artigocerto.busca.consultas import buscar_similares
from artigocerto.busca.embedding import Vetorizador
from artigocerto.busca.modelos import Busca, TrechoRecuperado
from artigocerto.busca.reranking import Reranking
from artigocerto.resposta.fluxo import (
    CORTE_DISTANCIA,
    Buscador,
    Citacao,
    Montador,
    gerar,
    recuperar,
)
from artigocerto.resposta.llm import (
    LLM,
    InterrupcaoDoLLM,
    LLMComUso,
    SaidaInvalidaDoLLM,
    UsoDoLLM,
)
from artigocerto.resposta.prompt import ids_no_contexto, montar_prompt
from artigocerto.resposta.reescrita import Reescrita


class AvaliacaoImpossivel(Exception):
    pass


@dataclass(frozen=True)
class TrechoColetado:
    trecho_id: int
    artigo: str
    """Id citável do artigo do Trecho ("cdc:art49"): várias janelas repetem o mesmo artigo."""
    dispositivos: tuple[str, ...]
    distancia: float


@dataclass(frozen=True)
class ResultadoColetado:
    """O que uma Pergunta produziu; é a entrada das métricas."""

    pergunta: PerguntaDeAvaliacao
    trechos: tuple[TrechoColetado, ...]
    """Na ordem da busca: na vetorial, o primeiro é o mais próximo da Pergunta. Com o reranker, na
    ordem dele (#109)."""
    latencia_busca_ms: float
    recusa: bool | None = None
    """None no modo só de recuperação (o LLM não rodou), como os campos abaixo."""
    resposta: str | None = None
    citacoes: tuple[Citacao, ...] = ()
    citacoes_invalidas: tuple[str, ...] = ()
    latencia_llm_ms: float | None = None
    """None também quando o corte de similaridade recusou sem chamar o LLM."""
    distancias: tuple[float, ...] = ()
    """Distâncias de tudo o que a busca devolveu, na ordem dela e antes do corte (#68).

    `trechos` só tem os que passaram do corte; daqui saem a distância do 1º Trecho e a diferença
    entre o 1º e o 10º, mesmo quando o corte barrou a Pergunta. Vazio nos resultados antigos. Na
    léxica e na híbrida, a ordem não é por distância (#107)."""
    dispositivos_no_prompt: tuple[str, ...] | None = None
    """Os ids que entraram no contexto do LLM, na ordem do prompt, depois do orçamento de tokens
    (#73). Vazio quando o LLM rodou e nada entrou: o corte barrou a Pergunta, ou o orçamento
    cortou tudo. None sem o LLM e nos resultados antigos, que não gravavam o prompt."""
    consulta_reescrita: str | None = None
    """O texto com que a busca procurou, no lugar da Pergunta (#108). None sem reescrita, e
    quando ela falhou e a busca voltou para a Pergunta original."""
    latencia_reescrita_ms: float | None = None
    """Só a chamada ao LLM da reescrita; None sem reescrita."""
    falha_da_reescrita: str | None = None
    """Por que a busca voltou para a Pergunta original; None quando a reescrita valeu."""
    falha_do_llm: str | None = None
    """Por que a saída do LLM não passou na validação (#114, llm-por-api.md, seção 6). Numa falha,
    `recusa` fica None, como sem o LLM: não houve Resposta nem Recusa. As métricas a contam
    mesmo assim, como erro no Acerto e fora da Recusa correta."""
    uso_do_llm: UsoDoLLM | None = None
    """O que a chamada da Resposta gastou (#114); None sem chamada, sem LLM, com um LLM que não
    informa e nos resultados antigos."""

    @property
    def rodou_o_llm(self) -> bool:
        """O LLM da Resposta foi chamado e respondeu algo, válido ou não; ou o corte recusou."""
        return self.recusa is not None or self.falha_do_llm is not None


@dataclass(frozen=True)
class Coleta:
    indexacao: DescricaoDaIndexacao
    resultados: list[ResultadoColetado]
    corte_distancia: float | None = None
    """O corte de similaridade da execução; None nos resultados de antes da #68."""
    textos_dos_decisivos: dict[str, str] = field(default_factory=dict)
    """O texto de cada Dispositivo decisivo do Conjunto, para a lista de revisão (#73): gravado
    no resultado, a lista não depende do Acervo de depois. Vazio sem o LLM."""
    interrupcao: str | None = None
    """Por que a coleta parou antes do fim do Conjunto (cota, provedor fora, chave); None quando
    ela foi até o fim. Os `resultados` são os das Perguntas que já tinham sido respondidas."""


TOLERANCIA_DISTANCIA = 1e-6
"""Quanto a distância de um Trecho pode mudar entre a busca gravada e a de hoje."""


async def _conferir_modelo(
    conexao: AsyncConnection, indexacao: DescricaoDaIndexacao, vetorizador: Vetorizador
) -> None:
    """A Pergunta tem de ser vetorizada como os Trechos da Indexação foram (ADR 0005)."""
    identidade = vetorizador.identidade
    if indexacao.hash_modelo != identidade.hash:
        raise AvaliacaoImpossivel(
            f"a Indexação {indexacao.id} foi feita com outro modelo de embedding"
        )
    # O hash cobre só os arquivos do modelo. Um prompt trocado no catálogo, com os mesmos
    # arquivos, vetorizaria a Pergunta de um jeito e os Trechos de outro, sem erro nenhum.
    prompts = (identidade.prompt_pergunta, identidade.prompt_trecho)
    if await prompts_da_indexacao(conexao, indexacao.id) != prompts:
        raise AvaliacaoImpossivel(
            f"a Indexação {indexacao.id} foi feita com outros prompts de tarefa; o catálogo"
            " mudou depois dela, e é preciso uma nova Indexação"
        )
    if indexacao.dimensao != identidade.dimensao:
        raise AvaliacaoImpossivel(
            f"a Indexação {indexacao.id} tem vetores de {indexacao.dimensao} dimensões, e o"
            f" modelo, de {identidade.dimensao}"
        )


async def coletar(
    conexao: AsyncConnection,
    conjunto: Sequence[PerguntaDeAvaliacao],
    vetorizador: Vetorizador,
    llm: LLM | None,
    buscar: Buscador = buscar_similares,
    montar: Montador = montar_prompt,
    corte_distancia: float = CORTE_DISTANCIA,
    indexacao_id: int | None = None,
    busca: Busca = Busca.VETORIAL,
    reescrita: Reescrita | None = None,
    llm_da_reescrita: LLM | None = None,
    reranking: Reranking | None = None,
    ja_coletados: Sequence[ResultadoColetado] = (),
    ao_coletar: Callable[[Coleta], object] | None = None,
) -> Coleta:
    """Roda o Conjunto de avaliação; sem `llm`, só a recuperação (modo do CI noturno).

    Mede a Indexação ativa ou, com `indexacao_id`, qualquer outra, ativa ou não: a comparação de
    modelos (#69) mede Indexações lado a lado sem trocar a que responde na API. Com `busca`, mede
    a léxica ou a híbrida no lugar da vetorial, que é a da API (#107). Com `reescrita`, o
    `llm_da_reescrita` (ou, sem ele, o `llm`) reescreve cada Pergunta antes da busca (#108); a
    Resposta continua com a Pergunta original. A reescrita roda também sem o `llm` da Resposta,
    no modo só de recuperação. Com `reranking`, os Trechos que passaram do corte são
    reordenados pelo reranker (#109), que a API não usa.

    Desde a #114 (llm-por-api.md, seções 6 e 7):

    - Uma saída inválida (`SaidaInvalidaDoLLM`) vira falha daquela Pergunta, e a coleta segue,
      com qualquer LLM. Com o Ollama, que restringe a saída ao esquema, isso não aconteceu em
      nenhuma execução versionada; o `avaliar` avisa quantas falhas houve.
    - Uma `InterrupcaoDoLLM` (cota do dia, provedor fora, chave) para a coleta: ela devolve as
      Perguntas já respondidas, com o motivo em `interrupcao`.
    - `ja_coletados` são as Perguntas de uma rodada interrompida: não rodam de novo, e entram no
      resultado na ordem do Conjunto. `ao_coletar` recebe a coleta até ali depois de cada
      Pergunta nova, para o `avaliar` gravá-la antes da próxima chamada.
    """
    if reescrita is not None:
        if llm_da_reescrita is None:
            llm_da_reescrita = llm
        if llm_da_reescrita is None:
            raise AvaliacaoImpossivel("a reescrita da Pergunta precisa de um LLM")
    if indexacao_id is None:
        indexacao = await descrever_indexacao_ativa(conexao)
        if indexacao is None:
            raise AvaliacaoImpossivel("não há Indexação ativa; rode `indexar`")
    else:
        indexacao = await descrever_indexacao(conexao, indexacao_id)
        if indexacao is None:
            raise AvaliacaoImpossivel(f"a Indexação {indexacao_id} não existe neste banco")
    if llm is not None and indexacao.estrategia_chunking == ChunkingIngenuo.estrategia:
        # O prompt põe os Dispositivos de uma janela sob o rótulo de um artigo só: as métricas da
        # Resposta sairiam erradas sem aviso (docs/conceitos/chunking.md, seção 5.3).
        raise AvaliacaoImpossivel(
            f"a Indexação {indexacao.id} é do chunking ingênuo, que só se avalia com"
            " --so-recuperacao"
        )
    await _conferir_modelo(conexao, indexacao, vetorizador)
    esperados = {i for p in conjunto for i in p.ids_esperados}
    if inexistentes := await ids_fora_do_acervo(conexao, esperados):
        raise AvaliacaoImpossivel(
            "ids esperados que não existem no Acervo (ou não estão vigentes): "
            + ", ".join(sorted(inexistentes))
        )
    textos_dos_decisivos: dict[str, str] = {}
    if llm is not None:
        decisivos = {d for p in conjunto for d in p.decisivos}
        textos_dos_decisivos = await textos_de_dispositivos(conexao, decisivos)

    ordem = {p.id: i for i, p in enumerate(conjunto)}
    if fora := sorted({r.pergunta.id for r in ja_coletados} - ordem.keys()):
        raise AvaliacaoImpossivel(f"Perguntas já coletadas que não estão no Conjunto: {fora}")
    resultados = sorted(ja_coletados, key=lambda r: ordem[r.pergunta.id])
    feitas = {r.pergunta.id for r in resultados}
    for pergunta in conjunto:
        if pergunta.id in feitas:
            continue
        try:
            resultado = await _coletar_uma(
                conexao,
                pergunta,
                vetorizador,
                llm,
                indexacao,
                buscar,
                montar,
                corte_distancia,
                busca,
                reescrita,
                llm_da_reescrita,
                reranking,
            )
        except InterrupcaoDoLLM as erro:
            return Coleta(
                indexacao, resultados, corte_distancia, textos_dos_decisivos, interrupcao=str(erro)
            )
        resultados = sorted([*resultados, resultado], key=lambda r: ordem[r.pergunta.id])
        if ao_coletar is not None:
            ao_coletar(Coleta(indexacao, resultados, corte_distancia, textos_dos_decisivos))
    return Coleta(indexacao, resultados, corte_distancia, textos_dos_decisivos)


async def _coletar_uma(
    conexao: AsyncConnection,
    pergunta: PerguntaDeAvaliacao,
    vetorizador: Vetorizador,
    llm: LLM | None,
    indexacao: DescricaoDaIndexacao,
    buscar: Buscador,
    montar: Montador,
    corte_distancia: float,
    busca: Busca,
    reescrita: Reescrita | None,
    llm_da_reescrita: LLM | None,
    reranking: Reranking | None,
) -> ResultadoColetado:
    recuperacao = await recuperar(
        conexao,
        vetorizador,
        indexacao.ativa,
        pergunta.pergunta,
        buscar=buscar,
        corte_distancia=corte_distancia,
        busca=busca,
        reescrita=reescrita,
        llm=llm_da_reescrita,
        reranking=reranking,
    )
    feita = recuperacao.reescrita
    resultado = ResultadoColetado(
        pergunta=pergunta,
        trechos=tuple(
            TrechoColetado(
                t.trecho_id,
                t.artigo_id_citavel,
                tuple(d.id_citavel for d in t.dispositivos),
                t.distancia,
            )
            for t in recuperacao.trechos
        ),
        latencia_busca_ms=recuperacao.segundos * 1000,
        distancias=recuperacao.distancias,
        consulta_reescrita=None if feita is None else feita.consulta,
        latencia_reescrita_ms=None if feita is None else feita.segundos * 1000,
        falha_da_reescrita=None if feita is None else feita.falha,
    )
    if llm is None:
        return resultado
    no_prompt = _no_prompt(montar, pergunta, recuperacao.trechos)
    inicio = time.perf_counter()
    try:
        geracao = await gerar(llm, pergunta.pergunta, recuperacao.trechos, montar)
    except SaidaInvalidaDoLLM as erro:
        uso = _uso(llm)
        return replace(
            resultado,
            falha_do_llm=str(erro),
            latencia_llm_ms=_latencia_ms(time.perf_counter() - inicio, uso),
            dispositivos_no_prompt=no_prompt,
            uso_do_llm=uso,
        )
    # Sem chamada (o corte recusou), o uso guardado seria o da chamada anterior.
    uso = None if geracao.segundos is None else _uso(llm)
    return replace(
        resultado,
        recusa=geracao.recusa,
        resposta=geracao.resposta,
        citacoes=geracao.citacoes,
        citacoes_invalidas=geracao.citacoes_invalidas,
        latencia_llm_ms=None if geracao.segundos is None else _latencia_ms(geracao.segundos, uso),
        dispositivos_no_prompt=no_prompt,
        uso_do_llm=uso,
    )


def _uso(llm: LLM) -> UsoDoLLM | None:
    return llm.ultimo_uso if isinstance(llm, LLMComUso) else None


def _latencia_ms(segundos: float, uso: UsoDoLLM | None) -> float:
    """Com um LLM por API, só o pedido que valeu: sem a espera entre chamadas nem as tentativas
    que falharam (llm-por-api.md, seção 9)."""
    if uso is not None and uso.segundos is not None:
        return uso.segundos * 1000
    return segundos * 1000


def _no_prompt(
    montar: Montador, pergunta: PerguntaDeAvaliacao, trechos: Sequence[TrechoRecuperado]
) -> tuple[str, ...]:
    """O contexto que o `gerar` mandou ao LLM: `montar` é pura, e sem Trechos não monta nada."""
    return ids_no_contexto(montar(pergunta.pergunta, trechos)) if trechos else ()


async def completar_distancias(
    conexao: AsyncConnection,
    coleta: Coleta,
    vetorizador: Vetorizador,
    corte_distancia: float,
    buscar: Buscador = buscar_similares,
) -> Coleta:
    """Grava as distâncias numa coleta antiga refazendo só a busca, sem o LLM (#68).

    Confere, antes de devolver, que a busca de hoje é a mesma da execução: a Indexação existe
    com o mesmo modelo, e os Trechos gravados de cada Pergunta são exatamente os que a busca
    devolve dentro de `corte_distancia`, na mesma ordem e com a mesma distância. Senão, levanta
    `AvaliacaoImpossivel`. Só acrescenta: `distancias`, o corte e o arquivo do modelo.
    """
    if coleta.corte_distancia is not None and coleta.corte_distancia != corte_distancia:
        raise AvaliacaoImpossivel(
            f"a execução usou o corte {coleta.corte_distancia}, não {corte_distancia}"
        )
    indexacao = await descrever_indexacao(conexao, coleta.indexacao.id)
    if indexacao is None:
        raise AvaliacaoImpossivel(f"a Indexação {coleta.indexacao.id} não existe neste banco")
    if indexacao.hash_modelo != coleta.indexacao.hash_modelo:
        raise AvaliacaoImpossivel(
            f"a Indexação {indexacao.id} deste banco não é a do resultado (outro modelo)"
        )
    await _conferir_modelo(conexao, indexacao, vetorizador)

    resultados = []
    for resultado in coleta.resultados:
        recuperacao = await recuperar(
            conexao,
            vetorizador,
            indexacao.ativa,
            resultado.pergunta.pergunta,
            buscar=buscar,
            corte_distancia=corte_distancia,
        )
        hoje = [(t.trecho_id, t.distancia) for t in recuperacao.trechos]
        gravados = [(t.trecho_id, t.distancia) for t in resultado.trechos]
        if not _mesmos_trechos(hoje, gravados):
            raise AvaliacaoImpossivel(
                f"{resultado.pergunta.id}: a busca de hoje, com corte {corte_distancia}, não"
                " devolve os Trechos gravados; nada foi completado"
            )
        resultados.append(replace(resultado, distancias=recuperacao.distancias))
    return replace(
        coleta,
        indexacao=replace(coleta.indexacao, arquivo_modelo=indexacao.arquivo_modelo),
        resultados=resultados,
        corte_distancia=corte_distancia,
    )


def _mesmos_trechos(hoje: list[tuple[int, float]], gravados: list[tuple[int, float]]) -> bool:
    return len(hoje) == len(gravados) and all(
        id_hoje == id_gravado and abs(d_hoje - d_gravado) <= TOLERANCIA_DISTANCIA
        for (id_hoje, d_hoje), (id_gravado, d_gravado) in zip(hoje, gravados, strict=True)
    )
