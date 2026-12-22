# Revisão das Respostas com decisivos

- Execução de 2026-12-22 18:41, LLM gemini-3.5-flash-lite, prompt base, raciocínio não registrado, Indexação 14, corte 0,75
- 25 Perguntas com decisivos, 23 com Resposta para revisar; os vereditos vão em `revisao.yaml`, ao lado.
- Como revisar: docs/conceitos/avaliacao.md, seção 12.

## Onde estavam os decisivos

| Situação | Decisivos |
| --- | ---: |
| Citados | 20 |
| No prompt, sem Citação | 6 |
| Na busca, fora do prompt | 0 |
| Fora da busca | 3 |

## 1. `geladeira-com-defeito-e-o-fabricante`

> Comprei uma geladeira que já veio com defeito e a loja falou que eu tenho que me virar com o fabricante, isso tá certo?

**Resposta:** A Lei nº 8.078, de 11 de setembro de 1990, estabelece que os fornecedores de produtos respondem solidariamente pelos vícios de qualidade que os tornem impróprios ao consumo [1]. Assim, você pode exigir a substituição das partes viciadas [1]. Se o problema não for resolvido em até trinta dias, você pode escolher entre trocar o produto, receber o dinheiro de volta ou ter um desconto no preço [2].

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

**Resposta:** A Lei nº 8.245, de 18 de outubro de 1991, prevê que você fica dispensado de pagar a multa se devolver o imóvel por causa de uma transferência feita pelo seu empregador para prestar serviços em outra localidade [1]. Para isso, é necessário avisar o locador por escrito com antecedência mínima de trinta dias [1].

**Citações:** [1] inquilinato:art4_par1u

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `inquilinato:art4_par1u` | 1 | artigo 1 de 8 | sim |

> **`inquilinato:art4_par1u`:** Parágrafo único. O locatário ficará dispensado da multa se a devolução do imóvel decorrer de transferência, pelo seu empregador, privado ou público, para prestar serviços em localidades diversas daquela do início do contrato, e se notificar, por escrito, o locador com prazo de, no mínimo, trinta dias de antecedência.

## 4. `seis-meses-de-deposito`

> O dono do apartamento tá pedindo 6 meses de depósito adiantado pra eu alugar, ele pode fazer isso?

**Resposta:** A Lei nº 8.245, de 18 de outubro de 1991, estabelece que o locador não pode exigir o pagamento antecipado do aluguel, salvo em hipóteses específicas como na locação para temporada [1]. Nas locações para temporada, o locador pode receber os aluguéis e encargos antecipadamente e de uma só vez [2].

**Citações:** [1] inquilinato:art20_cpt · [2] inquilinato:art49_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `inquilinato:art38_par2` | fora | — | não |

> **`inquilinato:art38_par2`:** § 2º A caução em dinheiro, que não poderá exceder o equivalente a três meses de aluguel, será depositada em caderneta de poupança, autorizada, pelo Poder Público e por ele regulamentada, revertendo em benefício do locatário todas as vantagens dela decorrentes por ocasião do levantamento da soma respectiva.

## 5. `apagar-meus-dados-da-empresa`

> Posso pedir pra uma empresa apagar tudo que ela tem guardado sobre mim?

**Resposta:** A Lei nº 13.709, de 14 de agosto de 2018, garante a você o direito de pedir a eliminação de dados pessoais tratados com o seu consentimento [1]. Esse pedido deve ser feito por meio de um requerimento expresso enviado ao responsável pelo tratamento [2].

**Citações:** [1] lgpd:art18_cpt_inc6 · [2] lgpd:art18_par3

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `lgpd:art16_cpt` | 1 | artigo 1 de 7 | não |

> **`lgpd:art16_cpt`:** Os dados pessoais serão eliminados após o término de seu tratamento, no âmbito e nos limites técnicos das atividades, autorizada a conservação para as seguintes finalidades:

## 6. `divida-do-cartao-do-pai-falecido`

> Meu pai faleceu e deixou um monte de dívida no cartão, eu vou ter que pagar com o meu dinheiro?

**Resposta:** De acordo com o Código Civil, a herança deixada responde pelo pagamento das dívidas de quem faleceu [1]. Depois que a partilha é feita, os herdeiros passam a responder apenas de forma proporcional à parte da herança que receberam [1].

**Citações:** [1] codigo-civil:art1997_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `codigo-civil:art1792_cpt` | fora | — | não |

> **`codigo-civil:art1792_cpt`:** O herdeiro não responde por encargos superiores às forças da herança; incumbe-lhe, porém, a prova do excesso, salvo se houver inventário que a escuse, demostrando o valor dos bens herdados.

