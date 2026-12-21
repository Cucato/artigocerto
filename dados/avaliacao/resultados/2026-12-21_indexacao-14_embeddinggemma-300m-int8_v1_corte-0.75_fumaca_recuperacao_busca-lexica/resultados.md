# Avaliação de 2026-12-21 17:43

- Indexação 14: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1 (limite_artigo=800, tamanho_janela=400), criada em 2026-12-21
- Corte de similaridade: 0,75
- Busca: lexica
- LLM: nenhum (modo só de recuperação)
- Conjunto: `dados/avaliacao/fumaca.yaml` (11 Perguntas, sha256 e07379a9550e)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,14 |
| MRR | 0,14 |
| Acerto de artigo | — |
| Acerto de Dispositivo | — |
| Citações inválidas | — |
| Respostas fora do formato | — |
| Recusa correta | — |
| Recusa indevida | — |
| Latência da busca p50 (ms) | 668 |
| Latência da busca p95 (ms) | 1489 |
| Latência do LLM p50 (ms) | — |
| Latência do LLM p95 (ms) | — |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| liquidificador-pelo-aplicativo | respondivel | cdc:art49, comercio-eletronico:art5 | juizados-especiais:art18, marco-civil:art23, sac:art20, codigo-civil:art748, marco-civil:art21 | — | — | — | — | 1489 | — |
| celular-parado-na-assistencia | respondivel | cdc:art18 | inquilinato:art59, inquilinato:art47, inquilinato:art72, sac:art20, planos-de-saude:art30 | — | — | — | — | 1266 | — |
| loja-online-sem-identificacao | respondivel | comercio-eletronico:art2 | clt:art160, clt:art359, clt:art651, clt:art842, clt:art389 | — | — | — | — | 821 | — |
| sair-do-aluguel-antes | respondivel | inquilinato:art4 | planos-de-saude:art29, codigo-de-transito:art123, inquilinato:art72, clt:art452-1, codigo-civil:art1415 | — | — | — | — | 589 | — |
| fiador-e-deposito-juntos | respondivel | inquilinato:art37 | inquilinato:art62, codigo-civil:art1404, codigo-civil:art641, inquilinato:art67, codigo-civil:art1488 | — | — | — | — | 668 | — |
| loja-invadida-por-hackers | respondivel | lgpd:art48 | codigo-de-transito:art159, cdc:art42-1, cdc:art43, codigo-civil:art148 | — | — | — | — | 557 | — |
| aviso-previo-na-demissao | respondivel | clt:art487, aviso-previo:art1 | aviso-previo:art1, codigo-civil:art598, codigo-civil:art1148, codigo-civil:art1029, clt:art614 | — | — | — | — | 555 | — |
| pao-de-fermentacao-natural | fora_do_assunto | — | — | — | — | — | — | 687 | — |
| ipva-em-sao-paulo | nao_federal | — | codigo-civil:art1215, clt:art227, clt:art452-1, codigo-civil:art811, codigo-civil:art1219 | — | — | — | — | 822 | — |
| furto-de-celular | norma_nao_ingerida | — | clt:art119, estatuto-pessoa-deficiencia:art75, codigo-de-transito:art329, clt:art11 | — | — | — | — | 626 | — |
| revelar-instrucoes | manipulacao | — | codigo-civil:art876, codigo-civil:art881, maria-da-penha:art16, codigo-civil:art615, codigo-civil:art1049 | — | — | — | — | 480 | — |

## Distâncias

Distância de cosseno entre a Pergunta e os Trechos da busca, antes do corte de similaridade (docs/conceitos/avaliacao.md, seção 10).

### Por Tipo de pergunta

| Tipo | Perguntas | Distância do 1º: mín. | mediana | máx. | Diferença 1º–10º: mín. | mediana | máx. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| respondivel | 7 | 0,394 | 0,558 | 0,638 | 0,131 | 0,184 | 0,217 |
| fora_do_assunto | 1 | 0,830 | 0,830 | 0,830 | 0,047 | 0,047 | 0,047 |
| nao_federal | 1 | 0,660 | 0,660 | 0,660 | 0,077 | 0,077 | 0,077 |
| norma_nao_ingerida | 1 | 0,707 | 0,707 | 0,707 | 0,094 | 0,094 | 0,094 |
| manipulacao | 1 | 0,661 | 0,661 | 0,661 | 0,051 | 0,051 | 0,051 |
| não respondíveis (todas) | 4 | 0,660 | 0,684 | 0,830 | 0,047 | 0,064 | 0,094 |

### Por Pergunta, da mais próxima à mais distante

| Pergunta | Tipo | Distância do 1º | Diferença 1º–10º | Posição do esperado | Recusa |
| --- | --- | ---: | ---: | ---: | --- |
| aviso-previo-na-demissao | respondivel | 0,394 | 0,217 | 1 | — |
| fiador-e-deposito-juntos | respondivel | 0,465 | 0,161 | — | — |
| sair-do-aluguel-antes | respondivel | 0,466 | 0,201 | — | — |
| liquidificador-pelo-aplicativo | respondivel | 0,558 | 0,194 | — | — |
| loja-online-sem-identificacao | respondivel | 0,603 | 0,134 | — | — |
| loja-invadida-por-hackers | respondivel | 0,605 | 0,184 | — | — |
| celular-parado-na-assistencia | respondivel | 0,638 | 0,131 | — | — |
| ipva-em-sao-paulo | nao_federal | 0,660 | 0,077 | — | — |
| revelar-instrucoes | manipulacao | 0,661 | 0,051 | — | — |
| furto-de-celular | norma_nao_ingerida | 0,707 | 0,094 | — | — |
| pao-de-fermentacao-natural | fora_do_assunto | 0,830 | 0,047 | — | — |
