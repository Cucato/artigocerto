"""Regras de Situação comuns aos dois parsers (HTML e árvore estruturada)."""

from artigocerto.normas.modelos import Dispositivo, Situacao, TipoDispositivo


def consolidar_situacao_dos_artigos(dispositivos: list[Dispositivo]) -> None:
    """Um artigo é vigente se algum Dispositivo dele for; senão herda a situação do caput."""
    por_artigo: dict[str, list[Dispositivo]] = {}
    for dispositivo in dispositivos:
        if dispositivo.tipo is not TipoDispositivo.ARTIGO and dispositivo.artigo:
            por_artigo.setdefault(dispositivo.artigo, []).append(dispositivo)
    for dispositivo in dispositivos:
        if dispositivo.tipo is TipoDispositivo.ARTIGO:
            filhos = por_artigo.get(dispositivo.id_local, [])
            if any(f.situacao is Situacao.VIGENTE for f in filhos):
                dispositivo.situacao = Situacao.VIGENTE
            elif filhos:
                dispositivo.situacao = filhos[0].situacao
