| Execução | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao_sem-rerank | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao_rerank-mmarco-mminilmv2-l12-h384-v1-int8 | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao_rerank-gte-multilingual-reranker-base-int8 | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao_rerank-bge-reranker-v2-m3-int8 | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao_rerank-bge-reranker-v2-m3 | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao_rerank-bge-reranker-v2-m3_janela-por-artigo |
| --- | --- | --- | --- | --- | --- | --- |
| Data | 2026-12-21 21:35 | 2026-12-21 21:35 | 2026-12-21 21:38 | 2026-12-21 21:42 | 2026-12-21 21:48 | 2026-12-21 21:59 |
| Indexação | 14 | 14 | 14 | 14 | 14 | 14 |
| Modelo de embedding | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 |
| Chunking | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) |
| Corte de similaridade | 0,75 | 0,75 | 0,75 | 0,75 | 0,75 | 0,75 |
| Busca | vetorial | vetorial | vetorial | vetorial | vetorial | vetorial |
| Reranker | nenhum | mmarco-mminilmv2-l12-h384-v1-int8 | gte-multilingual-reranker-base-int8 | bge-reranker-v2-m3-int8 | bge-reranker-v2-m3 | bge-reranker-v2-m3, uma janela por artigo no topo |
| LLM | nenhum (só recuperação) | nenhum (só recuperação) | nenhum (só recuperação) | nenhum (só recuperação) | nenhum (só recuperação) | nenhum (só recuperação) |
| Prompt | — | — | — | — | — | — |
| Conjunto | `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas) | `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas) | `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas) | `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas) | `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas) | `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas) |
| recall@5 | 0,89 | 0,77 | 0,77 | 0,80 | 0,83 | 0,86 |
| MRR | 0,84 | 0,56 | 0,61 | 0,64 | 0,65 | 0,65 |
| Acerto de artigo | — | — | — | — | — | — |
| Acerto de Dispositivo | — | — | — | — | — | — |
| Citações inválidas | — | — | — | — | — | — |
| Respostas fora do formato | — | — | — | — | — | — |
| Recusa correta | — | — | — | — | — | — |
| Recusa indevida | — | — | — | — | — | — |
| Latência da busca p50 (ms) | 115 | 1258 | 3338 | 5606 | 10683 | 14432 |
| Latência da busca p95 (ms) | 228 | 2059 | 8506 | 10639 | 14796 | 32454 |
| Latência do LLM p50 (ms) | — | — | — | — | — | — |
| Latência do LLM p95 (ms) | — | — | — | — | — | — |
| recall@5, com história | 0,89 (19) | 0,84 (19) | 0,68 (19) | 0,74 (19) | 0,79 (19) | 0,79 (19) |
| MRR, com história | 0,86 (19) | 0,59 (19) | 0,61 (19) | 0,57 (19) | 0,57 (19) | 0,57 (19) |
| recall@5, com sinônimo leigo | 0,89 (28) | 0,71 (28) | 0,79 (28) | 0,75 (28) | 0,79 (28) | 0,82 (28) |
| MRR, com sinônimo leigo | 0,86 (28) | 0,50 (28) | 0,62 (28) | 0,61 (28) | 0,62 (28) | 0,63 (28) |
| recall@5 contra a 1ª coluna | — | ganha 1, perde 5 (p = 0,219) | ganha 0, perde 4 (p = 0,125) | ganha 1, perde 4 (p = 0,375) | ganha 1, perde 3 (p = 0,625) | ganha 2, perde 3 (p = 1,000) |
| MRR contra a 1ª coluna | — | ganha 2, perde 16 (p = 0,001) | ganha 3, perde 14 (p = 0,013) | ganha 5, perde 13 (p = 0,096) | ganha 5, perde 12 (p = 0,143) | ganha 5, perde 12 (p = 0,143) |
| Recusa correta contra a 1ª coluna | — | — | — | — | — | — |
| Recusa indevida contra a 1ª coluna | — | — | — | — | — | — |
| Contrárias aos decisivos (revisão) | — | — | — | — | — | — |
| Vereditos: respeita / contraria / não responde | — | — | — | — | — | — |
| Contrárias aos decisivos contra a 1ª coluna | — | — | — | — | — | — |
| Distância do 1º Trecho, respondíveis | 0,452 (0,317–0,573) | 0,452 (0,317–0,573) | 0,452 (0,317–0,573) | 0,452 (0,317–0,573) | 0,452 (0,317–0,573) | 0,452 (0,317–0,573) |
| Distância do 1º Trecho, não respondíveis | 0,545 (0,455–0,793) | 0,545 (0,455–0,793) | 0,545 (0,455–0,793) | 0,545 (0,455–0,793) | 0,545 (0,455–0,793) | 0,545 (0,455–0,793) |
| Diferença 1º–10º, respondíveis | 0,072 (0,032–0,158) | 0,072 (0,032–0,158) | 0,072 (0,032–0,158) | 0,072 (0,032–0,158) | 0,072 (0,032–0,158) | 0,072 (0,032–0,158) |
| Diferença 1º–10º, não respondíveis | 0,043 (0,006–0,057) | 0,043 (0,006–0,057) | 0,043 (0,006–0,057) | 0,043 (0,006–0,057) | 0,043 (0,006–0,057) | 0,043 (0,006–0,057) |

