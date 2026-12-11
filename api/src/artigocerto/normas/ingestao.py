"""Ingestão: normas.leg.br → respostas brutas em disco → Dispositivos → snapshot."""

import hashlib
import json
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from artigocerto.normas.cliente import ClienteNormasLegBr
from artigocerto.normas.manifesto import EntradaManifesto
from artigocerto.normas.metadados import (
    MetadadosInvalidos,
    ler_metadados,
    tem_compilacao,
    url_do_texto,
)
from artigocerto.normas.modelos import Norma
from artigocerto.normas.parser_estruturado import ler_estruturado
from artigocerto.normas.parser_html import ler_html
from artigocerto.normas.snapshot import escrever_snapshot

ARQUIVO_NORMA = "norma.json"
ARQUIVO_TEXTO = "texto-vigente.html"
ARQUIVO_CONSULTA = "consulta.json"


class RespostaBrutaAusente(Exception):
    """Sem rede, a ingestão precisa das respostas brutas já baixadas."""


@dataclass
class RelatorioIngestao:
    slug: str
    total_dispositivos: int
    avisos: list[str] = field(default_factory=list)


def _conferir_entrada(entrada: EntradaManifesto, dados: dict[str, object]) -> None:
    if dados.get("legislationIdentifier") != entrada.urn:
        raise MetadadosInvalidos(f"{entrada.slug}: a resposta da fonte é de outra URN")
    # `texto: original` só vale para Norma sem compilação: se a fonte passou a ter uma (a Norma
    # foi alterada), usar o original citaria redação revogada.
    if entrada.texto == "original" and tem_compilacao(dados):
        raise MetadadosInvalidos(
            f"{entrada.slug}: marcada `texto: original`, mas a fonte tem compilação vigente; "
            "confira se a Norma foi alterada e tire a marcação do manifesto"
        )


def baixar_respostas_brutas(
    entrada: EntradaManifesto, diretorio_brutos: Path, cliente: ClienteNormasLegBr, hoje: date
) -> None:
    destino = diretorio_brutos / entrada.slug
    destino.mkdir(parents=True, exist_ok=True)
    bruto_norma = cliente.baixar_norma(entrada.urn)
    dados = json.loads(bruto_norma)
    _conferir_entrada(entrada, dados)
    bruto_texto = cliente.baixar(url_do_texto(dados, entrada.texto))
    (destino / ARQUIVO_NORMA).write_bytes(bruto_norma)
    (destino / ARQUIVO_TEXTO).write_bytes(bruto_texto)
    (destino / ARQUIVO_CONSULTA).write_text(
        json.dumps({"consultada_em": hoje.isoformat()}) + "\n", encoding="utf-8"
    )


def ingerir_norma(
    entrada: EntradaManifesto, diretorio_brutos: Path, diretorio_snapshot: Path
) -> RelatorioIngestao:
    origem = diretorio_brutos / entrada.slug
    if not (origem / ARQUIVO_NORMA).exists():
        raise RespostaBrutaAusente(f"{entrada.slug}: rode a ingestão com rede primeiro")
    bruto_norma = (origem / ARQUIVO_NORMA).read_bytes()
    dados = json.loads(bruto_norma)
    _conferir_entrada(entrada, dados)
    metadados = ler_metadados(dados)
    consulta = json.loads((origem / ARQUIVO_CONSULTA).read_text(encoding="utf-8"))
    bruto_texto = (origem / ARQUIVO_TEXTO).read_bytes()
    # Estruturada: a árvore de Dispositivos do JSON, com Situação e versões explícitas. O HTML
    # fica guardado mesmo assim (entra no hash e servirá ao verificador de Divergência).
    resultado = (
        ler_estruturado(dados)
        if metadados.estruturada
        else ler_html(bruto_texto.decode("utf-8-sig"), entrada.articulado)
    )
    # O hash cobre as duas respostas: o texto pode mudar sem que o JSON mude.
    hash_bruto = hashlib.sha256(bruto_norma + bruto_texto).hexdigest()
    norma = Norma(
        urn=metadados.urn,
        slug=entrada.slug,
        tipo=metadados.tipo,
        nome_oficial=metadados.nome_oficial,
        apelido=entrada.apelido,
        assunto=entrada.assunto,
        ementa=metadados.ementa,
        data_assinatura=metadados.data_assinatura,
        estruturada=metadados.estruturada,
        planalto_url=entrada.planalto_url,
        consultada_em=date.fromisoformat(consulta["consultada_em"]),
        hash_resposta_bruta=hash_bruto,
    )
    escrever_snapshot(diretorio_snapshot, entrada.slug, norma, resultado.dispositivos)
    return RelatorioIngestao(entrada.slug, len(resultado.dispositivos), resultado.avisos)
