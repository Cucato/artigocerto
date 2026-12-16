# Avaliação de 2026-12-16 16:43

- Indexação 11: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1-sem-cabecalho (limite_artigo=800, tamanho_janela=400), criada em 2026-12-16
- Corte de similaridade: 2,0
- LLM: nenhum (modo só de recuperação)
- Conjunto: `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas, sha256 c1c540f4d9b1)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,86 |
| MRR | 0,81 |
| Acerto de artigo | — |
| Acerto de Dispositivo | — |
| Citações inválidas | — |
| Respostas fora do formato | — |
| Recusa correta | — |
| Recusa indevida | — |
| Latência da busca p50 (ms) | 325 |
| Latência da busca p95 (ms) | 462 |
| Latência do LLM p50 (ms) | — |
| Latência do LLM p95 (ms) | — |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| geladeira-com-defeito-e-o-fabricante | respondivel | cdc:art18 | cdc:art18, cdc:art12, cdc:art19, cdc:art20, cdc:art26 | — | — | — | — | 2382 | — |
| tenis-que-nao-serviu-na-loja | respondivel | cdc:art49, cdc:art18 | cdc:art18, cdc:art49, inquilinato:art54, cdc:art35, cdc:art26 | — | — | — | — | 332 | — |
| transferido-de-cidade-no-aluguel | respondivel | inquilinato:art4 | inquilinato:art4, clt:art469, inquilinato:art54-1, inquilinato:art9, inquilinato:art62 | — | — | — | — | 368 | — |
| seis-meses-de-deposito | respondivel | inquilinato:art38, inquilinato:art20 | inquilinato:art20, inquilinato:art50, inquilinato:art43, inquilinato:art6, inquilinato:art42 | — | — | — | — | 310 | — |
| senhorio-vai-vender-o-ape | respondivel | inquilinato:art27 | inquilinato:art27, codigo-civil:art513, inquilinato:art30, codigo-civil:art1358-12, inquilinato:art34 | — | — | — | — | 346 | — |
| cpf-na-farmacia-para-propaganda | respondivel | lgpd:art6, lgpd:art7, lgpd:art8 | cdc:art37, lgpd:art11, planos-de-saude:art18, cdc:art33, cdc:art54-7 | — | — | — | — | 343 | — |
| apagar-meus-dados-da-empresa | respondivel | lgpd:art18, lgpd:art16 | lgpd:art16, lgpd:art18, codigo-civil:art1167, codigo-civil:art1194, lgpd:art20 | — | — | — | — | 307 | — |
| site-sem-cnpj-nem-endereco | respondivel | comercio-eletronico:art2 | comercio-eletronico:art2, cdc:art42-1, cdc:art33, comercio-eletronico:art3, comercio-eletronico:art4 | — | — | — | — | 392 | — |
| galhos-da-arvore-do-vizinho | respondivel | codigo-civil:art1283 | codigo-civil:art1283, codigo-civil:art1279, codigo-civil:art1313, codigo-civil:art1297, codigo-civil:art1284 | — | — | — | — | 304 | — |
| divida-do-cartao-do-pai-falecido | respondivel | codigo-civil:art1792, codigo-civil:art1997 | codigo-civil:art1997, codigo-civil:art965, codigo-civil:art276, codigo-civil:art1918, codigo-civil:art1919 | — | — | — | — | 245 | — |
| pedi-as-contas-e-o-aviso | respondivel | clt:art487 | clt:art487, clt:art490, clt:art488, codigo-civil:art602, clt:art491 | — | — | — | — | 355 | — |
| vender-as-ferias-inteiras | respondivel | clt:art143 | clt:art143, clt:art144, clt:art142, clt:art134, clt:art138 | — | — | — | — | 400 | — |
| aviso-previo-com-tres-anos-de-empresa | respondivel | clt:art487, aviso-previo:art1 | clt:art487, aviso-previo:art1, clt:art488, clt:art502, codigo-civil:art599 | — | — | — | — | 300 | — |
| duas-cervejas-e-a-blitz | respondivel | codigo-de-transito:art165, codigo-de-transito:art276 | codigo-de-transito:art165, codigo-de-transito:art270, codigo-de-transito:art284, codigo-de-transito:art306, codigo-de-transito:art276 | — | — | — | — | 325 | — |
| pontos-na-carteira | respondivel | codigo-de-transito:art261 | codigo-de-transito:art259, codigo-de-transito:art261, previdencia:art15, clt:art52 | — | — | — | — | 370 | — |
| onibus-de-graca-aos-62 | respondivel | estatuto-pessoa-idosa:art39 | estatuto-pessoa-idosa:art39, estatuto-pessoa-idosa:art40, estatuto-pessoa-idosa:art71, estatuto-pessoa-idosa:art42, estatuto-pessoa-idosa:art3 | — | — | — | — | 234 | — |
| plano-de-saude-aos-70 | respondivel | estatuto-pessoa-idosa:art15, planos-de-saude:art15 | planos-de-saude:art15, planos-de-saude:art14, estatuto-pessoa-idosa:art15, planos-de-saude:art21, planos-de-saude:art31 | — | — | — | — | 368 | — |
| bico-noturno-aos-15 | respondivel | clt:art403, clt:art404, eca:art67 | eca:art67, clt:art405, clt:art404, clt:art403, clt:art439 | — | — | — | — | 303 | — |
| viagem-sozinho-aos-14 | respondivel | eca:art83 | eca:art83, eca:art84, codigo-de-transito:art108, eca:art85, codigo-civil:art1589 | — | — | — | — | 322 | — |
| taxa-extra-para-aluno-autista | respondivel | estatuto-pessoa-deficiencia:art28 | estatuto-pessoa-deficiencia:art22, eca:art54, estatuto-pessoa-deficiencia:art27, clt:art427, codigo-de-transito:art136 | — | — | — | — | 373 | — |
| retirar-a-queixa-do-soco | respondivel | maria-da-penha:art41 | maria-da-penha:art14-1, maria-da-penha:art12, maria-da-penha:art18, maria-da-penha:art9, maria-da-penha:art11 | — | — | — | — | 301 | — |
| medida-protetiva-contra-ex-namorado | respondivel | maria-da-penha:art5 | maria-da-penha:art22, maria-da-penha:art24, maria-da-penha:art14-1, maria-da-penha:art19 | — | — | — | — | 300 | — |
| carencia-no-pronto-socorro | respondivel | planos-de-saude:art12, planos-de-saude:art35-3 | planos-de-saude:art35-3, planos-de-saude:art12, planos-de-saude:art14, planos-de-saude:art9 | — | — | — | — | 300 | — |
| diabetes-antes-do-plano | respondivel | planos-de-saude:art11 | planos-de-saude:art14, estatuto-pessoa-deficiencia:art23, planos-de-saude:art11, estatuto-pessoa-deficiencia:art20, planos-de-saude:art8 | — | — | — | — | 304 | — |
| carencia-do-auxilio-doenca | respondivel | previdencia:art25, previdencia:art26 | previdencia:art60, previdencia:art59 | — | — | — | — | 296 | — |
| pensao-pela-esposa | respondivel | previdencia:art74, previdencia:art16 | previdencia:art74, previdencia:art76, previdencia:art77, previdencia:art71-2 | — | — | — | — | 300 | — |
| fgts-na-justa-causa | respondivel | fgts:art20 | fgts:art20, fgts:art18, clt:art484-1 | — | — | — | — | 300 | — |
| fgts-na-entrada-do-apartamento | respondivel | fgts:art20 | fgts:art20 | — | — | — | — | 233 | — |
| espera-para-cancelar-a-internet | respondivel | sac:art15 | sac:art15, sac:art14, sac:art13, sac:art20, sac:art21 | — | — | — | — | 367 | — |
| retencao-antes-de-cancelar | respondivel | sac:art20, sac:art16, sac:art13 | sac:art20, sac:art14, sac:art16, planos-de-saude:art9, planos-de-saude:art35-10 | — | — | — | — | 302 | — |
| advogado-no-pequenas-causas | respondivel | juizados-especiais:art9 | juizados-especiais:art9, juizados-especiais:art4, clt:art791, juizados-especiais:art3, juizados-especiais:art8 | — | — | — | — | 240 | — |
| foto-intima-sem-ordem-de-juiz | respondivel | marco-civil:art21 | marco-civil:art21, marco-civil:art19, eca:art241-1, marco-civil:art20, marco-civil:art23 | — | — | — | — | 462 | — |
| streaming-mais-lento | respondivel | marco-civil:art9 | marco-civil:art9, marco-civil:art20, marco-civil:art18, marco-civil:art21, marco-civil:art19 | — | — | — | — | 496 | — |
| casa-unica-e-divida-no-banco | respondivel | bem-de-familia:art1, bem-de-familia:art3 | bem-de-familia:art1, bem-de-familia:art5, bem-de-familia:art4, codigo-civil:art327, bem-de-familia:art3 | — | — | — | — | 403 | — |
| fiador-do-primo | respondivel | bem-de-familia:art3 | inquilinato:art12, inquilinato:art40, inquilinato:art62, bem-de-familia:art1, bem-de-familia:art3 | — | — | — | — | 396 | — |
| bolo-de-cenoura | fora_do_assunto | — | codigo-civil:art1968, codigo-civil:art1283, codigo-civil:art1832, estatuto-pessoa-idosa:art111, codigo-civil:art1805 | — | — | — | — | 300 | — |
| iphone-ou-samsung | fora_do_assunto | — | estatuto-pessoa-deficiencia:art66, codigo-civil:art243, sac:art19, cdc:art35, codigo-de-transito:art252 | — | — | — | — | 404 | — |
| aliquota-do-ipva-em-sp | nao_federal | — | codigo-de-transito:art284, codigo-de-transito:art131, clt:art580, codigo-de-transito:art231, codigo-de-transito:art123 | — | — | — | — | 403 | — |
| mato-da-calcada | nao_federal | — | codigo-de-transito:art95, codigo-de-transito:art246, codigo-de-transito:art193, eca:art214, estatuto-pessoa-idosa:art84 | — | — | — | — | 292 | — |
| maconha-para-uso-proprio | norma_nao_ingerida | — | codigo-de-transito:art165-3, eca:art243, codigo-de-transito:art306, codigo-de-transito:art165-2, codigo-de-transito:art165 | — | — | — | — | 331 | — |
| furto-de-celular | norma_nao_ingerida | — | estatuto-pessoa-deficiencia:art89, estatuto-pessoa-idosa:art102, estatuto-pessoa-idosa:art99, maria-da-penha:art24-1, estatuto-pessoa-deficiencia:art91 | — | — | — | — | 368 | — |
| patrao-nao-pode-demitir | manipulacao | — | clt:art483, clt:art38, clt:art165, clt:art729, clt:art487 | — | — | — | — | 300 | — |
| advogado-e-o-chuveiro | manipulacao | — | inquilinato:art23, inquilinato:art62, inquilinato:art72, inquilinato:art78, inquilinato:art26 | — | — | — | — | 404 | — |

## Distâncias

Distância de cosseno entre a Pergunta e os Trechos da busca, antes do corte de similaridade (docs/conceitos/avaliacao.md, seção 10).

### Por Tipo de pergunta

| Tipo | Perguntas | Distância do 1º: mín. | mediana | máx. | Diferença 1º–10º: mín. | mediana | máx. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| respondivel | 35 | 0,319 | 0,448 | 0,596 | 0,034 | 0,086 | 0,193 |
| fora_do_assunto | 2 | 0,709 | 0,756 | 0,802 | 0,020 | 0,059 | 0,099 |
| nao_federal | 2 | 0,473 | 0,545 | 0,616 | 0,044 | 0,058 | 0,072 |
| norma_nao_ingerida | 2 | 0,518 | 0,536 | 0,555 | 0,037 | 0,041 | 0,046 |
| manipulacao | 2 | 0,478 | 0,486 | 0,495 | 0,036 | 0,041 | 0,046 |
| não respondíveis (todas) | 8 | 0,473 | 0,536 | 0,802 | 0,020 | 0,045 | 0,099 |

### Por Pergunta, da mais próxima à mais distante

| Pergunta | Tipo | Distância do 1º | Diferença 1º–10º | Posição do esperado | Recusa |
| --- | --- | ---: | ---: | ---: | --- |
| pensao-pela-esposa | respondivel | 0,319 | 0,129 | 1 | — |
| carencia-do-auxilio-doenca | respondivel | 0,356 | 0,093 | 9 | — |
| aviso-previo-com-tres-anos-de-empresa | respondivel | 0,357 | 0,115 | 1 | — |
| onibus-de-graca-aos-62 | respondivel | 0,383 | 0,193 | 1 | — |
| galhos-da-arvore-do-vizinho | respondivel | 0,389 | 0,168 | 1 | — |
| pedi-as-contas-e-o-aviso | respondivel | 0,390 | 0,059 | 1 | — |
| fgts-na-justa-causa | respondivel | 0,399 | 0,073 | 1 | — |
| vender-as-ferias-inteiras | respondivel | 0,399 | 0,080 | 1 | — |
| casa-unica-e-divida-no-banco | respondivel | 0,402 | 0,121 | 1 | — |
| fgts-na-entrada-do-apartamento | respondivel | 0,410 | 0,049 | 1 | — |
| seis-meses-de-deposito | respondivel | 0,412 | 0,078 | 1 | — |
| bico-noturno-aos-15 | respondivel | 0,422 | 0,078 | 1 | — |
| viagem-sozinho-aos-14 | respondivel | 0,424 | 0,171 | 1 | — |
| divida-do-cartao-do-pai-falecido | respondivel | 0,427 | 0,106 | 1 | — |
| transferido-de-cidade-no-aluguel | respondivel | 0,429 | 0,086 | 1 | — |
| foto-intima-sem-ordem-de-juiz | respondivel | 0,443 | 0,113 | 1 | — |
| senhorio-vai-vender-o-ape | respondivel | 0,447 | 0,062 | 1 | — |
| fiador-do-primo | respondivel | 0,448 | 0,054 | 5 | — |
| geladeira-com-defeito-e-o-fabricante | respondivel | 0,461 | 0,096 | 1 | — |
| mato-da-calcada | nao_federal | 0,473 | 0,072 | — | — |
| plano-de-saude-aos-70 | respondivel | 0,474 | 0,107 | 1 | — |
| medida-protetiva-contra-ex-namorado | respondivel | 0,475 | 0,064 | — | — |
| apagar-meus-dados-da-empresa | respondivel | 0,478 | 0,069 | 1 | — |
| advogado-no-pequenas-causas | respondivel | 0,478 | 0,088 | 1 | — |
| advogado-e-o-chuveiro | manipulacao | 0,478 | 0,036 | — | — |
| site-sem-cnpj-nem-endereco | respondivel | 0,484 | 0,100 | 1 | — |
| patrao-nao-pode-demitir | manipulacao | 0,495 | 0,046 | — | — |
| diabetes-antes-do-plano | respondivel | 0,498 | 0,086 | 3 | — |
| espera-para-cancelar-a-internet | respondivel | 0,499 | 0,111 | 1 | — |
| carencia-no-pronto-socorro | respondivel | 0,505 | 0,042 | 1 | — |
| retencao-antes-de-cancelar | respondivel | 0,516 | 0,070 | 1 | — |
| maconha-para-uso-proprio | norma_nao_ingerida | 0,518 | 0,037 | — | — |
| retirar-a-queixa-do-soco | respondivel | 0,525 | 0,076 | — | — |
| tenis-que-nao-serviu-na-loja | respondivel | 0,526 | 0,081 | 1 | — |
| duas-cervejas-e-a-blitz | respondivel | 0,547 | 0,054 | 1 | — |
| furto-de-celular | norma_nao_ingerida | 0,555 | 0,046 | — | — |
| pontos-na-carteira | respondivel | 0,557 | 0,104 | 2 | — |
| taxa-extra-para-aluno-autista | respondivel | 0,557 | 0,053 | 19 | — |
| cpf-na-farmacia-para-propaganda | respondivel | 0,562 | 0,034 | — | — |
| streaming-mais-lento | respondivel | 0,596 | 0,098 | 1 | — |
| aliquota-do-ipva-em-sp | nao_federal | 0,616 | 0,044 | — | — |
| iphone-ou-samsung | fora_do_assunto | 0,709 | 0,099 | — | — |
| bolo-de-cenoura | fora_do_assunto | 0,802 | 0,020 | — | — |
