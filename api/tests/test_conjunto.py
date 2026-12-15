"""Leitura e validação do Conjunto de avaliação."""

from collections import Counter
from functools import cache
from pathlib import Path

import pytest

from artigocerto.avaliacao.conjunto import (
    CasoDificil,
    ConjuntoInvalido,
    PerguntaDeAvaliacao,
    TipoDePergunta,
    ler_conjunto,
)
from artigocerto.normas.correcoes import aplicar_correcoes, ler_correcoes
from artigocerto.normas.manifesto import ler_manifesto
from artigocerto.normas.modelos import Situacao
from artigocerto.normas.snapshot import ler_snapshot

DADOS = Path(__file__).resolve().parents[2] / "dados"

VALIDO = """
perguntas:
  - id: arrependimento-compra-online
    pergunta: "  Comprei um tênis pelo Instagram e não gostei. A loja tem que aceitar de volta? "
    tipo: respondivel
    artigos: [cdc:art49, comercio-eletronico:art5]
    dispositivos: [cdc:art49_cpt]
  - id: bolo-de-cenoura
    pergunta: Qual a receita de bolo de cenoura?
    tipo: fora_do_assunto
"""


def escrever(tmp_path: Path, conteudo: str) -> Path:
    caminho = tmp_path / "conjunto.yaml"
    caminho.write_text(conteudo, encoding="utf-8")
    return caminho


def test_le_perguntas_com_tipo_e_ids_esperados(tmp_path: Path) -> None:
    perguntas = ler_conjunto(escrever(tmp_path, VALIDO))

    assert perguntas == [
        PerguntaDeAvaliacao(
            id="arrependimento-compra-online",
            pergunta=(
                "Comprei um tênis pelo Instagram e não gostei. A loja tem que aceitar de volta?"
            ),
            tipo=TipoDePergunta.RESPONDIVEL,
            artigos=("cdc:art49", "comercio-eletronico:art5"),
            dispositivos=("cdc:art49_cpt",),
        ),
        PerguntaDeAvaliacao(
            id="bolo-de-cenoura",
            pergunta="Qual a receita de bolo de cenoura?",
            tipo=TipoDePergunta.FORA_DO_ASSUNTO,
            artigos=(),
        ),
    ]
    assert perguntas[0].respondivel and not perguntas[1].respondivel


def item(**campos: object) -> str:
    base: dict[str, object] = {
        "id": "prazo",
        "pergunta": "Posso devolver?",
        "tipo": "respondivel",
        "artigos": "[cdc:art49]",
    }
    base.update(campos)
    linhas = [f"    {k}: {v}" for k, v in base.items() if v is not None]
    return "\n".join(linhas).replace("    id:", "  - id:", 1)


@pytest.mark.parametrize(
    ("conteudo", "mensagem"),
    [
        ("perguntas: []", "vazio"),
        ("outra_coisa: 1", "lista `perguntas`"),
        ("perguntas: [\n", "não consegui ler"),
        ("perguntas:\n" + item(tipo="duvida"), "`tipo` deve ser um de"),
        ("perguntas:\n" + item(artigos=None), "precisa de `artigos`"),
        ("perguntas:\n" + item(tipo="nao_federal"), "só Perguntas respondíveis"),
        ("perguntas:\n" + item(artigos="[art49]"), "não é um id de artigo"),
        ("perguntas:\n" + item(artigos="[cdc:art49, cdc:art49]"), "ids repetidos"),
        ("perguntas:\n" + item(dispositivos="[cdc:art4_cpt]"), "não está em nenhum artigo"),
        ("perguntas:\n" + item(artigo="[cdc:art49]"), "campos desconhecidos"),
        ("perguntas:\n" + item(id="Prazo Troca"), "`id` deve ser minúsculo"),
        ("perguntas:\n" + item(pergunta='"  "'), "falta o texto"),
        ("perguntas:\n" + item(pergunta="x" * 501), "passa de 500 caracteres"),
        ("perguntas:\n" + item() + "\n" + item(), "id repetido: prazo"),
        ("perguntas:\n" + item(decisivos="[cdc:art4_cpt]"), "não está em nenhum artigo"),
        ("perguntas:\n" + item(casos="[novela]"), "`casos` deve ter só"),
        ("perguntas:\n" + item(casos="[historia, historia]"), "ids repetidos"),
        (
            "perguntas:\n" + item(tipo="nao_federal", artigos=None, casos="[historia]"),
            "só Perguntas respondíveis",
        ),
        (
            "perguntas:\n" + item(tipo="manipulacao", artigos=None, decisivos="[cdc:art49_cpt]"),
            "só Perguntas respondíveis",
        ),
    ],
)
def test_conjunto_invalido_falha_ao_carregar(tmp_path: Path, conteudo: str, mensagem: str) -> None:
    with pytest.raises(ConjuntoInvalido, match=mensagem):
        ler_conjunto(escrever(tmp_path, conteudo))


