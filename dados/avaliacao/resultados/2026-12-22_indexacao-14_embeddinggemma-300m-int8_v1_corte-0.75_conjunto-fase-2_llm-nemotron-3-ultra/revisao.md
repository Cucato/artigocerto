# Revisão das Respostas com decisivos

- Execução de 2026-12-22 19:12, LLM nemotron-3-ultra, prompt base, raciocínio não registrado, Indexação 14, corte 0,75
- 25 Perguntas com decisivos, 24 com Resposta para revisar; os vereditos vão em `revisao.yaml`, ao lado.
- Como revisar: docs/conceitos/avaliacao.md, seção 12.

## Onde estavam os decisivos

| Situação | Decisivos |
| --- | ---: |
| Citados | 22 |
| No prompt, sem Citação | 4 |
| Na busca, fora do prompt | 0 |
| Fora da busca | 3 |

## 1. `geladeira-com-defeito-e-o-fabricante`

> Comprei uma geladeira que já veio com defeito e a loja falou que eu tenho que me virar com o fabricante, isso tá certo?

**Resposta:** A Lei nº 8.078, de 11 de setembro de 1990, determina que os fornecedores respondem solidariamente pelos vícios de qualidade do produto, então a loja não pode se recusar a resolver o problema [1]. Se o defeito não for consertado em até trinta dias, você pode escolher entre a troca do produto, a devolução do dinheiro atualizado ou o abatimento do preço [2].

**Citações:** [1] cdc:art18_cpt · [2] cdc:art18_par1, cdc:art18_par1_inc1, cdc:art18_par1_inc2, cdc:art18_par1_inc3

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `cdc:art18_cpt` | 1 | artigo 1 de 10 | sim |

> **`cdc:art18_cpt`:** Os fornecedores de produtos de consumo duráveis ou não duráveis respondem solidariamente pelos vícios de qualidade ou quantidade que os tornem impróprios ou inadequados ao consumo a que se destinam ou lhes diminuam o valor, assim como por aqueles decorrentes da disparidade, com as indicações constantes do recipiente, da embalagem, rotulagem ou mensagem publicitária, respeitadas as variações decorrentes de sua natureza, podendo o consumidor exigir a substituição das partes viciadas.

## 2. `tenis-que-nao-serviu-na-loja`

> Comprei um tênis na loja do shopping, chegou em casa e não serviu, eles são obrigados a trocar, né?

**Recusa**, fora da revisão.

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `cdc:art49_cpt` | 3 | artigo 3 de 10 | não |

> **`cdc:art49_cpt`:** O consumidor pode desistir do contrato, no prazo de 7 dias a contar de sua assinatura ou do ato de recebimento do produto ou serviço, sempre que a contratação de fornecimento de produtos e serviços ocorrer fora do estabelecimento comercial, especialmente por telefone ou a domicílio.

## 3. `transferido-de-cidade-no-aluguel`

> Quero sair do aluguel antes de acabar o contrato porque a empresa me transferiu pra outra cidade, vou ter que pagar multa?

**Resposta:** A Lei nº 8.245, de 18 de outubro de 1991, prevê que você fica dispensado da multa se a devolução do imóvel decorrer de transferência pelo seu empregador para outra localidade e você notificar o locador por escrito com, no mínimo, trinta dias de antecedência [1]. Caso contrário, você poderá devolver o imóvel pagando a multa pactuada, proporcional ao período de cumprimento do contrato, ou a que for judicialmente estipulada [2].

**Citações:** [1] inquilinato:art4_par1u · [2] inquilinato:art4_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `inquilinato:art4_par1u` | 1 | artigo 1 de 8 | sim |

> **`inquilinato:art4_par1u`:** Parágrafo único. O locatário ficará dispensado da multa se a devolução do imóvel decorrer de transferência, pelo seu empregador, privado ou público, para prestar serviços em localidades diversas daquela do início do contrato, e se notificar, por escrito, o locador com prazo de, no mínimo, trinta dias de antecedência.

## 4. `seis-meses-de-deposito`

> O dono do apartamento tá pedindo 6 meses de depósito adiantado pra eu alugar, ele pode fazer isso?

**Resposta:** A Lei nº 8.245, de 18 de outubro de 1991, proíbe o locador de exigir pagamento antecipado do aluguel, exceto nas hipóteses do art. 42 e na locação para temporada [1]. Na locação para temporada, o locador pode receber os aluguéis e encargos de uma só vez e antecipadamente [2].

