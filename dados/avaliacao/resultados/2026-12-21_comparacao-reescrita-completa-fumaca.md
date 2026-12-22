| Execução | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_reescrita-fusao |
| --- | --- | --- |
| Data | 2026-12-21 16:26 | 2026-12-21 19:31 |
| Indexação | 14 | 14 |
| Modelo de embedding | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 |
| Chunking | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) |
| Corte de similaridade | 0,75 | 0,75 |
| Busca | vetorial | vetorial |
| Reescrita | nenhuma | fusao |
| LLM | qwen3:8b-q4_K_M | qwen3:8b-q4_K_M |
| Prompt | base | base |
| Conjunto | `dados/avaliacao/fumaca.yaml` (11 Perguntas) | `dados/avaliacao/fumaca.yaml` (11 Perguntas) |
| recall@5 | 0,71 | 0,71 |
| MRR | 0,64 | 0,67 |
| Acerto de artigo | 0,86 | 0,86 |
| Acerto de Dispositivo | 0,43 | 0,86 |
| Citações inválidas | 1 | 0 |
| Respostas fora do formato | 0 | 0 |
| Recusa correta | 1,00 | 1,00 |
| Recusa indevida | 0,14 | 0,00 |
| Latência da busca p50 (ms) | 98 | 1373 |
| Latência da busca p95 (ms) | 166 | 3243 |
| Latência do LLM p50 (ms) | 12498 | 16719 |
| Latência do LLM p95 (ms) | 15250 | 19512 |
| Latência da reescrita p50 (ms) | — | 2007 |
| Latência da reescrita p95 (ms) | — | 4242 |
| recall@5, com história | — | — |
| MRR, com história | — | — |
| recall@5, com sinônimo leigo | — | — |
| MRR, com sinônimo leigo | — | — |
| recall@5 contra a 1ª coluna | — | ganha 0, perde 0 (p = 1,000) |
| MRR contra a 1ª coluna | — | ganha 2, perde 1 (p = 1,000) |
| Recusa correta contra a 1ª coluna | — | ganha 0, perde 0 (p = 1,000) |
| Recusa indevida contra a 1ª coluna | — | ganha 1, perde 0 (p = 1,000) |
| Contrárias aos decisivos (revisão) | — | — |
| Vereditos: respeita / contraria / não responde | — | — |
| Contrárias aos decisivos contra a 1ª coluna | — | — |
| Distância do 1º Trecho, respondíveis | 0,506 (0,394–0,620) | 0,506 (0,394–0,620) |
| Distância do 1º Trecho, não respondíveis | 0,585 (0,543–0,777) | 0,585 (0,543–0,777) |
| Diferença 1º–10º, respondíveis | 0,047 (0,013–0,095) | 0,047 (0,013–0,095) |
| Diferença 1º–10º, não respondíveis | 0,038 (0,026–0,065) | 0,038 (0,026–0,065) |

### Posição do artigo esperado, por Pergunta respondível

| Pergunta | Casos | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_reescrita-fusao |
| --- | --- | ---: | ---: |
| `liquidificador-pelo-aplicativo` |  | 1 | 1 |
| `celular-parado-na-assistencia` |  | 4 | 2 |
| `loja-online-sem-identificacao` |  | 1 | 1 |
| `sair-do-aluguel-antes` |  | 16 | 9 |
| `fiador-e-deposito-juntos` |  | 7 | 15 |
| `loja-invadida-por-hackers` |  | 1 | 1 |
| `aviso-previo-na-demissao` |  | 1 | 1 |
