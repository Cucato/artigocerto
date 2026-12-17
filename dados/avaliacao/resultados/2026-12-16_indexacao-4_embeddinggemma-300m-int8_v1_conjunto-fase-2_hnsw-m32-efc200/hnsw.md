# HNSW contra a busca exata, 2026-12-16 15:20

- Indexação 4: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1 (limite_artigo=800, tamanho_janela=400), 4.737 Trechos de 768 dimensões
- Conjunto: `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas, sha256 c1c540f4d9b1): o vetor de cada Pergunta é uma consulta
- Índice: `hnsw`, `vector_cosine_ops`, m = 32, ef_construction = 200; construído em 1,6 s, só para a medição, numa transação desfeita no fim; 18,5 MB
- recall@20: dos 20 Trechos da busca exata, a fração que a variante também devolveu (empate na fronteira conta como achado)
- Latência: só a consulta de similaridade (`buscar_similares`), medida no cliente, 20 rodadas de 43 Perguntas (860 amostras por linha), com as variantes intercaladas
- Condições: CPUs do cliente: 12, sistema do cliente: Linux-6.6.87.2-microsoft-standard-WSL2-x86_64-with-glibc2.41, PostgreSQL: 17.8 (Debian 17.8-1.pgdg12+1), pgvector: 0.8.1

## Recall e latência por `ef_search`

| Busca | ef_search | recall@20 médio | recall@20 mínimo | Perguntas com todos | p50 (ms) | p95 (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| exata | — | 1,000 (referência) | — | — | 13,3 | 14,8 |
| HNSW (forçado) | 20 | 0,942 | 0,250 | 28 de 43 | 1,9 | 2,3 |
| HNSW (forçado) | 40 | 0,972 | 0,750 | 34 de 43 | 2,1 | 2,6 |
| HNSW (forçado) | 100 | 0,993 | 0,900 | 39 de 43 | 2,7 | 3,7 |
| HNSW (forçado) | 200 | 1,000 | 1,000 | 43 de 43 | 3,6 | 4,7 |
| HNSW (forçado) | 400 | 1,000 | 1,000 | 43 de 43 | 4,8 | 6,0 |
| HNSW (forçado) | 1000 | 1,000 | 1,000 | 43 de 43 | 7,6 | 9,1 |
| planejador (com o índice, nada forçado) | 40 | 1,000 | 1,000 | 43 de 43 | 13,3 | 16,6 |

## recall@20 por Pergunta

Só as Perguntas em que alguma variante perdeu Trecho da busca exata.

| Pergunta | hnsw-20 | hnsw-40 | hnsw-100 | hnsw-200 | hnsw-400 | hnsw-1000 | planejador-40 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| tenis-que-nao-serviu-na-loja | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| transferido-de-cidade-no-aluguel | 0,950 | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| apagar-meus-dados-da-empresa | 0,750 | 0,750 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| site-sem-cnpj-nem-endereco | 0,500 | 0,750 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| divida-do-cartao-do-pai-falecido | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| pontos-na-carteira | 0,250 | 0,850 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| viagem-sozinho-aos-14 | 0,900 | 0,900 | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 |
| taxa-extra-para-aluno-autista | 0,900 | 0,900 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| espera-para-cancelar-a-internet | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| retencao-antes-de-cancelar | 0,950 | 0,950 | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 |
| streaming-mais-lento | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| bolo-de-cenoura | 0,700 | 0,850 | 0,900 | 1,000 | 1,000 | 1,000 | 1,000 |
| aliquota-do-ipva-em-sp | 0,900 | 0,900 | 0,900 | 1,000 | 1,000 | 1,000 | 1,000 |
| mato-da-calcada | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| maconha-para-uso-proprio | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |

## Plano da consulta

EXPLAIN ANALYZE da consulta da API com a primeira Pergunta e `hnsw.ef_search = 40`.

exata:

```text
Limit  (cost=3436.00..3436.05 rows=20 width=16) (actual time=12.623..12.627 rows=20 loops=1)
  ->  Sort  (cost=3436.00..3447.84 rows=4737 width=16) (actual time=12.622..12.624 rows=20 loops=1)
        Sort Key: (((embedding)::vector(768) <=> '[vetor da Pergunta]'::vector))
        Sort Method: top-N heapsort  Memory: 26kB
        ->  Bitmap Heap Scan on trecho  (cost=57.00..3309.95 rows=4737 width=16) (actual time=0.130..12.317 rows=4737 loops=1)
              Recheck Cond: (indexacao_id = 4)
              Heap Blocks: exact=455
              ->  Bitmap Index Scan on trecho_por_indexacao  (cost=0.00..55.81 rows=4737 width=0) (actual time=0.084..0.085 rows=4737 loops=1)
                    Index Cond: (indexacao_id = 4)
Planning Time: 0.099 ms
Execution Time: 12.644 ms
```

HNSW (forçado):

```text
Limit  (cost=1601.55..1680.22 rows=20 width=16) (actual time=0.418..0.480 rows=20 loops=1)
  ->  Index Scan using trecho_hnsw_indexacao_4 on trecho  (cost=1601.55..20234.58 rows=4737 width=16) (actual time=0.417..0.478 rows=20 loops=1)
        Order By: ((embedding)::vector(768) <=> '[vetor da Pergunta]'::vector)
Planning Time: 0.089 ms
Execution Time: 0.493 ms
```

planejador (com o índice, nada forçado):

```text
Limit  (cost=822.78..822.83 rows=20 width=16) (actual time=12.968..12.971 rows=20 loops=1)
  ->  Sort  (cost=822.78..834.62 rows=4737 width=16) (actual time=12.967..12.968 rows=20 loops=1)
        Sort Key: (((embedding)::vector(768) <=> '[vetor da Pergunta]'::vector))
        Sort Method: top-N heapsort  Memory: 26kB
        ->  Index Scan using trecho_por_indexacao on trecho  (cost=0.29..696.73 rows=4737 width=16) (actual time=0.038..12.653 rows=4737 loops=1)
              Index Cond: (indexacao_id = 4)
Planning Time: 0.092 ms
Execution Time: 12.987 ms
```
