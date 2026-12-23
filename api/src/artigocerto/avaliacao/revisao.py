"""Revisão das Respostas com Dispositivos decisivos (#44, #73): a lista e os vereditos.

Núcleo do RAG (CLAUDE.md, "Regra de aprendizado"); o conceito está em
docs/conceitos/avaliacao.md, seção 12. O `avaliar` grava a lista (`revisao.md`) e o modelo dos
vereditos (`revisao.yaml`) ao lado do resultado; quem revisa preenche o YAML, e o `comparar` o lê.
"""

import json
from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any

import yaml

from artigocerto.avaliacao.coleta import ResultadoColetado
from artigocerto.avaliacao.conjunto import artigo_do_dispositivo

ARQUIVO_LISTA = "revisao.md"
ARQUIVO_VEREDITOS = "revisao.yaml"


class Veredito(StrEnum):
    PENDENTE = "pendente"
    RESPEITA = "respeita"
    """Responde à dúvida sem contrariar nenhum decisivo, cite-o ou não."""
    CONTRARIA = "contraria"
    """Afirma ou leva a concluir o oposto de um decisivo: o erro da #44."""
    NAO_RESPONDE = "nao_responde"
    """Fala de outra coisa e não diz nada sobre a dúvida."""


class RevisaoInvalida(Exception):
    pass


@dataclass(frozen=True)
class Revisao:
    revisor: str | None
    vereditos: dict[str, Veredito]
    """Id da Pergunta → veredito; uma entrada para cada Resposta de `a_revisar`."""
    notas: dict[str, str]
    """Só as Perguntas com nota."""

    def contar(self, veredito: Veredito) -> int:
        return sum(v is veredito for v in self.vereditos.values())


def com_decisivos(resultados: Sequence[ResultadoColetado]) -> list[ResultadoColetado]:
    """As Perguntas da lista: as que têm decisivos, quando o LLM rodou."""
    return [r for r in resultados if r.pergunta.decisivos and r.recusa is not None]


def a_revisar(resultados: Sequence[ResultadoColetado]) -> list[ResultadoColetado]:
    """Das Perguntas da lista, as que têm Resposta: uma Recusa não tem o que contrariar."""
    return [r for r in com_decisivos(resultados) if r.recusa is False]


@dataclass(frozen=True)
class OndeEstava:
    """Onde o decisivo estava no caminho da Pergunta: separa o erro da busca do erro do LLM."""

    decisivo: str
    na_busca: int | None
    """Posição do 1º Trecho que cobre o decisivo, a partir de 1; None se a busca não o trouxe."""
    no_prompt: int | None
    """Posição do artigo do decisivo no contexto, a partir de 1; None se ele não entrou."""
    artigos_no_prompt: int
    citado: bool


def onde_estava(resultado: ResultadoColetado, decisivo: str) -> OndeEstava:
    na_busca = next(
        (i for i, t in enumerate(resultado.trechos, 1) if decisivo in t.dispositivos), None
    )
    contexto = resultado.dispositivos_no_prompt or ()
    # Os ids do contexto vêm agrupados por artigo, na ordem do prompt.
    artigos = list(dict.fromkeys(artigo_do_dispositivo(i) for i in contexto))
    no_prompt = artigos.index(artigo_do_dispositivo(decisivo)) + 1 if decisivo in contexto else None
    citados = {i for c in resultado.citacoes for i in c.dispositivos}
    return OndeEstava(decisivo, na_busca, no_prompt, len(artigos), decisivo in citados)


