"""O `julgar`, o `concordancia-do-juiz` e o `avaliar --juiz` (#113), com um Claude Code falso.

O LLM do juiz é o `LLMClaudeCode` de verdade, com um executor que não roda processo nenhum.
"""

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from artigocerto.__main__ import app
from artigocerto.avaliacao.claude_code import LLMClaudeCode
from artigocerto.avaliacao.coleta import Coleta, ResultadoColetado
from artigocerto.avaliacao.conjunto import PerguntaDeAvaliacao, TipoDePergunta
from artigocerto.avaliacao.consultas import DescricaoDaIndexacao
from artigocerto.avaliacao.juiz import ARQUIVO_JUIZ
from artigocerto.avaliacao.metricas import calcular_metricas
from artigocerto.avaliacao.relatorio import Execucao, gravar_resultados
from artigocerto.avaliacao.revisao import ARQUIVO_VEREDITOS
from tests.test_claude_code import ExecutorFalso, json_do_claude

INDEXACAO = DescricaoDaIndexacao(
    id=14,
    modelo="onnx-community/embeddinggemma-300m-ONNX@5090578d",
    hash_modelo="a" * 64,
    dimensao=768,
    estrategia_chunking="v1",
    parametros={"limite_artigo": 800, "tamanho_janela": 400},
    criada_em=datetime(2026, 12, 21, 10, 0, tzinfo=UTC),
    arquivo_modelo="onnx/model_quantized_gather.onnx",
)


def pergunta(id_pergunta: str) -> PerguntaDeAvaliacao:
    return PerguntaDeAvaliacao(
        id=id_pergunta,
        pergunta=f"Pergunta {id_pergunta}?",
        tipo=TipoDePergunta.RESPONDIVEL,
        artigos=("fgts:art20",),
        decisivos=("fgts:art20_cpt_inc1",),
    )


def gravar_execucao(
    destino: Path, respostas: dict[str, str], rotulo: str | None = None, recusa: bool = False
) -> Path:
    resultados = [
        ResultadoColetado(
            pergunta=pergunta(i),
            trechos=(),
            latencia_busca_ms=100.0,
            recusa=recusa,
            resposta=texto,
            latencia_llm_ms=9000.0,
            dispositivos_no_prompt=(),
        )
        for i, texto in respostas.items()
    ]
    coleta = Coleta(INDEXACAO, resultados, 0.75, {"fgts:art20_cpt_inc1": "I - sem justa causa."})
    execucao = Execucao(
        quando=datetime(2026, 12, 19, 0, 14).astimezone(),
        conjunto="dados/avaliacao/conjunto-fase-2.yaml",
        hash_conjunto="ab" * 32,
        modelo_llm="qwen3:8b-q4_K_M",
        coleta=coleta,
        metricas=calcular_metricas(resultados),
        rotulo=rotulo,
        prompt="base",
    )
    return gravar_resultados(destino, execucao)


def veredito_do_juiz(veredito: str) -> str:
    saida = {"justificativa": f"Justificativa de {veredito}.", "veredito": veredito}
    return json_do_claude(structured_output=saida)


@pytest.fixture
def executor(monkeypatch: pytest.MonkeyPatch) -> ExecutorFalso:
    falso = ExecutorFalso(saida=veredito_do_juiz("contraria"))
    monkeypatch.setattr(
        "artigocerto.__main__._criar_juiz",
        lambda modelo: LLMClaudeCode(modelo, executavel=Path("claude"), executar=falso),
    )
    return falso


def preencher_revisao(diretorio: Path, vereditos: dict[str, str], revisor: str = "Luan") -> None:
    respostas = {i: {"veredito": v, "nota": None} for i, v in vereditos.items()}
    texto = yaml.safe_dump({"revisor": revisor, "respostas": respostas}, allow_unicode=True)
    (diretorio / ARQUIVO_VEREDITOS).write_text(texto, encoding="utf-8")


