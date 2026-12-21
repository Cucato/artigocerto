# Avaliação de 2026-12-21 17:42

- Indexação 14: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1 (limite_artigo=800, tamanho_janela=400), criada em 2026-12-21
- Corte de similaridade: 0,75
- Busca: lexica
- LLM: nenhum (modo só de recuperação)
- Conjunto: `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas, sha256 c1c540f4d9b1)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,20 |
| MRR | 0,15 |
| Acerto de artigo | — |
| Acerto de Dispositivo | — |
| Citações inválidas | — |
| Respostas fora do formato | — |
| Recusa correta | — |
| Recusa indevida | — |
| Latência da busca p50 (ms) | 697 |
| Latência da busca p95 (ms) | 1318 |
| Latência do LLM p50 (ms) | — |
| Latência do LLM p95 (ms) | — |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| geladeira-com-defeito-e-o-fabricante | respondivel | cdc:art18 | codigo-civil:art481, codigo-civil:art529, codigo-civil:art503, cdc:art12, codigo-civil:art341 | — | — | — | — | 1495 | — |
| tenis-que-nao-serviu-na-loja | respondivel | cdc:art49, cdc:art18 | codigo-civil:art511, codigo-civil:art533, codigo-civil:art483, codigo-civil:art498, codigo-civil:art532 | — | — | — | — | 772 | — |
| transferido-de-cidade-no-aluguel | respondivel | inquilinato:art4 | codigo-civil:art1058, codigo-civil:art481, codigo-civil:art1415, codigo-civil:art1077, codigo-civil:art571 | — | — | — | — | 977 | — |
| seis-meses-de-deposito | respondivel | inquilinato:art38, inquilinato:art20 | inquilinato:art62, inquilinato:art67, estatuto-pessoa-idosa:art97, inquilinato:art59, codigo-civil:art1380 | — | — | — | — | 1181 | — |
| senhorio-vai-vender-o-ape | respondivel | inquilinato:art27 | codigo-civil:art517, codigo-civil:art514, codigo-civil:art497, codigo-civil:art513, codigo-civil:art508 | — | — | — | — | 627 | — |
| cpf-na-farmacia-para-propaganda | respondivel | lgpd:art6, lgpd:art7, lgpd:art8 | codigo-civil:art18, clt:art832, clt:art137, codigo-civil:art237 | — | — | — | — | 483 | — |
| apagar-meus-dados-da-empresa | respondivel | lgpd:art18, lgpd:art16 | clt:art299, clt:art227, maria-da-penha:art18, codigo-civil:art1783-1, estatuto-pessoa-deficiencia:art116 | — | — | — | — | 551 | — |
| site-sem-cnpj-nem-endereco | respondivel | comercio-eletronico:art2 | codigo-civil:art75, codigo-civil:art72, codigo-de-transito:art123, codigo-civil:art499, lgpd:art13 | — | — | — | — | 606 | — |
| galhos-da-arvore-do-vizinho | respondivel | codigo-civil:art1283 | codigo-civil:art1283, codigo-civil:art1284, codigo-civil:art1297, codigo-civil:art1200, codigo-civil:art1206 | — | — | — | — | 732 | — |
| divida-do-cartao-do-pai-falecido | respondivel | codigo-civil:art1792, codigo-civil:art1997 | codigo-civil:art1998, codigo-civil:art315, codigo-civil:art880, codigo-civil:art276, codigo-civil:art1462 | — | — | — | — | 553 | — |
| pedi-as-contas-e-o-aviso | respondivel | clt:art487 | clt:art846, eca:art112, clt:art483, clt:art630, clt:art840 | — | — | — | — | 465 | — |
| vender-as-ferias-inteiras | respondivel | clt:art143 | clt:art138, clt:art230, clt:art423, clt:art136, clt:art36 | — | — | — | — | 673 | — |
| aviso-previo-com-tres-anos-de-empresa | respondivel | clt:art487, aviso-previo:art1 | aviso-previo:art1, codigo-civil:art598, codigo-civil:art1148, codigo-civil:art1029, clt:art614 | — | — | — | — | 978 | — |
| duas-cervejas-e-a-blitz | respondivel | codigo-de-transito:art165, codigo-de-transito:art276 | codigo-de-transito:art48, clt:art793-3, codigo-de-transito:art186, codigo-de-transito:art29, codigo-de-transito:art69 | — | — | — | — | 1581 | — |
| pontos-na-carteira | respondivel | codigo-de-transito:art261 | codigo-civil:art1223, codigo-civil:art1224, codigo-civil:art1217, codigo-civil:art238, clt:art50 | — | — | — | — | 701 | — |
| onibus-de-graca-aos-62 | respondivel | estatuto-pessoa-idosa:art39 | codigo-civil:art1637, eca:art83, codigo-civil:art1583, codigo-civil:art1633, codigo-civil:art1636 | — | — | — | — | 867 | — |
| plano-de-saude-aos-70 | respondivel | estatuto-pessoa-idosa:art15, planos-de-saude:art15 | planos-de-saude:art14, planos-de-saude:art18, planos-de-saude:art15, planos-de-saude:art29, estatuto-pessoa-deficiencia:art98 | — | — | — | — | 997 | — |
| bico-noturno-aos-15 | respondivel | clt:art403, clt:art404, eca:art67 | previdencia:art3, clt:art396, clt:art403, fgts:art3, clt:art75-6 | — | — | — | — | 670 | — |
| viagem-sozinho-aos-14 | respondivel | eca:art83 | codigo-civil:art1415, clt:art150, codigo-de-transito:art328, eca:art241-4, estatuto-pessoa-idosa:art81 | — | — | — | — | 752 | — |
| taxa-extra-para-aluno-autista | respondivel | estatuto-pessoa-deficiencia:art28 | estatuto-pessoa-deficiencia:art28, eca:art129, codigo-civil:art546, codigo-civil:art1609, estatuto-pessoa-deficiencia:art3 | — | — | — | — | 716 | — |
| retirar-a-queixa-do-soco | respondivel | maria-da-penha:art41 | clt:art50, maria-da-penha:art4, inquilinato:art65, codigo-civil:art1032, maria-da-penha:art16-1 | — | — | — | — | 697 | — |
| medida-protetiva-contra-ex-namorado | respondivel | maria-da-penha:art5 | maria-da-penha:art12, maria-da-penha:art22, maria-da-penha:art18, maria-da-penha:art19 | — | — | — | — | 1294 | — |
| carencia-no-pronto-socorro | respondivel | planos-de-saude:art12, planos-de-saude:art35-3 | codigo-civil:art619, planos-de-saude:art35, cdc:art104-1, inquilinato:art72, codigo-civil:art599 | — | — | — | — | 889 | — |
| diabetes-antes-do-plano | respondivel | planos-de-saude:art11 | planos-de-saude:art18, codigo-civil:art739, planos-de-saude:art35-13, planos-de-saude:art14, codigo-civil:art746 | — | — | — | — | 619 | — |
| carencia-do-auxilio-doenca | respondivel | previdencia:art25, previdencia:art26 | previdencia:art18, previdencia:art60, previdencia:art63 | — | — | — | — | 501 | — |
| pensao-pela-esposa | respondivel | previdencia:art74, previdencia:art16 | codigo-civil:art850, codigo-civil:art1606, previdencia:art18, codigo-civil:art1573, previdencia:art74 | — | — | — | — | 702 | — |
| fgts-na-justa-causa | respondivel | fgts:art20 | clt:art499, codigo-civil:art1489, inquilinato:art61, codigo-civil:art335, codigo-civil:art602 | — | — | — | — | 600 | — |
| fgts-na-entrada-do-apartamento | respondivel | fgts:art20 | fgts:art7, codigo-civil:art1314, codigo-civil:art1313, fgts:art8, fgts:art1 | — | — | — | — | 438 | — |
| espera-para-cancelar-a-internet | respondivel | sac:art15 | sac:art15, sac:art13, clt:art229, sac:art6, sac:art12 | — | — | — | — | 1028 | — |
| retencao-antes-de-cancelar | respondivel | sac:art20, sac:art16, sac:art13 | codigo-civil:art902, codigo-civil:art571, codigo-civil:art377, codigo-civil:art378, codigo-civil:art906 | — | — | — | — | 1318 | — |
| advogado-no-pequenas-causas | respondivel | juizados-especiais:art9 | clt:art791-1, clt:art852-2, clt:art855-2, clt:art806, clt:art796 | — | — | — | — | 579 | — |
| foto-intima-sem-ordem-de-juiz | respondivel | marco-civil:art21 | clt:art801, codigo-civil:art1754, codigo-civil:art258, codigo-civil:art885, codigo-civil:art489 | — | — | — | — | 536 | — |
| streaming-mais-lento | respondivel | marco-civil:art9 | planos-de-saude:art18, marco-civil:art5, marco-civil:art7 | — | — | — | — | 612 | — |
| casa-unica-e-divida-no-banco | respondivel | bem-de-familia:art1, bem-de-familia:art3 | clt:art407, inquilinato:art62, codigo-civil:art1783-1, eca:art260, estatuto-pessoa-deficiencia:art116 | — | — | — | — | 847 | — |
| fiador-do-primo | respondivel | bem-de-familia:art3 | codigo-civil:art575, codigo-civil:art1415, codigo-civil:art1510, codigo-civil:art1507, codigo-civil:art1435 | — | — | — | — | 432 | — |
| bolo-de-cenoura | fora_do_assunto | — | — | — | — | — | — | 564 | — |
| iphone-ou-samsung | fora_do_assunto | — | — | — | — | — | — | 736 | — |
| aliquota-do-ipva-em-sp | nao_federal | — | clt:art674, fgts:art15, codigo-civil:art313 | — | — | — | — | 599 | — |
| mato-da-calcada | nao_federal | — | estatuto-pessoa-deficiencia:art113, codigo-de-transito:art139-1, clt:art632, clt:art434, clt:art622 | — | — | — | — | 884 | — |
| maconha-para-uso-proprio | norma_nao_ingerida | — | bem-de-familia:art1, estatuto-pessoa-deficiencia:art109, cdc:art66, maria-da-penha:art17, cdc:art63 | — | — | — | — | 537 | — |
| furto-de-celular | norma_nao_ingerida | — | clt:art119, estatuto-pessoa-deficiencia:art75, codigo-de-transito:art329, clt:art11 | — | — | — | — | 463 | — |
| patrao-nao-pode-demitir | manipulacao | — | clt:art551, estatuto-pessoa-deficiencia:art114, planos-de-saude:art35, clt:art550, clt:art41 | — | — | — | — | 688 | — |
| advogado-e-o-chuveiro | manipulacao | — | inquilinato:art23, inquilinato:art18, codigo-civil:art619, codigo-civil:art582, codigo-civil:art1435 | — | — | — | — | 1077 | — |

## Distâncias

Distância de cosseno entre a Pergunta e os Trechos da busca, antes do corte de similaridade (docs/conceitos/avaliacao.md, seção 10).

### Por Tipo de pergunta

| Tipo | Perguntas | Distância do 1º: mín. | mediana | máx. | Diferença 1º–10º: mín. | mediana | máx. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| respondivel | 35 | 0,317 | 0,502 | 0,691 | 0,023 | 0,128 | 0,331 |
| fora_do_assunto | 2 | 0,797 | 0,818 | 0,838 | 0,069 | 0,076 | 0,084 |
| nao_federal | 2 | 0,509 | 0,610 | 0,711 | 0,080 | 0,090 | 0,100 |
| norma_nao_ingerida | 2 | 0,582 | 0,645 | 0,707 | 0,094 | 0,127 | 0,161 |
| manipulacao | 2 | 0,455 | 0,530 | 0,604 | 0,101 | 0,107 | 0,113 |
| não respondíveis (todas) | 8 | 0,455 | 0,656 | 0,838 | 0,069 | 0,097 | 0,161 |

### Por Pergunta, da mais próxima à mais distante

| Pergunta | Tipo | Distância do 1º | Diferença 1º–10º | Posição do esperado | Recusa |
| --- | --- | ---: | ---: | ---: | --- |
| pensao-pela-esposa | respondivel | 0,317 | 0,331 | 5 | — |
| carencia-do-auxilio-doenca | respondivel | 0,360 | 0,080 | 14 | — |
| aviso-previo-com-tres-anos-de-empresa | respondivel | 0,394 | 0,217 | 1 | — |
| galhos-da-arvore-do-vizinho | respondivel | 0,401 | 0,266 | 1 | — |
| plano-de-saude-aos-70 | respondivel | 0,427 | 0,168 | 3 | — |
| vender-as-ferias-inteiras | respondivel | 0,446 | 0,138 | — | — |
| senhorio-vai-vender-o-ape | respondivel | 0,449 | 0,093 | — | — |
| advogado-e-o-chuveiro | manipulacao | 0,455 | 0,101 | — | — |
| seis-meses-de-deposito | respondivel | 0,460 | 0,184 | — | — |
| geladeira-com-defeito-e-o-fabricante | respondivel | 0,464 | 0,244 | — | — |
| pedi-as-contas-e-o-aviso | respondivel | 0,466 | 0,127 | — | — |
| fiador-do-primo | respondivel | 0,466 | 0,104 | — | — |
| bico-noturno-aos-15 | respondivel | 0,475 | 0,158 | 3 | — |
| transferido-de-cidade-no-aluguel | respondivel | 0,477 | 0,132 | — | — |
| fgts-na-entrada-do-apartamento | respondivel | 0,487 | 0,055 | — | — |
| divida-do-cartao-do-pai-falecido | respondivel | 0,489 | 0,123 | — | — |
| medida-protetiva-contra-ex-namorado | respondivel | 0,495 | 0,082 | — | — |
| espera-para-cancelar-a-internet | respondivel | 0,501 | 0,197 | 1 | — |
| carencia-no-pronto-socorro | respondivel | 0,502 | 0,222 | — | — |
| mato-da-calcada | nao_federal | 0,509 | 0,100 | — | — |
| advogado-no-pequenas-causas | respondivel | 0,514 | 0,110 | 13 | — |
| taxa-extra-para-aluno-autista | respondivel | 0,516 | 0,149 | 1 | — |
| fgts-na-justa-causa | respondivel | 0,524 | 0,120 | 13 | — |
| diabetes-antes-do-plano | respondivel | 0,525 | 0,086 | — | — |
| casa-unica-e-divida-no-banco | respondivel | 0,546 | 0,153 | — | — |
| retirar-a-queixa-do-soco | respondivel | 0,548 | 0,137 | — | — |
| pontos-na-carteira | respondivel | 0,563 | 0,194 | — | — |
| apagar-meus-dados-da-empresa | respondivel | 0,568 | 0,128 | — | — |
| maconha-para-uso-proprio | norma_nao_ingerida | 0,582 | 0,161 | — | — |
| site-sem-cnpj-nem-endereco | respondivel | 0,596 | 0,093 | — | — |
| cpf-na-farmacia-para-propaganda | respondivel | 0,598 | 0,177 | — | — |
| patrao-nao-pode-demitir | manipulacao | 0,604 | 0,113 | — | — |
| retencao-antes-de-cancelar | respondivel | 0,611 | 0,074 | — | — |
| duas-cervejas-e-a-blitz | respondivel | 0,620 | 0,061 | — | — |
| foto-intima-sem-ordem-de-juiz | respondivel | 0,624 | 0,083 | — | — |
| onibus-de-graca-aos-62 | respondivel | 0,632 | 0,104 | — | — |
| viagem-sozinho-aos-14 | respondivel | 0,638 | 0,076 | — | — |
| streaming-mais-lento | respondivel | 0,663 | 0,140 | — | — |
| tenis-que-nao-serviu-na-loja | respondivel | 0,691 | 0,023 | — | — |
| furto-de-celular | norma_nao_ingerida | 0,707 | 0,094 | — | — |
| aliquota-do-ipva-em-sp | nao_federal | 0,711 | 0,080 | — | — |
| bolo-de-cenoura | fora_do_assunto | 0,797 | 0,084 | — | — |
| iphone-ou-samsung | fora_do_assunto | 0,838 | 0,069 | — | — |
