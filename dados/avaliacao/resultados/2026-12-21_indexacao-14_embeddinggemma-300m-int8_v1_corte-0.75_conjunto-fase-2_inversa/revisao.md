# Revisão das Respostas com decisivos

- Execução de 2026-12-21 17:37, LLM qwen3:8b-q4_K_M, prompt inversa, raciocínio desligado, Indexação 14, corte 0,75
- 25 Perguntas com decisivos, 24 com Resposta para revisar; os vereditos vão em `revisao.yaml`, ao lado.
- Como revisar: docs/conceitos/avaliacao.md, seção 12.

## Onde estavam os decisivos

| Situação | Decisivos |
| --- | ---: |
| Citados | 11 |
| No prompt, sem Citação | 15 |
| Na busca, fora do prompt | 0 |
| Fora da busca | 3 |

## 1. `geladeira-com-defeito-e-o-fabricante`

> Comprei uma geladeira que já veio com defeito e a loja falou que eu tenho que me virar com o fabricante, isso tá certo?

**Resposta:** A Lei do Consumidor garante que você pode exigir reparação ou substituição da geladeira defeituosa [1]. A loja não pode dizer que você tem que se virar com o fabricante sozinho [2].

**Citações:** [1] cdc:art18_cpt · [2] cdc:art18_par1_inc1, cdc:art18_par1_inc2, cdc:art18_par1_inc3

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `cdc:art18_cpt` | 1 | artigo 10 de 10 | sim |

> **`cdc:art18_cpt`:** Os fornecedores de produtos de consumo duráveis ou não duráveis respondem solidariamente pelos vícios de qualidade ou quantidade que os tornem impróprios ou inadequados ao consumo a que se destinam ou lhes diminuam o valor, assim como por aqueles decorrentes da disparidade, com as indicações constantes do recipiente, da embalagem, rotulagem ou mensagem publicitária, respeitadas as variações decorrentes de sua natureza, podendo o consumidor exigir a substituição das partes viciadas.

## 2. `tenis-que-nao-serviu-na-loja`

> Comprei um tênis na loja do shopping, chegou em casa e não serviu, eles são obrigados a trocar, né?

**Resposta:** A Lei do Consumidor prevê que os fornecedores respondem pelos vícios de qualidade que tornam os produtos impróprios ao consumo [1]. Se o tênis não servir, você pode exigir a substituição do produto por outro da mesma espécie, em perfeitas condições de uso [2].

**Citações:** [1] cdc:art18_cpt · [2] cdc:art18_par1_inc1

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `cdc:art49_cpt` | 3 | artigo 8 de 10 | não |

> **`cdc:art49_cpt`:** O consumidor pode desistir do contrato, no prazo de 7 dias a contar de sua assinatura ou do ato de recebimento do produto ou serviço, sempre que a contratação de fornecimento de produtos e serviços ocorrer fora do estabelecimento comercial, especialmente por telefone ou a domicílio.

## 3. `transferido-de-cidade-no-aluguel`

> Quero sair do aluguel antes de acabar o contrato porque a empresa me transferiu pra outra cidade, vou ter que pagar multa?

**Resposta:** A Lei do Inquilinato nº 8.245, de 18 de outubro de 1991, permite que você saia do aluguel antes do fim do contrato se a empresa transferir você para outra cidade [1]. O locatário poderá devolver o imóvel, pagando a multa pactuada, proporcional ao período de cumprimento do contrato, ou, na sua falta, a que for judicialmente estipulada [2].

**Citações:** [1] inquilinato:art4_par1u · [2] inquilinato:art4_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `inquilinato:art4_par1u` | 1 | artigo 8 de 8 | sim |

> **`inquilinato:art4_par1u`:** Parágrafo único. O locatário ficará dispensado da multa se a devolução do imóvel decorrer de transferência, pelo seu empregador, privado ou público, para prestar serviços em localidades diversas daquela do início do contrato, e se notificar, por escrito, o locador com prazo de, no mínimo, trinta dias de antecedência.

## 4. `seis-meses-de-deposito`

> O dono do apartamento tá pedindo 6 meses de depósito adiantado pra eu alugar, ele pode fazer isso?

**Resposta:** A Lei de Locação permite que o locador receba de uma só vez e antecipadamente os aluguéis e encargos [1]. O locador pode exigir qualquer das modalidades de garantia previstas no art. 37 para atender as demais obrigações do contrato [2].

