"""Parser da árvore estruturada com nós mínimos, no formato do JSON do normas.leg.br.

Os casos reais (LGPD, Código Civil) passam pela CLI em `test_ingestao.py`; aqui ficam os avisos
de versões que a ingestão ainda não sabe tratar (ADR 0003), que nenhuma Norma do Acervo tem.
"""

from typing import Any

from artigocerto.normas.parser_estruturado import ler_estruturado

URN = "urn:lex:br:federal:lei:2000-01-01;1"
TIPO = "https://normas.leg.br/tipo-de-dispositivo/?urn=urn:lex:br:tipo.dispositivo:"


def _no(
    id_local: str, tipo: str, versoes: list[dict[str, Any]], *filhos: dict[str, Any]
) -> dict[str, Any]:
    return {
        "legislationIdentifier": f"{URN}!{id_local}",
        "legislationType": {"@id": f"{TIPO}{tipo}"},
        "workExample": versoes,
        "hasPart": list(filhos),
    }


def _artigo_com_caput(*versoes_do_caput: dict[str, Any]) -> dict[str, Any]:
    caput = _no("art1_cpt", "caput", list(versoes_do_caput))
    versao_do_artigo = {"legislationType": "Original_Version", "name": "Art. 1º"}
    return {"hasPart": [_no("art1", "artigo", [versao_do_artigo], caput)]}


def test_versao_vigente_de_tipo_desconhecido_gera_aviso() -> None:
    resultado = ler_estruturado(
        _artigo_com_caput({"legislationType": "Nova_Version", "text": "Texto."})
    )

    assert resultado.avisos == ["art1_cpt: versão Nova_Version não mapeada"]
    assert resultado.dispositivos[1].texto_vigente == "Texto."


def test_tipo_desconhecido_no_historico_tambem_gera_aviso() -> None:
    resultado = ler_estruturado(
        _artigo_com_caput(
            {"legislationType": "Nova_Version", "legislationLegalForce": "NotInForce"},
            {"legislationType": "Original_Version", "text": "Texto."},
        )
    )

    assert resultado.avisos == ["art1_cpt: versão Nova_Version não mapeada"]


def test_decisao_judicial_de_inconstitucionalidade_gera_aviso() -> None:
    resultado = ler_estruturado(
        _artigo_com_caput(
            {
                "legislationType": "Court_Decision_Version",
                "additionalType": ["Court_Decision", "Declaração de Inconstitucionalidade"],
                "text": "Texto.",
            }
        )
    )

    assert resultado.avisos == [
        "art1_cpt: versão Court_Decision_Version (inconstitucionalidade) não mapeada"
    ]


def test_versao_com_dois_tipos_conhecidos_nao_gera_aviso() -> None:
    resultado = ler_estruturado(
        _artigo_com_caput(
            {
                "legislationType": "Renumbering_Version, Text_Change_Version",
                "legislationConsolidates": {"name": "Lei nº 2 de 01/01/2001"},
                "text": "Texto novo.",
            }
        )
    )

    assert resultado.avisos == []
    assert resultado.dispositivos[1].notas_alteracao == [
        "Renumerado pela Lei nº 2 de 01/01/2001",
        "Redação dada pela Lei nº 2 de 01/01/2001",
    ]
