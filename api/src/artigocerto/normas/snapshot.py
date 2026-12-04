"""Snapshot versionado do Acervo: um JSON com a Norma e um JSONL com um Dispositivo por linha.

O banco é montado a partir dele, sem rede, e os diffs mostram exatamente o que mudou na lei.
"""

import json
from dataclasses import asdict
from datetime import date
from pathlib import Path

from artigocerto.normas.modelos import Dispositivo, Norma, Situacao, TipoDispositivo


def escrever_snapshot(
    diretorio: Path, slug: str, norma: Norma, dispositivos: list[Dispositivo]
) -> None:
    diretorio.mkdir(parents=True, exist_ok=True)
    (diretorio / f"{slug}.norma.json").write_text(
        json.dumps(asdict(norma), ensure_ascii=False, indent=2, default=str) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    linhas = (json.dumps(asdict(d), ensure_ascii=False) for d in dispositivos)
    (diretorio / f"{slug}.dispositivos.jsonl").write_text(
        "".join(f"{linha}\n" for linha in linhas), encoding="utf-8", newline="\n"
    )


def ler_snapshot(diretorio: Path) -> list[tuple[Norma, list[Dispositivo]]]:
    acervo = []
    for arquivo_norma in sorted(diretorio.glob("*.norma.json")):
        slug = arquivo_norma.name.removesuffix(".norma.json")
        dados_norma = json.loads(arquivo_norma.read_text(encoding="utf-8"))
        dados_norma["data_assinatura"] = date.fromisoformat(dados_norma["data_assinatura"])
        dados_norma["consultada_em"] = date.fromisoformat(dados_norma["consultada_em"])
        dispositivos = []
        for linha in (diretorio / f"{slug}.dispositivos.jsonl").read_text("utf-8").splitlines():
            dados = json.loads(linha)
            dados["tipo"] = TipoDispositivo(dados["tipo"])
            dados["situacao"] = Situacao(dados["situacao"])
            dispositivos.append(Dispositivo(**dados))
        acervo.append((Norma(**dados_norma), dispositivos))
    return acervo