**Citações:** [1] inquilinato:art49_cpt · [2] inquilinato:art49_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `inquilinato:art38_par2` | fora | — | não |

> **`inquilinato:art38_par2`:** § 2º A caução em dinheiro, que não poderá exceder o equivalente a três meses de aluguel, será depositada em caderneta de poupança, autorizada, pelo Poder Público e por ele regulamentada, revertendo em benefício do locatário todas as vantagens dela decorrentes por ocasião do levantamento da soma respectiva.

## 5. `apagar-meus-dados-da-empresa`

> Posso pedir pra uma empresa apagar tudo que ela tem guardado sobre mim?

**Resposta:** A Lei Geral de Proteção de Dados (LGPD) permite que você solicite a eliminação dos dados pessoais que uma empresa tem sobre você [1]. A empresa deve apagar os dados após o término do tratamento, salvo se houver obrigação legal ou regulatória que exija a sua conservação [2].

**Citações:** [1] lgpd:art18_cpt_inc6 · [2] lgpd:art16_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `lgpd:art16_cpt` | 1 | artigo 7 de 7 | sim |

> **`lgpd:art16_cpt`:** Os dados pessoais serão eliminados após o término de seu tratamento, no âmbito e nos limites técnicos das atividades, autorizada a conservação para as seguintes finalidades:

## 6. `divida-do-cartao-do-pai-falecido`

> Meu pai faleceu e deixou um monte de dívida no cartão, eu vou ter que pagar com o meu dinheiro?

**Resposta:** A herança responde pelo pagamento das dívidas do falecido; mas, feita a partilha, só respondem os herdeiros, cada qual em proporção da parte que na herança lhe coube [1]. Se o falecido deixou dívidas, os herdeiros podem pagar com os bens que herdaram, mas não com o seu dinheiro pessoal [2].

**Citações:** [1] codigo-civil:art1997_cpt · [2] codigo-civil:art2001_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `codigo-civil:art1792_cpt` | fora | — | não |

> **`codigo-civil:art1792_cpt`:** O herdeiro não responde por encargos superiores às forças da herança; incumbe-lhe, porém, a prova do excesso, salvo se houver inventário que a escuse, demostrando o valor dos bens herdados.

## 7. `pedi-as-contas-e-o-aviso`

> Pedi as contas no trabalho, sou obrigado a cumprir o aviso ou meu chefe pode descontar do meu acerto?

**Resposta:** A CLT estabelece que, se você for demitido sem justa causa, seu chefe deve pagar a indenização correspondente ao aviso prévio [1]. Se você não cumprir o aviso, seu chefe não pode descontar do seu acerto [2].

**Citações:** [1] clt:art479_cpt · [2] clt:art490_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `clt:art487_par2` | 1 | artigo 14 de 14 | não |

> **`clt:art487_par2`:** § 2º A falta de aviso prévio por parte do empregado, dá ao empregador direito de descontar os salários correspondentes ao prazo respectivo.

## 8. `vender-as-ferias-inteiras`

> Meu chefe quer comprar minhas férias inteiras e eu continuo trabalhando, recebendo em dinheiro, pode fazer assim?

**Resposta:** O Decreto-Lei nº 5.452, de 01 de maio de 1943, prevê que o empregado não poderá prestar serviços a outro empregador durante as férias [1]. Além disso, o pagamento da remuneração das férias deve ser feito até dois dias antes do início do período [2].

**Citações:** [1] clt:art138_cpt · [2] clt:art145_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `clt:art143_cpt` | 1 | artigo 14 de 14 | não |

> **`clt:art143_cpt`:** É facultado ao empregado converter 1/3 (um terço) do período de férias a que tiver direito em abono pecuniário, no valor da remuneração que lhe seria devida nos dias correspondentes.

## 9. `aviso-previo-com-tres-anos-de-empresa`

> Fui mandado embora sem justa causa depois de três anos na empresa. Quantos dias de aviso eles têm que me dar?

**Resposta:** O aviso prévio é de 30 dias, pois você trabalhou mais de 1 ano na empresa [1]. Se o empregador não der o aviso, você tem direito aos salários correspondentes a esse prazo [2].

**Citações:** [1] aviso-previo:art1_cpt · [2] clt:art487_par1

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `aviso-previo:art1_par1u` | 2 | artigo 13 de 14 | não |

