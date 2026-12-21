| Execução | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_recuperacao_sem-rerank | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_recuperacao_rerank-mmarco-mminilmv2-l12-h384-v1-int8 | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_recuperacao_rerank-gte-multilingual-reranker-base-int8 | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_recuperacao_rerank-bge-reranker-v2-m3-int8 | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_recuperacao_rerank-bge-reranker-v2-m3 | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_recuperacao_rerank-bge-reranker-v2-m3_janela-por-artigo |
| --- | --- | --- | --- | --- | --- | --- |
| Data | 2026-12-21 21:35 | 2026-12-21 21:37 | 2026-12-21 21:41 | 2026-12-21 21:46 | 2026-12-21 21:56 | 2026-12-21 22:12 |
| Indexação | 14 | 14 | 14 | 14 | 14 | 14 |
| Modelo de embedding | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 |
| Chunking | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) |
| Corte de similaridade | 0,75 | 0,75 | 0,75 | 0,75 | 0,75 | 0,75 |
| Busca | vetorial | vetorial | vetorial | vetorial | vetorial | vetorial |
| Reranker | nenhum | mmarco-mminilmv2-l12-h384-v1-int8 | gte-multilingual-reranker-base-int8 | bge-reranker-v2-m3-int8 | bge-reranker-v2-m3 | bge-reranker-v2-m3, uma janela por artigo no topo |
| LLM | nenhum (só recuperação) | nenhum (só recuperação) | nenhum (só recuperação) | nenhum (só recuperação) | nenhum (só recuperação) | nenhum (só recuperação) |
| Prompt | — | — | — | — | — | — |
| Conjunto | `dados/avaliacao/fumaca.yaml` (11 Perguntas) | `dados/avaliacao/fumaca.yaml` (11 Perguntas) | `dados/avaliacao/fumaca.yaml` (11 Perguntas) | `dados/avaliacao/fumaca.yaml` (11 Perguntas) | `dados/avaliacao/fumaca.yaml` (11 Perguntas) | `dados/avaliacao/fumaca.yaml` (11 Perguntas) |
| recall@5 | 0,71 | 0,57 | 0,43 | 0,71 | 0,86 | 0,86 |
| MRR | 0,64 | 0,42 | 0,30 | 0,50 | 0,49 | 0,49 |
| Acerto de artigo | — | — | — | — | — | — |
| Acerto de Dispositivo | — | — | — | — | — | — |
| Citações inválidas | — | — | — | — | — | — |
| Respostas fora do formato | — | — | — | — | — | — |
| Recusa correta | — | — | — | — | — | — |
| Recusa indevida | — | — | — | — | — | — |
| Latência da busca p50 (ms) | 114 | 5321 | 1669 | 3561 | 14040 | 15273 |
| Latência da busca p95 (ms) | 1684 | 11454 | 2585 | 5208 | 22980 | 23698 |
| Latência do LLM p50 (ms) | — | — | — | — | — | — |
| Latência do LLM p95 (ms) | — | — | — | — | — | — |
| recall@5, com história | — | — | — | — | — | — |
| MRR, com história | — | — | — | — | — | — |
| recall@5, com sinônimo leigo | — | — | — | — | — | — |
| MRR, com sinônimo leigo | — | — | — | — | — | — |
| recall@5 contra a 1ª coluna | — | ganha 0, perde 1 (p = 1,000) | ganha 0, perde 2 (p = 0,500) | ganha 1, perde 1 (p = 1,000) | ganha 1, perde 0 (p = 1,000) | ganha 1, perde 0 (p = 1,000) |
| MRR contra a 1ª coluna | — | ganha 1, perde 5 (p = 0,219) | ganha 1, perde 5 (p = 0,219) | ganha 3, perde 2 (p = 1,000) | ganha 3, perde 2 (p = 1,000) | ganha 3, perde 2 (p = 1,000) |
| Recusa correta contra a 1ª coluna | — | — | — | — | — | — |
| Recusa indevida contra a 1ª coluna | — | — | — | — | — | — |
| Contrárias aos decisivos (revisão) | — | — | — | — | — | — |
| Vereditos: respeita / contraria / não responde | — | — | — | — | — | — |
| Contrárias aos decisivos contra a 1ª coluna | — | — | — | — | — | — |
| Distância do 1º Trecho, respondíveis | 0,506 (0,394–0,620) | 0,506 (0,394–0,620) | 0,506 (0,394–0,620) | 0,506 (0,394–0,620) | 0,506 (0,394–0,620) | 0,506 (0,394–0,620) |
| Distância do 1º Trecho, não respondíveis | 0,585 (0,543–0,777) | 0,585 (0,543–0,777) | 0,585 (0,543–0,777) | 0,585 (0,543–0,777) | 0,585 (0,543–0,777) | 0,585 (0,543–0,777) |
| Diferença 1º–10º, respondíveis | 0,047 (0,013–0,095) | 0,047 (0,013–0,095) | 0,047 (0,013–0,095) | 0,047 (0,013–0,095) | 0,047 (0,013–0,095) | 0,047 (0,013–0,095) |
| Diferença 1º–10º, não respondíveis | 0,038 (0,026–0,065) | 0,038 (0,026–0,065) | 0,038 (0,026–0,065) | 0,038 (0,026–0,065) | 0,038 (0,026–0,065) | 0,038 (0,026–0,065) |

### Posição do artigo esperado, por Pergunta respondível

| Pergunta | Casos | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_recuperacao_sem-rerank | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_recuperacao_rerank-mmarco-mminilmv2-l12-h384-v1-int8 | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_recuperacao_rerank-gte-multilingual-reranker-base-int8 | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_recuperacao_rerank-bge-reranker-v2-m3-int8 | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_recuperacao_rerank-bge-reranker-v2-m3 | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_recuperacao_rerank-bge-reranker-v2-m3_janela-por-artigo |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `liquidificador-pelo-aplicativo` |  | 1 | 11 | 2 | 6 | 4 | 4 |
| `celular-parado-na-assistencia` |  | 4 | 1 | 7 | 2 | 3 | 3 |
| `loja-online-sem-identificacao` |  | 1 | 3 | 13 | 2 | 2 | 2 |
| `sair-do-aluguel-antes` |  | 16 | 17 | 13 | 6 | 6 | 6 |
| `fiador-e-deposito-juntos` |  | 7 | 9 | 11 | 5 | 5 | 5 |
| `loja-invadida-por-hackers` |  | 1 | 3 | 5 | 1 | 1 | 1 |
| `aviso-previo-na-demissao` |  | 1 | 1 | 1 | 1 | 1 | 1 |
