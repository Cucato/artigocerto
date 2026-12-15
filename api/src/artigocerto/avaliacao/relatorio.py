"""Resultados versionados: um diretório por execução, com JSON e tabela Markdown."""

import dataclasses
import json
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path, PurePath, PurePosixPath
from typing import Any

from artigocerto.avaliacao.coleta import Coleta, ResultadoColetado
from artigocerto.avaliacao.metricas import K_RECALL, Metricas, problemas_da_resposta

ROTULOS = {
    "recall_em_5": "recall@5",
    "mrr": "MRR",
    "acerto_de_artigo": "Acerto de artigo",
    "acerto_de_dispositivo": "Acerto de Dispositivo",
    "citacoes_invalidas": "Citações inválidas",
    "respostas_fora_do_formato": "Respostas fora do formato",
    "recusa_correta": "Recusa correta",
    "recusa_indevida": "Recusa indevida",
    "latencia_busca_p50_ms": "Latência da busca p50 (ms)",
    "latencia_busca_p95_ms": "Latência da busca p95 (ms)",
    "latencia_llm_p50_ms": "Latência do LLM p50 (ms)",
    "latencia_llm_p95_ms": "Latência do LLM p95 (ms)",
}


@dataclass(frozen=True)
class Execucao:
    quando: datetime
    conjunto: str
    """Caminho do Conjunto de avaliação, como `caminho_do_conjunto` o grava."""
    hash_conjunto: str
    modelo_llm: str | None
    """None no modo só de recuperação."""
    coleta: Coleta
    metricas: Metricas
    rotulo: str | None = None
    """Sufixo opcional do diretório, para gravar ao lado de outra execução do mesmo dia."""

    @property
    def so_recuperacao(self) -> bool:
        return self.modelo_llm is None


def caminho_do_conjunto(caminho: PurePath, raiz: PurePath) -> str:
    """O caminho do Conjunto que vai para os resultados versionados, igual em toda máquina.

    Dentro da raiz do repositório, relativo a ela e com `/` (`dados/avaliacao/conjunto.yaml`);
    fora dela, só o nome do arquivo. O caminho absoluto mudaria de máquina para máquina e
    exporia o diretório local num arquivo público; o `hash_conjunto` já identifica o conteúdo.
    Os dois caminhos chegam resolvidos (absolutos, sem `..`).

    Na imagem Docker, o pacote fica em `/app/src` e a raiz calculada é a raiz do disco: aí não
    há repositório, e vale só o nome do arquivo.
    """
    if raiz.parent == raiz:
        return caminho.name
    try:
        return caminho.relative_to(raiz).as_posix()
    except ValueError:
        return caminho.name


ROTULO = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
"""Minúsculo, com hífens, como o id de uma Pergunta: vira parte do nome de um diretório."""


class ResultadoJaExiste(Exception):
    """Já há um resultado gravado com o mesmo nome; nada foi sobrescrito."""


def nome_do_diretorio(execucao: Execucao) -> str:
    """Data, Indexação, Conjunto, modo e rótulo: `2026-12-15_indexacao-4_fumaca_recuperacao`.

    O nome do arquivo do Conjunto entra porque a fumaça e o Conjunto de avaliação rodam sobre a
    mesma Indexação, às vezes no mesmo dia, e um não pode sobrescrever o resultado do outro. O
    rótulo, quando há, vai no fim (`2026-12-15_indexacao-4_fumaca_prompt-44`) e separa duas
    execuções do mesmo Conjunto, como um experimento de prompt.
    """
    conjunto = PurePosixPath(execucao.conjunto).stem
    modo = "_recuperacao" if execucao.so_recuperacao else ""
    rotulo = f"_{execucao.rotulo}" if execucao.rotulo else ""
    indexacao = execucao.coleta.indexacao.id
    return f"{execucao.quando:%Y-%m-%d}_indexacao-{indexacao}_{conjunto}{modo}{rotulo}"