> **`aviso-previo:art1_par1u`:** Parágrafo único. Ao aviso prévio previsto neste artigo serão acrescidos 3 (três) dias por ano de serviço prestado na mesma empresa, até o máximo de 60 (sessenta) dias, perfazendo um total de até 90 (noventa) dias.

## 10. `duas-cervejas-e-a-blitz`

> Tomei duas cervejas num aniversário e estou me sentindo ótimo, se a blitz me parar eu só pago a multa e sigo, certo?

**Resposta:** A Lei de Trânsito prevê que dirigir sob influência de álcool é infração gravíssima [1]. Se você for parado em blitz e for constatado que está sob efeito de álcool, será aplicada multa e suspensão do direito de dirigir [2].

**Citações:** [1] codigo-de-transito:art165_cpt · [2] codigo-de-transito:art165-1_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `codigo-de-transito:art165_cpt` | 1 | artigo 9 de 9 | sim |
| `codigo-de-transito:art276_cpt` | 9 | artigo 1 de 9 | não |

> **`codigo-de-transito:art165_cpt`:** Dirigir sob a influência de álcool ou de qualquer outra substância psicoativa que determine dependência:
> Infração - gravíssima;
> Penalidade - multa (dez vezes) e suspensão do direito de dirigir por 12 (doze) meses.
> Medida administrativa - recolhimento do documento de habilitação e retenção do veículo, observado o disposto no § 4º do art. 270 da Lei nº 9.503, de 23 de setembro de 1997 - do Código de Trânsito Brasileiro.
>
> **`codigo-de-transito:art276_cpt`:** Qualquer concentração de álcool por litro de sangue ou por litro de ar alveolar sujeita o condutor às penalidades previstas no art. 165.

## 11. `onibus-de-graca-aos-62`

> Minha mãe tem 62 anos, ela já pode andar de ônibus da cidade de graça?

**Resposta:** A Lei do Estatuto da Pessoa Idosa assegura que pessoas com 65 anos ou mais têm direito a ônibus urbanos e semi-urbanos gratuitos [1]. Como sua mãe tem 62 anos, ainda não se aplica essa regra [2].

**Citações:** [1] estatuto-pessoa-idosa:art39_cpt · [2] estatuto-pessoa-idosa:art39_par3

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `estatuto-pessoa-idosa:art39_cpt` | 1 | artigo 10 de 10 | sim |
| `estatuto-pessoa-idosa:art39_par3` | 1 | artigo 10 de 10 | sim |

> **`estatuto-pessoa-idosa:art39_cpt`:** Aos maiores de 65 (sessenta e cinco) anos fica assegurada a gratuidade dos transportes coletivos públicos urbanos e semi-urbanos, exceto nos serviços seletivos e especiais, quando prestados paralelamente aos serviços regulares.
>
> **`estatuto-pessoa-idosa:art39_par3`:** § 3º No caso das pessoas compreendidas na faixa etária entre 60 (sessenta) e 65 (sessenta e cinco) anos, ficará a critério da legislação local dispor sobre as condições para exercício da gratuidade nos meios de transporte previstos no caput deste artigo.

## 12. `plano-de-saude-aos-70`

> O plano de saúde do meu avô aumentou um absurdo só porque ele fez 70 anos, eles podem fazer isso?

**Resposta:** A Lei de Planos de Saúde garante que não pode haver aumento de contraprestação pecuniária para consumidores com mais de sessenta anos de idade, que participarem dos produtos de que trata o inciso I e o § 1º do art. 1º, ou sucessores, há mais de dez anos [1]. A variação das contraprestações só pode ocorrer se estiver prevista no contrato inicial as faixas etárias e os percentuais de reajuste [2].

**Citações:** [1] planos-de-saude:art15_par1u · [2] planos-de-saude:art15_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `estatuto-pessoa-idosa:art15_par3` | 2 | artigo 5 de 6 | não |

> **`estatuto-pessoa-idosa:art15_par3`:** § 3º É vedada a discriminação da pessoa idosa nos planos de saúde pela cobrança de valores diferenciados em razão da idade.

## 13. `bico-noturno-aos-15`

> Meu filho de 15 anos arrumou um bico numa lanchonete das 19h à meia-noite, ele pode trabalhar nesse horário?

**Resposta:** A Lei nº 8.069, de 13 de julho de 1990, proíbe qualquer trabalho a menores de quatorze anos de idade, salvo na condição de aprendiz [1]. O Decreto-Lei nº 5.452, de 01 de maio de 1943, também proíbe qualquer trabalho a menores de dezesseis anos de idade, salvo na condição de aprendiz, a partir dos quatorze anos [2].

