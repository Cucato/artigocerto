> Atenção: as execuções não usaram o mesmo Conjunto de avaliação. Com outras Perguntas, recall e Recusa não se comparam diretamente.

| Execução | 2026-12-10_indexacao-3 | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca |
| --- | --- | --- |
| Data | 2026-12-10 07:14 | 2026-12-21 16:26 |
| Indexação | 3 | 14 |
| Modelo de embedding | embeddinggemma-300m (arquivo não registrado), 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 |
| Chunking | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) |
| Corte de similaridade | não registrado | 0,75 |
| LLM | qwen3:8b-q4_K_M | qwen3:8b-q4_K_M |
| Prompt | não registrado | base |
| Conjunto | `dados/avaliacao/conjunto.yaml` (10 Perguntas) | `dados/avaliacao/fumaca.yaml` (11 Perguntas) |
| recall@5 | 0,67 | 0,71 |
| MRR | 0,62 | 0,64 |
| Acerto de artigo | 0,83 | 0,86 |
| Acerto de Dispositivo | 0,50 | 0,43 |
| Citações inválidas | 0 | 1 |
| Respostas fora do formato | 0 | 0 |
| Recusa correta | 1,00 | 1,00 |
| Recusa indevida | 0,17 | 0,14 |
| Latência da busca p50 (ms) | 145 | 98 |
| Latência da busca p95 (ms) | 448 | 166 |
| Latência do LLM p50 (ms) | 13704 | 12498 |
| Latência do LLM p95 (ms) | 20947 | 15250 |
| recall@5, com história | — | — |
| MRR, com história | — | — |
| recall@5, com sinônimo leigo | — | — |
| MRR, com sinônimo leigo | — | — |
| recall@5 contra a 1ª coluna | — | — |
| MRR contra a 1ª coluna | — | — |
| Recusa correta contra a 1ª coluna | — | — |
| Recusa indevida contra a 1ª coluna | — | — |
| Contrárias aos decisivos (revisão) | — | — |
| Vereditos: respeita / contraria / não responde | — | — |
| Contrárias aos decisivos contra a 1ª coluna | — | — |
| Distância do 1º Trecho, respondíveis | — | 0,506 (0,394–0,620) |
| Distância do 1º Trecho, não respondíveis | — | 0,585 (0,543–0,777) |
| Diferença 1º–10º, respondíveis | — | 0,047 (0,013–0,095) |
| Diferença 1º–10º, não respondíveis | — | 0,038 (0,026–0,065) |

### Posição do artigo esperado, por Pergunta respondível

| Pergunta | Casos | 2026-12-10_indexacao-3 | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca |
| --- | --- | ---: | ---: |
| `liquidificador-pelo-aplicativo` |  | 1 | 1 |
| `celular-parado-na-assistencia` |  | 2 | 4 |
| `loja-online-sem-identificacao` |  | 1 | 1 |
| `sair-do-aluguel-antes` |  | 16 | 16 |
| `fiador-e-deposito-juntos` |  | 7 | 7 |
| `loja-invadida-por-hackers` |  | 1 | 1 |
| `aviso-previo-na-demissao` |  | — | 1 |
