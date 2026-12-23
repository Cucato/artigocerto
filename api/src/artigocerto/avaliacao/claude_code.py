"""O Claude pelo Claude Code (`claude -p`), com a assinatura do Luan: só para o LLM juiz (#113).

Fica em `avaliacao/`, e não em `resposta/`: os termos da assinatura não permitem responder às
Perguntas de outras pessoas com ela (docs/conceitos/llm-juiz.md, seção 4.2). Implementa a
interface `LLM`, então o juiz não sabe que fala com o Claude Code.
"""

import asyncio
import json
import os
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from artigocerto.resposta.llm import Mensagem, SaidaInvalidaDoLLM

MODELO_DO_JUIZ = "sonnet"
"""O apelido; o id exato que respondeu é gravado (llm-juiz.md, seção 4.1)."""

TEMPO_LIMITE_S = 300.0
MAXIMO_DE_TURNOS = 4
"""A saída estruturada gasta 2 turnos (a resposta e a ferramenta interna do esquema); o resto é
folga para uma nova tentativa do próprio Claude Code. Sem ferramentas, não há outro laço."""

VARIAVEIS_FORA_DO_AMBIENTE = frozenset(
    {
        # Qualquer uma destas faz o Claude Code usar a API, cobrada por token, ou outro provedor
        # pago, e não a assinatura: custo zero (#106).
        "ANTHROPIC_API_KEY",
        "ANTHROPIC_AUTH_TOKEN",
        "ANTHROPIC_BASE_URL",
        "CLAUDE_CODE_USE_BEDROCK",
        "CLAUDE_CODE_USE_VERTEX",
        "CLAUDE_CODE_USE_FOUNDRY",
        # As marcas de uma sessão do Claude Code em volta (um agente rodando o `julgar`): o juiz
        # é uma sessão nova e independente, e não uma filha dela.
        "CLAUDECODE",
        "CLAUDE_CODE_ENTRYPOINT",
    }
)

SUBTIPOS_DO_TEXTO = ("structured_output", "max_turns")
"""Erros do Claude Code que são do texto, e não da infraestrutura: o modelo não acertou o esquema
nem gastando os turnos. Viram falha daquela Resposta, e o julgamento segue."""

CAMINHO_NO_NPM = Path("node_modules") / "@anthropic-ai" / "claude-code" / "bin" / "claude.exe"
"""Onde o instalador do npm põe o executável, ao lado do `claude.cmd`."""


class InterrupcaoDoClaudeCode(Exception):
    """O Claude Code não respondeu por um motivo que não é do texto: fora do ar, sem login, no
    limite da assinatura, demorou demais. O julgamento para, e pode ser refeito depois."""


@dataclass(frozen=True)
class ProcessoConcluido:
    codigo: int
    saida: str
    erro: str


Executor = Callable[[list[str], str, dict[str, str], Path, float], ProcessoConcluido]
"""Roda o comando com a entrada no stdin, o ambiente e o diretório; o falso dos testes troca
este, e o resto do caminho (o comando, o ambiente, a leitura da saída) é o de verdade."""


def _executar(
    comando: list[str], entrada: str, ambiente: dict[str, str], diretorio: Path, limite: float
) -> ProcessoConcluido:
    processo = subprocess.run(
        comando,
        input=entrada,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=ambiente,
        cwd=diretorio,
        timeout=limite,
        check=False,
    )
    return ProcessoConcluido(processo.returncode, processo.stdout, processo.stderr)


def localizar_claude(encontrado: str | None = None, plataforma: str = sys.platform) -> Path:
    """O executável do Claude Code; `InterrupcaoDoClaudeCode` se não há um que sirva.

    No Windows, o npm instala um `claude.cmd`, e um `.cmd` passa os argumentos pelo `cmd.exe`,
    que reinterpreta as aspas e os `<`, `>`, `|` do prompt e do esquema. Aí vale o `claude.exe`
    que o `.cmd` chama, ao lado dele.
    """
    caminho = shutil.which("claude") if encontrado is None else encontrado
    if caminho is None:
        raise InterrupcaoDoClaudeCode("o Claude Code (`claude`) não está no PATH")
    executavel = Path(caminho)
    if plataforma == "win32" and executavel.suffix.lower() in {".cmd", ".bat"}:
        ao_lado = executavel.parent / CAMINHO_NO_NPM
        if not ao_lado.is_file():
            raise InterrupcaoDoClaudeCode(
                f"{executavel} é um script do cmd.exe, e não achei o claude.exe em {ao_lado}"
            )
        return ao_lado
    return executavel


