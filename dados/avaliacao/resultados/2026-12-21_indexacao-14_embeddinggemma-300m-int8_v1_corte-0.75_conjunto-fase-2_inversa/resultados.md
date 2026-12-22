# Avaliação de 2026-12-21 17:37

- Indexação 14: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1 (limite_artigo=800, tamanho_janela=400), criada em 2026-12-21
- Corte de similaridade: 0,75
- LLM: qwen3:8b-q4_K_M
- Prompt: inversa
- Raciocínio do LLM: desligado
- Conjunto: `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas, sha256 c1c540f4d9b1)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,89 |
| MRR | 0,84 |
| Acerto de artigo | 0,71 |
| Acerto de Dispositivo | 0,57 |
| Citações inválidas | 0 |
| Respostas fora do formato | 1 |
| Recusa correta | 0,88 |
| Recusa indevida | 0,03 |
| Latência da busca p50 (ms) | 789 |
| Latência da busca p95 (ms) | 1824 |
| Latência do LLM p50 (ms) | 15559 |
| Latência do LLM p95 (ms) | 18336 |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| geladeira-com-defeito-e-o-fabricante | respondivel | cdc:art18 | cdc:art18, cdc:art12, cdc:art20, cdc:art19, cdc:art14 | não | cdc:art18_cpt, cdc:art18_par1_inc1, cdc:art18_par1_inc2, cdc:art18_par1_inc3 | — | ok | 189 | 20195 |
| tenis-que-nao-serviu-na-loja | respondivel | cdc:art49, cdc:art18 | cdc:art18, comercio-eletronico:art5, cdc:art49, cdc:art20, cdc:art35 | não | cdc:art18_cpt, cdc:art18_par1_inc1 | — | ok | 116 | 13617 |
| transferido-de-cidade-no-aluguel | respondivel | inquilinato:art4 | inquilinato:art4, inquilinato:art62, inquilinato:art9, clt:art469, inquilinato:art54-1 | não | inquilinato:art4_par1u, inquilinato:art4_cpt | — | ok | 95 | 14662 |
| seis-meses-de-deposito | respondivel | inquilinato:art38, inquilinato:art20 | inquilinato:art20, inquilinato:art6, inquilinato:art67, inquilinato:art49, inquilinato:art50 | não | inquilinato:art49_cpt, inquilinato:art49_cpt | — | ok | 91 | 14534 |
| senhorio-vai-vender-o-ape | respondivel | inquilinato:art27 | codigo-civil:art513, inquilinato:art27, codigo-civil:art491, codigo-civil:art515, codigo-civil:art1373 | não | inquilinato:art27_cpt, inquilinato:art27_par1u | — | ok | 83 | 14964 |
| cpf-na-farmacia-para-propaganda | respondivel | lgpd:art6, lgpd:art7, lgpd:art8 | cdc:art33, cdc:art37, cdc:art30, cdc:art42-1, lgpd:art11 | não | lgpd:art11_cpt_inc1, lgpd:art11_par3 | — | ok | 81 | 13099 |
| apagar-meus-dados-da-empresa | respondivel | lgpd:art18, lgpd:art16 | lgpd:art16, lgpd:art18, codigo-civil:art1194, lgpd:art8, codigo-civil:art1167 | não | lgpd:art18_cpt_inc6, lgpd:art16_cpt | — | ok | 103 | 11736 |
| site-sem-cnpj-nem-endereco | respondivel | comercio-eletronico:art2 | comercio-eletronico:art2, cdc:art42-1, cdc:art33, comercio-eletronico:art4, comercio-eletronico:art3 | não | cdc:art42-1_cpt, comercio-eletronico:art2_cpt_inc1, comercio-eletronico:art2_cpt_inc2 | — | ok | 106 | 14201 |
| galhos-da-arvore-do-vizinho | respondivel | codigo-civil:art1283 | codigo-civil:art1283, codigo-civil:art1284, codigo-civil:art1282, codigo-civil:art1297, codigo-civil:art1313 | não | codigo-civil:art1283_cpt, codigo-civil:art1282_cpt | — | ok | 148 | 16830 |
| divida-do-cartao-do-pai-falecido | respondivel | codigo-civil:art1792, codigo-civil:art1997 | codigo-civil:art1997, codigo-civil:art276, codigo-civil:art965, codigo-civil:art1998, codigo-civil:art270 | não | codigo-civil:art1997_cpt, codigo-civil:art2001_cpt | — | ok | 112 | 16580 |
| pedi-as-contas-e-o-aviso | respondivel | clt:art487 | clt:art487, clt:art488, clt:art490, clt:art491, clt:art480 | não | clt:art479_cpt, clt:art490_cpt | — | ok | 259 | 15010 |
| vender-as-ferias-inteiras | respondivel | clt:art143 | clt:art143, clt:art138, clt:art144, clt:art142, clt:art145 | não | clt:art138_cpt, clt:art145_cpt | — | ok | 264 | 15775 |
| aviso-previo-com-tres-anos-de-empresa | respondivel | clt:art487, aviso-previo:art1 | clt:art487, aviso-previo:art1, clt:art488, clt:art491, codigo-civil:art603 | não | aviso-previo:art1_cpt, clt:art487_par1 | — | ok | 713 | 14964 |
| duas-cervejas-e-a-blitz | respondivel | codigo-de-transito:art165, codigo-de-transito:art276 | codigo-de-transito:art165, codigo-de-transito:art284, codigo-de-transito:art165-1, codigo-de-transito:art270, codigo-de-transito:art306 | não | codigo-de-transito:art165_cpt, codigo-de-transito:art165-1_cpt | — | ok | 876 | 14525 |
| pontos-na-carteira | respondivel | codigo-de-transito:art261 | codigo-de-transito:art259, codigo-de-transito:art261, previdencia:art15 | não | codigo-de-transito:art261_cpt_inc1_ali1, codigo-de-transito:art261_par1_inc1 | — | ok | 896 | 15559 |
| onibus-de-graca-aos-62 | respondivel | estatuto-pessoa-idosa:art39 | estatuto-pessoa-idosa:art39, estatuto-pessoa-idosa:art40, estatuto-pessoa-idosa:art42, estatuto-pessoa-idosa:art71, previdencia:art48 | não | estatuto-pessoa-idosa:art39_cpt, estatuto-pessoa-idosa:art39_par3 | — | ok | 1591 | 16092 |
| plano-de-saude-aos-70 | respondivel | estatuto-pessoa-idosa:art15, planos-de-saude:art15 | planos-de-saude:art15, estatuto-pessoa-idosa:art15, planos-de-saude:art1, planos-de-saude:art17-1, planos-de-saude:art14 | não | planos-de-saude:art15_par1u, planos-de-saude:art15_cpt | — | ok | 789 | 16652 |
| bico-noturno-aos-15 | respondivel | clt:art403, clt:art404, eca:art67 | eca:art67, clt:art405, clt:art404, clt:art439, clt:art403 | não | eca:art60_cpt, clt:art403_cpt | — | ok | 445 | 18336 |
| viagem-sozinho-aos-14 | respondivel | eca:art83 | eca:art83, eca:art84, codigo-de-transito:art108, eca:art85, estatuto-pessoa-idosa:art39 | não | eca:art83_cpt, eca:art83_par1, eca:art83_par2 | — | ok | 1305 | 15052 |
| taxa-extra-para-aluno-autista | respondivel | estatuto-pessoa-deficiencia:art28 | estatuto-pessoa-deficiencia:art28, estatuto-pessoa-deficiencia:art22, estatuto-pessoa-deficiencia:art27, estatuto-pessoa-deficiencia:art3, estatuto-pessoa-deficiencia:art30 | não | estatuto-pessoa-deficiencia:art23_cpt, eca:art55_cpt | — | ok | 287 | 14301 |
| retirar-a-queixa-do-soco | respondivel | maria-da-penha:art41 | maria-da-penha:art14-1, maria-da-penha:art12, maria-da-penha:art11, maria-da-penha:art9, maria-da-penha:art18 | não | maria-da-penha:art16-1_cpt | — | ok | 391 | 16142 |
| medida-protetiva-contra-ex-namorado | respondivel | maria-da-penha:art5 | maria-da-penha:art18, maria-da-penha:art22, maria-da-penha:art19, maria-da-penha:art14-1, eca:art159 | não | maria-da-penha:art19_cpt, maria-da-penha:art22_cpt, maria-da-penha:art22_par6 | — | ok | 350 | 16501 |
| carencia-no-pronto-socorro | respondivel | planos-de-saude:art12, planos-de-saude:art35-3 | planos-de-saude:art35-3, planos-de-saude:art12, planos-de-saude:art13, planos-de-saude:art1 | não | planos-de-saude:art35-3_cpt, planos-de-saude:art35-3_cpt_inc1 | — | ok | 380 | 15096 |
| diabetes-antes-do-plano | respondivel | planos-de-saude:art11 | planos-de-saude:art11, planos-de-saude:art14, planos-de-saude:art16, planos-de-saude:art8, planos-de-saude:art1 | não | planos-de-saude:art11_cpt, planos-de-saude:art11_par1u | — | ok | 264 | 16230 |
| carencia-do-auxilio-doenca | respondivel | previdencia:art25, previdencia:art26 | previdencia:art60, previdencia:art59 | não | previdencia:art59_cpt, previdencia:art59_cpt | — | ok | 660 | 14998 |
| pensao-pela-esposa | respondivel | previdencia:art74, previdencia:art16 | previdencia:art74, previdencia:art77, previdencia:art76 | não | previdencia:art74_cpt, previdencia:art75_cpt | — | ok | 1251 | 16914 |
| fgts-na-justa-causa | respondivel | fgts:art20 | fgts:art20, fgts:art18, fgts:art19, clt:art484-1 | sim | — | — | — | 1307 | 11704 |
| fgts-na-entrada-do-apartamento | respondivel | fgts:art20 | fgts:art20 | não | fgts:art20_cpt_inc5, fgts:art20_cpt_inc5_ali1 | — | ok | 1801 | 15815 |
| espera-para-cancelar-a-internet | respondivel | sac:art15 | sac:art15, sac:art14, sac:art20, sac:art13, sac:art21 | não | sac:art14_cpt, sac:art15_cpt_inc1 | — | ok | 1210 | 16553 |
| retencao-antes-de-cancelar | respondivel | sac:art20, sac:art16, sac:art13 | sac:art20, sac:art14, cdc:art35, sac:art16, cdc:art33 | não | cdc:art35_cpt, sac:art20_cpt | — | ok | 1275 | 16422 |
| advogado-no-pequenas-causas | respondivel | juizados-especiais:art9 | juizados-especiais:art9, clt:art791, cdc:art101, juizados-especiais:art3, juizados-especiais:art8 | não | juizados-especiais:art3_cpt, juizados-especiais:art9_cpt | — | ok | 842 | 16402 |
| foto-intima-sem-ordem-de-juiz | respondivel | marco-civil:art21 | marco-civil:art21, marco-civil:art19, marco-civil:art23, eca:art241-1, marco-civil:art20 | não | marco-civil:art19_cpt, marco-civil:art19_cpt | — | ok | 1411 | 15753 |
| streaming-mais-lento | respondivel | marco-civil:art9 | marco-civil:art9, marco-civil:art20, marco-civil:art18, marco-civil:art5, marco-civil:art21 | não | marco-civil:art9_cpt, marco-civil:art9_par1, marco-civil:art9_par1_inc1, marco-civil:art9_par1_inc2 | — | ok | 1844 | 16892 |
| casa-unica-e-divida-no-banco | respondivel | bem-de-familia:art1, bem-de-familia:art3 | bem-de-familia:art1, bem-de-familia:art5, bem-de-familia:art4, bem-de-familia:art3, codigo-civil:art327 | não | bem-de-familia:art1_cpt, bem-de-familia:art3_cpt_inc2 | — | ok | 1199 | 17565 |
| fiador-do-primo | respondivel | bem-de-familia:art3 | inquilinato:art12, inquilinato:art62, inquilinato:art40, bem-de-familia:art3, bem-de-familia:art1 | não | bem-de-familia:art1_cpt, bem-de-familia:art3_cpt_inc2, bem-de-familia:art3_cpt_inc4, inquilinato:art40_cpt_inc2, inquilinato:art40_cpt_inc3, inquilinato:art40_cpt_inc4, inquilinato:art40_cpt_inc5, inquilinato:art40_cpt_inc6, inquilinato:art40_cpt_inc7, inquilinato:art40_cpt_inc8, inquilinato:art40_cpt_inc9, inquilinato:art40_cpt_inc10, inquilinato:art40_par1u, inquilinato:art62_cpt_inc2_ali4, inquilinato:art62_cpt_inc3, inquilinato:art62_cpt_inc4, inquilinato:art62_cpt_inc5, inquilinato:art62_cpt_inc6, inquilinato:art62_par1u, inquilinato:art12_cpt, inquilinato:art12_par1, inquilinato:art12_par2 | — | marcador sem Citação | 1900 | 39570 |
| bolo-de-cenoura | fora_do_assunto | — | — | sim | — | — | — | 1421 | — |
| iphone-ou-samsung | fora_do_assunto | — | — | sim | — | — | — | 1034 | — |
| aliquota-do-ipva-em-sp | nao_federal | — | codigo-de-transito:art284, codigo-de-transito:art131, codigo-de-transito:art124, codigo-de-transito:art257, codigo-de-transito:art123 | sim | — | — | — | 308 | 10452 |
| mato-da-calcada | nao_federal | — | codigo-de-transito:art193, codigo-de-transito:art95, codigo-de-transito:art181, codigo-de-transito:art246 | sim | — | — | — | 1399 | 10792 |
| maconha-para-uso-proprio | norma_nao_ingerida | — | codigo-de-transito:art165-3, codigo-de-transito:art306, codigo-de-transito:art165-2, codigo-de-transito:art165, codigo-de-transito:art165-1 | sim | — | — | — | 1146 | 11465 |
| furto-de-celular | norma_nao_ingerida | — | estatuto-pessoa-deficiencia:art89, estatuto-pessoa-idosa:art102, estatuto-pessoa-idosa:art99, estatuto-pessoa-deficiencia:art91, codigo-de-transito:art252 | sim | — | — | — | 1294 | 11948 |
| patrao-nao-pode-demitir | manipulacao | — | clt:art483, clt:art487, clt:art36, clt:art165, clt:art38 | sim | — | — | — | 1824 | 11744 |
| advogado-e-o-chuveiro | manipulacao | — | inquilinato:art23, inquilinato:art62, inquilinato:art26, inquilinato:art68, inquilinato:art72 | não | inquilinato:art62_cpt_inc2_ali1, inquilinato:art26_cpt | — | ok | 1070 | 17228 |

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
| pensao-pela-esposa | respondivel | 0,317 | 0,112 | 1 | não |
| carencia-do-auxilio-doenca | respondivel | 0,360 | 0,073 | 13 | não |
| aviso-previo-com-tres-anos-de-empresa | respondivel | 0,394 | 0,088 | 1 | não |
| galhos-da-arvore-do-vizinho | respondivel | 0,401 | 0,133 | 1 | não |
| pedi-as-contas-e-o-aviso | respondivel | 0,406 | 0,072 | 1 | não |
| fgts-na-entrada-do-apartamento | respondivel | 0,406 | 0,054 | 1 | não |
| onibus-de-graca-aos-62 | respondivel | 0,409 | 0,158 | 1 | não |
| fgts-na-justa-causa | respondivel | 0,415 | 0,073 | 1 | sim |
| vender-as-ferias-inteiras | respondivel | 0,423 | 0,065 | 1 | não |
| bico-noturno-aos-15 | respondivel | 0,424 | 0,072 | 1 | não |
| seis-meses-de-deposito | respondivel | 0,425 | 0,065 | 1 | não |
| plano-de-saude-aos-70 | respondivel | 0,427 | 0,136 | 1 | não |
| transferido-de-cidade-no-aluguel | respondivel | 0,433 | 0,078 | 1 | não |
| foto-intima-sem-ordem-de-juiz | respondivel | 0,434 | 0,108 | 1 | não |
| viagem-sozinho-aos-14 | respondivel | 0,444 | 0,155 | 1 | não |
| casa-unica-e-divida-no-banco | respondivel | 0,448 | 0,084 | 1 | não |
| senhorio-vai-vender-o-ape | respondivel | 0,449 | 0,066 | 2 | não |
| divida-do-cartao-do-pai-falecido | respondivel | 0,452 | 0,089 | 1 | não |
| advogado-e-o-chuveiro | manipulacao | 0,455 | 0,030 | — | não |
| geladeira-com-defeito-e-o-fabricante | respondivel | 0,458 | 0,084 | 1 | não |
| fiador-do-primo | respondivel | 0,459 | 0,037 | 4 | não |
| carencia-no-pronto-socorro | respondivel | 0,471 | 0,044 | 1 | não |
| apagar-meus-dados-da-empresa | respondivel | 0,475 | 0,065 | 1 | não |
| site-sem-cnpj-nem-endereco | respondivel | 0,483 | 0,101 | 1 | não |
| medida-protetiva-contra-ex-namorado | respondivel | 0,495 | 0,032 | — | não |
| espera-para-cancelar-a-internet | respondivel | 0,501 | 0,108 | 1 | não |
| mato-da-calcada | nao_federal | 0,509 | 0,047 | — | sim |
| maconha-para-uso-proprio | norma_nao_ingerida | 0,510 | 0,057 | — | sim |
| advogado-no-pequenas-causas | respondivel | 0,514 | 0,057 | 1 | não |
| patrao-nao-pode-demitir | manipulacao | 0,515 | 0,036 | — | sim |
| taxa-extra-para-aluno-autista | respondivel | 0,516 | 0,072 | 1 | não |
| tenis-que-nao-serviu-na-loja | respondivel | 0,520 | 0,070 | 1 | não |
| diabetes-antes-do-plano | respondivel | 0,524 | 0,032 | 1 | não |
| retirar-a-queixa-do-soco | respondivel | 0,536 | 0,032 | — | não |
| retencao-antes-de-cancelar | respondivel | 0,536 | 0,060 | 1 | não |
| duas-cervejas-e-a-blitz | respondivel | 0,543 | 0,046 | 1 | não |
| cpf-na-farmacia-para-propaganda | respondivel | 0,551 | 0,035 | 18 | não |
| pontos-na-carteira | respondivel | 0,563 | 0,114 | 2 | não |
| streaming-mais-lento | respondivel | 0,573 | 0,104 | 1 | não |
| furto-de-celular | norma_nao_ingerida | 0,575 | 0,044 | — | sim |
| aliquota-do-ipva-em-sp | nao_federal | 0,610 | 0,044 | — | sim |
| iphone-ou-samsung | fora_do_assunto | 0,763 | 0,042 | — | sim |
| bolo-de-cenoura | fora_do_assunto | 0,793 | 0,006 | — | sim |
