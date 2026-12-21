"""Comando de avaliação: coleta pelo caminho da API e resultados versionados.

A busca e a montagem do prompt entram falsas, para fixar a ordem dos Trechos e o que o LLM
roteirizado recebe; as reais têm testes próprios (test_busca_exata.py e test_prompt.py).
"""

import dataclasses
import functools
import hashlib
import json
from collections.abc import Callable, Sequence
from datetime import datetime
from pathlib import Path, PurePath, PurePosixPath, PureWindowsPath

import psycopg
import pytest
from pgvector.psycopg import register_vector_async
from psycopg import AsyncConnection
from typer.testing import CliRunner

from artigocerto.__main__ import app
from artigocerto.avaliacao.coleta import (
    AvaliacaoImpossivel,
    Coleta,
    coletar,
    completar_distancias,
)
from artigocerto.avaliacao.conjunto import PerguntaDeAvaliacao, TipoDePergunta
from artigocerto.avaliacao.consultas import DescricaoDaIndexacao
from artigocerto.avaliacao.metricas import Metricas, calcular_metricas
from artigocerto.avaliacao.relatorio import (
    Execucao,
    ResultadoJaExiste,
    caminho_do_conjunto,
    gravar_resultados,
    ler_execucao,
)
from artigocerto.avaliacao.revisao import ARQUIVO_LISTA, ARQUIVO_VEREDITOS, Revisao, Veredito
from artigocerto.busca.chunking import ChunkingIngenuo
from artigocerto.busca.consultas import IndexacaoAtiva, TrechoSimilar
from artigocerto.busca.embedding import Vetores
from artigocerto.busca.indexacao import indexar
from artigocerto.busca.modelos import Busca, TrechoRecuperado
from artigocerto.config import RAIZ_REPOSITORIO, Configuracao
from artigocerto.resposta.fluxo import Citacao, gerar
from artigocerto.resposta.llm import LLMRoteirizado, Mensagem
from artigocerto.resposta.prompt import REGRA_DOS_LIMITES, montar_prompt
from tests.apoio import VetorizadorFalso, um_trecho_por_artigo

pytestmark = pytest.mark.anyio

ARREPENDIMENTO = PerguntaDeAvaliacao(
    id="arrependimento",
    pergunta="Comprei pela internet e me arrependi, posso devolver?",
    tipo=TipoDePergunta.RESPONDIVEL,
    artigos=("cdc:art49",),
    dispositivos=("cdc:art49_cpt",),
)
BOLO = PerguntaDeAvaliacao(
    id="bolo",
    pergunta="Receita de bolo de cenoura?",
    tipo=TipoDePergunta.FORA_DO_ASSUNTO,
    artigos=(),
)


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
def banco_indexado(banco_com_acervo: str) -> str:
    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        indexar(conexao, VetorizadorFalso(), um_trecho_por_artigo)
    return banco_com_acervo


async def conectar(url: str) -> AsyncConnection:
    conexao = await AsyncConnection.connect(url, autocommit=True)
    await register_vector_async(conexao)
    return conexao


class BuscaFalsa:
    """Devolve sempre os Trechos destes artigos do CDC, nesta ordem."""

    def __init__(self, *artigos: str) -> None:
        self.artigos = artigos

    async def __call__(
        self, conexao: AsyncConnection, indexacao: IndexacaoAtiva, vetor: Vetores, limite: int
    ) -> list[TrechoSimilar]:
        similares = []
        for posicao, artigo in enumerate(self.artigos):
            cursor = await conexao.execute(
                "SELECT t.id FROM trecho t JOIN dispositivo a ON a.id = t.artigo_id"
                " JOIN norma n ON n.id = a.norma_id"
                " WHERE t.indexacao_id = %s AND n.slug = 'cdc' AND a.id_local = %s",
                (indexacao.id, artigo),
            )
            (trecho_id,) = await cursor.fetchone()  # type: ignore[misc]
            similares.append(TrechoSimilar(trecho_id, 0.1 * (posicao + 1)))
        return similares


def montar_falso(pergunta: str, trechos: Sequence[TrechoRecuperado]) -> list[Mensagem]:
    return [Mensagem("user", f"{pergunta} | {len(trechos)} Trechos")]


def saida_do_llm(encontrou: bool, *citacoes: list[str]) -> dict[str, object]:
    return {
        "encontrou": encontrou,
        "resposta": "Sim, em 7 dias [1]." if encontrou else "",
        "citacoes": [{"marcador": i, "dispositivos": ids} for i, ids in enumerate(citacoes, 1)],
    }


async def test_coleta_trechos_citacoes_e_ids_inventados(banco_indexado: str) -> None:
    busca = BuscaFalsa("art6", "art49")
    llm = LLMRoteirizado(
        [saida_do_llm(True, ["cdc:art49_cpt", "cdc:art999_cpt", "cdc:art49_cpt"], ["inventado"])]
    )
    async with await conectar(banco_indexado) as conexao:
        coleta = await coletar(
            conexao, [ARREPENDIMENTO], VetorizadorFalso(), llm, buscar=busca, montar=montar_falso
        )

    (resultado,) = coleta.resultados
    assert [(t.artigo, t.distancia) for t in resultado.trechos] == [
        ("cdc:art6", pytest.approx(0.1)),
        ("cdc:art49", pytest.approx(0.2)),
    ]
    assert resultado.trechos[1].dispositivos == ("cdc:art49_cpt", "cdc:art49_par1u")
    assert llm.pedidos[0].mensagens == [Mensagem("user", f"{ARREPENDIMENTO.pergunta} | 2 Trechos")]
    assert resultado.recusa is False
    assert resultado.resposta == "Sim, em 7 dias [1]."
    assert resultado.citacoes == (Citacao(1, ("cdc:art49_cpt",)),)
    assert resultado.citacoes_invalidas == ("cdc:art999_cpt", "inventado")
    assert resultado.latencia_busca_ms >= 0
    assert resultado.latencia_llm_ms is not None and resultado.latencia_llm_ms >= 0


@pytest.mark.parametrize(
    "saida",
    [saida_do_llm(False), saida_do_llm(True, ["cdc:art999_cpt"])],
    ids=["llm-sem-base", "so-ids-inventados"],
)
async def test_recusa_quando_nao_ha_base_ou_citacao_valida(
    banco_indexado: str, saida: dict[str, object]
) -> None:
    async with await conectar(banco_indexado) as conexao:
        coleta = await coletar(
            conexao,
            [BOLO],
            VetorizadorFalso(),
            LLMRoteirizado([saida]),
            buscar=BuscaFalsa("art49"),
            montar=montar_falso,
        )

    assert coleta.resultados[0].recusa is True
    assert coleta.resultados[0].citacoes == ()