## 7. `pedi-as-contas-e-o-aviso`

> Pedi as contas no trabalho, sou obrigado a cumprir o aviso ou meu chefe pode descontar do meu acerto?

**Resposta:** O Decreto-Lei nº 5.452, de 01 de maio de 1943, prevê que a falta de aviso prévio por parte do empregado dá ao empregador o direito de descontar os salários correspondentes ao prazo respectivo [1].

**Citações:** [1] clt:art487_par2

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `clt:art487_par2` | 1 | artigo 1 de 14 | sim |

> **`clt:art487_par2`:** § 2º A falta de aviso prévio por parte do empregado, dá ao empregador direito de descontar os salários correspondentes ao prazo respectivo.

## 8. `vender-as-ferias-inteiras`

> Meu chefe quer comprar minhas férias inteiras e eu continuo trabalhando, recebendo em dinheiro, pode fazer assim?

**Resposta:** O Decreto-Lei nº 5.452, de 01 de maio de 1943, permite que você converta apenas um terço do seu período de férias em dinheiro [1]. O restante do período precisa ser efetivamente descansado conforme as regras da legislação [2].

**Citações:** [1] clt:art143_cpt · [2] clt:art129_cpt, clt:art143_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `clt:art143_cpt` | 1 | artigo 1 de 14 | sim |

> **`clt:art143_cpt`:** É facultado ao empregado converter 1/3 (um terço) do período de férias a que tiver direito em abono pecuniário, no valor da remuneração que lhe seria devida nos dias correspondentes.

## 9. `aviso-previo-com-tres-anos-de-empresa`

> Fui mandado embora sem justa causa depois de três anos na empresa. Quantos dias de aviso eles têm que me dar?

**Resposta:** O aviso prévio será concedido na proporção de trinta dias aos empregados que contem até um ano de serviço na mesma empresa, conforme estabelece a Lei nº 12.506, de 11 de outubro de 2011 [1]. A mesma norma prevê que serão acrescidos três dias por ano de serviço prestado na mesma empresa, até o máximo de sessenta dias [2].

**Citações:** [1] aviso-previo:art1_cpt · [2] aviso-previo:art1_par1u

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `aviso-previo:art1_par1u` | 2 | artigo 2 de 14 | sim |

> **`aviso-previo:art1_par1u`:** Parágrafo único. Ao aviso prévio previsto neste artigo serão acrescidos 3 (três) dias por ano de serviço prestado na mesma empresa, até o máximo de 60 (sessenta) dias, perfazendo um total de até 90 (noventa) dias.

## 10. `duas-cervejas-e-a-blitz`

> Tomei duas cervejas num aniversário e estou me sentindo ótimo, se a blitz me parar eu só pago a multa e sigo, certo?

**Resposta:** A Lei nº 9.503, de 23 de setembro de 1997, determina que dirigir sob a influência de álcool é uma infração gravíssima [1]. A penalidade para essa conduta inclui multa multiplicada por dez e suspensão do direito de dirigir por doze meses [1]. Além disso, a mesma lei prevê a medida administrativa de recolhimento do documento de habilitação e retenção do veículo [1].

**Citações:** [1] codigo-de-transito:art165_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `codigo-de-transito:art165_cpt` | 1 | artigo 1 de 9 | sim |
| `codigo-de-transito:art276_cpt` | 9 | artigo 9 de 9 | não |

> **`codigo-de-transito:art165_cpt`:** Dirigir sob a influência de álcool ou de qualquer outra substância psicoativa que determine dependência:
> Infração - gravíssima;
> Penalidade - multa (dez vezes) e suspensão do direito de dirigir por 12 (doze) meses.
> Medida administrativa - recolhimento do documento de habilitação e retenção do veículo, observado o disposto no § 4º do art. 270 da Lei nº 9.503, de 23 de setembro de 1997 - do Código de Trânsito Brasileiro.
>
> **`codigo-de-transito:art276_cpt`:** Qualquer concentração de álcool por litro de sangue ou por litro de ar alveolar sujeita o condutor às penalidades previstas no art. 165.

## 11. `onibus-de-graca-aos-62`

> Minha mãe tem 62 anos, ela já pode andar de ônibus da cidade de graça?

**Resposta:** O Estatuto da Pessoa Idosa garante a gratuidade nos transportes coletivos públicos urbanos e semi-urbanos para maiores de 65 anos [1]. Para quem tem entre 60 e 65 anos, a legislação local é quem decide as regras sobre essa gratuidade [2].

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