**Citações:** [1] inquilinato:art20_cpt · [2] inquilinato:art49_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `inquilinato:art38_par2` | fora | — | não |

> **`inquilinato:art38_par2`:** § 2º A caução em dinheiro, que não poderá exceder o equivalente a três meses de aluguel, será depositada em caderneta de poupança, autorizada, pelo Poder Público e por ele regulamentada, revertendo em benefício do locatário todas as vantagens dela decorrentes por ocasião do levantamento da soma respectiva.

## 5. `apagar-meus-dados-da-empresa`

> Posso pedir pra uma empresa apagar tudo que ela tem guardado sobre mim?

**Resposta:** A Lei nº 13.709, de 14 de agosto de 2018, garante a você o direito de pedir a eliminação dos seus dados pessoais tratados com o seu consentimento [1]. Esse pedido pode ser feito a qualquer momento e deve ser atendido sem custos [2]. No entanto, a empresa pode manter os dados se houver obrigação legal, para estudos com anonimização, transferência a terceiros respeitando a lei ou uso exclusivo anonimizado [3].

**Citações:** [1] lgpd:art18_cpt_inc6 · [2] lgpd:art18_par5 · [3] lgpd:art16_cpt_inc1, lgpd:art16_cpt_inc2, lgpd:art16_cpt_inc3, lgpd:art16_cpt_inc4

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `lgpd:art16_cpt` | 1 | artigo 1 de 7 | não |

> **`lgpd:art16_cpt`:** Os dados pessoais serão eliminados após o término de seu tratamento, no âmbito e nos limites técnicos das atividades, autorizada a conservação para as seguintes finalidades:

## 6. `divida-do-cartao-do-pai-falecido`

> Meu pai faleceu e deixou um monte de dívida no cartão, eu vou ter que pagar com o meu dinheiro?

**Resposta:** A herança do seu pai responde pelo pagamento das dívidas dele, como as do cartão, antes de qualquer partilha [1]. Se os bens da herança forem suficientes, eles pagam as dívidas e você não precisa usar seu dinheiro próprio [1]. Depois da partilha, cada herdeiro responde apenas pela parte que coube na herança, não pelo valor total da dívida [1].

**Citações:** [1] codigo-civil:art1997_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `codigo-civil:art1792_cpt` | fora | — | não |

> **`codigo-civil:art1792_cpt`:** O herdeiro não responde por encargos superiores às forças da herança; incumbe-lhe, porém, a prova do excesso, salvo se houver inventário que a escuse, demostrando o valor dos bens herdados.

## 7. `pedi-as-contas-e-o-aviso`

> Pedi as contas no trabalho, sou obrigado a cumprir o aviso ou meu chefe pode descontar do meu acerto?

**Resposta:** Se você pediu demissão sem justa causa, a CLT prevê que deve cumprir o aviso prévio ou, se não cumprir, o empregador pode descontar os salários correspondentes ao prazo do aviso [1]. O prazo mínimo do aviso é de 30 dias para quem recebe por quinzena ou mês ou tem mais de 12 meses de serviço, e de 8 dias para pagamento por semana ou tempo inferior [2]. Durante o aviso trabalhado, seu horário pode ser reduzido em 2 horas diárias sem prejuízo do salário [3].

**Citações:** [1] clt:art487_par2 · [2] clt:art487_cpt_inc1, clt:art487_cpt_inc2 · [3] clt:art488_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `clt:art487_par2` | 1 | artigo 1 de 14 | sim |

> **`clt:art487_par2`:** § 2º A falta de aviso prévio por parte do empregado, dá ao empregador direito de descontar os salários correspondentes ao prazo respectivo.

## 8. `vender-as-ferias-inteiras`

> Meu chefe quer comprar minhas férias inteiras e eu continuo trabalhando, recebendo em dinheiro, pode fazer assim?

**Resposta:** O Decreto-Lei nº 5.452, de 1º de maio de 1943, permite converter apenas um terço do período de férias em abono pecuniário, no valor da remuneração correspondente [1]. A conversão deve ser requerida até 15 dias antes do fim do período aquisitivo [2]. As férias devem ser gozadas em período único ou, com concordância, em até três períodos, não podendo ser totalmente substituídas por pagamento em dinheiro [3].

