"""Comparação de execuções: várias execuções do `avaliar` numa tabela Markdown (#68).

Para os ADRs dos experimentos da fase 2 (modelos de embedding na #69, chunking na #70, corte na
#71). Conceito em docs/conceitos/avaliacao.md, seção 11.2.
"""

from collections.abc import Callable, Sequence
from functools import partial

from artigocerto.avaliacao.coleta import ResultadoColetado
from artigocerto.avaliacao.conjunto import CasoDificil
from artigocerto.avaliacao.metricas import (
    acertou_em_k,
    chance_de_acaso,
    citou_artigo_esperado,
    diferenca_do_1o_ao_10o,
    distancia_do_1o,
    posicao_do_esperado,
    reciproca,
    resumir,
)
from artigocerto.avaliacao.relatorio import (
    ROTULOS,
    Execucao,
    descrever_chunking,
    descrever_raciocinio_da_execucao,
    descrever_reranker,
    formatar_corte,
    formatar_distancia,
    formatar_metrica,
    formatar_numero,
)
from artigocerto.avaliacao.revisao import Veredito, contrarias_por_pergunta

Medida = Callable[[ResultadoColetado], float | None]
Pontuacao = Callable[[ResultadoColetado], float]
"""O quanto uma Pergunta respondível vale numa métrica de recuperação: 0 ou 1, ou 1/posição."""