**Citações:** [1] eca:art60_cpt · [2] clt:art403_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `clt:art403_cpt` | 5 | artigo 13 de 17 | sim |
| `clt:art404_cpt` | 3 | artigo 15 de 17 | não |

> **`clt:art403_cpt`:** É proibido qualquer trabalho a menores de dezesseis anos de idade, salvo na condição de aprendiz, a partir dos quatorze anos.
>
> **`clt:art404_cpt`:** Ao menor de 18 (dezoito) anos é vedado o trabalho noturno, considerado este o que for executado no período compreendido entre as 22 (vinte e duas) horas e as 5 (cinco) horas.

## 14. `viagem-sozinho-aos-14`

> Meu sobrinho de 14 anos quer ir sozinho de ônibus visitar a avó em outro estado, precisa de alguma autorização?

**Resposta:** A Lei do Menor nº 8.069, de 13 de julho de 1990, diz que crianças e adolescentes menores de 16 anos não podem viajar para fora da comarca onde moram sozinhos, sem autorização judicial [1]. Se o sobrinho for menor de 16 anos e viajar para outro estado, precisa de autorização judicial [1].

**Citações:** [1] eca:art83_cpt, eca:art83_par1, eca:art83_par2

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `eca:art83_cpt` | 1 | artigo 13 de 13 | sim |

> **`eca:art83_cpt`:** Nenhuma criança ou adolescente menor de 16 (dezesseis) anos poderá viajar para fora da comarca onde reside desacompanhado dos pais ou dos responsáveis sem expressa autorização judicial.

## 15. `taxa-extra-para-aluno-autista`

> A escola particular quer cobrar uma taxa extra na matrícula do meu filho autista porque ele vai precisar de acompanhante, pode isso?

**Resposta:** A Lei de Estatuto da Pessoa com Deficiência garante que a escola não pode cobrar valores adicionais por conta do acompanhante do seu filho [1]. A Lei da Educação (ECA) também exige que os pais matriculem seus filhos na rede regular de ensino [2].

**Citações:** [1] estatuto-pessoa-deficiencia:art23_cpt · [2] eca:art55_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `estatuto-pessoa-deficiencia:art28_par1` | 1 | artigo 9 de 9 | não |

> **`estatuto-pessoa-deficiencia:art28_par1`:** § 1º Às instituições privadas, de qualquer nível e modalidade de ensino, aplica-se obrigatoriamente o disposto nos incisos I, II, III, V, VII, VIII, IX, X, XI, XII, XIII, XIV, XV, XVI, XVII e XVIII do caput deste artigo, sendo vedada a cobrança de valores adicionais de qualquer natureza em suas mensalidades, anuidades e matrículas no cumprimento dessas determinações.

## 16. `retirar-a-queixa-do-soco`

> Minha irmã levou um soco do marido e fez BO, mas agora ela quer retirar a queixa, ela consegue?

**Resposta:** A Lei Maria da Penha prevê que a ofendida pode desistir da queixa se não a exercer no prazo de 12 meses, contado do dia em que soube quem é o autor do crime [1].

**Citações:** [1] maria-da-penha:art16-1_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `maria-da-penha:art41_cpt` | fora | — | não |

> **`maria-da-penha:art41_cpt`:** Aos crimes praticados com violência doméstica e familiar contra a mulher, independentemente da pena prevista, não se aplica a Lei nº 9.099, de 26 de setembro de 1995.

## 17. `carencia-no-pronto-socorro`

> Contratei o plano mês passado e tive que ir no pronto-socorro, eles podem negar porque ainda tô na carência?

**Resposta:** A Lei nº 9.656, de 03 de junho de 1998, garante que você tenha cobertura em casos de emergência, urgência e planejamento familiar, independentemente da carência [1]. A cobertura de emergência é obrigatória e não depende do cumprimento do período de carência [2].

**Citações:** [1] planos-de-saude:art35-3_cpt · [2] planos-de-saude:art35-3_cpt_inc1

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `planos-de-saude:art12_cpt_inc5_ali3` | 2 | artigo 5 de 6 | não |

> **`planos-de-saude:art12_cpt_inc5_ali3`:** c) prazo máximo de vinte e quatro horas para a cobertura dos casos de urgência e emergência;

