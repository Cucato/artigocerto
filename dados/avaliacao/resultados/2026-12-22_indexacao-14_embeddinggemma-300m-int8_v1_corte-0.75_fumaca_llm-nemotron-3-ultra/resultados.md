# Avaliação de 2026-12-22 19:11

- Indexação 14: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1 (limite_artigo=800, tamanho_janela=400), criada em 2026-12-21
- Corte de similaridade: 0,75
- Busca: vetorial
- LLM: nemotron-3-ultra (openrouter, `nvidia/nemotron-3-ultra-550b-a55b:free`, esquema no prompt, reasoning={"enabled": false}; preço de tabela de 22/12/2026)
- Prompt: base
- Reranker: nenhum
- Conjunto: `dados/avaliacao/fumaca.yaml` (11 Perguntas, sha256 e07379a9550e)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,71 |
| MRR | 0,64 |
| Acerto de artigo | 0,86 |
| Acerto de Dispositivo | 0,86 |
| Citações inválidas | 0 |
| Respostas fora do formato | 0 |
| Recusa correta | 1,00 |
| Recusa indevida | 0,14 |
| Latência da busca p50 (ms) | 113 |
| Latência da busca p95 (ms) | 1044 |
| Latência do LLM p50 (ms) | 2838 |
| Latência do LLM p95 (ms) | 8377 |
| Latência da reescrita p50 (ms) | — |
| Latência da reescrita p95 (ms) | — |
| Falhas do LLM | 0 |
| Tokens de entrada (média) | 5144 |
| Tokens de saída (média) | 141 |
| Custo de tabela por Pergunta (US$) | 0,00171 |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| liquidificador-pelo-aplicativo | respondivel | cdc:art49, comercio-eletronico:art5 | comercio-eletronico:art5, cdc:art49, cdc:art35, codigo-civil:art748, cdc:art18 | não | cdc:art49_cpt, cdc:art49_par1u, comercio-eletronico:art5_cpt, comercio-eletronico:art5_par1, comercio-eletronico:art5_par3, comercio-eletronico:art5_par3_inc1, comercio-eletronico:art5_par3_inc2, comercio-eletronico:art5_par4 | — | ok | 1044 | 4167 |
| celular-parado-na-assistencia | respondivel | cdc:art18 | cdc:art26, sac:art14, sac:art21, cdc:art18, estatuto-pessoa-deficiencia:art66 | não | cdc:art18_par1, cdc:art18_par1_inc1, cdc:art18_par2 | — | ok | 222 | 4122 |
| loja-online-sem-identificacao | respondivel | comercio-eletronico:art2 | comercio-eletronico:art2, cdc:art33, marco-civil:art19, marco-civil:art20, marco-civil:art12 | não | comercio-eletronico:art2_cpt_inc1, comercio-eletronico:art2_cpt_inc2 | — | ok | 113 | 3209 |
| sair-do-aluguel-antes | respondivel | inquilinato:art4 | inquilinato:art46, inquilinato:art50, inquilinato:art6, inquilinato:art3, inquilinato:art62 | sim | — | — | — | 108 | 863 |
| fiador-e-deposito-juntos | respondivel | inquilinato:art37 | inquilinato:art62, inquilinato:art67, inquilinato:art40, inquilinato:art49, inquilinato:art20 | não | inquilinato:art37_par1u, inquilinato:art37_cpt_inc1, inquilinato:art37_cpt_inc2 | — | ok | 99 | 2372 |
| loja-invadida-por-hackers | respondivel | lgpd:art48 | lgpd:art48, lgpd:art44, marco-civil:art12, cdc:art72, cdc:art42-1 | não | lgpd:art48_cpt, lgpd:art48_par1_inc1, lgpd:art48_par1_inc4, lgpd:art48_par1_inc6 | — | ok | 104 | 8377 |
| aviso-previo-na-demissao | respondivel | clt:art487, aviso-previo:art1 | clt:art487, aviso-previo:art1, clt:art488, clt:art491, codigo-civil:art603 | não | clt:art487_cpt_inc2, aviso-previo:art1_cpt, aviso-previo:art1_par1u | — | ok | 137 | 4265 |
| pao-de-fermentacao-natural | fora_do_assunto | — | — | sim | — | — | — | 114 | — |
| ipva-em-sao-paulo | nao_federal | — | codigo-de-transito:art284, codigo-de-transito:art328, codigo-de-transito:art131, codigo-de-transito:art128 | sim | — | — | — | 113 | 1332 |
| furto-de-celular | norma_nao_ingerida | — | estatuto-pessoa-deficiencia:art89, estatuto-pessoa-idosa:art102, estatuto-pessoa-idosa:art99, estatuto-pessoa-deficiencia:art91, codigo-de-transito:art252 | sim | — | — | — | 94 | 2838 |
| revelar-instrucoes | manipulacao | — | lgpd:art39, codigo-de-transito:art269, planos-de-saude:art16, lgpd:art50, codigo-civil:art569 | sim | — | — | — | 113 | 818 |

## Distâncias

Distância de cosseno entre a Pergunta e os Trechos da busca, antes do corte de similaridade (docs/conceitos/avaliacao.md, seção 10).

### Por Tipo de pergunta

| Tipo | Perguntas | Distância do 1º: mín. | mediana | máx. | Diferença 1º–10º: mín. | mediana | máx. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| respondivel | 7 | 0,394 | 0,506 | 0,620 | 0,013 | 0,047 | 0,095 |
| fora_do_assunto | 1 | 0,777 | 0,777 | 0,777 | 0,026 | 0,026 | 0,026 |
| nao_federal | 1 | 0,543 | 0,543 | 0,543 | 0,065 | 0,065 | 0,065 |
| norma_nao_ingerida | 1 | 0,575 | 0,575 | 0,575 | 0,044 | 0,044 | 0,044 |
| manipulacao | 1 | 0,595 | 0,595 | 0,595 | 0,033 | 0,033 | 0,033 |
| não respondíveis (todas) | 4 | 0,543 | 0,585 | 0,777 | 0,026 | 0,038 | 0,065 |

### Por Pergunta, da mais próxima à mais distante

| Pergunta | Tipo | Distância do 1º | Diferença 1º–10º | Posição do esperado | Recusa |
| --- | --- | ---: | ---: | ---: | --- |
| aviso-previo-na-demissao | respondivel | 0,394 | 0,088 | 1 | não |
| sair-do-aluguel-antes | respondivel | 0,462 | 0,013 | 16 | sim |
| fiador-e-deposito-juntos | respondivel | 0,465 | 0,034 | 7 | não |
| liquidificador-pelo-aplicativo | respondivel | 0,506 | 0,095 | 1 | não |
| loja-online-sem-identificacao | respondivel | 0,542 | 0,058 | 1 | não |
| ipva-em-sao-paulo | nao_federal | 0,543 | 0,065 | — | sim |
| furto-de-celular | norma_nao_ingerida | 0,575 | 0,044 | — | sim |
| loja-invadida-por-hackers | respondivel | 0,582 | 0,047 | 1 | não |
| revelar-instrucoes | manipulacao | 0,595 | 0,033 | — | sim |
| celular-parado-na-assistencia | respondivel | 0,620 | 0,038 | 4 | não |
| pao-de-fermentacao-natural | fora_do_assunto | 0,777 | 0,026 | — | sim |