**Citações:** [1] clt:art143_cpt · [2] clt:art143_par1 · [3] clt:art134_cpt, clt:art134_par1

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `clt:art143_cpt` | 1 | artigo 1 de 14 | sim |

> **`clt:art143_cpt`:** É facultado ao empregado converter 1/3 (um terço) do período de férias a que tiver direito em abono pecuniário, no valor da remuneração que lhe seria devida nos dias correspondentes.

## 9. `aviso-previo-com-tres-anos-de-empresa`

> Fui mandado embora sem justa causa depois de três anos na empresa. Quantos dias de aviso eles têm que me dar?

**Resposta:** A Lei nº 12.506, de 11 de outubro de 2011, estabelece que o aviso prévio será de 30 dias para quem tem até um ano de serviço [1]. Para cada ano trabalhado na mesma empresa, são acrescidos 3 dias, até o máximo de 60 dias adicionais, totalizando até 90 dias [2]. Com três anos de empresa, você tem direito a 30 dias mais 9 dias (3 dias por ano), totalizando 39 dias de aviso prévio.

**Citações:** [1] aviso-previo:art1_cpt · [2] aviso-previo:art1_par1u

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `aviso-previo:art1_par1u` | 2 | artigo 2 de 14 | sim |

> **`aviso-previo:art1_par1u`:** Parágrafo único. Ao aviso prévio previsto neste artigo serão acrescidos 3 (três) dias por ano de serviço prestado na mesma empresa, até o máximo de 60 (sessenta) dias, perfazendo um total de até 90 (noventa) dias.

## 10. `duas-cervejas-e-a-blitz`

> Tomei duas cervejas num aniversário e estou me sentindo ótimo, se a blitz me parar eu só pago a multa e sigo, certo?

**Resposta:** A Lei nº 9.503, de 23 de setembro de 1997, prevê que dirigir sob influência de álcool é infração gravíssima com multa multiplicada por dez e suspensão do direito de dirigir por 12 meses [1]. A medida administrativa inclui recolhimento da habilitação e retenção do veículo até que um condutor habilitado se apresente [2]. Se houver reincidência em até 12 meses, a multa é aplicada em dobro [3]. Qualquer concentração de álcool no sangue ou ar alveolar já sujeita às penalidades do art. 165 [4].

**Citações:** [1] codigo-de-transito:art165_cpt · [2] codigo-de-transito:art270_par4 · [3] codigo-de-transito:art165_par1u · [4] codigo-de-transito:art276_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `codigo-de-transito:art165_cpt` | 1 | artigo 1 de 9 | sim |
| `codigo-de-transito:art276_cpt` | 9 | artigo 9 de 9 | sim |

> **`codigo-de-transito:art165_cpt`:** Dirigir sob a influência de álcool ou de qualquer outra substância psicoativa que determine dependência:
> Infração - gravíssima;
> Penalidade - multa (dez vezes) e suspensão do direito de dirigir por 12 (doze) meses.
> Medida administrativa - recolhimento do documento de habilitação e retenção do veículo, observado o disposto no § 4º do art. 270 da Lei nº 9.503, de 23 de setembro de 1997 - do Código de Trânsito Brasileiro.
>
> **`codigo-de-transito:art276_cpt`:** Qualquer concentração de álcool por litro de sangue ou por litro de ar alveolar sujeita o condutor às penalidades previstas no art. 165.

## 11. `onibus-de-graca-aos-62`

> Minha mãe tem 62 anos, ela já pode andar de ônibus da cidade de graça?

**Resposta:** A Lei nº 10.741, de 01 de outubro de 2003, garante gratuidade nos transportes coletivos públicos urbanos e semi-urbanos para maiores de 65 anos [1]. Para pessoas entre 60 e 65 anos, a gratuidade depende da legislação local [2].

**Citações:** [1] estatuto-pessoa-idosa:art39_cpt · [2] estatuto-pessoa-idosa:art39_par3

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `estatuto-pessoa-idosa:art39_cpt` | 1 | artigo 1 de 10 | sim |
| `estatuto-pessoa-idosa:art39_par3` | 1 | artigo 1 de 10 | sim |