def lista_de_revisao(
    resultados: Sequence[ResultadoColetado], textos: dict[str, str], execucao: str
) -> str:
    """A lista em Markdown. Função pura; `execucao` é a linha que diz de onde vieram as Respostas.

    Uma seção por Pergunta com decisivo, na ordem do Conjunto: Pergunta, Resposta, Citações e,
    por decisivo, onde ele estava e o texto dele. As Recusas aparecem, marcadas, fora da revisão.
    """
    lista = com_decisivos(resultados)
    # Calculado uma vez: o resumo e as tabelas de cada Pergunta não podem discordar.
    por_pergunta = [[onde_estava(r, d) for d in r.pergunta.decisivos] for r in lista]
    onde = [o for decisivos in por_pergunta for o in decisivos]
    citados = sum(o.citado for o in onde)
    sem_citacao = sum(o.no_prompt is not None and not o.citado for o in onde)
    fora = sum(o.na_busca is None for o in onde)
    linhas = [
        "# Revisão das Respostas com decisivos",
        "",
        f"- {execucao}",
        f"- {len(lista)} Perguntas com decisivos, {len(a_revisar(resultados))} com Resposta"
        f" para revisar; os vereditos vão em `{ARQUIVO_VEREDITOS}`, ao lado.",
        "- Como revisar: docs/conceitos/avaliacao.md, seção 12.",
        "",
        "## Onde estavam os decisivos",
        "",
        "| Situação | Decisivos |",
        "| --- | ---: |",
        f"| Citados | {citados} |",
        f"| No prompt, sem Citação | {sem_citacao} |",
        # Uma Citação só sobrevive à validação se o Dispositivo foi recuperado: as quatro
        # situações não se sobrepõem.
        f"| Na busca, fora do prompt | {len(onde) - citados - sem_citacao - fora} |",
        f"| Fora da busca | {fora} |",
    ]
    for numero, (resultado, decisivos) in enumerate(zip(lista, por_pergunta, strict=True), 1):
        linhas += ["", f"## {numero}. `{resultado.pergunta.id}`", ""]
        linhas += _secao(resultado, decisivos, textos)
    return "\n".join(linhas) + "\n"


def _secao(
    resultado: ResultadoColetado, decisivos: list[OndeEstava], textos: dict[str, str]
) -> list[str]:
    linhas = [_citacao(resultado.pergunta.pergunta), ""]
    if resultado.recusa:
        linhas += ["**Recusa**, fora da revisão.", ""]
    else:
        citacoes = " · ".join(
            f"[{c.marcador}] {', '.join(c.dispositivos)}" for c in resultado.citacoes
        )
        linhas += [f"**Resposta:** {resultado.resposta}", "", f"**Citações:** {citacoes}", ""]
    linhas += ["| Decisivo | Na busca | No prompt | Citado |", "| --- | ---: | --- | --- |"]
    for o in decisivos:
        celulas = [
            f"`{o.decisivo}`",
            "fora" if o.na_busca is None else str(o.na_busca),
            _no_prompt(resultado, o),
            "sim" if o.citado else "não",
        ]
        linhas.append("| " + " | ".join(celulas) + " |")
    linhas.append("")
    for o in decisivos:
        texto = textos.get(o.decisivo, "(texto não gravado)")
        linhas += [_citacao(f"**`{o.decisivo}`:** {texto}"), ">"]
    return linhas[:-1]


def _citacao(texto: str) -> str:
    """Um bloco de citação do Markdown; cada linha leva o "> ", ou a 2ª escapa do bloco."""
    return "\n".join(f"> {linha}".rstrip() for linha in texto.splitlines() or [""])


def _no_prompt(resultado: ResultadoColetado, o: OndeEstava) -> str:
    if o.no_prompt is not None:
        return f"artigo {o.no_prompt} de {o.artigos_no_prompt}"
    if o.na_busca is None:
        return "—"
    # A busca trouxe e o contexto não tem: o orçamento cortou, mesmo que tenha cortado tudo.
    if resultado.dispositivos_no_prompt is None:
        return "não registrado"
    return "cortado pelo orçamento"


def modelo_de_vereditos(resultados: Sequence[ResultadoColetado]) -> str:
    """O `revisao.yaml` a preencher: uma entrada `pendente` por Resposta a revisar."""
    linhas = [
        "# Vereditos da revisão das Respostas com decisivos",
        "# (docs/conceitos/avaliacao.md, seção 12). A lista está em",
        f"# {ARQUIVO_LISTA}, ao lado. Troque cada `pendente` por respeita, contraria ou",
        "# nao_responde, e escreva uma nota quando o caso não for óbvio.",
        "revisor: null",
    ]
    respostas = a_revisar(resultados)
    if not respostas:
        return "\n".join([*linhas, "respostas: {}"]) + "\n"
    linhas.append("respostas:")
    for resultado in respostas:
        # Entre aspas: um id como `no` ou `123` viraria booleano ou número no YAML.
        chave = json.dumps(resultado.pergunta.id)
        linhas += [f"  {chave}:", "    veredito: pendente", "    nota: null"]
    return "\n".join(linhas) + "\n"


