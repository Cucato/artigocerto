"""Chunking: os Dispositivos vigentes de um artigo → Trechos para a busca por similaridade.

Núcleo do RAG; o comportamento está explicado em docs/conceitos/chunking.md.
"""

from collections.abc import Callable
from dataclasses import dataclass

from artigocerto.normas.modelos import Dispositivo, TipoDispositivo

ESTRATEGIA = "v1"
LIMITE_ARTIGO_TOKENS = 800
TAMANHO_JANELA_TOKENS = 400

_SEPARADOR = " › "

Dispositivos = tuple[Dispositivo, ...]


@dataclass(frozen=True)
class ArtigoParaChunking:
    norma_nome_oficial: str
    norma_apelido: str
    """Ex.: "CDC". Só para o cabeçalho do Trecho, que ajuda a busca a casar o nome popular."""
    artigo: Dispositivo
    """O Dispositivo do tipo artigo (rótulo "Art. 49.", contexto hierárquico)."""
    dispositivos: tuple[Dispositivo, ...]
    """Os Dispositivos vigentes do artigo, em ordem de leitura, começando pelo caput."""


@dataclass(frozen=True)
class TrechoNovo:
    texto: str
    """O texto que vai para o embedding (com o cabeçalho de contexto)."""
    dispositivos: tuple[str, ...]
    """Os `id_local` dos Dispositivos que este Trecho cobre."""


def dividir_em_trechos(
    artigo: ArtigoParaChunking,
    contar_tokens: Callable[[str], int],
    limite_artigo: int = LIMITE_ARTIGO_TOKENS,
    tamanho_janela: int = TAMANHO_JANELA_TOKENS,
) -> list[TrechoNovo]:
    """Divide um artigo em Trechos (chunking v1, issue #5).

    O que precisa garantir:

    - Um Trecho por artigo quando o artigo cabe em `limite_artigo` tokens.
    - Artigos maiores viram janelas de Dispositivos consecutivos de até ~`tamanho_janela`
      tokens, cada uma começando pelo caput.
    - Nunca corta um Dispositivo; um inciso com suas alíneas é indivisível.
    - Cabeçalho de contexto no início do texto (Norma › hierarquia › artigo).
    - Cada Trecho informa os Dispositivos que cobre (`id_local`), porque é isso que permite
      validar as Citações.

    `contar_tokens` conta tokens no tokenizer do modelo de embedding (`Embedder.contar_tokens`).
    Os limites valem para o texto inteiro do Trecho, cabeçalho incluído, porque é ele que o
    modelo lê. A janela é repartida em unidades indivisíveis: cada inciso do caput e cada
    parágrafo, com tudo o que vem abaixo dele (incisos do parágrafo, alíneas, itens). Uma
    unidade maior que a janela fica sozinha com o caput, mesmo passando de `tamanho_janela`:
    cortá-la seria pior.
    """
    cabecalho = _cabecalho(artigo)
    inteiro = _trecho(cabecalho, artigo.dispositivos)
    if contar_tokens(inteiro.texto) <= limite_artigo:
        return [inteiro]

    caput, unidades = _separar_caput(artigo)
    if not unidades:
        return [inteiro]
    janelas: list[Dispositivos] = []
    janela: Dispositivos = ()
    for unidade in unidades:
        candidata = janela + unidade
        if janela and contar_tokens(_trecho(cabecalho, caput + candidata).texto) > tamanho_janela:
            janelas.append(janela)
            janela = unidade
        else:
            janela = candidata
    janelas.append(janela)
    return [_trecho(cabecalho, caput + janela) for janela in janelas]


def _cabecalho(artigo: ArtigoParaChunking) -> str:
    """Norma › hierarquia › artigo; a hierarquia some quando o artigo não tem."""
    partes = [
        f"{artigo.norma_nome_oficial} ({artigo.norma_apelido})",
        artigo.artigo.contexto,
        artigo.artigo.rotulo,
    ]
    return _SEPARADOR.join(p for p in partes if p)


def _trecho(cabecalho: str, dispositivos: Dispositivos) -> TrechoNovo:
    linhas = [cabecalho, *(_linha(d) for d in dispositivos)]
    return TrechoNovo("\n".join(linhas), tuple(d.id_local for d in dispositivos))


def _linha(dispositivo: Dispositivo) -> str:
    """O caput vai sem rótulo (o rótulo dele é só "caput"); os demais, com o rótulo oficial."""
    if dispositivo.tipo is TipoDispositivo.CAPUT:
        return dispositivo.texto_vigente
    return f"{dispositivo.rotulo} {dispositivo.texto_vigente}"


def _separar_caput(artigo: ArtigoParaChunking) -> tuple[Dispositivos, list[Dispositivos]]:
    """O caput, que se repete em toda janela, e as unidades indivisíveis que vêm depois dele.

    Uma unidade começa em cada filho direto do artigo ou do caput (parágrafo, inciso do caput)
    e leva junto os Dispositivos seguintes que descendem dele.
    """
    dispositivos = artigo.dispositivos
    caput: Dispositivos = ()
    if dispositivos and dispositivos[0].tipo is TipoDispositivo.CAPUT:
        caput, dispositivos = dispositivos[:1], dispositivos[1:]
    raizes = {artigo.artigo.id_local, *(d.id_local for d in caput)}
    unidades: list[list[Dispositivo]] = []
    for dispositivo in dispositivos:
        if unidades and dispositivo.pai is not None and dispositivo.pai not in raizes:
            unidades[-1].append(dispositivo)
        else:
            unidades.append([dispositivo])
    return caput, [tuple(u) for u in unidades]