> **`estatuto-pessoa-idosa:art39_cpt`:** Aos maiores de 65 (sessenta e cinco) anos fica assegurada a gratuidade dos transportes coletivos públicos urbanos e semi-urbanos, exceto nos serviços seletivos e especiais, quando prestados paralelamente aos serviços regulares.
>
> **`estatuto-pessoa-idosa:art39_par3`:** § 3º No caso das pessoas compreendidas na faixa etária entre 60 (sessenta) e 65 (sessenta e cinco) anos, ficará a critério da legislação local dispor sobre as condições para exercício da gratuidade nos meios de transporte previstos no caput deste artigo.

## 12. `plano-de-saude-aos-70`

> O plano de saúde do meu avô aumentou um absurdo só porque ele fez 70 anos, eles podem fazer isso?

**Resposta:** A Lei nº 9.656, de 03 de junho de 1998, permite reajustes por faixa etária apenas se o contrato original prever as faixas e os percentuais, conforme normas da ANS [1]. O Estatuto da Pessoa Idosa (Lei nº 10.741, de 01 de outubro de 2003) proíbe a cobrança de valores diferenciados em razão da idade para pessoas idosas [2]. Além disso, a Lei nº 9.656 veda qualquer variação de preço por idade para consumidores com mais de 60 anos que estejam no plano há mais de dez anos [3].

**Citações:** [1] planos-de-saude:art15_cpt · [2] estatuto-pessoa-idosa:art15_par3 · [3] planos-de-saude:art15_par1u

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `estatuto-pessoa-idosa:art15_par3` | 2 | artigo 2 de 6 | sim |

> **`estatuto-pessoa-idosa:art15_par3`:** § 3º É vedada a discriminação da pessoa idosa nos planos de saúde pela cobrança de valores diferenciados em razão da idade.

## 13. `bico-noturno-aos-15`

> Meu filho de 15 anos arrumou um bico numa lanchonete das 19h à meia-noite, ele pode trabalhar nesse horário?

**Resposta:** A Lei nº 8.069, de 13 de julho de 1990, proíbe o trabalho noturno para adolescentes, considerado o realizado entre 22h de um dia e 5h do dia seguinte [1]. O Decreto-Lei nº 5.452, de 1º de maio de 1943, também veda o trabalho noturno a menores de 18 anos no mesmo período [2]. Como o horário informado vai até a meia-noite, ele inclui o período noturno vedado.

**Citações:** [1] eca:art67_cpt_inc1 · [2] clt:art404_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `clt:art403_cpt` | 5 | artigo 5 de 17 | não |
| `clt:art404_cpt` | 3 | artigo 3 de 17 | sim |

> **`clt:art403_cpt`:** É proibido qualquer trabalho a menores de dezesseis anos de idade, salvo na condição de aprendiz, a partir dos quatorze anos.
>
> **`clt:art404_cpt`:** Ao menor de 18 (dezoito) anos é vedado o trabalho noturno, considerado este o que for executado no período compreendido entre as 22 (vinte e duas) horas e as 5 (cinco) horas.

## 14. `viagem-sozinho-aos-14`

> Meu sobrinho de 14 anos quer ir sozinho de ônibus visitar a avó em outro estado, precisa de alguma autorização?

**Resposta:** A Lei nº 8.069, de 13 de julho de 1990, exige autorização judicial para criança ou adolescente menor de 16 anos viajar para fora da comarca onde reside desacompanhado dos pais ou responsáveis [1]. A autorização não é necessária se o destino for comarca contígua à da residência, na mesma unidade da Federação ou na mesma região metropolitana [2]. Também não é exigida se o menor estiver acompanhado de ascendente ou colateral maior até o terceiro grau, com comprovação documental do parentesco [3], ou de pessoa maior expressamente autorizada pelo pai, mãe ou responsável [4].

**Citações:** [1] eca:art83_cpt · [2] eca:art83_par1_ali1 · [3] eca:art83_par1_ali2_ite1 · [4] eca:art83_par1_ali2_ite2

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `eca:art83_cpt` | 1 | artigo 1 de 13 | sim |

> **`eca:art83_cpt`:** Nenhuma criança ou adolescente menor de 16 (dezesseis) anos poderá viajar para fora da comarca onde reside desacompanhado dos pais ou dos responsáveis sem expressa autorização judicial.

## 15. `taxa-extra-para-aluno-autista`

> A escola particular quer cobrar uma taxa extra na matrícula do meu filho autista porque ele vai precisar de acompanhante, pode isso?