def test_julgar_grava_o_juiz_ao_lado_sem_tocar_no_revisao(
    tmp_path: Path, executor: ExecutorFalso
) -> None:
    diretorio = gravar_execucao(tmp_path, {"a": "Pode sacar.", "b": "Não pode."})
    preencher_revisao(diretorio, {"a": "respeita", "b": "pendente"})
    revisao_antes = (diretorio / ARQUIVO_VEREDITOS).read_text(encoding="utf-8")

    saida = CliRunner().invoke(app, ["julgar", str(diretorio)])
    assert saida.exit_code == 0, saida.output
    assert "2 Respostas; o juiz deu 2 contraria" in saida.output
    assert "vale o veredito da pessoa em 1" in saida.output
    assert (diretorio / ARQUIVO_VEREDITOS).read_text(encoding="utf-8") == revisao_antes
    juiz = yaml.safe_load((diretorio / ARQUIVO_JUIZ).read_text(encoding="utf-8"))
    assert juiz["juiz"] == "Claude Code (claude -p), modelo claude-sonnet-5-5"
    assert juiz["respostas"]["a"] == {
        "veredito": "contraria",
        "justificativa": "Justificativa de contraria.",
        "falha": None,
    }
    assert len(executor.chamadas) == 2


def test_julgar_nao_sobrescreve_e_grava_ao_lado_com_saida(
    tmp_path: Path, executor: ExecutorFalso
) -> None:
    diretorio = gravar_execucao(tmp_path, {"a": "Pode sacar."})
    assert CliRunner().invoke(app, ["julgar", str(diretorio)]).exit_code == 0
    repetida = CliRunner().invoke(app, ["julgar", str(diretorio)])
    assert repetida.exit_code == 1
    assert "nada foi julgado" in repetida.output
    assert len(executor.chamadas) == 1
    ao_lado = CliRunner().invoke(app, ["julgar", str(diretorio), "--saida", "juiz-2.yaml"])
    assert ao_lado.exit_code == 0, ao_lado.output
    assert (diretorio / "juiz-2.yaml").exists()


@pytest.mark.parametrize("saida", ["revisao.yaml", "../juiz.yaml", "juiz.json"])
def test_julgar_recusa_uma_saida_que_estragaria_outro_arquivo(
    tmp_path: Path, executor: ExecutorFalso, saida: str
) -> None:
    diretorio = gravar_execucao(tmp_path, {"a": "Pode sacar."})
    resultado = CliRunner().invoke(app, ["julgar", str(diretorio), "--saida", saida])
    assert resultado.exit_code != 0
    assert executor.chamadas == []


def test_julgar_varias_execucoes_julga_a_resposta_repetida_uma_vez(
    tmp_path: Path, executor: ExecutorFalso
) -> None:
    primeira = gravar_execucao(tmp_path, {"a": "Pode sacar.", "b": "Não pode."})
    segunda = gravar_execucao(tmp_path, {"a": "Pode sacar.", "b": "Outra."}, rotulo="limites")
    saida = CliRunner().invoke(app, ["julgar", str(primeira), str(segunda)])
    assert saida.exit_code == 0, saida.output
    assert len(executor.chamadas) == 3


def test_julgar_interrompido_mantem_as_execucoes_ja_julgadas(
    tmp_path: Path, executor: ExecutorFalso
) -> None:
    primeira = gravar_execucao(tmp_path, {"a": "Pode sacar."})
    segunda = gravar_execucao(tmp_path, {"b": "Outra."}, rotulo="limites")
    executor.interromper_depois_de = 1
    saida = CliRunner().invoke(app, ["julgar", str(primeira), str(segunda)])
    assert saida.exit_code == 1
    assert "o juiz parou" in saida.output
    assert (primeira / ARQUIVO_JUIZ).exists()
    assert not (segunda / ARQUIVO_JUIZ).exists()


def test_concordancia_contra_a_pessoa(tmp_path: Path, executor: ExecutorFalso) -> None:
    diretorio = gravar_execucao(tmp_path, {"a": "Pode sacar.", "b": "Não pode.", "c": "Talvez."})
    preencher_revisao(diretorio, {"a": "contraria", "b": "respeita", "c": "pendente"})
    assert CliRunner().invoke(app, ["julgar", str(diretorio)]).exit_code == 0
    relatorio = tmp_path / "concordancia.md"
    saida = CliRunner().invoke(
        app, ["concordancia-do-juiz", str(diretorio), "--saida", str(relatorio)]
    )
    assert saida.exit_code == 0, saida.output
    texto = relatorio.read_text(encoding="utf-8")
    assert "- 2 Respostas distintas na conta." in texto
    assert "- 1 sem veredito de referência" in texto
    assert (
        f"| {diretorio.name} | Luan | Claude Code (claude -p), modelo claude-sonnet-5-5 |" in texto
    )
    assert "| b | 9 | respeita | contraria | Justificativa de contraria. |" in texto


