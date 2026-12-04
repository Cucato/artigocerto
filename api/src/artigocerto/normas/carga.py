"""Monta o Acervo no banco a partir do snapshot, sem rede."""

from pathlib import Path

import psycopg
from psycopg.types.json import Jsonb

from artigocerto.normas.modelos import Dispositivo, Norma
from artigocerto.normas.snapshot import ler_snapshot

_UPSERT_NORMA = """
INSERT INTO norma (urn, slug, tipo, nome_oficial, apelido, ementa, data_assinatura, estruturada,
                   planalto_url, consultada_em, hash_resposta_bruta)
VALUES (%(urn)s, %(slug)s, %(tipo)s, %(nome_oficial)s, %(apelido)s, %(ementa)s,
        %(data_assinatura)s, %(estruturada)s, %(planalto_url)s, %(consultada_em)s,
        %(hash_resposta_bruta)s)
ON CONFLICT (urn) DO UPDATE SET
    slug = EXCLUDED.slug,
    tipo = EXCLUDED.tipo,
    nome_oficial = EXCLUDED.nome_oficial,
    apelido = EXCLUDED.apelido,
    ementa = EXCLUDED.ementa,
    data_assinatura = EXCLUDED.data_assinatura,
    estruturada = EXCLUDED.estruturada,
    planalto_url = EXCLUDED.planalto_url,
    consultada_em = EXCLUDED.consultada_em,
    hash_resposta_bruta = EXCLUDED.hash_resposta_bruta
RETURNING id
"""

_INSERE_DISPOSITIVO = """
INSERT INTO dispositivo (norma_id, id_local, id_original, tipo, rotulo, pai, artigo, ordem,
                         texto_vigente, situacao, notas_alteracao, contexto)
VALUES (%(norma_id)s, %(id_local)s, %(id_original)s, %(tipo)s, %(rotulo)s, %(pai)s,
        %(artigo)s, %(ordem)s, %(texto_vigente)s, %(situacao)s, %(notas_alteracao)s,
        %(contexto)s)
"""


def carregar_norma(
    conexao: psycopg.Connection, norma: Norma, dispositivos: list[Dispositivo]
) -> None:
    with conexao.transaction():
        linha = conexao.execute(_UPSERT_NORMA, vars(norma)).fetchone()
        assert linha is not None
        norma_id = linha[0]
        conexao.execute("DELETE FROM dispositivo WHERE norma_id = %s", (norma_id,))
        with conexao.cursor() as cursor:
            # A ordem do snapshot põe cada pai antes dos filhos, o que satisfaz as FKs.
            cursor.executemany(
                _INSERE_DISPOSITIVO,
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


def carregar_acervo(conexao: psycopg.Connection, diretorio_snapshot: Path) -> list[str]:
    carregadas = []
    for norma, dispositivos in ler_snapshot(diretorio_snapshot):
        carregar_norma(conexao, norma, dispositivos)
        carregadas.append(norma.apelido)
    return carregadas
