"""Resultados versionados: um diretório por execução, com JSON e tabela Markdown."""

import dataclasses
import json
import re
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path, PurePath, PurePosixPath
from typing import Any

from artigocerto.avaliacao.coleta import Coleta, ResultadoColetado, TrechoColetado
from artigocerto.avaliacao.conjunto import CasoDificil, PerguntaDeAvaliacao, TipoDePergunta
from artigocerto.avaliacao.consultas import DescricaoDaIndexacao, para_nome
from artigocerto.avaliacao.metricas import (
    K_RECALL,
    NAO_RESPONDIVEIS,
    DistanciasDoGrupo,
    Metricas,
    Resumo,
    artigos_do_trecho,
    diferenca_do_1o_ao_10o,
    distancia_do_1o,
    distancias_por_tipo,
    posicao_do_esperado,
    problemas_da_resposta,
)
from artigocerto.avaliacao.revisao import (
    ARQUIVO_LISTA,
    ARQUIVO_VEREDITOS,
    Revisao,
    RevisaoInvalida,
    com_decisivos,
    ler_vereditos,
    lista_de_revisao,
    modelo_de_vereditos,
)
from artigocerto.busca.modelos import Busca
from artigocerto.resposta.fluxo import Citacao
from artigocerto.resposta.reescrita import Reescrita

ROTULOS = {
    "recall_em_5": "recall@5",
    "mrr": "MRR",
    "acerto_de_artigo": "Acerto de artigo",
    "acerto_de_dispositivo": "Acerto de Dispositivo",
    "citacoes_invalidas": "Citações inválidas",
    "respostas_fora_do_formato": "Respostas fora do formato",
    "recusa_correta": "Recusa correta",
    "recusa_indevida": "Recusa indevida",
    "latencia_busca_p50_ms": "Latência da busca p50 (ms)",
    "latencia_busca_p95_ms": "Latência da busca p95 (ms)",
    "latencia_llm_p50_ms": "Latência do LLM p50 (ms)",
    "latencia_llm_p95_ms": "Latência do LLM p95 (ms)",
    "latencia_reescrita_p50_ms": "Latência da reescrita p50 (ms)",
    "latencia_reescrita_p95_ms": "Latência da reescrita p95 (ms)",
}

ARQUIVO_JSON = "resultados.json"
ARQUIVO_MD = "resultados.md"


@dataclass(frozen=True)
class Execucao:
    quando: datetime
    """Início da execução: a data do nome do diretório sai daqui."""
    conjunto: str
    """Caminho do Conjunto de avaliação, como `caminho_do_conjunto` o grava."""
    hash_conjunto: str
    modelo_llm: str | None
    """None no modo só de recuperação."""
    coleta: Coleta
    metricas: Metricas
    rotulo: str | None = None
    """Sufixo opcional do diretório, para gravar ao lado de outra execução do mesmo dia."""
    prompt: str | None = None
    """A variante do prompt de sistema (#73); None no modo só de recuperação e antes da #73."""
    pensar_llm: bool | None = None
    """Se o raciocínio do LLM estava ligado (`PENSAR_LLM`, #110); None no modo só de recuperação
    e antes da #110, quando não era gravado."""
    revisao: Revisao | None = None
    """Os vereditos do `revisao.yaml`, lidos por `ler_execucao(com_vereditos=True)`; None se não
    há o arquivo, ou se ele não foi lido."""
    busca: Busca = Busca.VETORIAL
    """Como a recuperação achou os Trechos (#107); os resultados de antes dela são da vetorial."""
    reescrita: Reescrita | None = None
    """A variante da reescrita da Pergunta (#108); None sem ela, como nos resultados antigos."""
    modelo_da_reescrita: str | None = None
    """O LLM que reescreveu; None sem reescrita. Vale também no modo só de recuperação, em que
    `modelo_llm` é None."""
    reranker: str | None = None
    """O apelido do reranker que reordenou os Trechos (#109); None sem reranker e antes dele."""
    uma_janela_por_artigo: bool = False
    """A variante do reranker que deixa uma janela por artigo no topo (reranking.md, seção 8)."""

    @property
    def so_recuperacao(self) -> bool:
        return self.modelo_llm is None


