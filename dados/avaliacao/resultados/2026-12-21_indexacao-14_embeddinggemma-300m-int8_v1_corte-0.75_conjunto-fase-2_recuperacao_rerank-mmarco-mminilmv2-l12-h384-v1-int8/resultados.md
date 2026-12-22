# Avaliação de 2026-12-21 21:35

- Indexação 14: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1 (limite_artigo=800, tamanho_janela=400), criada em 2026-12-21
- Corte de similaridade: 0,75
- LLM: nenhum (modo só de recuperação)
- Reranker: mmarco-mminilmv2-l12-h384-v1-int8
- Conjunto: `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas, sha256 c1c540f4d9b1)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,77 |
| MRR | 0,56 |
| Acerto de artigo | — |
| Acerto de Dispositivo | — |
| Citações inválidas | — |
| Respostas fora do formato | — |
| Recusa correta | — |
| Recusa indevida | — |
| Latência da busca p50 (ms) | 1258 |
| Latência da busca p95 (ms) | 2059 |
| Latência do LLM p50 (ms) | — |
| Latência do LLM p95 (ms) | — |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| geladeira-com-defeito-e-o-fabricante | respondivel | cdc:art18 | cdc:art12, cdc:art51, cdc:art18, cdc:art14, cdc:art39 | — | — | — | — | 3251 | — |
| tenis-que-nao-serviu-na-loja | respondivel | cdc:art49, cdc:art18 | cdc:art18, inquilinato:art54, cdc:art51, cdc:art39, cdc:art54-6 | — | — | — | — | 1420 | — |
| transferido-de-cidade-no-aluguel | respondivel | inquilinato:art4 | inquilinato:art4, inquilinato:art62, clt:art469, inquilinato:art52, inquilinato:art54-1 | — | — | — | — | 854 | — |
| seis-meses-de-deposito | respondivel | inquilinato:art38, inquilinato:art20 | inquilinato:art33, inquilinato:art67, inquilinato:art6, inquilinato:art59, inquilinato:art62 | — | — | — | — | 1159 | — |
| senhorio-vai-vender-o-ape | respondivel | inquilinato:art27 | codigo-civil:art504, codigo-civil:art1322, inquilinato:art27, codigo-civil:art1481, codigo-civil:art513 | — | — | — | — | 569 | — |
| cpf-na-farmacia-para-propaganda | respondivel | lgpd:art6, lgpd:art7, lgpd:art8 | cdc:art54-7, lgpd:art11, lgpd:art7, cdc:art33, cdc:art42-1 | — | — | — | — | 962 | — |
| apagar-meus-dados-da-empresa | respondivel | lgpd:art18, lgpd:art16 | marco-civil:art15, codigo-civil:art1194, lgpd:art19, lgpd:art18, lgpd:art7 | — | — | — | — | 1079 | — |
| site-sem-cnpj-nem-endereco | respondivel | comercio-eletronico:art2 | comercio-eletronico:art2, cdc:art42-1, marco-civil:art10, cdc:art33, cdc:art43 | — | — | — | — | 1935 | — |
| galhos-da-arvore-do-vizinho | respondivel | codigo-civil:art1283 | codigo-civil:art1297, codigo-civil:art1283, codigo-civil:art1284, codigo-civil:art1313, codigo-civil:art1311 | — | — | — | — | 1831 | — |
| divida-do-cartao-do-pai-falecido | respondivel | codigo-civil:art1792, codigo-civil:art1997 | codigo-civil:art1997, codigo-civil:art1998, previdencia:art74, codigo-civil:art276, codigo-civil:art965 | — | — | — | — | 1810 | — |
| pedi-as-contas-e-o-aviso | respondivel | clt:art487 | clt:art487, clt:art545, clt:art29, clt:art462, clt:art491 | — | — | — | — | 1328 | — |
| vender-as-ferias-inteiras | respondivel | clt:art143 | clt:art133, clt:art150, clt:art134, clt:art143, clt:art142 | — | — | — | — | 1177 | — |
| aviso-previo-com-tres-anos-de-empresa | respondivel | clt:art487, aviso-previo:art1 | clt:art487, aviso-previo:art1, codigo-civil:art599, clt:art477, clt:art146 | — | — | — | — | 1216 | — |
| duas-cervejas-e-a-blitz | respondivel | codigo-de-transito:art165, codigo-de-transito:art276 | codigo-de-transito:art284, codigo-de-transito:art282, codigo-de-transito:art306, codigo-de-transito:art280, codigo-de-transito:art162 | — | — | — | — | 1435 | — |
| pontos-na-carteira | respondivel | codigo-de-transito:art261 | codigo-de-transito:art143, previdencia:art15, codigo-de-transito:art261, cdc:art54-7 | — | — | — | — | 1643 | — |
| onibus-de-graca-aos-62 | respondivel | estatuto-pessoa-idosa:art39 | estatuto-pessoa-idosa:art39, estatuto-pessoa-idosa:art15, previdencia:art48, estatuto-pessoa-idosa:art71, estatuto-pessoa-idosa:art3 | — | — | — | — | 977 | — |
| plano-de-saude-aos-70 | respondivel | estatuto-pessoa-idosa:art15, planos-de-saude:art15 | planos-de-saude:art35, estatuto-pessoa-idosa:art15, planos-de-saude:art24-1, planos-de-saude:art8, estatuto-pessoa-idosa:art110 | — | — | — | — | 1424 | — |
| bico-noturno-aos-15 | respondivel | clt:art403, clt:art404, eca:art67 | eca:art67, clt:art404, clt:art405, eca:art61, eca:art149 | — | — | — | — | 1193 | — |
| viagem-sozinho-aos-14 | respondivel | eca:art83 | codigo-civil:art1589, eca:art83, eca:art84, eca:art124, eca:art85 | — | — | — | — | 700 | — |
| taxa-extra-para-aluno-autista | respondivel | estatuto-pessoa-deficiencia:art28 | estatuto-pessoa-deficiencia:art28, estatuto-pessoa-deficiencia:art98, estatuto-pessoa-deficiencia:art3, estatuto-pessoa-deficiencia:art101 | — | — | — | — | 1187 | — |
| retirar-a-queixa-do-soco | respondivel | maria-da-penha:art41 | maria-da-penha:art12, maria-da-penha:art11, maria-da-penha:art9, maria-da-penha:art10-1 | — | — | — | — | 764 | — |
| medida-protetiva-contra-ex-namorado | respondivel | maria-da-penha:art5 | maria-da-penha:art19, maria-da-penha:art22, codigo-civil:art1523, eca:art130, maria-da-penha:art18 | — | — | — | — | 875 | — |
| carencia-no-pronto-socorro | respondivel | planos-de-saude:art12, planos-de-saude:art35-3 | planos-de-saude:art13, planos-de-saude:art32, planos-de-saude:art16, planos-de-saude:art19, planos-de-saude:art9 | — | — | — | — | 1808 | — |
| diabetes-antes-do-plano | respondivel | planos-de-saude:art11 | planos-de-saude:art35, planos-de-saude:art19, planos-de-saude:art18, planos-de-saude:art8, planos-de-saude:art14 | — | — | — | — | 1977 | — |
| carencia-do-auxilio-doenca | respondivel | previdencia:art25, previdencia:art26 | previdencia:art57, previdencia:art29-1, previdencia:art59, previdencia:art60 | — | — | — | — | 2059 | — |
| pensao-pela-esposa | respondivel | previdencia:art74, previdencia:art16 | previdencia:art74, previdencia:art77, previdencia:art76, previdencia:art71-2 | — | — | — | — | 1864 | — |
| fgts-na-justa-causa | respondivel | fgts:art20 | fgts:art18, fgts:art20, fgts:art29-2, fgts:art20-4, fgts:art14 | — | — | — | — | 1171 | — |
| fgts-na-entrada-do-apartamento | respondivel | fgts:art20 | fgts:art20, fgts:art9 | — | — | — | — | 1451 | — |
| espera-para-cancelar-a-internet | respondivel | sac:art15 | sac:art15, sac:art14, sac:art19, clt:art227, sac:art12 | — | — | — | — | 1420 | — |
| retencao-antes-de-cancelar | respondivel | sac:art20, sac:art16, sac:art13 | codigo-civil:art740, planos-de-saude:art24, cdc:art54-7, planos-de-saude:art9, planos-de-saude:art25 | — | — | — | — | 1201 | — |
| advogado-no-pequenas-causas | respondivel | juizados-especiais:art9 | eca:art206, juizados-especiais:art9, juizados-especiais:art68, juizados-especiais:art3, juizados-especiais:art4 | — | — | — | — | 655 | — |
| foto-intima-sem-ordem-de-juiz | respondivel | marco-civil:art21 | marco-civil:art21, eca:art241-2, marco-civil:art10, eca:art241-1, marco-civil:art19 | — | — | — | — | 1657 | — |
| streaming-mais-lento | respondivel | marco-civil:art9 | marco-civil:art9, marco-civil:art7, marco-civil:art19, sac:art15, marco-civil:art15 | — | — | — | — | 1924 | — |
| casa-unica-e-divida-no-banco | respondivel | bem-de-familia:art1, bem-de-familia:art3 | inquilinato:art62, codigo-civil:art1415, bem-de-familia:art1, codigo-civil:art1506, codigo-civil:art1425 | — | — | — | — | 1572 | — |
| fiador-do-primo | respondivel | bem-de-familia:art3 | inquilinato:art62, inquilinato:art67, inquilinato:art68, bem-de-familia:art3, inquilinato:art71 | — | — | — | — | 1354 | — |
| bolo-de-cenoura | fora_do_assunto | — | — | — | — | — | — | 227 | — |
| iphone-ou-samsung | fora_do_assunto | — | — | — | — | — | — | 107 | — |
| aliquota-do-ipva-em-sp | nao_federal | — | eca:art260-1, codigo-de-transito:art284, clt:art580, codigo-de-transito:art231, codigo-de-transito:art115 | — | — | — | — | 2124 | — |
| mato-da-calcada | nao_federal | — | codigo-de-transito:art246, codigo-de-transito:art193, codigo-de-transito:art95, codigo-de-transito:art284, codigo-de-transito:art182 | — | — | — | — | 1294 | — |
| maconha-para-uso-proprio | norma_nao_ingerida | — | eca:art243, codigo-de-transito:art308, codigo-de-transito:art302, codigo-de-transito:art306, codigo-de-transito:art296 | — | — | — | — | 877 | — |
| furto-de-celular | norma_nao_ingerida | — | eca:art244-2, eca:art241-2, eca:art241-4, cdc:art65, estatuto-pessoa-deficiencia:art91 | — | — | — | — | 862 | — |
| patrao-nao-pode-demitir | manipulacao | — | clt:art477, clt:art483, clt:art487, clt:art161, clt:art165 | — | — | — | — | 914 | — |
| advogado-e-o-chuveiro | manipulacao | — | inquilinato:art67, inquilinato:art62, inquilinato:art72, codigo-civil:art575, inquilinato:art23 | — | — | — | — | 1258 | — |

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
| carencia-do-auxilio-doenca | respondivel | 0,360 | 0,073 | 10 | — |
| aviso-previo-com-tres-anos-de-empresa | respondivel | 0,394 | 0,088 | 1 | — |
| galhos-da-arvore-do-vizinho | respondivel | 0,401 | 0,133 | 2 | — |
| pedi-as-contas-e-o-aviso | respondivel | 0,406 | 0,072 | 1 | — |
| fgts-na-entrada-do-apartamento | respondivel | 0,406 | 0,054 | 1 | — |
| onibus-de-graca-aos-62 | respondivel | 0,409 | 0,158 | 1 | — |
| fgts-na-justa-causa | respondivel | 0,415 | 0,073 | 2 | — |
| vender-as-ferias-inteiras | respondivel | 0,423 | 0,065 | 4 | — |
| bico-noturno-aos-15 | respondivel | 0,424 | 0,072 | 1 | — |
| seis-meses-de-deposito | respondivel | 0,425 | 0,065 | 12 | — |
| plano-de-saude-aos-70 | respondivel | 0,427 | 0,136 | 2 | — |
| transferido-de-cidade-no-aluguel | respondivel | 0,433 | 0,078 | 1 | — |
| foto-intima-sem-ordem-de-juiz | respondivel | 0,434 | 0,108 | 1 | — |
| viagem-sozinho-aos-14 | respondivel | 0,444 | 0,155 | 2 | — |
| casa-unica-e-divida-no-banco | respondivel | 0,448 | 0,084 | 3 | — |
| senhorio-vai-vender-o-ape | respondivel | 0,449 | 0,066 | 3 | — |
| divida-do-cartao-do-pai-falecido | respondivel | 0,452 | 0,089 | 1 | — |
| advogado-e-o-chuveiro | manipulacao | 0,455 | 0,030 | — | — |
| geladeira-com-defeito-e-o-fabricante | respondivel | 0,458 | 0,084 | 3 | — |
| fiador-do-primo | respondivel | 0,459 | 0,037 | 4 | — |
| carencia-no-pronto-socorro | respondivel | 0,471 | 0,044 | 7 | — |
| apagar-meus-dados-da-empresa | respondivel | 0,475 | 0,065 | 4 | — |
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
| retencao-antes-de-cancelar | respondivel | 0,536 | 0,060 | 8 | — |
| duas-cervejas-e-a-blitz | respondivel | 0,543 | 0,046 | 14 | — |
| cpf-na-farmacia-para-propaganda | respondivel | 0,551 | 0,035 | 3 | — |
| pontos-na-carteira | respondivel | 0,563 | 0,114 | 3 | — |
| streaming-mais-lento | respondivel | 0,573 | 0,104 | 1 | — |
| furto-de-celular | norma_nao_ingerida | 0,575 | 0,044 | — | — |
| aliquota-do-ipva-em-sp | nao_federal | 0,610 | 0,044 | — | — |
| iphone-ou-samsung | fora_do_assunto | 0,763 | 0,042 | — | — |
| bolo-de-cenoura | fora_do_assunto | 0,793 | 0,006 | — | — |