class LLMClaudeCode:
    def __init__(
        self,
        modelo: str = MODELO_DO_JUIZ,
        executavel: Path | None = None,
        tempo_limite: float = TEMPO_LIMITE_S,
        executar: Executor = _executar,
        ambiente: Mapping[str, str] | None = None,
    ) -> None:
        self._modelo = modelo
        self._executavel = executavel
        self._tempo_limite = tempo_limite
        self._executar = executar
        self._ambiente = os.environ if ambiente is None else ambiente
        self.modelos_usados: set[str] = set()
        """Os ids exatos que responderam, lidos de `modelUsage`; o apelido muda com o tempo."""

    @property
    def descricao(self) -> str:
        modelos = ", ".join(sorted(self.modelos_usados)) or f"apelido {self._modelo}"
        return f"Claude Code (claude -p), modelo {modelos}"

    def comando(self, sistema: str, esquema: dict[str, Any]) -> list[str]:
        """A linha de comando: o prompt do juiz no lugar do do Claude Code, e nada do projeto.

        Sem ferramentas, configurações, `CLAUDE.md`, memória, MCP nem skills (llm-juiz.md,
        seção 4.3). A mensagem do usuário vai pelo stdin, não aqui.
        """
        executavel = self._executavel or localizar_claude()
        return [
            str(executavel),
            "-p",
            "--model",
            self._modelo,
            "--system-prompt",
            sistema,
            "--tools",
            "",
            "--setting-sources",
            "",
            "--strict-mcp-config",
            "--disable-slash-commands",
            "--no-session-persistence",
            "--max-turns",
            str(MAXIMO_DE_TURNOS),
            "--output-format",
            "json",
            "--json-schema",
            json.dumps(esquema, ensure_ascii=False),
        ]

    async def gerar_json(
        self, mensagens: Sequence[Mensagem], esquema: dict[str, Any]
    ) -> dict[str, Any]:
        sistema = "\n\n".join(m.conteudo for m in mensagens if m.papel == "system")
        usuario = "\n\n".join(m.conteudo for m in mensagens if m.papel == "user")
        comando = self.comando(sistema, esquema)
        ambiente = {k: v for k, v in self._ambiente.items() if k not in VARIAVEIS_FORA_DO_AMBIENTE}
        # Um diretório vazio: sem CLAUDE.md por perto. E uma thread, porque o `avaliar` roda no
        # SelectorEventLoop no Windows, que não cria subprocessos assíncronos.
        with tempfile.TemporaryDirectory(prefix="artigocerto-juiz-") as vazio:
            try:
                processo = await asyncio.to_thread(
                    self._executar, comando, usuario, ambiente, Path(vazio), self._tempo_limite
                )
            except subprocess.TimeoutExpired as erro:
                raise InterrupcaoDoClaudeCode(
                    f"o Claude Code não respondeu em {self._tempo_limite:.0f} s"
                ) from erro
            except OSError as erro:
                raise InterrupcaoDoClaudeCode(
                    f"não consegui rodar o Claude Code ({erro})"
                ) from erro
        return self._ler(processo)

    def _ler(self, processo: ProcessoConcluido) -> dict[str, Any]:
        """O `structured_output` do JSON do Claude Code.

        Sem um JSON legível ou com `is_error`, é interrupção: login, limite, rede. A exceção são
        os erros do esquema e do limite de turnos, que são do texto e viram falha da Resposta.
        Sem erro e sem `structured_output`, o modelo não seguiu o esquema: também falha.
        """
        try:
            dados = json.loads(processo.saida)
        except json.JSONDecodeError as erro:
            detalhe = (processo.erro or processo.saida).strip()[:300]
            raise InterrupcaoDoClaudeCode(
                f"o Claude Code saiu com o código {processo.codigo} sem um JSON: {detalhe}"
            ) from erro
        if not isinstance(dados, dict):
            raise InterrupcaoDoClaudeCode("o Claude Code devolveu um JSON que não é um objeto")
        if isinstance(uso := dados.get("modelUsage"), dict):
            self.modelos_usados.update(str(m) for m in uso)
        subtipo = str(dados.get("subtype", ""))
        if dados.get("is_error") or processo.codigo != 0:
            if any(s in subtipo for s in SUBTIPOS_DO_TEXTO):
                raise SaidaInvalidaDoLLM(
                    f"o Claude Code não conseguiu seguir o esquema ({subtipo})"
                )
            motivo = str(dados.get("result") or subtipo or processo.erro).strip()[:300]
            raise InterrupcaoDoClaudeCode(f"o Claude Code devolveu um erro: {motivo}")
        estruturada = dados.get("structured_output")
        if not isinstance(estruturada, dict):
            texto = str(dados.get("result", ""))[:200]
            raise SaidaInvalidaDoLLM(f"sem saída no esquema: {texto}")
        return estruturada
