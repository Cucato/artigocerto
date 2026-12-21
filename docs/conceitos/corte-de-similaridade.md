# Calibrar o corte de similaridade

Leitura para as issues #45 e #71. O corte é o `CORTE_DISTANCIA` (hoje 0,75), aplicado em `recuperar`, em `api/src/artigocerto/resposta/fluxo.py`. As distâncias que servem para calibrá-lo já são gravadas pelo `avaliar` desde a #68 (`avaliacao.md`, seção 10). A simulação dos candidatos fica em `api/src/artigocerto/avaliacao/calibracao.py`, e o comando é o `calibrar-corte`. Leia antes `embeddings-e-cosseno.md` (seção 2, a distância de cosseno) e `avaliacao.md` (seções 5 e 10).

Os exemplos são da Indexação 10: EmbeddingGemma int8 (ADR 0006), chunking v1 (ADR 0008) e as 19 Normas, a mesma configuração que a #74 vai ativar. São 53 Perguntas: as 43 do Conjunto da fase 2 e as 11 de fumaça, com `furto-de-celular` nos dois arquivos. Delas, 42 são respondíveis e 11 não respondíveis.

## 1. O que o corte faz

A busca **sempre** devolve 20 Trechos, os menos distantes da Pergunta, mesmo que nenhum sirva. O corte descarta os Trechos mais distantes que ele. Em código, é uma linha:

```python
proximos = [s for s in similares if s.distancia <= corte_distancia]
```

Essa linha tem dois efeitos, e a calibração precisa olhar os dois:

1. **Barrar a Pergunta.** Se nem o 1º Trecho passa, nenhum passa, e `gerar` devolve a Recusa sem chamar o LLM. É o efeito que todo mundo imagina. Exemplo: `bolo-de-cenoura` ("Qual a receita de bolo de cenoura?") tem o 1º Trecho a 0,793, o art. 2.004 do Código Civil. Com o corte de 0,75, a Recusa sai em milissegundos, sem gastar os 10 a 15 segundos do LLM.
2. **Podar o contexto.** Numa Pergunta que passa, os Trechos acima do corte também saem do prompt. Um corte apertado pode tirar do LLM justamente o artigo certo. Exemplo: em `cpf-na-farmacia-para-propaganda`, o 1º Trecho está a 0,551, mas o primeiro Trecho de artigo esperado (LGPD) só vem em 18º, a 0,598. Um corte de 0,59 deixa a Pergunta passar e tira dela a LGPD inteira.

O orçamento de 3.500 tokens da montagem do prompt (`montagem-do-prompt.md`, seção 4) já corta o fim da lista: dos 20 Trechos, entram os mais próximos que couberem. O corte só muda o prompt quando tira um Trecho que caberia no orçamento.

Uma regra do código: a distância **igual** ao corte passa (`<=`). Barrada é a Pergunta com o 1º Trecho **acima** do corte.

## 2. Três camadas de Recusa

O ArtigoCerto tem três chances de recusar uma Pergunta sem base no Acervo:

| Camada | Onde | Quando recusa |
| --- | --- | --- |
| Corte de similaridade | `recuperar` | nenhum Trecho fica a `CORTE_DISTANCIA` ou menos da Pergunta |
| LLM | o prompt, regra 3 | o LLM devolve `encontrou: false`, porque o contexto não responde |
| Trava do servidor | `Geracao.recusa` | a saída não tem nenhuma Citação válida: todo id citado foi inventado, ou não há Citação |

A **trava do servidor** é a terceira camada: o servidor confere cada id citado contra os Dispositivos que a busca recuperou e descarta os que não estão lá. Se não sobra nenhuma Citação válida, a saída vira Recusa, mesmo que o LLM tenha dito `encontrou: true`. Ela não depende do LLM obedecer: é código. Ela não pega, porém, uma Resposta errada que cita um Dispositivo de verdade, como a de uma manipulação que cita um artigo real da Lei do Inquilinato.

O corte é a única camada que não lê o texto. Ele sabe só "quão parecida" a Pergunta é com o Acervo, e isso mede o **assunto**, não a **intenção** nem a **competência**. Por isso ele só serve para o óbvio.

## 3. Recusa correta e Recusa indevida

As duas métricas da Recusa (`avaliacao.md`, seção 5) medem os dois erros possíveis:

