# Busca exata, sem índice HNSW, enquanto ela couber no orçamento

A #72 mediu o índice `hnsw` do pgvector contra a busca exata na Indexação 4 (EmbeddingGemma int8, chunking v1, 4.737 Trechos de 768 dimensões), com as 43 Perguntas do Conjunto da fase 2 como consultas, e a busca exata continua: ela leva 13 ms no p50 e de 15 a 17 ms no p95, muito abaixo dos ~200 ms que a spec (#56) aceitava, e é perfeita por definição. O HNSW é de 3 a 7 vezes mais rápido, mas os 9 a 15 ms que ele economiza somem numa busca de uns 100 ms só para vetorizar a Pergunta e numa Resposta de 15 s do LLM. Com os parâmetros padrão (`m` 16, `ef_construction` 64, `ef_search` 40), ele perde em média 10% dos 20 Trechos da busca exata, e uma Pergunta respondível, `viagem-sozinho-aos-14`, perde 15 dos 20. Para devolver os mesmos 20 Trechos em todas as Perguntas, ele precisa de `ef_construction` 200 e `ef_search` 400 (ou `m` 32 e `ef_search` 200), e aí leva de 4 a 6 ms. A alternativa de criar o índice e deixar o planejador escolher foi descartada: com 4.737 Trechos ele escolhe a busca exata de qualquer jeito (custo estimado 823 contra 1.017), e um dia, com o Acervo maior, passaria ao HNSW em silêncio, com o recall do `ef_search` que estivesse configurado. A consulta da API continua pronta para o índice parcial com cast (ADR 0004), com o id da Indexação como literal para casar também em plano genérico, e o `medir-hnsw` constrói o índice numa transação desfeita para medir de novo.

Rever quando a busca exata passar de ~100 ms no p95 (uns 30 mil Trechos, se o custo seguir linear) ou quando a Indexação ativa mudar. A escolha de modelo (#69) e de chunking (#70) ainda pode trocar a Indexação: a #74 refaz a medição com a Indexação final (`medir-hnsw --m 16 --ef-construction 200`). Se o índice entrar, cada Indexação ganha o seu no `indexar`, depois dos Trechos e na mesma transação (`docs/conceitos/hnsw.md`, seção 5).

## Números

recall@20 médio (mínimo entre as 43 Perguntas) e latência da consulta de similaridade, p50 / p95 em ms. Busca exata: 13,3 a 13,6 / 14,8 a 17,0.

| `ef_search` | `m` 16, `ef_construction` 64 (padrão) | `m` 16, `ef_construction` 200 | `m` 32, `ef_construction` 200 |
| ---: | --- | --- | --- |
| 20 | 0,833 (0,05) · 1,8 / 2,4 | 0,902 (0,10) · 1,8 / 2,6 | 0,942 (0,25) · 1,9 / 2,3 |
| 40 | 0,903 (0,25) · 1,9 / 2,5 | 0,935 (0,10) · 1,9 / 2,5 | 0,972 (0,75) · 2,1 / 2,6 |
| 100 | 0,953 (0,60) · 2,2 / 2,9 | 0,979 (0,80) · 2,3 / 3,0 | 0,993 (0,90) · 2,7 / 3,7 |
| 200 | 0,981 (0,85) · 2,8 / 3,8 | 0,987 (0,85) · 3,0 / 4,0 | 1,000 (1,00) · 3,6 / 4,7 |
| 400 | 0,995 (0,85) · 3,9 / 5,2 | 1,000 (1,00) · 4,0 / 5,2 | 1,000 (1,00) · 4,8 / 6,0 |
| 1000 | 1,000 (1,00) · 6,4 / 8,6 | 1,000 (1,00) · 6,4 / 8,3 | 1,000 (1,00) · 7,6 / 9,1 |

Medido em 16/12/2026, das 15:17 às 15:22 (UTC), com `medir-hnsw` num container `python:3.13-slim` (12 CPUs, Docker Desktop no WSL2) contra o PostgreSQL 17.8 com pgvector 0.8.1 do `docker compose`, sem nenhum outro container de `indexar` ou `avaliar` rodando (conferido com `docker ps` antes e depois); 20 rodadas de 43 Perguntas por linha, com as variantes intercaladas. O índice tem 18,5 MB e leva de 0,7 a 1,6 s para construir. Uma construção nova com os mesmos parâmetros dá recalls um pouco diferentes, porque as camadas do grafo são sorteadas. Resultados completos, com o recall por Pergunta e os planos: `dados/avaliacao/resultados/2026-12-16_indexacao-4_embeddinggemma-300m-int8_v1_conjunto-fase-2_hnsw-m16-efc64/`, `..._hnsw-m16-efc200/` e `..._hnsw-m32-efc200/`.

## Medição na Indexação final (#74)

Em 21/12/2026, a #74 refez a medição na Indexação 14, a final e ativa (EmbeddingGemma int8, chunking v1, 19 Normas, 4.739 Trechos), com `m` 16 e `ef_construction` 200, nas mesmas condições: container `python:3.13-slim` e nenhum outro container de `indexar` ou `avaliar` rodando. A busca exata levou 14,2 ms no p50 e 24,1 ms no p95. O HNSW chegou a recall@20 de 0,927 com `ef_search` 40 e a 1,000 com 400, entre 2 e 6 ms. A decisão não muda. Resultados em [`dados/avaliacao/resultados/2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_conjunto-fase-2_hnsw-m16-efc200/`](../../dados/avaliacao/resultados/2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_conjunto-fase-2_hnsw-m16-efc200/hnsw.md).
