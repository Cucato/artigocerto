"""O cliente do Claude Code para o juiz (#113), com um executor falso: nenhum processo, sem rede.

Conceito em docs/conceitos/llm-juiz.md, seção 4.
"""

import asyncio
import json
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest

from artigocerto.avaliacao.claude_code import (
    CAMINHO_NO_NPM,
    InterrupcaoDoClaudeCode,
    LLMClaudeCode,
    ProcessoConcluido,
    localizar_claude,
)
from artigocerto.avaliacao.juiz import ESQUEMA_DO_JUIZ, mensagens_do_juiz
from artigocerto.config import RAIZ_REPOSITORIO
from artigocerto.resposta.llm import SaidaInvalidaDoLLM

SAIDA = {"justificativa": "Diz que pode; não pode.", "veredito": "contraria"}
EXECUTAVEL = Path("/usr/bin/claude")


def json_do_claude(**campos: Any) -> str:
    """O formato de `claude -p --output-format json`, recortado do que a chamada real devolve."""
    base: dict[str, Any] = {
        "type": "result",
        "subtype": "success",
        "is_error": False,
        "num_turns": 2,
        "result": json.dumps(SAIDA, ensure_ascii=False),
        "structured_output": SAIDA,
        "total_cost_usd": 0.015,
        "modelUsage": {"claude-sonnet-5-5": {"inputTokens": 2, "outputTokens": 100}},
    }
    return json.dumps({**base, **campos}, ensure_ascii=False)


@dataclass
class Chamada:
    comando: list[str]
    entrada: str
    ambiente: dict[str, str]
    diretorio: Path
    diretorio_existia_vazio: bool


@dataclass
class ExecutorFalso:
    saida: str = field(default_factory=json_do_claude)
    codigo: int = 0
    erro: str = ""
    excecao: Exception | None = None
    interromper_depois_de: int | None = None
    """Depois de tantas chamadas, devolve o limite da assinatura, como o Claude Code real."""
    chamadas: list[Chamada] = field(default_factory=list)

    def __call__(
        self, comando: list[str], entrada: str, ambiente: dict[str, str], diretorio: Path, _: float
    ) -> ProcessoConcluido:
        vazio = diretorio.is_dir() and not any(diretorio.iterdir())
        self.chamadas.append(Chamada(comando, entrada, ambiente, diretorio, vazio))
        if self.excecao is not None:
            raise self.excecao
        if (
            self.interromper_depois_de is not None
            and len(self.chamadas) > self.interromper_depois_de
        ):
            return ProcessoConcluido(1, json_do_claude(is_error=True, result="usage limit"), "")
        return ProcessoConcluido(self.codigo, self.saida, self.erro)


def cliente(executor: ExecutorFalso, ambiente: dict[str, str] | None = None) -> LLMClaudeCode:
    return LLMClaudeCode(
        "sonnet",
        executavel=EXECUTAVEL,
        executar=executor,
        ambiente={"PATH": "/usr/bin", "ANTHROPIC_API_KEY": "sk-nao-usar"}
        if ambiente is None
        else ambiente,
    )


def gerar(llm: LLMClaudeCode) -> dict[str, Any]:
    mensagens = mensagens_do_juiz("Posso sacar?", "Pode sacar [1].", [("fgts:art20", "I - ...")])
    return asyncio.run(llm.gerar_json(mensagens, ESQUEMA_DO_JUIZ))


def test_devolve_a_saida_estruturada_e_guarda_o_modelo_que_respondeu() -> None:
    llm = cliente(ExecutorFalso())
    assert llm.descricao == "Claude Code (claude -p), modelo apelido sonnet"
    assert gerar(llm) == SAIDA
    assert llm.modelos_usados == {"claude-sonnet-5-5"}
    assert llm.descricao == "Claude Code (claude -p), modelo claude-sonnet-5-5"


def test_o_comando_troca_o_prompt_e_desliga_ferramentas_e_configuracoes() -> None:
    executor = ExecutorFalso()
    gerar(cliente(executor))
    comando = executor.chamadas[0].comando
    assert comando[:2] == [str(EXECUTAVEL), "-p"]

    def valor(opcao: str) -> str:
        return comando[comando.index(opcao) + 1]

    assert valor("--model") == "sonnet"
    assert valor("--system-prompt").startswith("Você confere Respostas")
    assert valor("--tools") == ""
    assert valor("--setting-sources") == ""
    assert valor("--output-format") == "json"
    assert json.loads(valor("--json-schema")) == ESQUEMA_DO_JUIZ
    assert {"--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence"} <= set(
        comando
    )
    # A mensagem do usuário vai pelo stdin, e não na linha de comando.
    assert not any("<resposta>" in parte for parte in comando)


