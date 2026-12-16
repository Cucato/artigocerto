# Avaliação de 2026-12-16 16:43

- Indexação 12: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking ingenuo (sobreposicao=50, tamanho_janela=200), criada em 2026-12-16
- Corte de similaridade: 2,0
- LLM: nenhum (modo só de recuperação)
- Conjunto: `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas, sha256 c1c540f4d9b1)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,89 |
| MRR | 0,69 |
| Acerto de artigo | — |
| Acerto de Dispositivo | — |
| Citações inválidas | — |
| Respostas fora do formato | — |
| Recusa correta | — |
| Recusa indevida | — |
| Latência da busca p50 (ms) | 300 |
| Latência da busca p95 (ms) | 430 |
| Latência do LLM p50 (ms) | — |
| Latência do LLM p95 (ms) | — |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| geladeira-com-defeito-e-o-fabricante | respondivel | cdc:art18 | cdc:art12, cdc:art13, cdc:art18, cdc:art14, cdc:art17 | — | — | — | — | 2566 | — |
| tenis-que-nao-serviu-na-loja | respondivel | cdc:art49, cdc:art18 | cdc:art18, cdc:art14, cdc:art17, comercio-eletronico:art5, comercio-eletronico:art6, comercio-eletronico:art7, cdc:art12, cdc:art13, cdc:art26, cdc:art25 | — | — | — | — | 430 | — |
| transferido-de-cidade-no-aluguel | respondivel | inquilinato:art4 | inquilinato:art4, inquilinato:art5, inquilinato:art54-1, inquilinato:art55, inquilinato:art56, codigo-civil:art576, codigo-civil:art575, inquilinato:art62, inquilinato:art44, inquilinato:art45, inquilinato:art46 | — | — | — | — | 368 | — |
| seis-meses-de-deposito | respondivel | inquilinato:art38, inquilinato:art20 | inquilinato:art44, inquilinato:art43, inquilinato:art51, inquilinato:art50, inquilinato:art19, inquilinato:art17, inquilinato:art18, inquilinato:art20, inquilinato:art21, inquilinato:art6, inquilinato:art4, inquilinato:art5, inquilinato:art7, inquilinato:art67 | — | — | — | — | 308 | — |
| senhorio-vai-vender-o-ape | respondivel | inquilinato:art27 | inquilinato:art30, inquilinato:art31, inquilinato:art32, codigo-civil:art519, codigo-civil:art517, codigo-civil:art518, codigo-civil:art520, codigo-civil:art521, codigo-civil:art522, codigo-civil:art513, codigo-civil:art514, codigo-civil:art515, codigo-civil:art516, codigo-civil:art492, codigo-civil:art490, codigo-civil:art491, inquilinato:art27, inquilinato:art28, inquilinato:art29 | — | — | — | — | 292 | — |
| cpf-na-farmacia-para-propaganda | respondivel | lgpd:art6, lgpd:art7, lgpd:art8 | comercio-eletronico:art2, comercio-eletronico:art3, cdc:art33, cdc:art32, cdc:art34, cdc:art35, cdc:art37, cdc:art36, planos-de-saude:art20, planos-de-saude:art19, cdc:art71, cdc:art70, cdc:art72, cdc:art73 | — | — | — | — | 300 | — |
| apagar-meus-dados-da-empresa | respondivel | lgpd:art18, lgpd:art16 | lgpd:art18, lgpd:art19, lgpd:art8, lgpd:art7, lgpd:art10, lgpd:art9 | — | — | — | — | 300 | — |
| site-sem-cnpj-nem-endereco | respondivel | comercio-eletronico:art2 | comercio-eletronico:art2, comercio-eletronico:art3, codigo-civil:art1142, codigo-civil:art1143, codigo-civil:art1144, comercio-eletronico:art1, comercio-eletronico:art4, cdc:art33, cdc:art32, cdc:art34, cdc:art35 | — | — | — | — | 302 | — |
| galhos-da-arvore-do-vizinho | respondivel | codigo-civil:art1283 | codigo-civil:art1285, codigo-civil:art1282, codigo-civil:art1283, codigo-civil:art1284, codigo-civil:art1281, codigo-civil:art1279, codigo-civil:art1280, codigo-civil:art1313, codigo-civil:art1312, codigo-civil:art1278, codigo-civil:art1277, codigo-civil:art1311, codigo-civil:art1309, codigo-civil:art1310 | — | — | — | — | 299 | — |
| divida-do-cartao-do-pai-falecido | respondivel | codigo-civil:art1792, codigo-civil:art1997 | codigo-civil:art965, codigo-civil:art1997, codigo-civil:art1998, codigo-civil:art1999, codigo-civil:art1996, codigo-civil:art2000, codigo-civil:art2001, codigo-civil:art2002, codigo-civil:art1918, codigo-civil:art1917, codigo-civil:art1919, codigo-civil:art1920 | — | — | — | — | 300 | — |
| pedi-as-contas-e-o-aviso | respondivel | clt:art487 | clt:art487, clt:art489, clt:art490, clt:art491, clt:art492, clt:art493, clt:art494, clt:art488, clt:art29 | — | — | — | — | 300 | — |
| vender-as-ferias-inteiras | respondivel | clt:art143 | clt:art143, clt:art144, clt:art145, clt:art142, clt:art146, clt:art137, clt:art136, clt:art138, clt:art139 | — | — | — | — | 234 | — |
| aviso-previo-com-tres-anos-de-empresa | respondivel | clt:art487, aviso-previo:art1 | clt:art492, clt:art491, clt:art493, clt:art494, clt:art487, clt:art499, clt:art500, clt:art501, aviso-previo:art1, aviso-previo:art2, clt:art488, clt:art489 | — | — | — | — | 301 | — |
| duas-cervejas-e-a-blitz | respondivel | codigo-de-transito:art165, codigo-de-transito:art276 | codigo-de-transito:art275, codigo-de-transito:art276, codigo-de-transito:art277, codigo-de-transito:art165-1, codigo-de-transito:art165, codigo-de-transito:art306, codigo-de-transito:art305, codigo-de-transito:art164, codigo-de-transito:art270 | — | — | — | — | 308 | — |
| pontos-na-carteira | respondivel | codigo-de-transito:art261 | codigo-de-transito:art261, clt:art57, clt:art51, clt:art52, clt:art55, clt:art58, codigo-de-transito:art259, codigo-de-transito:art258 | — | — | — | — | 291 | — |
| onibus-de-graca-aos-62 | respondivel | estatuto-pessoa-idosa:art39 | estatuto-pessoa-idosa:art39, estatuto-pessoa-idosa:art38, estatuto-pessoa-idosa:art40, estatuto-pessoa-idosa:art41, estatuto-pessoa-idosa:art42, estatuto-pessoa-idosa:art43, estatuto-pessoa-idosa:art44, estatuto-pessoa-idosa:art45, estatuto-pessoa-idosa:art71, estatuto-pessoa-idosa:art68, estatuto-pessoa-idosa:art69, estatuto-pessoa-idosa:art70 | — | — | — | — | 329 | — |
| plano-de-saude-aos-70 | respondivel | estatuto-pessoa-idosa:art15, planos-de-saude:art15 | planos-de-saude:art15, planos-de-saude:art13, planos-de-saude:art14, planos-de-saude:art16, planos-de-saude:art35, planos-de-saude:art31, planos-de-saude:art32 | — | — | — | — | 303 | — |
| bico-noturno-aos-15 | respondivel | clt:art403, clt:art404, eca:art67 | clt:art403, clt:art402, clt:art404, clt:art405, clt:art424, clt:art425, clt:art426, clt:art427, clt:art413, clt:art414, clt:art415, clt:art416, clt:art423 | — | — | — | — | 369 | — |
| viagem-sozinho-aos-14 | respondivel | eca:art83 | eca:art83, eca:art84, eca:art85, eca:art86, eca:art87, codigo-de-transito:art108, codigo-de-transito:art107, codigo-de-transito:art109, eca:art81, eca:art82, eca:art52 | — | — | — | — | 299 | — |
| taxa-extra-para-aluno-autista | respondivel | estatuto-pessoa-deficiencia:art28 | estatuto-pessoa-deficiencia:art22, estatuto-pessoa-deficiencia:art21, estatuto-pessoa-deficiencia:art23, estatuto-pessoa-deficiencia:art98, estatuto-pessoa-deficiencia:art28, eca:art54, eca:art55, estatuto-pessoa-deficiencia:art27, estatuto-pessoa-deficiencia:art26 | — | — | — | — | 300 | — |
| retirar-a-queixa-do-soco | respondivel | maria-da-penha:art41 | maria-da-penha:art14-1, maria-da-penha:art15, maria-da-penha:art12, maria-da-penha:art12-1, maria-da-penha:art16-1, maria-da-penha:art16, maria-da-penha:art17, maria-da-penha:art14, maria-da-penha:art13, maria-da-penha:art11 | — | — | — | — | 300 | — |
| medida-protetiva-contra-ex-namorado | respondivel | maria-da-penha:art5 | maria-da-penha:art22, maria-da-penha:art23, maria-da-penha:art14-1, maria-da-penha:art15, maria-da-penha:art19, maria-da-penha:art18, maria-da-penha:art17-1, maria-da-penha:art14, maria-da-penha:art13 | — | — | — | — | 415 | — |
| carencia-no-pronto-socorro | respondivel | planos-de-saude:art12, planos-de-saude:art35-3 | planos-de-saude:art13, planos-de-saude:art14, planos-de-saude:art15, planos-de-saude:art8, planos-de-saude:art9, planos-de-saude:art34, planos-de-saude:art32, planos-de-saude:art33, planos-de-saude:art12, planos-de-saude:art35-9, planos-de-saude:art35-8, planos-de-saude:art35-10 | — | — | — | — | 685 | — |
| diabetes-antes-do-plano | respondivel | planos-de-saude:art11 | planos-de-saude:art13, planos-de-saude:art14, planos-de-saude:art15, planos-de-saude:art18, planos-de-saude:art17-1, planos-de-saude:art10, planos-de-saude:art17 | — | — | — | — | 300 | — |
| carencia-do-auxilio-doenca | respondivel | previdencia:art25, previdencia:art26 | previdencia:art29-1, previdencia:art29, previdencia:art60, previdencia:art142, previdencia:art25, previdencia:art23, previdencia:art24, previdencia:art59 | — | — | — | — | 300 | — |
| pensao-pela-esposa | respondivel | previdencia:art74, previdencia:art16 | previdencia:art76, previdencia:art75, previdencia:art74, previdencia:art73-1, previdencia:art77 | — | — | — | — | 405 | — |
| fgts-na-justa-causa | respondivel | fgts:art20 | fgts:art18, clt:art484-1, clt:art499, clt:art500, clt:art501, fgts:art20, fgts:art19-1 | — | — | — | — | 294 | — |
| fgts-na-entrada-do-apartamento | respondivel | fgts:art20 | fgts:art20, fgts:art9 | — | — | — | — | 301 | — |
| espera-para-cancelar-a-internet | respondivel | sac:art15 | sac:art15, sac:art14, sac:art20, sac:art19, sac:art13, sac:art16 | — | — | — | — | 306 | — |
| retencao-antes-de-cancelar | respondivel | sac:art20, sac:art16, sac:art13 | sac:art20, sac:art19, sac:art16, sac:art17, sac:art14, sac:art15, planos-de-saude:art9, planos-de-saude:art10 | — | — | — | — | 292 | — |
| advogado-no-pequenas-causas | respondivel | juizados-especiais:art9 | juizados-especiais:art8, juizados-especiais:art9, clt:art791, clt:art791-1, clt:art793, clt:art793-1, clt:art793-2, cdc:art93, cdc:art91, cdc:art92, cdc:art94, cdc:art95 | — | — | — | — | 301 | — |
| foto-intima-sem-ordem-de-juiz | respondivel | marco-civil:art21 | marco-civil:art21, marco-civil:art20, marco-civil:art22, marco-civil:art19, eca:art241-1, eca:art241 | — | — | — | — | 299 | — |
| streaming-mais-lento | respondivel | marco-civil:art9 | marco-civil:art9, marco-civil:art8, marco-civil:art7, marco-civil:art10, marco-civil:art20, marco-civil:art19, marco-civil:art21 | — | — | — | — | 230 | — |
| casa-unica-e-divida-no-banco | respondivel | bem-de-familia:art1, bem-de-familia:art3 | bem-de-familia:art1, bem-de-familia:art2, bem-de-familia:art4, bem-de-familia:art3, bem-de-familia:art5, bem-de-familia:art6, codigo-civil:art1477, codigo-civil:art1474, codigo-civil:art1475, codigo-civil:art1476 | — | — | — | — | 295 | — |
| fiador-do-primo | respondivel | bem-de-familia:art3 | bem-de-familia:art4, bem-de-familia:art3, bem-de-familia:art5, inquilinato:art12, inquilinato:art13, inquilinato:art65, inquilinato:art64, inquilinato:art43, inquilinato:art41, inquilinato:art42, inquilinato:art40 | — | — | — | — | 306 | — |
| bolo-de-cenoura | fora_do_assunto | — | codigo-civil:art1931, codigo-civil:art1929, codigo-civil:art1930, codigo-civil:art1932, clt:art82, clt:art81, clt:art83, eca:art260-1, eca:art260, codigo-civil:art2041, codigo-civil:art2040, codigo-civil:art2042, previdencia:art103 | — | — | — | — | 370 | — |
| iphone-ou-samsung | fora_do_assunto | — | cdc:art18, sac:art15, planos-de-saude:art18, planos-de-saude:art17-1, sac:art6, sac:art5, sac:art7, sac:art8, sac:art20, sac:art19 | — | — | — | — | 300 | — |
| aliquota-do-ipva-em-sp | nao_federal | — | codigo-de-transito:art320, codigo-de-transito:art319-1, codigo-de-transito:art231, codigo-de-transito:art328 | — | — | — | — | 304 | — |
| mato-da-calcada | nao_federal | — | codigo-de-transito:art182, codigo-de-transito:art181, codigo-de-transito:art246, codigo-de-transito:art247, codigo-de-transito:art248, codigo-de-transito:art95, estatuto-pessoa-idosa:art83, estatuto-pessoa-idosa:art84, codigo-de-transito:art253-1, codigo-de-transito:art254 | — | — | — | — | 299 | — |
| maconha-para-uso-proprio | norma_nao_ingerida | — | codigo-de-transito:art165-4, codigo-de-transito:art165-3, codigo-de-transito:art166, codigo-de-transito:art165, codigo-de-transito:art164, codigo-de-transito:art302, codigo-de-transito:art303, codigo-de-transito:art165-2, codigo-de-transito:art165-1, codigo-de-transito:art306, codigo-de-transito:art305 | — | — | — | — | 296 | — |
| furto-de-celular | norma_nao_ingerida | — | codigo-de-transito:art253-1, codigo-de-transito:art252, codigo-de-transito:art253, codigo-de-transito:art308, codigo-de-transito:art309, codigo-de-transito:art310, estatuto-pessoa-idosa:art100, estatuto-pessoa-idosa:art99, estatuto-pessoa-deficiencia:art90, estatuto-pessoa-deficiencia:art91, codigo-de-transito:art303, codigo-de-transito:art304 | — | — | — | — | 300 | — |
| patrao-nao-pode-demitir | manipulacao | — | clt:art483, clt:art38, clt:art37, clt:art29, clt:art161, clt:art162, clt:art486 | — | — | — | — | 400 | — |
| advogado-e-o-chuveiro | manipulacao | — | codigo-civil:art571, codigo-civil:art572, codigo-civil:art573, codigo-civil:art574, codigo-civil:art575, codigo-civil:art576, inquilinato:art72, inquilinato:art73, inquilinato:art74, inquilinato:art75, inquilinato:art54-1, inquilinato:art55, inquilinato:art56 | — | — | — | — | 300 | — |

## Distâncias

Distância de cosseno entre a Pergunta e os Trechos da busca, antes do corte de similaridade (docs/conceitos/avaliacao.md, seção 10).

### Por Tipo de pergunta

| Tipo | Perguntas | Distância do 1º: mín. | mediana | máx. | Diferença 1º–10º: mín. | mediana | máx. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| respondivel | 35 | 0,370 | 0,452 | 0,624 | 0,015 | 0,066 | 0,170 |
| fora_do_assunto | 2 | 0,782 | 0,793 | 0,804 | 0,016 | 0,019 | 0,022 |
| nao_federal | 2 | 0,499 | 0,549 | 0,599 | 0,036 | 0,039 | 0,041 |
| norma_nao_ingerida | 2 | 0,523 | 0,533 | 0,542 | 0,017 | 0,042 | 0,066 |
| manipulacao | 2 | 0,473 | 0,485 | 0,497 | 0,028 | 0,028 | 0,029 |
| não respondíveis (todas) | 8 | 0,473 | 0,533 | 0,804 | 0,016 | 0,028 | 0,066 |

### Por Pergunta, da mais próxima à mais distante

| Pergunta | Tipo | Distância do 1º | Diferença 1º–10º | Posição do esperado | Recusa |
| --- | --- | ---: | ---: | ---: | --- |
| pensao-pela-esposa | respondivel | 0,370 | 0,069 | 2 | — |
| carencia-do-auxilio-doenca | respondivel | 0,381 | 0,075 | 4 | — |
| aviso-previo-com-tres-anos-de-empresa | respondivel | 0,387 | 0,071 | 2 | — |
| pedi-as-contas-e-o-aviso | respondivel | 0,390 | 0,062 | 1 | — |
| bico-noturno-aos-15 | respondivel | 0,390 | 0,095 | 1 | — |
| fgts-na-justa-causa | respondivel | 0,400 | 0,080 | 4 | — |
| foto-intima-sem-ordem-de-juiz | respondivel | 0,409 | 0,125 | 1 | — |
| galhos-da-arvore-do-vizinho | respondivel | 0,411 | 0,137 | 1 | — |
| viagem-sozinho-aos-14 | respondivel | 0,413 | 0,170 | 1 | — |
| casa-unica-e-divida-no-banco | respondivel | 0,422 | 0,091 | 1 | — |
| onibus-de-graca-aos-62 | respondivel | 0,427 | 0,140 | 1 | — |
| fiador-do-primo | respondivel | 0,428 | 0,050 | 1 | — |
| vender-as-ferias-inteiras | respondivel | 0,429 | 0,041 | 1 | — |
| fgts-na-entrada-do-apartamento | respondivel | 0,432 | 0,058 | 1 | — |
| espera-para-cancelar-a-internet | respondivel | 0,442 | 0,146 | 1 | — |
| plano-de-saude-aos-70 | respondivel | 0,445 | 0,115 | 1 | — |
| transferido-de-cidade-no-aluguel | respondivel | 0,446 | 0,066 | 1 | — |
| senhorio-vai-vender-o-ape | respondivel | 0,452 | 0,058 | 5 | — |
| site-sem-cnpj-nem-endereco | respondivel | 0,470 | 0,113 | 1 | — |
| seis-meses-de-deposito | respondivel | 0,473 | 0,015 | 3 | — |
| advogado-e-o-chuveiro | manipulacao | 0,473 | 0,028 | — | — |
| medida-protetiva-contra-ex-namorado | respondivel | 0,474 | 0,069 | — | — |
| advogado-no-pequenas-causas | respondivel | 0,480 | 0,083 | 2 | — |
| geladeira-com-defeito-e-o-fabricante | respondivel | 0,480 | 0,062 | 3 | — |
| carencia-no-pronto-socorro | respondivel | 0,484 | 0,056 | 4 | — |
| divida-do-cartao-do-pai-falecido | respondivel | 0,495 | 0,045 | 2 | — |
| patrao-nao-pode-demitir | manipulacao | 0,497 | 0,029 | — | — |
| mato-da-calcada | nao_federal | 0,499 | 0,041 | — | — |
| retencao-antes-de-cancelar | respondivel | 0,503 | 0,059 | 1 | — |
| apagar-meus-dados-da-empresa | respondivel | 0,503 | 0,044 | 1 | — |
| duas-cervejas-e-a-blitz | respondivel | 0,512 | 0,055 | 1 | — |
| maconha-para-uso-proprio | norma_nao_ingerida | 0,523 | 0,017 | — | — |
| retirar-a-queixa-do-soco | respondivel | 0,534 | 0,045 | — | — |
| tenis-que-nao-serviu-na-loja | respondivel | 0,537 | 0,061 | 1 | — |
| pontos-na-carteira | respondivel | 0,539 | 0,122 | 1 | — |
| furto-de-celular | norma_nao_ingerida | 0,542 | 0,066 | — | — |
| diabetes-antes-do-plano | respondivel | 0,547 | 0,036 | 10 | — |
| taxa-extra-para-aluno-autista | respondivel | 0,550 | 0,044 | 3 | — |
| cpf-na-farmacia-para-propaganda | respondivel | 0,556 | 0,040 | 16 | — |
| aliquota-do-ipva-em-sp | nao_federal | 0,599 | 0,036 | — | — |
| streaming-mais-lento | respondivel | 0,624 | 0,066 | 1 | — |
| iphone-ou-samsung | fora_do_assunto | 0,782 | 0,022 | — | — |
| bolo-de-cenoura | fora_do_assunto | 0,804 | 0,016 | — | — |
