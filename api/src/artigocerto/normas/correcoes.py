"""Correções de fonte (ADR 0003): ajustes curados à mão, aplicados sobre o snapshot no `carregar`.

O snapshot continua sendo o texto da fonte, sem ajuste nenhum; as regras de cada tipo de Correção
estão em docs/conceitos/correcoes-de-fonte.md.
"""

from dataclasses import dataclass, field, replace
from datetime import date
from pathlib import Path
from typing import Any

import yaml

from artigocerto.normas.modelos import Dispositivo, Situacao, TipoDispositivo
from artigocerto.normas.situacao import consolidar_situacao_dos_artigos


class CorrecaoInvalida(Exception):
    pass


_SEM_TEXTO_VIGENTE = (Situacao.REVOGADO, Situacao.VETADO)


@dataclass(frozen=True)
class Correcao:
    norma: str
    """Slug do manifesto."""
    dispositivo: str
    """Id local do Dispositivo corrigido, como no snapshot (na faixa, o primeiro artigo)."""
    causa: str
    """A Norma que causou a mudança, ou que deu o texto certo, num erro de texto."""
    nota: str
    """A Nota de alteração que o cartão da Citação mostra."""
    referencia: str
    conferida_em: date
    texto: str | None = None
    situacao: Situacao | None = None
    rotulo: str | None = None
    ate: str | None = None
    """Último artigo de uma faixa revogada (ex.: art757 a art802)."""
    id_novo: str | None = None
    """Renumeração: o id que o Dispositivo e os de dentro dele passam a ter."""
    incluir_depois_de: str | None = None
    """Inclusão de um Dispositivo que a fonte não tem, logo depois deste."""
    tipo: TipoDispositivo | None = None
    """Só na inclusão."""
    observacao: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.conferida_em, date):
            self._invalida("conferida_em deve ser uma data (AAAA-MM-DD)")
        if all(v is None for v in (self.texto, self.situacao, self.rotulo, self.id_novo)):
            self._invalida("diga o que muda: texto, situacao, rotulo ou id_novo")
        if self.situacao in _SEM_TEXTO_VIGENTE and self.texto is not None:
            self._invalida("Dispositivo revogado ou vetado não tem texto vigente")
        if self.ate is not None and (
            self.situacao not in _SEM_TEXTO_VIGENTE
            or self.rotulo is not None
            or self.id_novo is not None
            or self.incluir_depois_de is not None
        ):
            self._invalida("`ate` só vale para revogar ou vetar uma faixa de artigos")
        if self.incluir_depois_de is not None:
            if self.tipo is None or self.rotulo is None or self.texto is None:
                self._invalida("a inclusão precisa de tipo, rotulo e texto")
            if self.tipo is TipoDispositivo.ARTIGO or "_" not in self.dispositivo:
                self._invalida("a inclusão de artigo inteiro não é suportada")
            if self.id_novo is not None:
                self._invalida("inclusão e renumeração não se misturam")
        elif self.tipo is not None:
            self._invalida("`tipo` só vale na inclusão")
        if self.id_novo is not None:
            if self.texto is not None or self.situacao is not None:
                self._invalida("a renumeração só troca o id e o rótulo")
            if "_" not in self.dispositivo:
                self._invalida("a renumeração de artigo inteiro não é suportada")

    @property
    def id(self) -> str:
        """O que `dispositivo.correcao_ref` guarda: "estatuto-pessoa-idosa:art99_par1"."""
        return f"{self.norma}:{self.dispositivo}"

    @property
    def situacao_corrigida(self) -> Situacao | None:
        if self.situacao is None and self.texto is not None:
            return Situacao.VIGENTE  # texto corrigido é sempre Texto vigente
        return self.situacao

    def _invalida(self, motivo: str) -> None:
        raise CorrecaoInvalida(f"{self.id}: {motivo}")


@dataclass
class NormaCorrigida:
    dispositivos: list[Dispositivo]
    aplicadas: list[Correcao]
    referencias: dict[str, str]
    """id_local → id da Correção que mexeu no Dispositivo (a coluna `correcao_ref`)."""
    avisos: list[str] = field(default_factory=list)


