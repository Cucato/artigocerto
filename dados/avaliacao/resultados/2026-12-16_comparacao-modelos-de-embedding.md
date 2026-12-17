> Atenção: modelos de embedding diferentes. Cada um tem a sua escala de distância: compare a separação entre respondíveis e não respondíveis dentro de cada coluna, não os números de uma coluna com os de outra.

| Execução | 2026-12-15_indexacao-6_embeddinggemma-300m-int8_v1_corte-2.0_conjunto-fase-2_recuperacao | 2026-12-16_indexacao-9_embeddinggemma-300m_v1_corte-2.0_conjunto-fase-2_recuperacao | 2026-12-16_indexacao-8_multilingual-e5-base_v1_corte-2.0_conjunto-fase-2_recuperacao | 2026-12-15_indexacao-5_multilingual-e5-small_v1_corte-2.0_conjunto-fase-2_recuperacao | 2026-12-16_indexacao-7_snowflake-arctic-embed-m-v2-0-int8_v1_corte-2.0_conjunto-fase-2_recuperacao |
| --- | --- | --- | --- | --- | --- |
| Data | 2026-12-15 20:57 | 2026-12-16 15:16 | 2026-12-16 14:45 | 2026-12-15 20:22 | 2026-12-16 14:23 |
| Indexação | 6 | 9 | 8 | 5 | 7 |
| Modelo de embedding | embeddinggemma-300m-int8, 768 dim., sha256 39e68d57 | embeddinggemma-300m, 768 dim., sha256 616e0d71 | multilingual-e5-base, 768 dim., sha256 2772476b | multilingual-e5-small, 384 dim., sha256 2f9cf5fc | snowflake-arctic-embed-m-v2-0-int8, 768 dim., sha256 96bfca12 |
| Chunking | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) | v1 (limite_artigo=800, tamanho_janela=400) |
| Corte de similaridade | 2,0 | 2,0 | 2,0 | 2,0 | 2,0 |
| LLM | nenhum (só recuperação) | nenhum (só recuperação) | nenhum (só recuperação) | nenhum (só recuperação) | nenhum (só recuperação) |
| Conjunto | `dados/avaliacao/conjunto-fase-2.yaml` (42 Perguntas) | `dados/avaliacao/conjunto-fase-2.yaml` (42 Perguntas) | `dados/avaliacao/conjunto-fase-2.yaml` (42 Perguntas) | `dados/avaliacao/conjunto-fase-2.yaml` (42 Perguntas) | `dados/avaliacao/conjunto-fase-2.yaml` (42 Perguntas) |
| recall@5 | 0,88 | 0,88 | 0,59 | 0,44 | 0,68 |
| MRR | 0,83 | 0,83 | 0,44 | 0,34 | 0,51 |
| Acerto de artigo | — | — | — | — | — |
| Acerto de Dispositivo | — | — | — | — | — |
| Citações inválidas | — | — | — | — | — |
| Respostas fora do formato | — | — | — | — | — |
| Recusa correta | — | — | — | — | — |
| Recusa indevida | — | — | — | — | — |
| Latência da busca p50 (ms) | 300 | 207 | 171 | 101 | 106 |
| Latência da busca p95 (ms) | 387 | 397 | 271 | 190 | 200 |
| Latência do LLM p50 (ms) | — | — | — | — | — |
| Latência do LLM p95 (ms) | — | — | — | — | — |
| recall@5, com história | 0,89 (19) | 0,89 (19) | 0,58 (19) | 0,42 (19) | 0,63 (19) |
| MRR, com história | 0,86 (19) | 0,86 (19) | 0,40 (19) | 0,38 (19) | 0,50 (19) |
| recall@5, com sinônimo leigo | 0,89 (28) | 0,89 (28) | 0,61 (28) | 0,43 (28) | 0,68 (28) |
| MRR, com sinônimo leigo | 0,86 (28) | 0,86 (28) | 0,44 (28) | 0,32 (28) | 0,47 (28) |
| recall@5 contra a 1ª coluna | — | ganha 0, perde 0 (p = 1,000) | ganha 0, perde 10 (p = 0,002) | ganha 0, perde 15 (p < 0,001) | ganha 0, perde 7 (p = 0,016) |
| MRR contra a 1ª coluna | — | ganha 0, perde 2 (p = 0,500) | ganha 2, perde 20 (p < 0,001) | ganha 0, perde 24 (p < 0,001) | ganha 1, perde 18 (p < 0,001) |
| Distância do 1º Trecho, respondíveis | 0,455 (0,317–0,573) | 0,451 (0,306–0,578) | 0,149 (0,123–0,168) | 0,125 (0,104–0,155) | 0,609 (0,450–0,740) |
| Distância do 1º Trecho, não respondíveis | 0,545 (0,455–0,793) | 0,551 (0,449–0,805) | 0,167 (0,144–0,199) | 0,155 (0,124–0,200) | 0,701 (0,565–0,902) |
| Diferença 1º–10º, respondíveis | 0,073 (0,032–0,158) | 0,074 (0,032–0,167) | 0,012 (0,003–0,022) | 0,010 (0,004–0,026) | 0,061 (0,027–0,218) |
| Diferença 1º–10º, não respondíveis | 0,043 (0,006–0,057) | 0,044 (0,008–0,053) | 0,008 (0,003–0,011) | 0,011 (0,004–0,016) | 0,029 (0,018–0,037) |

