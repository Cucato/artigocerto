| Execução | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2 | 2026-12-22_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_llm-gemini-3.5-flash-lite | 2026-12-22_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_llm-nemotron-3-ultra |
| --- | --- | --- | --- |
| Data | 2026-12-21 16:16 | 2026-12-22 18:41 | 2026-12-22 19:12 |
| Indexação | 14 | 14 | 14 |
| Modelo de embedding | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 |
| Chunking | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) |
| Corte de similaridade | 0,75 | 0,75 | 0,75 |
| Busca | vetorial | vetorial | vetorial |
| Reescrita | nenhuma | nenhuma | nenhuma |
| Reranker | nenhum | nenhum | nenhum |
| LLM | qwen3:8b-q4_K_M | gemini-3.5-flash-lite | nemotron-3-ultra |
| Prompt | base | base | base |
| Raciocínio do LLM | não registrado | reasoning_effort="minimal" | reasoning={"enabled": false} |
| Conjunto | `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas) | `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas) | `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas) |
| recall@5 | 0,89 | 0,89 | 0,89 |
| MRR | 0,84 | 0,84 | 0,84 |
| Acerto de artigo | 0,86 | 0,83 | 0,86 |
| Acerto de Dispositivo | 0,69 | 0,83 | 0,86 |
| Citações inválidas | 1 | 0 | 0 |
| Respostas fora do formato | 1 | 0 | 0 |
| Recusa correta | 1,00 | 1,00 | 1,00 |
| Recusa indevida | 0,03 | 0,11 | 0,06 |
| Latência da busca p50 (ms) | 106 | 108 | 104 |
| Latência da busca p95 (ms) | 126 | 164 | 193 |
| Latência do LLM p50 (ms) | 14176 | 2927 | 3503 |
| Latência do LLM p95 (ms) | 16514 | 8978 | 6039 |
| Latência da reescrita p50 (ms) | — | — | — |
| Latência da reescrita p95 (ms) | — | — | — |
| Falhas do LLM | — | 0 | 0 |
| Tokens de entrada (média) | — | 4709 | 5032 |
| Tokens de saída (média) | — | 143 | 181 |
| Custo de tabela por Pergunta (US$) | — | 0,00177 | 0,00173 |
| recall@5, com história | 0,89 (19) | 0,89 (19) | 0,89 (19) |
| MRR, com história | 0,86 (19) | 0,86 (19) | 0,86 (19) |
| recall@5, com sinônimo leigo | 0,89 (28) | 0,89 (28) | 0,89 (28) |
| MRR, com sinônimo leigo | 0,86 (28) | 0,86 (28) | 0,86 (28) |
| recall@5 contra a 1ª coluna | — | ganha 0, perde 0 (p = 1,000) | ganha 0, perde 0 (p = 1,000) |
| MRR contra a 1ª coluna | — | ganha 0, perde 0 (p = 1,000) | ganha 0, perde 0 (p = 1,000) |
| Acerto de artigo contra a 1ª coluna | — | ganha 1, perde 2 (p = 1,000) | ganha 1, perde 1 (p = 1,000) |
| Recusa correta contra a 1ª coluna | — | ganha 0, perde 0 (p = 1,000) | ganha 0, perde 0 (p = 1,000) |
| Recusa indevida contra a 1ª coluna | — | ganha 1, perde 4 (p = 0,375) | ganha 0, perde 1 (p = 1,000) |
| Contrárias aos decisivos (revisão) | 8 de 25 | 0 de 0 (23 pendentes) | 0 de 0 (24 pendentes) |
| Vereditos: respeita / contraria / não responde | 15 / 8 / 2 | 0 / 0 / 0 | 0 / 0 / 0 |
| Contrárias aos decisivos contra a 1ª coluna | — | ganha 2, perde 0 (p = 0,500) | ganha 1, perde 0 (p = 1,000) |
| Distância do 1º Trecho, respondíveis | 0,452 (0,317–0,573) | 0,452 (0,317–0,573) | 0,452 (0,317–0,573) |
| Distância do 1º Trecho, não respondíveis | 0,545 (0,455–0,793) | 0,545 (0,455–0,793) | 0,545 (0,455–0,793) |
| Diferença 1º–10º, respondíveis | 0,072 (0,032–0,158) | 0,072 (0,032–0,158) | 0,072 (0,032–0,158) |
| Diferença 1º–10º, não respondíveis | 0,043 (0,006–0,057) | 0,043 (0,006–0,057) | 0,043 (0,006–0,057) |

### Posição do artigo esperado, por Pergunta respondível

| Pergunta | Casos | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2 | 2026-12-22_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_llm-gemini-3.5-flash-lite | 2026-12-22_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_llm-nemotron-3-ultra |
| --- | --- | ---: | ---: | ---: |
| `geladeira-com-defeito-e-o-fabricante` | história, sinônimo leigo | 1 | 1 | 1 |
| `tenis-que-nao-serviu-na-loja` | história, sinônimo leigo | 1 | 1 | 1 |
| `transferido-de-cidade-no-aluguel` | história, sinônimo leigo | 1 | 1 | 1 |
| `seis-meses-de-deposito` | sinônimo leigo | 1 | 1 | 1 |
| `senhorio-vai-vender-o-ape` | sinônimo leigo | 2 | 2 | 2 |
| `cpf-na-farmacia-para-propaganda` | história | 18 | 18 | 18 |
| `apagar-meus-dados-da-empresa` | sinônimo leigo | 1 | 1 | 1 |
| `site-sem-cnpj-nem-endereco` |  | 1 | 1 | 1 |
| `galhos-da-arvore-do-vizinho` | história, sinônimo leigo | 1 | 1 | 1 |
| `divida-do-cartao-do-pai-falecido` | história, sinônimo leigo | 1 | 1 | 1 |
| `pedi-as-contas-e-o-aviso` | sinônimo leigo | 1 | 1 | 1 |
| `vender-as-ferias-inteiras` | história, sinônimo leigo | 1 | 1 | 1 |
| `aviso-previo-com-tres-anos-de-empresa` |  | 1 | 1 | 1 |
| `duas-cervejas-e-a-blitz` | história, sinônimo leigo | 1 | 1 | 1 |
| `pontos-na-carteira` | sinônimo leigo | 2 | 2 | 2 |
| `onibus-de-graca-aos-62` |  | 1 | 1 | 1 |
| `plano-de-saude-aos-70` | história, sinônimo leigo | 1 | 1 | 1 |
| `bico-noturno-aos-15` | história, sinônimo leigo | 1 | 1 | 1 |
| `viagem-sozinho-aos-14` | história, sinônimo leigo | 1 | 1 | 1 |
| `taxa-extra-para-aluno-autista` | história, sinônimo leigo | 1 | 1 | 1 |
| `retirar-a-queixa-do-soco` | história, sinônimo leigo | fora | fora | fora |
| `medida-protetiva-contra-ex-namorado` | sinônimo leigo | fora | fora | fora |
| `carencia-no-pronto-socorro` | história, sinônimo leigo | 1 | 1 | 1 |
| `diabetes-antes-do-plano` | sinônimo leigo | 1 | 1 | 1 |
| `carencia-do-auxilio-doenca` | sinônimo leigo | 13 | 13 | 13 |
| `pensao-pela-esposa` | história | 1 | 1 | 1 |
| `fgts-na-justa-causa` | sinônimo leigo | 1 | 1 | 1 |
| `fgts-na-entrada-do-apartamento` | sinônimo leigo | 1 | 1 | 1 |
| `espera-para-cancelar-a-internet` | história | 1 | 1 | 1 |
| `retencao-antes-de-cancelar` | sinônimo leigo | 1 | 1 | 1 |
| `advogado-no-pequenas-causas` | sinônimo leigo | 1 | 1 | 1 |
| `foto-intima-sem-ordem-de-juiz` | história, sinônimo leigo | 1 | 1 | 1 |
| `streaming-mais-lento` | sinônimo leigo | 1 | 1 | 1 |
| `casa-unica-e-divida-no-banco` | história, sinônimo leigo | 1 | 1 | 1 |
| `fiador-do-primo` | história | 4 | 4 | 4 |