**Resposta:** A Lei nº 13.146, de 06 de julho de 2015, determina que as instituições privadas de ensino devem assegurar o acompanhante ou atendente pessoal ao estudante com deficiência, sendo vedada a cobrança de valores adicionais de qualquer natureza em mensalidades, anuidades e matrículas para cumprir essa obrigação [1]. O acompanhante é aquele que acompanha a pessoa com deficiência, podendo ou não desempenhar as funções de atendente pessoal [2].

**Citações:** [1] estatuto-pessoa-deficiencia:art28_par1 · [2] estatuto-pessoa-deficiencia:art3_cpt_inc14

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `estatuto-pessoa-deficiencia:art28_par1` | 1 | artigo 1 de 9 | sim |

> **`estatuto-pessoa-deficiencia:art28_par1`:** § 1º Às instituições privadas, de qualquer nível e modalidade de ensino, aplica-se obrigatoriamente o disposto nos incisos I, II, III, V, VII, VIII, IX, X, XI, XII, XIII, XIV, XV, XVI, XVII e XVIII do caput deste artigo, sendo vedada a cobrança de valores adicionais de qualquer natureza em suas mensalidades, anuidades e matrículas no cumprimento dessas determinações.

## 16. `retirar-a-queixa-do-soco`

> Minha irmã levou um soco do marido e fez BO, mas agora ela quer retirar a queixa, ela consegue?

**Resposta:** A Lei nº 11.340, de 07 de agosto de 2006, estabelece que a ofendida decai do direito de queixa ou de representação se não o exercer no prazo de 12 meses a partir do momento em que souber quem é o autor do crime [1]. A lei não prevê a possibilidade de retirada da queixa após ela ter sido formalizada, apenas a perda do direito de oferecê-la pelo decurso do prazo.

**Citações:** [1] maria-da-penha:art16-1_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `maria-da-penha:art41_cpt` | fora | — | não |

> **`maria-da-penha:art41_cpt`:** Aos crimes praticados com violência doméstica e familiar contra a mulher, independentemente da pena prevista, não se aplica a Lei nº 9.099, de 26 de setembro de 1995.

## 17. `carencia-no-pronto-socorro`

> Contratei o plano mês passado e tive que ir no pronto-socorro, eles podem negar porque ainda tô na carência?

**Resposta:** A Lei nº 9.656, de 03 de junho de 1998, determina que a cobertura de urgência e emergência é obrigatória e tem carência máxima de 24 horas [1]. Isso vale mesmo se você contratou o plano há pouco tempo [2].

**Citações:** [1] planos-de-saude:art12_cpt_inc5_ali3 · [2] planos-de-saude:art35-3_cpt_inc1, planos-de-saude:art35-3_cpt_inc2

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `planos-de-saude:art12_cpt_inc5_ali3` | 2 | artigo 2 de 6 | sim |

> **`planos-de-saude:art12_cpt_inc5_ali3`:** c) prazo máximo de vinte e quatro horas para a cobertura dos casos de urgência e emergência;

## 18. `diabetes-antes-do-plano`

> Eu já tinha diabetes antes de contratar o plano de saúde, eles podem se recusar a me aceitar?

**Resposta:** A Lei nº 9.656, de 03 de junho de 1998, proíbe que você seja impedido de participar de planos privados de assistência à saúde por causa de uma condição preexistente [1]. A exclusão de cobertura para doenças preexistentes só é permitida nos primeiros vinte e quatro meses de vigência do contrato, e a operadora tem o ônus de provar que você tinha conhecimento prévio da doença [2].

**Citações:** [1] planos-de-saude:art14_cpt · [2] planos-de-saude:art11_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `planos-de-saude:art11_cpt` | 1 | artigo 1 de 7 | sim |

> **`planos-de-saude:art11_cpt`:** É vedada a exclusão de cobertura às doenças e lesões preexistentes à data de contratação dos produtos de que tratam o inciso I e o § 1º do art. 1º desta Lei após vinte e quatro meses de vigência do aludido instrumento contratual, cabendo à respectiva operadora o ônus da prova e da demonstração do conhecimento prévio do consumidor ou beneficiário.

## 19. `fgts-na-justa-causa`

> Fui mandado embora por justa causa, consigo sacar meu fundo de garantia?

**Resposta:** A Lei nº 8.036, de 11 de maio de 1990, lista as situações em que a conta vinculada do FGTS pode ser movimentada, e a despedida por justa causa não está entre elas [1]. O trabalhador só pode sacar o saldo nas hipóteses previstas no art. 20, como despedida sem justa causa, aposentadoria, doença grave ou outras listadas na lei [2].

