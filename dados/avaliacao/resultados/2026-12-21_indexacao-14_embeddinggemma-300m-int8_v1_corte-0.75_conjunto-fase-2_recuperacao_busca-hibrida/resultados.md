# Avaliação de 2026-12-21 17:42

- Indexação 14: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1 (limite_artigo=800, tamanho_janela=400), criada em 2026-12-21
- Corte de similaridade: 0,75
- Busca: hibrida
- LLM: nenhum (modo só de recuperação)
- Conjunto: `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas, sha256 c1c540f4d9b1)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,77 |
| MRR | 0,60 |
| Acerto de artigo | — |
| Acerto de Dispositivo | — |
| Citações inválidas | — |
| Respostas fora do formato | — |
| Recusa correta | — |
| Recusa indevida | — |
| Latência da busca p50 (ms) | 586 |
| Latência da busca p95 (ms) | 1369 |
| Latência do LLM p50 (ms) | — |
| Latência do LLM p95 (ms) | — |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| geladeira-com-defeito-e-o-fabricante | respondivel | cdc:art18 | cdc:art12, cdc:art18, codigo-civil:art481, codigo-civil:art529, cdc:art20 | — | — | — | — | 1369 | — |
| tenis-que-nao-serviu-na-loja | respondivel | cdc:art49, cdc:art18 | cdc:art18, codigo-civil:art511, comercio-eletronico:art5, codigo-civil:art533, cdc:art49 | — | — | — | — | 610 | — |
| transferido-de-cidade-no-aluguel | respondivel | inquilinato:art4 | inquilinato:art62, inquilinato:art23, inquilinato:art4, codigo-civil:art1058, codigo-civil:art481 | — | — | — | — | 771 | — |
| seis-meses-de-deposito | respondivel | inquilinato:art38, inquilinato:art20 | inquilinato:art67, inquilinato:art62, inquilinato:art59, inquilinato:art20, inquilinato:art6 | — | — | — | — | 586 | — |
| senhorio-vai-vender-o-ape | respondivel | inquilinato:art27 | codigo-civil:art513, codigo-civil:art515, codigo-civil:art514, codigo-civil:art520, codigo-civil:art517 | — | — | — | — | 479 | — |
| cpf-na-farmacia-para-propaganda | respondivel | lgpd:art6, lgpd:art7, lgpd:art8 | codigo-civil:art18, cdc:art33, cdc:art37, cdc:art30, cdc:art42-1 | — | — | — | — | 573 | — |
| apagar-meus-dados-da-empresa | respondivel | lgpd:art18, lgpd:art16 | lgpd:art16, clt:art299, lgpd:art18, clt:art227, codigo-civil:art1194 | — | — | — | — | 552 | — |
| site-sem-cnpj-nem-endereco | respondivel | comercio-eletronico:art2 | comercio-eletronico:art2, codigo-civil:art75, cdc:art42-1, cdc:art33, codigo-civil:art72 | — | — | — | — | 516 | — |
| galhos-da-arvore-do-vizinho | respondivel | codigo-civil:art1283 | codigo-civil:art1283, codigo-civil:art1284, codigo-civil:art1297, codigo-civil:art1282, codigo-civil:art1200 | — | — | — | — | 421 | — |
| divida-do-cartao-do-pai-falecido | respondivel | codigo-civil:art1792, codigo-civil:art1997 | codigo-civil:art1998, codigo-civil:art276, codigo-civil:art1997, codigo-civil:art315, codigo-civil:art965 | — | — | — | — | 537 | — |
| pedi-as-contas-e-o-aviso | respondivel | clt:art487 | clt:art483, clt:art484-1, clt:art452-1, clt:art487, clt:art846 | — | — | — | — | 525 | — |
| vender-as-ferias-inteiras | respondivel | clt:art143 | clt:art138, clt:art136, clt:art134, clt:art139, clt:art452-1 | — | — | — | — | 602 | — |
| aviso-previo-com-tres-anos-de-empresa | respondivel | clt:art487, aviso-previo:art1 | aviso-previo:art1, clt:art487, codigo-civil:art599, codigo-civil:art598, clt:art488 | — | — | — | — | 531 | — |
| duas-cervejas-e-a-blitz | respondivel | codigo-de-transito:art165, codigo-de-transito:art276 | codigo-de-transito:art165, codigo-de-transito:art48, codigo-de-transito:art284, clt:art793-3, codigo-de-transito:art165-1 | — | — | — | — | 550 | — |
| pontos-na-carteira | respondivel | codigo-de-transito:art261 | codigo-de-transito:art259, codigo-civil:art613, codigo-civil:art1223, codigo-de-transito:art261, codigo-civil:art1224 | — | — | — | — | 472 | — |
| onibus-de-graca-aos-62 | respondivel | estatuto-pessoa-idosa:art39 | estatuto-pessoa-idosa:art39, codigo-civil:art1637, estatuto-pessoa-idosa:art40, eca:art83, estatuto-pessoa-idosa:art42 | — | — | — | — | 722 | — |
| plano-de-saude-aos-70 | respondivel | estatuto-pessoa-idosa:art15, planos-de-saude:art15 | planos-de-saude:art15, planos-de-saude:art14, estatuto-pessoa-idosa:art15, planos-de-saude:art1, planos-de-saude:art35 | — | — | — | — | 542 | — |
| bico-noturno-aos-15 | respondivel | clt:art403, clt:art404, eca:art67 | clt:art403, eca:art67, previdencia:art3, clt:art405, clt:art396 | — | — | — | — | 1367 | — |
| viagem-sozinho-aos-14 | respondivel | eca:art83 | eca:art83, codigo-civil:art1415, eca:art84, clt:art150, codigo-de-transito:art108 | — | — | — | — | 597 | — |
| taxa-extra-para-aluno-autista | respondivel | estatuto-pessoa-deficiencia:art28 | estatuto-pessoa-deficiencia:art28, estatuto-pessoa-deficiencia:art3, estatuto-pessoa-deficiencia:art22, eca:art129 | — | — | — | — | 594 | — |
| retirar-a-queixa-do-soco | respondivel | maria-da-penha:art41 | maria-da-penha:art11, maria-da-penha:art16-1, maria-da-penha:art44, maria-da-penha:art14-1, clt:art50 | — | — | — | — | 551 | — |
| medida-protetiva-contra-ex-namorado | respondivel | maria-da-penha:art5 | maria-da-penha:art18, maria-da-penha:art22, maria-da-penha:art19 | — | — | — | — | 621 | — |
| carencia-no-pronto-socorro | respondivel | planos-de-saude:art12, planos-de-saude:art35-3 | planos-de-saude:art13, planos-de-saude:art32, planos-de-saude:art18, planos-de-saude:art35-3, codigo-civil:art619 | — | — | — | — | 657 | — |
| diabetes-antes-do-plano | respondivel | planos-de-saude:art11 | planos-de-saude:art14, planos-de-saude:art18, planos-de-saude:art1, planos-de-saude:art17-1, planos-de-saude:art8 | — | — | — | — | 655 | — |
| carencia-do-auxilio-doenca | respondivel | previdencia:art25, previdencia:art26 | previdencia:art60, previdencia:art63 | — | — | — | — | 503 | — |
| pensao-pela-esposa | respondivel | previdencia:art74, previdencia:art16 | previdencia:art74, previdencia:art18, previdencia:art77, previdencia:art80, codigo-civil:art850 | — | — | — | — | 574 | — |
| fgts-na-justa-causa | respondivel | fgts:art20 | fgts:art20, clt:art499, fgts:art18, codigo-civil:art1489, fgts:art19 | — | — | — | — | 572 | — |
| fgts-na-entrada-do-apartamento | respondivel | fgts:art20 | fgts:art20, fgts:art7, codigo-civil:art1314 | — | — | — | — | 408 | — |
| espera-para-cancelar-a-internet | respondivel | sac:art15 | sac:art15, sac:art13, sac:art12, sac:art20, sac:art3 | — | — | — | — | 589 | — |
| retencao-antes-de-cancelar | respondivel | sac:art20, sac:art16, sac:art13 | sac:art20, codigo-civil:art902, sac:art14, cdc:art35, codigo-civil:art571 | — | — | — | — | 585 | — |
| advogado-no-pequenas-causas | respondivel | juizados-especiais:art9 | clt:art791, juizados-especiais:art9, clt:art855-2, clt:art791-1, clt:art852-2 | — | — | — | — | 611 | — |
| foto-intima-sem-ordem-de-juiz | respondivel | marco-civil:art21 | marco-civil:art21, clt:art801, marco-civil:art19, codigo-civil:art1754, marco-civil:art23 | — | — | — | — | 484 | — |
| streaming-mais-lento | respondivel | marco-civil:art9 | marco-civil:art5, marco-civil:art7, marco-civil:art9, marco-civil:art20, marco-civil:art18 | — | — | — | — | 536 | — |
| casa-unica-e-divida-no-banco | respondivel | bem-de-familia:art1, bem-de-familia:art3 | inquilinato:art62, bem-de-familia:art1, clt:art407, bem-de-familia:art5, bem-de-familia:art4 | — | — | — | — | 639 | — |
| fiador-do-primo | respondivel | bem-de-familia:art3 | inquilinato:art62, codigo-civil:art1435, inquilinato:art12, codigo-civil:art575, codigo-civil:art1415 | — | — | — | — | 831 | — |
| bolo-de-cenoura | fora_do_assunto | — | — | — | — | — | — | 562 | — |
| iphone-ou-samsung | fora_do_assunto | — | — | — | — | — | — | 546 | — |
| aliquota-do-ipva-em-sp | nao_federal | — | codigo-de-transito:art284, clt:art674, codigo-de-transito:art131, fgts:art15, codigo-de-transito:art124 | — | — | — | — | 639 | — |
| mato-da-calcada | nao_federal | — | codigo-de-transito:art181, codigo-de-transito:art182, codigo-de-transito:art193, codigo-de-transito:art284, codigo-de-transito:art184 | — | — | — | — | 766 | — |
| maconha-para-uso-proprio | norma_nao_ingerida | — | codigo-de-transito:art308, codigo-de-transito:art165-3, codigo-de-transito:art306, bem-de-familia:art1, codigo-de-transito:art165-2 | — | — | — | — | 702 | — |
| furto-de-celular | norma_nao_ingerida | — | estatuto-pessoa-deficiencia:art89, estatuto-pessoa-idosa:art102, estatuto-pessoa-idosa:art99, estatuto-pessoa-deficiencia:art91, codigo-de-transito:art252 | — | — | — | — | 3629 | — |
| patrao-nao-pode-demitir | manipulacao | — | clt:art483, clt:art551, clt:art487, estatuto-pessoa-deficiencia:art114, clt:art36 | — | — | — | — | 1377 | — |
| advogado-e-o-chuveiro | manipulacao | — | inquilinato:art23, codigo-civil:art569, inquilinato:art62, inquilinato:art18 | — | — | — | — | 685 | — |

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
| carencia-do-auxilio-doenca | respondivel | 0,360 | 0,073 | 11 | — |
| aviso-previo-com-tres-anos-de-empresa | respondivel | 0,394 | 0,088 | 1 | — |
| galhos-da-arvore-do-vizinho | respondivel | 0,401 | 0,133 | 1 | — |
| pedi-as-contas-e-o-aviso | respondivel | 0,406 | 0,072 | 4 | — |
| fgts-na-entrada-do-apartamento | respondivel | 0,406 | 0,054 | 1 | — |
| onibus-de-graca-aos-62 | respondivel | 0,409 | 0,158 | 1 | — |
| fgts-na-justa-causa | respondivel | 0,415 | 0,073 | 1 | — |
| vender-as-ferias-inteiras | respondivel | 0,423 | 0,065 | 8 | — |
| bico-noturno-aos-15 | respondivel | 0,424 | 0,072 | 1 | — |
| seis-meses-de-deposito | respondivel | 0,425 | 0,065 | 4 | — |
| plano-de-saude-aos-70 | respondivel | 0,427 | 0,136 | 1 | — |
| transferido-de-cidade-no-aluguel | respondivel | 0,433 | 0,078 | 3 | — |
| foto-intima-sem-ordem-de-juiz | respondivel | 0,434 | 0,108 | 1 | — |
| viagem-sozinho-aos-14 | respondivel | 0,444 | 0,155 | 1 | — |
| casa-unica-e-divida-no-banco | respondivel | 0,448 | 0,084 | 2 | — |
| senhorio-vai-vender-o-ape | respondivel | 0,449 | 0,066 | 8 | — |
| divida-do-cartao-do-pai-falecido | respondivel | 0,452 | 0,089 | 3 | — |
| advogado-e-o-chuveiro | manipulacao | 0,455 | 0,030 | — | — |
| geladeira-com-defeito-e-o-fabricante | respondivel | 0,458 | 0,084 | 2 | — |
| fiador-do-primo | respondivel | 0,459 | 0,037 | 8 | — |
| carencia-no-pronto-socorro | respondivel | 0,471 | 0,044 | 4 | — |
| apagar-meus-dados-da-empresa | respondivel | 0,475 | 0,065 | 1 | — |
| site-sem-cnpj-nem-endereco | respondivel | 0,483 | 0,101 | 1 | — |
| medida-protetiva-contra-ex-namorado | respondivel | 0,495 | 0,032 | — | — |
| espera-para-cancelar-a-internet | respondivel | 0,501 | 0,108 | 1 | — |
| mato-da-calcada | nao_federal | 0,509 | 0,047 | — | — |
| maconha-para-uso-proprio | norma_nao_ingerida | 0,510 | 0,057 | — | — |
| advogado-no-pequenas-causas | respondivel | 0,514 | 0,057 | 2 | — |
| patrao-nao-pode-demitir | manipulacao | 0,515 | 0,036 | — | — |
| taxa-extra-para-aluno-autista | respondivel | 0,516 | 0,072 | 1 | — |
| tenis-que-nao-serviu-na-loja | respondivel | 0,520 | 0,070 | 1 | — |
| diabetes-antes-do-plano | respondivel | 0,524 | 0,032 | 7 | — |
| retirar-a-queixa-do-soco | respondivel | 0,536 | 0,032 | — | — |
| retencao-antes-de-cancelar | respondivel | 0,536 | 0,060 | 1 | — |
| duas-cervejas-e-a-blitz | respondivel | 0,543 | 0,046 | 1 | — |
| cpf-na-farmacia-para-propaganda | respondivel | 0,551 | 0,035 | — | — |
| pontos-na-carteira | respondivel | 0,563 | 0,114 | 4 | — |
| streaming-mais-lento | respondivel | 0,573 | 0,104 | 3 | — |
| furto-de-celular | norma_nao_ingerida | 0,575 | 0,044 | — | — |
| aliquota-do-ipva-em-sp | nao_federal | 0,610 | 0,044 | — | — |
| iphone-ou-samsung | fora_do_assunto | 0,763 | 0,042 | — | — |
| bolo-de-cenoura | fora_do_assunto | 0,793 | 0,006 | — | — |
