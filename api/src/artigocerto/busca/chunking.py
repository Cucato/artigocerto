"""Chunking: os Dispositivos vigentes do Acervo → Trechos para a busca por similaridade.

Núcleo do RAG; o comportamento está explicado em docs/conceitos/chunking.md. O v1 (o de
produção) divide cada artigo sozinho; o v1 sem cabeçalho e o ingênuo existem para medir quanto
cada decisão do v1 vale (#70, seção 5 do conceito).
"""

from bisect import bisect_right
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import ClassVar

from artigocerto.normas.modelos import Dispositivo, TipoDispositivo

LIMITE_ARTIGO_TOKENS = 800
TAMANHO_JANELA_TOKENS = 400
TAMANHO_JANELA_INGENUO_TOKENS = 200
"""O tamanho médio de um Trecho do v1 (192 tokens na Indexação 4): o mesmo texto por Trecho."""
SOBREPOSICAO_INGENUO_TOKENS = 50

_SEPARADOR = " › "

Dispositivos = tuple[Dispositivo, ...]
PosicoesDosTokens = Callable[[str], list[tuple[int, int]]]
"""Onde cada token do texto começa e termina (em caracteres), no tokenizer do modelo."""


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
    """O texto que vai para o embedding (no v1, com o cabeçalho de contexto)."""
    dispositivos: tuple[str, ...]
    """Os `id_local` dos Dispositivos que este Trecho cobre."""
    artigo: str | None = None
    """O `id_local` do artigo do Trecho. None no chunking por artigo: é o artigo dividido."""


@dataclass(frozen=True)
class ChunkingPorArtigo:
    """O v1 e o v1 sem cabeçalho: cada artigo, sozinho, vira um ou mais Trechos."""

    cabecalho: bool = True
    limite_artigo: int = LIMITE_ARTIGO_TOKENS
    tamanho_janela: int = TAMANHO_JANELA_TOKENS

    @property
    def estrategia(self) -> str:
        return "v1" if self.cabecalho else "v1-sem-cabecalho"

    @property
    def parametros(self) -> dict[str, int]:
        return {"limite_artigo": self.limite_artigo, "tamanho_janela": self.tamanho_janela}


@dataclass(frozen=True)
class ChunkingIngenuo:
    """Janelas fixas de tokens sobre o texto corrido de cada Norma, ignorando os Dispositivos."""

    tamanho_janela: int = TAMANHO_JANELA_INGENUO_TOKENS
    sobreposicao: int = SOBREPOSICAO_INGENUO_TOKENS
    estrategia: ClassVar[str] = "ingenuo"

    @property
    def parametros(self) -> dict[str, int]:
        return {"tamanho_janela": self.tamanho_janela, "sobreposicao": self.sobreposicao}


Chunking = ChunkingPorArtigo | ChunkingIngenuo

V1 = ChunkingPorArtigo()
"""O chunking de produção."""

ESTRATEGIAS: dict[str, Chunking] = {
    c.estrategia: c for c in (V1, ChunkingPorArtigo(cabecalho=False), ChunkingIngenuo())
}
"""As estratégias da #70, pelo nome que a Indexação registra, com os parâmetros padrão."""


def dividir_em_trechos(
    artigo: ArtigoParaChunking,
    contar_tokens: Callable[[str], int],
    limite_artigo: int = LIMITE_ARTIGO_TOKENS,
    tamanho_janela: int = TAMANHO_JANELA_TOKENS,
    cabecalho: bool = True,
) -> list[TrechoNovo]:
    """Divide um artigo em Trechos (chunking v1, issue #5; sem cabeçalho, #70).

    O que precisa garantir:

    - Um Trecho por artigo quando o artigo cabe em `limite_artigo` tokens.
    - Artigos maiores viram janelas de Dispositivos consecutivos de até ~`tamanho_janela`
      tokens, cada uma começando pelo caput.
    - Nunca corta um Dispositivo; um inciso com suas alíneas é indivisível.
    - Com `cabecalho`, o cabeçalho de contexto no início do texto (Norma › hierarquia › artigo).
    - Cada Trecho informa os Dispositivos que cobre (`id_local`), porque é isso que permite
      validar as Citações.

    `contar_tokens` conta tokens no tokenizer do modelo de embedding (`Embedder.contar_tokens`).
    Os limites valem para o texto inteiro do Trecho, cabeçalho incluído quando há, porque é ele
    que o modelo lê. A janela é repartida em unidades indivisíveis: cada inciso do caput e cada
    parágrafo, com tudo o que vem abaixo dele (incisos do parágrafo, alíneas, itens). Uma
    unidade maior que a janela fica sozinha com o caput, mesmo passando de `tamanho_janela`:
    cortá-la seria pior.
    """
    primeira_linha = _cabecalho(artigo) if cabecalho else None
    inteiro = _trecho(primeira_linha, artigo.dispositivos)
    if contar_tokens(inteiro.texto) <= limite_artigo:
        return [inteiro]

    caput, unidades = _separar_caput(artigo)
    if not unidades:
        return [inteiro]
    janelas: list[Dispositivos] = []
    janela: Dispositivos = ()
    for unidade in unidades:
        candidata = janela + unidade
        texto_candidato = _trecho(primeira_linha, caput + candidata).texto
        if janela and contar_tokens(texto_candidato) > tamanho_janela:
            janelas.append(janela)
            janela = unidade
        else:
            janela = candidata
    janelas.append(janela)
    return [_trecho(primeira_linha, caput + janela) for janela in janelas]