def caminho_do_conjunto(caminho: PurePath, raiz: PurePath) -> str:
    """O caminho do Conjunto que vai para os resultados versionados, igual em toda máquina.

    Dentro da raiz do repositório, relativo a ela e com `/` (`dados/avaliacao/conjunto.yaml`);
    fora dela, só o nome do arquivo. O caminho absoluto mudaria de máquina para máquina e
    exporia o diretório local num arquivo público; o `hash_conjunto` já identifica o conteúdo.
    Os dois caminhos chegam resolvidos (absolutos, sem `..`).

    Na imagem Docker, o pacote fica em `/app/src` e a raiz calculada é a raiz do disco: aí não
    há repositório, e vale só o nome do arquivo.
    """
    if raiz.parent == raiz:
        return caminho.name
    try:
        return caminho.relative_to(raiz).as_posix()
    except ValueError:
        return caminho.name


ROTULO = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
"""Minúsculo, com hífens, como o id de uma Pergunta: vira parte do nome de um diretório."""


class ResultadoJaExiste(Exception):
    """Já há um resultado gravado com o mesmo nome; nada foi sobrescrito."""


class ResultadoIlegivel(Exception):
    """O diretório não tem um `resultados.json` de uma execução do `avaliar`."""


class RegravacaoAlteraria(Exception):
    """Regravar mudaria um valor que já estava no resultado versionado; nada foi gravado."""


def nome_do_diretorio(
    *,
    quando: datetime,
    conjunto: str,
    indexacao: DescricaoDaIndexacao,
    corte_distancia: float | None,
    so_recuperacao: bool,
    rotulo: str | None,
    busca: Busca = Busca.VETORIAL,
    reescrita: Reescrita | None = None,
    reranker: str | None = None,
    uma_janela_por_artigo: bool = False,
) -> str:
    """Data, configuração, Conjunto, modo, busca, reranker e rótulo (avaliacao.md, seção 11.1).

    `2026-12-15_indexacao-4_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_recuperacao_prompt-44`.
    O id da Indexação é local do banco; o modelo, o chunking e o corte dizem a quem lê o
    repositório qual configuração foi medida. O nome do Conjunto entra porque a fumaça e o
    Conjunto da fase 2 rodam sobre a mesma Indexação, às vezes no mesmo dia. O rótulo, quando
    há, vai no fim e separa duas execuções da mesma configuração, como um experimento de prompt.
    A busca entra antes dele (`busca-hibrida`), só quando não é a vetorial: os nomes de antes da
    #107 continuam valendo. A reescrita da Pergunta vem depois da busca (`reescrita-fusao`), só
    quando há (#108). O reranker vem depois dela (`rerank-<apelido>`, e `janela-por-artigo` na
    variante), só quando há (#109). Os nomes de antes de cada um continuam valendo.
    """
    partes = [
        f"{quando:%Y-%m-%d}",
        f"indexacao-{indexacao.id}",
        indexacao.apelido_do_modelo,
        para_nome([indexacao.estrategia_chunking]),
    ]
    if corte_distancia is not None:
        # `str`, e não `:g`: 0,7250001 e 0,725 são cortes diferentes e não podem dar o mesmo nome.
        partes.append(f"corte-{corte_distancia}")
    partes.append(PurePosixPath(conjunto).stem)
    if so_recuperacao:
        partes.append("recuperacao")
    if busca is not Busca.VETORIAL:
        partes.append(f"busca-{busca}")
    if reescrita is not None:
        partes.append(f"reescrita-{reescrita}")
    if reranker:
        partes.append(f"rerank-{reranker}")
        if uma_janela_por_artigo:
            partes.append("janela-por-artigo")
    if rotulo:
        partes.append(rotulo)
    return "_".join(partes)


def destino_livre(diretorio_resultados: Path, nome: str) -> Path:
    """O diretório da execução; `ResultadoJaExiste` se ele já existe.

    O `avaliar` chama antes da coleta, para não gastar os minutos do LLM à toa. A gravação
    confere de novo, de forma atômica.
    """
    destino = diretorio_resultados / nome
    if destino.exists():
        raise ResultadoJaExiste(str(destino))
    return destino


