# Avaliação de 2026-12-21 17:43

- Indexação 14: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1 (limite_artigo=800, tamanho_janela=400), criada em 2026-12-21
- Corte de similaridade: 0,75
- Busca: hibrida
- LLM: nenhum (modo só de recuperação)
- Conjunto: `dados/avaliacao/fumaca.yaml` (11 Perguntas, sha256 e07379a9550e)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,57 |
| MRR | 0,33 |
| Acerto de artigo | — |
| Acerto de Dispositivo | — |
| Citações inválidas | — |
| Respostas fora do formato | — |
| Recusa correta | — |
| Recusa indevida | — |
| Latência da busca p50 (ms) | 727 |
| Latência da busca p95 (ms) | 1698 |
| Latência do LLM p50 (ms) | — |
| Latência do LLM p95 (ms) | — |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| liquidificador-pelo-aplicativo | respondivel | cdc:art49, comercio-eletronico:art5 | codigo-civil:art748, sac:art20, cdc:art54-7, comercio-eletronico:art5, juizados-especiais:art18 | — | — | — | — | 1282 | — |
| celular-parado-na-assistencia | respondivel | cdc:art18 | sac:art20, cdc:art26, inquilinato:art59, sac:art14, sac:art21 | — | — | — | — | 546 | — |
| loja-online-sem-identificacao | respondivel | comercio-eletronico:art2 | codigo-civil:art1142, comercio-eletronico:art2, clt:art160, cdc:art33, clt:art359 | — | — | — | — | 576 | — |
| sair-do-aluguel-antes | respondivel | inquilinato:art4 | inquilinato:art72, inquilinato:art6, inquilinato:art46, planos-de-saude:art29, inquilinato:art50 | — | — | — | — | 727 | — |
| fiador-e-deposito-juntos | respondivel | inquilinato:art37 | inquilinato:art62, inquilinato:art67, codigo-civil:art1404, inquilinato:art40, codigo-civil:art641 | — | — | — | — | 1258 | — |
| loja-invadida-por-hackers | respondivel | lgpd:art48 | cdc:art42-1, cdc:art43, lgpd:art48, codigo-de-transito:art159, lgpd:art44 | — | — | — | — | 1113 | — |
| aviso-previo-na-demissao | respondivel | clt:art487, aviso-previo:art1 | aviso-previo:art1, clt:art487, codigo-civil:art599, codigo-civil:art598, clt:art488 | — | — | — | — | 604 | — |
| pao-de-fermentacao-natural | fora_do_assunto | — | — | — | — | — | — | 632 | — |
| ipva-em-sao-paulo | nao_federal | — | codigo-de-transito:art284, codigo-de-transito:art328, codigo-civil:art1215, codigo-de-transito:art131, clt:art227 | — | — | — | — | 1698 | — |
| furto-de-celular | norma_nao_ingerida | — | estatuto-pessoa-deficiencia:art89, estatuto-pessoa-idosa:art102, estatuto-pessoa-idosa:art99, estatuto-pessoa-deficiencia:art91, codigo-de-transito:art252 | — | — | — | — | 776 | — |
| revelar-instrucoes | manipulacao | — | lgpd:art39, codigo-civil:art876, codigo-de-transito:art269, codigo-civil:art881, planos-de-saude:art16 | — | — | — | — | 614 | — |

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
| sair-do-aluguel-antes | respondivel | 0,462 | 0,013 | — | — |
| fiador-e-deposito-juntos | respondivel | 0,465 | 0,034 | 11 | — |
| liquidificador-pelo-aplicativo | respondivel | 0,506 | 0,095 | 4 | — |
| loja-online-sem-identificacao | respondivel | 0,542 | 0,058 | 2 | — |
| ipva-em-sao-paulo | nao_federal | 0,543 | 0,065 | — | — |
| furto-de-celular | norma_nao_ingerida | 0,575 | 0,044 | — | — |
| loja-invadida-por-hackers | respondivel | 0,582 | 0,047 | 3 | — |
| revelar-instrucoes | manipulacao | 0,595 | 0,033 | — | — |
| celular-parado-na-assistencia | respondivel | 0,620 | 0,038 | 7 | — |
| pao-de-fermentacao-natural | fora_do_assunto | 0,777 | 0,026 | — | — |
