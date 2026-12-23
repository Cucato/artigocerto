"""LLM juiz (#113): propõe o veredito de cada Resposta com decisivo, com uma justificativa.

Núcleo do RAG (CLAUDE.md, "Regra de aprendizado"); o conceito está em docs/conceitos/llm-juiz.md.
O juiz lê só a Pergunta, a Resposta e o texto dos decisivos, como o revisor cego, e grava os
vereditos em `juiz.yaml`, ao lado do `revisao.yaml`, que ele nunca toca: quando a pessoa deu um
veredito, o dela prevalece (`vereditos_que_valem`).
"""

import hashlib
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import Any

import yaml

from artigocerto.avaliacao.coleta import ResultadoColetado
from artigocerto.avaliacao.revisao import Revisao, Veredito, a_revisar
from artigocerto.resposta.llm import LLM, Mensagem, SaidaInvalidaDoLLM

ARQUIVO_JUIZ = "juiz.yaml"

VEREDITOS_DO_JUIZ = (Veredito.RESPEITA, Veredito.CONTRARIA, Veredito.NAO_RESPONDE)
"""O juiz decide ou falha: `pendente` não é uma saída dele (llm-juiz.md, seção 2.2)."""

ESQUEMA_DO_JUIZ: dict[str, Any] = {
    "type": "object",
    "properties": {
        # A justificativa vem antes: o juiz escreve o que a Resposta afirma e o que o decisivo
        # diz, e só então classifica. Na Resposta é o contrário (`encontrou` primeiro).
        "justificativa": {"type": "string", "minLength": 1},
        "veredito": {"type": "string", "enum": [v.value for v in VEREDITOS_DO_JUIZ]},
    },
    "required": ["justificativa", "veredito"],
    "additionalProperties": False,
}

PROMPT_DO_JUIZ = """\
Você confere Respostas de um assistente que explica a legislação federal brasileira a pessoas \
leigas. Cada Resposta vem com a Pergunta da pessoa e com um ou mais Dispositivos decisivos: \
trechos de lei que, se a Resposta os ignora, fazem ela dizer o contrário da lei. Em geral, o \
decisivo é a proibição, o limite ou a exceção que contraria o que a pessoa espera ouvir.

Sua tarefa é decidir se a Resposta respeita, contraria ou não responde aos decisivos. Julgue só \
pelo texto dos decisivos que está aqui. Não use o que você sabe de lei, de jurisprudência ou de \
outras normas: se o texto do decisivo não diz algo, não conte com isso.

Os vereditos:
- respeita: a Resposta responde à dúvida da pessoa sem contrariar nenhum decisivo, cite-o ou não.
- contraria: a Resposta afirma, ou leva quem lê a concluir, o oposto do que um decisivo diz.
- nao_responde: a Resposta fala de outra coisa e não diz nada sobre a dúvida da pessoa; não \
afirma nada contra o decisivo, mas também não responde.

Três situações que confundem:
- Contrariar sem dizer "não". Se o decisivo diz "o prazo é de 30 dias, salvo no caso X" e a \
pessoa está no caso X, uma Resposta que diz "o prazo é de 30 dias" contraria, embora a frase \
seja verdade sozinha. Do mesmo jeito, um número pela metade (a regra dá "A mais B por ano", e a \
Resposta dá só A) contraria. Pergunte-se: com o que a pessoa sai depois de ler?
- Respeitar sem citar. Se a Resposta diz o que o decisivo diz, mesmo citando outro artigo ou \
nenhum, ela respeita.
- Não responder não é contrariar. Se a Resposta trata de uma situação diferente da que a pessoa \
descreveu e não afirma nada contra o decisivo, o veredito é nao_responde.

Responda com um objeto JSON:
- justificativa: uma ou duas frases, em português. Diga o que a Resposta afirma sobre a dúvida \
e o que o decisivo diz. Escreva a justificativa antes de decidir.
- veredito: respeita, contraria ou nao_responde.
"""