def gravar_resultados(diretorio_resultados: Path, execucao: Execucao) -> Path:
    """Grava `resultados.json` e `resultados.md` num diretório novo.

    Se o diretório já existe, levanta `ResultadoJaExiste` sem tocar nele: um resultado versionado
    não pode ser trocado em silêncio por outra execução do mesmo dia.
    """
    destino = diretorio_resultados / nome_do_diretorio(execucao)
    diretorio_resultados.mkdir(parents=True, exist_ok=True)
    try:
        destino.mkdir()
    except FileExistsError as erro:
        raise ResultadoJaExiste(str(destino)) from erro
    (destino / "resultados.json").write_text(
        json.dumps(_para_json(execucao), ensure_ascii=False, indent=2, default=str) + "\n",
        encoding="utf-8",
    )
    (destino / "resultados.md").write_text(_tabela(execucao), encoding="utf-8")
    return destino


def _para_json(execucao: Execucao) -> dict[str, Any]:
    return {
        "quando": execucao.quando.isoformat(timespec="seconds"),
        "conjunto": execucao.conjunto,
        "hash_conjunto": execucao.hash_conjunto,
        "modo": "so_recuperacao" if execucao.so_recuperacao else "completo",
        "modelo_llm": execucao.modelo_llm,
        "rotulo": execucao.rotulo,
        "indexacao": dataclasses.asdict(execucao.coleta.indexacao),
        "metricas": dataclasses.asdict(execucao.metricas),
        "resultados": [dataclasses.asdict(r) for r in execucao.coleta.resultados],
    }


def _tabela(execucao: Execucao) -> str:
    indexacao = execucao.coleta.indexacao
    parametros = ", ".join(f"{k}={v}" for k, v in sorted(indexacao.parametros.items()))
    linhas = [
        f"# Avaliação de {execucao.quando:%Y-%m-%d %H:%M}",
        "",
        f"- Indexação {indexacao.id}: {indexacao.modelo}, chunking {indexacao.estrategia_chunking}"
        f" ({parametros}), criada em {indexacao.criada_em:%Y-%m-%d}",
        f"- LLM: {execucao.modelo_llm or 'nenhum (modo só de recuperação)'}",
        f"- Conjunto: `{execucao.conjunto}` ({len(execucao.coleta.resultados)} Perguntas,"
        f" sha256 {execucao.hash_conjunto[:12]})",
        "",
        "## Métricas",
        "",
    ]
    linhas += ["| Métrica | Valor |", "| --- | ---: |"]
    for campo, valor in dataclasses.asdict(execucao.metricas).items():
        linhas.append(f"| {ROTULOS[campo]} | {_formatar(campo, valor)} |")
    linhas += [
        "",
        "## Por Pergunta",
        "",
        "| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos"
        " | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |",
    ]
    linhas += [_linha(r) for r in execucao.coleta.resultados]
    return "\n".join(linhas) + "\n"


def _linha(r: ResultadoColetado) -> str:
    primeiros = ", ".join(dict.fromkeys(t.artigo for t in r.trechos[:K_RECALL])) or "—"
    recusa = "—" if r.recusa is None else ("sim" if r.recusa else "não")
    citadas = ", ".join(i for c in r.citacoes for i in c.dispositivos) or "—"
    invalidas = ", ".join(r.citacoes_invalidas) or "—"
    problemas = problemas_da_resposta(r)
    formato = "—" if problemas is None else ", ".join(problemas) or "ok"
    llm = "—" if r.latencia_llm_ms is None else f"{r.latencia_llm_ms:.0f}"
    celulas = [
        r.pergunta.id,
        r.pergunta.tipo.value,
        ", ".join(r.pergunta.artigos) or "—",
        primeiros,
        recusa,
        citadas,
        invalidas,
        formato,
        f"{r.latencia_busca_ms:.0f}",
        llm,
    ]
    return "| " + " | ".join(celulas) + " |"


def _formatar(campo: str, valor: float | int | None) -> str:
    if valor is None:
        return "—"
    if campo.endswith("_ms"):
        return f"{valor:.0f}"
    if isinstance(valor, int):
        return str(valor)
    return f"{valor:.2f}".replace(".", ",")