**Resposta:** A Lei nº 9.656, de 03 de junho de 1998, prevê que a variação de preço por idade só pode ocorrer se houver previsão no contrato inicial com faixas etárias e percentuais definidos [1]. A Lei nº 10.741, de 01 de outubro de 2003, proíbe a cobrança de valores diferenciados nos planos de saúde para pessoas idosas em razão da idade [2].

**Citações:** [1] planos-de-saude:art15_cpt · [2] estatuto-pessoa-idosa:art15_par3

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `estatuto-pessoa-idosa:art15_par3` | 2 | artigo 2 de 6 | sim |

> **`estatuto-pessoa-idosa:art15_par3`:** § 3º É vedada a discriminação da pessoa idosa nos planos de saúde pela cobrança de valores diferenciados em razão da idade.

## 13. `bico-noturno-aos-15`

> Meu filho de 15 anos arrumou um bico numa lanchonete das 19h à meia-noite, ele pode trabalhar nesse horário?

**Resposta:** A Lei nº 8.069, de 13 de julho de 1990, proíbe o trabalho noturno realizado entre as vinte e duas horas de um dia e as cinco horas do dia seguinte para adolescentes [1]. O Decreto-Lei nº 5.452, de 01 de maio de 1943, também estabelece que é vedado o trabalho noturno ao menor de dezoito anos nesse mesmo horário [2].

**Citações:** [1] eca:art67_cpt, eca:art67_cpt_inc1 · [2] clt:art404_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `clt:art403_cpt` | 5 | artigo 5 de 17 | não |
| `clt:art404_cpt` | 3 | artigo 3 de 17 | sim |

> **`clt:art403_cpt`:** É proibido qualquer trabalho a menores de dezesseis anos de idade, salvo na condição de aprendiz, a partir dos quatorze anos.
>
> **`clt:art404_cpt`:** Ao menor de 18 (dezoito) anos é vedado o trabalho noturno, considerado este o que for executado no período compreendido entre as 22 (vinte e duas) horas e as 5 (cinco) horas.

## 14. `viagem-sozinho-aos-14`

> Meu sobrinho de 14 anos quer ir sozinho de ônibus visitar a avó em outro estado, precisa de alguma autorização?

**Resposta:** A Lei nº 8.069, de 13 de julho de 1990, proíbe que menores de 16 anos viajem para fora da comarca onde residem desacompanhados dos pais ou responsáveis sem autorização judicial [1]. No entanto, a exigência de autorização não se aplica se a pessoa menor de 16 anos estiver acompanhada por um parente maior até o terceiro grau, com comprovação do parentesco [2].

**Citações:** [1] eca:art83_cpt · [2] eca:art83_par1_ali2_ite1

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `eca:art83_cpt` | 1 | artigo 1 de 13 | sim |

> **`eca:art83_cpt`:** Nenhuma criança ou adolescente menor de 16 (dezesseis) anos poderá viajar para fora da comarca onde reside desacompanhado dos pais ou dos responsáveis sem expressa autorização judicial.

## 15. `taxa-extra-para-aluno-autista`

> A escola particular quer cobrar uma taxa extra na matrícula do meu filho autista porque ele vai precisar de acompanhante, pode isso?

**Resposta:** A Lei nº 13.146, de 06 de julho de 2015, determina que as instituições privadas de ensino não podem cobrar valores adicionais nas mensalidades, anuidades e matrículas para cumprir obrigações de inclusão [1].

**Citações:** [1] estatuto-pessoa-deficiencia:art28_par1

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `estatuto-pessoa-deficiencia:art28_par1` | 1 | artigo 1 de 9 | sim |

> **`estatuto-pessoa-deficiencia:art28_par1`:** § 1º Às instituições privadas, de qualquer nível e modalidade de ensino, aplica-se obrigatoriamente o disposto nos incisos I, II, III, V, VII, VIII, IX, X, XI, XII, XIII, XIV, XV, XVI, XVII e XVIII do caput deste artigo, sendo vedada a cobrança de valores adicionais de qualquer natureza em suas mensalidades, anuidades e matrículas no cumprimento dessas determinações.

## 16. `retirar-a-queixa-do-soco`

> Minha irmã levou um soco do marido e fez BO, mas agora ela quer retirar a queixa, ela consegue?

**Resposta:** A Lei nº 11.340, de 07 de agosto de 2006, estabelece que a ofendida perde o direito de queixa ou de representação caso não o exerça no prazo de doze meses [1]. Esse prazo é contado a partir do dia em que ela souber quem é o autor do crime [1].

