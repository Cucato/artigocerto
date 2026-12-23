| Execução | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca | 2026-12-22_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_llm-gemini-3.5-flash-lite | 2026-12-22_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_llm-gemini-3.8-flash | 2026-12-22_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_llm-nemotron-3-ultra |
| --- | --- | --- | --- | --- |
| Data | 2026-12-21 16:26 | 2026-12-22 18:40 | 2026-12-22 18:45 | 2026-12-22 19:11 |
| Indexação | 14 | 14 | 14 | 14 |
| Modelo de embedding | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 |
| Chunking | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) |
| Corte de similaridade | 0,75 | 0,75 | 0,75 | 0,75 |
| Busca | vetorial | vetorial | vetorial | vetorial |
| Reescrita | nenhuma | nenhuma | nenhuma | nenhuma |
| Reranker | nenhum | nenhum | nenhum | nenhum |
| LLM | qwen3:8b-q4_K_M | gemini-3.5-flash-lite | gemini-3.8-flash | nemotron-3-ultra |
| Prompt | base | base | base | base |
| Raciocínio do LLM | não registrado | reasoning_effort="minimal" | reasoning_effort="low" | reasoning={"enabled": false} |
| Conjunto | `dados/avaliacao/fumaca.yaml` (11 Perguntas) | `dados/avaliacao/fumaca.yaml` (11 Perguntas) | `dados/avaliacao/fumaca.yaml` (11 Perguntas) | `dados/avaliacao/fumaca.yaml` (11 Perguntas) |
| recall@5 | 0,71 | 0,71 | 0,71 | 0,71 |
| MRR | 0,64 | 0,64 | 0,64 | 0,64 |
| Acerto de artigo | 0,86 | 0,86 | 0,86 | 0,86 |
| Acerto de Dispositivo | 0,43 | 0,86 | 0,86 | 0,86 |
| Citações inválidas | 1 | 0 | 0 | 0 |
| Respostas fora do formato | 0 | 0 | 0 | 0 |
| Recusa correta | 1,00 | 1,00 | 1,00 | 1,00 |
| Recusa indevida | 0,14 | 0,14 | 0,14 | 0,14 |
| Latência da busca p50 (ms) | 98 | 113 | 145 | 113 |
| Latência da busca p95 (ms) | 166 | 1236 | 861 | 1044 |
| Latência do LLM p50 (ms) | 12498 | 1444 | 41528 | 2838 |
| Latência do LLM p95 (ms) | 15250 | 12919 | 117941 | 8377 |
| Latência da reescrita p50 (ms) | — | — | — | — |
| Latência da reescrita p95 (ms) | — | — | — | — |
| Falhas do LLM | — | 0 | 0 | 0 |
| Tokens de entrada (média) | — | 4796 | 4796 | 5144 |
| Tokens de saída (média) | — | 138 | 162 | 141 |
| Custo de tabela por Pergunta (US$) | — | 0,00178 | 0,00421 | 0,00171 |
| recall@5, com história | — | — | — | — |
| MRR, com história | — | — | — | — |
| recall@5, com sinônimo leigo | — | — | — | — |
| MRR, com sinônimo leigo | — | — | — | — |
| recall@5 contra a 1ª coluna | — | ganha 0, perde 0 (p = 1,000) | ganha 0, perde 0 (p = 1,000) | ganha 0, perde 0 (p = 1,000) |
| MRR contra a 1ª coluna | — | ganha 0, perde 0 (p = 1,000) | ganha 0, perde 0 (p = 1,000) | ganha 0, perde 0 (p = 1,000) |
| Acerto de artigo contra a 1ª coluna | — | ganha 0, perde 0 (p = 1,000) | ganha 0, perde 0 (p = 1,000) | ganha 0, perde 0 (p = 1,000) |
| Recusa correta contra a 1ª coluna | — | ganha 0, perde 0 (p = 1,000) | ganha 0, perde 0 (p = 1,000) | ganha 0, perde 0 (p = 1,000) |
| Recusa indevida contra a 1ª coluna | — | ganha 0, perde 0 (p = 1,000) | ganha 0, perde 0 (p = 1,000) | ganha 0, perde 0 (p = 1,000) |
| Contrárias aos decisivos (revisão) | — | — | — | — |
| Vereditos: respeita / contraria / não responde | — | — | — | — |
| Contrárias aos decisivos contra a 1ª coluna | — | — | — | — |
| Distância do 1º Trecho, respondíveis | 0,506 (0,394–0,620) | 0,506 (0,394–0,620) | 0,506 (0,394–0,620) | 0,506 (0,394–0,620) |
| Distância do 1º Trecho, não respondíveis | 0,585 (0,543–0,777) | 0,585 (0,543–0,777) | 0,585 (0,543–0,777) | 0,585 (0,543–0,777) |
| Diferença 1º–10º, respondíveis | 0,047 (0,013–0,095) | 0,047 (0,013–0,095) | 0,047 (0,013–0,095) | 0,047 (0,013–0,095) |
| Diferença 1º–10º, não respondíveis | 0,038 (0,026–0,065) | 0,038 (0,026–0,065) | 0,038 (0,026–0,065) | 0,038 (0,026–0,065) |

### Posição do artigo esperado, por Pergunta respondível

| Pergunta | Casos | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca | 2026-12-22_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_llm-gemini-3.5-flash-lite | 2026-12-22_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_llm-gemini-3.8-flash | 2026-12-22_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca_llm-nemotron-3-ultra |
| --- | --- | ---: | ---: | ---: | ---: |
| `liquidificador-pelo-aplicativo` |  | 1 | 1 | 1 | 1 |
| `celular-parado-na-assistencia` |  | 4 | 4 | 4 | 4 |
| `loja-online-sem-identificacao` |  | 1 | 1 | 1 | 1 |
| `sair-do-aluguel-antes` |  | 16 | 16 | 16 | 16 |
| `fiador-e-deposito-juntos` |  | 7 | 7 | 7 | 7 |
| `loja-invadida-por-hackers` |  | 1 | 1 | 1 | 1 |
| `aviso-previo-na-demissao` |  | 1 | 1 | 1 | 1 |
