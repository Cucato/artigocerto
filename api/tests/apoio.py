"""Apoio compartilhado pelos testes: Acervo de fixtures com recortes reais do normas.leg.br."""

import hashlib
import json
import re
import shutil
from pathlib import Path
from typing import Any

import numpy as np
import psycopg
from typer.testing import CliRunner

from artigocerto.__main__ import app
from artigocerto.busca.chunking import ArtigoParaChunking, TrechoNovo
from artigocerto.busca.embedding import IdentidadeDoModelo, Vetores
from artigocerto.busca.indexacao import indexar
from artigocerto.normas.carga import RelatorioCarga, carregar_acervo
from artigocerto.normas.correcoes import ler_correcoes

FIXTURES = Path(__file__).parent / "fixtures" / "brutos"

MANIFESTO = """
normas:
  - slug: cdc
    urn: urn:lex:br:federal:lei:1990-09-11;8078
    apelido: CDC
    assunto: consumo
    fase: 1
    planalto_url: https://www.planalto.gov.br/ccivil_03/leis/l8078.htm
  - slug: clt
    urn: urn:lex:br:federal:decreto.lei:1943-05-01;5452
    apelido: CLT
    assunto: trabalho-e-previdencia
    fase: 2
    planalto_url: https://www.planalto.gov.br/ccivil_03/decreto-lei/del5452.htm
  - slug: comercio-eletronico
    urn: urn:lex:br:federal:decreto:2013-03-15;7962
    apelido: Decreto do Comércio Eletrônico
    assunto: consumo
    fase: 1
    planalto_url: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/decreto/d7962.htm
    texto: original
    observacao: Nunca alterado (conferido no Planalto).
  - slug: inquilinato
    urn: urn:lex:br:federal:lei:1991-10-18;8245
    apelido: Lei do Inquilinato
    assunto: moradia-e-familia
    fase: 1
    planalto_url: https://www.planalto.gov.br/ccivil_03/leis/l8245.htm
  - slug: lgpd
    urn: urn:lex:br:federal:lei:2018-08-14;13709
    apelido: LGPD
    assunto: internet-e-dados
    fase: 1
    planalto_url: https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm
  - slug: codigo-civil
    urn: urn:lex:br:federal:lei:2002-01-10;10406
    apelido: Código Civil
    assunto: moradia-e-familia
    fase: 2
    planalto_url: https://www.planalto.gov.br/ccivil_03/leis/2002/l10406compilada.htm
    observacao: Recorte com os arts. 20, 44, 50, 229, 981, 1.584 e 1.694.
  - slug: sac
    urn: urn:lex:br:federal:decreto:2026-10-09;13135
    apelido: Decreto do SAC
    assunto: consumo
    fase: 2
    planalto_url: https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2026/decreto/d13135.htm
    texto: original
    observacao: Recorte até o art. 3º; o `encoding` da fonte vem como objeto.
  - slug: maria-da-penha
    urn: urn:lex:br:federal:lei:2006-08-07;11340
    apelido: Lei Maria da Penha
    assunto: direitos-de-grupos
    fase: 2
    planalto_url: https://www.planalto.gov.br/ccivil_03/_ato2004-2006/2006/lei/l11340.htm
    observacao: Recorte com os arts. 1º a 7º, para os canais de ajuda (#64).
  - slug: bem-de-familia
    urn: urn:lex:br:federal:lei:1990-03-29;8009
    apelido: Lei do Bem de Família
    assunto: moradia-e-familia
    fase: 2
    planalto_url: https://www.planalto.gov.br/ccivil_03/leis/l8009.htm
"""

# As Correções reais do art. 44 do Código Civil, que está no recorte (dados/correcoes.yaml).
CORRECOES = """
correcoes:
  - norma: codigo-civil
    dispositivo: art44_cpt_inc4
    texto: as organizações religiosas;
    causa: Lei nº 10.825, de 22 de dezembro de 2003
    nota: "Vigente: a Lei nº 14.382 de 27/06/2022 revogou o inciso VI, e não este"
    referencia: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2022/lei/l14382.htm
    conferida_em: 2026-12-11
  - norma: codigo-civil
    dispositivo: art44_cpt_inc7
    incluir_depois_de: art44_cpt_inc6
    tipo: inciso
    rotulo: VII –
    texto: os empreendimentos de economia solidária.
    causa: Lei nº 15.068, de 23 de dezembro de 2024
    nota: Incluído pela Lei nº 15.068 de 23/12/2024
    referencia: https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2024/lei/l15068.htm
    conferida_em: 2026-12-11
  - norma: codigo-civil
    dispositivo: art44_par2
    texto: >-
      As disposições concernentes às associações aplicam-se subsidiariamente aos
      empreendimentos de economia solidária e às sociedades que são objeto do Livro II da Parte
      Especial deste Código.
    causa: Lei nº 15.068, de 23 de dezembro de 2024
    nota: Redação dada pela Lei nº 15.068 de 23/12/2024
    referencia: https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2024/lei/l15068.htm
    conferida_em: 2026-12-11
"""


