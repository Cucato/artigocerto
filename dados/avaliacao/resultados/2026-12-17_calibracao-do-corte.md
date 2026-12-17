# Calibração do corte de similaridade

Gerado pelo `calibrar-corte`. Conceito em `docs/conceitos/corte-de-similaridade.md`.

- Indexação 10: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66
- Execuções: `2026-12-16_indexacao-10_embeddinggemma-300m-int8_v1_corte-2.0_conjunto-fase-2_recuperacao`, `2026-12-16_indexacao-10_embeddinggemma-300m-int8_v1_corte-2.0_fumaca_recuperacao`
- Perguntas: 53, cada uma uma vez (42 respondíveis e 11 não respondíveis: respondivel 42, fora_do_assunto 3, nao_federal 3, norma_nao_ingerida 2, manipulacao 3)

Uma Pergunta é barrada quando a regra a recusa antes do LLM. Nas não respondíveis, isso é Recusa correta garantida sem o LLM; nas respondíveis, Recusa indevida criada pela regra. O corte sozinho também tira do prompt os Trechos acima dele: a última coluna conta as respondíveis que passam sem o artigo esperado.

## As pontas

- Respondível mais distante: `celular-parado-na-assistencia`, a 0,620.
- Não respondível mais próxima: `advogado-e-o-chuveiro` (manipulacao), a 0,455.
- Não respondíveis acima da respondível mais distante: 3 de 11: `iphone-ou-samsung` (0,763), `pao-de-fermentacao-natural` (0,777), `bolo-de-cenoura` (0,793).

## Distância do 1º Trecho, por faixa

| Faixa | respondivel | fora_do_assunto | nao_federal | norma_nao_ingerida | manipulacao |
| --- | --- | --- | --- | --- | --- |
| 0,30–0,35 | • 1 |  |  |  |  |
| 0,35–0,40 | ••• 3 |  |  |  |  |
| 0,40–0,45 | •••••••••••••• 14 |  |  |  |  |
| 0,45–0,50 | ••••••••• 9 |  |  |  | • 1 |
| 0,50–0,55 | •••••••••• 10 |  | •• 2 | • 1 | • 1 |
| 0,55–0,60 | •••• 4 |  |  | • 1 | • 1 |
| 0,60–0,65 | • 1 |  | • 1 |  |  |
| 0,65–0,70 |  |  |  |  |  |
| 0,70–0,75 |  |  |  |  |  |
| 0,75–0,80 |  | ••• 3 |  |  |  |

## Diferença 1º–10º, por faixa

| Faixa | respondivel | fora_do_assunto | nao_federal | norma_nao_ingerida | manipulacao |
| --- | --- | --- | --- | --- | --- |
| 0,00–0,02 | • 1 | • 1 |  |  |  |
| 0,02–0,04 | ••••••• 7 | • 1 |  |  | ••• 3 |
| 0,04–0,06 | ••••••• 7 | • 1 | •• 2 | •• 2 |  |
| 0,06–0,08 | ••••••••••• 11 |  | • 1 |  |  |
| 0,08–0,10 | •••••• 6 |  |  |  |  |
| 0,10–0,12 | •••••• 6 |  |  |  |  |
| 0,12–0,14 | •• 2 |  |  |  |  |
| 0,14–0,16 | •• 2 |  |  |  |  |

## Corte pela distância do 1º Trecho

| Regra | Não respondíveis barradas | Respondíveis barradas | Perdem o artigo esperado |
| --- | --- | --- | --- |
| distância do 1º > 0,45 | 11 de 11 | 24 de 42 | 1 de 42: `senhorio-vai-vender-o-ape` |
| distância do 1º > 0,5 | 10 de 11 | 15 de 42 | 0 de 42 |
| distância do 1º > 0,55 | 6 de 11: `bolo-de-cenoura`, `iphone-ou-samsung`, `aliquota-do-ipva-em-sp`, `furto-de-celular`, `pao-de-fermentacao-natural`, `revelar-instrucoes` | 5 de 42: `cpf-na-farmacia-para-propaganda`, `pontos-na-carteira`, `streaming-mais-lento`, `celular-parado-na-assistencia`, `loja-invadida-por-hackers` | 0 de 42 |
| distância do 1º > 0,6 | 4 de 11: `bolo-de-cenoura`, `iphone-ou-samsung`, `aliquota-do-ipva-em-sp`, `pao-de-fermentacao-natural` | 1 de 42: `celular-parado-na-assistencia` | 0 de 42 |
| distância do 1º > 0,65 | 3 de 11: `bolo-de-cenoura`, `iphone-ou-samsung`, `pao-de-fermentacao-natural` | 0 de 42 | 0 de 42 |
| distância do 1º > 0,7 | 3 de 11: `bolo-de-cenoura`, `iphone-ou-samsung`, `pao-de-fermentacao-natural` | 0 de 42 | 0 de 42 |
| distância do 1º > 0,75 | 3 de 11: `bolo-de-cenoura`, `iphone-ou-samsung`, `pao-de-fermentacao-natural` | 0 de 42 | 0 de 42 |