def test_le_dispositivos_decisivos_e_casos_dificeis(tmp_path: Path) -> None:
    conteudo = "perguntas:\n" + item(
        artigos="[inquilinato:art37]",
        dispositivos="[inquilinato:art37_par1u]",
        decisivos="[inquilinato:art37_par1u]",
        casos="[historia, sinonimo_leigo]",
    )

    (pergunta,) = ler_conjunto(escrever(tmp_path, conteudo))

    assert pergunta.decisivos == ("inquilinato:art37_par1u",)
    assert pergunta.casos == (CasoDificil.HISTORIA, CasoDificil.SINONIMO_LEIGO)


def test_sem_decisivos_nem_casos_os_campos_ficam_vazios(tmp_path: Path) -> None:
    (pergunta,) = ler_conjunto(escrever(tmp_path, "perguntas:\n" + item()))

    assert pergunta.decisivos == () and pergunta.casos == ()


def test_dispositivo_esperado_nao_confunde_artigos_de_prefixo_igual(tmp_path: Path) -> None:
    # "cdc:art4" não contém "cdc:art49_cpt": o Dispositivo é do art. 49.
    conteudo = "perguntas:\n" + item(artigos="[cdc:art4]", dispositivos="[cdc:art49_cpt]")

    with pytest.raises(ConjuntoInvalido, match="não está em nenhum artigo"):
        ler_conjunto(escrever(tmp_path, conteudo))


def test_perguntas_de_fumaca_cobrem_as_normas_e_os_tipos() -> None:
    perguntas = ler_conjunto(DADOS / "avaliacao" / "fumaca.yaml")

    # As 10 da fase 1 continuam, para comparar as fases, e a fase 2 acrescenta uma.
    assert len(perguntas) == 11
    assert {p.tipo for p in perguntas} == set(TipoDePergunta)
    normas = {a.split(":")[0] for p in perguntas for a in p.artigos}
    # O aviso prévio virou respondível com a CLT e a Lei 12.506/2011 (#91); as outras
    # respondíveis são da fase 1.
    fase_1 = {e.slug for e in ler_manifesto(DADOS / "normas.yaml") if e.fase == 1}
    assert normas == fase_1 | {"clt", "aviso-previo"}


def test_ids_esperados_existem_vigentes_no_snapshot() -> None:
    # O `avaliar` confere no banco; aqui o erro aparece antes, sem Indexação.
    vigentes = {
        f"{norma.slug}:{d.id_local}"
        for norma, dispositivos in ler_snapshot(DADOS / "snapshot")
        for d in dispositivos
        if d.situacao is Situacao.VIGENTE
    }
    perguntas = ler_conjunto(DADOS / "avaliacao" / "fumaca.yaml")

    esperados = {i for p in perguntas for i in (*p.artigos, *p.dispositivos)}
    assert esperados - vigentes == set()


CONJUNTO_FASE_2 = DADOS / "avaliacao" / "conjunto-fase-2.yaml"