async def test_corte_de_similaridade_e_o_mesmo_da_api(banco_indexado: str) -> None:
    llm = LLMRoteirizado([saida_do_llm(True, ["cdc:art6_cpt"])])
    async with await conectar(banco_indexado) as conexao:
        coleta = await coletar(
            conexao,
            [ARREPENDIMENTO, BOLO],
            VetorizadorFalso(),
            llm,
            buscar=BuscaFalsa("art6", "art49"),
            montar=montar_falso,
            corte_distancia=0.15,
        )
        sem_nada = await coletar(
            conexao,
            [BOLO],
            VetorizadorFalso(),
            llm,
            buscar=BuscaFalsa("art6"),
            montar=montar_falso,
            corte_distancia=0.05,
        )

    # 0,2 passa do corte: o art. 49 nem chega ao LLM.
    assert [[t.artigo for t in r.trechos] for r in coleta.resultados] == [["cdc:art6"]] * 2
    assert llm.pedidos[0].mensagens == [Mensagem("user", f"{ARREPENDIMENTO.pergunta} | 1 Trechos")]
    # Sem Trecho abaixo do corte, a Recusa vem sem chamar o LLM.
    assert len(llm.pedidos) == 2
    (resultado,) = sem_nada.resultados
    assert resultado.trechos == ()
    assert resultado.recusa is True
    assert resultado.citacoes == ()
    # Sem chamada ao LLM não há latência do LLM: None, não um 0 que entraria no percentil.
    assert resultado.latencia_llm_ms is None


async def test_sem_trechos_gerar_recusa_sem_chamar_o_llm_e_sem_latencia() -> None:
    # Sem banco: o contrato que a coleta e o log da API seguem (#42).
    llm = LLMRoteirizado([])

    geracao = await gerar(llm, BOLO.pergunta, [])

    assert geracao.recusa is True
    assert llm.pedidos == []
    assert geracao.segundos is None


async def test_modo_so_de_recuperacao_dispensa_o_llm(banco_indexado: str) -> None:
    async with await conectar(banco_indexado) as conexao:
        coleta = await coletar(
            conexao, [ARREPENDIMENTO, BOLO], VetorizadorFalso(), None, buscar=BuscaFalsa("art49")
        )

    assert [r.pergunta.id for r in coleta.resultados] == ["arrependimento", "bolo"]
    for resultado in coleta.resultados:
        assert [t.artigo for t in resultado.trechos] == ["cdc:art49"]
        assert resultado.recusa is None and resultado.resposta is None
        assert resultado.latencia_llm_ms is None
    assert coleta.indexacao.estrategia_chunking == "v1"
    assert coleta.indexacao.hash_modelo == VetorizadorFalso.identidade.hash


async def test_id_esperado_fora_do_acervo_impede_a_avaliacao(banco_indexado: str) -> None:
    errada = dataclasses.replace(
        ARREPENDIMENTO, artigos=("cdc:art49", "cdc:art9999"), dispositivos=()
    )
    async with await conectar(banco_indexado) as conexao:
        with pytest.raises(AvaliacaoImpossivel, match="cdc:art9999"):
            await coletar(conexao, [errada], VetorizadorFalso(), None, buscar=BuscaFalsa())


async def test_decisivo_fora_do_acervo_impede_a_avaliacao(banco_indexado: str) -> None:
    # O decisivo não entra em nenhuma métrica, mas a revisão da #44 depende de ele existir.
    errada = dataclasses.replace(ARREPENDIMENTO, decisivos=("cdc:art49_par9",))
    async with await conectar(banco_indexado) as conexao:
        with pytest.raises(AvaliacaoImpossivel, match="cdc:art49_par9"):
            await coletar(conexao, [errada], VetorizadorFalso(), None, buscar=BuscaFalsa())


async def test_indexacao_de_outro_modelo_impede_a_avaliacao(banco_indexado: str) -> None:
    class OutroModelo(VetorizadorFalso):
        identidade = dataclasses.replace(VetorizadorFalso.identidade, hash="1" * 64)

    async with await conectar(banco_indexado) as conexao:
        with pytest.raises(AvaliacaoImpossivel, match="outro modelo"):
            await coletar(conexao, [BOLO], OutroModelo(), None, buscar=BuscaFalsa())


async def test_indexacao_com_outros_prompts_impede_a_avaliacao(banco_indexado: str) -> None:
    # Mesmo hash, prompt trocado no catálogo: os Trechos foram vetorizados com o prompt antigo.
    class OutroPrompt(VetorizadorFalso):
        identidade = dataclasses.replace(VetorizadorFalso.identidade, prompt_pergunta="query: ")

    async with await conectar(banco_indexado) as conexao:
        with pytest.raises(AvaliacaoImpossivel, match="outros prompts"):
            await coletar(conexao, [BOLO], OutroPrompt(), None, buscar=BuscaFalsa())


async def test_indexacao_com_outra_dimensao_impede_a_avaliacao(banco_indexado: str) -> None:
    class OutraDimensao(VetorizadorFalso):
        identidade = dataclasses.replace(VetorizadorFalso.identidade, dimensao=8)

    async with await conectar(banco_indexado) as conexao:
        with pytest.raises(AvaliacaoImpossivel, match="4 dimensões"):
            await coletar(conexao, [BOLO], OutraDimensao(), None, buscar=BuscaFalsa())


async def test_sem_indexacao_ativa_impede_a_avaliacao(banco_indexado: str) -> None:
    async with await conectar(banco_indexado) as conexao:
        await conexao.execute("UPDATE indexacao SET ativa = false")
        with pytest.raises(AvaliacaoImpossivel, match="rode `indexar`"):
            await coletar(conexao, [BOLO], VetorizadorFalso(), None, buscar=BuscaFalsa())


async def test_avalia_uma_indexacao_que_nao_e_a_ativa(banco_indexado: str) -> None:
    # A comparação de modelos (#69) mede Indexações lado a lado sem trocar a ativa.
    with psycopg.connect(banco_indexado, autocommit=True) as conexao:
        experimento = indexar(conexao, VetorizadorFalso(), um_trecho_por_artigo, ativar=False)
    async with await conectar(banco_indexado) as conexao:
        coleta = await coletar(
            conexao,
            [ARREPENDIMENTO],
            VetorizadorFalso(),
            None,
            buscar=BuscaFalsa("art49"),
            indexacao_id=experimento.indexacao_id,
        )
        ativa = await (await conexao.execute("SELECT id FROM indexacao WHERE ativa")).fetchone()

    assert coleta.indexacao.id == experimento.indexacao_id
    (trecho,) = coleta.resultados[0].trechos
    async with await conectar(banco_indexado) as conexao:
        cursor = await conexao.execute(
            "SELECT indexacao_id FROM trecho WHERE id = %s", (trecho.trecho_id,)
        )
        assert await cursor.fetchone() == (experimento.indexacao_id,)
    assert ativa != (experimento.indexacao_id,)


