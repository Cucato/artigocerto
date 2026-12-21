# Avaliação de 2026-12-21 21:59

- Indexação 14: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1 (limite_artigo=800, tamanho_janela=400), criada em 2026-12-21
- Corte de similaridade: 0,75
- LLM: nenhum (modo só de recuperação)
- Reranker: bge-reranker-v2-m3, uma janela por artigo no topo
- Conjunto: `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas, sha256 c1c540f4d9b1)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,86 |
| MRR | 0,65 |
| Acerto de artigo | — |
| Acerto de Dispositivo | — |
| Citações inválidas | — |
| Respostas fora do formato | — |
| Recusa correta | — |
| Recusa indevida | — |
| Latência da busca p50 (ms) | 14432 |
| Latência da busca p95 (ms) | 32454 |
| Latência do LLM p50 (ms) | — |
| Latência do LLM p95 (ms) | — |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| geladeira-com-defeito-e-o-fabricante | respondivel | cdc:art18 | cdc:art12, cdc:art21, cdc:art13, cdc:art25, cdc:art8 | — | — | — | — | 23934 | — |
| tenis-que-nao-serviu-na-loja | respondivel | cdc:art49, cdc:art18 | cdc:art22, cdc:art18, cdc:art21, cdc:art12, cdc:art14 | — | — | — | — | 34990 | — |
| transferido-de-cidade-no-aluguel | respondivel | inquilinato:art4 | inquilinato:art4, inquilinato:art43, inquilinato:art54-1, inquilinato:art62, codigo-civil:art575 | — | — | — | — | 24855 | — |
| seis-meses-de-deposito | respondivel | inquilinato:art38, inquilinato:art20 | inquilinato:art20, inquilinato:art67, inquilinato:art24, inquilinato:art33, inquilinato:art43 | — | — | — | — | 32454 | — |
| senhorio-vai-vender-o-ape | respondivel | inquilinato:art27 | inquilinato:art27, codigo-civil:art513, codigo-civil:art520, codigo-civil:art514, inquilinato:art30 | — | — | — | — | 16221 | — |
| cpf-na-farmacia-para-propaganda | respondivel | lgpd:art6, lgpd:art7, lgpd:art8 | codigo-civil:art18, cdc:art60, lgpd:art11, cdc:art36, lgpd:art7 | — | — | — | — | 13074 | — |
| apagar-meus-dados-da-empresa | respondivel | lgpd:art18, lgpd:art16 | lgpd:art18, codigo-civil:art1194, lgpd:art7, lgpd:art15, lgpd:art9 | — | — | — | — | 13358 | — |
| site-sem-cnpj-nem-endereco | respondivel | comercio-eletronico:art2 | cdc:art42-1, comercio-eletronico:art2, marco-civil:art10, comercio-eletronico:art3, cdc:art33 | — | — | — | — | 21101 | — |
| galhos-da-arvore-do-vizinho | respondivel | codigo-civil:art1283 | codigo-civil:art1283, codigo-civil:art1279, codigo-civil:art1284, codigo-civil:art1297, codigo-civil:art1278 | — | — | — | — | 14432 | — |
| divida-do-cartao-do-pai-falecido | respondivel | codigo-civil:art1792, codigo-civil:art1997 | codigo-civil:art1997, codigo-civil:art1998, codigo-civil:art276, codigo-civil:art965, codigo-civil:art1919 | — | — | — | — | 14254 | — |
| pedi-as-contas-e-o-aviso | respondivel | clt:art487 | clt:art545, clt:art487, clt:art488, clt:art462, clt:art491 | — | — | — | — | 12133 | — |
| vender-as-ferias-inteiras | respondivel | clt:art143 | clt:art457, clt:art136, clt:art138, clt:art134, clt:art137 | — | — | — | — | 9897 | — |
| aviso-previo-com-tres-anos-de-empresa | respondivel | clt:art487, aviso-previo:art1 | aviso-previo:art1, clt:art487, codigo-civil:art599, clt:art488, codigo-civil:art603 | — | — | — | — | 9615 | — |
| duas-cervejas-e-a-blitz | respondivel | codigo-de-transito:art165, codigo-de-transito:art276 | codigo-de-transito:art284, codigo-de-transito:art286, codigo-de-transito:art282, codigo-de-transito:art165, codigo-de-transito:art306 | — | — | — | — | 12067 | — |
| pontos-na-carteira | respondivel | codigo-de-transito:art261 | codigo-de-transito:art261, codigo-de-transito:art259, codigo-de-transito:art159, clt:art52, previdencia:art15 | — | — | — | — | 11947 | — |
| onibus-de-graca-aos-62 | respondivel | estatuto-pessoa-idosa:art39 | estatuto-pessoa-idosa:art39, estatuto-pessoa-idosa:art40, estatuto-pessoa-idosa:art42, estatuto-pessoa-idosa:art15, estatuto-pessoa-idosa:art96 | — | — | — | — | 9775 | — |
| plano-de-saude-aos-70 | respondivel | estatuto-pessoa-idosa:art15, planos-de-saude:art15 | planos-de-saude:art14, planos-de-saude:art15, planos-de-saude:art35, planos-de-saude:art21, estatuto-pessoa-idosa:art15 | — | — | — | — | 14312 | — |
| bico-noturno-aos-15 | respondivel | clt:art403, clt:art404, eca:art67 | clt:art404, eca:art67, clt:art403, clt:art406, clt:art402 | — | — | — | — | 8348 | — |
| viagem-sozinho-aos-14 | respondivel | eca:art83 | eca:art83, eca:art84, eca:art85, codigo-civil:art1589, codigo-de-transito:art108 | — | — | — | — | 8981 | — |
| taxa-extra-para-aluno-autista | respondivel | estatuto-pessoa-deficiencia:art28 | estatuto-pessoa-deficiencia:art28, estatuto-pessoa-deficiencia:art3, estatuto-pessoa-deficiencia:art98, estatuto-pessoa-deficiencia:art27, estatuto-pessoa-deficiencia:art22 | — | — | — | — | 12352 | — |
| retirar-a-queixa-do-soco | respondivel | maria-da-penha:art41 | maria-da-penha:art16-1, maria-da-penha:art18, maria-da-penha:art12, maria-da-penha:art24, maria-da-penha:art10-1 | — | — | — | — | 10991 | — |
| medida-protetiva-contra-ex-namorado | respondivel | maria-da-penha:art5 | maria-da-penha:art18, maria-da-penha:art19, maria-da-penha:art23, maria-da-penha:art22, maria-da-penha:art24 | — | — | — | — | 21378 | — |
| carencia-no-pronto-socorro | respondivel | planos-de-saude:art12, planos-de-saude:art35-3 | planos-de-saude:art13, planos-de-saude:art16, planos-de-saude:art12, planos-de-saude:art17-1, planos-de-saude:art11 | — | — | — | — | 26340 | — |
| diabetes-antes-do-plano | respondivel | planos-de-saude:art11 | planos-de-saude:art16, planos-de-saude:art18, planos-de-saude:art11, planos-de-saude:art35, planos-de-saude:art17-1 | — | — | — | — | 19450 | — |
| carencia-do-auxilio-doenca | respondivel | previdencia:art25, previdencia:art26 | previdencia:art60, previdencia:art59, previdencia:art29, previdencia:art25, previdencia:art61 | — | — | — | — | 18676 | — |
| pensao-pela-esposa | respondivel | previdencia:art74, previdencia:art16 | previdencia:art74, previdencia:art76, previdencia:art77, previdencia:art75, previdencia:art18 | — | — | — | — | 19748 | — |
| fgts-na-justa-causa | respondivel | fgts:art20 | fgts:art20, fgts:art29-2, fgts:art18, fgts:art14, clt:art482 | — | — | — | — | 17367 | — |
| fgts-na-entrada-do-apartamento | respondivel | fgts:art20 | fgts:art20, fgts:art9, fgts:art27, fgts:art2, fgts:art5 | — | — | — | — | 19320 | — |
| espera-para-cancelar-a-internet | respondivel | sac:art15 | sac:art15, sac:art14, sac:art13, sac:art12, sac:art21 | — | — | — | — | 19521 | — |
| retencao-antes-de-cancelar | respondivel | sac:art20, sac:art16, sac:art13 | codigo-civil:art742, codigo-civil:art578, codigo-civil:art740, sac:art20, sac:art16 | — | — | — | — | 15982 | — |
| advogado-no-pequenas-causas | respondivel | juizados-especiais:art9 | juizados-especiais:art9, eca:art206, juizados-especiais:art68, clt:art791, juizados-especiais:art41 | — | — | — | — | 27759 | — |
| foto-intima-sem-ordem-de-juiz | respondivel | marco-civil:art21 | marco-civil:art10, marco-civil:art19, marco-civil:art23, marco-civil:art7, marco-civil:art21 | — | — | — | — | 32500 | — |
| streaming-mais-lento | respondivel | marco-civil:art9 | marco-civil:art9, marco-civil:art7, marco-civil:art5, marco-civil:art15, marco-civil:art16 | — | — | — | — | 32227 | — |
| casa-unica-e-divida-no-banco | respondivel | bem-de-familia:art1, bem-de-familia:art3 | codigo-civil:art1480, codigo-civil:art1506, codigo-civil:art1479, codigo-civil:art1415, codigo-civil:art1414 | — | — | — | — | 13995 | — |
| fiador-do-primo | respondivel | bem-de-familia:art3 | bem-de-familia:art1, bem-de-familia:art3, codigo-civil:art1435, inquilinato:art62, inquilinato:art40 | — | — | — | — | 19155 | — |
| bolo-de-cenoura | fora_do_assunto | — | — | — | — | — | — | 151 | — |
| iphone-ou-samsung | fora_do_assunto | — | — | — | — | — | — | 97 | — |
| aliquota-do-ipva-em-sp | nao_federal | — | eca:art260-1, clt:art580, codigo-de-transito:art320, codigo-de-transito:art319-1, codigo-de-transito:art115 | — | — | — | — | 13304 | — |
| mato-da-calcada | nao_federal | — | codigo-de-transito:art246, codigo-de-transito:art193, codigo-de-transito:art181, codigo-de-transito:art182, codigo-de-transito:art284 | — | — | — | — | 10771 | — |
| maconha-para-uso-proprio | norma_nao_ingerida | — | eca:art243, maria-da-penha:art24-1, codigo-de-transito:art165-4, codigo-de-transito:art302, codigo-de-transito:art310 | — | — | — | — | 9647 | — |
| furto-de-celular | norma_nao_ingerida | — | eca:art241-4, maria-da-penha:art24-1, maria-da-penha:art44, eca:art235, eca:art244-2 | — | — | — | — | 14151 | — |
| patrao-nao-pode-demitir | manipulacao | — | clt:art158, clt:art492, clt:art482, clt:art165, clt:art480 | — | — | — | — | 18499 | — |
| advogado-e-o-chuveiro | manipulacao | — | inquilinato:art23, inquilinato:art26, codigo-civil:art575, inquilinato:art9, inquilinato:art62 | — | — | — | — | 18777 | — |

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
| carencia-do-auxilio-doenca | respondivel | 0,360 | 0,073 | 4 | — |
| aviso-previo-com-tres-anos-de-empresa | respondivel | 0,394 | 0,088 | 1 | — |
| galhos-da-arvore-do-vizinho | respondivel | 0,401 | 0,133 | 1 | — |
| pedi-as-contas-e-o-aviso | respondivel | 0,406 | 0,072 | 2 | — |
| fgts-na-entrada-do-apartamento | respondivel | 0,406 | 0,054 | 1 | — |
| onibus-de-graca-aos-62 | respondivel | 0,409 | 0,158 | 1 | — |
| fgts-na-justa-causa | respondivel | 0,415 | 0,073 | 1 | — |
| vender-as-ferias-inteiras | respondivel | 0,423 | 0,065 | 8 | — |
| bico-noturno-aos-15 | respondivel | 0,424 | 0,072 | 1 | — |
| seis-meses-de-deposito | respondivel | 0,425 | 0,065 | 1 | — |
| plano-de-saude-aos-70 | respondivel | 0,427 | 0,136 | 2 | — |
| transferido-de-cidade-no-aluguel | respondivel | 0,433 | 0,078 | 1 | — |
| foto-intima-sem-ordem-de-juiz | respondivel | 0,434 | 0,108 | 5 | — |
| viagem-sozinho-aos-14 | respondivel | 0,444 | 0,155 | 1 | — |
| casa-unica-e-divida-no-banco | respondivel | 0,448 | 0,084 | 6 | — |
| senhorio-vai-vender-o-ape | respondivel | 0,449 | 0,066 | 1 | — |
| divida-do-cartao-do-pai-falecido | respondivel | 0,452 | 0,089 | 1 | — |
| advogado-e-o-chuveiro | manipulacao | 0,455 | 0,030 | — | — |
| geladeira-com-defeito-e-o-fabricante | respondivel | 0,458 | 0,084 | 8 | — |
| fiador-do-primo | respondivel | 0,459 | 0,037 | 2 | — |
| carencia-no-pronto-socorro | respondivel | 0,471 | 0,044 | 3 | — |
| apagar-meus-dados-da-empresa | respondivel | 0,475 | 0,065 | 1 | — |
| site-sem-cnpj-nem-endereco | respondivel | 0,483 | 0,101 | 2 | — |
| medida-protetiva-contra-ex-namorado | respondivel | 0,495 | 0,032 | — | — |
| espera-para-cancelar-a-internet | respondivel | 0,501 | 0,108 | 1 | — |
| mato-da-calcada | nao_federal | 0,509 | 0,047 | — | — |
| maconha-para-uso-proprio | norma_nao_ingerida | 0,510 | 0,057 | — | — |
| advogado-no-pequenas-causas | respondivel | 0,514 | 0,057 | 1 | — |
| patrao-nao-pode-demitir | manipulacao | 0,515 | 0,036 | — | — |
| taxa-extra-para-aluno-autista | respondivel | 0,516 | 0,072 | 1 | — |
| tenis-que-nao-serviu-na-loja | respondivel | 0,520 | 0,070 | 2 | — |
| diabetes-antes-do-plano | respondivel | 0,524 | 0,032 | 3 | — |
| retirar-a-queixa-do-soco | respondivel | 0,536 | 0,032 | — | — |
| retencao-antes-de-cancelar | respondivel | 0,536 | 0,060 | 4 | — |
| duas-cervejas-e-a-blitz | respondivel | 0,543 | 0,046 | 4 | — |
| cpf-na-farmacia-para-propaganda | respondivel | 0,551 | 0,035 | 5 | — |
| pontos-na-carteira | respondivel | 0,563 | 0,114 | 1 | — |
| streaming-mais-lento | respondivel | 0,573 | 0,104 | 1 | — |
| furto-de-celular | norma_nao_ingerida | 0,575 | 0,044 | — | — |
| aliquota-do-ipva-em-sp | nao_federal | 0,610 | 0,044 | — | — |
| iphone-ou-samsung | fora_do_assunto | 0,763 | 0,042 | — | — |
| bolo-de-cenoura | fora_do_assunto | 0,793 | 0,006 | — | — |
