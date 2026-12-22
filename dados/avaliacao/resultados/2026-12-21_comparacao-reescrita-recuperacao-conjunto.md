| Execução | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao_reescrita-so | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao_reescrita-fusao |
| --- | --- | --- | --- |
| Data | 2026-12-21 17:41 | 2026-12-21 19:15 | 2026-12-21 19:16 |
| Indexação | 14 | 14 | 14 |
| Modelo de embedding | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 |
| Chunking | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) |
| Corte de similaridade | 0,75 | 0,75 | 0,75 |
| Busca | vetorial | vetorial | vetorial |
| Reescrita | nenhuma | so | fusao |
| LLM | nenhum (só recuperação) | nenhum (só recuperação) | nenhum (só recuperação) |
| Prompt | — | — | — |
| Conjunto | `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas) | `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas) | `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas) |
| recall@5 | 0,89 | 0,86 | 0,86 |
| MRR | 0,84 | 0,75 | 0,83 |
| Acerto de artigo | — | — | — |
| Acerto de Dispositivo | — | — | — |
| Citações inválidas | — | — | — |
| Respostas fora do formato | — | — | — |
| Recusa correta | — | — | — |
| Recusa indevida | — | — | — |
| Latência da busca p50 (ms) | 144 | 192 | 189 |
| Latência da busca p95 (ms) | 316 | 253 | 240 |
| Latência do LLM p50 (ms) | — | — | — |
| Latência do LLM p95 (ms) | — | — | — |
| Latência da reescrita p50 (ms) | — | 1105 | 1098 |
| Latência da reescrita p95 (ms) | — | 1491 | 1422 |
| recall@5, com história | 0,89 (19) | 0,89 (19) | 0,89 (19) |
| MRR, com história | 0,86 (19) | 0,74 (19) | 0,83 (19) |
| recall@5, com sinônimo leigo | 0,89 (28) | 0,86 (28) | 0,86 (28) |
| MRR, com sinônimo leigo | 0,86 (28) | 0,79 (28) | 0,85 (28) |
| recall@5 contra a 1ª coluna | — | ganha 0, perde 1 (p = 1,000) | ganha 0, perde 1 (p = 1,000) |
| MRR contra a 1ª coluna | — | ganha 3, perde 8 (p = 0,227) | ganha 4, perde 3 (p = 1,000) |
| Recusa correta contra a 1ª coluna | — | — | — |
| Recusa indevida contra a 1ª coluna | — | — | — |
| Contrárias aos decisivos (revisão) | — | — | — |
| Vereditos: respeita / contraria / não responde | — | — | — |
| Contrárias aos decisivos contra a 1ª coluna | — | — | — |
| Distância do 1º Trecho, respondíveis | 0,452 (0,317–0,573) | 0,452 (0,317–0,573) | 0,452 (0,317–0,573) |
| Distância do 1º Trecho, não respondíveis | 0,545 (0,455–0,793) | 0,545 (0,455–0,793) | 0,545 (0,455–0,793) |
| Diferença 1º–10º, respondíveis | 0,072 (0,032–0,158) | 0,084 (0,032–0,178) | 0,072 (0,032–0,158) |
| Diferença 1º–10º, não respondíveis | 0,043 (0,006–0,057) | 0,048 (0,006–0,081) | 0,043 (0,006–0,057) |

### Posição do artigo esperado, por Pergunta respondível

| Pergunta | Casos | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao_reescrita-so | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao_reescrita-fusao |
| --- | --- | ---: | ---: | ---: |
| `geladeira-com-defeito-e-o-fabricante` | história, sinônimo leigo | 1 | 1 | 1 |
| `tenis-que-nao-serviu-na-loja` | história, sinônimo leigo | 1 | 1 | 1 |
| `transferido-de-cidade-no-aluguel` | história, sinônimo leigo | 1 | 4 | 2 |
| `seis-meses-de-deposito` | sinônimo leigo | 1 | 1 | 1 |
| `senhorio-vai-vender-o-ape` | sinônimo leigo | 2 | 1 | 1 |
| `cpf-na-farmacia-para-propaganda` | história | 18 | fora | fora |
| `apagar-meus-dados-da-empresa` | sinônimo leigo | 1 | 1 | 1 |
| `site-sem-cnpj-nem-endereco` |  | 1 | 2 | 1 |
| `galhos-da-arvore-do-vizinho` | história, sinônimo leigo | 1 | 1 | 1 |
| `divida-do-cartao-do-pai-falecido` | história, sinônimo leigo | 1 | 1 | 1 |
| `pedi-as-contas-e-o-aviso` | sinônimo leigo | 1 | 1 | 1 |
| `vender-as-ferias-inteiras` | história, sinônimo leigo | 1 | 1 | 1 |
| `aviso-previo-com-tres-anos-de-empresa` |  | 1 | 1 | 1 |
| `duas-cervejas-e-a-blitz` | história, sinônimo leigo | 1 | 1 | 1 |
| `pontos-na-carteira` | sinônimo leigo | 2 | 1 | 1 |
| `onibus-de-graca-aos-62` |  | 1 | 1 | 1 |
| `plano-de-saude-aos-70` | história, sinônimo leigo | 1 | 1 | 1 |
| `bico-noturno-aos-15` | história, sinônimo leigo | 1 | 1 | 1 |
| `viagem-sozinho-aos-14` | história, sinônimo leigo | 1 | 1 | 1 |
| `taxa-extra-para-aluno-autista` | história, sinônimo leigo | 1 | 1 | 1 |
| `retirar-a-queixa-do-soco` | história, sinônimo leigo | fora | fora | fora |
| `medida-protetiva-contra-ex-namorado` | sinônimo leigo | fora | fora | fora |
| `carencia-no-pronto-socorro` | história, sinônimo leigo | 1 | 1 | 1 |
| `diabetes-antes-do-plano` | sinônimo leigo | 1 | 1 | 1 |
| `carencia-do-auxilio-doenca` | sinônimo leigo | 13 | 10 | 11 |
| `pensao-pela-esposa` | história | 1 | 1 | 1 |
| `fgts-na-justa-causa` | sinônimo leigo | 1 | 2 | 1 |
| `fgts-na-entrada-do-apartamento` | sinônimo leigo | 1 | 1 | 1 |
| `espera-para-cancelar-a-internet` | história | 1 | 3 | 1 |
| `retencao-antes-de-cancelar` | sinônimo leigo | 1 | 1 | 1 |
| `advogado-no-pequenas-causas` | sinônimo leigo | 1 | fora | 6 |
| `foto-intima-sem-ordem-de-juiz` | história, sinônimo leigo | 1 | 1 | 1 |
| `streaming-mais-lento` | sinônimo leigo | 1 | 1 | 1 |
| `casa-unica-e-divida-no-banco` | história, sinônimo leigo | 1 | 3 | 1 |
| `fiador-do-primo` | história | 4 | 5 | 3 |