async def test_ingenuo_so_se_avalia_sem_o_llm(banco_indexado: str) -> None:
    # O prompt poria Dispositivos de vários artigos sob o rótulo de um só (chunking.md, 5.3).
    with psycopg.connect(banco_indexado, autocommit=True) as conexao:
        ingenuo = indexar(conexao, VetorizadorFalso(), ativar=False, chunking=ChunkingIngenuo())
    llm = LLMRoteirizado([{"encontrou": False, "resposta": "", "citacoes": []}])
    async with await conectar(banco_indexado) as conexao:
        with pytest.raises(AvaliacaoImpossivel, match="--so-recuperacao"):
            await coletar(
                conexao,
                [BOLO],
                VetorizadorFalso(),
                llm,
                buscar=BuscaFalsa(),
                indexacao_id=ingenuo.indexacao_id,
            )
        coleta = await coletar(
            conexao,
            [BOLO],
            VetorizadorFalso(),
            None,
            buscar=BuscaFalsa(),
            indexacao_id=ingenuo.indexacao_id,
        )

    assert coleta.indexacao.estrategia_chunking == "ingenuo"
    assert llm.pedidos == []


async def test_indexacao_que_nao_existe_impede_a_avaliacao(banco_indexado: str) -> None:
    async with await conectar(banco_indexado) as conexao:
        with pytest.raises(AvaliacaoImpossivel, match="Indexação 9999 não existe"):
            await coletar(
                conexao, [BOLO], VetorizadorFalso(), None, buscar=BuscaFalsa(), indexacao_id=9999
            )


async def coleta_completa(url: str) -> Coleta:
    async with await conectar(url) as conexao:
        return await coletar(
            conexao,
            [ARREPENDIMENTO, BOLO],
            VetorizadorFalso(),
            LLMRoteirizado(
                [saida_do_llm(True, ["cdc:art49_cpt", "x:art1_cpt"]), saida_do_llm(False)]
            ),
            buscar=BuscaFalsa("art49", "art6"),
            montar=montar_falso,
        )


def configuracao(coleta: Coleta) -> str:
    """O pedaço do nome do diretório que identifica a configuração (data e Indexação antes)."""
    return f"2026-12-09_indexacao-{coleta.indexacao.id}_falso-nenhum_v1_corte-0.75"


def execucao(coleta: Coleta, metricas: Metricas, modelo_llm: str | None) -> Execucao:
    return Execucao(
        quando=datetime(2026, 12, 9, 14, 30).astimezone(),
        conjunto="dados/avaliacao/fumaca.yaml",
        hash_conjunto="ab" * 32,
        modelo_llm=modelo_llm,
        coleta=coleta,
        metricas=metricas,
    )


async def test_grava_json_e_tabela_num_diretorio_com_a_configuracao_e_o_conjunto(
    banco_indexado: str, tmp_path: Path
) -> None:
    coleta = await coleta_completa(banco_indexado)

    destino = gravar_resultados(
        tmp_path, execucao(coleta, calcular_metricas(coleta.resultados), "qwen3:8b-q4_K_M")
    )

    assert destino == tmp_path / f"{configuracao(coleta)}_fumaca"
    dados = json.loads((destino / "resultados.json").read_text(encoding="utf-8"))
    assert dados["modo"] == "completo"
    assert dados["metricas"]["acerto_de_artigo"] == 1.0
    assert dados["metricas"]["citacoes_invalidas"] == 1
    assert dados["metricas"]["respostas_fora_do_formato"] == 0
    assert dados["metricas"]["recusa_correta"] == 1.0
    assert dados["indexacao"]["id"] == coleta.indexacao.id
    assert dados["indexacao"]["parametros"] == {"limite_artigo": 800, "tamanho_janela": 400}
    primeiro = dados["resultados"][0]
    assert primeiro["pergunta"]["tipo"] == "respondivel"
    assert [t["artigo"] for t in primeiro["trechos"]] == ["cdc:art49", "cdc:art6"]
    assert primeiro["citacoes"] == [{"marcador": 1, "dispositivos": ["cdc:art49_cpt"]}]
    assert primeiro["citacoes_invalidas"] == ["x:art1_cpt"]
    assert dados["resultados"][1]["recusa"] is True

    tabela = (destino / "resultados.md").read_text(encoding="utf-8")
    assert "LLM: qwen3:8b-q4_K_M" in tabela
    assert "| Recusa indevida | 0,00 |" in tabela
    assert (
        "| arrependimento | respondivel | cdc:art49 | cdc:art49, cdc:art6 | não"
        " | cdc:art49_cpt | x:art1_cpt | ok |"
    ) in tabela
    assert "| bolo | fora_do_assunto | — | cdc:art49, cdc:art6 | sim | — | — | — |" in tabela


async def test_fumaca_e_conjunto_no_mesmo_dia_nao_se_sobrescrevem(
    banco_indexado: str, tmp_path: Path
) -> None:
    coleta = await coleta_completa(banco_indexado)
    fumaca = execucao(coleta, calcular_metricas(coleta.resultados), None)
    conjunto = dataclasses.replace(fumaca, conjunto="dados/avaliacao/conjunto.yaml")

    destinos = {gravar_resultados(tmp_path, e).name for e in (fumaca, conjunto)}

    assert destinos == {
        f"{configuracao(coleta)}_fumaca_recuperacao",
        f"{configuracao(coleta)}_conjunto_recuperacao",
    }


async def test_mesmo_dia_indexacao_e_conjunto_nao_sobrescreve_em_silencio(
    banco_indexado: str, tmp_path: Path
) -> None:
    coleta = await coleta_completa(banco_indexado)
    primeira = execucao(coleta, calcular_metricas(coleta.resultados), "qwen3:8b-q4_K_M")
    destino = gravar_resultados(tmp_path, primeira)
    antes = (destino / "resultados.json").read_bytes()
    # Um experimento de prompt, no mesmo dia, com o mesmo Conjunto e a mesma Indexação.
    segunda = dataclasses.replace(primeira, quando=primeira.quando.replace(hour=18))

    with pytest.raises(ResultadoJaExiste, match=destino.name):
        gravar_resultados(tmp_path, segunda)

    assert (destino / "resultados.json").read_bytes() == antes
    com_rotulo = gravar_resultados(tmp_path, dataclasses.replace(segunda, rotulo="prompt-44"))
    assert com_rotulo.name == f"{destino.name}_prompt-44"
    dados = json.loads((com_rotulo / "resultados.json").read_text(encoding="utf-8"))
    assert dados["rotulo"] == "prompt-44"


