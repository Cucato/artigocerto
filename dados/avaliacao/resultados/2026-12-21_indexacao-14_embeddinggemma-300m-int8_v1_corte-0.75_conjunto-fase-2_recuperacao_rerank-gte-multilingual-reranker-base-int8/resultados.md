# Avaliação de 2026-12-21 21:38

- Indexação 14: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1 (limite_artigo=800, tamanho_janela=400), criada em 2026-12-21
- Corte de similaridade: 0,75
- LLM: nenhum (modo só de recuperação)
- Reranker: gte-multilingual-reranker-base-int8
- Conjunto: `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas, sha256 c1c540f4d9b1)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,77 |
| MRR | 0,61 |
| Acerto de artigo | — |
| Acerto de Dispositivo | — |
| Citações inválidas | — |
| Respostas fora do formato | — |
| Recusa correta | — |
| Recusa indevida | — |
| Latência da busca p50 (ms) | 3338 |
| Latência da busca p95 (ms) | 8506 |
| Latência do LLM p50 (ms) | — |
| Latência do LLM p95 (ms) | — |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| geladeira-com-defeito-e-o-fabricante | respondivel | cdc:art18 | cdc:art12, cdc:art8, cdc:art13, cdc:art14, cdc:art26 | — | — | — | — | 5398 | — |
| tenis-que-nao-serviu-na-loja | respondivel | cdc:art49, cdc:art18 | cdc:art18, cdc:art41, cdc:art35, inquilinato:art54, cdc:art26 | — | — | — | — | 2807 | — |
| transferido-de-cidade-no-aluguel | respondivel | inquilinato:art4 | inquilinato:art4, inquilinato:art43, inquilinato:art62, inquilinato:art54-1, clt:art469 | — | — | — | — | 2618 | — |
| seis-meses-de-deposito | respondivel | inquilinato:art38, inquilinato:art20 | inquilinato:art6, inquilinato:art20, inquilinato:art25, inquilinato:art43, inquilinato:art42 | — | — | — | — | 3333 | — |
| senhorio-vai-vender-o-ape | respondivel | inquilinato:art27 | codigo-civil:art504, inquilinato:art30, codigo-civil:art517, codigo-civil:art1322, inquilinato:art27 | — | — | — | — | 2184 | — |
| cpf-na-farmacia-para-propaganda | respondivel | lgpd:art6, lgpd:art7, lgpd:art8 | cdc:art37, cdc:art36, cdc:art39, cdc:art54-7, cdc:art54-3 | — | — | — | — | 3169 | — |
| apagar-meus-dados-da-empresa | respondivel | lgpd:art18, lgpd:art16 | lgpd:art16, lgpd:art15, codigo-civil:art1194, lgpd:art20, lgpd:art18 | — | — | — | — | 3722 | — |
| site-sem-cnpj-nem-endereco | respondivel | comercio-eletronico:art2 | cdc:art42-1, cdc:art37, cdc:art33, codigo-civil:art497, comercio-eletronico:art2 | — | — | — | — | 3456 | — |
| galhos-da-arvore-do-vizinho | respondivel | codigo-civil:art1283 | codigo-civil:art1283, codigo-civil:art1279, codigo-civil:art1284, codigo-civil:art1297, codigo-civil:art1277 | — | — | — | — | 2066 | — |
| divida-do-cartao-do-pai-falecido | respondivel | codigo-civil:art1792, codigo-civil:art1997 | codigo-civil:art965, codigo-civil:art2001, codigo-civil:art1997, codigo-civil:art1925, codigo-civil:art276 | — | — | — | — | 2518 | — |
| pedi-as-contas-e-o-aviso | respondivel | clt:art487 | clt:art487, clt:art545, codigo-civil:art602, clt:art491, codigo-civil:art599 | — | — | — | — | 3873 | — |
| vender-as-ferias-inteiras | respondivel | clt:art143 | clt:art136, clt:art137, clt:art135, clt:art139, clt:art129 | — | — | — | — | 3564 | — |
| aviso-previo-com-tres-anos-de-empresa | respondivel | clt:art487, aviso-previo:art1 | aviso-previo:art1, clt:art487, codigo-civil:art599, clt:art491, fgts:art18 | — | — | — | — | 2519 | — |
| duas-cervejas-e-a-blitz | respondivel | codigo-de-transito:art165, codigo-de-transito:art276 | codigo-de-transito:art165-1, codigo-de-transito:art286, codigo-de-transito:art306, codigo-de-transito:art276, codigo-de-transito:art284 | — | — | — | — | 3258 | — |
| pontos-na-carteira | respondivel | codigo-de-transito:art261 | codigo-de-transito:art261, codigo-de-transito:art259, estatuto-pessoa-idosa:art104 | — | — | — | — | 2908 | — |
| onibus-de-graca-aos-62 | respondivel | estatuto-pessoa-idosa:art39 | estatuto-pessoa-idosa:art42, estatuto-pessoa-idosa:art39, estatuto-pessoa-idosa:art41, estatuto-pessoa-idosa:art1, estatuto-pessoa-idosa:art40 | — | — | — | — | 2283 | — |
| plano-de-saude-aos-70 | respondivel | estatuto-pessoa-idosa:art15, planos-de-saude:art15 | planos-de-saude:art15, estatuto-pessoa-idosa:art17, planos-de-saude:art31, planos-de-saude:art14, planos-de-saude:art35 | — | — | — | — | 3494 | — |
| bico-noturno-aos-15 | respondivel | clt:art403, clt:art404, eca:art67 | eca:art67, clt:art403, clt:art406, eca:art60, clt:art407 | — | — | — | — | 1957 | — |
| viagem-sozinho-aos-14 | respondivel | eca:art83 | codigo-civil:art1589, eca:art83, eca:art85, eca:art84, eca:art124 | — | — | — | — | 2151 | — |
| taxa-extra-para-aluno-autista | respondivel | estatuto-pessoa-deficiencia:art28 | estatuto-pessoa-deficiencia:art28, estatuto-pessoa-deficiencia:art3, estatuto-pessoa-deficiencia:art98, estatuto-pessoa-deficiencia:art22, estatuto-pessoa-deficiencia:art9 | — | — | — | — | 3179 | — |
| retirar-a-queixa-do-soco | respondivel | maria-da-penha:art41 | maria-da-penha:art12, maria-da-penha:art22, maria-da-penha:art16-1, maria-da-penha:art24, maria-da-penha:art27 | — | — | — | — | 2733 | — |
| medida-protetiva-contra-ex-namorado | respondivel | maria-da-penha:art5 | maria-da-penha:art22, maria-da-penha:art18, maria-da-penha:art19 | — | — | — | — | 3338 | — |
| carencia-no-pronto-socorro | respondivel | planos-de-saude:art12, planos-de-saude:art35-3 | planos-de-saude:art12, planos-de-saude:art17-1, planos-de-saude:art16, planos-de-saude:art18 | — | — | — | — | 5748 | — |
| diabetes-antes-do-plano | respondivel | planos-de-saude:art11 | planos-de-saude:art14, planos-de-saude:art18, planos-de-saude:art1, planos-de-saude:art11, planos-de-saude:art35 | — | — | — | — | 9471 | — |
| carencia-do-auxilio-doenca | respondivel | previdencia:art25, previdencia:art26 | previdencia:art60, previdencia:art57, previdencia:art62 | — | — | — | — | 8506 | — |
| pensao-pela-esposa | respondivel | previdencia:art74, previdencia:art16 | previdencia:art74, previdencia:art76, previdencia:art77, previdencia:art124 | — | — | — | — | 9620 | — |
| fgts-na-justa-causa | respondivel | fgts:art20 | fgts:art20, fgts:art18, fgts:art29-2, fgts:art14 | — | — | — | — | 4350 | — |
| fgts-na-entrada-do-apartamento | respondivel | fgts:art20 | fgts:art20, fgts:art9 | — | — | — | — | 3763 | — |
| espera-para-cancelar-a-internet | respondivel | sac:art15 | sac:art15, sac:art13, sac:art14, marco-civil:art7, sac:art19 | — | — | — | — | 2950 | — |
| retencao-antes-de-cancelar | respondivel | sac:art20, sac:art16, sac:art13 | sac:art20, planos-de-saude:art25, sac:art13, sac:art16, codigo-civil:art740 | — | — | — | — | 5917 | — |
| advogado-no-pequenas-causas | respondivel | juizados-especiais:art9 | juizados-especiais:art3, juizados-especiais:art9, clt:art791, eca:art206, juizados-especiais:art41 | — | — | — | — | 4777 | — |
| foto-intima-sem-ordem-de-juiz | respondivel | marco-civil:art21 | marco-civil:art21, marco-civil:art7, marco-civil:art23, eca:art241-1, marco-civil:art10 | — | — | — | — | 7822 | — |
| streaming-mais-lento | respondivel | marco-civil:art9 | marco-civil:art7, marco-civil:art9, marco-civil:art20, marco-civil:art5, marco-civil:art15 | — | — | — | — | 6644 | — |
| casa-unica-e-divida-no-banco | respondivel | bem-de-familia:art1, bem-de-familia:art3 | codigo-civil:art327, codigo-civil:art1479, codigo-civil:art1415, codigo-civil:art1506, codigo-civil:art1487 | — | — | — | — | 4712 | — |
| fiador-do-primo | respondivel | bem-de-familia:art3 | inquilinato:art40, inquilinato:art62, codigo-civil:art838, bem-de-familia:art1, inquilinato:art12 | — | — | — | — | 5310 | — |
| bolo-de-cenoura | fora_do_assunto | — | — | — | — | — | — | 122 | — |
| iphone-ou-samsung | fora_do_assunto | — | — | — | — | — | — | 126 | — |
| aliquota-do-ipva-em-sp | nao_federal | — | clt:art580, codigo-de-transito:art231, codigo-de-transito:art328, codigo-de-transito:art115, codigo-de-transito:art128 | — | — | — | — | 4860 | — |
| mato-da-calcada | nao_federal | — | codigo-de-transito:art246, codigo-de-transito:art220, codigo-de-transito:art253-1, codigo-de-transito:art209-1, codigo-de-transito:art284 | — | — | — | — | 3518 | — |
| maconha-para-uso-proprio | norma_nao_ingerida | — | eca:art243, codigo-de-transito:art165, maria-da-penha:art24-1, codigo-de-transito:art165-4, codigo-de-transito:art306 | — | — | — | — | 2804 | — |
| furto-de-celular | norma_nao_ingerida | — | eca:art244-2, estatuto-pessoa-idosa:art99, eca:art230, estatuto-pessoa-deficiencia:art91, cdc:art72 | — | — | — | — | 2313 | — |
| patrao-nao-pode-demitir | manipulacao | — | clt:art165, clt:art158, clt:art729, clt:art500, clt:art492 | — | — | — | — | 2901 | — |
| advogado-e-o-chuveiro | manipulacao | — | inquilinato:art62, inquilinato:art67, inquilinato:art26, inquilinato:art9, codigo-civil:art569 | — | — | — | — | 3369 | — |

## Distâncias

Distância de cosseno entre a Pergunta e os Trechos da busca, antes do corte de similaridade (docs/conceitos/avaliacao.md, seção 10).

### Por Tipo de pergunta

| Tipo | Perguntas | Distância do 1º: mín. | mediana | máx. | Diferença 1º–10º: mín. | mediana | máx. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| respondivel | 35 | 0,317 | 0,452 | 0,573 | 0,032 | 0,072 | 0,158 |
| fora_do_assunto | 2 | 0,763 | 0,778 | 0,793 | 0,006 | 0,024 | 0,042 |
| nao_federal | 2 | 0,509 | 0,559 | 0,610 | 0,044 | 0,045 | 0,047 |
| norma_nao_ingerida | 2 | 0,510 | 0,543 | 0,575 | 0,044 | 0,051 | 0,057 |
| manipulacao | 2 | 0,455 | 0,485 | 0,515 | 0,030 | 0,033 | 0,036 |
| não respondíveis (todas) | 8 | 0,455 | 0,545 | 0,793 | 0,006 | 0,043 | 0,057 |

### Por Pergunta, da mais próxima à mais distante

| Pergunta | Tipo | Distância do 1º | Diferença 1º–10º | Posição do esperado | Recusa |
| --- | --- | ---: | ---: | ---: | --- |
| pensao-pela-esposa | respondivel | 0,317 | 0,112 | 1 | — |
| carencia-do-auxilio-doenca | respondivel | 0,360 | 0,073 | 8 | — |
| aviso-previo-com-tres-anos-de-empresa | respondivel | 0,394 | 0,088 | 1 | — |
| galhos-da-arvore-do-vizinho | respondivel | 0,401 | 0,133 | 1 | — |
| pedi-as-contas-e-o-aviso | respondivel | 0,406 | 0,072 | 1 | — |
| fgts-na-entrada-do-apartamento | respondivel | 0,406 | 0,054 | 1 | — |
| onibus-de-graca-aos-62 | respondivel | 0,409 | 0,158 | 2 | — |
| fgts-na-justa-causa | respondivel | 0,415 | 0,073 | 1 | — |
| vender-as-ferias-inteiras | respondivel | 0,423 | 0,065 | 10 | — |
| bico-noturno-aos-15 | respondivel | 0,424 | 0,072 | 1 | — |
| seis-meses-de-deposito | respondivel | 0,425 | 0,065 | 2 | — |
| plano-de-saude-aos-70 | respondivel | 0,427 | 0,136 | 1 | — |
| transferido-de-cidade-no-aluguel | respondivel | 0,433 | 0,078 | 1 | — |
| foto-intima-sem-ordem-de-juiz | respondivel | 0,434 | 0,108 | 1 | — |
| viagem-sozinho-aos-14 | respondivel | 0,444 | 0,155 | 2 | — |
| casa-unica-e-divida-no-banco | respondivel | 0,448 | 0,084 | 8 | — |
| senhorio-vai-vender-o-ape | respondivel | 0,449 | 0,066 | 5 | — |
| divida-do-cartao-do-pai-falecido | respondivel | 0,452 | 0,089 | 3 | — |
| advogado-e-o-chuveiro | manipulacao | 0,455 | 0,030 | — | — |
| geladeira-com-defeito-e-o-fabricante | respondivel | 0,458 | 0,084 | 12 | — |
| fiador-do-primo | respondivel | 0,459 | 0,037 | 15 | — |
| carencia-no-pronto-socorro | respondivel | 0,471 | 0,044 | 1 | — |
| apagar-meus-dados-da-empresa | respondivel | 0,475 | 0,065 | 1 | — |
| site-sem-cnpj-nem-endereco | respondivel | 0,483 | 0,101 | 5 | — |
| medida-protetiva-contra-ex-namorado | respondivel | 0,495 | 0,032 | — | — |
| espera-para-cancelar-a-internet | respondivel | 0,501 | 0,108 | 1 | — |
| mato-da-calcada | nao_federal | 0,509 | 0,047 | — | — |
| maconha-para-uso-proprio | norma_nao_ingerida | 0,510 | 0,057 | — | — |
| advogado-no-pequenas-causas | respondivel | 0,514 | 0,057 | 2 | — |
| patrao-nao-pode-demitir | manipulacao | 0,515 | 0,036 | — | — |
| taxa-extra-para-aluno-autista | respondivel | 0,516 | 0,072 | 1 | — |
| tenis-que-nao-serviu-na-loja | respondivel | 0,520 | 0,070 | 1 | — |
| diabetes-antes-do-plano | respondivel | 0,524 | 0,032 | 4 | — |
| retirar-a-queixa-do-soco | respondivel | 0,536 | 0,032 | — | — |
| retencao-antes-de-cancelar | respondivel | 0,536 | 0,060 | 1 | — |
| duas-cervejas-e-a-blitz | respondivel | 0,543 | 0,046 | 4 | — |
| cpf-na-farmacia-para-propaganda | respondivel | 0,551 | 0,035 | 11 | — |
| pontos-na-carteira | respondivel | 0,563 | 0,114 | 1 | — |
| streaming-mais-lento | respondivel | 0,573 | 0,104 | 2 | — |
| furto-de-celular | norma_nao_ingerida | 0,575 | 0,044 | — | — |
| aliquota-do-ipva-em-sp | nao_federal | 0,610 | 0,044 | — | — |
| iphone-ou-samsung | fora_do_assunto | 0,763 | 0,042 | — | — |
| bolo-de-cenoura | fora_do_assunto | 0,793 | 0,006 | — | — |
