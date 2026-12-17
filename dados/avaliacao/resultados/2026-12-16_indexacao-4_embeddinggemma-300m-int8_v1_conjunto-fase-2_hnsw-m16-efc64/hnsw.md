# HNSW contra a busca exata, 2026-12-16 15:17

- Indexação 4: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1 (limite_artigo=800, tamanho_janela=400), 4.737 Trechos de 768 dimensões
- Conjunto: `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas, sha256 c1c540f4d9b1): o vetor de cada Pergunta é uma consulta
- Índice: `hnsw`, `vector_cosine_ops`, m = 16, ef_construction = 64; construído em 0,7 s, só para a medição, numa transação desfeita no fim; 18,5 MB
- recall@20: dos 20 Trechos da busca exata, a fração que a variante também devolveu (empate na fronteira conta como achado)
- Latência: só a consulta de similaridade (`buscar_similares`), medida no cliente, 20 rodadas de 43 Perguntas (860 amostras por linha), com as variantes intercaladas
- Condições: CPUs do cliente: 12, sistema do cliente: Linux-6.6.87.2-microsoft-standard-WSL2-x86_64-with-glibc2.41, PostgreSQL: 17.8 (Debian 17.8-1.pgdg12+1), pgvector: 0.8.1

## Recall e latência por `ef_search`

| Busca | ef_search | recall@20 médio | recall@20 mínimo | Perguntas com todos | p50 (ms) | p95 (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| exata | — | 1,000 (referência) | — | — | 13,6 | 17,0 |
| HNSW (forçado) | 20 | 0,833 | 0,050 | 15 de 43 | 1,8 | 2,4 |
| HNSW (forçado) | 40 | 0,903 | 0,250 | 20 de 43 | 1,9 | 2,5 |
| HNSW (forçado) | 100 | 0,953 | 0,600 | 29 de 43 | 2,2 | 2,9 |
| HNSW (forçado) | 200 | 0,981 | 0,850 | 34 de 43 | 2,8 | 3,8 |
| HNSW (forçado) | 400 | 0,995 | 0,850 | 41 de 43 | 3,9 | 5,2 |
| HNSW (forçado) | 1000 | 1,000 | 1,000 | 43 de 43 | 6,4 | 8,6 |
| planejador (com o índice, nada forçado) | 40 | 1,000 | 1,000 | 43 de 43 | 13,4 | 15,9 |

## recall@20 por Pergunta

Só as Perguntas em que alguma variante perdeu Trecho da busca exata.

| Pergunta | hnsw-20 | hnsw-40 | hnsw-100 | hnsw-200 | hnsw-400 | hnsw-1000 | planejador-40 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| tenis-que-nao-serviu-na-loja | 0,900 | 0,950 | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 |
| transferido-de-cidade-no-aluguel | 0,050 | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| senhorio-vai-vender-o-ape | 0,750 | 0,750 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| cpf-na-farmacia-para-propaganda | 0,900 | 0,950 | 0,950 | 0,950 | 1,000 | 1,000 | 1,000 |
| site-sem-cnpj-nem-endereco | 0,650 | 0,650 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| divida-do-cartao-do-pai-falecido | 0,900 | 0,900 | 0,900 | 0,900 | 1,000 | 1,000 | 1,000 |
| pedi-as-contas-e-o-aviso | 0,850 | 0,850 | 0,850 | 0,850 | 0,850 | 1,000 | 1,000 |
| aviso-previo-com-tres-anos-de-empresa | 0,100 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| pontos-na-carteira | 0,600 | 0,600 | 0,600 | 0,900 | 1,000 | 1,000 | 1,000 |
| bico-noturno-aos-15 | 0,950 | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| viagem-sozinho-aos-14 | 0,250 | 0,250 | 0,800 | 0,950 | 1,000 | 1,000 | 1,000 |
| taxa-extra-para-aluno-autista | 0,850 | 0,900 | 0,900 | 1,000 | 1,000 | 1,000 | 1,000 |
| retirar-a-queixa-do-soco | 0,950 | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| carencia-do-auxilio-doenca | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| fgts-na-justa-causa | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| espera-para-cancelar-a-internet | 0,900 | 0,900 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| retencao-antes-de-cancelar | 0,200 | 0,950 | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 |
| advogado-no-pequenas-causas | 0,650 | 0,650 | 0,750 | 1,000 | 1,000 | 1,000 | 1,000 |
| foto-intima-sem-ordem-de-juiz | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| streaming-mais-lento | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| casa-unica-e-divida-no-banco | 0,650 | 0,700 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| bolo-de-cenoura | 0,600 | 0,700 | 0,850 | 1,000 | 1,000 | 1,000 | 1,000 |
| iphone-ou-samsung | 0,900 | 0,900 | 0,900 | 0,900 | 1,000 | 1,000 | 1,000 |
| aliquota-do-ipva-em-sp | 0,900 | 0,900 | 0,900 | 0,950 | 1,000 | 1,000 | 1,000 |
| mato-da-calcada | 0,850 | 0,850 | 0,850 | 0,900 | 0,950 | 1,000 | 1,000 |
| maconha-para-uso-proprio | 0,850 | 0,850 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| furto-de-celular | 0,850 | 0,850 | 0,850 | 0,900 | 1,000 | 1,000 | 1,000 |
| advogado-e-o-chuveiro | 0,950 | 0,950 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |

## Plano da consulta

EXPLAIN ANALYZE da consulta da API com a primeira Pergunta e `hnsw.ef_search = 40`.

exata:

```text
Limit  (cost=3436.00..3436.05 rows=20 width=16) (actual time=12.198..12.201 rows=20 loops=1)
  ->  Sort  (cost=3436.00..3447.84 rows=4737 width=16) (actual time=12.197..12.199 rows=20 loops=1)
        Sort Key: (((embedding)::vector(768) <=> '[vetor da Pergunta]'::vector))
        Sort Method: top-N heapsort  Memory: 26kB
        ->  Bitmap Heap Scan on trecho  (cost=57.00..3309.95 rows=4737 width=16) (actual time=0.161..11.897 rows=4737 loops=1)
              Recheck Cond: (indexacao_id = 4)
              Heap Blocks: exact=455
              ->  Bitmap Index Scan on trecho_por_indexacao  (cost=0.00..55.81 rows=4737 width=0) (actual time=0.106..0.107 rows=4737 loops=1)
                    Index Cond: (indexacao_id = 4)