@pytest.mark.parametrize(
    ("conjunto", "so_recuperacao", "rotulo", "sufixo"),
    [
        ("dados/avaliacao/conjunto-fase-2.yaml", False, None, "conjunto-fase-2"),
        ("dados/avaliacao/fumaca.yaml", True, None, "fumaca_recuperacao"),
        ("dados/avaliacao/fumaca.yaml", True, "prompt-44", "fumaca_recuperacao_prompt-44"),
    ],
    ids=["conjunto-da-fase-2", "sem-rotulo", "com-rotulo"],
)
async def test_nome_do_diretorio_tem_conjunto_modo_e_rotulo(
    banco_indexado: str,
    tmp_path: Path,
    conjunto: str,
    so_recuperacao: bool,
    rotulo: str | None,
    sufixo: str,
) -> None:
    coleta = await coleta_completa(banco_indexado)
    base = execucao(coleta, calcular_metricas(coleta.resultados), None if so_recuperacao else "x")

    destino = gravar_resultados(
        tmp_path, dataclasses.replace(base, conjunto=conjunto, rotulo=rotulo)
    )

    assert destino.name == f"{configuracao(coleta)}_{sufixo}"


async def test_tabela_mostra_os_problemas_de_formato_de_cada_resposta(
    banco_indexado: str, tmp_path: Path
) -> None:
    coleta = await coleta_completa(banco_indexado)
    arrependimento, bolo = coleta.resultados
    com_ids = dataclasses.replace(arrependimento, resposta="Em 7 dias. [cdc:art49_cpt]")
    coleta = dataclasses.replace(coleta, resultados=[com_ids, bolo])

    destino = gravar_resultados(
        tmp_path, execucao(coleta, calcular_metricas(coleta.resultados), "qwen3:8b-q4_K_M")
    )

    tabela = (destino / "resultados.md").read_text(encoding="utf-8")
    assert "| Respostas fora do formato | 1 |" in tabela
    assert "| x:art1_cpt | id no texto, sem marcador |" in tabela


async def test_tabela_mostra_metricas_e_modo_so_de_recuperacao(
    banco_indexado: str, tmp_path: Path
) -> None:
    async with await conectar(banco_indexado) as conexao:
        coleta = await coletar(conexao, [BOLO], VetorizadorFalso(), None, buscar=BuscaFalsa())
    metricas = Metricas(
        recall_em_5=0.8,
        mrr=0.6125,
        acerto_de_artigo=None,
        acerto_de_dispositivo=None,
        citacoes_invalidas=None,
        respostas_fora_do_formato=None,
        recusa_correta=None,
        recusa_indevida=None,
        latencia_busca_p50_ms=41.6,
        latencia_busca_p95_ms=88.2,
        latencia_llm_p50_ms=None,
        latencia_llm_p95_ms=None,
    )

    destino = gravar_resultados(tmp_path, execucao(coleta, metricas, None))

    assert destino.name == f"{configuracao(coleta)}_fumaca_recuperacao"
    tabela = (destino / "resultados.md").read_text(encoding="utf-8")
    assert "LLM: nenhum (modo só de recuperação)" in tabela
    assert "| recall@5 | 0,80 |" in tabela
    assert "| MRR | 0,61 |" in tabela
    assert "| Latência da busca p95 (ms) | 88 |" in tabela
    assert "| Recusa correta | — |" in tabela
    assert "| Respostas fora do formato | — |" in tabela
    assert "| bolo | fora_do_assunto | — | — | — | — | — | — |" in tabela
    dados = json.loads((destino / "resultados.json").read_text(encoding="utf-8"))
    assert dados["modo"] == "so_recuperacao"
    assert dados["metricas"]["mrr"] == 0.6125


def test_avaliar_com_conjunto_invalido_explica_o_erro(tmp_path: Path) -> None:
    conjunto = tmp_path / "conjunto.yaml"
    conjunto.write_text("perguntas: []", encoding="utf-8")

    resultado = CliRunner().invoke(app, ["avaliar", "--conjunto", str(conjunto)])

    assert resultado.exit_code == 1
    assert "erro no Conjunto de avaliação: o Conjunto de avaliação está vazio" in resultado.output


@pytest.mark.parametrize(
    ("caminho", "raiz"),
    [
        (
            PureWindowsPath(r"C:\ArtigoCerto-35\dados\avaliacao\conjunto.yaml"),
            PureWindowsPath(r"C:\ArtigoCerto-35"),
        ),
        (
            PurePosixPath(
                "/home/runner/work/artigocerto/artigocerto/dados/avaliacao/conjunto.yaml"
            ),
            PurePosixPath("/home/runner/work/artigocerto/artigocerto"),
        ),
    ],
    ids=["windows", "linux"],
)
def test_conjunto_dentro_do_repositorio_grava_caminho_relativo_com_barra(
    caminho: PurePath, raiz: PurePath
) -> None:
    assert caminho_do_conjunto(caminho, raiz) == "dados/avaliacao/conjunto.yaml"


def test_conjunto_fora_do_repositorio_grava_so_o_nome() -> None:
    caminho = PureWindowsPath(r"C:\Users\luan\Desktop\rascunho.yaml")

    assert caminho_do_conjunto(caminho, PureWindowsPath(r"C:\ArtigoCerto")) == "rascunho.yaml"


def test_sem_repositorio_grava_so_o_nome() -> None:
    # Na imagem Docker, o pacote fica em /app/src e a raiz calculada é "/".
    caminho = PurePosixPath("/home/luan/rascunhos/conjunto.yaml")

    assert caminho_do_conjunto(caminho, PurePosixPath("/")) == "conjunto.yaml"