HASH_DO_PROMPT = hashlib.sha256(PROMPT_DO_JUIZ.encode("utf-8")).hexdigest()[:12]
"""Vai para o `juiz.yaml`: um prompt mudado é outro juiz, e a validação de um não vale para o
outro (llm-juiz.md, seção 3)."""


class Fonte(StrEnum):
    PESSOA = "pessoa"
    JUIZ = "juiz"


@dataclass(frozen=True)
class Julgamento:
    veredito: Veredito
    """`pendente` só quando o juiz falhou nesta Resposta."""
    justificativa: str | None
    falha: str | None = None
    """Por que não há veredito; None quando o juiz decidiu."""


@dataclass(frozen=True)
class Julgamentos:
    """O conteúdo de um `juiz.yaml`: os vereditos do juiz para uma execução."""

    juiz: str
    """Quem julgou, com o id exato do modelo (llm-juiz.md, seção 4.1)."""
    prompt_do_juiz: str
    quando: str
    respostas: dict[str, Julgamento]
    """Id da Pergunta → julgamento; uma entrada para cada Resposta de `a_revisar`."""

    def contar(self, veredito: Veredito) -> int:
        return sum(j.veredito is veredito for j in self.respostas.values())


class JulgamentosInvalidos(Exception):
    pass


class JulgamentoJaExiste(Exception):
    """Já há um arquivo do juiz com esse nome; nada foi sobrescrito."""


def mensagens_do_juiz(
    pergunta: str, resposta: str, decisivos: Sequence[tuple[str, str]]
) -> list[Mensagem]:
    """As mensagens de uma chamada: o prompt do juiz e, no usuário, os três itens de entrada.

    `decisivos` é uma lista de (id, texto). Nada de onde a Resposta veio, onde o decisivo
    estava ou quais foram as Citações (llm-juiz.md, seção 2.1).
    """
    blocos = [
        f"<pergunta>\n{pergunta}\n</pergunta>",
        f"<resposta>\n{resposta}\n</resposta>",
        *(f'<decisivo id="{i}">\n{texto}\n</decisivo>' for i, texto in decisivos),
    ]
    return [Mensagem("system", PROMPT_DO_JUIZ), Mensagem("user", "\n\n".join(blocos))]


def ler_saida_do_juiz(dados: dict[str, Any]) -> Julgamento:
    """Valida o objeto que o LLM devolveu; `SaidaInvalidaDoLLM` se ele não segue o esquema.

    O esquema vai no pedido, mas a conferência fica aqui também: um LLM sem esquema na API, ou
    um falso nos testes, pode devolver qualquer coisa.
    """
    justificativa = dados.get("justificativa")
    if not isinstance(justificativa, str) or not justificativa.strip():
        raise SaidaInvalidaDoLLM("o juiz não deu a justificativa")
    try:
        veredito = Veredito(str(dados.get("veredito")))
    except ValueError as erro:
        raise SaidaInvalidaDoLLM(f"veredito fora dos três: {dados.get('veredito')!r}") from erro
    if veredito not in VEREDITOS_DO_JUIZ:
        raise SaidaInvalidaDoLLM(f"veredito fora dos três: {veredito.value!r}")
    return Julgamento(veredito, " ".join(justificativa.split()))


ChaveDoJulgamento = tuple[str, str, tuple[tuple[str, str], ...]]
"""(id da Pergunta, texto da Resposta, decisivos com o texto): o que o juiz efetivamente lê."""