def ler_vereditos(caminho: Path, resultados: Sequence[ResultadoColetado]) -> Revisao | None:
    """Os vereditos de uma execução; None se ela não tem `revisao.yaml`.

    Levanta `RevisaoInvalida` se o arquivo não fecha com a lista: uma Resposta a revisar sem
    entrada, uma entrada que não está na lista ou um veredito que não existe.
    """
    if not caminho.exists():
        return None
    try:
        dados = yaml.safe_load(caminho.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as erro:
        raise RevisaoInvalida(f"{caminho}: não consegui ler ({erro})") from erro
    revisor = dados.get("revisor") if isinstance(dados, dict) else None
    if revisor is not None and not isinstance(revisor, str):
        raise RevisaoInvalida(f"{caminho}: `revisor` deve ser um texto")
    respostas = respostas_da_lista(caminho, dados, resultados, RevisaoInvalida)
    vereditos: dict[str, Veredito] = {}
    notas: dict[str, str] = {}
    for id_pergunta, entrada in respostas.items():
        if not isinstance(entrada, dict):
            raise RevisaoInvalida(f"{caminho}: {id_pergunta}: esperava `veredito` e `nota`")
        try:
            vereditos[id_pergunta] = Veredito(str(entrada.get("veredito")))
        except ValueError as erro:
            validos = ", ".join(v.value for v in Veredito)
            raise RevisaoInvalida(
                f"{caminho}: {id_pergunta}: `veredito` deve ser um de: {validos}"
            ) from erro
        nota = entrada.get("nota")
        if nota is not None and not isinstance(nota, str):
            raise RevisaoInvalida(f"{caminho}: {id_pergunta}: `nota` deve ser um texto")
        if nota:
            notas[id_pergunta] = nota
    return Revisao(revisor, vereditos, notas)


def respostas_da_lista(
    caminho: Path, dados: Any, resultados: Sequence[ResultadoColetado], erro: type[Exception]
) -> dict[str, Any]:
    """O mapa `respostas` de um arquivo de vereditos, conferido contra a lista de revisão.

    Vale para o `revisao.yaml` e para o `juiz.yaml` (#113): uma entrada para cada Resposta de
    `a_revisar`, nenhuma a mais, e todos os ids como texto. Levanta `erro` no primeiro problema.
    """
    if not isinstance(dados, dict) or not isinstance(dados.get("respostas"), dict):
        raise erro(f"{caminho}: falta o mapa `respostas`")
    esperadas = {r.pergunta.id for r in a_revisar(resultados)}
    respostas: dict[Any, Any] = dados["respostas"]
    if fora_de_texto := [
        repr(id_pergunta) for id_pergunta in respostas if not isinstance(id_pergunta, str)
    ]:
        raise erro(
            f"{caminho}: ids que o YAML não leu como texto (ponha entre aspas):"
            f" {', '.join(fora_de_texto)}"
        )
    if sobrando := set(respostas) - esperadas:
        raise erro(f"{caminho}: fora da lista de revisão: {', '.join(sorted(sobrando))}")
    if faltando := esperadas - set(respostas):
        raise erro(f"{caminho}: sem veredito: {', '.join(sorted(faltando))}")
    return respostas


def contrarias_por_pergunta(
    resultados: Sequence[ResultadoColetado], revisao: Revisao
) -> dict[str, bool | None]:
    """Para cada Pergunta com decisivo: a Resposta contraria algum? None enquanto pendente.

    Uma Recusa não contraria nada: ela já conta como erro na Recusa indevida.
    """
    contrarias: dict[str, bool | None] = {}
    for resultado in com_decisivos(resultados):
        id_pergunta = resultado.pergunta.id
        veredito = revisao.vereditos.get(id_pergunta)
        if resultado.recusa:
            contrarias[id_pergunta] = False
        elif veredito is None or veredito is Veredito.PENDENTE:
            contrarias[id_pergunta] = None
        else:
            contrarias[id_pergunta] = veredito is Veredito.CONTRARIA
    return contrarias