def _cabecalho(artigo: ArtigoParaChunking) -> str:
    """Norma › hierarquia › artigo; a hierarquia some quando o artigo não tem."""
    partes = [
        f"{artigo.norma_nome_oficial} ({artigo.norma_apelido})",
        artigo.artigo.contexto,
        artigo.artigo.rotulo,
    ]
    return _SEPARADOR.join(p for p in partes if p)


def _trecho(cabecalho: str | None, dispositivos: Dispositivos) -> TrechoNovo:
    linhas = [_linha(d) for d in dispositivos]
    if cabecalho is not None:
        linhas.insert(0, cabecalho)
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


@dataclass(frozen=True)
class _Linha:
    """Uma linha do texto corrido: um Dispositivo, entre `inicio` e `fim` (em caracteres)."""

    inicio: int
    fim: int
    dispositivo: str
    artigo: str


def dividir_em_janelas(
    artigos: Sequence[ArtigoParaChunking],
    posicoes_dos_tokens: PosicoesDosTokens,
    tamanho_janela: int = TAMANHO_JANELA_INGENUO_TOKENS,
    sobreposicao: int = SOBREPOSICAO_INGENUO_TOKENS,
) -> list[TrechoNovo]:
    """Corta o texto corrido de uma Norma em janelas fixas de tokens (chunking ingênuo, #70).

    O que precisa garantir (docs/conceitos/chunking.md, seção 5.3):

    - `artigos` são os de uma Norma só, em ordem. O texto corrido tem um Dispositivo por linha,
      como a lei se lê: o rótulo do artigo no começo da primeira linha dele, sem cabeçalho.
    - Janelas de `tamanho_janela` tokens, cada uma começando `tamanho_janela - sobreposicao`
      tokens depois da anterior; a última termina no fim do texto e pode ser menor.
    - O texto da janela vai do começo do primeiro token ao fim do último: pode cortar um
      Dispositivo, ou uma palavra, ao meio.
    - A janela cobre todo Dispositivo de que tem pelo menos um caractere, em ordem. O rótulo do
      artigo ("Art. 50.") não é de nenhum Dispositivo: a janela que só pega ele não cobre o
      caput. O rótulo de um parágrafo ou de um inciso é do próprio Dispositivo.
    - O artigo da janela é aquele de que ela mostra mais caracteres de Dispositivos; no empate,
      o primeiro.
    - Uma janela sem nenhum Dispositivo (só a quebra entre duas linhas, ou o rótulo do artigo)
      não vira Trecho.

    `posicoes_dos_tokens` devolve, para cada token, onde ele começa e termina no texto, no
    tokenizer do modelo de embedding (`Embedder.posicoes_dos_tokens`).
    """
    if tamanho_janela <= 0 or not 0 <= sobreposicao < tamanho_janela:
        raise ValueError(
            f"janela de {tamanho_janela} tokens com sobreposição de {sobreposicao}: a"
            " sobreposição precisa ser menor que a janela, ou a janela não anda"
        )
    texto, linhas = _texto_corrido(artigos)
    tokens = posicoes_dos_tokens(texto)
    passo = tamanho_janela - sobreposicao
    janelas = []
    inicio = 0
    while inicio < len(tokens):
        fim = min(inicio + tamanho_janela, len(tokens))
        janela = _janela(texto, linhas, tokens[inicio][0], tokens[fim - 1][1])
        if janela is not None:
            janelas.append(janela)
        if fim == len(tokens):
            break
        inicio += passo
    return janelas


def _texto_corrido(artigos: Sequence[ArtigoParaChunking]) -> tuple[str, list[_Linha]]:
    """O texto da Norma, um Dispositivo por linha, e onde cada Dispositivo começa e termina.

    O rótulo do artigo abre a primeira linha dele, mas fica fora do Dispositivo dessa linha.
    """
    partes: list[str] = []
    linhas: list[_Linha] = []
    posicao = 0
    for artigo in artigos:
        for i, dispositivo in enumerate(artigo.dispositivos):
            if partes:
                partes.append("\n")
                posicao += 1
            if i == 0:
                rotulo = f"{artigo.artigo.rotulo} "
                partes.append(rotulo)
                posicao += len(rotulo)
            texto = _linha(dispositivo)
            partes.append(texto)
            linhas.append(
                _Linha(posicao, posicao + len(texto), dispositivo.id_local, artigo.artigo.id_local)
            )
            posicao += len(texto)
    return "".join(partes), linhas


def _janela(texto: str, linhas: list[_Linha], inicio: int, fim: int) -> TrechoNovo | None:
    """A janela entre os caracteres `inicio` e `fim`; None se não pega nenhum Dispositivo.

    As linhas estão em ordem e não se sobrepõem: a busca binária acha a primeira que termina
    depois do começo da janela, e a varredura para na primeira que começa depois do fim.
    """
    cobertas = []
    for linha in linhas[bisect_right(linhas, inicio, key=lambda linha: linha.fim) :]:
        if linha.inicio >= fim:
            break
        caracteres = min(linha.fim, fim) - max(linha.inicio, inicio)
        if caracteres > 0:
            cobertas.append((linha, caracteres))
    if not cobertas:
        return None
    por_artigo: dict[str, int] = {}
    for linha, caracteres in cobertas:
        por_artigo[linha.artigo] = por_artigo.get(linha.artigo, 0) + caracteres
    # `max` devolve o primeiro dos empatados, e o dict guarda a ordem da Norma.
    artigo = max(por_artigo, key=por_artigo.__getitem__)
    return TrechoNovo(texto[inicio:fim], tuple(linha.dispositivo for linha, _ in cobertas), artigo)