Planning Time: 0.091 ms
Execution Time: 12.221 ms
```

HNSW (forçado):

```text
Limit  (cost=1017.04..1098.18 rows=20 width=16) (actual time=0.329..0.388 rows=20 loops=1)
  ->  Index Scan using trecho_hnsw_indexacao_4 on trecho  (cost=1017.04..20234.58 rows=4737 width=16) (actual time=0.328..0.387 rows=20 loops=1)
        Order By: ((embedding)::vector(768) <=> '[vetor da Pergunta]'::vector)
Planning Time: 0.078 ms
Execution Time: 0.399 ms
```

planejador (com o índice, nada forçado):

```text
Limit  (cost=822.78..822.83 rows=20 width=16) (actual time=12.292..12.295 rows=20 loops=1)
  ->  Sort  (cost=822.78..834.62 rows=4737 width=16) (actual time=12.291..12.293 rows=20 loops=1)
        Sort Key: (((embedding)::vector(768) <=> '[vetor da Pergunta]'::vector))
        Sort Method: top-N heapsort  Memory: 26kB
        ->  Index Scan using trecho_por_indexacao on trecho  (cost=0.29..696.73 rows=4737 width=16) (actual time=0.025..11.984 rows=4737 loops=1)
              Index Cond: (indexacao_id = 4)
Planning Time: 0.059 ms
Execution Time: 12.305 ms
```