def ler_correcoes(caminho: Path) -> list[Correcao]:
    """As Correções do arquivo versionado. O arquivo é obrigatório: sem ele, o `carregar` poria
    no banco o texto da fonte com os erros conhecidos, sem avisar."""
    if not caminho.exists():
        raise CorrecaoInvalida(f"{caminho} não existe; sem Correções, escreva `correcoes: []`")
    dados = yaml.safe_load(caminho.read_text(encoding="utf-8")) or {}
    correcoes = [_correcao(entrada) for entrada in dados.get("correcoes") or []]
    vistos: set[str] = set()
    for correcao in correcoes:
        if correcao.id in vistos:
            raise CorrecaoInvalida(f"{correcao.id}: Correção repetida")
        vistos.add(correcao.id)
    return correcoes


def _correcao(entrada: dict[str, Any]) -> Correcao:
    try:
        if "situacao" in entrada:
            entrada = {**entrada, "situacao": Situacao(entrada["situacao"])}
        if "tipo" in entrada:
            entrada = {**entrada, "tipo": TipoDispositivo(entrada["tipo"])}
        return Correcao(**entrada)
    except (TypeError, ValueError) as erro:
        onde = f"{entrada.get('norma')}:{entrada.get('dispositivo')}"
        raise CorrecaoInvalida(f"{onde}: {erro}") from erro


def ja_na_fonte(correcao: Correcao, dispositivos: list[Dispositivo]) -> bool:
    """Se a fonte já traz o que a Correção corrige: aí ela não é mais necessária.

    Levanta CorrecaoInvalida quando a Correção aponta para um Dispositivo que não existe.
    """
    por_id = {d.id_local: d for d in dispositivos}
    if correcao.incluir_depois_de is not None:
        _exigir(correcao, por_id, correcao.incluir_depois_de)
        return correcao.dispositivo in por_id
    if correcao.id_novo is not None:
        if correcao.dispositivo in por_id:
            return False
        _exigir(correcao, por_id, correcao.id_novo)
        return True
    return all(_ja_corrigido(correcao, d) for d in _alvos(correcao, dispositivos))


def aplicar_correcoes(dispositivos: list[Dispositivo], correcoes: list[Correcao]) -> NormaCorrigida:
    """Os Dispositivos da Norma com as Correções aplicadas, sem mexer na lista recebida."""
    corrigidos = [replace(d) for d in dispositivos]
    resultado = NormaCorrigida(corrigidos, [], {})
    for correcao in correcoes:
        # Contra a fonte, e não contra o que outra Correção do arquivo já mudou.
        if ja_na_fonte(correcao, dispositivos):
            resultado.avisos.append(
                f"{correcao.id}: a fonte já traz o que a Correção corrige; tire-a do arquivo"
            )
            continue
        if correcao.incluir_depois_de is not None:
            _incluir(correcao, corrigidos)
            resultado.referencias[correcao.dispositivo] = correcao.id
        elif correcao.id_novo is not None:
            _renumerar(correcao, corrigidos)
            resultado.referencias[correcao.id_novo] = correcao.id
        else:
            for alvo in _alvos(correcao, corrigidos):
                atingidos = [alvo]
                if correcao.situacao_corrigida in _SEM_TEXTO_VIGENTE:
                    atingidos += _descendentes(alvo, corrigidos)
                for dispositivo in atingidos:
                    _corrigir(correcao, dispositivo)
                    resultado.referencias[dispositivo.id_local] = correcao.id
        resultado.aplicadas.append(correcao)
    consolidar_situacao_dos_artigos(corrigidos)
    return resultado


def _exigir(correcao: Correcao, por_id: dict[str, Dispositivo], id_local: str) -> Dispositivo:
    if id_local not in por_id:
        raise CorrecaoInvalida(f"{correcao.id}: o Dispositivo {id_local} não está na fonte")
    return por_id[id_local]


