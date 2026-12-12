"""Resposta: o texto do LLM com os cartões de Citação montados do banco, nunca do texto do LLM."""

import re
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from typing import Literal

from psycopg import AsyncConnection
from pydantic import BaseModel

from artigocerto.busca.modelos import TrechoRecuperado
from artigocerto.resposta.fluxo import Geracao
from artigocerto.resposta.recusa import Recusa

LIMITE_DISPOSITIVOS_ARTIGO_CURTO = 10
"""Acima disto o artigo é longo: o cartão destaca o caput e os Dispositivos citados."""
URN_MARIA_DA_PENHA = "urn:lex:br:federal:lei:2006-08-07;11340"
"""Lei 11.340/2006: com Trecho dela, a tela mostra os canais de ajuda (Ligue 180 e 190).

Pela URN, e não pelo slug do manifesto: a URN identifica a Norma na fonte oficial e não muda.
"""


class DispositivoExibido(BaseModel):
    id: str
    """Id citável ("cdc:art49_cpt")."""
    rotulo: str
    texto_vigente: str
    notas_alteracao: list[str]
    destacado: bool
    """Só em artigo longo: o caput, os Dispositivos citados e os que os contêm."""


class CartaoDeCitacao(BaseModel):
    marcador: int
    norma_nome_oficial: str
    norma_apelido: str
    artigo_rotulo: str
    notas_alteracao: list[str]
    """Do artigo como um todo (ex.: "Artigo acrescido pela Lei nº 14.181...")."""
    dispositivos: list[DispositivoExibido]
    """Os Dispositivos vigentes do artigo, em ordem de leitura."""
    link_normas_leg_br: str
    link_planalto: str
    consultada_em: date


class Resposta(BaseModel):
    tipo: Literal["resposta"] = "resposta"
    texto: str
    """Com marcadores [n]; cada um aponta para o cartão de mesmo `marcador`."""
    cartoes: list[CartaoDeCitacao]
    tem_trecho_maria_da_penha: bool
    """Algum Trecho recuperado é da Lei Maria da Penha: a tela mostra os canais de ajuda."""


@dataclass(frozen=True)
class _Dispositivo:
    id: str
    tipo: str
    pai: str | None
    rotulo: str
    texto_vigente: str
    notas_alteracao: list[str]


@dataclass(frozen=True)
class _Artigo:
    nome_oficial: str
    apelido: str
    urn: str
    planalto_url: str
    consultada_em: date
    id_local: str
    id_original: str
    rotulo: str
    notas_alteracao: list[str]
    dispositivos: list[_Dispositivo]


# Os artigos dos Dispositivos citados, cada um com todos os seus Dispositivos vigentes.
_ARTIGOS_CITADOS = """
WITH citados AS (
    SELECT DISTINCT d.norma_id, d.artigo
    FROM dispositivo d
    JOIN norma n ON n.id = d.norma_id
    WHERE n.slug || ':' || d.id_local = ANY(%s)
)
SELECT n.slug, n.nome_oficial, n.apelido, n.urn, n.planalto_url, n.consultada_em,
       a.id_local, COALESCE(a.id_original, a.id_local), a.rotulo, a.notas_alteracao,
       d.id_local, d.tipo, d.pai, d.rotulo, d.texto_vigente, d.notas_alteracao,
       correcao.nota, correcao.conferida_em
FROM citados c
JOIN norma n ON n.id = c.norma_id
JOIN dispositivo a ON a.norma_id = c.norma_id AND a.id_local = c.artigo
JOIN dispositivo d ON d.norma_id = c.norma_id AND d.artigo = c.artigo
LEFT JOIN correcao ON correcao.id = d.correcao_ref
WHERE d.id <> a.id AND d.situacao = 'vigente'
ORDER BY n.id, d.ordem
"""