def gravar_resultados(diretorio_resultados: Path, execucao: Execucao) -> Path:
    """Grava `resultados.json` e `resultados.md` num diretório novo.

    Se o diretório já existe, levanta `ResultadoJaExiste` sem tocar nele: um resultado versionado
    não pode ser trocado em silêncio por outra execução do mesmo dia. Com o LLM e Perguntas com
    decisivos, grava também a lista de revisão e o modelo dos vereditos (#73).
    """
    destino = diretorio_resultados / nome_do_diretorio(
        quando=execucao.quando,
        conjunto=execucao.conjunto,
        indexacao=execucao.coleta.indexacao,
        corte_distancia=execucao.coleta.corte_distancia,
        so_recuperacao=execucao.so_recuperacao,
        rotulo=execucao.rotulo,
        busca=execucao.busca,
        reescrita=execucao.reescrita,
        reranker=execucao.reranker,
        uma_janela_por_artigo=execucao.uma_janela_por_artigo,
    )
    diretorio_resultados.mkdir(parents=True, exist_ok=True)
    try:
        destino.mkdir()
    except FileExistsError as erro:
        raise ResultadoJaExiste(str(destino)) from erro
    _escrever(destino, execucao)
    # Só aqui, e não em `_escrever`: regravar (completar-distancias) não pode apagar vereditos.
    resultados = execucao.coleta.resultados
    if com_decisivos(resultados):
        corte = formatar_corte(execucao.coleta.corte_distancia)
        origem = (
            f"Execução de {execucao.quando:%Y-%m-%d %H:%M}, LLM {execucao.modelo_llm},"
            f" prompt {execucao.prompt or 'não registrado'},"
            f" raciocínio {descrever_raciocinio(execucao.pensar_llm)},"
            f" Indexação {execucao.coleta.indexacao.id}, corte {corte}"
        )
        lista = lista_de_revisao(resultados, execucao.coleta.textos_dos_decisivos, origem)
        (destino / ARQUIVO_LISTA).write_text(lista, encoding="utf-8", newline="\n")
        (destino / ARQUIVO_VEREDITOS).write_text(
            modelo_de_vereditos(resultados), encoding="utf-8", newline="\n"
        )
    return destino


def regravar_resultados(destino: Path, execucao: Execucao) -> None:
    """Regrava um resultado versionado, desde que só acrescente campos ao JSON.

    Para `completar-distancias` (#68): se algum valor já gravado mudaria (uma métrica, uma
    Resposta, uma distância), levanta `RegravacaoAlteraria` sem tocar em nada.
    """
    antigo = _ler_json(destino)
    distribuicao = distancias_por_tipo(execucao.coleta.resultados)
    novo = _serializar(_para_json(execucao, distribuicao))
    # Compara o que iria para o arquivo: datas já como texto, tuplas como listas.
    if caminho := _primeira_alteracao(antigo, json.loads(novo), ""):
        raise RegravacaoAlteraria(f"{destino}: o valor de {caminho} mudaria")
    _escrever(destino, execucao)


def ler_execucao(diretorio: Path, *, com_vereditos: bool = False) -> Execucao:
    """Lê o `resultados.json` de uma execução, de qualquer versão do `avaliar`.

    Campos que não existiam quando a execução rodou ficam None ou vazios: as Respostas fora do
    formato (antes da #41), o rótulo (antes da #65), as distâncias, o corte e o arquivo do
    modelo (antes da #68), o prompt e o que entrou nele (antes da #73) e o raciocínio do LLM
    (antes da #110). Sem a busca (antes da #107), a execução é da vetorial, a única que existia;
    sem a reescrita (antes da #108), não houve reescrita; sem o reranker (antes da #109), a
    execução não teve reranker.

    Com `com_vereditos`, lê também o `revisao.yaml`, quando há, e para se ele não fecha com a
    lista. Só o `comparar` precisa disso: uma revisão pela metade não deve travar o
    `calibrar-corte` nem o `completar-distancias`, que não usam os vereditos.
    """
    dados = _ler_json(diretorio)
    try:
        execucao = _execucao_do_json(dados)
    except (KeyError, TypeError, ValueError) as erro:
        raise ResultadoIlegivel(
            f"{diretorio}: {ARQUIVO_JSON} não é de uma execução do `avaliar` ({erro!r})"
        ) from erro
    if not com_vereditos:
        return execucao
    try:
        revisao = ler_vereditos(diretorio / ARQUIVO_VEREDITOS, execucao.coleta.resultados)
    except RevisaoInvalida as erro:
        raise ResultadoIlegivel(str(erro)) from erro
    return dataclasses.replace(execucao, revisao=revisao)