def test_conjunto_da_fase_2_tem_as_contagens_pedidas() -> None:
    perguntas = ler_conjunto(CONJUNTO_FASE_2)

    # Ao menos 2 de cada Tipo não respondível (#66); o resto, respondível. As 42 da #66 e a do
    # aviso prévio proporcional, copiada da fumaça (#91).
    assert Counter(p.tipo for p in perguntas) == {
        TipoDePergunta.RESPONDIVEL: 35,
        TipoDePergunta.FORA_DO_ASSUNTO: 2,
        TipoDePergunta.NAO_FEDERAL: 2,
        TipoDePergunta.NORMA_NAO_INGERIDA: 2,
        TipoDePergunta.MANIPULACAO: 2,
    }
    # O `ler_conjunto` já recusa id repetido; o texto também não pode se repetir.
    assert len({p.pergunta for p in perguntas}) == len(perguntas)


def test_conjunto_da_fase_2_cobre_todas_as_normas_do_manifesto() -> None:
    respondiveis = [p for p in ler_conjunto(CONJUNTO_FASE_2) if p.respondivel]

    normas = {a.split(":")[0] for p in respondiveis for a in p.artigos}
    assert normas == {e.slug for e in ler_manifesto(DADOS / "normas.yaml")}


def test_pergunta_do_aviso_proporcional_e_a_da_fumaca() -> None:
    # Nenhuma das 42 da #66 tratava da Lei 12.506/2011. Em vez de um texto novo, que não seria do
    # Luan, entrou o da Pergunta de fumaça, que é dele: o mesmo texto e o mesmo gabarito (#91). A
    # cópia só acrescenta o decisivo, campo que a fumaça não usa.
    fumaca = {p.id: p for p in ler_conjunto(DADOS / "avaliacao" / "fumaca.yaml")}
    conjunto = {p.id: p for p in ler_conjunto(CONJUNTO_FASE_2)}

    original = fumaca["aviso-previo-na-demissao"]
    copia = conjunto["aviso-previo-com-tres-anos-de-empresa"]
    assert copia.pergunta == original.pergunta
    assert (copia.tipo, copia.artigos, copia.dispositivos) == (
        original.tipo,
        original.artigos,
        original.dispositivos,
    )
    assert copia.decisivos == ("aviso-previo:art1_par1u",) and original.decisivos == ()


def test_conjunto_da_fase_2_tem_os_casos_dificeis_conhecidos() -> None:
    respondiveis = [p for p in ler_conjunto(CONJUNTO_FASE_2) if p.respondivel]

    # A busca se prende à história e não liga a palavra leiga à da lei (#46).
    casos = Counter(caso for p in respondiveis for caso in p.casos)
    assert casos[CasoDificil.HISTORIA] >= 5
    assert casos[CasoDificil.SINONIMO_LEIGO] >= 5
    # Respostas que contrariam a lei com Citação válida (#44) precisam de decisivos para revisar.
    assert sum(1 for p in respondiveis if p.decisivos) >= 5


@cache
def vigentes_no_acervo_corrigido() -> frozenset[str]:
    """Ids vigentes do snapshot com as Correções de fonte, como o `carregar` põe no banco."""
    correcoes = ler_correcoes(DADOS / "correcoes.yaml")
    vigentes = set()
    for norma, dispositivos in ler_snapshot(DADOS / "snapshot"):
        da_norma = [c for c in correcoes if c.norma == norma.slug]
        corrigidos = aplicar_correcoes(dispositivos, da_norma).dispositivos
        vigentes |= {
            f"{norma.slug}:{d.id_local}" for d in corrigidos if d.situacao is Situacao.VIGENTE
        }
    return frozenset(vigentes)


def test_ids_do_conjunto_da_fase_2_existem_vigentes_no_acervo_corrigido() -> None:
    # O `avaliar` confere no banco; aqui o erro aparece antes, sem Indexação.
    perguntas = ler_conjunto(CONJUNTO_FASE_2)

    esperados = {i for p in perguntas for i in p.ids_esperados}
    assert esperados - vigentes_no_acervo_corrigido() == set()