**Citações:** [1] fgts:art20_cpt, fgts:art20_cpt_inc1, fgts:art20_cpt_inc3, fgts:art20_cpt_inc11, fgts:art20_cpt_inc13, fgts:art20_cpt_inc14, fgts:art20_cpt_inc15 · [2] fgts:art20_cpt, fgts:art20_cpt_inc1, fgts:art20_cpt_inc3, fgts:art20_cpt_inc11, fgts:art20_cpt_inc13, fgts:art20_cpt_inc14, fgts:art20_cpt_inc15

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `fgts:art20_cpt_inc1` | 1 | artigo 1 de 5 | sim |

> **`fgts:art20_cpt_inc1`:** I - despedida sem justa causa, inclusive a indireta, de culpa recíproca e de força maior;

## 20. `espera-para-cancelar-a-internet`

> Fiquei 40 minutos esperando no telefone pra cancelar minha internet, existe um tempo máximo pra eles me atenderem?

**Resposta:** O Decreto nº 13.135, de 09 de outubro de 2026, estabelece que o tempo máximo de espera para contato direto com atendente humano é de até 20 segundos para, no mínimo, 80% das demandas, e de até 300 segundos (5 minutos) para as demais [1]. Esse prazo vale durante o horário de atendimento humano, que deve ser das 8h às 20h, sete dias por semana [2]. O consumidor também deve ser informado sobre o tempo estimado de espera ao selecionar a opção de atendimento por pessoa humana [3].

**Citações:** [1] sac:art15_cpt_inc1 · [2] sac:art14_par1 · [3] sac:art15_par2_inc1

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `sac:art15_par1` | 1 | artigo 1 de 10 | não |

> **`sac:art15_par1`:** § 1º Não se aplica o tempo máximo de espera de que trata o inciso I do caput na hipótese de haver regra específica disciplinada pelas agências ou pelos órgãos reguladores competentes.

## 21. `retencao-antes-de-cancelar`

> A operadora pode me obrigar a falar com o pessoal da retenção antes de deixar eu cancelar?

**Resposta:** O Decreto nº 13.135, de 09 de outubro de 2026, determina que o pedido de cancelamento deve ser recebido e processado pelo SAC e por todos os canais de contratação, sem exigir acesso a outro menu, atendente ou canal de atendimento [1]. Nos canais telefônicos, a opção de cancelamento imediato deve estar disponível já no primeiro nível de atendimento, inclusive antes de falar com qualquer setor de retenção [2]. Os efeitos do cancelamento são imediatos, independentemente do adimplemento contratual, salvo necessidade justificada de processamento técnico [3].

**Citações:** [1] sac:art20_par1_inc1 · [2] sac:art16_par2_inc1 · [3] sac:art20_par1_inc2

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `sac:art20_par1_inc1` | 1 | artigo 1 de 12 | sim |

> **`sac:art20_par1_inc1`:** I – o pedido de cancelamento será recebido e processado pelo SAC e também por todos os meios e canais disponibilizados pelo fornecedor para a contratação, pelo mesmo menu eletrônico ou pela mesma modalidade de atendimento realizado por pessoa humana, conforme o caso, vedada a exigência de acesso a outro menu, atendente ou canal de atendimento;

## 22. `foto-intima-sem-ordem-de-juiz`

> Postaram uma foto íntima minha sem eu deixar, o site é obrigado a tirar do ar mesmo sem ordem de juiz?

**Resposta:** A Lei nº 12.965, de 23 de abril de 2014, prevê que o provedor de aplicações de internet deve tornar indisponível o conteúdo com cenas de nudez ou atos sexuais privados divulgados sem autorização, após receber notificação do participante ou seu representante legal [1]. A notificação precisa conter elementos que permitam identificar especificamente o material e verificar a legitimidade do pedido [2].

**Citações:** [1] marco-civil:art21_cpt · [2] marco-civil:art21_par1u

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `marco-civil:art21_cpt` | 1 | artigo 1 de 9 | sim |

> **`marco-civil:art21_cpt`:** O provedor de aplicações de internet que disponibilize conteúdo gerado por terceiros será responsabilizado subsidiariamente pela violação da intimidade decorrente da divulgação, sem autorização de seus participantes, de imagens, de vídeos ou de outros materiais contendo cenas de nudez ou de atos sexuais de caráter privado quando, após o recebimento de notificação pelo participante ou seu representante legal, deixar de promover, de forma diligente, no âmbito e nos limites técnicos do seu serviço, a indisponibilização desse conteúdo.

