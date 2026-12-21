# HNSW contra a busca exata, 2026-12-21 19:29

- Indexação 14: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1 (limite_artigo=800, tamanho_janela=400), 4.739 Trechos de 768 dimensões
- Conjunto: `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas, sha256 c1c540f4d9b1): o vetor de cada Pergunta é uma consulta
- Índice: `hnsw`, `vector_cosine_ops`, m = 16, ef_construction = 200; construído em 1,4 s, só para a medição, numa transação desfeita no fim; 18,5 MB
- recall@20: dos 20 Trechos da busca exata, a fração que a variante também devolveu (empate na fronteira conta como achado)
- Latência: só a consulta de similaridade (`buscar_similares`), medida no cliente, 20 rodadas de 43 Perguntas (860 amostras por linha), com as variantes intercaladas
- Condições: CPUs do cliente: 12, sistema do cliente: Linux-6.6.87.2-microsoft-standard-WSL2-x86_64-with-glibc2.41, PostgreSQL: 17.8 (Debian 17.8-1.pgdg12+1), pgvector: 0.8.1

## Recall e latência por `ef_search`

| Busca | ef_search | recall@20 médio | recall@20 mínimo | Perguntas com todos | p50 (ms) | p95 (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| exata | — | 1,000 (referência) | — | — | 14,2 | 24,1 |
| HNSW (forçado) | 20 | 0,892 | 0,050 | 15 de 43 | 2,0 | 3,0 |
| HNSW (forçado) | 40 | 0,927 | 0,100 | 23 de 43 | 2,1 | 3,3 |
| HNSW (forçado) | 100 | 0,987 | 0,800 | 37 de 43 | 2,5 | 3,6 |
| HNSW (forçado) | 200 | 0,997 | 0,950 | 40 de 43 | 3,2 | 4,3 |
| HNSW (forçado) | 400 | 1,000 | 1,000 | 43 de 43 | 4,2 | 6,0 |
| HNSW (forçado) | 1000 | 1,000 | 1,000 | 43 de 43 | 6,5 | 9,4 |
| planejador (com o índice, nada forçado) | 40 | 1,000 | 1,000 | 43 de 43 | 14,1 | 20,1 |

## recall@20 por Pergunta

Só as Perguntas em que alguma variante perdeu Trecho da busca exata.

| Pergunta | hnsw-20 | hnsw-40 | hnsw-100 | hnsw-200 | hnsw-400 | hnsw-1000 | planejador-40 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| tenis-que-nao-serviu-na-loja | 0,900 | 0,900 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| transferido-de-cidade-no-aluguel | 0,900 | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| senhorio-vai-vender-o-ape | 0,950 | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| cpf-na-farmacia-para-propaganda | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| apagar-meus-dados-da-empresa | 0,750 | 0,750 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| site-sem-cnpj-nem-endereco | 0,600 | 0,700 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| divida-do-cartao-do-pai-falecido | 0,900 | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| pontos-na-carteira | 0,050 | 0,650 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| bico-noturno-aos-15 | 0,950 | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| viagem-sozinho-aos-14 | 0,900 | 0,900 | 0,900 | 1,000 | 1,000 | 1,000 | 1,000 |
| taxa-extra-para-aluno-autista | 0,850 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| retirar-a-queixa-do-soco | 0,950 | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| carencia-do-auxilio-doenca | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| fgts-na-justa-causa | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| espera-para-cancelar-a-internet | 0,900 | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| retencao-antes-de-cancelar | 0,750 | 0,750 | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 |
| advogado-no-pequenas-causas | 0,900 | 0,900 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| foto-intima-sem-ordem-de-juiz | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| streaming-mais-lento | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| casa-unica-e-divida-no-banco | 0,900 | 0,900 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| fiador-do-primo | 0,850 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| bolo-de-cenoura | 0,100 | 0,100 | 0,800 | 0,950 | 1,000 | 1,000 | 1,000 |
| iphone-ou-samsung | 0,900 | 0,900 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| aliquota-do-ipva-em-sp | 0,900 | 0,900 | 0,900 | 1,000 | 1,000 | 1,000 | 1,000 |
| mato-da-calcada | 0,950 | 0,950 | 0,950 | 0,950 | 1,000 | 1,000 | 1,000 |
| maconha-para-uso-proprio | 0,900 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| furto-de-celular | 0,900 | 0,900 | 0,950 | 0,950 | 1,000 | 1,000 | 1,000 |
| advogado-e-o-chuveiro | 0,950 | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |

## Plano da consulta

EXPLAIN ANALYZE da consulta da API com a primeira Pergunta e `hnsw.ef_search = 40`.

exata:

```text
Limit  (cost=5484.16..5484.21 rows=20 width=16) (actual time=12.081..12.084 rows=20 loops=1)
  ->  Sort  (cost=5484.16..5496.05 rows=4754 width=16) (actual time=12.079..12.081 rows=20 loops=1)
        Sort Key: (((embedding)::vector(768) <=> '[vetor da Pergunta]'::vector))
        Sort Method: top-N heapsort  Memory: 26kB
        ->  Bitmap Heap Scan on trecho  (cost=57.13..5357.66 rows=4754 width=16) (actual time=0.180..11.791 rows=4739 loops=1)
              Recheck Cond: (indexacao_id = 14)
              Heap Blocks: exact=742
              ->  Bitmap Index Scan on trecho_por_indexacao  (cost=0.00..55.95 rows=4754 width=0) (actual time=0.094..0.095 rows=4739 loops=1)
                    Index Cond: (indexacao_id = 14)
Planning Time: 0.083 ms
Execution Time: 12.103 ms
```

HNSW (forçado):

```text
Limit  (cost=1017.09..1107.75 rows=20 width=16) (actual time=0.540..0.620 rows=20 loops=1)
  ->  Index Scan using trecho_hnsw_indexacao_14 on trecho  (cost=1017.09..22566.85 rows=4754 width=16) (actual time=0.540..0.617 rows=20 loops=1)
        Order By: ((embedding)::vector(768) <=> '[vetor da Pergunta]'::vector)
Planning Time: 0.093 ms
Execution Time: 0.633 ms
```

planejador (com o índice, nada forçado):

```text
Limit  (cost=917.24..917.29 rows=20 width=16) (actual time=11.711..11.715 rows=20 loops=1)
  ->  Sort  (cost=917.24..929.12 rows=4754 width=16) (actual time=11.711..11.712 rows=20 loops=1)
        Sort Key: (((embedding)::vector(768) <=> '[vetor da Pergunta]'::vector))
        Sort Method: top-N heapsort  Memory: 26kB
        ->  Index Scan using trecho_por_indexacao on trecho  (cost=0.29..790.74 rows=4754 width=16) (actual time=0.034..11.424 rows=4739 loops=1)
              Index Cond: (indexacao_id = 14)
Planning Time: 0.083 ms
Execution Time: 11.729 ms
```