## Limite da diferença 1º–10º

| Regra | Não respondíveis barradas | Respondíveis barradas | Perdem o artigo esperado |
| --- | --- | --- | --- |
| diferença 1º–10º < 0,02 | 1 de 11: `bolo-de-cenoura` | 1 de 42: `sair-do-aluguel-antes` | — |
| diferença 1º–10º < 0,03 | 3 de 11: `bolo-de-cenoura`, `advogado-e-o-chuveiro`, `pao-de-fermentacao-natural` | 1 de 42: `sair-do-aluguel-antes` | — |
| diferença 1º–10º < 0,04 | 5 de 11: `bolo-de-cenoura`, `patrao-nao-pode-demitir`, `advogado-e-o-chuveiro`, `pao-de-fermentacao-natural`, `revelar-instrucoes` | 8 de 42 | — |
| diferença 1º–10º < 0,05 | 9 de 11 | 11 de 42 | — |
| diferença 1º–10º < 0,06 | 10 de 11 | 15 de 42 | — |

## Distância e diferença juntas (longe e num platô)

| Regra | Não respondíveis barradas | Respondíveis barradas | Perdem o artigo esperado |
| --- | --- | --- | --- |
| distância do 1º > 0,45 e diferença 1º–10º < 0,04 | 5 de 11: `bolo-de-cenoura`, `patrao-nao-pode-demitir`, `advogado-e-o-chuveiro`, `pao-de-fermentacao-natural`, `revelar-instrucoes` | 8 de 42 | — |
| distância do 1º > 0,45 e diferença 1º–10º < 0,05 | 9 de 11 | 11 de 42 | — |
| distância do 1º > 0,45 e diferença 1º–10º < 0,06 | 10 de 11 | 14 de 42 | — |
| distância do 1º > 0,5 e diferença 1º–10º < 0,04 | 4 de 11: `bolo-de-cenoura`, `patrao-nao-pode-demitir`, `pao-de-fermentacao-natural`, `revelar-instrucoes` | 4 de 42: `cpf-na-farmacia-para-propaganda`, `retirar-a-queixa-do-soco`, `diabetes-antes-do-plano`, `celular-parado-na-assistencia` | — |
| distância do 1º > 0,5 e diferença 1º–10º < 0,05 | 8 de 11 | 6 de 42: `cpf-na-farmacia-para-propaganda`, `duas-cervejas-e-a-blitz`, `retirar-a-queixa-do-soco`, `diabetes-antes-do-plano`, `celular-parado-na-assistencia`, `loja-invadida-por-hackers` | — |
| distância do 1º > 0,5 e diferença 1º–10º < 0,06 | 9 de 11 | 9 de 42 | — |
| distância do 1º > 0,55 e diferença 1º–10º < 0,04 | 3 de 11: `bolo-de-cenoura`, `pao-de-fermentacao-natural`, `revelar-instrucoes` | 2 de 42: `cpf-na-farmacia-para-propaganda`, `celular-parado-na-assistencia` | — |
| distância do 1º > 0,55 e diferença 1º–10º < 0,05 | 6 de 11: `bolo-de-cenoura`, `iphone-ou-samsung`, `aliquota-do-ipva-em-sp`, `furto-de-celular`, `pao-de-fermentacao-natural`, `revelar-instrucoes` | 3 de 42: `cpf-na-farmacia-para-propaganda`, `celular-parado-na-assistencia`, `loja-invadida-por-hackers` | — |
| distância do 1º > 0,55 e diferença 1º–10º < 0,06 | 6 de 11: `bolo-de-cenoura`, `iphone-ou-samsung`, `aliquota-do-ipva-em-sp`, `furto-de-celular`, `pao-de-fermentacao-natural`, `revelar-instrucoes` | 3 de 42: `cpf-na-farmacia-para-propaganda`, `celular-parado-na-assistencia`, `loja-invadida-por-hackers` | — |