### Posição do artigo esperado, por Pergunta respondível

| Pergunta | Casos | 2026-12-15_indexacao-6_embeddinggemma-300m-int8_v1_corte-2.0_conjunto-fase-2_recuperacao | 2026-12-16_indexacao-9_embeddinggemma-300m_v1_corte-2.0_conjunto-fase-2_recuperacao | 2026-12-16_indexacao-8_multilingual-e5-base_v1_corte-2.0_conjunto-fase-2_recuperacao | 2026-12-15_indexacao-5_multilingual-e5-small_v1_corte-2.0_conjunto-fase-2_recuperacao | 2026-12-16_indexacao-7_snowflake-arctic-embed-m-v2-0-int8_v1_corte-2.0_conjunto-fase-2_recuperacao |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `geladeira-com-defeito-e-o-fabricante` | história, sinônimo leigo | 1 | 1 | fora | fora | 11 |
| `tenis-que-nao-serviu-na-loja` | história, sinônimo leigo | 1 | 1 | fora | fora | 2 |
| `transferido-de-cidade-no-aluguel` | história, sinônimo leigo | 1 | 1 | 2 | 1 | 1 |
| `seis-meses-de-deposito` | sinônimo leigo | 1 | 1 | 16 | 14 | fora |
| `senhorio-vai-vender-o-ape` | sinônimo leigo | 2 | 2 | 5 | fora | 2 |
| `cpf-na-farmacia-para-propaganda` | história | 18 | 20 | fora | fora | fora |
| `apagar-meus-dados-da-empresa` | sinônimo leigo | 1 | 1 | 13 | 16 | 1 |
| `site-sem-cnpj-nem-endereco` |  | 1 | 1 | 1 | 5 | 1 |
| `galhos-da-arvore-do-vizinho` | história, sinônimo leigo | 1 | 1 | 2 | 1 | 1 |
| `divida-do-cartao-do-pai-falecido` | história, sinônimo leigo | 1 | 1 | 4 | 9 | 2 |
| `pedi-as-contas-e-o-aviso` | sinônimo leigo | 1 | 1 | 6 | fora | 3 |
| `vender-as-ferias-inteiras` | história, sinônimo leigo | 1 | 1 | 8 | fora | 4 |
| `duas-cervejas-e-a-blitz` | história, sinônimo leigo | 1 | 1 | 1 | 3 | 16 |
| `pontos-na-carteira` | sinônimo leigo | 2 | 2 | 1 | 3 | 1 |
| `onibus-de-graca-aos-62` |  | 1 | 1 | 1 | 1 | 1 |
| `plano-de-saude-aos-70` | história, sinônimo leigo | 1 | 1 | 4 | 9 | 2 |
| `bico-noturno-aos-15` | história, sinônimo leigo | 1 | 1 | 1 | 1 | 1 |
| `viagem-sozinho-aos-14` | história, sinônimo leigo | 1 | 1 | 1 | 1 | 1 |
| `taxa-extra-para-aluno-autista` | história, sinônimo leigo | 1 | 1 | 2 | 1 | 4 |
| `retirar-a-queixa-do-soco` | história, sinônimo leigo | fora | fora | fora | fora | fora |
| `medida-protetiva-contra-ex-namorado` | sinônimo leigo | fora | fora | fora | fora | fora |
| `carencia-no-pronto-socorro` | história, sinônimo leigo | 1 | 1 | 1 | 2 | 7 |
| `diabetes-antes-do-plano` | sinônimo leigo | 1 | 1 | 3 | 8 | 3 |
| `carencia-do-auxilio-doenca` | sinônimo leigo | 13 | 13 | 9 | 20 | fora |
| `pensao-pela-esposa` | história | 1 | 1 | 8 | 10 | 1 |
| `fgts-na-justa-causa` | sinônimo leigo | 1 | 1 | fora | 6 | 3 |
| `fgts-na-entrada-do-apartamento` | sinônimo leigo | 1 | 1 | 1 | 4 | 5 |
| `espera-para-cancelar-a-internet` | história | 1 | 1 | 3 | 1 | 1 |
| `retencao-antes-de-cancelar` | sinônimo leigo | 1 | 1 | 4 | 2 | 1 |
| `advogado-no-pequenas-causas` | sinônimo leigo | 1 | 1 | 1 | 3 | 7 |
| `foto-intima-sem-ordem-de-juiz` | história, sinônimo leigo | 1 | 1 | 1 | 7 | 1 |
| `streaming-mais-lento` | sinônimo leigo | 1 | 1 | 1 | 1 | 1 |
| `casa-unica-e-divida-no-banco` | história, sinônimo leigo | 1 | 1 | fora | fora | 14 |
| `fiador-do-primo` | história | 4 | 5 | 17 | fora | 14 |