def test_concordancia_entre_duas_rodadas_do_juiz(tmp_path: Path, executor: ExecutorFalso) -> None:
    diretorio = gravar_execucao(tmp_path, {"a": "Pode sacar."})
    assert CliRunner().invoke(app, ["julgar", str(diretorio)]).exit_code == 0
    executor.saida = veredito_do_juiz("respeita")
    CliRunner().invoke(app, ["julgar", str(diretorio), "--saida", "juiz-2.yaml"])
    saida = CliRunner().invoke(
        app, ["concordancia-do-juiz", str(diretorio), "--referencia", "juiz-2.yaml"]
    )
    assert saida.exit_code == 0, saida.output
    assert "# Estabilidade do LLM juiz" in saida.output
    assert "| 5. Estabilidade | 0,00 | ≥ 0,90 | não |" in saida.output


def test_concordancia_sem_o_arquivo_do_juiz_e_erro(tmp_path: Path) -> None:
    diretorio = gravar_execucao(tmp_path, {"a": "Pode sacar."})
    saida = CliRunner().invoke(app, ["concordancia-do-juiz", str(diretorio)])
    assert saida.exit_code == 1
    assert "rode o `julgar`" in saida.output


def test_concordancia_recusa_juizes_com_prompts_diferentes(
    tmp_path: Path, executor: ExecutorFalso
) -> None:
    primeira = gravar_execucao(tmp_path, {"a": "Pode sacar."})
    segunda = gravar_execucao(tmp_path, {"a": "Outra."}, rotulo="limites")
    assert CliRunner().invoke(app, ["julgar", str(primeira), str(segunda)]).exit_code == 0
    caminho = segunda / ARQUIVO_JUIZ
    dados = yaml.safe_load(caminho.read_text(encoding="utf-8"))
    dados["prompt_do_juiz"] = "000000000000"
    caminho.write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")
    saida = CliRunner().invoke(app, ["concordancia-do-juiz", str(primeira), str(segunda)])
    assert saida.exit_code == 1
    assert "prompts diferentes" in saida.output


def test_avaliar_recusa_o_juiz_sem_o_llm() -> None:
    saida = CliRunner().invoke(app, ["avaliar", "--so-recuperacao", "--juiz"])
    assert saida.exit_code != 0
    assert "não há Resposta para julgar" in saida.output


def test_julgar_o_mesmo_diretorio_escrito_de_dois_jeitos_julga_uma_vez(
    tmp_path: Path, executor: ExecutorFalso
) -> None:
    diretorio = gravar_execucao(tmp_path, {"a": "Pode sacar."})
    saida = CliRunner().invoke(app, ["julgar", str(diretorio), str(diretorio / ".")])
    assert saida.exit_code == 0, saida.output
    assert len(executor.chamadas) == 1


def test_julgar_com_revisao_pela_metade_julga_e_so_avisa(
    tmp_path: Path, executor: ExecutorFalso
) -> None:
    """O juiz não lê o revisao.yaml: um arquivo que não fecha com a lista não o impede."""
    diretorio = gravar_execucao(tmp_path, {"a": "Pode sacar.", "b": "Não pode."})
    preencher_revisao(diretorio, {"a": "respeita"})
    saida = CliRunner().invoke(app, ["julgar", str(diretorio)])
    assert saida.exit_code == 0, saida.output
    assert "o resumo ignora os vereditos da pessoa" in saida.output
    assert "vale o veredito da pessoa em 0" in saida.output
    assert (diretorio / ARQUIVO_JUIZ).exists()


def test_concordancia_deixa_de_fora_a_execucao_sem_resposta_com_decisivo(
    tmp_path: Path, executor: ExecutorFalso
) -> None:
    diretorio = gravar_execucao(tmp_path, {"a": "Pode sacar."})
    preencher_revisao(diretorio, {"a": "contraria"})
    assert CliRunner().invoke(app, ["julgar", str(diretorio)]).exit_code == 0
    # Uma execução em que a Pergunta com decisivo terminou em Recusa: o `julgar` não grava nada.
    vazia = gravar_execucao(tmp_path, {"a": ""}, rotulo="recusa", recusa=True)
    saida = CliRunner().invoke(app, ["concordancia-do-juiz", str(diretorio), str(vazia)])
    assert saida.exit_code == 0, saida.output
    assert "nenhuma Resposta com decisivo; fica de fora" in saida.output
    assert "- 1 Respostas distintas na conta." in saida.output
