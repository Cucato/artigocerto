"""Consultas da avaliação: a Indexação que está sendo medida e a conferência dos ids esperados."""

import re
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from pathlib import PurePosixPath
from typing import Any

from psycopg import AsyncConnection

from artigocerto.busca.consultas import IndexacaoAtiva


@dataclass(frozen=True)
class DescricaoDaIndexacao:
    """O que identifica uma Indexação nos resultados, além do id local do banco."""

    id: int
    modelo: str
    hash_modelo: str
    dimensao: int
    estrategia_chunking: str
    parametros: dict[str, Any]
    criada_em: datetime
    arquivo_modelo: str | None = None
    """O arquivo ONNX (`onnx/model_quantized.onnx`); None nos resultados de antes da #68."""

    @property
    def ativa(self) -> IndexacaoAtiva:
        return IndexacaoAtiva(self.id, self.dimensao)

    @property
    def apelido_do_modelo(self) -> str:
        """Nome curto do modelo para o nome do diretório e o `comparar`: `embeddinggemma-300m-int8`.

        O repositório sem a organização e sem o "-ONNX" (todo modelo é ONNX, ADR 0005), mais a
        variante do arquivo: `model_quantized` vira `int8`; `gather`, o grafo derivado da #50,
        dá os mesmos vetores e não entra. Ver docs/conceitos/avaliacao.md, seção 11.1.
        """
        repositorio = self.modelo.split("@")[0].rsplit("/", 1)[-1]
        nome = re.sub(r"[-_]onnx$", "", repositorio, flags=re.IGNORECASE)
        partes = []
        if self.arquivo_modelo:
            stem = PurePosixPath(self.arquivo_modelo).stem
            partes = [p for p in stem.split("_") if p not in {"model", "gather"}]
        return para_nome([nome, *(_VARIANTES.get(p, p) for p in partes)])


_VARIANTES = {"quantized": "int8"}
"""Convenção dos exports ONNX do Hugging Face: `model_quantized.onnx` é a quantização int8."""


def para_nome(partes: Iterable[str]) -> str:
    """Minúsculas, números e hífens: o que pode ir num nome de diretório."""
    return re.sub(r"[^a-z0-9]+", "-", "-".join(partes).lower()).strip("-")


_DESCRICAO = (
    "SELECT id, modelo, hash_modelo, dimensao, estrategia_chunking, parametros, criada_em,"
    " arquivo_modelo FROM indexacao"
)


async def descrever_indexacao_ativa(conexao: AsyncConnection) -> DescricaoDaIndexacao | None:
    cursor = await conexao.execute(f"{_DESCRICAO} WHERE ativa")
    linha = await cursor.fetchone()
    return DescricaoDaIndexacao(*linha) if linha else None


async def descrever_indexacao(
    conexao: AsyncConnection, indexacao_id: int
) -> DescricaoDaIndexacao | None:
    """Qualquer Indexação, ativa ou não: para completar um resultado antigo."""
    cursor = await conexao.execute(f"{_DESCRICAO} WHERE id = %s", (indexacao_id,))
    linha = await cursor.fetchone()
    return DescricaoDaIndexacao(*linha) if linha else None


async def prompts_da_indexacao(conexao: AsyncConnection, indexacao_id: int) -> tuple[str, str]:
    """Os prompts de Pergunta e de Trecho que a Indexação registrou (ADR 0005)."""
    cursor = await conexao.execute(
        "SELECT prompt_pergunta, prompt_trecho FROM indexacao WHERE id = %s", (indexacao_id,)
    )
    linha = await cursor.fetchone()
    if linha is None:
        raise LookupError(f"a Indexação {indexacao_id} não existe")
    return linha[0], linha[1]


async def textos_de_dispositivos(conexao: AsyncConnection, ids: Iterable[str]) -> dict[str, str]:
    """O Texto vigente de cada Dispositivo, com o rótulo na frente, como no prompt.

    O caput vem sem rótulo ("caput" não diz nada a quem lê); os outros, com ("§ 2º A caução...").
    Ids que não existem ficam de fora: quem chama confere antes, com `ids_fora_do_acervo`.
    """
    cursor = await conexao.execute(
        "SELECT n.slug || ':' || d.id_local, d.tipo, d.rotulo, d.texto_vigente"
        " FROM dispositivo d JOIN norma n ON n.id = d.norma_id"
        " WHERE n.slug || ':' || d.id_local = ANY(%s)",
        (sorted(set(ids)),),
    )
    return {
        id_citavel: texto if tipo == "caput" else f"{rotulo} {texto}"
        for id_citavel, tipo, rotulo, texto in await cursor.fetchall()
    }


async def ids_fora_do_acervo(conexao: AsyncConnection, ids: Iterable[str]) -> set[str]:
    """Os ids citáveis ("cdc:art49_cpt") que não são Dispositivos vigentes do Acervo."""
    procurados = set(ids)
    cursor = await conexao.execute(
        "SELECT n.slug || ':' || d.id_local FROM dispositivo d JOIN norma n ON n.id = d.norma_id"
        " WHERE d.situacao = 'vigente' AND n.slug || ':' || d.id_local = ANY(%s)",
        (list(procurados),),
    )
    return procurados - {linha[0] for linha in await cursor.fetchall()}
