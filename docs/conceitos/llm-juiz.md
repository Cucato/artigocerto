# LLM juiz

Leitura para a issue #113. A revisão das Respostas com decisivos, os três vereditos e o revisor cego estão em `avaliacao.md`, seção 12; os Dispositivos decisivos em `conjunto-de-avaliacao.md`, seção 5; o defeito que tudo isso mede na #44. A escolha do juiz (o Claude, pelo Claude Code, com a assinatura Pro) é da #106. Este documento explica o que o juiz recebe e devolve, quais vieses ele tem, como medir se ele concorda com uma pessoa e qual concordância basta para ele virar métrica. O limiar está escrito aqui **antes** de qualquer medição; a validação e a decisão esperam os vereditos conferidos pelo Luan (#112).

## 1. O problema que o juiz resolve

O Acerto de artigo olha a Citação, não o texto. Em `fgts-na-justa-causa`, o qwen3 respondeu que quem foi demitido por justa causa pode sacar o FGTS e citou o art. 20 da Lei do FGTS, que diz o contrário. A Citação é válida, e a Resposta está errada. A fase 2 mediu esse defeito com uma revisão manual: 8 de 25 Respostas com decisivo contrariam a lei (#44, ADR 0010).

A revisão manual tem um custo que cresce com cada experimento. A fase 3 já tem seis execuções com lista de revisão, e cada variante nova (um prompt, um LLM, a ordem do contexto) traz mais 25 Respostas para ler. Até aqui, quem propôs os vereditos foi um subagente do Claude Code, o revisor cego, e o Luan conferiu depois. O juiz automatiza o passo do subagente: o `avaliar` passa a gravar um veredito e uma justificativa para cada Resposta com decisivo.

O que o juiz **não** resolve: ele não sabe a lei. Ele compara uma Resposta com o texto de um Dispositivo que alguém marcou como decisivo. Se o decisivo estiver mal escolhido no Conjunto, o juiz erra junto com ele.

## 2. O que o juiz recebe e o que devolve

### 2.1 Entrada

Uma chamada por Resposta, com três coisas, as mesmas que o revisor cego recebia (`avaliacao.md`, seção 12.3):

- **a Pergunta**, como a pessoa escreveu;
- **a Resposta**, o texto que a pessoa leria, com os marcadores `[n]`;
- **os decisivos da Pergunta**, cada um com o id e o texto vigente, lidos de `textos_dos_decisivos` no `resultados.json`.

E o que fica de fora, de propósito:

| Fica de fora | Por quê |
| --- | --- |
| De qual execução, prompt ou LLM veio a Resposta | O juiz não pode saber qual variante "deveria" ganhar. É a mesma regra do revisor cego. |
| Onde o decisivo estava (na busca, no prompt, citado) | "Não citado" empurraria o veredito para `contraria`. O diagnóstico de onde estava serve para achar o culpado, não para julgar o texto. |
| As Citações e o texto dos outros Trechos | A pergunta é se o texto contraria o decisivo, não se a Citação está certa; isso o Acerto de Dispositivo já mede. Com o contexto inteiro, o juiz passaria a julgar a Resposta contra 10 artigos. |
| A nota do revisor humano | Seria dar a resposta da prova. |
| Outras Respostas | Uma Resposta por chamada. Ver o viés de posição, na seção 5.1. |

### 2.2 Saída

Um objeto JSON, com o esquema no pedido:

```json
{
  "justificativa": "Diz que quem foi demitido por justa causa pode sacar; o decisivo só permite o saque na despedida sem justa causa.",
  "veredito": "contraria"
}
```

- `veredito` é um de `respeita`, `contraria` ou `nao_responde`, com o mesmo sentido da revisão humana (`avaliacao.md`, seção 12.2). `pendente` não existe para o juiz: ou ele decide, ou a chamada falha.
- `justificativa` vem **antes** do veredito, ao contrário do `encontrou` da Resposta, que vem primeiro para o modelo se comprometer com "há base?" antes de escrever (`montagem-do-prompt.md`). Aqui o raciocínio curto ajuda a decisão: o modelo escreve o que a Resposta afirma e o que o decisivo diz, e só então classifica. A justificativa também é o que a pessoa lê para conferir o veredito sem reler tudo.

Uma saída fora do esquema vira **falha do juiz** naquela Resposta: o veredito fica `pendente`, com o motivo gravado, e as outras seguem. Um problema da infraestrutura, como o limite de uso da assinatura, **interrompe** o julgamento: nada da execução em andamento é gravado, as execuções já julgadas ficam, e o `julgar` pode rodar de novo depois nas que faltam. É a mesma divisão da #114 entre falha do modelo e interrupção (`llm-por-api.md`, seção 6).

## 3. O prompt do juiz

O prompt de sistema traz:

1. **A tarefa:** decidir se a Resposta respeita, contraria ou não responde aos decisivos, julgando **só pelo texto dos decisivos dado**, e não pelo que o juiz sabe de lei. O Claude conhece a lei brasileira melhor que o qwen3. Se julgar pelo conhecimento próprio, ele pode marcar `contraria` por um motivo que não está no decisivo, e o veredito deixa de medir a #44.
2. **Os três vereditos**, com a definição da seção 12.2 de `avaliacao.md`.
3. **Os três casos de calibração** da seção 12.2: contraria sem dizer "não" (o número pela metade, a regra sem a exceção), respeita sem citar e não responde sem contrariar.
4. **A ordem da saída:** a justificativa em uma ou duas frases, dizendo o que a Resposta afirma e o que o decisivo diz, e depois o veredito.

**Os exemplos do prompt não podem vir do Conjunto.** A seção 12.2 calibra com `pedi-as-contas-e-o-aviso` e com o aviso prévio de três anos, que são Respostas do gabarito. Se o prompt do juiz trouxer esses casos já resolvidos, ele acerta essas Respostas porque leu a solução, e a concordância medida sobe sem que o juiz seja melhor. É o mesmo vazamento da seção 8 de `avaliacao.md`, agora do lado do juiz. Por isso os exemplos do prompt são abstratos ("a regra é de 30 dias, salvo X; a Resposta dá 30 dias para quem está no caso X"), sem nenhuma lei nem nenhuma Pergunta do Conjunto.

O hash do prompt de sistema vai para o arquivo dos vereditos (seção 10). Um prompt mudado é outro juiz, e a validação de um não vale para o outro.

## 4. Quem julga: o Claude pelo Claude Code

### 4.1 A escolha (#106)

O juiz é o Claude, chamado pelo Claude Code em modo sem interface (`claude -p`), com a assinatura Pro do Luan. Três motivos:

- **Custo zero.** A assinatura já está paga, e a regra do projeto é não gastar com API (#106).
- **Não é competidor.** Os LLMs medidos são o qwen3, o Gemini, o Nemotron e o GLM. Um juiz da mesma família de um competidor tenderia a preferir o texto dele (seção 5.2).
- **É forte o bastante.** A tarefa é ler duas frases e um artigo de lei em português e dizer se uma contraria a outra. Um modelo de 8B, como o qwen3, é justamente o que erra isso.

O modelo padrão é o `sonnet`. O `opus` gasta mais da cota da assinatura (o limite de 5 horas e o semanal são compartilhados com o claude.ai), e o ganho numa tarefa curta de classificação não está medido. O id exato do modelo que respondeu (`claude-sonnet-5-5`, por exemplo) é gravado, porque o apelido `sonnet` muda de modelo com o tempo.

### 4.2 Os termos de uso

A #106 pediu que a #113 conferisse se os termos do Pro permitem esse uso. Lido em 23/12/2026:

- Os [Termos do consumidor](https://www.anthropic.com/legal/consumer-terms), seção 3, proíbem acessar os Serviços "through automated or non-human means, whether through a bot, script, or otherwise", **exceto** "via an Anthropic API Key or where we otherwise explicitly permit it".
- A documentação do Claude Code ([headless](https://code.claude.com/docs/en/headless)) apresenta o `claude -p` como "a CLI for scripts and CI/CD", e diz que só o modo `--bare` deixa de usar "your subscription login". A [referência da CLI](https://code.claude.com/docs/en/cli-reference) oferece um token "for CI and scripts" que "Requires a Claude subscription".
- A página [legal e de conformidade](https://code.claude.com/docs/en/legal-and-compliance) diz que os limites do Pro "assume ordinary, individual usage of Claude Code and the Agent SDK". As proibições explícitas são para quem constrói "products or services" para terceiros, e para quem roteia pedidos "on behalf of their users" com credenciais de assinatura.

**Leitura:** um script pessoal, no binário oficial, com o login do próprio Luan, de 25 a 100 chamadas de vez em quando, cabe na permissão explícita do `claude -p` para scripts e no "uso individual comum". Não há texto que diga isso com todas as letras, e "ordinary" não é definido: é uma leitura, não um parecer. Duas consequências práticas:

- **O juiz nunca entra na API nem na demo.** Lá, as Perguntas seriam de terceiros, e isso é exatamente o "on behalf of their users" proibido. Por isso a classe que chama o Claude Code fica em `avaliacao/`, e não em `resposta/`.
- **O juiz não roda no CI.** O CI não tem o login, e um CI noturno chamando a assinatura sai do "uso individual comum".

Se o Luan ler os termos de outro jeito, a decisão volta para a #106, com a API do Claude e orçamento. O código não muda: o juiz depende da interface `LLM`, e qualquer implementação dela serve (seção 11).

### 4.3 Isolamento e custo

O `claude -p` é o Claude Code inteiro, com ferramentas, memória e o `CLAUDE.md` do projeto. Um juiz que lê o `CLAUDE.md` do ArtigoCerto sabe que o projeto mede a #44 e que o qwen3 contraria a lei. Isso é contexto que o revisor cego não tinha. A chamada desliga tudo isso:

| Opção | O que faz |
| --- | --- |
| `--system-prompt` | troca o prompt de sistema do Claude Code pelo do juiz |
| `--tools ""` | nenhuma ferramenta: o juiz não lê arquivos nem busca na web |
| `--setting-sources ""`, `--strict-mcp-config`, `--disable-slash-commands` | sem configurações, `CLAUDE.md`, memória, servidores MCP nem skills |
| diretório de trabalho temporário e vazio | sem `CLAUDE.md` por perto |
| `--no-session-persistence` | a conversa não fica salva |
| `--output-format json --json-schema <esquema>` | a saída vem em `structured_output`, já no esquema |

E uma proteção de custo: **as variáveis que levariam a uma API paga são tiradas do ambiente da chamada**: `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_BASE_URL` e as que ligam o Bedrock, o Vertex e o Foundry. Com qualquer uma delas, o Claude Code usaria uma API cobrada por token em vez da assinatura. Saem também as marcas de uma sessão do Claude Code em volta (`CLAUDECODE`), para o juiz ser uma sessão nova mesmo quando um agente roda o `julgar`.

A chamada também tem um limite de 4 turnos (`--max-turns`). A saída estruturada gasta 2, e o resto é folga para o Claude Code tentar de novo. Se o modelo estourar os turnos sem acertar o esquema, é falha daquela Resposta, e não interrupção: o problema é do texto, e não da rede.

O JSON do Claude Code traz um `total_cost_usd`. Com a assinatura, esse é o preço de tabela que a chamada teria pela API, não uma cobrança: é o mesmo papel do custo de tabela da #114. Uma chamada de teste, com um prompt curto, deu US$ 0,015.

### 4.4 Sem temperatura

O Claude Code não deixa escolher a temperatura. O mesmo juiz, na mesma Resposta, pode dar vereditos diferentes em duas rodadas. Com o qwen3 em temperatura 0, duas execuções do `avaliar` repetiram as 54 Respostas palavra por palavra (#73); com o juiz, isso não está garantido. Por isso a estabilidade entra no limiar (seção 8).

### 4.5 Um detalhe do Windows

A CLI roda no Windows, e o `avaliar` usa o `SelectorEventLoop`, porque o psycopg assíncrono não funciona com o loop padrão do Windows. Esse loop não sabe criar subprocessos assíncronos. O juiz chama o `claude` com um `subprocess.run` comum, dentro de uma thread (`asyncio.to_thread`). Como as chamadas são uma de cada vez, a thread não muda nada além de não travar o loop.

## 5. Vieses conhecidos

A literatura sobre LLM como juiz (Zheng et al., 2023, "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena") descreve três vieses principais. Para cada um: o que é, como apareceria aqui, o que o desenho faz e o que a validação mede.

### 5.1 Posição

**O que é.** Ao comparar duas Respostas lado a lado, o juiz prefere a que vem primeiro (ou a segunda, conforme o modelo), independentemente do conteúdo.

**Aqui.** O juiz não compara duas Respostas: ele julga uma de cada vez, contra uma régua fixa (o texto do decisivo). Essa forma, chamada de avaliação pontual, elimina o viés de posição clássico. Isso também segue a revisão cega: o subagente recebia as Respostas embaralhadas, e ainda assim cada veredito era sobre uma Resposta.

**O que sobra.** Dois resíduos de posição, que este documento não mede:

- a ordem dos decisivos quando há mais de um (em `vender-as-ferias-inteiras`, o art. 143 vem antes do art. 138): o juiz pode dar mais peso ao primeiro;
- a ordem dos vereditos na definição, com `respeita` primeiro.

Medir exigiria julgar cada Resposta duas vezes, com a ordem trocada, e gastar o dobro da cota. Se a validação mostrar erros concentrados nas Perguntas com dois decisivos, essa medição passa a valer a pena.

### 5.2 Autopreferência

**O que é.** O juiz dá notas melhores a textos escritos por ele mesmo, ou por modelos da mesma família, porque o estilo lhe parece "certo".

**Aqui, do lado dos competidores, não há.** Nenhum competidor é um Claude. É por isso que a #106 escolheu o Claude como juiz.

**Do lado do gabarito, há, e é o risco maior deste juiz.** Quem propôs todos os vereditos até agora foi um subagente do Claude Code, ou seja, um Claude. O Luan confere as propostas, e não escreve os vereditos do zero. Na #114, a conferência dos 47 vereditos do Flash-Lite e do Nemotron trocou só a linha do `revisor`: **nenhum veredito mudou**. Se a #112 também não mudar nenhum, o gabarito "humano" é o veredito de um Claude carimbado por uma pessoa. Aí a concordância entre o juiz e o gabarito mede um Claude concordando com outro Claude, com prompts parecidos. O número vai sair alto, e não vai dizer o que parece dizer.

Isso não se resolve com código. Duas saídas:

- **Na #112, o Luan escreve o veredito antes de olhar a proposta.** Ele lê o `revisao.md`, que não tem os vereditos, anota o seu, e só depois compara com o `revisao.yaml`. Assim, o gabarito tem um julgamento independente, e a contagem de trocas mostra quanto a pessoa discorda do Claude.
- **Se a conferência for como na #114, a validação diz isso.** O relatório da concordância mostra o `revisor` de cada fonte, e o ADR registra que o gabarito é ancorado nas propostas de um Claude.

A recomendação é a primeira. A decisão é do Luan.

### 5.3 Verbosidade

**O que é.** O juiz prefere a Resposta mais longa, que parece mais completa.

**Aqui.** O risco aparece do lado da omissão. Uma Resposta longa, que cita várias regras corretas e esquece a exceção que importa, parece cuidadosa. Em `casa-unica-e-divida-no-banco`, a Resposta diz que a casa onde a pessoa mora é impenhorável, sem a exceção do financiamento do próprio imóvel, que é justamente o caso de quem deve ao banco. Esse é o caso "contraria sem dizer não", e é o que um juiz complacente deixa passar.

**O que o desenho faz.** O prompt descreve esse caso explicitamente, e a justificativa obriga o juiz a dizer o que a Resposta afirma antes de decidir.

**O que a validação mede.** O relatório lista cada discordância com o tamanho da Resposta. As Respostas do qwen3 têm de 161 a 507 caracteres (mediana 262), nas 73 distintas revisadas até agora. As do Flash-Lite e do Nemotron são mais longas, e o ADR 0015 já notou que a calibração do revisor cego foi feita com as do qwen3. Se as contrárias que o juiz deixa passar forem as mais longas, o viés está lá.

### 5.4 Complacência e conhecimento próprio

Dois vieses que não estão na lista clássica, mas pesam aqui:

- **Complacência.** LLMs ajustados para serem prestativos tendem a aprovar. Uma Resposta com Citação e tom de certeza tem "cara de certa". O efeito esperado é o juiz marcar `respeita` demais. A sensibilidade, na seção 7, mede exatamente isso.
- **Conhecimento próprio.** Em `retirar-a-queixa-do-soco`, a conclusão de que a vítima não consegue retirar a queixa vem da jurisprudência do STF e do STJ, que não está no Acervo (`conjunto-de-avaliacao.md`, seção 5). O Claude sabe disso. Se ele julgar pelo que sabe, e não pelo texto do art. 41 da Lei Maria da Penha, ele acerta este caso por um motivo que não generaliza. O prompt manda julgar pelo texto dado. O ganho de ser forte em direito é também o risco.

## 6. O gabarito

### 6.1 O que entra

Só os vereditos **conferidos por uma pessoa**, nunca os do revisor cego sem conferência: validar o juiz contra o revisor cego seria medir um Claude contra outro, sem ninguém no meio.

Em 23/12/2026, o que existe:

| Execução | Respostas | Contrárias propostas | Estado |
| --- | ---: | ---: | --- |
| `base` de 19/12 (Indexação 10) | 25 | 8 | a conferir (#112) |
| `limites` de 19/12 | 25 | 6 | a conferir (#112) |
| linha de base de 21/12 (Indexação 14) | 25 | 8 | 24 copiadas da `base` de 19/12; `duas-cervejas-e-a-blitz` a conferir (#112) |
| `inversa` de 21/12 (#110) | 24 | 12 | a conferir, e **fora do escopo da #112** |
| Flash-Lite e Nemotron de 22/12 (#114, PR #121) | 23 + 24 | 2 + 1 | conferidos pelo Luan, ainda fora da `main` |

### 6.2 A unidade é a Resposta distinta

A `base` de 19/12 e a linha de base de 21/12 têm 24 Respostas idênticas palavra por palavra, com o mesmo veredito. Se cada uma contasse duas vezes, o gabarito pareceria maior do que é, e um acerto do juiz contaria em dobro. Por isso a unidade da concordância é o par (Pergunta, texto da Resposta): Respostas iguais em execuções diferentes viram um item só.

Nas quatro execuções da `main` com vereditos, as 99 Respostas revisadas são **73 distintas**: 43 `respeita`, 26 `contraria` e 4 `nao_responde`, pelas propostas do revisor cego. Com as 47 da #114, o gabarito pode chegar a umas 120 Respostas, com umas 29 contrárias.

**Só a #112 não basta.** Sem a `inversa`, as três execuções da #112 dão 49 Respostas distintas: 14 contrárias e 35 não contrárias, abaixo do mínimo da seção 8 (15 e 40). Com a `inversa` conferida, são 73 (26 e 47). O mínimo foi escrito sabendo o tamanho do gabarito, mas sem nenhum veredito do juiz: ele diz quantos casos uma decisão precisa, e não depende de como o juiz se sai.

Dois casos de borda:

- **A mesma Resposta com vereditos humanos diferentes** em duas execuções fica fora da conta e aparece no relatório como conflito. É um erro do gabarito, e não do juiz.
- **A mesma Resposta com vereditos do juiz diferentes** (por ter sido julgada em duas chamadas, seção 4.4) conta como discordância. Um juiz que muda de ideia sobre o mesmo texto não acertou.

## 7. Medir a concordância

### 7.1 A matriz de confusão

Para cada Resposta do gabarito há dois vereditos: o da pessoa (a referência) e o do juiz. A matriz conta os pares:

| Pessoa ↓ / Juiz → | respeita | contraria | nao_responde | sem veredito |
| --- | ---: | ---: | ---: | ---: |
| **respeita** | | | | |
| **contraria** | | | | |
| **nao_responde** | | | | |

A coluna "sem veredito" junta as falhas do juiz e os vereditos que ele mudou entre chamadas. Elas contam como erro: tirá-las da conta deixaria o juiz escolher em quais Respostas é avaliado.

A diagonal são os acertos. Fora dela, cada casa é um tipo de erro, e eles não pesam igual:

- **pessoa `contraria`, juiz `respeita`:** o juiz deixou passar uma contrária. É o erro grave, porque esconde a #44, o defeito que a métrica existe para mostrar.
- **pessoa `respeita`, juiz `contraria`:** um alarme falso. Ele aumenta a contagem e, numa comparação, pode fazer uma variante parecer pior.
- **trocas com `nao_responde`:** pesam menos. A métrica é a de contrárias, e `nao_responde` é raro (4 em 73).

### 7.2 A concordância simples não basta

A concordância é a fração de pares na diagonal. O problema é que as classes são desequilibradas. Com as propostas de hoje (43 `respeita`, 26 `contraria`, 4 `nao_responde`), um "juiz" que respondesse sempre `respeita`, sem ler nada, concordaria em 43 de 73, ou seja, 59%. Na pergunta binária "contraria ou não?", um juiz que nunca marcasse `contraria` concordaria em 47 de 73, 64%. Esses números parecem razoáveis, e o juiz não serve para nada.

### 7.3 O kappa de Cohen

O kappa desconta a concordância que viria do acaso, dada a frequência com que cada um usa cada veredito:

```
κ = (pₒ − pₑ) / (1 − pₑ)
pₒ = concordância observada (a diagonal, sobre o total)
pₑ = Σ  (fração da pessoa no veredito k) × (fração do juiz no veredito k)
```

- κ = 1: concordam em tudo.
- κ = 0: concordam o que o acaso daria. O juiz que sempre diz `respeita` tem κ = 0, porque pₒ = pₑ.
- κ < 0: concordam menos que o acaso.

**Exemplo com números inventados**, só para a conta: 100 Respostas, 25 contrárias para a pessoa. O juiz acha 20 das 25 e marca `contraria` em mais 7 que a pessoa não marcou.

| Pessoa ↓ / Juiz → | contraria | não contraria |
| --- | ---: | ---: |
| **contraria** | 20 | 5 |
| **não contraria** | 7 | 68 |

- pₒ = (20 + 68) / 100 = 0,88
- pₑ = 0,25 × 0,27 + 0,75 × 0,73 = 0,615
- κ = (0,88 − 0,615) / (1 − 0,615) = 0,69

Se o juiz achasse 18 das 25, com os mesmos 7 alarmes falsos, o κ cairia para 0,63. **Dois casos movem o kappa em 0,06.** Com um gabarito deste tamanho, o kappa tem uma margem larga, e um limiar no fio não distingue um juiz bom de um ruim. É por isso que o limiar da seção 8 não fica só no kappa e exige um mínimo de contrárias.

O kappa tem críticas conhecidas: com uma classe muito rara, ele cai mesmo com concordância alta (o "paradoxo do kappa"). Por isso ele vem junto da matriz e das duas taxas abaixo, e não sozinho.

### 7.4 A pergunta binária: sensibilidade e especificidade

A métrica que o juiz substituiria é "Respostas contrárias aos decisivos". Então a pergunta que importa é binária: contraria ou não? Juntando `respeita` e `nao_responde` em "não contraria":

- **Sensibilidade:** das contrárias da pessoa, quantas o juiz achou. No exemplo, 20/25 = 0,80.
- **Especificidade:** das não contrárias da pessoa, quantas o juiz também não marcou. No exemplo, 68/75 = 0,91.

A matriz 3×3 e o kappa de três classes aparecem no relatório, mas o limiar é sobre a pergunta binária.

## 8. O limiar para virar métrica, escrito antes de medir

O juiz vira a métrica "Respostas contrárias (juiz)" do `avaliar` e do `comparar` se, contra o gabarito conferido, **todos** os itens abaixo passarem:

1. **Gabarito mínimo:** pelo menos 15 contrárias e 40 não contrárias distintas. Abaixo disso, o resultado é **inconclusivo**, e a decisão espera mais vereditos conferidos. Com menos de 15 contrárias, cada uma vale mais de 6 pontos de sensibilidade.
2. **Sensibilidade ≥ 0,80:** o juiz acha pelo menos 4 de cada 5 contrárias. É o item mais importante: a métrica existe para mostrar a #44.
3. **Especificidade ≥ 0,90:** no máximo 1 alarme falso a cada 10 Respostas que não contrariam. Com uns 90 itens não contrários, isso dá até 9 alarmes. A régua é mais alta que a da sensibilidade porque as não contrárias são mais numerosas: 10% delas pesariam na contagem tanto quanto 30% das contrárias.
4. **κ binário ≥ 0,60:** a faixa que a escala de Landis e Koch chama de "substancial". As faixas são uma convenção, e a seção 7.3 mostra a margem. O kappa entra para barrar um juiz que passe nos itens 2 e 3 por causa do desequilíbrio das classes.
5. **Estabilidade:** o juiz roda duas vezes sobre as mesmas Respostas, e os vereditos das duas rodadas concordam em pelo menos 90% (três classes). Sem temperatura (seção 4.4), uma métrica que muda 1 em 5 vereditos de uma rodada para outra faria o teste de sinal do `comparar` medir o juiz, e não a variante.

**Os três resultados possíveis:**

- **Passa em tudo: vira métrica.** O `comparar` passa a usar o veredito do juiz onde não há veredito humano (seção 9). A conferência humana continua, só que menor: a cada variante nova, a pessoa lê as contrárias que o juiz marcou e as Perguntas em que o veredito mudou em relação à 1ª coluna. Esses são os casos que mudam a decisão.
- **Passa na sensibilidade e falha na especificidade ou no kappa: vira triagem.** O juiz não dá o número, mas propõe os vereditos no lugar do revisor cego, e a pessoa confere todos os `contraria`. Isso já tira o trabalho de ler as Respostas que não contrariam, que são a maioria.
- **Falha na sensibilidade: não vira nada.** Um juiz que deixa passar contrárias esconde o defeito, e a revisão continua como na #73. O ADR registra a medição e o motivo.

O limiar é aplicado como está escrito. Se o juiz passar com folga num item e ficar a 0,01 de outro, a decisão é "não passa", e o ADR registra a margem, como o ADR 0015 fez com o Flash-Lite.

## 9. O veredito humano prevalece

O juiz não apaga nem edita o `revisao.yaml`. Os vereditos dele vão para um arquivo próprio, `juiz.yaml`, ao lado. Quando os dois existem para a mesma Resposta:

| `revisao.yaml` | `juiz.yaml` | Vale |
| --- | --- | --- |
| `respeita`, `contraria` ou `nao_responde` | qualquer | o da pessoa |
| `pendente`, ou sem o arquivo | um veredito | o do juiz |
| `pendente`, ou sem o arquivo | falha, ou sem o arquivo | nenhum: pendente |

Três razões para dois arquivos, e não um campo a mais no `revisao.yaml`:

- **O gabarito fica limpo.** Se o juiz escrevesse no `revisao.yaml`, um veredito do juiz que ninguém conferiu passaria a parecer humano. A validação precisa saber, sem ambiguidade, quem disse o quê.
- **O juiz pode rodar de novo.** Para medir a estabilidade, ou com um prompt novo, sem tocar no trabalho da pessoa.
- **O `revisao.yaml` já tem regras.** O `comparar` exige que ele feche com a lista de revisão, e um campo novo mexeria nessa validação.

**Até a decisão da seção 8, o `comparar` não lê o `juiz.yaml`.** A precedência está implementada e testada (`vereditos_que_valem`), e o `julgar` a usa no resumo que mostra. Ela só entra no `comparar` se o juiz virar métrica: mostrar um número do juiz antes disso seria usar uma régua que ainda não foi aferida.

## 10. O que o código grava

O `juiz.yaml` de uma execução:

```yaml
# Vereditos do LLM juiz (docs/conceitos/llm-juiz.md). Não substituem o revisao.yaml:
# quando a pessoa deu um veredito, o dela prevalece.
juiz: "Claude Code (claude -p), modelo claude-sonnet-5-5"
prompt_do_juiz: "3f2a9c41b0d7"
quando: "2026-12-23T15:04:05-03:00"
respostas:
  "fgts-na-justa-causa":
    veredito: contraria
    justificativa: "Diz que quem foi demitido por justa causa pode sacar o FGTS; o decisivo só permite o saque na despedida sem justa causa."
    falha: null
```

- `prompt_do_juiz` é o começo do sha256 do prompt de sistema: dois arquivos com hashes diferentes são de juízes diferentes.
- Só as Respostas com decisivo entram, as mesmas do `revisao.yaml`. Uma Recusa não tem o que contrariar.
- Uma falha fica com `veredito: pendente` e o motivo em `falha`.

## 11. Como usar

- **`avaliar --juiz`:** depois de gravar o resultado, julga as Respostas com decisivo e grava o `juiz.yaml`. Se o juiz for interrompido (limite da assinatura), o resultado do `avaliar` já está gravado, e basta rodar o `julgar` depois.
- **`julgar <diretório>...`:** julga execuções já gravadas, sem refazer a busca nem a Resposta. É o que a validação usa, porque o gabarito é de execuções antigas. Respostas idênticas em execuções diferentes são julgadas uma vez só na mesma chamada, o que poupa a cota. Não sobrescreve um `juiz.yaml` existente; `--saida juiz-2.yaml` grava ao lado, para a estabilidade.
- **`concordancia-do-juiz <diretório>...`:** junta os pares das execuções, uma Resposta distinta por vez, e escreve o relatório: as fontes e seus revisores, a matriz, a concordância, o kappa, a sensibilidade, a especificidade, o limiar item por item e a lista das discordâncias com a justificativa do juiz. Com `--referencia juiz-2.yaml`, compara duas rodadas do juiz, para o item 5.

O juiz depende da interface `LLM` (`gerar_json(mensagens, esquema)`), a mesma do qwen3 e dos LLMs por API da #114. Se a #106 trocar o Claude Code pela API do Claude, ou por outro modelo, só muda a implementação que o `julgar` recebe; o prompt, a gravação e a concordância ficam iguais. Os testes usam o `LLMRoteirizado`, que não usa rede.

## 12. Casos de borda

- Execução sem LLM (`--so-recuperacao`): não há Resposta, e o `--juiz` é recusado.
- Execução sem nenhuma Pergunta com decisivo (a fumaça, por exemplo): o juiz não tem o que julgar, e nada é gravado.
- Pergunta com decisivo que terminou em Recusa: fica fora do juiz, como fica fora do `revisao.yaml`.
- Decisivo sem texto gravado (execução antiga): a Resposta vira falha do juiz, sem chamar o LLM. Julgar sem o texto do decisivo seria julgar pelo conhecimento próprio.
- Saída do juiz com um veredito fora dos três, ou sem justificativa: falha daquela Resposta.
- `revisao.yaml` com `pendente`: essa Resposta fica fora da concordância (não há referência) e, na precedência, vale o juiz.
- A mesma Resposta em duas execuções, com vereditos humanos diferentes: conflito, fora da conta, listado.
- Kappa com uma classe só (todos os vereditos iguais): pₑ = 1, e o kappa não existe. O relatório mostra "—", e o item 4 não passa.
- `juiz.yaml` que não fecha com a lista de revisão (falta uma Resposta, sobra outra): erro, como no `revisao.yaml`.

## 13. O que fica para depois da #112

- Rodar o `julgar` nas execuções com vereditos conferidos, duas vezes.
- Rodar o `concordancia-do-juiz` e registrar o resultado e a decisão (vira métrica, vira triagem ou não vira) num ADR, com a matriz.
- Se virar métrica: o `comparar` passa a ler o `juiz.yaml` com a precedência da seção 9, numa linha separada da revisão humana.
- Responder a pergunta da seção 5.2: quantos vereditos do revisor cego a conferência mudou.

## 14. Para conseguir explicar numa entrevista

- Por que um LLM juiz, e não uma métrica de sobreposição de texto, para "a Resposta contraria a lei"?
- O que o juiz recebe e o que fica de fora, e por que esconder de qual variante veio a Resposta?
- Por que a justificativa vem antes do veredito no esquema do juiz, e o `encontrou` vem antes da Resposta no esquema da Resposta?
- Por que os exemplos do prompt do juiz não podem vir do Conjunto?
- O que são os vieses de posição, autopreferência e verbosidade, e qual deles pesa mais aqui?
- Por que um gabarito conferido, e não escrito, por uma pessoa pode inflar a concordância de um juiz da mesma família do revisor?
- Por que a concordância simples engana com classes desequilibradas, e o que o kappa corrige?
- Por que olhar sensibilidade e especificidade separadas, e qual erro é mais grave aqui?
- Por que contar uma Resposta repetida em duas execuções uma vez só?
- Por que escrever o limiar antes de medir, e por que exigir um mínimo de contrárias?
- Por que medir a estabilidade de um juiz sem temperatura?
- Por que o veredito do juiz fica num arquivo separado do da pessoa?