def comparar(execucoes: Sequence[tuple[str, Execucao]]) -> str:
    """Uma coluna por execução (com o nome do diretório) e uma linha por item.

    Função pura. Configuração primeiro (Indexação, modelo, chunking, corte, busca, reescrita,
    reranker, LLM, Conjunto), depois as métricas gravadas e, por fim, as distâncias, nas
    respondíveis e nas não respondíveis: "mediana (mín.–máx.)". O que uma execução não mediu
    (uma métrica mais nova que ela, ou distâncias de antes da #68) fica "—", nunca 0. Avisa,
    acima da tabela, quando os Conjuntos ou os modelos de embedding são diferentes.

    Para a comparação de modelos (#69): recall@5 e MRR só das Perguntas com cada caso difícil
    (#46), e cada coluna contra a primeira, Pergunta por Pergunta, com o teste de sinal; para o
    corte (#71), também a Recusa correta e a indevida; para o LLM (#114), o Acerto de artigo;
    para o prompt (#73), a variante e os
    vereditos da revisão dos decisivos; para o raciocínio (#110), se ele estava ligado. Depois
    da tabela principal, a posição do artigo esperado em cada Pergunta respondível.
    """
    if not execucoes:
        raise ValueError("nenhuma execução para comparar")
    if incompletas := [nome for nome, e in execucoes if not e.completa]:
        raise ValueError(f"execuções incompletas não se comparam: {', '.join(incompletas)}")
    todas = [e for _, e in execucoes]
    linhas = ["| Execução | " + " | ".join(nome for nome, _ in execucoes) + " |"]
    linhas.append("| --- |" + " --- |" * len(execucoes))

    def linha(rotulo: str, celula: Callable[[Execucao], str]) -> None:
        linhas.append(f"| {rotulo} | " + " | ".join(celula(e) for e in todas) + " |")

    linha("Data", lambda e: f"{e.quando:%Y-%m-%d %H:%M}")
    linha("Indexação", lambda e: str(e.coleta.indexacao.id))
    linha("Modelo de embedding", _modelo)
    linha("Chunking", lambda e: descrever_chunking(e.coleta.indexacao))
    linha("Corte de similaridade", lambda e: formatar_corte(e.coleta.corte_distancia))
    linha("Busca", lambda e: str(e.busca))
    linha("Reescrita", lambda e: "nenhuma" if e.reescrita is None else str(e.reescrita))
    linha("Reranker", descrever_reranker)
    linha("LLM", lambda e: e.apelido_do_llm or "nenhum (só recuperação)")
    linha("Prompt", _prompt)
    linha("Raciocínio do LLM", _raciocinio)
    linha("Conjunto", lambda e: f"`{e.conjunto}` ({len(e.coleta.resultados)} Perguntas)")
    for campo, rotulo in ROTULOS.items():
        linha(rotulo, partial(_metrica, campo))
    for caso, nome_do_caso in _CASOS.items():
        linha(f"recall@5, {nome_do_caso}", partial(_por_caso, caso=caso, medida=acertou_em_k))
        linha(f"MRR, {nome_do_caso}", partial(_por_caso, caso=caso, medida=reciproca))
    primeira = todas[0]
    linha("recall@5 contra a 1ª coluna", partial(_contra, primeira=primeira, medida=acertou_em_k))
    linha("MRR contra a 1ª coluna", partial(_contra, primeira=primeira, medida=reciproca))
    linha("Acerto de artigo contra a 1ª coluna", partial(_contra_no_acerto, primeira=primeira))
    linha(
        "Recusa correta contra a 1ª coluna",
        partial(_contra_na_recusa, primeira=primeira, respondiveis=False),
    )
    linha(
        "Recusa indevida contra a 1ª coluna",
        partial(_contra_na_recusa, primeira=primeira, respondiveis=True),
    )
    linha("Contrárias aos decisivos (revisão)", _contrarias)
    linha("Vereditos: respeita / contraria / não responde", _vereditos)
    linha(
        "Contrárias aos decisivos contra a 1ª coluna",
        partial(_contra_na_revisao, primeira=primeira),
    )
    medidas: list[tuple[str, Medida]] = [
        ("Distância do 1º Trecho", distancia_do_1o),
        ("Diferença 1º–10º", diferenca_do_1o_ao_10o),
    ]
    for nome, medida in medidas:
        for respondiveis, grupo in ((True, "respondíveis"), (False, "não respondíveis")):
            linha(f"{nome}, {grupo}", partial(_faixa, medida=medida, respondiveis=respondiveis))

    avisos = []
    if len({e.hash_conjunto for e in todas}) > 1:
        avisos.append(
            "> Atenção: as execuções não usaram o mesmo Conjunto de avaliação. Com outras"
            " Perguntas, recall e Recusa não se comparam diretamente."
        )
    if len({e.coleta.indexacao.hash_modelo for e in todas}) > 1:
        avisos.append(
            "> Atenção: modelos de embedding diferentes. Cada um tem a sua escala de distância:"
            " compare a separação entre respondíveis e não respondíveis dentro de cada coluna,"
            " não os números de uma coluna com os de outra."
        )
    # Uma linha em branco depois de cada aviso: sem ela, o Markdown junta os dois num parágrafo.
    cabecalho = [parte for aviso in avisos for parte in (aviso, "")]
    return "\n".join([*cabecalho, *linhas, *_posicoes(execucoes)]) + "\n"


def _modelo(execucao: Execucao) -> str:
    """Apelido, dimensão e o começo do hash, que identifica o modelo mesmo sem o arquivo.

    Os resultados de antes da #68 não gravavam o arquivo: o apelido sai sem a variante (`int8`),
    e o hash mostra que é o mesmo modelo das execuções novas.
    """
    indexacao = execucao.coleta.indexacao
    sem_arquivo = "" if indexacao.arquivo_modelo else " (arquivo não registrado)"
    return (
        f"{indexacao.apelido_do_modelo}{sem_arquivo}, {indexacao.dimensao} dim.,"
        f" sha256 {indexacao.hash_modelo[:8]}"
    )


def _metrica(campo: str, execucao: Execucao) -> str:
    # `ler_execucao` recusa as incompletas, as únicas sem métricas.
    return formatar_metrica(campo, getattr(execucao.metricas, campo, None))


