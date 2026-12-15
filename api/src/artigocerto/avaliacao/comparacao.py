"""Comparação de execuções: várias execuções do `avaliar` numa tabela Markdown (#68).

Para os ADRs dos experimentos da fase 2 (modelos de embedding na #69, chunking na #70, corte na
#71). Conceito em docs/conceitos/avaliacao.md, seção 11.2.
"""

from collections.abc import Callable, Sequence
from functools import partial

from artigocerto.avaliacao.coleta import ResultadoColetado
from artigocerto.avaliacao.conjunto import CasoDificil
from artigocerto.avaliacao.metricas import (
    K_RECALL,
    chance_de_acaso,
    diferenca_do_1o_ao_10o,
    distancia_do_1o,
    posicao_do_esperado,
    resumir,
)
from artigocerto.avaliacao.relatorio import (
    ROTULOS,
    Execucao,
    descrever_chunking,
    formatar_corte,
    formatar_distancia,
    formatar_metrica,
    formatar_numero,
)

Medida = Callable[[ResultadoColetado], float | None]
Pontuacao = Callable[[ResultadoColetado], float]
"""O quanto uma Pergunta respondível vale numa métrica de recuperação: 0 ou 1, ou 1/posição."""


def comparar(execucoes: Sequence[tuple[str, Execucao]]) -> str:
    """Uma coluna por execução (com o nome do diretório) e uma linha por item.

    Função pura. Configuração primeiro (Indexação, modelo, chunking, corte, LLM, Conjunto),
    depois as métricas gravadas e, por fim, as distâncias, nas respondíveis e nas não
    respondíveis: "mediana (mín.–máx.)". O que uma execução não mediu (uma métrica mais nova
    que ela, ou distâncias de antes da #68) fica "—", nunca 0. Avisa, acima da tabela, quando
    os Conjuntos ou os modelos de embedding são diferentes.

    Para a comparação de modelos (#69): recall@5 e MRR só das Perguntas com cada caso difícil
    (#46), e cada coluna contra a primeira, Pergunta por Pergunta, com o teste de sinal. Depois
    da tabela principal, a posição do artigo esperado em cada Pergunta respondível.
    """
    if not execucoes:
        raise ValueError("nenhuma execução para comparar")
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
    linha("LLM", lambda e: e.modelo_llm or "nenhum (só recuperação)")
    linha("Conjunto", lambda e: f"`{e.conjunto}` ({len(e.coleta.resultados)} Perguntas)")
    for campo, rotulo in ROTULOS.items():
        linha(rotulo, partial(_metrica, campo))
    for caso, nome_do_caso in _CASOS.items():
        linha(f"recall@5, {nome_do_caso}", partial(_por_caso, caso=caso, medida=_acertou))
        linha(f"MRR, {nome_do_caso}", partial(_por_caso, caso=caso, medida=_reciproca))
    primeira = todas[0]
    linha("recall@5 contra a 1ª coluna", partial(_contra, primeira=primeira, medida=_acertou))
    linha("MRR contra a 1ª coluna", partial(_contra, primeira=primeira, medida=_reciproca))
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
    return formatar_metrica(campo, getattr(execucao.metricas, campo))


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


def _acertou(resultado: ResultadoColetado) -> float:
    """1 se o artigo esperado veio nos 5 primeiros Trechos: o recall@5 de uma Pergunta."""
    posicao = posicao_do_esperado(resultado)
    return float(posicao is not None and posicao <= K_RECALL)


def _reciproca(resultado: ResultadoColetado) -> float:
    """1/posição do artigo esperado, 0 se não veio: o MRR de uma Pergunta."""
    posicao = posicao_do_esperado(resultado)
    return 0.0 if posicao is None else 1 / posicao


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
    p = formatar_numero(chance_de_acaso(ganhos, perdas))
    return f"ganha {ganhos}, perde {perdas} (p = {p})"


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