def _ler_json(diretorio: Path) -> Any:
    try:
        return json.loads((diretorio / ARQUIVO_JSON).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as erro:
        raise ResultadoIlegivel(f"{diretorio}: não consegui ler {ARQUIVO_JSON} ({erro})") from erro


def _serializar(dados: dict[str, Any]) -> str:
    return json.dumps(dados, ensure_ascii=False, indent=2, default=str) + "\n"


def _escrever(destino: Path, execucao: Execucao) -> None:
    # Uma distribuição só para os dois arquivos: o JSON e o Markdown nunca discordam.
    distribuicao = distancias_por_tipo(execucao.coleta.resultados)
    json_serializado = _serializar(_para_json(execucao, distribuicao))
    (destino / ARQUIVO_JSON).write_text(json_serializado, encoding="utf-8", newline="\n")
    (destino / ARQUIVO_MD).write_text(
        _tabela(execucao, distribuicao), encoding="utf-8", newline="\n"
    )


def _primeira_alteracao(antigo: Any, novo: Any, caminho: str) -> str | None:
    """O primeiro campo de `antigo` cujo valor não está igual em `novo`; None se só acrescenta."""
    if isinstance(antigo, dict) and isinstance(novo, dict):
        for chave, valor in antigo.items():
            if chave not in novo:
                return f"{caminho}.{chave}"
            if achado := _primeira_alteracao(valor, novo[chave], f"{caminho}.{chave}"):
                return achado
        return None
    if isinstance(antigo, list) and isinstance(novo, list):
        if len(antigo) != len(novo):
            return caminho
        for i, (a, n) in enumerate(zip(antigo, novo, strict=True)):
            if achado := _primeira_alteracao(a, n, f"{caminho}[{i}]"):
                return achado
        return None
    return None if antigo == novo and type(antigo) is type(novo) else caminho or "."


def _para_json(execucao: Execucao, distribuicao: list[DistanciasDoGrupo]) -> dict[str, Any]:
    return {
        "quando": execucao.quando.isoformat(timespec="seconds"),
        "conjunto": execucao.conjunto,
        "hash_conjunto": execucao.hash_conjunto,
        "modo": "so_recuperacao" if execucao.so_recuperacao else "completo",
        "modelo_llm": execucao.modelo_llm,
        "rotulo": execucao.rotulo,
        "prompt": execucao.prompt,
        "pensar_llm": execucao.pensar_llm,
        "busca": execucao.busca.value,
        "reescrita": None if execucao.reescrita is None else execucao.reescrita.value,
        "modelo_da_reescrita": execucao.modelo_da_reescrita,
        "reranker": execucao.reranker,
        "uma_janela_por_artigo": execucao.uma_janela_por_artigo,
        "corte_distancia": execucao.coleta.corte_distancia,
        "indexacao": dataclasses.asdict(execucao.coleta.indexacao),
        "metricas": dataclasses.asdict(execucao.metricas),
        "distancias_por_tipo": [dataclasses.asdict(g) for g in distribuicao],
        "resultados": [
            {
                **dataclasses.asdict(r),
                "distancia_do_1o": distancia_do_1o(r),
                "diferenca_do_1o_ao_10o": diferenca_do_1o_ao_10o(r),
            }
            for r in execucao.coleta.resultados
        ],
        "textos_dos_decisivos": execucao.coleta.textos_dos_decisivos,
    }


def _execucao_do_json(dados: dict[str, Any]) -> Execucao:
    indexacao = dados["indexacao"]
    descricao = DescricaoDaIndexacao(
        id=indexacao["id"],
        modelo=indexacao["modelo"],
        hash_modelo=indexacao["hash_modelo"],
        dimensao=indexacao["dimensao"],
        estrategia_chunking=indexacao["estrategia_chunking"],
        parametros=indexacao["parametros"],
        criada_em=datetime.fromisoformat(indexacao["criada_em"]),
        arquivo_modelo=indexacao.get("arquivo_modelo"),
    )
    metricas = dados["metricas"]
    return Execucao(
        quando=datetime.fromisoformat(dados["quando"]),
        conjunto=dados["conjunto"],
        hash_conjunto=dados["hash_conjunto"],
        modelo_llm=dados["modelo_llm"],
        coleta=Coleta(
            descricao,
            [_resultado_do_json(r) for r in dados["resultados"]],
            dados.get("corte_distancia"),
            dados.get("textos_dos_decisivos", {}),
        ),
        metricas=Metricas(**{c.name: metricas.get(c.name) for c in dataclasses.fields(Metricas)}),
        rotulo=dados.get("rotulo"),
        prompt=dados.get("prompt"),
        pensar_llm=dados.get("pensar_llm"),
        busca=Busca(dados.get("busca", Busca.VETORIAL)),
        reescrita=None if dados.get("reescrita") is None else Reescrita(dados["reescrita"]),
        modelo_da_reescrita=dados.get("modelo_da_reescrita"),
        reranker=dados.get("reranker"),
        uma_janela_por_artigo=dados.get("uma_janela_por_artigo", False),
    )


def _resultado_do_json(dados: dict[str, Any]) -> ResultadoColetado:
    pergunta = dados["pergunta"]
    return ResultadoColetado(
        pergunta=PerguntaDeAvaliacao(
            id=pergunta["id"],
            pergunta=pergunta["pergunta"],
            tipo=TipoDePergunta(pergunta["tipo"]),
            artigos=tuple(pergunta["artigos"]),
            dispositivos=tuple(pergunta.get("dispositivos", ())),
            decisivos=tuple(pergunta.get("decisivos", ())),
            casos=tuple(CasoDificil(c) for c in pergunta.get("casos", ())),
        ),
        trechos=tuple(
            TrechoColetado(t["trecho_id"], t["artigo"], tuple(t["dispositivos"]), t["distancia"])
            for t in dados["trechos"]
        ),
        latencia_busca_ms=dados["latencia_busca_ms"],
        recusa=dados["recusa"],
        resposta=dados["resposta"],
        citacoes=tuple(Citacao(c["marcador"], tuple(c["dispositivos"])) for c in dados["citacoes"]),
        citacoes_invalidas=tuple(dados["citacoes_invalidas"]),
        latencia_llm_ms=dados["latencia_llm_ms"],
        distancias=tuple(dados.get("distancias", ())),
        dispositivos_no_prompt=_tupla_ou_none(dados.get("dispositivos_no_prompt")),
        consulta_reescrita=dados.get("consulta_reescrita"),
        latencia_reescrita_ms=dados.get("latencia_reescrita_ms"),
        falha_da_reescrita=dados.get("falha_da_reescrita"),
    )


def _tupla_ou_none(valor: list[str] | None) -> tuple[str, ...] | None:
    """Uma lista vazia é "nada entrou no prompt"; a falta do campo é "o prompt não foi gravado"."""
    return None if valor is None else tuple(valor)


def descrever_raciocinio(pensar_llm: bool | None) -> str:
    """ "ligado" ou "desligado"; "não registrado" nas execuções de antes da #110."""
    if pensar_llm is None:
        return "não registrado"
    return "ligado" if pensar_llm else "desligado"


def descrever_reranker(execucao: Execucao) -> str:
    if execucao.reranker is None:
        return "nenhum"
    variante = ", uma janela por artigo no topo" if execucao.uma_janela_por_artigo else ""
    return execucao.reranker + variante


def descrever_chunking(indexacao: DescricaoDaIndexacao) -> str:
    parametros = ", ".join(f"{k}={v}" for k, v in sorted(indexacao.parametros.items()))
    return f"{indexacao.estrategia_chunking} ({parametros})"


def _tabela(execucao: Execucao, distribuicao: list[DistanciasDoGrupo]) -> str:
    indexacao = execucao.coleta.indexacao
    corte = execucao.coleta.corte_distancia
    linhas = [
        f"# Avaliação de {execucao.quando:%Y-%m-%d %H:%M}",
        "",
        f"- Indexação {indexacao.id}: {indexacao.modelo}, chunking {descrever_chunking(indexacao)}"
        f", criada em {indexacao.criada_em:%Y-%m-%d}",
        f"- Corte de similaridade: {formatar_corte(corte)}",
        f"- Busca: {execucao.busca}",
        *(
            [
                f"- Reescrita da Pergunta: {execucao.reescrita}, com"
                f" {execucao.modelo_da_reescrita}; falhou em {falhas_da_reescrita(execucao)}"
                " Perguntas, que buscaram com a Pergunta original"
            ]
            if execucao.reescrita is not None
            else []
        ),
        f"- LLM: {execucao.modelo_llm or 'nenhum (modo só de recuperação)'}",
        *([f"- Prompt: {execucao.prompt}"] if execucao.prompt else []),
        *(
            [f"- Raciocínio do LLM: {descrever_raciocinio(execucao.pensar_llm)}"]
            if execucao.pensar_llm is not None
            else []
        ),
        f"- Reranker: {descrever_reranker(execucao)}",
        f"- Conjunto: `{execucao.conjunto}` ({len(execucao.coleta.resultados)} Perguntas,"
        f" sha256 {execucao.hash_conjunto[:12]})",
        "",
        "## Métricas",
        "",
    ]
    linhas += ["| Métrica | Valor |", "| --- | ---: |"]
    for campo, valor in dataclasses.asdict(execucao.metricas).items():
        linhas.append(f"| {ROTULOS[campo]} | {formatar_metrica(campo, valor)} |")
    linhas += [
        "",
        "## Por Pergunta",
        "",
        "| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos"
        " | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |",
    ]
    linhas += [_linha(r) for r in execucao.coleta.resultados]
    if execucao.reescrita is not None:
        linhas += _secao_da_reescrita(execucao.coleta.resultados)
    linhas += _secao_de_distancias(execucao.coleta.resultados, distribuicao)
    return "\n".join(linhas) + "\n"


def falhas_da_reescrita(execucao: Execucao) -> int:
    """Quantas Perguntas a reescrita não conseguiu reescrever (#108)."""
    return sum(r.falha_da_reescrita is not None for r in execucao.coleta.resultados)


def _celula(texto: str) -> str:
    """Texto do LLM numa célula de tabela Markdown: sem quebra de linha e com `|` escapado."""
    return " ".join(texto.split()).replace("|", "\\|")


def _secao_da_reescrita(resultados: Sequence[ResultadoColetado]) -> list[str]:
    """O texto com que a busca procurou em cada Pergunta, para ler ao lado das posições (#108)."""
    linhas = [
        "",
        "## Reescrita da Pergunta",
        "",
        "A busca procurou com a consulta; a Resposta, quando houve, viu a Pergunta original.",
        "",
        "| Pergunta | Consulta da busca | Reescrita (ms) |",
        "| --- | --- | ---: |",
    ]
    for r in resultados:
        if r.consulta_reescrita is not None:
            consulta = _celula(r.consulta_reescrita)
        else:
            consulta = f"a Pergunta original ({_celula(r.falha_da_reescrita or 'sem reescrita')})"
        latencia = "—" if r.latencia_reescrita_ms is None else f"{r.latencia_reescrita_ms:.0f}"
        linhas.append(f"| {r.pergunta.id} | {consulta} | {latencia} |")
    return linhas


def _secao_de_distancias(
    resultados: Sequence[ResultadoColetado], distribuicao: list[DistanciasDoGrupo]
) -> list[str]:
    linhas = [
        "",
        "## Distâncias",
        "",
        "Distância de cosseno entre a Pergunta e os Trechos da busca, antes do corte de"
        " similaridade (docs/conceitos/avaliacao.md, seção 10).",
        "",
    ]
    if not distribuicao:
        return [*linhas, "Esta execução não gravou as distâncias (resultado de antes da #68)."]
    linhas += [
        "### Por Tipo de pergunta",
        "",
        "| Tipo | Perguntas | Distância do 1º: mín. | mediana | máx."
        " | Diferença 1º–10º: mín. | mediana | máx. |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    linhas += [_linha_do_grupo(g) for g in distribuicao]
    linhas += [
        "",
        "### Por Pergunta, da mais próxima à mais distante",
        "",
        "| Pergunta | Tipo | Distância do 1º | Diferença 1º–10º | Posição do esperado | Recusa |",
        "| --- | --- | ---: | ---: | ---: | --- |",
    ]
    # Sem distância (a busca não devolveu nada) vai para o fim.
    medidos = [(distancia_do_1o(r), r) for r in resultados]
    ordenados = sorted(medidos, key=lambda par: (par[0] is None, par[0] or 0.0))
    for distancia, r in ordenados:
        posicao = posicao_do_esperado(r) if r.pergunta.respondivel else None
        celulas = [
            r.pergunta.id,
            r.pergunta.tipo.value,
            formatar_distancia(distancia),
            formatar_distancia(diferenca_do_1o_ao_10o(r)),
            "—" if posicao is None else str(posicao),
            _recusa(r),
        ]
        linhas.append("| " + " | ".join(celulas) + " |")
    return linhas


def nome_do_grupo(grupo: str) -> str:
    return "não respondíveis (todas)" if grupo == NAO_RESPONDIVEIS else grupo


def _linha_do_grupo(grupo: DistanciasDoGrupo) -> str:
    distancia, diferenca = grupo.distancia_do_1o, grupo.diferenca_do_1o_ao_10o
    celulas = [
        nome_do_grupo(grupo.grupo),
        str(distancia.perguntas),
        *_tres(distancia),
        *_tres(diferenca),
    ]
    return "| " + " | ".join(celulas) + " |"


def _tres(resumo: Resumo | None) -> list[str]:
    if resumo is None:
        return ["—"] * 3
    return [
        formatar_distancia(resumo.minimo),
        formatar_distancia(resumo.mediana),
        formatar_distancia(resumo.maximo),
    ]


def formatar_distancia(valor: float | None) -> str:
    return "—" if valor is None else f"{valor:.3f}".replace(".", ",")


def _recusa(r: ResultadoColetado) -> str:
    return "—" if r.recusa is None else ("sim" if r.recusa else "não")


def _linha(r: ResultadoColetado) -> str:
    artigos = (a for t in r.trechos[:K_RECALL] for a in artigos_do_trecho(t))
    primeiros = ", ".join(dict.fromkeys(artigos)) or "—"
    citadas = ", ".join(i for c in r.citacoes for i in c.dispositivos) or "—"
    invalidas = ", ".join(r.citacoes_invalidas) or "—"
    problemas = problemas_da_resposta(r)
    formato = "—" if problemas is None else ", ".join(problemas) or "ok"
    llm = "—" if r.latencia_llm_ms is None else f"{r.latencia_llm_ms:.0f}"
    celulas = [
        r.pergunta.id,
        r.pergunta.tipo.value,
        ", ".join(r.pergunta.artigos) or "—",
        primeiros,
        _recusa(r),
        citadas,
        invalidas,
        formato,
        f"{r.latencia_busca_ms:.0f}",
        llm,
    ]
    return "| " + " | ".join(celulas) + " |"


def formatar_metrica(campo: str, valor: float | int | None) -> str:
    if valor is None:
        return "—"
    if campo.endswith("_ms"):
        return f"{valor:.0f}"
    if isinstance(valor, int):
        return str(valor)
    return formatar_numero(valor)


def formatar_numero(valor: float) -> str:
    return f"{valor:.2f}".replace(".", ",")


def formatar_corte(corte: float | None) -> str:
    """Todas as casas do corte (0,725 não vira 0,72); None nos resultados de antes da #68."""
    return "não registrado" if corte is None else str(corte).replace(".", ",")