def _faixa(execucao: Execucao, medida: Medida, respondiveis: bool) -> str:
    """ "mediana (mín.–máx.)" da medida no grupo; "—" se nenhuma Pergunta do grupo a tem."""
    resumo = resumir(
        [medida(r) for r in execucao.coleta.resultados if r.pergunta.respondivel is respondiveis]
    )
    if resumo is None:
        return "—"
    return (
        f"{formatar_distancia(resumo.mediana)}"
        f" ({formatar_distancia(resumo.minimo)}–{formatar_distancia(resumo.maximo)})"
    )


_CASOS = {CasoDificil.HISTORIA: "com história", CasoDificil.SINONIMO_LEIGO: "com sinônimo leigo"}


def _respondiveis(execucao: Execucao) -> dict[str, ResultadoColetado]:
    return {r.pergunta.id: r for r in execucao.coleta.resultados if r.pergunta.respondivel}


def _por_caso(execucao: Execucao, caso: CasoDificil, medida: Pontuacao) -> str:
    """A média da medida nas respondíveis com o caso, e quantas são; "—" se nenhuma."""
    valores = [medida(r) for r in _respondiveis(execucao).values() if caso in r.pergunta.casos]
    if not valores:
        return "—"
    return f"{formatar_numero(sum(valores) / len(valores))} ({len(valores)})"


def _contra(execucao: Execucao, primeira: Execucao, medida: Pontuacao) -> str:
    """Em quantas Perguntas a coluna ganha e perde da primeira, e a chance de ser acaso.

    "—" na própria primeira e quando os Conjuntos são diferentes: sem as mesmas Perguntas, não
    há par para comparar.
    """
    if execucao is primeira or execucao.hash_conjunto != primeira.hash_conjunto:
        return "—"
    base = _respondiveis(primeira)
    ganhos = perdas = 0
    for id_pergunta, resultado in _respondiveis(execucao).items():
        if id_pergunta in base:
            agora, antes = medida(resultado), medida(base[id_pergunta])
            ganhos += agora > antes
            perdas += agora < antes
    return _placar(ganhos, perdas)


def _contra_no_acerto(execucao: Execucao, primeira: Execucao) -> str:
    """Em quantas respondíveis a coluna cita o artigo esperado onde a primeira não citou, e o
    contrário (#114, llm-por-api.md, seção 14). "—" quando uma das duas não rodou o LLM."""
    if execucao.so_recuperacao or primeira.so_recuperacao:
        return "—"
    return _contra(execucao, primeira, lambda r: float(citou_artigo_esperado(r)))


def _contra_na_recusa(execucao: Execucao, primeira: Execucao, respondiveis: bool) -> str:
    """Em quantas Perguntas a Recusa da coluna melhora e piora contra a primeira (#71).

    Nas não respondíveis, ganha quem recusa onde a primeira respondeu; nas respondíveis, ganha
    quem responde onde a primeira recusou. "—" na própria primeira, com Conjuntos diferentes e
    quando uma das duas não rodou o LLM.
    """
    if (
        execucao is primeira
        or execucao.hash_conjunto != primeira.hash_conjunto
        or execucao.so_recuperacao
        or primeira.so_recuperacao
    ):
        return "—"
    base = {r.pergunta.id: r for r in primeira.coleta.resultados}
    ganhos = perdas = 0
    for resultado in execucao.coleta.resultados:
        antes = base.get(resultado.pergunta.id)
        if resultado.pergunta.respondivel is not respondiveis or antes is None:
            continue
        # Uma falha do LLM (#114) não é Recusa, como na métrica: tirá-la daqui a esconderia.
        if not resultado.rodou_o_llm or not antes.rodou_o_llm:
            continue
        recusou, recusava = bool(resultado.recusa), bool(antes.recusa)
        if recusou == recusava:
            continue
        # Recusar é acerto na não respondível e erro na respondível.
        melhorou = recusou is not respondiveis
        ganhos += melhorou
        perdas += not melhorou
    return _placar(ganhos, perdas)


def _prompt(execucao: Execucao) -> str:
    if execucao.so_recuperacao:
        return "—"
    return execucao.prompt or "não registrado"


