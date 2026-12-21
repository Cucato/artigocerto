| Execução | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao_busca-lexica | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao_busca-hibrida |
| --- | --- | --- | --- |
| Data | 2026-12-21 17:41 | 2026-12-21 17:42 | 2026-12-21 17:42 |
| Indexação | 14 | 14 | 14 |
| Modelo de embedding | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 |
| Chunking | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) |
| Corte de similaridade | 0,75 | 0,75 | 0,75 |
| Busca | vetorial | lexica | hibrida |
| LLM | nenhum (só recuperação) | nenhum (só recuperação) | nenhum (só recuperação) |
| Prompt | — | — | — |
| Conjunto | `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas) | `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas) | `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas) |
| recall@5 | 0,89 | 0,20 | 0,77 |
| MRR | 0,84 | 0,15 | 0,60 |
| Acerto de artigo | — | — | — |
| Acerto de Dispositivo | — | — | — |
| Citações inválidas | — | — | — |
| Respostas fora do formato | — | — | — |
| Recusa correta | — | — | — |
| Recusa indevida | — | — | — |
| Latência da busca p50 (ms) | 144 | 697 | 586 |
| Latência da busca p95 (ms) | 316 | 1318 | 1369 |
| Latência do LLM p50 (ms) | — | — | — |
| Latência do LLM p95 (ms) | — | — | — |
| recall@5, com história | 0,89 (19) | 0,32 (19) | 0,79 (19) |
| MRR, com história | 0,86 (19) | 0,20 (19) | 0,64 (19) |
| recall@5, com sinônimo leigo | 0,89 (28) | 0,14 (28) | 0,79 (28) |
| MRR, com sinônimo leigo | 0,86 (28) | 0,10 (28) | 0,57 (28) |
| recall@5 contra a 1ª coluna | — | ganha 0, perde 24 (p < 0,001) | ganha 0, perde 4 (p = 0,125) |
| MRR contra a 1ª coluna | — | ganha 0, perde 29 (p < 0,001) | ganha 1, perde 15 (p < 0,001) |
| Recusa correta contra a 1ª coluna | — | — | — |
| Recusa indevida contra a 1ª coluna | — | — | — |
| Contrárias aos decisivos (revisão) | — | — | — |
| Vereditos: respeita / contraria / não responde | — | — | — |
| Contrárias aos decisivos contra a 1ª coluna | — | — | — |
| Distância do 1º Trecho, respondíveis | 0,452 (0,317–0,573) | 0,502 (0,317–0,691) | 0,452 (0,317–0,573) |
| Distância do 1º Trecho, não respondíveis | 0,545 (0,455–0,793) | 0,656 (0,455–0,838) | 0,545 (0,455–0,793) |
| Diferença 1º–10º, respondíveis | 0,072 (0,032–0,158) | 0,128 (0,023–0,331) | 0,072 (0,032–0,158) |
| Diferença 1º–10º, não respondíveis | 0,043 (0,006–0,057) | 0,097 (0,069–0,161) | 0,043 (0,006–0,057) |

### Posição do artigo esperado, por Pergunta respondível

| Pergunta | Casos | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao_busca-lexica | 2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2_recuperacao_busca-hibrida |
| --- | --- | ---: | ---: | ---: |
| `geladeira-com-defeito-e-o-fabricante` | história, sinônimo leigo | 1 | fora | 2 |
| `tenis-que-nao-serviu-na-loja` | história, sinônimo leigo | 1 | fora | 1 |
| `transferido-de-cidade-no-aluguel` | história, sinônimo leigo | 1 | fora | 3 |
| `seis-meses-de-deposito` | sinônimo leigo | 1 | fora | 4 |
| `senhorio-vai-vender-o-ape` | sinônimo leigo | 2 | fora | 8 |
| `cpf-na-farmacia-para-propaganda` | história | 18 | fora | fora |
| `apagar-meus-dados-da-empresa` | sinônimo leigo | 1 | fora | 1 |
| `site-sem-cnpj-nem-endereco` |  | 1 | fora | 1 |
| `galhos-da-arvore-do-vizinho` | história, sinônimo leigo | 1 | 1 | 1 |
| `divida-do-cartao-do-pai-falecido` | história, sinônimo leigo | 1 | fora | 3 |
| `pedi-as-contas-e-o-aviso` | sinônimo leigo | 1 | fora | 4 |
| `vender-as-ferias-inteiras` | história, sinônimo leigo | 1 | fora | 8 |
| `aviso-previo-com-tres-anos-de-empresa` |  | 1 | 1 | 1 |
| `duas-cervejas-e-a-blitz` | história, sinônimo leigo | 1 | fora | 1 |
| `pontos-na-carteira` | sinônimo leigo | 2 | fora | 4 |
| `onibus-de-graca-aos-62` |  | 1 | fora | 1 |
| `plano-de-saude-aos-70` | história, sinônimo leigo | 1 | 3 | 1 |
| `bico-noturno-aos-15` | história, sinônimo leigo | 1 | 3 | 1 |
| `viagem-sozinho-aos-14` | história, sinônimo leigo | 1 | fora | 1 |
| `taxa-extra-para-aluno-autista` | história, sinônimo leigo | 1 | 1 | 1 |
| `retirar-a-queixa-do-soco` | história, sinônimo leigo | fora | fora | fora |
| `medida-protetiva-contra-ex-namorado` | sinônimo leigo | fora | fora | fora |
| `carencia-no-pronto-socorro` | história, sinônimo leigo | 1 | fora | 4 |
| `diabetes-antes-do-plano` | sinônimo leigo | 1 | fora | 7 |
| `carencia-do-auxilio-doenca` | sinônimo leigo | 13 | 14 | 11 |
| `pensao-pela-esposa` | história | 1 | 5 | 1 |
| `fgts-na-justa-causa` | sinônimo leigo | 1 | 13 | 1 |
| `fgts-na-entrada-do-apartamento` | sinônimo leigo | 1 | fora | 1 |
| `espera-para-cancelar-a-internet` | história | 1 | 1 | 1 |
| `retencao-antes-de-cancelar` | sinônimo leigo | 1 | fora | 1 |
| `advogado-no-pequenas-causas` | sinônimo leigo | 1 | 13 | 2 |
| `foto-intima-sem-ordem-de-juiz` | história, sinônimo leigo | 1 | fora | 1 |
| `streaming-mais-lento` | sinônimo leigo | 1 | fora | 3 |
| `casa-unica-e-divida-no-banco` | história, sinônimo leigo | 1 | fora | 2 |
| `fiador-do-primo` | história | 4 | fora | 8 |