def preparar_dados(destino: Path) -> Path:
    (destino / "normas.yaml").write_text(MANIFESTO, encoding="utf-8")
    (destino / "correcoes.yaml").write_text(CORRECOES, encoding="utf-8")
    shutil.copytree(FIXTURES, destino / "brutos")
    return destino


def carregar(conexao: psycopg.Connection, dados: Path) -> list[RelatorioCarga]:
    """O que o `carregar` faz: o snapshot com as Correções de fonte do diretório de dados."""
    return carregar_acervo(conexao, dados / "snapshot", ler_correcoes(dados / "correcoes.yaml"))


def ler(dados: Path, slug: str) -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    norma = json.loads((dados / "snapshot" / f"{slug}.norma.json").read_text("utf-8"))
    linhas = (dados / "snapshot" / f"{slug}.dispositivos.jsonl").read_text("utf-8").splitlines()
    dispositivos = {d["id_local"]: d for d in map(json.loads, linhas)}
    return norma, dispositivos


def ingerir_sem_rede(dados: Path) -> str:
    resultado = CliRunner().invoke(app, ["ingerir", "--sem-rede", "--dados", str(dados)])
    assert resultado.exit_code == 0, resultado.output
    return resultado.output


def um_trecho_por_artigo(
    artigo: ArtigoParaChunking, contar_tokens: object, limite: int, janela: int
) -> list[TrechoNovo]:
    """Chunking falso para testar a fiação enquanto o v1 (issue #5) não existe."""
    texto = " ".join(d.texto_vigente for d in artigo.dispositivos)
    return [
        TrechoNovo(
            texto=f"{artigo.artigo.rotulo} {texto}",
            dispositivos=tuple(d.id_local for d in artigo.dispositivos),
        )
    ]


def ativar(url_banco: str, indexacao_id: int) -> None:
    """Ativa uma Indexação e zera os contadores dos limites.

    Outros módulos de teste ativam as próprias Indexações no mesmo banco. Em duas instruções,
    como o `indexar`: o índice único de "ativa" é conferido linha a linha.
    """
    with psycopg.connect(url_banco, autocommit=True) as conexao:
        conexao.execute("UPDATE indexacao SET ativa = false WHERE ativa")
        conexao.execute("UPDATE indexacao SET ativa = true WHERE id = %s", (indexacao_id,))
        conexao.execute("DELETE FROM contador")


def ativar_indexacao_vazia(url_banco: str) -> None:
    """Indexação ativa do VetorizadorFalso sem Trechos: toda Pergunta vira Recusa sem LLM.

    Para testar o que vem antes da busca (limites, Turnstile, validação) sem depender de qual
    Indexação outro teste deixou ativa.
    """
    with psycopg.connect(url_banco, autocommit=True) as conexao:
        indexar(conexao, VetorizadorFalso(), lambda *_: [])


class VetorizadorFalso:
    """Vetores determinísticos de 4 dimensões, sem modelo: para testar a fiação."""

    identidade = IdentidadeDoModelo(
        modelo="falso",
        runtime="nenhum",
        arquivo="nenhum",
        hash="0" * 64,
        prompt_pergunta="pergunta: ",
        prompt_trecho="trecho: ",
        dimensao=4,
    )

    def contar_tokens(self, texto: str) -> int:
        return len(texto.split())

    def posicoes_dos_tokens(self, texto: str) -> list[tuple[int, int]]:
        """Uma palavra por token, como o `contar_tokens`."""
        return [m.span() for m in re.finditer(r"\S+", texto)]

    def vetorizar_perguntas(self, perguntas: list[str]) -> Vetores:
        return self._vetores(["pergunta: " + p for p in perguntas])

    def vetorizar_trechos(self, trechos: list[str]) -> Vetores:
        return self._vetores(["trecho: " + t for t in trechos])

    @staticmethod
    def _vetores(textos: list[str]) -> Vetores:
        brutos = np.array(
            [list(hashlib.sha256(t.encode()).digest()[:4]) for t in textos], dtype=np.float32
        ).reshape(len(textos), 4)
        return (brutos + 1) / np.linalg.norm(brutos + 1, axis=1, keepdims=True)