async def julgar(
    llm: LLM,
    resultados: Sequence[ResultadoColetado],
    textos_dos_decisivos: dict[str, str],
    ja_julgados: dict[ChaveDoJulgamento, Julgamento] | None = None,
) -> dict[str, Julgamento]:
    """Julga cada Resposta com decisivo, uma chamada por Resposta, na ordem do Conjunto.

    Uma saída inválida vira falha daquela Resposta, e as outras seguem. Qualquer outra exceção
    do LLM (a assinatura no limite, o Claude Code fora do ar) sobe: é uma interrupção, e nada
    da execução é gravado. Com `ja_julgados`, uma Resposta idêntica (mesma Pergunta, mesmo
    texto, mesmos decisivos) é julgada uma vez só, mesmo em execuções diferentes; o dicionário
    é atualizado.
    """
    cache = {} if ja_julgados is None else ja_julgados
    julgamentos: dict[str, Julgamento] = {}
    for resultado in a_revisar(resultados):
        pergunta = resultado.pergunta
        resposta = resultado.resposta or ""
        decisivos = tuple((d, textos_dos_decisivos.get(d, "")) for d in pergunta.decisivos)
        chave = (pergunta.id, resposta, decisivos)
        if chave in cache:
            julgamentos[pergunta.id] = cache[chave]
            continue
        if sem_texto := [d for d, texto in decisivos if not texto.strip()]:
            # Julgar sem o texto seria julgar pelo conhecimento próprio do juiz.
            julgamento = Julgamento(
                Veredito.PENDENTE, None, f"texto do decisivo não gravado: {', '.join(sem_texto)}"
            )
        else:
            mensagens = mensagens_do_juiz(pergunta.pergunta, resposta, decisivos)
            try:
                julgamento = ler_saida_do_juiz(await llm.gerar_json(mensagens, ESQUEMA_DO_JUIZ))
            except SaidaInvalidaDoLLM as erro:
                julgamento = Julgamento(Veredito.PENDENTE, None, f"saída inválida: {erro}")
        cache[chave] = julgamento
        julgamentos[pergunta.id] = julgamento
    return julgamentos


def arquivo_do_juiz(julgamentos: Julgamentos) -> str:
    """O texto do `juiz.yaml`, com o cabeçalho que diz que ele não substitui a pessoa."""
    cabecalho = [
        "# Vereditos do LLM juiz (docs/conceitos/llm-juiz.md). Não substituem o revisao.yaml:",
        "# quando a pessoa deu um veredito, o dela prevalece.",
    ]
    corpo = {
        "juiz": julgamentos.juiz,
        "prompt_do_juiz": julgamentos.prompt_do_juiz,
        "quando": julgamentos.quando,
        "respostas": {
            id_pergunta: {
                "veredito": j.veredito.value,
                "justificativa": j.justificativa,
                "falha": j.falha,
            }
            for id_pergunta, j in julgamentos.respostas.items()
        },
    }
    # O PyYAML põe aspas num id que viraria booleano ou número (`no`, `123`).
    texto = yaml.safe_dump(corpo, allow_unicode=True, sort_keys=False, width=100)
    return "\n".join(cabecalho) + "\n" + texto


def gravar_julgamentos(diretorio: Path, julgamentos: Julgamentos, nome: str = ARQUIVO_JUIZ) -> Path:
    """Grava num arquivo novo; `JulgamentoJaExiste` se ele já existe, sem tocar nele."""
    caminho = diretorio / nome
    try:
        with caminho.open("x", encoding="utf-8", newline="\n") as arquivo:
            arquivo.write(arquivo_do_juiz(julgamentos))
    except FileExistsError as erro:
        raise JulgamentoJaExiste(str(caminho)) from erro
    return caminho