### Posição do artigo esperado, por Pergunta respondível

| Pergunta | Casos | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao_sem-rerank | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao_rerank-mmarco-mminilmv2-l12-h384-v1-int8 | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao_rerank-gte-multilingual-reranker-base-int8 | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao_rerank-bge-reranker-v2-m3-int8 | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao_rerank-bge-reranker-v2-m3 | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao_rerank-bge-reranker-v2-m3_janela-por-artigo |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `geladeira-com-defeito-e-o-fabricante` | história, sinônimo leigo | 1 | 3 | 12 | 8 | 8 | 8 |
| `tenis-que-nao-serviu-na-loja` | história, sinônimo leigo | 1 | 1 | 1 | 3 | 2 | 2 |
| `transferido-de-cidade-no-aluguel` | história, sinônimo leigo | 1 | 1 | 1 | 1 | 1 | 1 |
| `seis-meses-de-deposito` | sinônimo leigo | 1 | 12 | 2 | 1 | 1 | 1 |
| `senhorio-vai-vender-o-ape` | sinônimo leigo | 2 | 3 | 5 | 1 | 1 | 1 |
| `cpf-na-farmacia-para-propaganda` | história | 18 | 3 | 11 | 5 | 5 | 5 |
| `apagar-meus-dados-da-empresa` | sinônimo leigo | 1 | 4 | 1 | 1 | 1 | 1 |
| `site-sem-cnpj-nem-endereco` |  | 1 | 1 | 5 | 2 | 2 | 2 |
| `galhos-da-arvore-do-vizinho` | história, sinônimo leigo | 1 | 2 | 1 | 1 | 1 | 1 |
| `divida-do-cartao-do-pai-falecido` | história, sinônimo leigo | 1 | 1 | 3 | 1 | 1 | 1 |
| `pedi-as-contas-e-o-aviso` | sinônimo leigo | 1 | 1 | 1 | 2 | 2 | 2 |
| `vender-as-ferias-inteiras` | história, sinônimo leigo | 1 | 4 | 10 | 6 | 8 | 8 |
| `aviso-previo-com-tres-anos-de-empresa` |  | 1 | 1 | 1 | 1 | 1 | 1 |
| `duas-cervejas-e-a-blitz` | história, sinônimo leigo | 1 | 14 | 4 | 3 | 4 | 4 |
| `pontos-na-carteira` | sinônimo leigo | 2 | 3 | 1 | 1 | 1 | 1 |
| `onibus-de-graca-aos-62` |  | 1 | 1 | 2 | 1 | 1 | 1 |
| `plano-de-saude-aos-70` | história, sinônimo leigo | 1 | 2 | 1 | 1 | 2 | 2 |
| `bico-noturno-aos-15` | história, sinônimo leigo | 1 | 1 | 1 | 1 | 1 | 1 |
| `viagem-sozinho-aos-14` | história, sinônimo leigo | 1 | 2 | 2 | 2 | 1 | 1 |
| `taxa-extra-para-aluno-autista` | história, sinônimo leigo | 1 | 1 | 1 | 1 | 1 | 1 |
| `retirar-a-queixa-do-soco` | história, sinônimo leigo | fora | fora | fora | fora | fora | fora |
| `medida-protetiva-contra-ex-namorado` | sinônimo leigo | fora | fora | fora | fora | fora | fora |
| `carencia-no-pronto-socorro` | história, sinônimo leigo | 1 | 7 | 1 | 3 | 3 | 3 |
| `diabetes-antes-do-plano` | sinônimo leigo | 1 | 7 | 4 | 2 | 3 | 3 |
| `carencia-do-auxilio-doenca` | sinônimo leigo | 13 | 10 | 8 | 8 | 8 | 4 |
| `pensao-pela-esposa` | história | 1 | 1 | 1 | 1 | 1 | 1 |
| `fgts-na-justa-causa` | sinônimo leigo | 1 | 2 | 1 | 2 | 1 | 1 |
| `fgts-na-entrada-do-apartamento` | sinônimo leigo | 1 | 1 | 1 | 1 | 1 | 1 |
| `espera-para-cancelar-a-internet` | história | 1 | 1 | 1 | 1 | 1 | 1 |
| `retencao-antes-de-cancelar` | sinônimo leigo | 1 | 8 | 1 | 3 | 4 | 4 |
| `advogado-no-pequenas-causas` | sinônimo leigo | 1 | 2 | 2 | 1 | 1 | 1 |
| `foto-intima-sem-ordem-de-juiz` | história, sinônimo leigo | 1 | 1 | 1 | 7 | 5 | 5 |
| `streaming-mais-lento` | sinônimo leigo | 1 | 1 | 2 | 1 | 1 | 1 |
| `casa-unica-e-divida-no-banco` | história, sinônimo leigo | 1 | 3 | 8 | 6 | 6 | 6 |
| `fiador-do-primo` | história | 4 | 4 | 15 | 2 | 2 | 2 |