def _alvos(correcao: Correcao, dispositivos: list[Dispositivo]) -> list[Dispositivo]:
    """O Dispositivo corrigido ou, numa faixa, os artigos entre `dispositivo` e `ate`."""
    por_id = {d.id_local: d for d in dispositivos}
    primeiro = _exigir(correcao, por_id, correcao.dispositivo)
    if correcao.ate is None:
        return [primeiro]
    ultimo = _exigir(correcao, por_id, correcao.ate)
    artigos = [d for d in dispositivos if d.tipo is TipoDispositivo.ARTIGO]
    if primeiro not in artigos or ultimo not in artigos:
        raise CorrecaoInvalida(f"{correcao.id}: a faixa vai de um artigo a outro")
    inicio, fim = artigos.index(primeiro), artigos.index(ultimo)
    if fim < inicio:
        raise CorrecaoInvalida(f"{correcao.id}: faixa invertida ({correcao.ate} vem antes)")
    return artigos[inicio : fim + 1]


def _ja_corrigido(correcao: Correcao, dispositivo: Dispositivo) -> bool:
    return (
        (correcao.texto is None or dispositivo.texto_vigente == correcao.texto)
        and (correcao.situacao_corrigida in (None, dispositivo.situacao))
        and (correcao.rotulo is None or dispositivo.rotulo == correcao.rotulo)
    )


def _corrigir(correcao: Correcao, dispositivo: Dispositivo) -> None:
    if (situacao := correcao.situacao_corrigida) is not None:
        dispositivo.situacao = situacao
        if situacao is not Situacao.VIGENTE:
            # Como a fonte faz com os revogados: sem Texto vigente.
            dispositivo.texto_vigente = ""
    if correcao.texto is not None:
        dispositivo.texto_vigente = correcao.texto
    if correcao.rotulo is not None:
        dispositivo.rotulo = correcao.rotulo


def _descendentes(dispositivo: Dispositivo, dispositivos: list[Dispositivo]) -> list[Dispositivo]:
    ids = {dispositivo.id_local}
    descendentes = []
    # A ordem do snapshot põe cada pai antes dos filhos.
    for candidato in dispositivos:
        if candidato.pai in ids:
            ids.add(candidato.id_local)
            descendentes.append(candidato)
    return descendentes


def _incluir(correcao: Correcao, dispositivos: list[Dispositivo]) -> None:
    assert correcao.incluir_depois_de is not None
    assert correcao.tipo is not None and correcao.rotulo is not None
    assert correcao.texto is not None
    por_id = {d.id_local: d for d in dispositivos}
    anterior = por_id[correcao.incluir_depois_de]
    # Ids do LexML são hierárquicos: o pai de "art94_par1u" é "art94".
    pai = _exigir(correcao, por_id, correcao.dispositivo.rsplit("_", 1)[0])
    if anterior.artigo != pai.artigo:
        raise CorrecaoInvalida(f"{correcao.id}: {correcao.incluir_depois_de} é de outro artigo")
    for dispositivo in dispositivos:
        if dispositivo.ordem > anterior.ordem:
            dispositivo.ordem += 1
    novo = Dispositivo(
        id_local=correcao.dispositivo,
        tipo=correcao.tipo,
        rotulo=correcao.rotulo,
        texto_vigente=correcao.texto,
        situacao=Situacao.VIGENTE,
        ordem=anterior.ordem + 1,
        contexto=anterior.contexto,
        pai=pai.id_local,
        artigo=pai.artigo,
    )
    dispositivos.insert(dispositivos.index(anterior) + 1, novo)


def _renumerar(correcao: Correcao, dispositivos: list[Dispositivo]) -> None:
    assert correcao.id_novo is not None
    antigo, novo = correcao.dispositivo, correcao.id_novo
    if any(d.id_local == novo for d in dispositivos):
        raise CorrecaoInvalida(f"{correcao.id}: o id {novo} já existe na fonte")
    alvo = next(d for d in dispositivos if d.id_local == antigo)
    for dispositivo in [alvo, *_descendentes(alvo, dispositivos)]:
        # "art260-5_cpt_inc2_dup2_ali1" → "art260-5_cpt_inc3_ali1".
        dispositivo.id_local = novo + dispositivo.id_local.removeprefix(antigo)
        if dispositivo is not alvo and dispositivo.pai is not None:
            dispositivo.pai = novo + dispositivo.pai.removeprefix(antigo)
    if correcao.rotulo is not None:
        alvo.rotulo = correcao.rotulo