def _raciocinio(execucao: Execucao) -> str:
    if execucao.so_recuperacao:
        return "—"
    return descrever_raciocinio_da_execucao(execucao)


def _contrarias(execucao: Execucao) -> str:
    """ "3 de 20", das Respostas já revisadas, e quantas faltam; "—" sem `revisao.yaml`."""
    revisao = execucao.revisao
    if revisao is None:
        return "—"
    pendentes = revisao.contar(Veredito.PENDENTE)
    texto = f"{revisao.contar(Veredito.CONTRARIA)} de {len(revisao.vereditos) - pendentes}"
    return f"{texto} ({pendentes} pendentes)" if pendentes else texto


def _vereditos(execucao: Execucao) -> str:
    revisao = execucao.revisao
    if revisao is None:
        return "—"
    vereditos = (Veredito.RESPEITA, Veredito.CONTRARIA, Veredito.NAO_RESPONDE)
    return " / ".join(str(revisao.contar(v)) for v in vereditos)


def _contra_na_revisao(execucao: Execucao, primeira: Execucao) -> str:
    """Em quantas Perguntas a coluna deixa de contrariar um decisivo, e em quantas passa a (#73).

    Ganha também quem troca a Resposta contrária por uma Recusa: a Recusa já é perda na linha da
    Recusa indevida. Pendentes ficam de fora. "—" na própria primeira, com Conjuntos diferentes
    e quando uma das duas não tem revisão.
    """
    if (
        execucao is primeira
        or execucao.hash_conjunto != primeira.hash_conjunto
        or execucao.revisao is None
        or primeira.revisao is None
    ):
        return "—"
    antes = contrarias_por_pergunta(primeira.coleta.resultados, primeira.revisao)
    agora = contrarias_por_pergunta(execucao.coleta.resultados, execucao.revisao)
    ganhos = perdas = 0
    for id_pergunta, contraria in agora.items():
        anterior = antes.get(id_pergunta)
        if contraria is None or anterior is None:
            continue
        ganhos += anterior and not contraria
        perdas += contraria and not anterior
    return _placar(ganhos, perdas)


def _placar(ganhos: int, perdas: int) -> str:
    return f"ganha {ganhos}, perde {perdas} ({_formatar_p(chance_de_acaso(ganhos, perdas))})"


def _formatar_p(p: float) -> str:
    """Três casas: com duas, 0,049 e 0,054 virariam os dois 0,05, dos dois lados do limite de 5%."""
    if p < 0.001:
        return "p < 0,001"
    return f"p = {p:.3f}".replace(".", ",")


def _posicoes(execucoes: Sequence[tuple[str, Execucao]]) -> list[str]:
    """Posição do 1º Trecho de artigo esperado, por Pergunta respondível e por execução.

    "fora" quando o artigo não veio entre os Trechos; "—" quando a execução não tem a Pergunta.
    """
    perguntas = {
        r.pergunta.id: r.pergunta
        for _, e in execucoes
        for r in e.coleta.resultados
        if r.pergunta.respondivel
    }
    if not perguntas:
        return []
    por_execucao = [_respondiveis(e) for _, e in execucoes]
    linhas = [
        "",
        "### Posição do artigo esperado, por Pergunta respondível",
        "",
        "| Pergunta | Casos | " + " | ".join(nome for nome, _ in execucoes) + " |",
        "| --- | --- |" + " ---: |" * len(execucoes),
    ]
    for id_pergunta, pergunta in perguntas.items():
        casos = ", ".join(_CASOS[c].removeprefix("com ") for c in pergunta.casos)
        celulas = [_posicao(resultados.get(id_pergunta)) for resultados in por_execucao]
        linhas.append(f"| `{id_pergunta}` | {casos} | " + " | ".join(celulas) + " |")
    return linhas


def _posicao(resultado: ResultadoColetado | None) -> str:
    if resultado is None:
        return "—"
    posicao = posicao_do_esperado(resultado)
    return "fora" if posicao is None else str(posicao)