def test_a_pergunta_vai_pelo_stdin_num_diretorio_vazio_fora_do_repositorio() -> None:
    executor = ExecutorFalso()
    gerar(cliente(executor))
    chamada = executor.chamadas[0]
    assert chamada.entrada.startswith("<pergunta>\nPosso sacar?\n</pergunta>")
    assert chamada.diretorio_existia_vazio
    assert RAIZ_REPOSITORIO not in chamada.diretorio.resolve().parents
    assert not chamada.diretorio.exists()  # apagado depois da chamada


def test_tira_a_chave_da_api_do_ambiente_para_usar_a_assinatura() -> None:
    executor = ExecutorFalso()
    gerar(cliente(executor))
    assert executor.chamadas[0].ambiente == {"PATH": "/usr/bin"}


def test_tira_tudo_o_que_levaria_a_api_paga_ou_a_uma_sessao_em_volta() -> None:
    executor = ExecutorFalso()
    ambiente = {
        "PATH": "/usr/bin",
        "ANTHROPIC_AUTH_TOKEN": "x",
        "ANTHROPIC_BASE_URL": "https://exemplo",
        "CLAUDE_CODE_USE_BEDROCK": "1",
        "CLAUDE_CODE_USE_VERTEX": "1",
        "CLAUDE_CODE_USE_FOUNDRY": "1",
        "CLAUDECODE": "1",
        "CLAUDE_CODE_ENTRYPOINT": "cli",
    }
    gerar(cliente(executor, ambiente))
    assert executor.chamadas[0].ambiente == {"PATH": "/usr/bin"}


def test_erro_do_claude_code_e_interrupcao() -> None:
    saida = json_do_claude(
        is_error=True,
        subtype="success",
        result="Claude AI usage limit reached",
        structured_output=None,
    )
    with pytest.raises(InterrupcaoDoClaudeCode, match="usage limit"):
        gerar(cliente(ExecutorFalso(saida=saida, codigo=1)))


def test_codigo_de_saida_diferente_de_zero_e_interrupcao_mesmo_sem_is_error() -> None:
    with pytest.raises(InterrupcaoDoClaudeCode):
        gerar(cliente(ExecutorFalso(codigo=1)))


@pytest.mark.parametrize("subtipo", ["error_max_structured_output_retries", "error_max_turns"])
def test_erro_do_esquema_ou_dos_turnos_e_falha_da_resposta(subtipo: str) -> None:
    """O modelo não acertou o esquema nem gastando os turnos: é do texto, e não da rede."""
    saida = json_do_claude(is_error=True, subtype=subtipo, structured_output=None)
    with pytest.raises(SaidaInvalidaDoLLM, match="esquema"):
        gerar(cliente(ExecutorFalso(saida=saida, codigo=1)))


def test_sucesso_sem_saida_estruturada_e_falha_da_resposta() -> None:
    saida = json_do_claude(structured_output=None, result="Não sei.")
    with pytest.raises(SaidaInvalidaDoLLM, match="Não sei"):
        gerar(cliente(ExecutorFalso(saida=saida)))


@pytest.mark.parametrize("saida", ["", "Not logged in · Please run /login", "[1, 2]"])
def test_saida_que_nao_e_um_objeto_json_e_interrupcao(saida: str) -> None:
    with pytest.raises(InterrupcaoDoClaudeCode):
        gerar(cliente(ExecutorFalso(saida=saida, codigo=1, erro="Not logged in")))


@pytest.mark.parametrize(
    "excecao",
    [subprocess.TimeoutExpired(["claude"], 300), FileNotFoundError("claude"), PermissionError()],
)
def test_tempo_esgotado_ou_executavel_que_nao_roda_e_interrupcao(excecao: Exception) -> None:
    with pytest.raises(InterrupcaoDoClaudeCode):
        gerar(cliente(ExecutorFalso(excecao=excecao)))


def test_no_windows_o_cmd_do_npm_vira_o_exe_ao_lado(tmp_path: Path) -> None:
    """Um `.cmd` passaria o esquema e o prompt pelo cmd.exe, que reinterpreta aspas e `<>|`."""
    cmd = tmp_path / "claude.CMD"
    cmd.write_text("@ECHO off", encoding="utf-8")
    with pytest.raises(InterrupcaoDoClaudeCode, match=r"claude\.exe"):
        localizar_claude(str(cmd), "win32")
    exe = tmp_path / CAMINHO_NO_NPM
    exe.parent.mkdir(parents=True)
    exe.write_bytes(b"MZ")
    assert localizar_claude(str(cmd), "win32") == exe


def test_fora_do_windows_e_com_exe_o_caminho_vale_como_esta(tmp_path: Path) -> None:
    assert localizar_claude("/usr/local/bin/claude", "linux") == Path("/usr/local/bin/claude")
    exe = str(tmp_path / "claude.exe")
    assert localizar_claude(exe, "win32") == Path(exe)


def test_sem_claude_no_path_e_interrupcao(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("shutil.which", lambda _: None)
    with pytest.raises(InterrupcaoDoClaudeCode, match="PATH"):
        localizar_claude()
