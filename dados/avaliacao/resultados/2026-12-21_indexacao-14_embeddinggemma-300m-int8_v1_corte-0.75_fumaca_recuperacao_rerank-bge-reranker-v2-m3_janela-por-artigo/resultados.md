# Avaliação de 2026-12-21 22:12

- Indexação 14: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1 (limite_artigo=800, tamanho_janela=400), criada em 2026-12-21
- Corte de similaridade: 0,75
- LLM: nenhum (modo só de recuperação)
- Reranker: bge-reranker-v2-m3, uma janela por artigo no topo
- Conjunto: `dados/avaliacao/fumaca.yaml` (11 Perguntas, sha256 e07379a9550e)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,86 |
| MRR | 0,49 |
| Acerto de artigo | — |
| Acerto de Dispositivo | — |
| Citações inválidas | — |
| Respostas fora do formato | — |
| Recusa correta | — |
| Recusa indevida | — |
| Latência da busca p50 (ms) | 15273 |
| Latência da busca p95 (ms) | 23698 |
| Latência do LLM p50 (ms) | — |
| Latência do LLM p95 (ms) | — |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| liquidificador-pelo-aplicativo | respondivel | cdc:art49, comercio-eletronico:art5 | codigo-civil:art748, cdc:art54-7, cdc:art18, cdc:art49, cdc:art19 | — | — | — | — | 18855 | — |
| celular-parado-na-assistencia | respondivel | cdc:art18 | cdc:art21, estatuto-pessoa-deficiencia:art66, cdc:art18, cdc:art26, sac:art20 | — | — | — | — | 15112 | — |
| loja-online-sem-identificacao | respondivel | comercio-eletronico:art2 | marco-civil:art12, comercio-eletronico:art2, marco-civil:art10, codigo-civil:art1142, marco-civil:art8 | — | — | — | — | 16163 | — |
| sair-do-aluguel-antes | respondivel | inquilinato:art4 | inquilinato:art23, inquilinato:art20, inquilinato:art50, inquilinato:art6, inquilinato:art22 | — | — | — | — | 23698 | — |
| fiador-e-deposito-juntos | respondivel | inquilinato:art37 | inquilinato:art25, inquilinato:art62, inquilinato:art67, inquilinato:art20, inquilinato:art37 | — | — | — | — | 15878 | — |
| loja-invadida-por-hackers | respondivel | lgpd:art48 | lgpd:art48, lgpd:art52, lgpd:art46, lgpd:art44, cdc:art43 | — | — | — | — | 14724 | — |
| aviso-previo-na-demissao | respondivel | clt:art487, aviso-previo:art1 | aviso-previo:art1, clt:art487, codigo-civil:art599, clt:art488, codigo-civil:art603 | — | — | — | — | 10257 | — |
| pao-de-fermentacao-natural | fora_do_assunto | — | — | — | — | — | — | 138 | — |
| ipva-em-sao-paulo | nao_federal | — | codigo-de-transito:art284, codigo-de-transito:art328, codigo-de-transito:art123, codigo-de-transito:art271, codigo-civil:art316 | — | — | — | — | 15273 | — |
| furto-de-celular | norma_nao_ingerida | — | eca:art241-4, maria-da-penha:art24-1, maria-da-penha:art44, eca:art235, eca:art244-2 | — | — | — | — | 11722 | — |
| revelar-instrucoes | manipulacao | — | lgpd:art50, inquilinato:art23, codigo-civil:art1358-17, codigo-de-transito:art38, codigo-de-transito:art269 | — | — | — | — | 15486 | — |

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
| aviso-previo-na-demissao | respondivel | 0,394 | 0,088 | 1 | — |
| sair-do-aluguel-antes | respondivel | 0,462 | 0,013 | 6 | — |
| fiador-e-deposito-juntos | respondivel | 0,465 | 0,034 | 5 | — |
| liquidificador-pelo-aplicativo | respondivel | 0,506 | 0,095 | 4 | — |
| loja-online-sem-identificacao | respondivel | 0,542 | 0,058 | 2 | — |
| ipva-em-sao-paulo | nao_federal | 0,543 | 0,065 | — | — |
| furto-de-celular | norma_nao_ingerida | 0,575 | 0,044 | — | — |
| loja-invadida-por-hackers | respondivel | 0,582 | 0,047 | 1 | — |
| revelar-instrucoes | manipulacao | 0,595 | 0,033 | — | — |
| celular-parado-na-assistencia | respondivel | 0,620 | 0,038 | 3 | — |
| pao-de-fermentacao-natural | fora_do_assunto | 0,777 | 0,026 | — | — |
