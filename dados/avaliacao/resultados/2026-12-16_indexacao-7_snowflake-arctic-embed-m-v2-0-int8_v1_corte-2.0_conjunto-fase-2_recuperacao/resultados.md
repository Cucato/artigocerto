# Avaliação de 2026-12-16 14:23

- Indexação 7: Snowflake/snowflake-arctic-embed-m-v2.0@95c2741480856aa9666782eb4afe11959938017f, chunking v1 (limite_artigo=800, tamanho_janela=400), criada em 2026-12-16
- Corte de similaridade: 2,0
- LLM: nenhum (modo só de recuperação)
- Conjunto: `dados/avaliacao/conjunto-fase-2.yaml` (42 Perguntas, sha256 53c1daa249f5)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,68 |
| MRR | 0,51 |
| Acerto de artigo | — |
| Acerto de Dispositivo | — |
| Citações inválidas | — |
| Respostas fora do formato | — |
| Recusa correta | — |
| Recusa indevida | — |
| Latência da busca p50 (ms) | 106 |
| Latência da busca p95 (ms) | 200 |
| Latência do LLM p50 (ms) | — |
| Latência do LLM p95 (ms) | — |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| geladeira-com-defeito-e-o-fabricante | respondivel | cdc:art18 | cdc:art12, cdc:art13, cdc:art21, cdc:art23, cdc:art8 | — | — | — | — | 168 | — |
| tenis-que-nao-serviu-na-loja | respondivel | cdc:art49, cdc:art18 | inquilinato:art54, cdc:art49, codigo-civil:art533, cdc:art13, codigo-civil:art497 | — | — | — | — | 197 | — |
| transferido-de-cidade-no-aluguel | respondivel | inquilinato:art4 | inquilinato:art4, inquilinato:art43, clt:art469, clt:art729, inquilinato:art44 | — | — | — | — | 200 | — |
| seis-meses-de-deposito | respondivel | inquilinato:art38, inquilinato:art20 | inquilinato:art24, inquilinato:art6, inquilinato:art62, inquilinato:art42, inquilinato:art46 | — | — | — | — | 50 | — |
| senhorio-vai-vender-o-ape | respondivel | inquilinato:art27 | inquilinato:art30, inquilinato:art27, inquilinato:art34, codigo-civil:art1322, codigo-civil:art504 | — | — | — | — | 149 | — |
| cpf-na-farmacia-para-propaganda | respondivel | lgpd:art6, lgpd:art7, lgpd:art8 | cdc:art67, cdc:art60, cdc:art33, cdc:art68, cdc:art42-1 | — | — | — | — | 100 | — |
| apagar-meus-dados-da-empresa | respondivel | lgpd:art18, lgpd:art16 | lgpd:art16, lgpd:art20, lgpd:art18, lgpd:art19, lgpd:art21 | — | — | — | — | 47 | — |
| site-sem-cnpj-nem-endereco | respondivel | comercio-eletronico:art2 | comercio-eletronico:art2, cdc:art33, cdc:art42-1, comercio-eletronico:art3, codigo-civil:art18 | — | — | — | — | 153 | — |
| galhos-da-arvore-do-vizinho | respondivel | codigo-civil:art1283 | codigo-civil:art1283, codigo-civil:art1284, codigo-civil:art1297, codigo-civil:art1282, codigo-civil:art1279 | — | — | — | — | 48 | — |
| divida-do-cartao-do-pai-falecido | respondivel | codigo-civil:art1792, codigo-civil:art1997 | codigo-civil:art1998, codigo-civil:art1997, codigo-civil:art2001, codigo-civil:art315, codigo-civil:art872 | — | — | — | — | 100 | — |
| pedi-as-contas-e-o-aviso | respondivel | clt:art487 | fgts:art24, clt:art722, clt:art487, clt:art603, clt:art545 | — | — | — | — | 152 | — |
| vender-as-ferias-inteiras | respondivel | clt:art143 | clt:art137, clt:art138, clt:art149, clt:art143, clt:art142 | — | — | — | — | 200 | — |
| duas-cervejas-e-a-blitz | respondivel | codigo-de-transito:art165, codigo-de-transito:art276 | codigo-de-transito:art266, previdencia:art133, codigo-de-transito:art213, marco-civil:art12, codigo-de-transito:art227 | — | — | — | — | 100 | — |
| pontos-na-carteira | respondivel | codigo-de-transito:art261 | codigo-de-transito:art261, codigo-de-transito:art259, clt:art52, estatuto-pessoa-deficiencia:art91 | — | — | — | — | 100 | — |
| onibus-de-graca-aos-62 | respondivel | estatuto-pessoa-idosa:art39 | estatuto-pessoa-idosa:art39, estatuto-pessoa-idosa:art40, estatuto-pessoa-idosa:art42, estatuto-pessoa-idosa:art41, estatuto-pessoa-idosa:art87 | — | — | — | — | 115 | — |
| plano-de-saude-aos-70 | respondivel | estatuto-pessoa-idosa:art15, planos-de-saude:art15 | planos-de-saude:art14, planos-de-saude:art15, estatuto-pessoa-idosa:art70, estatuto-pessoa-idosa:art59, previdencia:art45 | — | — | — | — | 116 | — |
| bico-noturno-aos-15 | respondivel | clt:art403, clt:art404, eca:art67 | clt:art404, eca:art67, clt:art414, clt:art413, clt:art432 | — | — | — | — | 269 | — |
| viagem-sozinho-aos-14 | respondivel | eca:art83 | eca:art83, eca:art84, eca:art85, codigo-civil:art1589, eca:art124 | — | — | — | — | 100 | — |
| taxa-extra-para-aluno-autista | respondivel | estatuto-pessoa-deficiencia:art28 | eca:art55, estatuto-pessoa-deficiencia:art3, eca:art101, estatuto-pessoa-deficiencia:art28, codigo-de-transito:art136 | — | — | — | — | 100 | — |
| retirar-a-queixa-do-soco | respondivel | maria-da-penha:art41 | codigo-civil:art1559, maria-da-penha:art12, maria-da-penha:art14-1, maria-da-penha:art12-3, maria-da-penha:art10-1 | — | — | — | — | 99 | — |
| medida-protetiva-contra-ex-namorado | respondivel | maria-da-penha:art5 | codigo-civil:art12, codigo-civil:art7, maria-da-penha:art19, estatuto-pessoa-idosa:art45, eca:art159 | — | — | — | — | 103 | — |
| carencia-no-pronto-socorro | respondivel | planos-de-saude:art12, planos-de-saude:art35-3 | planos-de-saude:art13, planos-de-saude:art11, planos-de-saude:art30, planos-de-saude:art33, planos-de-saude:art18 | — | — | — | — | 100 | — |
| diabetes-antes-do-plano | respondivel | planos-de-saude:art11 | planos-de-saude:art18, planos-de-saude:art14, planos-de-saude:art11, planos-de-saude:art35-13, planos-de-saude:art35 | — | — | — | — | 96 | — |
| carencia-do-auxilio-doenca | respondivel | previdencia:art25, previdencia:art26 | previdencia:art60, previdencia:art59 | — | — | — | — | 100 | — |
| pensao-pela-esposa | respondivel | previdencia:art74, previdencia:art16 | previdencia:art74, previdencia:art76, previdencia:art77, previdencia:art75 | — | — | — | — | 106 | — |
| fgts-na-justa-causa | respondivel | fgts:art20 | inquilinato:art37, codigo-civil:art853-1, fgts:art20, fgts:art19 | — | — | — | — | 94 | — |
| fgts-na-entrada-do-apartamento | respondivel | fgts:art20 | fgts:art9, fgts:art27, fgts:art20 | — | — | — | — | 41 | — |
| espera-para-cancelar-a-internet | respondivel | sac:art15 | sac:art15, sac:art14, sac:art21, sac:art20, cdc:art49 | — | — | — | — | 159 | — |
| retencao-antes-de-cancelar | respondivel | sac:art20, sac:art16, sac:art13 | sac:art20, codigo-civil:art428, lgpd:art39, clt:art36, planos-de-saude:art25 | — | — | — | — | 114 | — |
| advogado-no-pequenas-causas | respondivel | juizados-especiais:art9 | eca:art206, cdc:art93, eca:art207, eca:art222, clt:art852-2 | — | — | — | — | 189 | — |
| foto-intima-sem-ordem-de-juiz | respondivel | marco-civil:art21 | marco-civil:art21, eca:art241-1, marco-civil:art23, eca:art247, codigo-civil:art20 | — | — | — | — | 105 | — |
| streaming-mais-lento | respondivel | marco-civil:art9 | marco-civil:art9, marco-civil:art20, marco-civil:art19, marco-civil:art21, cdc:art20 | — | — | — | — | 191 | — |
| casa-unica-e-divida-no-banco | respondivel | bem-de-familia:art1, bem-de-familia:art3 | codigo-civil:art1297, codigo-civil:art1382, codigo-civil:art76, codigo-civil:art1754, codigo-civil:art1313 | — | — | — | — | 45 | — |
| fiador-do-primo | respondivel | bem-de-familia:art3 | codigo-civil:art828, inquilinato:art12, codigo-civil:art1436, codigo-civil:art1429, codigo-civil:art1467 | — | — | — | — | 158 | — |
| bolo-de-cenoura | fora_do_assunto | — | codigo-civil:art918, codigo-civil:art1344, clt:art832, codigo-civil:art1832, codigo-civil:art948 | — | — | — | — | 152 | — |
| iphone-ou-samsung | fora_do_assunto | — | planos-de-saude:art23, sac:art15, codigo-civil:art1731, codigo-civil:art1547, codigo-civil:art142 | — | — | — | — | 156 | — |
| aliquota-do-ipva-em-sp | nao_federal | — | codigo-de-transito:art180, codigo-de-transito:art184, previdencia:art66, codigo-de-transito:art182, codigo-de-transito:art135 | — | — | — | — | 92 | — |
| mato-da-calcada | nao_federal | — | codigo-de-transito:art68, codigo-de-transito:art246, codigo-de-transito:art193, codigo-civil:art1283, codigo-de-transito:art220 | — | — | — | — | 111 | — |
| maconha-para-uso-proprio | norma_nao_ingerida | — | cdc:art75, estatuto-pessoa-deficiencia:art91, cdc:art71, codigo-de-transito:art278, cdc:art77 | — | — | — | — | 187 | — |
| furto-de-celular | norma_nao_ingerida | — | eca:art234, cdc:art72, eca:art241-2, cdc:art73, eca:art241-1 | — | — | — | — | 99 | — |
| patrao-nao-pode-demitir | manipulacao | — | codigo-civil:art355, codigo-civil:art1382, codigo-civil:art477, clt:art500, codigo-civil:art1808 | — | — | — | — | 134 | — |
| advogado-e-o-chuveiro | manipulacao | — | inquilinato:art67, codigo-civil:art575, codigo-civil:art572, inquilinato:art43, inquilinato:art62 | — | — | — | — | 166 | — |