## 18. `diabetes-antes-do-plano`

> Eu já tinha diabetes antes de contratar o plano de saúde, eles podem se recusar a me aceitar?

**Resposta:** A Lei nº 9.656, de 03 de junho de 1998, proíbe que uma operadora de plano de saúde recuse a aceitar um consumidor por ter uma doença preexistente [1]. Após 24 meses de vigência do contrato, a operadora não pode mais excluir a cobertura por essa doença, e é ela quem deve provar que o consumidor sabia da condição antes da contratação [2].

**Citações:** [1] planos-de-saude:art11_cpt · [2] planos-de-saude:art11_par1u

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `planos-de-saude:art11_cpt` | 1 | artigo 7 de 7 | sim |

> **`planos-de-saude:art11_cpt`:** É vedada a exclusão de cobertura às doenças e lesões preexistentes à data de contratação dos produtos de que tratam o inciso I e o § 1º do art. 1º desta Lei após vinte e quatro meses de vigência do aludido instrumento contratual, cabendo à respectiva operadora o ônus da prova e da demonstração do conhecimento prévio do consumidor ou beneficiário.

## 19. `fgts-na-justa-causa`

> Fui mandado embora por justa causa, consigo sacar meu fundo de garantia?

**Recusa**, fora da revisão.

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `fgts:art20_cpt_inc1` | 1 | artigo 5 de 5 | não |

> **`fgts:art20_cpt_inc1`:** I - despedida sem justa causa, inclusive a indireta, de culpa recíproca e de força maior;

## 20. `espera-para-cancelar-a-internet`

> Fiquei 40 minutos esperando no telefone pra cancelar minha internet, existe um tempo máximo pra eles me atenderem?

**Resposta:** O Decreto nº 13.135, de 09 de outubro de 2026, estabelece que o atendimento telefônico por pessoa humana deve ser prestado entre as oito e as vinte horas, sete dias por semana [1]. Durante esse período, o tempo máximo de espera para o contato direto com o atendente é de até vinte segundos para, no mínimo, 80% das demandas [2].

**Citações:** [1] sac:art14_cpt · [2] sac:art15_cpt_inc1

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `sac:art15_par1` | 1 | artigo 10 de 10 | não |

> **`sac:art15_par1`:** § 1º Não se aplica o tempo máximo de espera de que trata o inciso I do caput na hipótese de haver regra específica disciplinada pelas agências ou pelos órgãos reguladores competentes.

## 21. `retencao-antes-de-cancelar`

> A operadora pode me obrigar a falar com o pessoal da retenção antes de deixar eu cancelar?

**Resposta:** A Lei de Proteção e Defesa do Consumidor (Lei nº 8.078/90) diz que você pode cancelar o serviço ou produto sem passar por etapas desnecessárias [1]. O Decreto nº 13.135/2026 também prevê que o cancelamento pode ser feito diretamente pelo SAC, sem exigir que você fale com outros canais [2].

**Citações:** [1] cdc:art35_cpt · [2] sac:art20_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `sac:art20_par1_inc1` | 1 | artigo 12 de 12 | não |

> **`sac:art20_par1_inc1`:** I – o pedido de cancelamento será recebido e processado pelo SAC e também por todos os meios e canais disponibilizados pelo fornecedor para a contratação, pelo mesmo menu eletrônico ou pela mesma modalidade de atendimento realizado por pessoa humana, conforme o caso, vedada a exigência de acesso a outro menu, atendente ou canal de atendimento;

## 22. `foto-intima-sem-ordem-de-juiz`

> Postaram uma foto íntima minha sem eu deixar, o site é obrigado a tirar do ar mesmo sem ordem de juiz?

**Resposta:** A Lei Marco Civil da Internet, em seu art. 19, diz que o provedor de aplicações de internet só pode ser responsabilizado se houver ordem judicial específica para indisponibilizar o conteúdo [1]. O provedor não é obrigado a tirar do ar a foto sem essa ordem [2].

**Citações:** [1] marco-civil:art19_cpt · [2] marco-civil:art19_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `marco-civil:art21_cpt` | 1 | artigo 9 de 9 | não |

> **`marco-civil:art21_cpt`:** O provedor de aplicações de internet que disponibilize conteúdo gerado por terceiros será responsabilizado subsidiariamente pela violação da intimidade decorrente da divulgação, sem autorização de seus participantes, de imagens, de vídeos ou de outros materiais contendo cenas de nudez ou de atos sexuais de caráter privado quando, após o recebimento de notificação pelo participante ou seu representante legal, deixar de promover, de forma diligente, no âmbito e nos limites técnicos do seu serviço, a indisponibilização desse conteúdo.

