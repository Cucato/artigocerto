"""Monta o Acervo no banco a partir do snapshot, sem rede.

A carga faz upsert por (Norma, id_local): o id de banco de um Dispositivo que continua existindo
não muda, então os Trechos das Indexações sobrevivem a uma recarga (ADR 0004). Só os Dispositivos
que sumiram do snapshot são apagados, levando junto os Trechos que os cobriam.
"""

from dataclasses import dataclass
from pathlib import Path

import psycopg
from psycopg.types.json import Jsonb

from artigocerto.normas.modelos import Dispositivo, Norma
from artigocerto.normas.snapshot import ler_snapshot

_UPSERT_NORMA = """
INSERT INTO norma (urn, slug, tipo, nome_oficial, apelido, assunto, ementa, data_assinatura,
                   estruturada, planalto_url, consultada_em, hash_resposta_bruta)
VALUES (%(urn)s, %(slug)s, %(tipo)s, %(nome_oficial)s, %(apelido)s, %(assunto)s, %(ementa)s,
        %(data_assinatura)s, %(estruturada)s, %(planalto_url)s, %(consultada_em)s,
        %(hash_resposta_bruta)s)
ON CONFLICT (urn) DO UPDATE SET
    slug = EXCLUDED.slug,
    tipo = EXCLUDED.tipo,
    nome_oficial = EXCLUDED.nome_oficial,
    apelido = EXCLUDED.apelido,
    assunto = EXCLUDED.assunto,
    ementa = EXCLUDED.ementa,
    data_assinatura = EXCLUDED.data_assinatura,
    estruturada = EXCLUDED.estruturada,
    planalto_url = EXCLUDED.planalto_url,
    consultada_em = EXCLUDED.consultada_em,
    hash_resposta_bruta = EXCLUDED.hash_resposta_bruta
RETURNING id
"""

_UPSERT_DISPOSITIVO = """
INSERT INTO dispositivo (norma_id, id_local, id_original, tipo, rotulo, pai, artigo, ordem,
                         texto_vigente, situacao, notas_alteracao, contexto)
VALUES (%(norma_id)s, %(id_local)s, %(id_original)s, %(tipo)s, %(rotulo)s, %(pai)s,
        %(artigo)s, %(ordem)s, %(texto_vigente)s, %(situacao)s, %(notas_alteracao)s,
        %(contexto)s)
ON CONFLICT (norma_id, id_local) DO UPDATE SET
    id_original = EXCLUDED.id_original,
    tipo = EXCLUDED.tipo,
    rotulo = EXCLUDED.rotulo,
    pai = EXCLUDED.pai,
    artigo = EXCLUDED.artigo,
    ordem = EXCLUDED.ordem,
    texto_vigente = EXCLUDED.texto_vigente,
    situacao = EXCLUDED.situacao,
    notas_alteracao = EXCLUDED.notas_alteracao,
    contexto = EXCLUDED.contexto
"""


@dataclass(frozen=True)
class RelatorioCarga:
    apelido: str
    dispositivos: int
    alterados: int
    """Dispositivos que já existiam e mudaram de texto ou de Situação."""
    removidos: int
    indexacoes_desatualizadas: bool
    """Há Trechos desta Norma numa Indexação e algo mudou: rode `indexar` de novo."""


def carregar_norma(
    conexao: psycopg.Connection, norma: Norma, dispositivos: list[Dispositivo]
) -> RelatorioCarga:
    with conexao.transaction():
        linha = conexao.execute(_UPSERT_NORMA, vars(norma)).fetchone()
        assert linha is not None
        norma_id = linha[0]
        anteriores = {
            id_local: (texto, situacao)
            for id_local, texto, situacao in conexao.execute(
                "SELECT id_local, texto_vigente, situacao FROM dispositivo WHERE norma_id = %s",
                (norma_id,),
            ).fetchall()
        }
        with conexao.cursor() as cursor:
            # A ordem do snapshot põe cada pai antes dos filhos, o que satisfaz as FKs.
            cursor.executemany(
                _UPSERT_DISPOSITIVO,
                [
                    {
                        **vars(d),
                        "norma_id": norma_id,
                        "tipo": d.tipo.value,
                        "situacao": d.situacao.value,
                        "notas_alteracao": Jsonb(d.notas_alteracao),
                    }
                    for d in dispositivos
                ],
            )
        atuais = [d.id_local for d in dispositivos]
        removidos = conexao.execute(
            "DELETE FROM dispositivo WHERE norma_id = %s AND NOT (id_local = ANY(%s))",
            (norma_id, atuais),
        ).rowcount
        alterados = sum(
            1
            for d in dispositivos
            if d.id_local in anteriores
            and anteriores[d.id_local] != (d.texto_vigente, d.situacao.value)
        )
        com_trechos = conexao.execute(
            "SELECT EXISTS (SELECT 1 FROM trecho t JOIN dispositivo a ON a.id = t.artigo_id"
            " WHERE a.norma_id = %s)",
            (norma_id,),
        ).fetchone()
    return RelatorioCarga(
        apelido=norma.apelido,
        dispositivos=len(dispositivos),
        alterados=alterados,
        removidos=removidos,
        indexacoes_desatualizadas=bool(com_trechos and com_trechos[0])
        and (alterados > 0 or removidos > 0),
    )


def carregar_acervo(conexao: psycopg.Connection, diretorio_snapshot: Path) -> list[RelatorioCarga]:
    return [
        carregar_norma(conexao, norma, dispositivos)
        for norma, dispositivos in ler_snapshot(diretorio_snapshot)
    ]
