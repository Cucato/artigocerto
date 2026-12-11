"""Monta o Acervo no banco a partir do snapshot e das Correções de fonte, sem rede.

A carga faz upsert por (Norma, id_local): o id de banco de um Dispositivo que continua existindo
não muda, então os Trechos das Indexações sobrevivem a uma recarga (ADR 0004). Só os Dispositivos
que sumiram do snapshot são apagados, levando junto os Trechos que os cobriam.

As Correções de fonte (ADR 0003) entram por cima do snapshot, antes do upsert: o banco tem o texto
corrigido, e o snapshot continua sendo o texto da fonte.
"""

from dataclasses import dataclass
from pathlib import Path

import psycopg
from psycopg.types.json import Jsonb

from artigocerto.normas.correcoes import (
    Correcao,
    CorrecaoInvalida,
    NormaCorrigida,
    aplicar_correcoes,
)
from artigocerto.normas.modelos import Norma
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

_UPSERT_CORRECAO = """
INSERT INTO correcao (id, norma_id, nota, causa, referencia, conferida_em)
VALUES (%(id)s, %(norma_id)s, %(nota)s, %(causa)s, %(referencia)s, %(conferida_em)s)
ON CONFLICT (id) DO UPDATE SET
    norma_id = EXCLUDED.norma_id,
    nota = EXCLUDED.nota,
    causa = EXCLUDED.causa,
    referencia = EXCLUDED.referencia,
    conferida_em = EXCLUDED.conferida_em
"""

_UPSERT_DISPOSITIVO = """
INSERT INTO dispositivo (norma_id, id_local, id_original, tipo, rotulo, pai, artigo, ordem,
                         texto_vigente, situacao, notas_alteracao, correcao_ref, contexto)
VALUES (%(norma_id)s, %(id_local)s, %(id_original)s, %(tipo)s, %(rotulo)s, %(pai)s,
        %(artigo)s, %(ordem)s, %(texto_vigente)s, %(situacao)s, %(notas_alteracao)s,
        %(correcao_ref)s, %(contexto)s)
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
    correcao_ref = EXCLUDED.correcao_ref,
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
    correcoes: int
    """Correções de fonte aplicadas."""
    avisos: list[str]


def carregar_norma(
    conexao: psycopg.Connection, norma: Norma, corrigida: NormaCorrigida
) -> RelatorioCarga:
    dispositivos = corrigida.dispositivos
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
            cursor.executemany(
                _UPSERT_CORRECAO,
                [
                    {
                        "id": c.id,
                        "norma_id": norma_id,
                        "nota": c.nota,
                        "causa": c.causa,
                        "referencia": c.referencia,
                        "conferida_em": c.conferida_em,
                    }
                    for c in corrigida.aplicadas
                ],
            )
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
                        "correcao_ref": corrigida.referencias.get(d.id_local),
                    }
                    for d in dispositivos
                ],
            )
        atuais = [d.id_local for d in dispositivos]
        removidos = conexao.execute(
            "DELETE FROM dispositivo WHERE norma_id = %s AND NOT (id_local = ANY(%s))",
            (norma_id, atuais),
        ).rowcount
        conexao.execute(
            "DELETE FROM correcao WHERE norma_id = %s AND NOT (id = ANY(%s))",
            (norma_id, [c.id for c in corrigida.aplicadas]),
        )
        # Um Dispositivo novo (incluído pela fonte ou por uma Correção) também pede `indexar`.
        novos = sum(1 for d in dispositivos if anteriores and d.id_local not in anteriores)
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
        and (alterados > 0 or removidos > 0 or novos > 0),
        correcoes=len(corrigida.aplicadas),
        avisos=corrigida.avisos,
    )


def carregar_acervo(
    conexao: psycopg.Connection, diretorio_snapshot: Path, correcoes: list[Correcao]
) -> list[RelatorioCarga]:
    acervo = ler_snapshot(diretorio_snapshot)
    slugs = {norma.slug for norma, _ in acervo}
    if fora := sorted({c.id for c in correcoes if c.norma not in slugs}):
        raise CorrecaoInvalida(f"Correção para Norma fora do snapshot: {', '.join(fora)}")
    # Todas as Correções antes de gravar: uma Correção inválida não deixa o Acervo pela metade.
    corrigidas = [
        (norma, aplicar_correcoes(dispositivos, [c for c in correcoes if c.norma == norma.slug]))
        for norma, dispositivos in acervo
    ]
    return [carregar_norma(conexao, norma, corrigida) for norma, corrigida in corrigidas]