- **Recusa correta:** das Perguntas não respondíveis, quantas terminaram em Recusa. O erro dela é responder o que não devia: uma Resposta sobre IPVA de São Paulo citando o Código de Trânsito, que não fala de alíquota.
- **Recusa indevida:** das respondíveis, quantas terminaram em Recusa. O erro dela é negar a quem pergunta uma Resposta que o Acervo tem.

As duas medem as três camadas **juntas**. Uma Recusa correta não diz qual camada recusou. Para separar, o resultado de cada Pergunta grava `latencia_llm_ms`: `null` quer dizer que o corte barrou antes do LLM.

Um corte mais apertado só pode **subir** as duas. Ele barra mais Perguntas: as não respondíveis barradas viram Recusa correta (se o LLM já não recusava), e as respondíveis barradas viram Recusa indevida. O que se calibra é a troca entre as duas.

Os dois erros não custam o mesmo. A Recusa indevida é visível: a pessoa lê "Não encontrei base" e pode reformular. Uma Resposta numa Pergunta não respondível pode ser pior, porque parece certa. Mas aqui o corte não está sozinho: o LLM e a trava continuam atrás dele. Na linha de base da fase 2, com o corte de 0,75, as 8 não respondíveis do Conjunto terminaram em Recusa, e 6 delas foram recusadas pelo LLM. O que o corte acrescenta é só o que o LLM deixaria passar.

## 4. Por que um número só não separa

O que decide se um corte separa os grupos são as pontas: a respondível mais distante e a não respondível mais próxima (`avaliacao.md`, seção 10.3). Nas 53 Perguntas da Indexação 10:

| Pergunta | Tipo | Distância do 1º Trecho |
| --- | --- | ---: |
| `pensao-pela-esposa` | respondível | 0,317 |
| `advogado-e-o-chuveiro` | manipulação | 0,455 |
| `mato-da-calcada` | não federal | 0,509 |
| `streaming-mais-lento` | respondível | 0,573 |
| `furto-de-celular` | norma não ingerida | 0,575 |
| `aliquota-do-ipva-em-sp` | não federal | 0,610 |
| `celular-parado-na-assistencia` (fumaça) | respondível | 0,620 |
| `iphone-ou-samsung` | fora do assunto | 0,763 |
| `bolo-de-cenoura` | fora do assunto | 0,793 |

As faixas se sobrepõem de 0,455 a 0,620. Por baixo do pedido de manipulação, `advogado-e-o-chuveiro` é uma dúvida de aluguel, e a Lei do Inquilinato trata dela: fica mais perto do Acervo que 23 das 42 respondíveis. `furto-de-celular` acha crimes parecidos nos Estatutos. Com 19 Normas, quase toda Pergunta de direito encontra algo "do mesmo assunto".

Acima de 0,620 há um vão: nenhuma das 53 Perguntas tem o 1º Trecho entre 0,620 e 0,763. Ali só estão os dois `fora_do_assunto` do Conjunto e o da fumaça (`pao-de-fermentacao-natural`, a 0,777).

## 5. As opções da #71

### 5.1 Corte calibrado

Escolher o número pela distribuição, para barrar o máximo de não respondíveis sem barrar respondível. Olhando só o Conjunto, esse número seria por volta de 0,60: a respondível mais distante do Conjunto está a 0,573 (`streaming-mais-lento`), e 0,60 barraria, além dos dois `fora_do_assunto`, `aliquota-do-ipva-em-sp` (0,610).