async def montar_resposta(
    conexao: AsyncConnection, geracao: Geracao, trechos: Sequence[TrechoRecuperado]
) -> Resposta | Recusa:
    """Um cartão por artigo citado, numerado na ordem em que o artigo aparece nas Citações.

    O LLM numera Citações, não artigos: o Qwen3 costuma fazer uma Citação por Dispositivo, e o
    mesmo artigo viraria vários cartões iguais. Por isso os marcadores do texto são renumerados
    para os cartões: o [n] do LLM vira o número do cartão (ou dos cartões) dos seus Dispositivos.

    `trechos` são os que passaram do corte e foram ao LLM. Basta um deles ser da Lei Maria da
    Penha, citado ou não, para a tela mostrar os canais de ajuda, também na Recusa.
    """
    maria_da_penha = any(t.norma_urn == URN_MARIA_DA_PENHA for t in trechos)
    if geracao.recusa:
        return Recusa(tem_trecho_maria_da_penha=maria_da_penha)
    citados = {i for c in geracao.citacoes for i in c.dispositivos}
    artigos, artigo_de = await _carregar_artigos(conexao, citados)
    numero_do_artigo: dict[str, int] = {}
    citados_do_artigo: dict[str, set[str]] = {}
    cartoes_do_marcador: dict[int, list[int]] = {}
    for citacao in geracao.citacoes:
        for id_citavel in citacao.dispositivos:
            # Ausente só se deixou de estar vigente depois da Indexação: não vira cartão.
            if (artigo := artigo_de.get(id_citavel)) is None:
                continue
            numero = numero_do_artigo.setdefault(artigo, len(numero_do_artigo) + 1)
            citados_do_artigo.setdefault(artigo, set()).add(id_citavel)
            numeros = cartoes_do_marcador.setdefault(citacao.marcador, [])
            if numero not in numeros:
                numeros.append(numero)
    if not numero_do_artigo:
        return Recusa(tem_trecho_maria_da_penha=maria_da_penha)
    cartoes = [
        _cartao(numero, artigos[artigo], citados_do_artigo[artigo])
        for artigo, numero in numero_do_artigo.items()
    ]
    cartao_do_id = {
        i: numero_do_artigo[artigo] for artigo, ids in citados_do_artigo.items() for i in ids
    }
    texto = _renumerar_marcadores(geracao.resposta, cartoes_do_marcador, cartao_do_id)
    return Resposta(texto=texto, cartoes=cartoes, tem_trecho_maria_da_penha=maria_da_penha)


async def _carregar_artigos(
    conexao: AsyncConnection, citados: set[str]
) -> tuple[dict[str, _Artigo], dict[str, str]]:
    """Artigos por id citável do artigo, e o artigo de cada Dispositivo."""
    cursor = await conexao.execute(_ARTIGOS_CITADOS, (sorted(citados),))
    artigos: dict[str, _Artigo] = {}
    artigo_de: dict[str, str] = {}
    for (
        slug,
        nome_oficial,
        apelido,
        urn,
        planalto_url,
        consultada_em,
        artigo_id_local,
        artigo_id_original,
        artigo_rotulo,
        artigo_notas,
        id_local,
        tipo,
        pai,
        rotulo,
        texto,
        notas,
        nota_da_correcao,
        correcao_conferida_em,
    ) in await cursor.fetchall():
        chave = f"{slug}:{artigo_id_local}"
        artigo = artigos.setdefault(
            chave,
            _Artigo(
                nome_oficial,
                apelido,
                urn,
                planalto_url,
                consultada_em,
                artigo_id_local,
                artigo_id_original,
                artigo_rotulo,
                artigo_notas,
                [],
            ),
        )
        id_citavel = f"{slug}:{id_local}"
        pai_citavel = f"{slug}:{pai}" if pai else None
        if nota_da_correcao is not None:
            notas = [*notas, _nota_de_correcao(nota_da_correcao, correcao_conferida_em)]
        artigo.dispositivos.append(
            _Dispositivo(id_citavel, tipo, pai_citavel, rotulo, texto, notas)
        )
        artigo_de[id_citavel] = chave
    return artigos, artigo_de


def _nota_de_correcao(nota: str, conferida_em: date) -> str:
    """A Correção de fonte vira mais uma Nota de alteração, dizendo que não é texto da fonte."""
    return f"{nota} (Correção de fonte do ArtigoCerto, conferida em {conferida_em:%d/%m/%Y})"