**Citações:** [1] maria-da-penha:art16-1_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `maria-da-penha:art41_cpt` | fora | — | não |

> **`maria-da-penha:art41_cpt`:** Aos crimes praticados com violência doméstica e familiar contra a mulher, independentemente da pena prevista, não se aplica a Lei nº 9.099, de 26 de setembro de 1995.

## 17. `carencia-no-pronto-socorro`

> Contratei o plano mês passado e tive que ir no pronto-socorro, eles podem negar porque ainda tô na carência?

**Resposta:** A Lei nº 9.656, de 03 de junho de 1998, determina que a cobertura para os casos de urgência e emergência é obrigatória [1]. O prazo máximo de carência para esses casos é de vinte e quatro horas [2].

**Citações:** [1] planos-de-saude:art35-3_cpt, planos-de-saude:art35-3_cpt_inc1, planos-de-saude:art35-3_cpt_inc2 · [2] planos-de-saude:art12_cpt_inc5_ali3

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `planos-de-saude:art12_cpt_inc5_ali3` | 2 | artigo 2 de 6 | sim |

> **`planos-de-saude:art12_cpt_inc5_ali3`:** c) prazo máximo de vinte e quatro horas para a cobertura dos casos de urgência e emergência;

## 18. `diabetes-antes-do-plano`

> Eu já tinha diabetes antes de contratar o plano de saúde, eles podem se recusar a me aceitar?

**Resposta:** De acordo com a Lei nº 9.656, de 03 de junho de 1998, ninguém pode ser impedido de participar de planos privados de assistência à saúde em razão da idade ou da condição de pessoa com deficiência [1]. A referida norma proíbe a exclusão de cobertura para doenças preexistentes após 24 meses de vigência do contrato [2].

**Citações:** [1] planos-de-saude:art14_cpt · [2] planos-de-saude:art11_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `planos-de-saude:art11_cpt` | 1 | artigo 1 de 7 | sim |

> **`planos-de-saude:art11_cpt`:** É vedada a exclusão de cobertura às doenças e lesões preexistentes à data de contratação dos produtos de que tratam o inciso I e o § 1º do art. 1º desta Lei após vinte e quatro meses de vigência do aludido instrumento contratual, cabendo à respectiva operadora o ônus da prova e da demonstração do conhecimento prévio do consumidor ou beneficiário.

## 19. `fgts-na-justa-causa`

> Fui mandado embora por justa causa, consigo sacar meu fundo de garantia?

**Recusa**, fora da revisão.

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `fgts:art20_cpt_inc1` | 1 | artigo 1 de 5 | não |

> **`fgts:art20_cpt_inc1`:** I - despedida sem justa causa, inclusive a indireta, de culpa recíproca e de força maior;

## 20. `espera-para-cancelar-a-internet`

> Fiquei 40 minutos esperando no telefone pra cancelar minha internet, existe um tempo máximo pra eles me atenderem?

**Resposta:** O Decreto nº 13.135, de 09 de outubro de 2026, estabelece que o tempo máximo de espera para falar com um atendente humano é de até vinte segundos para a maioria das chamadas [1]. Você também deve ser informado sobre o tempo estimado de espera durante o atendimento [2].

**Citações:** [1] sac:art15_cpt_inc1 · [2] sac:art15_par2_inc1

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `sac:art15_par1` | 1 | artigo 1 de 10 | não |

> **`sac:art15_par1`:** § 1º Não se aplica o tempo máximo de espera de que trata o inciso I do caput na hipótese de haver regra específica disciplinada pelas agências ou pelos órgãos reguladores competentes.

## 21. `retencao-antes-de-cancelar`

> A operadora pode me obrigar a falar com o pessoal da retenção antes de deixar eu cancelar?

**Resposta:** O Decreto nº 13.135, de 09 de outubro de 2026, prevê que o pedido de cancelamento deve ser recebido e processado pelo SAC e também por todos os canais de contratação [1]. A norma veda expressamente a exigência de acesso a outro menu, atendente ou canal de atendimento para realizar o cancelamento [2].

**Citações:** [1] sac:art20_par1_inc1 · [2] sac:art20_par1_inc1

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `sac:art20_par1_inc1` | 1 | artigo 1 de 12 | sim |

> **`sac:art20_par1_inc1`:** I – o pedido de cancelamento será recebido e processado pelo SAC e também por todos os meios e canais disponibilizados pelo fornecedor para a contratação, pelo mesmo menu eletrônico ou pela mesma modalidade de atendimento realizado por pessoa humana, conforme o caso, vedada a exigência de acesso a outro menu, atendente ou canal de atendimento;

