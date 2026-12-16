| Execução | 2026-12-16_indexacao-10_embeddinggemma-300m-int8_v1_corte-2.0_conjunto-fase-2_recuperacao | 2026-12-16_indexacao-11_embeddinggemma-300m-int8_v1-sem-cabecalho_corte-2.0_conjunto-fase-2_recuperacao | 2026-12-16_indexacao-13_embeddinggemma-300m-int8_ingenuo_corte-2.0_conjunto-fase-2_recuperacao |
| --- | --- | --- | --- |
| Data | 2026-12-16 16:42 | 2026-12-16 16:43 | 2026-12-16 17:25 |
| Indexação | 10 | 11 | 13 |
| Modelo de embedding | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 |
| Chunking | v1 (limite_artigo=800, tamanho_janela=400) | v1-sem-cabecalho (limite_artigo=800, tamanho_janela=400) | ingenuo (sobreposicao=50, tamanho_janela=200) |
| Corte de similaridade | 2,0 | 2,0 | 2,0 |
| LLM | nenhum (só recuperação) | nenhum (só recuperação) | nenhum (só recuperação) |
| Conjunto | `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas) | `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas) | `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas) |
| recall@5 | 0,89 | 0,86 | 0,89 |
| MRR | 0,84 | 0,81 | 0,69 |
| Acerto de artigo | — | — | — |
| Acerto de Dispositivo | — | — | — |
| Citações inválidas | — | — | — |
| Respostas fora do formato | — | — | — |
| Recusa correta | — | — | — |
| Recusa indevida | — | — | — |
| Latência da busca p50 (ms) | 305 | 325 | 499 |
| Latência da busca p95 (ms) | 587 | 462 | 1000 |
| Latência do LLM p50 (ms) | — | — | — |
| Latência do LLM p95 (ms) | — | — | — |
| recall@5, com história | 0,89 (19) | 0,84 (19) | 0,89 (19) |
| MRR, com história | 0,86 (19) | 0,80 (19) | 0,74 (19) |
| recall@5, com sinônimo leigo | 0,89 (28) | 0,86 (28) | 0,89 (28) |
| MRR, com sinônimo leigo | 0,86 (28) | 0,82 (28) | 0,68 (28) |
| recall@5 contra a 1ª coluna | — | ganha 0, perde 1 (p = 1,000) | ganha 1, perde 1 (p = 1,000) |
| MRR contra a 1ª coluna | — | ganha 2, perde 4 (p = 0,688) | ganha 4, perde 11 (p = 0,118) |
| Distância do 1º Trecho, respondíveis | 0,452 (0,317–0,573) | 0,448 (0,319–0,596) | 0,452 (0,370–0,624) |
| Distância do 1º Trecho, não respondíveis | 0,545 (0,455–0,793) | 0,536 (0,473–0,802) | 0,533 (0,473–0,804) |
| Diferença 1º–10º, respondíveis | 0,072 (0,032–0,158) | 0,086 (0,034–0,193) | 0,066 (0,015–0,170) |
| Diferença 1º–10º, não respondíveis | 0,043 (0,006–0,057) | 0,045 (0,020–0,099) | 0,028 (0,016–0,066) |

### Posição do artigo esperado, por Pergunta respondível

| Pergunta | Casos | 2026-12-16_indexacao-10_embeddinggemma-300m-int8_v1_corte-2.0_conjunto-fase-2_recuperacao | 2026-12-16_indexacao-11_embeddinggemma-300m-int8_v1-sem-cabecalho_corte-2.0_conjunto-fase-2_recuperacao | 2026-12-16_indexacao-13_embeddinggemma-300m-int8_ingenuo_corte-2.0_conjunto-fase-2_recuperacao |
| --- | --- | ---: | ---: | ---: |
| `geladeira-com-defeito-e-o-fabricante` | história, sinônimo leigo | 1 | 1 | 3 |
| `tenis-que-nao-serviu-na-loja` | história, sinônimo leigo | 1 | 1 | 1 |
| `transferido-de-cidade-no-aluguel` | história, sinônimo leigo | 1 | 1 | 1 |
| `seis-meses-de-deposito` | sinônimo leigo | 1 | 1 | 3 |
| `senhorio-vai-vender-o-ape` | sinônimo leigo | 2 | 1 | 5 |
| `cpf-na-farmacia-para-propaganda` | história | 18 | fora | 16 |
| `apagar-meus-dados-da-empresa` | sinônimo leigo | 1 | 1 | 1 |
| `site-sem-cnpj-nem-endereco` |  | 1 | 1 | 1 |
| `galhos-da-arvore-do-vizinho` | história, sinônimo leigo | 1 | 1 | 1 |
| `divida-do-cartao-do-pai-falecido` | história, sinônimo leigo | 1 | 1 | 2 |
| `pedi-as-contas-e-o-aviso` | sinônimo leigo | 1 | 1 | 1 |
| `vender-as-ferias-inteiras` | história, sinônimo leigo | 1 | 1 | 1 |
| `aviso-previo-com-tres-anos-de-empresa` |  | 1 | 1 | 2 |
| `duas-cervejas-e-a-blitz` | história, sinônimo leigo | 1 | 1 | 1 |
| `pontos-na-carteira` | sinônimo leigo | 2 | 2 | 1 |
| `onibus-de-graca-aos-62` |  | 1 | 1 | 1 |
| `plano-de-saude-aos-70` | história, sinônimo leigo | 1 | 1 | 1 |
| `bico-noturno-aos-15` | história, sinônimo leigo | 1 | 1 | 1 |
| `viagem-sozinho-aos-14` | história, sinônimo leigo | 1 | 1 | 1 |
| `taxa-extra-para-aluno-autista` | história, sinônimo leigo | 1 | 19 | 3 |
| `retirar-a-queixa-do-soco` | história, sinônimo leigo | fora | fora | fora |
| `medida-protetiva-contra-ex-namorado` | sinônimo leigo | fora | fora | fora |
| `carencia-no-pronto-socorro` | história, sinônimo leigo | 1 | 1 | 4 |
| `diabetes-antes-do-plano` | sinônimo leigo | 1 | 3 | 10 |
| `carencia-do-auxilio-doenca` | sinônimo leigo | 13 | 9 | 4 |
| `pensao-pela-esposa` | história | 1 | 1 | 2 |
| `fgts-na-justa-causa` | sinônimo leigo | 1 | 1 | 4 |
| `fgts-na-entrada-do-apartamento` | sinônimo leigo | 1 | 1 | 1 |
| `espera-para-cancelar-a-internet` | história | 1 | 1 | 1 |
| `retencao-antes-de-cancelar` | sinônimo leigo | 1 | 1 | 1 |
| `advogado-no-pequenas-causas` | sinônimo leigo | 1 | 1 | 2 |
| `foto-intima-sem-ordem-de-juiz` | história, sinônimo leigo | 1 | 1 | 1 |
| `streaming-mais-lento` | sinônimo leigo | 1 | 1 | 1 |
| `casa-unica-e-divida-no-banco` | história, sinônimo leigo | 1 | 1 | 1 |
| `fiador-do-primo` | história | 4 | 5 | 1 |
