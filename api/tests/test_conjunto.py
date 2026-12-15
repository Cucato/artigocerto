"""Leitura e validação do Conjunto de avaliação."""

from pathlib import Path

import pytest

from artigocerto.avaliacao.conjunto import (
    ConjuntoInvalido,
    PerguntaDeAvaliacao,
    TipoDePergunta,
    ler_conjunto,
)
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
    ],
)
def test_conjunto_invalido_falha_ao_carregar(tmp_path: Path, conteudo: str, mensagem: str) -> None:
    with pytest.raises(ConjuntoInvalido, match=mensagem):
        ler_conjunto(escrever(tmp_path, conteudo))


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
    # O aviso prévio virou respondível com a CLT; as outras respondíveis são da fase 1.
    fase_1 = {e.slug for e in ler_manifesto(DADOS / "normas.yaml") if e.fase == 1}
    assert normas == fase_1 | {"clt"}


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