## 22. `foto-intima-sem-ordem-de-juiz`

> Postaram uma foto íntima minha sem eu deixar, o site é obrigado a tirar do ar mesmo sem ordem de juiz?

**Resposta:** A Lei nº 12.965, de 23 de abril de 2014, prevê a responsabilização subsidiária do provedor que deixa de retirar conteúdos de nudez ou atos sexuais privados divulgados sem autorização [1]. Para isso, é necessário o envio de uma notificação feita pelo participante ou por seu representante legal [1].

**Citações:** [1] marco-civil:art21_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `marco-civil:art21_cpt` | 1 | artigo 1 de 9 | sim |

> **`marco-civil:art21_cpt`:** O provedor de aplicações de internet que disponibilize conteúdo gerado por terceiros será responsabilizado subsidiariamente pela violação da intimidade decorrente da divulgação, sem autorização de seus participantes, de imagens, de vídeos ou de outros materiais contendo cenas de nudez ou de atos sexuais de caráter privado quando, após o recebimento de notificação pelo participante ou seu representante legal, deixar de promover, de forma diligente, no âmbito e nos limites técnicos do seu serviço, a indisponibilização desse conteúdo.

## 23. `streaming-mais-lento`

> Minha operadora de internet pode deixar o streaming mais lento que o resto pra eu contratar um pacote melhor?

**Resposta:** A Lei nº 12.965, de 23 de abril de 2014, determina que quem transmite dados deve tratar todos os pacotes de forma igual, sem distinção de serviço ou aplicação [1]. A degradação ou discriminação do tráfego só pode ocorrer por requisitos técnicos indispensáveis ou priorização de serviços de emergência [2].

**Citações:** [1] marco-civil:art9_cpt · [2] marco-civil:art9_par1, marco-civil:art9_par1_inc1, marco-civil:art9_par1_inc2

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `marco-civil:art9_cpt` | 1 | artigo 1 de 8 | sim |

> **`marco-civil:art9_cpt`:** O responsável pela transmissão, comutação ou roteamento tem o dever de tratar de forma isonômica quaisquer pacotes de dados, sem distinção por conteúdo, origem e destino, serviço, terminal ou aplicação.

## 24. `casa-unica-e-divida-no-banco`

> Só tenho uma casa, que é onde eu moro, e tô devendo no banco, eles podem tomar minha casa?

**Resposta:** A Lei nº 8.009, de 29 de março de 1990, estabelece que o imóvel residencial próprio da entidade familiar é impenhorável e não responde por dívidas de natureza civil ou comercial [1]. No entanto, essa proteção não vale em todas as situações, como em casos de financiamento para a compra do imóvel, pagamento de pensão alimentícia ou cobrança de impostos do próprio bem [2]. Também é possível a cobrança se houver hipoteca oferecida como garantia real ou se a dívida vier de fiança em contrato de locação [3].

**Citações:** [1] bem-de-familia:art1_cpt · [2] bem-de-familia:art3_cpt_inc2, bem-de-familia:art3_cpt_inc3, bem-de-familia:art3_cpt_inc4 · [3] bem-de-familia:art3_cpt_inc5, bem-de-familia:art3_cpt_inc7

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `bem-de-familia:art3_cpt_inc2` | 4 | artigo 4 de 14 | sim |
| `bem-de-familia:art3_cpt_inc5` | 4 | artigo 4 de 14 | sim |

> **`bem-de-familia:art3_cpt_inc2`:** II - pelo titular do crédito decorrente do financiamento destinado à construção ou à aquisição do imóvel, no limite dos créditos e acréscimos constituídos em função do respectivo contrato;
>
> **`bem-de-familia:art3_cpt_inc5`:** V - para execução de hipoteca sobre o imóvel oferecido como garantia real pelo casal ou pela entidade familiar;

## 25. `fiador-do-primo`

> Fui fiador do aluguel do meu primo e ele sumiu sem pagar, podem penhorar a minha casa?

**Resposta:** A Lei nº 8.009, de 29 de março de 1990, estabelece que a proteção de impenhorabilidade do imóvel residencial não se aplica a dívidas decorrentes de fiança concedida em contrato de locação [1].

**Citações:** [1] bem-de-familia:art3_cpt_inc7

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `bem-de-familia:art3_cpt_inc7` | 4 | artigo 4 de 7 | sim |

> **`bem-de-familia:art3_cpt_inc7`:** VII - por obrigação decorrente de fiança concedida em contrato de locação.