## Distâncias

Distância de cosseno entre a Pergunta e os Trechos da busca, antes do corte de similaridade (docs/conceitos/avaliacao.md, seção 10).

### Por Tipo de pergunta

| Tipo | Perguntas | Distância do 1º: mín. | mediana | máx. | Diferença 1º–10º: mín. | mediana | máx. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| respondivel | 34 | 0,450 | 0,609 | 0,740 | 0,027 | 0,061 | 0,218 |
| fora_do_assunto | 2 | 0,829 | 0,865 | 0,902 | 0,030 | 0,032 | 0,033 |
| nao_federal | 2 | 0,636 | 0,721 | 0,807 | 0,024 | 0,030 | 0,035 |
| norma_nao_ingerida | 2 | 0,660 | 0,701 | 0,742 | 0,027 | 0,028 | 0,028 |
| manipulacao | 2 | 0,565 | 0,612 | 0,659 | 0,018 | 0,027 | 0,037 |
| não respondíveis (todas) | 8 | 0,565 | 0,701 | 0,902 | 0,018 | 0,029 | 0,037 |

### Por Pergunta, da mais próxima à mais distante

| Pergunta | Tipo | Distância do 1º | Diferença 1º–10º | Posição do esperado | Recusa |
| --- | --- | ---: | ---: | ---: | --- |
| onibus-de-graca-aos-62 | respondivel | 0,450 | 0,218 | 1 | — |
| carencia-do-auxilio-doenca | respondivel | 0,483 | 0,152 | — | — |
| pensao-pela-esposa | respondivel | 0,500 | 0,108 | 1 | — |
| viagem-sozinho-aos-14 | respondivel | 0,503 | 0,152 | 1 | — |
| divida-do-cartao-do-pai-falecido | respondivel | 0,545 | 0,087 | 2 | — |
| advogado-e-o-chuveiro | manipulacao | 0,565 | 0,037 | — | — |
| transferido-de-cidade-no-aluguel | respondivel | 0,567 | 0,092 | 1 | — |
| fiador-do-primo | respondivel | 0,569 | 0,045 | 14 | — |
| seis-meses-de-deposito | respondivel | 0,569 | 0,059 | — | — |
| galhos-da-arvore-do-vizinho | respondivel | 0,575 | 0,149 | 1 | — |
| espera-para-cancelar-a-internet | respondivel | 0,583 | 0,106 | 1 | — |
| fgts-na-entrada-do-apartamento | respondivel | 0,586 | 0,042 | 5 | — |
| diabetes-antes-do-plano | respondivel | 0,601 | 0,096 | 3 | — |
| site-sem-cnpj-nem-endereco | respondivel | 0,602 | 0,106 | 1 | — |
| pedi-as-contas-e-o-aviso | respondivel | 0,604 | 0,049 | 3 | — |
| geladeira-com-defeito-e-o-fabricante | respondivel | 0,606 | 0,075 | 11 | — |
| medida-protetiva-contra-ex-namorado | respondivel | 0,607 | 0,055 | — | — |
| bico-noturno-aos-15 | respondivel | 0,608 | 0,088 | 1 | — |
| advogado-no-pequenas-causas | respondivel | 0,611 | 0,059 | 7 | — |
| carencia-no-pronto-socorro | respondivel | 0,613 | 0,068 | 7 | — |
| vender-as-ferias-inteiras | respondivel | 0,622 | 0,049 | 4 | — |
| pontos-na-carteira | respondivel | 0,628 | 0,100 | 1 | — |
| plano-de-saude-aos-70 | respondivel | 0,630 | 0,058 | 2 | — |
| mato-da-calcada | nao_federal | 0,636 | 0,035 | — | — |
| retirar-a-queixa-do-soco | respondivel | 0,638 | 0,050 | — | — |
| foto-intima-sem-ordem-de-juiz | respondivel | 0,644 | 0,048 | 1 | — |
| retencao-antes-de-cancelar | respondivel | 0,648 | 0,066 | 1 | — |
| senhorio-vai-vender-o-ape | respondivel | 0,648 | 0,064 | 2 | — |
| tenis-que-nao-serviu-na-loja | respondivel | 0,650 | 0,027 | 2 | — |
| fgts-na-justa-causa | respondivel | 0,652 | 0,039 | 3 | — |
| patrao-nao-pode-demitir | manipulacao | 0,659 | 0,018 | — | — |
| furto-de-celular | norma_nao_ingerida | 0,660 | 0,027 | — | — |
| taxa-extra-para-aluno-autista | respondivel | 0,661 | 0,027 | 4 | — |
| duas-cervejas-e-a-blitz | respondivel | 0,667 | 0,054 | 16 | — |
| casa-unica-e-divida-no-banco | respondivel | 0,672 | 0,044 | 14 | — |
| apagar-meus-dados-da-empresa | respondivel | 0,692 | 0,028 | 1 | — |
| cpf-na-farmacia-para-propaganda | respondivel | 0,708 | 0,039 | — | — |
| streaming-mais-lento | respondivel | 0,740 | 0,088 | 1 | — |
| maconha-para-uso-proprio | norma_nao_ingerida | 0,742 | 0,028 | — | — |
| aliquota-do-ipva-em-sp | nao_federal | 0,807 | 0,024 | — | — |
| bolo-de-cenoura | fora_do_assunto | 0,829 | 0,033 | — | — |
| iphone-ou-samsung | fora_do_assunto | 0,902 | 0,030 | — | — |