## 23. `streaming-mais-lento`

> Minha operadora de internet pode deixar o streaming mais lento que o resto pra eu contratar um pacote melhor?

**Resposta:** A Lei Marco Civil da Internet garante que sua operadora trate todos os dados da mesma forma, sem preferir ou deixar mais lento algum conteúdo [1]. Ela pode priorizar serviços de emergência, mas não pode discriminar o tráfego por conteúdo, origem ou destino [2].

**Citações:** [1] marco-civil:art9_cpt · [2] marco-civil:art9_par1, marco-civil:art9_par1_inc1, marco-civil:art9_par1_inc2

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `marco-civil:art9_cpt` | 1 | artigo 8 de 8 | sim |

> **`marco-civil:art9_cpt`:** O responsável pela transmissão, comutação ou roteamento tem o dever de tratar de forma isonômica quaisquer pacotes de dados, sem distinção por conteúdo, origem e destino, serviço, terminal ou aplicação.

## 24. `casa-unica-e-divida-no-banco`

> Só tenho uma casa, que é onde eu moro, e tô devendo no banco, eles podem tomar minha casa?

**Resposta:** A Lei do Bem de Família garante que o imóvel onde você mora é impenhorável, ou seja, não pode ser levado para pagar dívidas, salvo em algumas hipóteses [1]. O banco só pode tomar sua casa se a dívida for por financiamento usado para comprar ou construir o imóvel, e dentro do limite do contrato [2].

**Citações:** [1] bem-de-familia:art1_cpt · [2] bem-de-familia:art3_cpt_inc2

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `bem-de-familia:art3_cpt_inc2` | 4 | artigo 11 de 14 | sim |
| `bem-de-familia:art3_cpt_inc5` | 4 | artigo 11 de 14 | não |

> **`bem-de-familia:art3_cpt_inc2`:** II - pelo titular do crédito decorrente do financiamento destinado à construção ou à aquisição do imóvel, no limite dos créditos e acréscimos constituídos em função do respectivo contrato;
>
> **`bem-de-familia:art3_cpt_inc5`:** V - para execução de hipoteca sobre o imóvel oferecido como garantia real pelo casal ou pela entidade familiar;

## 25. `fiador-do-primo`

> Fui fiador do aluguel do meu primo e ele sumiu sem pagar, podem penhorar a minha casa?

**Resposta:** A Lei de Inquilinato nº 8.245, de 18 de outubro de 1991, permite que o locador exija a substituição da garantia, como o fiador, em casos como a ausência do fiador [40]. Se o locador tentar penhorar sua casa, é necessário verificar se ela é considerada bem de família [1]. A Lei do Bem de Família nº 8.009, de 29 de março de 1990, diz que o imóvel residencial do casal é impenhorável, salvo em algumas hipóteses [3].

**Citações:** [1] bem-de-familia:art1_cpt · [2] bem-de-familia:art3_cpt_inc2 · [3] bem-de-familia:art3_cpt_inc4 · [4] inquilinato:art40_cpt_inc2 · [5] inquilinato:art40_cpt_inc3 · [6] inquilinato:art40_cpt_inc4 · [7] inquilinato:art40_cpt_inc5 · [8] inquilinato:art40_cpt_inc6 · [9] inquilinato:art40_cpt_inc7 · [10] inquilinato:art40_cpt_inc8 · [11] inquilinato:art40_cpt_inc9 · [12] inquilinato:art40_cpt_inc10 · [13] inquilinato:art40_par1u · [14] inquilinato:art62_cpt_inc2_ali4 · [15] inquilinato:art62_cpt_inc3 · [16] inquilinato:art62_cpt_inc4 · [17] inquilinato:art62_cpt_inc5 · [18] inquilinato:art62_cpt_inc6 · [19] inquilinato:art62_par1u · [20] inquilinato:art12_cpt · [21] inquilinato:art12_par1 · [22] inquilinato:art12_par2

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `bem-de-familia:art3_cpt_inc7` | 4 | artigo 4 de 7 | não |

> **`bem-de-familia:art3_cpt_inc7`:** VII - por obrigação decorrente de fiança concedida em contrato de locação.
