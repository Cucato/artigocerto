| Execução | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_recuperacao | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_recuperacao_reescrita-so | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_recuperacao_reescrita-fusao |
| --- | --- | --- | --- |
| Data | 2026-12-21 17:43 | 2026-12-21 19:17 | 2026-12-21 19:17 |
| Indexação | 14 | 14 | 14 |
| Modelo de embedding | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 |
| Chunking | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) |
| Corte de similaridade | 0,75 | 0,75 | 0,75 |
| Busca | vetorial | vetorial | vetorial |
| Reescrita | nenhuma | so | fusao |
| LLM | nenhum (só recuperação) | nenhum (só recuperação) | nenhum (só recuperação) |
| Prompt | — | — | — |
| Conjunto | `dados/avaliacao/fumaca.yaml` (11 Perguntas) | `dados/avaliacao/fumaca.yaml` (11 Perguntas) | `dados/avaliacao/fumaca.yaml` (11 Perguntas) |
| recall@5 | 0,71 | 0,71 | 0,71 |
| MRR | 0,64 | 0,65 | 0,67 |
| Acerto de artigo | — | — | — |
| Acerto de Dispositivo | — | — | — |
| Citações inválidas | — | — | — |
| Respostas fora do formato | — | — | — |
| Recusa correta | — | — | — |
| Recusa indevida | — | — | — |
| Latência da busca p50 (ms) | 128 | 223 | 245 |
| Latência da busca p95 (ms) | 563 | 307 | 335 |
| Latência do LLM p50 (ms) | — | — | — |
| Latência do LLM p95 (ms) | — | — | — |
| Latência da reescrita p50 (ms) | — | 1029 | 1019 |
| Latência da reescrita p95 (ms) | — | 1287 | 1402 |
| recall@5, com história | — | — | — |
| MRR, com história | — | — | — |
| recall@5, com sinônimo leigo | — | — | — |
| MRR, com sinônimo leigo | — | — | — |
| recall@5 contra a 1ª coluna | — | ganha 0, perde 0 (p = 1,000) | ganha 0, perde 0 (p = 1,000) |
| MRR contra a 1ª coluna | — | ganha 1, perde 3 (p = 0,625) | ganha 2, perde 1 (p = 1,000) |
| Recusa correta contra a 1ª coluna | — | — | — |
| Recusa indevida contra a 1ª coluna | — | — | — |
| Contrárias aos decisivos (revisão) | — | — | — |
| Vereditos: respeita / contraria / não responde | — | — | — |
| Contrárias aos decisivos contra a 1ª coluna | — | — | — |
| Distância do 1º Trecho, respondíveis | 0,506 (0,394–0,620) | 0,506 (0,394–0,620) | 0,506 (0,394–0,620) |
| Distância do 1º Trecho, não respondíveis | 0,585 (0,543–0,777) | 0,585 (0,543–0,777) | 0,585 (0,543–0,777) |
| Diferença 1º–10º, respondíveis | 0,047 (0,013–0,095) | 0,076 (0,037–0,128) | 0,047 (0,013–0,095) |
| Diferença 1º–10º, não respondíveis | 0,038 (0,026–0,065) | 0,044 (0,029–0,065) | 0,038 (0,026–0,065) |

### Posição do artigo esperado, por Pergunta respondível

| Pergunta | Casos | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_recuperacao | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_recuperacao_reescrita-so | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_recuperacao_reescrita-fusao |
| --- | --- | ---: | ---: | ---: |
| `liquidificador-pelo-aplicativo` |  | 1 | 1 | 1 |
| `celular-parado-na-assistencia` |  | 4 | 1 | 2 |
| `loja-online-sem-identificacao` |  | 1 | 2 | 1 |
| `sair-do-aluguel-antes` |  | 16 | 18 | 9 |
| `fiador-e-deposito-juntos` |  | 7 | fora | 15 |
| `loja-invadida-por-hackers` |  | 1 | 1 | 1 |
| `aviso-previo-na-demissao` |  | 1 | 1 | 1 |
