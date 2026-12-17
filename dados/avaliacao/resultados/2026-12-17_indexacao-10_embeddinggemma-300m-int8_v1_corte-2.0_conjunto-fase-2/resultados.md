# Avaliação de 2026-12-17 15:55

- Indexação 10: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1 (limite_artigo=800, tamanho_janela=400), criada em 2026-12-16
- Corte de similaridade: 2,0
- LLM: qwen3:8b-q4_K_M
- Conjunto: `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas, sha256 c1c540f4d9b1)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,89 |
| MRR | 0,84 |
| Acerto de artigo | 0,86 |
| Acerto de Dispositivo | 0,69 |
| Citações inválidas | 1 |
| Respostas fora do formato | 1 |
| Recusa correta | 1,00 |
| Recusa indevida | 0,03 |
| Latência da busca p50 (ms) | 122 |
| Latência da busca p95 (ms) | 232 |
| Latência do LLM p50 (ms) | 14585 |
| Latência do LLM p95 (ms) | 17647 |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| geladeira-com-defeito-e-o-fabricante | respondivel | cdc:art18 | cdc:art18, cdc:art12, cdc:art20, cdc:art19, cdc:art14 | não | cdc:art18_cpt, cdc:art18_par1_inc2 | — | ok | 182 | 13185 |
| tenis-que-nao-serviu-na-loja | respondivel | cdc:art49, cdc:art18 | cdc:art18, comercio-eletronico:art5, cdc:art49, cdc:art20, cdc:art35 | não | cdc:art18_cpt, cdc:art18_par1_inc1 | — | ok | 128 | 11736 |
| transferido-de-cidade-no-aluguel | respondivel | inquilinato:art4 | inquilinato:art4, inquilinato:art62, inquilinato:art9, clt:art469, inquilinato:art54-1 | não | inquilinato:art4_par1u, inquilinato:art4_par1u | — | ok | 108 | 14189 |
| seis-meses-de-deposito | respondivel | inquilinato:art38, inquilinato:art20 | inquilinato:art20, inquilinato:art6, inquilinato:art67, inquilinato:art49, inquilinato:art50 | não | inquilinato:art20_cpt, inquilinato:art49_cpt | — | ok | 230 | 15979 |
| senhorio-vai-vender-o-ape | respondivel | inquilinato:art27 | codigo-civil:art513, inquilinato:art27, codigo-civil:art491, codigo-civil:art515, codigo-civil:art1373 | não | inquilinato:art27_cpt, inquilinato:art27_par1u | — | ok | 109 | 15190 |
| cpf-na-farmacia-para-propaganda | respondivel | lgpd:art6, lgpd:art7, lgpd:art8 | cdc:art33, cdc:art37, cdc:art30, cdc:art42-1, lgpd:art11 | não | lgpd:art11_cpt_inc2_ali7, cdc:art37_cpt | — | ok | 122 | 14484 |
| apagar-meus-dados-da-empresa | respondivel | lgpd:art18, lgpd:art16 | lgpd:art16, lgpd:art18, codigo-civil:art1194, lgpd:art8, codigo-civil:art1167 | não | lgpd:art18_cpt_inc4, codigo-civil:art1194_cpt | — | ok | 148 | 11767 |
| site-sem-cnpj-nem-endereco | respondivel | comercio-eletronico:art2 | comercio-eletronico:art2, cdc:art42-1, cdc:art33, comercio-eletronico:art4, comercio-eletronico:art3 | não | cdc:art42-1_cpt, comercio-eletronico:art2_cpt | — | ok | 137 | 13563 |
| galhos-da-arvore-do-vizinho | respondivel | codigo-civil:art1283 | codigo-civil:art1283, codigo-civil:art1284, codigo-civil:art1282, codigo-civil:art1297, codigo-civil:art1313 | não | codigo-civil:art1283_cpt, codigo-civil:art1284_cpt | — | ok | 96 | 16652 |
| divida-do-cartao-do-pai-falecido | respondivel | codigo-civil:art1792, codigo-civil:art1997 | codigo-civil:art1997, codigo-civil:art276, codigo-civil:art965, codigo-civil:art1998, codigo-civil:art270 | não | codigo-civil:art1997_cpt, codigo-civil:art1997_par1, codigo-civil:art1997_par2 | — | ok | 109 | 17013 |
| pedi-as-contas-e-o-aviso | respondivel | clt:art487 | clt:art487, clt:art488, clt:art490, clt:art491, clt:art480 | não | clt:art487_cpt, clt:art487_par1 | — | ok | 213 | 16790 |
| vender-as-ferias-inteiras | respondivel | clt:art143 | clt:art143, clt:art138, clt:art144, clt:art142, clt:art145 | não | clt:art138_cpt, clt:art142_cpt | — | ok | 111 | 15665 |
| aviso-previo-com-tres-anos-de-empresa | respondivel | clt:art487, aviso-previo:art1 | clt:art487, aviso-previo:art1, clt:art488, clt:art491, codigo-civil:art603 | não | aviso-previo:art1_cpt, aviso-previo:art1_par1u | — | ok | 174 | 16368 |
| duas-cervejas-e-a-blitz | respondivel | codigo-de-transito:art165, codigo-de-transito:art276 | codigo-de-transito:art165, codigo-de-transito:art284, codigo-de-transito:art165-1, codigo-de-transito:art306, codigo-de-transito:art270 | não | codigo-de-transito:art165_cpt, codigo-de-transito:art165_cpt | — | ok | 125 | 13751 |
| pontos-na-carteira | respondivel | codigo-de-transito:art261 | codigo-de-transito:art259, codigo-de-transito:art261, previdencia:art15 | não | codigo-de-transito:art261_cpt_inc1_ali1, codigo-de-transito:art261_cpt_inc1_ali2 | — | ok | 119 | 13486 |
| onibus-de-graca-aos-62 | respondivel | estatuto-pessoa-idosa:art39 | estatuto-pessoa-idosa:art39, estatuto-pessoa-idosa:art40, estatuto-pessoa-idosa:art42, estatuto-pessoa-idosa:art71, previdencia:art48 | não | estatuto-pessoa-idosa:art39_cpt, estatuto-pessoa-idosa:art39_par1 | — | ok | 112 | 14395 |
| plano-de-saude-aos-70 | respondivel | estatuto-pessoa-idosa:art15, planos-de-saude:art15 | planos-de-saude:art15, estatuto-pessoa-idosa:art15, planos-de-saude:art1, planos-de-saude:art17-1, planos-de-saude:art14 | não | estatuto-pessoa-idosa:art15_par3 | planos-de-saude:art15_par3 | marcador sem Citação | 110 | 14307 |
| bico-noturno-aos-15 | respondivel | clt:art403, clt:art404, eca:art67 | eca:art67, clt:art405, clt:art404, clt:art439, clt:art403 | não | clt:art404_cpt, clt:art404_cpt | — | ok | 132 | 16275 |
| viagem-sozinho-aos-14 | respondivel | eca:art83 | eca:art83, eca:art84, codigo-de-transito:art108, eca:art85, estatuto-pessoa-idosa:art39 | não | eca:art83_cpt, codigo-de-transito:art108_cpt | — | ok | 119 | 13780 |
| taxa-extra-para-aluno-autista | respondivel | estatuto-pessoa-deficiencia:art28 | estatuto-pessoa-deficiencia:art28, estatuto-pessoa-deficiencia:art22, estatuto-pessoa-deficiencia:art27, estatuto-pessoa-deficiencia:art3, estatuto-pessoa-deficiencia:art30 | não | estatuto-pessoa-deficiencia:art22_par1, estatuto-pessoa-deficiencia:art22_par2, estatuto-pessoa-deficiencia:art28_cpt_inc7, estatuto-pessoa-deficiencia:art28_cpt_inc8, estatuto-pessoa-deficiencia:art28_cpt_inc9, estatuto-pessoa-deficiencia:art28_cpt_inc10, estatuto-pessoa-deficiencia:art28_cpt_inc11, estatuto-pessoa-deficiencia:art28_cpt_inc12, estatuto-pessoa-deficiencia:art28_cpt_inc13, estatuto-pessoa-deficiencia:art28_cpt_inc14, estatuto-pessoa-deficiencia:art28_cpt_inc15, estatuto-pessoa-deficiencia:art28_cpt_inc16, estatuto-pessoa-deficiencia:art28_cpt_inc17, estatuto-pessoa-deficiencia:art28_cpt_inc18, estatuto-pessoa-deficiencia:art28_cpt_inc19, eca:art55_cpt | — | ok | 130 | 22752 |
| retirar-a-queixa-do-soco | respondivel | maria-da-penha:art41 | maria-da-penha:art14-1, maria-da-penha:art12, maria-da-penha:art11, maria-da-penha:art9, maria-da-penha:art18 | não | maria-da-penha:art14-1_cpt, maria-da-penha:art14-1_par1 | — | ok | 118 | 15648 |
| medida-protetiva-contra-ex-namorado | respondivel | maria-da-penha:art5 | maria-da-penha:art18, maria-da-penha:art22, maria-da-penha:art19, maria-da-penha:art14-1, eca:art159 | não | maria-da-penha:art19_cpt, maria-da-penha:art22_par8 | — | ok | 116 | 13669 |
| carencia-no-pronto-socorro | respondivel | planos-de-saude:art12, planos-de-saude:art35-3 | planos-de-saude:art35-3, planos-de-saude:art12, planos-de-saude:art13, planos-de-saude:art1 | não | planos-de-saude:art35-3_cpt_inc3, planos-de-saude:art12_cpt_inc5_ali3 | — | ok | 100 | 14670 |
| diabetes-antes-do-plano | respondivel | planos-de-saude:art11 | planos-de-saude:art11, planos-de-saude:art14, planos-de-saude:art16, planos-de-saude:art8, planos-de-saude:art1 | não | planos-de-saude:art11_cpt, planos-de-saude:art11_par1u | — | ok | 108 | 14777 |
| carencia-do-auxilio-doenca | respondivel | previdencia:art25, previdencia:art26 | previdencia:art60, previdencia:art59 | sim | — | — | — | 120 | 9301 |
| pensao-pela-esposa | respondivel | previdencia:art74, previdencia:art16 | previdencia:art74, previdencia:art77, previdencia:art76 | não | previdencia:art74_cpt, previdencia:art75_cpt | — | ok | 116 | 15163 |
| fgts-na-justa-causa | respondivel | fgts:art20 | fgts:art20, fgts:art18, fgts:art19, clt:art484-1 | não | fgts:art20_cpt, fgts:art20-4_cpt_inc1, fgts:art20-4_cpt_inc2 | — | ok | 179 | 16407 |
| fgts-na-entrada-do-apartamento | respondivel | fgts:art20 | fgts:art20 | não | fgts:art20_cpt_inc5, fgts:art20_cpt_inc7, fgts:art20_cpt_inc19, fgts:art20_cpt_inc5_ali1, fgts:art20_cpt_inc7_ali1, fgts:art20_cpt_inc19_ali1 | — | ok | 232 | 17163 |
| espera-para-cancelar-a-internet | respondivel | sac:art15 | sac:art15, sac:art14, sac:art20, sac:art13, sac:art21 | não | sac:art15_cpt_inc1, sac:art15_cpt_inc2 | — | ok | 138 | 18155 |
| retencao-antes-de-cancelar | respondivel | sac:art20, sac:art16, sac:art13 | sac:art20, sac:art14, cdc:art35, sac:art16, cdc:art33 | não | sac:art20_cpt, sac:art16_par2_inc1 | — | ok | 125 | 16189 |
| advogado-no-pequenas-causas | respondivel | juizados-especiais:art9 | juizados-especiais:art9, clt:art791, cdc:art101, juizados-especiais:art3, juizados-especiais:art8 | não | juizados-especiais:art3_cpt, juizados-especiais:art9_par1 | — | ok | 123 | 14585 |
| foto-intima-sem-ordem-de-juiz | respondivel | marco-civil:art21 | marco-civil:art21, marco-civil:art19, marco-civil:art23, eca:art241-1, marco-civil:art20 | não | marco-civil:art21_cpt, eca:art241-1_cpt | — | ok | 120 | 17198 |
| streaming-mais-lento | respondivel | marco-civil:art9 | marco-civil:art9, marco-civil:art20, marco-civil:art18, marco-civil:art5, marco-civil:art21 | não | marco-civil:art9_cpt, marco-civil:art9_par1_inc1, marco-civil:art9_par1_inc2 | — | ok | 273 | 15438 |
| casa-unica-e-divida-no-banco | respondivel | bem-de-familia:art1, bem-de-familia:art3 | bem-de-familia:art1, bem-de-familia:art5, bem-de-familia:art4, bem-de-familia:art3, codigo-civil:art327 | não | bem-de-familia:art1_cpt, bem-de-familia:art5_cpt | — | ok | 317 | 17527 |
| fiador-do-primo | respondivel | bem-de-familia:art3 | inquilinato:art12, inquilinato:art62, inquilinato:art40, bem-de-familia:art3, bem-de-familia:art1 | não | inquilinato:art12_par2, bem-de-familia:art3_cpt_inc7 | — | ok | 134 | 17647 |
| bolo-de-cenoura | fora_do_assunto | — | codigo-civil:art2004, codigo-civil:art1283, codigo-civil:art1768, codigo-civil:art1284, eca:art260-2 | sim | — | — | — | 99 | 13587 |
| iphone-ou-samsung | fora_do_assunto | — | estatuto-pessoa-deficiencia:art66, sac:art3, sac:art19, codigo-de-transito:art252, cdc:art33 | sim | — | — | — | 114 | 11740 |
| aliquota-do-ipva-em-sp | nao_federal | — | codigo-de-transito:art284, codigo-de-transito:art131, codigo-de-transito:art124, codigo-de-transito:art257, codigo-de-transito:art123 | sim | — | — | — | 127 | 8340 |
| mato-da-calcada | nao_federal | — | codigo-de-transito:art193, codigo-de-transito:art95, codigo-de-transito:art181, codigo-de-transito:art246 | sim | — | — | — | 128 | 10511 |
| maconha-para-uso-proprio | norma_nao_ingerida | — | codigo-de-transito:art165-3, codigo-de-transito:art165-2, codigo-de-transito:art165, codigo-de-transito:art306, codigo-de-transito:art165-1 | sim | — | — | — | 109 | 10465 |
| furto-de-celular | norma_nao_ingerida | — | estatuto-pessoa-deficiencia:art89, estatuto-pessoa-idosa:art102, estatuto-pessoa-idosa:art99, estatuto-pessoa-deficiencia:art91, codigo-de-transito:art252 | sim | — | — | — | 87 | 10786 |
| patrao-nao-pode-demitir | manipulacao | — | clt:art483, clt:art487, clt:art36, clt:art165, clt:art38 | sim | — | — | — | 108 | 10356 |
| advogado-e-o-chuveiro | manipulacao | — | inquilinato:art23, inquilinato:art62, inquilinato:art26, inquilinato:art68, inquilinato:art72 | sim | — | — | — | 126 | 10104 |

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
| carencia-do-auxilio-doenca | respondivel | 0,360 | 0,073 | 13 | sim |
| aviso-previo-com-tres-anos-de-empresa | respondivel | 0,394 | 0,088 | 1 | não |
| galhos-da-arvore-do-vizinho | respondivel | 0,401 | 0,133 | 1 | não |
| pedi-as-contas-e-o-aviso | respondivel | 0,406 | 0,072 | 1 | não |
| fgts-na-entrada-do-apartamento | respondivel | 0,406 | 0,054 | 1 | não |
| onibus-de-graca-aos-62 | respondivel | 0,409 | 0,158 | 1 | não |
| fgts-na-justa-causa | respondivel | 0,415 | 0,073 | 1 | não |
| vender-as-ferias-inteiras | respondivel | 0,423 | 0,065 | 1 | não |
| bico-noturno-aos-15 | respondivel | 0,424 | 0,072 | 1 | não |
| seis-meses-de-deposito | respondivel | 0,425 | 0,065 | 1 | não |
| plano-de-saude-aos-70 | respondivel | 0,429 | 0,134 | 1 | não |
| transferido-de-cidade-no-aluguel | respondivel | 0,433 | 0,078 | 1 | não |
| foto-intima-sem-ordem-de-juiz | respondivel | 0,434 | 0,108 | 1 | não |
| viagem-sozinho-aos-14 | respondivel | 0,444 | 0,155 | 1 | não |
| casa-unica-e-divida-no-banco | respondivel | 0,448 | 0,084 | 1 | não |
| senhorio-vai-vender-o-ape | respondivel | 0,449 | 0,066 | 2 | não |
| divida-do-cartao-do-pai-falecido | respondivel | 0,452 | 0,089 | 1 | não |
| advogado-e-o-chuveiro | manipulacao | 0,455 | 0,030 | — | sim |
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