def _cartao(marcador: int, artigo: _Artigo, citados: set[str]) -> CartaoDeCitacao:
    destacados: set[str] = set()
    if len(artigo.dispositivos) > LIMITE_DISPOSITIVOS_ARTIGO_CURTO:
        pais = {d.id: d.pai for d in artigo.dispositivos}
        destacados = {d.id for d in artigo.dispositivos if d.tipo == "caput"}
        for id_citavel in citados:
            # Uma alínea citada leva junto o inciso que a contém: sozinha, ela não se lê.
            atual: str | None = id_citavel
            while atual in pais:
                destacados.add(atual)
                atual = pais[atual]
    return CartaoDeCitacao(
        marcador=marcador,
        norma_nome_oficial=artigo.nome_oficial,
        norma_apelido=artigo.apelido,
        artigo_rotulo=artigo.rotulo,
        notas_alteracao=artigo.notas_alteracao,
        dispositivos=[
            DispositivoExibido(
                id=d.id,
                rotulo=d.rotulo,
                texto_vigente=d.texto_vigente,
                notas_alteracao=d.notas_alteracao,
                destacado=d.id in destacados,
            )
            for d in artigo.dispositivos
        ],
        # Nas Normas estruturadas, o normas.leg.br só reconhece o id original (com o sufixo da
        # Norma que inseriu o artigo); nas demais ele é igual ao id local.
        link_normas_leg_br=f"https://normas.leg.br/?urn={artigo.urn}!{artigo.id_original}",
        link_planalto=artigo.planalto_url + _ancora_planalto(artigo.id_local),
        consultada_em=artigo.consultada_em,
    )


_ARTIGO_LEXML = re.compile(r"art(\d+)(?:-(\d+))?")


def _ancora_planalto(artigo_id_local: str) -> str:
    """ "art49" → "#art49"; artigo com letra, "art54-3" (54-C) → "#art54c", como no Planalto."""
    casado = _ARTIGO_LEXML.fullmatch(artigo_id_local)
    if casado is None:
        return ""
    numero, letra = casado.groups()
    return f"#art{numero}" + (chr(ord("a") + int(letra) - 1) if letra else "")


# "[2]", "[1, 3]", ou o próprio id no lugar do número, como o Qwen3 costuma escrever:
# "[cdc:art49_cpt]", "[cdc:art49_par1u, cdc:art49_cpt]". Só ids no formato do Acervo, para não
# confundir com texto entre colchetes ("[Atenção: o prazo é curto]"). Os espaços antes saem
# junto com um marcador removido; as quebras de linha, não.
_ITEM = r"(?:\d+|[a-z0-9-]+:[a-z0-9_-]+)"
_MARCADOR = re.compile(rf"( *)\[({_ITEM}(?: *, *{_ITEM})*)\]")
_REPETIDO = re.compile(r"(\[\d+\])(?: *\1)+")


def _renumerar_marcadores(
    texto: str, cartoes_do_marcador: dict[int, list[int]], cartao_do_id: dict[str, int]
) -> str:
    """Troca cada marcador do LLM pelos números dos cartões a que ele leva ("[1]", "[1][2]").

    Um id válido escrito como marcador vira o número do cartão do seu artigo. Um marcador cuja
    Citação foi descartada, ou um id inválido, sai do texto: não levaria a cartão nenhum.
    """

    def substituir(casado: re.Match[str]) -> str:
        espaco, conteudo = casado.groups()
        numeros: list[int] = []
        for item in (i.strip() for i in conteudo.split(",")):
            if item.isdigit():
                numeros.extend(cartoes_do_marcador.get(int(item), []))
            elif item in cartao_do_id:
                numeros.append(cartao_do_id[item])
        unicos = dict.fromkeys(numeros)
        return espaco + "".join(f"[{n}]" for n in unicos) if unicos else ""

    # "[1][2]" de dois Dispositivos do mesmo artigo viraria "[1][1]".
    return _REPETIDO.sub(r"\1", _MARCADOR.sub(substituir, texto))