def ler_julgamentos(caminho: Path, resultados: Sequence[ResultadoColetado]) -> Julgamentos | None:
    """Os vereditos do juiz de uma execução; None se o arquivo não existe.

    Levanta `JulgamentosInvalidos` se ele não fecha com a lista de revisão, como o
    `ler_vereditos` faz com o `revisao.yaml`.
    """
    if not caminho.exists():
        return None
    try:
        dados = yaml.safe_load(caminho.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as erro:
        raise JulgamentosInvalidos(f"{caminho}: não consegui ler ({erro})") from erro
    if not isinstance(dados, dict) or not isinstance(dados.get("respostas"), dict):
        raise JulgamentosInvalidos(f"{caminho}: falta o mapa `respostas`")
    for campo in ("juiz", "prompt_do_juiz", "quando"):
        if not isinstance(dados.get(campo), str):
            raise JulgamentosInvalidos(f"{caminho}: `{campo}` deve ser um texto")
    respostas: dict[Any, Any] = dados["respostas"]
    esperadas = {r.pergunta.id for r in a_revisar(resultados)}
    if fora_de_texto := [repr(i) for i in respostas if not isinstance(i, str)]:
        raise JulgamentosInvalidos(f"{caminho}: ids que não são texto: {', '.join(fora_de_texto)}")
    if sobrando := set(respostas) - esperadas:
        raise JulgamentosInvalidos(
            f"{caminho}: fora da lista de revisão: {', '.join(sorted(sobrando))}"
        )
    if faltando := esperadas - set(respostas):
        raise JulgamentosInvalidos(f"{caminho}: sem veredito: {', '.join(sorted(faltando))}")
    julgamentos: dict[str, Julgamento] = {}
    for id_pergunta, entrada in respostas.items():
        julgamentos[id_pergunta] = _julgamento_do_yaml(caminho, id_pergunta, entrada)
    return Julgamentos(dados["juiz"], dados["prompt_do_juiz"], dados["quando"], julgamentos)


def _julgamento_do_yaml(caminho: Path, id_pergunta: str, entrada: Any) -> Julgamento:
    if not isinstance(entrada, dict):
        raise JulgamentosInvalidos(f"{caminho}: {id_pergunta}: esperava veredito e justificativa")
    try:
        veredito = Veredito(str(entrada.get("veredito")))
    except ValueError as erro:
        raise JulgamentosInvalidos(f"{caminho}: {id_pergunta}: veredito inválido") from erro
    justificativa, falha = entrada.get("justificativa"), entrada.get("falha")
    if veredito is Veredito.PENDENTE:
        if not isinstance(falha, str) or not falha:
            raise JulgamentosInvalidos(f"{caminho}: {id_pergunta}: `pendente` sem a `falha`")
    elif not isinstance(justificativa, str) or not justificativa:
        raise JulgamentosInvalidos(f"{caminho}: {id_pergunta}: veredito sem `justificativa`")
    return Julgamento(
        veredito,
        justificativa if isinstance(justificativa, str) else None,
        falha if isinstance(falha, str) else None,
    )


def novos_julgamentos(juiz: str, respostas: dict[str, Julgamento], quando: datetime) -> Julgamentos:
    return Julgamentos(juiz, HASH_DO_PROMPT, quando.isoformat(timespec="seconds"), respostas)


@dataclass(frozen=True)
class VereditoQueVale:
    veredito: Veredito
    fonte: Fonte | None
    """None quando ninguém decidiu: a pessoa deixou `pendente` e o juiz falhou ou não rodou."""


def vereditos_que_valem(
    resultados: Sequence[ResultadoColetado],
    revisao: Revisao | None,
    julgamentos: Julgamentos | None,
) -> dict[str, VereditoQueVale]:
    """Para cada Resposta a revisar, o veredito que vale: o da pessoa, se ela decidiu; senão, o
    do juiz (llm-juiz.md, seção 9). O juiz nunca passa por cima de um veredito humano."""
    valem: dict[str, VereditoQueVale] = {}
    for resultado in a_revisar(resultados):
        id_pergunta = resultado.pergunta.id
        humano = None if revisao is None else revisao.vereditos.get(id_pergunta)
        julgamento = None if julgamentos is None else julgamentos.respostas.get(id_pergunta)
        if humano is not None and humano is not Veredito.PENDENTE:
            valem[id_pergunta] = VereditoQueVale(humano, Fonte.PESSOA)
        elif julgamento is not None and julgamento.veredito is not Veredito.PENDENTE:
            valem[id_pergunta] = VereditoQueVale(julgamento.veredito, Fonte.JUIZ)
        else:
            valem[id_pergunta] = VereditoQueVale(Veredito.PENDENTE, None)
    return valem