def test_avaliar_sem_conjunto_grava_o_padrao_relativo_a_raiz(
    banco_indexado: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("DIRETORIO_DADOS", raising=False)
    monkeypatch.setenv("DATABASE_URL", banco_indexado)
    monkeypatch.setattr(
        "artigocerto.__main__._embedder_da_indexacao", lambda *_: VetorizadorFalso()
    )
    # O Conjunto versionado espera artigos fora do Acervo de teste: lido, mas trocado pelo BOLO.
    monkeypatch.setattr("artigocerto.__main__.ler_conjunto", lambda _: [BOLO])
    resultados = tmp_path / "resultados"

    resultado = CliRunner().invoke(
        app,
        ["avaliar", "--so-recuperacao", "--resultados", str(resultados)],
        catch_exceptions=False,
    )

    assert resultado.exit_code == 0, resultado.output
    (destino,) = resultados.iterdir()
    dados = json.loads((destino / "resultados.json").read_text(encoding="utf-8"))
    assert dados["conjunto"] == "dados/avaliacao/fumaca.yaml"
    padrao = RAIZ_REPOSITORIO / "dados" / "avaliacao" / "fumaca.yaml"
    assert dados["hash_conjunto"] == hashlib.sha256(padrao.read_bytes()).hexdigest()


def test_avaliar_grava_o_conjunto_sem_o_caminho_local(
    banco_indexado: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    conjunto = tmp_path / "meu-conjunto.yaml"
    conjunto.write_text(
        "perguntas:\n"
        "  - id: bolo\n"
        "    pergunta: Qual a receita de bolo de cenoura?\n"
        "    tipo: fora_do_assunto\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("DATABASE_URL", banco_indexado)
    monkeypatch.setattr(
        "artigocerto.__main__._embedder_da_indexacao", lambda *_: VetorizadorFalso()
    )
    resultados = tmp_path / "resultados"

    resultado = CliRunner().invoke(
        app,
        [
            "avaliar",
            "--so-recuperacao",
            "--conjunto",
            str(conjunto),
            "--resultados",
            str(resultados),
        ],
        catch_exceptions=False,
    )

    assert resultado.exit_code == 0, resultado.output
    (destino,) = resultados.iterdir()
    dados = json.loads((destino / "resultados.json").read_text(encoding="utf-8"))
    assert dados["conjunto"] == "meu-conjunto.yaml"
    tabela = (destino / "resultados.md").read_text(encoding="utf-8")
    assert "- Conjunto: `meu-conjunto.yaml` (1 Perguntas," in tabela
    assert str(tmp_path) not in tabela


def avaliar_bolo(
    url: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *extras: str,
    recebidas: list[int | None] | None = None,
) -> tuple[int, str]:
    """Roda o `avaliar` com o Conjunto do bolo; `recebidas` guarda a Indexação de cada Embedder."""
    conjunto = tmp_path / "bolo.yaml"
    conjunto.write_text(
        "perguntas:\n"
        "  - id: bolo\n"
        "    pergunta: Qual a receita de bolo de cenoura?\n"
        "    tipo: fora_do_assunto\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("DATABASE_URL", url)

    def embedder_falso(
        _configuracao: object, indexacao: DescricaoDaIndexacao | None
    ) -> VetorizadorFalso:
        if recebidas is not None:
            recebidas.append(None if indexacao is None else indexacao.id)
        return VetorizadorFalso()

    monkeypatch.setattr("artigocerto.__main__._embedder_da_indexacao", embedder_falso)
    argumentos = ["avaliar", "--so-recuperacao", "--conjunto", str(conjunto)]
    argumentos += ["--resultados", str(tmp_path / "resultados"), *extras]
    resultado = CliRunner().invoke(app, argumentos)
    return resultado.exit_code, resultado.output


def test_avaliar_repetido_no_mesmo_dia_pede_um_rotulo(
    banco_indexado: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert avaliar_bolo(banco_indexado, tmp_path, monkeypatch)[0] == 0

    codigo, saida = avaliar_bolo(banco_indexado, tmp_path, monkeypatch)

    assert codigo == 1
    assert "já existe um resultado" in saida
    assert "--rotulo" in saida
    codigo, saida = avaliar_bolo(banco_indexado, tmp_path, monkeypatch, "--rotulo", "de-novo")
    assert codigo == 0, saida
    nomes = sorted(d.name for d in (tmp_path / "resultados").iterdir())
    assert len(nomes) == 2
    assert nomes[1] == f"{nomes[0]}_de-novo"


def test_avaliar_com_indexacao_grava_o_nome_dela_e_nao_muda_a_ativa(
    banco_indexado: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with psycopg.connect(banco_indexado, autocommit=True) as conexao:
        experimento = indexar(conexao, VetorizadorFalso(), um_trecho_por_artigo, ativar=False)
        (ativa,) = conexao.execute("SELECT id FROM indexacao WHERE ativa").fetchone()  # type: ignore[misc]

    recebidas: list[int | None] = []
    codigo, saida = avaliar_bolo(
        banco_indexado,
        tmp_path,
        monkeypatch,
        "--indexacao",
        str(experimento.indexacao_id),
        recebidas=recebidas,
    )

    assert codigo == 0, saida
    # O modelo sai da Indexação medida, não da ativa (#69).
    assert recebidas == [experimento.indexacao_id]
    (destino,) = (tmp_path / "resultados").iterdir()
    assert f"_indexacao-{experimento.indexacao_id}_" in destino.name
    with psycopg.connect(banco_indexado, autocommit=True) as conexao:
        assert conexao.execute("SELECT id FROM indexacao WHERE ativa").fetchone() == (ativa,)


def test_avaliar_com_indexacao_que_nao_existe_para_logo(
    banco_indexado: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    codigo, saida = avaliar_bolo(banco_indexado, tmp_path, monkeypatch, "--indexacao", "9999")

    assert codigo == 1
    assert "Indexação 9999 não existe" in saida


def test_avaliar_recusa_rotulo_que_nao_serve_de_nome(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    codigo, saida = avaliar_bolo("postgresql://ninguem", tmp_path, monkeypatch, "--rotulo", "../x")

    assert codigo == 2
    assert "minúsculas, números e hífens" in saida
    assert not (tmp_path / "resultados").exists()


# Distâncias, conferência antecipada e completar-distancias (#68)


async def test_coleta_grava_as_distancias_de_antes_do_corte(banco_indexado: str) -> None:
    async with await conectar(banco_indexado) as conexao:
        coleta = await coletar(
            conexao,
            [ARREPENDIMENTO],
            VetorizadorFalso(),
            None,
            buscar=BuscaFalsa("art6", "art49"),
            corte_distancia=0.15,
        )
        barrada = await coletar(
            conexao,
            [BOLO],
            VetorizadorFalso(),
            None,
            buscar=BuscaFalsa("art6"),
            corte_distancia=0.05,
        )

    assert coleta.corte_distancia == 0.15
    (resultado,) = coleta.resultados
    assert [t.artigo for t in resultado.trechos] == ["cdc:art6"]
    # O art. 49 não passou do corte, mas a distância dele fica gravada.
    assert resultado.distancias == pytest.approx((0.1, 0.2))
    (resultado,) = barrada.resultados
    assert resultado.trechos == ()
    assert resultado.distancias == pytest.approx((0.1,))


async def test_grava_as_distancias_no_json_e_no_relatorio(
    banco_indexado: str, tmp_path: Path
) -> None:
    coleta = await coleta_completa(banco_indexado)
    arrependimento, bolo = coleta.resultados
    coleta = dataclasses.replace(
        coleta,
        resultados=[
            dataclasses.replace(
                arrependimento, distancias=tuple(0.3 + 0.01 * i for i in range(20))
            ),
            dataclasses.replace(bolo, distancias=tuple(0.8 + 0.005 * i for i in range(20))),
        ],
    )

    destino = gravar_resultados(
        tmp_path, execucao(coleta, calcular_metricas(coleta.resultados), "qwen3:8b-q4_K_M")
    )

    dados = json.loads((destino / "resultados.json").read_text(encoding="utf-8"))
    assert dados["corte_distancia"] == 0.75
    primeiro, segundo = dados["resultados"]
    assert len(primeiro["distancias"]) == 20
    assert primeiro["distancia_do_1o"] == pytest.approx(0.3)
    assert primeiro["diferenca_do_1o_ao_10o"] == pytest.approx(0.09)
    assert segundo["distancia_do_1o"] == pytest.approx(0.8)
    grupos = dados["distancias_por_tipo"]
    assert [g["grupo"] for g in grupos] == ["respondivel", "fora_do_assunto", "nao_respondiveis"]
    assert grupos[0]["distancia_do_1o"]["mediana"] == pytest.approx(0.3)
    assert grupos[2]["diferenca_do_1o_ao_10o"]["perguntas"] == 1

    tabela = (destino / "resultados.md").read_text(encoding="utf-8")
    assert "- Corte de similaridade: 0,75" in tabela
    assert "| respondivel | 1 | 0,300 | 0,300 | 0,300 | 0,090 | 0,090 | 0,090 |" in tabela
    assert "| não respondíveis (todas) | 1 | 0,800 | 0,800 | 0,800 | 0,045 |" in tabela
    # Da mais próxima à mais distante, com a posição do artigo esperado e a Recusa.
    mais_proxima = tabela.index("| arrependimento | respondivel | 0,300 | 0,090 | 1 | não |")
    assert mais_proxima < tabela.index("| bolo | fora_do_assunto | 0,800 | 0,045 | — | sim |")


async def test_relatorio_sem_distancias_diz_que_nao_foram_gravadas(
    banco_indexado: str, tmp_path: Path
) -> None:
    coleta = await coleta_completa(banco_indexado)
    coleta = dataclasses.replace(
        coleta, resultados=[dataclasses.replace(r, distancias=()) for r in coleta.resultados]
    )

    destino = gravar_resultados(
        tmp_path, execucao(coleta, calcular_metricas(coleta.resultados), None)
    )

    tabela = (destino / "resultados.md").read_text(encoding="utf-8")
    assert "não gravou as distâncias" in tabela
    assert "### Por Tipo de pergunta" not in tabela


def test_avaliar_repetido_para_antes_de_rodar_as_perguntas(
    banco_indexado: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert avaliar_bolo(banco_indexado, tmp_path, monkeypatch)[0] == 0

    async def coleta_proibida(*_: object, **__: object) -> Coleta:
        raise AssertionError("rodou as Perguntas antes de conferir o diretório")

    monkeypatch.setattr("artigocerto.__main__.coletar", coleta_proibida)
    codigo, saida = avaliar_bolo(banco_indexado, tmp_path, monkeypatch)

    assert codigo == 1
    assert "já existe um resultado" in saida


async def coleta_sem_distancias(url: str, busca: BuscaFalsa) -> Coleta:
    """Uma coleta como as de antes da #68: sem distâncias, sem corte e sem arquivo do modelo."""
    async with await conectar(url) as conexao:
        coleta = await coletar(
            conexao, [ARREPENDIMENTO, BOLO], VetorizadorFalso(), None, buscar=busca
        )
    return dataclasses.replace(
        coleta,
        indexacao=dataclasses.replace(coleta.indexacao, arquivo_modelo=None),
        resultados=[dataclasses.replace(r, distancias=()) for r in coleta.resultados],
        corte_distancia=None,
    )


async def test_completar_refaz_so_a_busca_e_grava_as_distancias(banco_indexado: str) -> None:
    antiga = await coleta_sem_distancias(banco_indexado, BuscaFalsa("art49", "art6"))

    async with await conectar(banco_indexado) as conexao:
        completa = await completar_distancias(
            conexao, antiga, VetorizadorFalso(), 0.75, buscar=BuscaFalsa("art49", "art6")
        )

    assert completa.corte_distancia == 0.75
    assert completa.indexacao.arquivo_modelo == "nenhum"
    for velho, novo in zip(antiga.resultados, completa.resultados, strict=True):
        assert novo.distancias == pytest.approx((0.1, 0.2))
        assert dataclasses.replace(novo, distancias=()) == velho


async def test_completar_recusa_busca_que_nao_devolve_os_trechos_gravados(
    banco_indexado: str,
) -> None:
    antiga = await coleta_sem_distancias(banco_indexado, BuscaFalsa("art49", "art6"))

    async with await conectar(banco_indexado) as conexao:
        # Outra ordem: outra busca.
        with pytest.raises(AvaliacaoImpossivel, match="arrependimento: a busca de hoje"):
            await completar_distancias(
                conexao, antiga, VetorizadorFalso(), 0.75, buscar=BuscaFalsa("art6", "art49")
            )
        # Corte menor que o da execução: o art. 6, gravado em 2º, ficaria de fora.
        with pytest.raises(AvaliacaoImpossivel, match=r"com corte 0.15"):
            await completar_distancias(
                conexao, antiga, VetorizadorFalso(), 0.15, buscar=BuscaFalsa("art49", "art6")
            )


async def test_completar_recusa_indexacao_que_nao_existe_ou_outro_corte(
    banco_indexado: str,
) -> None:
    antiga = await coleta_sem_distancias(banco_indexado, BuscaFalsa("art49"))
    sumida = dataclasses.replace(
        antiga, indexacao=dataclasses.replace(antiga.indexacao, id=antiga.indexacao.id + 1000)
    )

    async with await conectar(banco_indexado) as conexao:
        with pytest.raises(AvaliacaoImpossivel, match="não existe neste banco"):
            await completar_distancias(
                conexao, sumida, VetorizadorFalso(), 0.75, buscar=BuscaFalsa("art49")
            )
        com_corte = dataclasses.replace(antiga, corte_distancia=0.5)
        with pytest.raises(AvaliacaoImpossivel, match=r"usou o corte 0.5"):
            await completar_distancias(
                conexao, com_corte, VetorizadorFalso(), 0.75, buscar=BuscaFalsa("art49")
            )


def test_comando_completar_distancias_so_acrescenta(
    banco_indexado: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert avaliar_bolo(banco_indexado, tmp_path, monkeypatch)[0] == 0
    (destino,) = (tmp_path / "resultados").iterdir()
    completo = json.loads((destino / "resultados.json").read_text(encoding="utf-8"))
    # Como um resultado de antes da #68.
    antigo = json.loads(json.dumps(completo))
    for campo in ("corte_distancia", "distancias_por_tipo"):
        del antigo[campo]
    del antigo["indexacao"]["arquivo_modelo"]
    for resultado in antigo["resultados"]:
        for campo in ("distancias", "distancia_do_1o", "diferenca_do_1o_ao_10o"):
            del resultado[campo]
    (destino / "resultados.json").write_text(json.dumps(antigo), encoding="utf-8")
    # Um corte que a execução não pode ter usado: nenhum Trecho gravado passaria dele.
    saida = CliRunner().invoke(app, ["completar-distancias", str(destino), "--corte", "0.0001"])
    assert saida.exit_code == 1
    assert "não devolve os Trechos gravados" in saida.output
    assert json.loads((destino / "resultados.json").read_text(encoding="utf-8")) == antigo

    saida = CliRunner().invoke(app, ["completar-distancias", str(destino), "--corte", "0.75"])

    assert saida.exit_code == 0, saida.output
    assert json.loads((destino / "resultados.json").read_text(encoding="utf-8")) == completo
    assert "### Por Tipo de pergunta" in (destino / "resultados.md").read_text(encoding="utf-8")
    saida = CliRunner().invoke(app, ["completar-distancias", str(destino), "--corte", "0.75"])
    assert saida.exit_code == 0
    assert "já tem as distâncias" in saida.output


# Revisão das Respostas com decisivos e variantes do prompt (#73)

ARREPENDIMENTO_COM_DECISIVO = dataclasses.replace(ARREPENDIMENTO, decisivos=("cdc:art49_par1u",))


async def test_coleta_grava_o_que_entrou_no_prompt_e_o_texto_dos_decisivos(
    banco_indexado: str,
) -> None:
    llm = LLMRoteirizado([saida_do_llm(True, ["cdc:art49_cpt"])])
    async with await conectar(banco_indexado) as conexao:
        coleta = await coletar(
            conexao,
            [ARREPENDIMENTO_COM_DECISIVO],
            VetorizadorFalso(),
            llm,
            buscar=BuscaFalsa("art49", "art6"),
            montar=functools.partial(montar_prompt, prompt="limites"),
        )

    (resultado,) = coleta.resultados
    # Na ordem do prompt: o art. 49 primeiro, com os seus Dispositivos, e depois o art. 6º.
    assert resultado.dispositivos_no_prompt[:3] == (
        "cdc:art49_cpt",
        "cdc:art49_par1u",
        "cdc:art6_cpt",
    )
    assert REGRA_DOS_LIMITES in llm.pedidos[0].mensagens[0].conteudo
    assert list(coleta.textos_dos_decisivos) == ["cdc:art49_par1u"]
    assert coleta.textos_dos_decisivos["cdc:art49_par1u"].startswith("Parágrafo único. ")


async def test_coleta_com_a_inversa_grava_o_contexto_na_ordem_em_que_o_llm_leu(
    banco_indexado: str, tmp_path: Path
) -> None:
    llm = LLMRoteirizado([saida_do_llm(True, ["cdc:art49_cpt"])])
    async with await conectar(banco_indexado) as conexao:
        coleta = await coletar(
            conexao,
            [ARREPENDIMENTO_COM_DECISIVO],
            VetorizadorFalso(),
            llm,
            buscar=BuscaFalsa("art49", "art6"),
            montar=functools.partial(montar_prompt, prompt="inversa"),
        )

    (resultado,) = coleta.resultados
    # O art. 49, o mais relevante, por último: perto da Pergunta.
    assert resultado.dispositivos_no_prompt is not None
    assert resultado.dispositivos_no_prompt[0] == "cdc:art6_cpt"
    assert resultado.dispositivos_no_prompt[-2:] == ("cdc:art49_cpt", "cdc:art49_par1u")
    base = execucao(coleta, calcular_metricas(coleta.resultados), "qwen3:8b-q4_K_M")
    destino = gravar_resultados(tmp_path, dataclasses.replace(base, prompt="inversa"))
    lista = (destino / ARQUIVO_LISTA).read_text(encoding="utf-8")
    assert "| `cdc:art49_par1u` | 1 | artigo 2 de 2 | não |" in lista


async def test_sem_llm_ou_sem_trechos_nada_entra_no_prompt(banco_indexado: str) -> None:
    async with await conectar(banco_indexado) as conexao:
        so_recuperacao = await coletar(
            conexao,
            [ARREPENDIMENTO_COM_DECISIVO],
            VetorizadorFalso(),
            None,
            buscar=BuscaFalsa("art49"),
        )
        barrada = await coletar(
            conexao,
            [ARREPENDIMENTO_COM_DECISIVO],
            VetorizadorFalso(),
            LLMRoteirizado([]),
            buscar=BuscaFalsa("art49"),
            corte_distancia=0.05,
        )

    assert so_recuperacao.textos_dos_decisivos == {}
    assert so_recuperacao.resultados[0].dispositivos_no_prompt is None
    # O corte barrou: Recusa sem prompt, mas o texto do decisivo continua gravado para a lista.
    assert barrada.resultados[0].recusa is True
    assert barrada.resultados[0].dispositivos_no_prompt == ()
    assert list(barrada.textos_dos_decisivos) == ["cdc:art49_par1u"]


async def test_grava_a_lista_de_revisao_e_le_os_vereditos_pendentes(
    banco_indexado: str, tmp_path: Path
) -> None:
    async with await conectar(banco_indexado) as conexao:
        coleta = await coletar(
            conexao,
            [ARREPENDIMENTO_COM_DECISIVO, BOLO],
            VetorizadorFalso(),
            LLMRoteirizado([saida_do_llm(True, ["cdc:art49_cpt"]), saida_do_llm(False)]),
            buscar=BuscaFalsa("art49"),
        )
    base = execucao(coleta, calcular_metricas(coleta.resultados), "qwen3:8b-q4_K_M")

    destino = gravar_resultados(tmp_path, dataclasses.replace(base, prompt="limites"))

    lista = (destino / ARQUIVO_LISTA).read_text(encoding="utf-8")
    assert "prompt limites" in lista
    assert "## 1. `arrependimento`" in lista
    assert "| `cdc:art49_par1u` | 1 | artigo 1 de 1 | não |" in lista
    assert "bolo" not in lista
    lida = ler_execucao(destino, com_vereditos=True)
    assert lida.prompt == "limites"
    assert lida.revisao is not None
    assert lida.revisao.vereditos == {"arrependimento": Veredito.PENDENTE}
    assert lida.coleta.textos_dos_decisivos == coleta.textos_dos_decisivos
    assert lida.coleta.resultados[0].dispositivos_no_prompt == (
        "cdc:art49_cpt",
        "cdc:art49_par1u",
    )
    assert "- Prompt: limites" in (destino / "resultados.md").read_text(encoding="utf-8")


async def test_sem_decisivos_ou_sem_llm_nao_ha_lista(banco_indexado: str, tmp_path: Path) -> None:
    coleta = await coleta_completa(banco_indexado)
    com_llm = execucao(coleta, calcular_metricas(coleta.resultados), "x")
    async with await conectar(banco_indexado) as conexao:
        so_recuperacao = await coletar(
            conexao,
            [ARREPENDIMENTO_COM_DECISIVO],
            VetorizadorFalso(),
            None,
            buscar=BuscaFalsa("art49"),
        )
    sem_llm = execucao(so_recuperacao, calcular_metricas(so_recuperacao.resultados), None)

    for gravada in (com_llm, dataclasses.replace(sem_llm, conjunto="outro.yaml")):
        destino = gravar_resultados(tmp_path, gravada)
        assert not (destino / ARQUIVO_LISTA).exists()
        assert not (destino / ARQUIVO_VEREDITOS).exists()
        assert ler_execucao(destino, com_vereditos=True).revisao is None


class LLMDoComando(LLMRoteirizado):
    async def fechar(self) -> None:
        pass


def preparar_avaliar_com_llm(
    banco: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    criar_llm: Callable[[Configuracao], LLMDoComando],
) -> Path:
    """Prepara o `avaliar` com o LLM falso e devolve um Conjunto de uma Pergunta com decisivo."""
    conjunto = tmp_path / "arrependimento.yaml"
    conjunto.write_text(
        "perguntas:\n"
        "  - id: arrependimento\n"
        "    pergunta: Comprei pela internet e me arrependi, posso devolver?\n"
        "    tipo: respondivel\n"
        "    artigos: [cdc:art49]\n"
        "    decisivos: [cdc:art49_par1u]\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("DATABASE_URL", banco)
    # Com os vetores falsos, nenhum corte de verdade garante que algum Trecho chegue ao LLM.
    monkeypatch.setenv("CORTE_DISTANCIA", "2.0")
    monkeypatch.setattr(
        "artigocerto.__main__._embedder_da_indexacao", lambda *_: VetorizadorFalso()
    )
    monkeypatch.setattr("artigocerto.__main__.criar_llm", criar_llm)
    return conjunto


def test_avaliar_com_prompt_grava_a_variante_e_a_lista(
    banco_indexado: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    llm = LLMDoComando([saida_do_llm(False)])
    conjunto = preparar_avaliar_com_llm(
        banco_indexado, tmp_path, monkeypatch, lambda _configuracao: llm
    )
    argumentos = ["avaliar", "--conjunto", str(conjunto), "--prompt", "limites"]
    argumentos += ["--resultados", str(tmp_path / "resultados"), "--rotulo", "prompt-limites"]

    resultado = CliRunner().invoke(app, argumentos)

    assert resultado.exit_code == 0, resultado.output
    assert REGRA_DOS_LIMITES in llm.pedidos[0].mensagens[0].conteudo
    (destino,) = (tmp_path / "resultados").iterdir()
    assert destino.name.endswith("_prompt-limites")
    dados = json.loads((destino / "resultados.json").read_text(encoding="utf-8"))
    assert dados["prompt"] == "limites"
    # O LLM recusou: a Pergunta aparece na lista, como Recusa, e não há o que revisar.
    assert "**Recusa**, fora da revisão." in (destino / ARQUIVO_LISTA).read_text(encoding="utf-8")
    assert ler_execucao(destino, com_vereditos=True).revisao == Revisao(None, {}, {})


@pytest.mark.parametrize("pensar", [True, False], ids=["ligado", "desligado"])
def test_avaliar_grava_se_o_raciocinio_do_llm_estava_ligado(
    banco_indexado: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, pensar: bool
) -> None:
    configuracoes: list[Configuracao] = []

    def llm_do_comando(configuracao: Configuracao) -> LLMDoComando:
        configuracoes.append(configuracao)
        return LLMDoComando([saida_do_llm(False)])

    conjunto = preparar_avaliar_com_llm(banco_indexado, tmp_path, monkeypatch, llm_do_comando)
    monkeypatch.setenv("PENSAR_LLM", "true" if pensar else "false")
    argumentos = ["avaliar", "--conjunto", str(conjunto), "--rotulo", "pensar"]
    argumentos += ["--resultados", str(tmp_path / "resultados")]

    resultado = CliRunner().invoke(app, argumentos)

    assert resultado.exit_code == 0, resultado.output
    # O LLM recebe a mesma configuração que o resultado grava.
    assert [c.pensar_llm for c in configuracoes] == [pensar]
    (destino,) = (tmp_path / "resultados").iterdir()
    assert destino.name.endswith("_pensar")
    dados = json.loads((destino / "resultados.json").read_text(encoding="utf-8"))
    assert dados["pensar_llm"] is pensar
    assert ler_execucao(destino).pensar_llm is pensar
    descricao = "ligado" if pensar else "desligado"
    tabela = (destino / "resultados.md").read_text(encoding="utf-8")
    assert f"- Raciocínio do LLM: {descricao}" in tabela
    assert f"raciocínio {descricao}," in (destino / ARQUIVO_LISTA).read_text(encoding="utf-8")


def test_so_recuperacao_e_execucao_antiga_nao_registram_o_raciocinio(
    banco_indexado: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    codigo, saida = avaliar_bolo(banco_indexado, tmp_path, monkeypatch)
    assert codigo == 0, saida
    (destino,) = (tmp_path / "resultados").iterdir()
    dados = json.loads((destino / "resultados.json").read_text(encoding="utf-8"))
    assert dados["pensar_llm"] is None
    assert "Raciocínio" not in (destino / "resultados.md").read_text(encoding="utf-8")

    # Um resultado de antes da #110, sem o campo: None, e não "desligado".
    del dados["pensar_llm"]
    (destino / "resultados.json").write_text(json.dumps(dados), encoding="utf-8")
    assert ler_execucao(destino).pensar_llm is None


@pytest.mark.parametrize(
    ("extras", "mensagem"),
    [
        (["--prompt", "nao-existe"], "use uma de: base, limites, inversa"),
        (["--prompt", "limites"], "sem o LLM"),
    ],
    ids=["variante-que-nao-existe", "sem-llm"],
)
def test_avaliar_recusa_prompt_que_nao_serve(
    banco_indexado: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    extras: list[str],
    mensagem: str,
) -> None:
    # `avaliar_bolo` roda no modo só de recuperação.
    codigo, saida = avaliar_bolo(banco_indexado, tmp_path, monkeypatch, *extras)

    assert codigo == 2
    assert mensagem in saida
    assert not (tmp_path / "resultados").exists()


def test_avaliar_com_busca_grava_a_busca_no_nome_e_no_resultado(
    banco_indexado: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    codigo, saida = avaliar_bolo(banco_indexado, tmp_path, monkeypatch, "--busca", "hibrida")

    assert codigo == 0, saida
    (destino,) = (tmp_path / "resultados").iterdir()
    assert destino.name.endswith("_bolo_recuperacao_busca-hibrida")
    assert ler_execucao(destino).busca is Busca.HIBRIDA


def test_avaliar_recusa_busca_que_nao_existe(
    banco_indexado: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    codigo, saida = avaliar_bolo(banco_indexado, tmp_path, monkeypatch, "--busca", "bm25")

    assert codigo == 2
    assert "vetorial" in saida
    assert not (tmp_path / "resultados").exists()


def test_completar_distancias_nao_toca_nos_vereditos(
    banco_indexado: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert avaliar_bolo(banco_indexado, tmp_path, monkeypatch)[0] == 0
    (destino,) = (tmp_path / "resultados").iterdir()
    vereditos = destino / ARQUIVO_VEREDITOS
    vereditos.write_text("revisor: Luan\nrespostas: {}\n", encoding="utf-8")

    saida = CliRunner().invoke(app, ["completar-distancias", str(destino), "--corte", "0.75"])

    assert saida.exit_code == 0, saida.output
    assert vereditos.read_text(encoding="utf-8") == "revisor: Luan\nrespostas: {}\n"