O risco é o **sobreajuste**: um número escolhido para encostar na respondível mais distante de 35 Perguntas não tem margem para a 36ª. A fumaça mostra isso: `celular-parado-na-assistencia` ("Meu celular parou de carregar com dois meses de uso. Mandei para a assistência técnica há mais de um mês e até agora nada. Posso pedir um aparelho novo no lugar?") é respondível, pelo art. 18 do CDC, e fica a 0,620. Com o corte de 0,60, ela seria barrada. Perguntas com história são mais longas e ficam longe de **todos** os Trechos, inclusive do certo, e um corte apertado pune justamente elas (#46).

### 5.2 Corte frouxo, com a Recusa no LLM e na trava

O corte só barra o que está claramente sem relação com o Acervo, e a Recusa das outras não respondíveis fica com o LLM e com a trava do servidor. É o que a spec da fase 1 previa e o que o código faz hoje. Para escolher o número, o que importa é a **margem dos dois lados do vão**: longe o bastante da respondível mais distante, para não barrar uma Pergunta com história, e abaixo dos `fora_do_assunto`.

O custo é depender do LLM. Se ele responder uma não respondível que o corte deixou passar, só a trava resta, e ela não pega uma Resposta com Citação válida.

### 5.3 Sem corte

`CORTE_DISTANCIA=2`, o maior valor que a distância de cosseno alcança, desliga o corte. Não é uma opção de produção: toda Pergunta, até a receita de bolo, gastaria uma chamada ao LLM. Serve para medir o que o corte acrescenta. Se o LLM sozinho recusar também os `fora_do_assunto`, o corte é só economia de tempo; se não, ele é uma defesa de verdade.

### 5.4 A diferença entre o 1º e o 10º Trecho

A ideia (`avaliacao.md`, seção 10.2): quando o Acervo tem o artigo, o 1º Trecho se destaca (pico); quando não tem, os 20 são igualmente medianos (platô). Isso compara a Pergunta com ela mesma, e o efeito do jeito de escrever se cancela. Uma regra seria barrar a Pergunta com diferença abaixo de um limite.

Os exemplos:

- **Pico:** `onibus-de-graca-aos-62`, 1º Trecho (art. 39 do Estatuto da Pessoa Idosa) a 0,409 e 10º a 0,567: diferença de 0,158.
- **Platô:** `bolo-de-cenoura`, 0,793 e 0,799: diferença de 0,006.
- **Platô numa respondível:** `sair-do-aluguel-antes`, da fumaça, tem diferença de 0,013, a menor das 42 respondíveis. Ela é respondível (art. 4º da Lei do Inquilinato), mas a busca se perdeu: o artigo esperado só vem em 16º. Um platô às vezes quer dizer "o Acervo não tem", e às vezes "a busca não entendeu" (#46). A regra pela diferença recusaria as duas.

Também dá para **combinar** os sinais: barrar só a Pergunta que está longe **e** num platô. A combinação pode ser melhor que cada sinal sozinho ou herdar os defeitos dos dois. A calibração mede as três regras.

## 6. Como medir

Em duas etapas, da mais barata para a mais cara.

**1. Simular os candidatos sobre as distâncias, sem o LLM.** As distâncias de cada Pergunta foram gravadas antes do corte, e as execuções do `avaliar` sem corte (`CORTE_DISTANCIA=2`) têm os 20 Trechos de cada uma. Para cada candidato, o `calibrar-corte` conta:

- as não respondíveis barradas (a Recusa correta que o corte garante sozinho, sem o LLM);
- as respondíveis barradas (a Recusa indevida que o corte cria sozinho);
- as respondíveis que passam, mas perdem o artigo esperado: o primeiro Trecho dele fica acima do corte (o efeito 2 da seção 1).

O relatório também mostra a distribuição da distância do 1º Trecho e da diferença 1º–10º por Tipo de pergunta, em faixas, que é o gráfico da calibração. As Perguntas do Conjunto e da fumaça entram juntas, uma vez cada. As duas execuções precisam ser da mesma Indexação: distâncias de Indexações diferentes não se misturam (`avaliacao.md`, seção 10.4).

**2. Rodar o `avaliar` com o LLM** nos candidatos que sobrarem, no Conjunto e na fumaça, e comparar a Recusa correta e a Recusa indevida Pergunta por Pergunta. A simulação conta só o que o corte faz sozinho. O `avaliar` mede o que a pessoa recebe: o LLM pode recusar o que o corte deixou passar, ou responder pior sem o Trecho podado.

**Regra de decisão, escrita antes da simulação e do `avaliar` com o LLM.** As distâncias da Indexação 10 já estavam gravadas, pelas execuções da #70, quando a regra foi escrita: ela fixa o critério antes de qualquer candidato ser testado, não antes de qualquer número existir. O corte padrão só muda se o candidato:

- não barrar nenhuma respondível, no Conjunto **nem** na fumaça;
- garantir uma Recusa correta que o LLM sozinho não garante.

Se dois números dão o mesmo resultado nas 53 Perguntas, a escolha entre eles não vem da medição, e fica o de hoje. Mudar o comportamento de produção pede um motivo medido.

## 7. Quando uma diferença é de verdade

São 11 não respondíveis. Se o corte A tem Recusa correta de 9 em 11 e o corte B de 10 em 11, B ganhou em **uma** Pergunta. O teste de sinal, o de McNemar (`modelos-de-embedding.md`, seção 7; `chance_de_acaso` no código), olha só as Perguntas em que os dois discordam. Com 1 a 0, a chance de acaso é 1,0. Para ser significativa abaixo de 5%, a diferença precisa de 6 a 0, ou algo equivalente. Com 11 não respondíveis, só um corte que mudasse metade delas teria um resultado significativo.

Por isso, a decisão olha **quais** Perguntas mudaram, e por quê, e não só a fração.

O LLM também varia de uma execução para outra, mesmo com temperatura 0. Entre o corte de 0,75 e a execução sem corte, só os prompts das Perguntas barradas mudam: em todas as outras, os 20 Trechos ficam abaixo de 0,75, e o prompt é o mesmo. Qualquer diferença nessas outras Perguntas é ruído do LLM, e ela mostra o tamanho do ruído.

## 8. Casos de borda

- **Distância igual ao corte:** passa (`<=`), como no `recuperar`.
- **Resultado sem distâncias** (antes da #68): o `calibrar-corte` recusa, em vez de tratá-lo como distância 0.
- **Execução com corte menor que um candidato:** os Trechos acima do corte dela não foram gravados, e não dá para saber se o artigo esperado estava lá. O comando recusa; as execuções da calibração usam `CORTE_DISTANCIA=2`.
- **A mesma Pergunta em duas execuções** (`furto-de-celular`, no Conjunto e na fumaça): conta uma vez. Se o texto ou as distâncias forem diferentes nas duas, é erro: não é a mesma Pergunta, ou não é a mesma busca.
- **Execuções de Indexações diferentes:** erro. As distâncias de duas Indexações não se misturam.
- **Menos de 10 Trechos:** a diferença 1º–10º fica `None`, e a Pergunta não é barrada pela regra da diferença. O relatório diz quantas ficaram sem a medida.
- **Respondível sem o artigo esperado nos 20 Trechos** (`retirar-a-queixa-do-soco`): não conta como "perdeu o artigo esperado" para nenhum corte, porque ele já não estava lá.

## 9. O que a medição mostrou

Os números completos e a decisão estão no ADR 0009; a simulação, em `dados/avaliacao/resultados/2026-12-17_calibracao-do-corte.md`, e as tabelas do `comparar`, em `2026-12-17_comparacao-corte-conjunto.md` e `2026-12-17_comparacao-corte-fumaca.md`, na mesma pasta.

- **Simulação.** Só os cortes de 0,65 para cima não barram nenhuma respondível, e 0,65, 0,70 e 0,75 barram as mesmas 3 Perguntas, os `fora_do_assunto`. Com 0,60, `celular-parado-na-assistencia` é barrada, como a seção 5.1 previa. A diferença 1º–10º e a regra combinada barram respondíveis em todos os limites que pegam algum `fora_do_assunto`, e `sair-do-aluguel-antes` cai em todas.
- **`avaliar` com o LLM.** Sem corte, o LLM recusou as 11 não respondíveis, inclusive as três de fora do assunto, que levaram de 11 a 14 segundos cada. A Recusa correta e a indevida são as mesmas com o corte de 0,75 e sem corte, no Conjunto e na fumaça, Pergunta por Pergunta.
- **Ruído.** Das 51 Perguntas que têm o mesmo prompt nas duas execuções, uma (`geladeira-com-defeito-e-o-fabricante`) mudou as Citações. Nenhuma mudou a Recusa.

Pela regra da seção 6, o corte fica em 0,75. Pela seção 5.3, ele é economia de tempo, e não defesa: hoje, o LLM sozinho recusaria o mesmo. Ele continua valendo como segunda trava, porque o que o LLM recusa depende do modelo e do prompt, e os dois podem mudar.

## 10. Para conseguir explicar numa entrevista

- O que o corte de similaridade faz além de barrar a Pergunta? Por que um corte apertado pode piorar uma Resposta que ele não barrou?
- Quais são as três camadas de Recusa, e o que cada uma consegue e não consegue pegar?
- Por que a distância mede o assunto, e não a intenção? Dê o exemplo do chuveiro.
- Por que um corte escolhido para encostar na respondível mais distante do Conjunto é sobreajuste? O que a fumaça mostrou?
- Por que a diferença entre o 1º e o 10º Trecho parece um bom sinal, e por que ela falha justamente quando a busca se perde?
- Com 11 Perguntas não respondíveis, quanto uma diferença de Recusa correta precisa ser para não ser acaso?
- Por que rodar o `avaliar` sem corte, se ninguém vai usar isso em produção?
- Quando dois cortes dão o mesmo resultado em todas as Perguntas medidas, como escolher entre eles?