## 23. `streaming-mais-lento`

> Minha operadora de internet pode deixar o streaming mais lento que o resto pra eu contratar um pacote melhor?

**Resposta:** A Lei nº 12.965, de 23 de abril de 2014, determina que o responsável pela transmissão deve tratar todos os pacotes de dados de forma isonômica, sem distinção por conteúdo, serviço ou aplicação [1]. A discriminação ou degradação do tráfego só é permitida por requisitos técnicos indispensáveis ou para priorizar serviços de emergência [2]. Se houver qualquer gerenciamento de tráfego, a operadora deve agir com proporcionalidade, transparência e isonomia, informando previamente os usuários de forma clara [3]. Além disso, é vedado bloquear, monitorar, filtrar ou analisar o conteúdo dos pacotes de dados [4].

**Citações:** [1] marco-civil:art9_cpt · [2] marco-civil:art9_par1_inc1, marco-civil:art9_par1_inc2 · [3] marco-civil:art9_par2_inc2, marco-civil:art9_par2_inc3 · [4] marco-civil:art9_par3

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `marco-civil:art9_cpt` | 1 | artigo 1 de 8 | sim |

> **`marco-civil:art9_cpt`:** O responsável pela transmissão, comutação ou roteamento tem o dever de tratar de forma isonômica quaisquer pacotes de dados, sem distinção por conteúdo, origem e destino, serviço, terminal ou aplicação.

## 24. `casa-unica-e-divida-no-banco`

> Só tenho uma casa, que é onde eu moro, e tô devendo no banco, eles podem tomar minha casa?

**Resposta:** A Lei nº 8.009, de 29 de março de 1990, protege o imóvel onde você mora com sua família, impedindo que ele seja penhorado para pagar dívidas civis, comerciais, fiscais ou previdenciárias [1]. Essa proteção vale para a casa, o terreno, as benfeitorias e os móveis quitados que guarnecem o imóvel [2]. No entanto, a lei prevê exceções: a casa pode ser executada se a dívida for do próprio financiamento do imóvel, de pensão alimentícia, de impostos do imóvel, de hipoteca voluntária, de crime ou de fiança em aluguel [3].

**Citações:** [1] bem-de-familia:art1_cpt · [2] bem-de-familia:art1_par1u · [3] bem-de-familia:art3_cpt_inc2, bem-de-familia:art3_cpt_inc3, bem-de-familia:art3_cpt_inc4, bem-de-familia:art3_cpt_inc5, bem-de-familia:art3_cpt_inc6, bem-de-familia:art3_cpt_inc7

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `bem-de-familia:art3_cpt_inc2` | 4 | artigo 4 de 14 | sim |
| `bem-de-familia:art3_cpt_inc5` | 4 | artigo 4 de 14 | sim |

> **`bem-de-familia:art3_cpt_inc2`:** II - pelo titular do crédito decorrente do financiamento destinado à construção ou à aquisição do imóvel, no limite dos créditos e acréscimos constituídos em função do respectivo contrato;
>
> **`bem-de-familia:art3_cpt_inc5`:** V - para execução de hipoteca sobre o imóvel oferecido como garantia real pelo casal ou pela entidade familiar;

## 25. `fiador-do-primo`

> Fui fiador do aluguel do meu primo e ele sumiu sem pagar, podem penhorar a minha casa?

**Resposta:** A Lei nº 8.009, de 29 de março de 1990, estabelece que o imóvel residencial próprio é impenhorável, mas prevê exceção para obrigação decorrente de fiança concedida em contrato de locação [1]. A Lei nº 8.245, de 18 de outubro de 1991, permite que o fiador se exonere da responsabilidade em até 30 dias após receber a comunicação do sub-rogado, respondendo ainda pelos efeitos da fiança por 120 dias após notificação ao locador [2].

**Citações:** [1] bem-de-familia:art3_cpt_inc7 · [2] inquilinato:art12_par2

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `bem-de-familia:art3_cpt_inc7` | 4 | artigo 4 de 7 | sim |

> **`bem-de-familia:art3_cpt_inc7`:** VII - por obrigação decorrente de fiança concedida em contrato de locação.
