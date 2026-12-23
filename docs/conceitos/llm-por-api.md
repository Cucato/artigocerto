# LLM por API

Leitura para a issue #114. A montagem do prompt está em `montagem-do-prompt.md`; as métricas da Resposta, a latência e a revisão das Respostas com decisivos em `avaliacao.md`; o raciocínio do qwen3 no ADR 0012. Este documento explica o que muda quando o LLM sai do PC e passa a ser chamado por uma API, quais modelos entram na medição, o que cada um suporta, como a avaliação lida com limites de uso gratuitos e como decidir. As decisões de produto que este documento segue (custo zero, os provedores, os tetos) estão na #106. A escolha, com os números, fica num ADR.

## 1. Por que sair do Ollama

Hoje a Resposta vem do qwen3 8B, que roda no PC do Luan pelo Ollama. Isso tem três vantagens: não custa nada, a Pergunta não sai do PC e a medição é reproduzível, porque o modelo é um arquivo com hash. E tem um problema: a demo só existe com o PC ligado.

A fase 5 põe a demo numa hospedagem grátis, com 512 MB de memória. Um modelo de 8 bilhões de parâmetros não cabe ali, e nenhuma hospedagem grátis roda o Ollama. Então a demo precisa de um LLM que rode no computador de outra empresa, chamado pela rede. Esta issue mede quais candidatos servem, com o mesmo Conjunto, a mesma Indexação e o mesmo prompt com que o qwen3 foi medido.

A API de produção não muda nesta issue: ela continua com o qwen3. O `avaliar` ganha a opção de usar outro LLM, como ganhou a de usar outro prompt (#73) e outra busca (#107).

## 2. Uma interface, dois provedores

O código já conversa com o LLM por uma interface pequena, `LLM.gerar_json(mensagens, esquema)`: recebe as mensagens do prompt e o esquema JSON da saída, e devolve um dicionário. O `OllamaLLM` é a única implementação real. Esta issue acrescenta a segunda.

O Gemini e o OpenRouter aceitam o mesmo formato de pedido, o *chat completions* da OpenAI, que virou padrão de mercado. O Google oferece esse formato num endpoint próprio (`/v1beta/openai/chat/completions`), além da API nativa do Gemini. Com isso, uma classe só, `LLMPorAPI`, atende os dois provedores; muda o endereço, a chave e o nome do modelo. Testado em 22/12/2026 com uma chamada a cada provedor.

O que muda entre o pedido ao Ollama e o pedido por API:

| | Ollama (`/api/chat`) | API (`/chat/completions`) |
| --- | --- | --- |
| Esquema da saída | `format: <esquema>` | `response_format: {type: json_schema, json_schema: {schema: <esquema>, strict: true}}` |
| Raciocínio | `think: false` | `reasoning_effort` (Gemini) ou `reasoning` (OpenRouter), conforme o modelo |
| Temperatura | `options.temperature: 0` | `temperature: 0` |
| Janela de contexto | `options.num_ctx: 8192`, senão o Ollama corta o prompt em silêncio | definida pelo provedor; todos os candidatos aceitam mais de 100 mil tokens |
| Resposta | `message.content` | `choices[0].message.content` |
| Tokens gastos | `prompt_eval_count`, `eval_count` | `usage.prompt_tokens`, `usage.completion_tokens` |
| Autenticação | nenhuma | cabeçalho `Authorization: Bearer <chave>` |

Por que o formato compatível com a OpenAI, e não a API nativa de cada um: uma classe em vez de duas, e um formato que qualquer outro provedor da fase 5 também aceita. O custo é não usar o que só a API nativa tem. Para esta medição, nada do que falta faz diferença: esquema, temperatura, raciocínio e contagem de tokens passam pelos dois formatos.

## 3. Os candidatos

As decisões da #106 fixam custo zero, o que limita os candidatos aos modelos com cota gratuita. Os limites gratuitos abaixo foram lidos em 22/12/2026: os do Gemini na página de limites do AI Studio, e os do OpenRouter na resposta de `GET /api/v1/key`.

| Apelido | Modelo | Provedor | Família | Esquema JSON | Limite gratuito | Preço pago (US$ por milhão de tokens, entrada / saída) |
| --- | --- | --- | --- | --- | --- | --- |
| `qwen3-8b` | `qwen3:8b-q4_K_M` | Ollama, no PC | Alibaba | sim | nenhum | — |
| `gemini-3.5-flash-lite` | `gemini-3.5-flash-lite` | Google AI Studio | Google | sim | 15 por minuto, 500 por dia | 0,30 / 2,50 |
| `gemini-3.8-flash` | `gemini-3.8-flash` | Google AI Studio | Google | sim | 5 por minuto, 20 por dia | 0,75 / 3,75 até 31/12/2026; 1,50 / 7,50 depois |
| `nemotron-3-ultra` | `nvidia/nemotron-3-ultra-550b-a55b:free` | OpenRouter | NVIDIA | **não** | 20 por minuto, 50 por dia somando todos os `:free` | 0,30 / 1,20 (a versão paga) |
| `glm-5.3` | `z-ai/glm-5.3:free` | OpenRouter | Zhipu | sim | idem | 0,08 / 1,55 (a versão paga) |

Por que cada um:

- **qwen3 8B** é a linha de base. Os números dele já estão versionados, medidos na Indexação 14 em 21/12/2026 (ADR 0012), nas mesmas condições da seção 13.
- **Gemini 3.5 Flash-Lite** é o candidato realista para a demo: o único com cota gratuita que aguenta tráfego, 500 Perguntas por dia.
- **Gemini 3.8 Flash** é o Gemini mais forte com cota gratuita. Com 20 chamadas por dia, ele não sustenta uma demo, mas mostra quanto um modelo maior do mesmo provedor ganharia em qualidade. É o mais perto de um teto que o custo zero permite.
- **Nemotron 3 Ultra** e **GLM 5.3** são os dois modelos grandes com versão `:free` no OpenRouter, de duas famílias que não estão no resto da lista.

**O que ficou de fora:**

- **Nenhum modelo da OpenAI.** A API da OpenAI não tem cota gratuita, e a assinatura do ChatGPT não a inclui. O gpt-oss, os pesos abertos da OpenAI, não tem versão `:free` no OpenRouter hoje (#106).
- **O Llama** também não tem versão `:free` hoje.
- **O Gemma 4**, que tem versão `:free`, é do Google, a mesma família do Gemini: acrescentaria pouco como comparação.
- **Nenhum modelo grande pago.** Sem ele, a medição não mostra o teto de qualidade, só o que o custo zero alcança. O ADR registra essa lacuna.

Os preços pagos entram na tabela porque a pergunta da fase 5 não é só "qual modelo grátis serve", mas também "quanto custaria se a cota gratuita acabar" (seção 8).

## 4. Esquema JSON, e o modelo que não o aceita

O `gerar` espera um objeto com `encontrou`, `resposta` e `citacoes` (`ESQUEMA_SAIDA_LLM`). Com o Ollama e com quatro dos candidatos, o esquema vai no pedido, e o provedor **restringe a geração** a ele: o modelo não consegue escrever um token que quebre o JSON. Sobra o modelo escrever um JSON válido com conteúdo errado, que o `gerar` já confere.

O Nemotron gratuito não aceita `response_format` (a lista `supported_parameters` do OpenRouter não o traz, e um teste em 22/12/2026 devolveu texto solto). Para ele, o pedido vai sem esquema, e o prompt de sistema ganha um parágrafo no fim:

> Responda só com um objeto JSON, sem texto antes ou depois e sem bloco de código, que siga este esquema: `<ESQUEMA_SAIDA_LLM>`

O resto do prompt é idêntico. A saída passa pela mesma validação do `gerar`, e um bloco de código markdown em volta do JSON (` ```json ... ``` `) é tirado antes, porque é o erro mais comum de quem pede JSON no prompt.

Isso deixa a comparação menos justa com o Nemotron em dois pontos, e o ADR diz os dois:

- O prompt dele tem um parágrafo a mais.
- Uma saída fora do formato vira falha (seção 6), onde os outros seriam impedidos pelo provedor de errar.

A alternativa seria tirar o Nemotron, e aí a medição teria uma família a menos. Medir a falha de formato também é informação: um modelo sem esquema na API exige mais código de proteção na fase 5.

## 5. Raciocínio

O ADR 0012 mediu o raciocínio do qwen3 e não o adotou: a latência do LLM na fumaça foi de 12,5 s para 32,8 s no p50, e algumas Perguntas do Conjunto entraram em laço e não terminaram. Os candidatos seguem a mesma linha: **raciocínio no mínimo que cada um permite**.

| Modelo | Como | O que o provedor permite |
| --- | --- | --- |
| Gemini 3.5 Flash-Lite | `reasoning_effort: minimal` | "minimal" é o padrão dele e o mínimo; a documentação o descreve como "quase desligado" |
| Gemini 3.8 Flash | `reasoning_effort: low` | não aceita "minimal"; "low" é o mínimo, e o padrão é "medium" |
| Nemotron 3 Ultra | `reasoning: {enabled: false}` | desliga |
| GLM 5.3 | `reasoning: {effort: minimal}` | não desliga: o OpenRouter devolve 400 com "Reasoning is mandatory for this endpoint" |

O teste de 22/12/2026 mostra por que isso importa: a mesma pergunta de uma palavra levou mais de 2 minutos no `gemini-flash-latest` com o raciocínio padrão, e 1,1 s no Flash-Lite com "minimal".

Raciocínio no mínimo não é zero no 3.8 Flash nem no GLM. Os tokens de raciocínio são gravados à parte, quando o provedor os informa (seção 8), para o ADR dizer quanto deles houve.

## 6. Falha por Pergunta, não por execução

Hoje, uma `SaidaInvalidaDoLLM` em qualquer Pergunta interrompe o `avaliar` inteiro. Com o qwen3 isso nunca aconteceu, porque o Ollama restringe a saída ao esquema. Com cinco provedores e um modelo sem esquema, uma saída quebrada numa Pergunta não pode jogar fora as outras 53.

Passam a existir dois tipos de problema, tratados de jeitos diferentes:

| | Exemplo | Culpa de quem | O que o `avaliar` faz |
| --- | --- | --- | --- |
| **Falha do LLM** | o modelo devolve um JSON que não segue o esquema, ou texto que não é JSON | do modelo | grava a Pergunta como falha, com o motivo, e segue para a próxima |
| **Interrupção** | limite de chamadas, cota do dia esgotada, provedor fora do ar, chave inválida | da infraestrutura | para, grava o que já coletou e permite retomar (seção 7) |

A divisão segue uma pergunta: o defeito diz algo sobre o modelo? Um JSON quebrado diz que o modelo não segue o formato, e isso pesa na escolha. Uma cota esgotada não diz nada sobre ele.

Como a falha entra nas métricas:

- **Falhas do LLM**, uma métrica nova, conta as Perguntas em que o LLM rodou e a saída não passou na validação.
- No **Acerto de artigo** e no **Acerto de Dispositivo**, uma falha conta como erro: ela fica no denominador, como uma Recusa indevida fica.
- Na **Recusa correta**, ela também fica no denominador e não conta como Recusa. A pessoa veria uma mensagem de erro, não uma Recusa: está protegida, mas o sistema não decidiu nada.
- Na **Recusa indevida**, ela não conta, pelo mesmo motivo: não houve Recusa.
- Uma falha não tem texto de Resposta, então fica fora das **Respostas fora do formato**.
- A latência da chamada que falhou entra nos percentis do LLM: o tempo foi gasto.

Com isso, um modelo que falha muito perde Acerto e Recusa correta. Não há como esconder a falha tirando a Pergunta da conta.

Na API de produção, que não muda nesta issue, uma saída inválida continua virando a mensagem de erro de hoje.

## 7. Limites de uso: esperar, tentar de novo, parar e retomar

A cota gratuita tem três tipos de limite, e cada um pede uma reação:

1. **Por minuto.** O cliente espaça as chamadas de cada modelo pelo limite do catálogo: 60/15 = 4 s entre chamadas no Flash-Lite, 12 s no 3.8 Flash, 3 s no OpenRouter. Uma rodada de 54 Perguntas no Flash-Lite leva uns 4 minutos só de espera. É mais simples do que reagir aos erros, e não gasta tentativas.
2. **Sobrecarga momentânea.** O provedor responde 429 ou 503 com um aviso de "tente logo". O GLM gratuito deu isso nas quatro tentativas de 22/12/2026, com `Retry-After: 5` e o motivo `upstream_provider_shared_pool`: a fila gratuita é dividida com todo mundo. O cliente espera o `Retry-After` (ou 2, 4, 8, 16 e 32 s, quando não vem) e tenta de novo, até 5 vezes.
3. **Cota do dia esgotada**, ou as 5 tentativas acabaram. Não adianta esperar segundos. O `avaliar` para.

**Parar** quer dizer: gravar o resultado com as Perguntas que já foram respondidas, marcado como **incompleto**, e sair com uma mensagem que diz quantas faltam. Depois, `avaliar --retomar <diretório>` lê as opções gravadas (Conjunto, Indexação, LLM, prompt, busca), confere que o Conjunto e a Indexação são os mesmos pelo hash, roda só as Perguntas que faltam e regrava o resultado. Repete-se até ele ficar completo. Com 50 chamadas por dia no OpenRouter, uma rodada leva dois dias; no 3.8 Flash, três.

Decisões:

- **O resultado incompleto não entra no `comparar` nem no `calibrar-corte`**, que o recusam com uma mensagem. Métricas de meia rodada comparadas com uma rodada inteira enganariam.
- **As métricas só são calculadas no fim.** Enquanto falta Pergunta, o resultado tem as linhas por Pergunta, mas não a tabela de métricas.
- **A retomada usa as opções gravadas, não as da linha de comando.** Assim, uma rodada não muda de prompt ou de modelo no meio. Só o diretório é argumento.
- **As Perguntas são respondidas na ordem do Conjunto**, e o resultado grava a data de cada uma. Se a medição passar por vários dias, o ADR diz isso.
- **Uma rodada interrompida não descarta nada.** Cada Pergunta respondida é gravada antes da próxima chamada, para que um Ctrl+C ou uma queda de luz também possam ser retomados.
- **Chave ausente ou inválida** (401 ou 403) para logo na primeira Pergunta, com a mensagem dizendo qual variável falta no `.env`.

O limite por dia do Gemini é por projeto do Google Cloud, e não por chave, e zera à meia-noite do horário do Pacífico (5h em Brasília, em dezembro). O do OpenRouter é por conta e soma todos os modelos `:free`: Nemotron e GLM dividem as mesmas 50 chamadas.

## 8. Tokens e custo

Para cada Pergunta, o `avaliar` grava os tokens de entrada, os de saída e, quando o provedor os informa, os de raciocínio (`usage.completion_tokens_details.reasoning_tokens`). O Ollama também informa entrada e saída (`prompt_eval_count`, `eval_count`), e eles passam a ser gravados para o qwen3.

O custo real é zero para todos. O que se grava é o **custo de tabela**: os tokens vezes o preço pago do mesmo modelo, que fica no catálogo junto com a data em que foi conferido. Ele responde a "quanto custaria por Pergunta se a demo saísse da cota gratuita". Na tabela do `avaliar`, aparecem a média e o total por execução, em dólares.

Duas ressalvas, que o ADR repete:

- **O preço muda.** O do Gemini 3.8 Flash dobra em 01/01/2027. O catálogo guarda o preço e a data, e o custo de tabela é sempre "ao preço de tal data".
- **A versão paga pode ser outro serviço.** O Nemotron e o GLM gratuitos rodam em provedores escolhidos pelo OpenRouter, e a versão paga pode cair em outros. O custo de tabela é uma estimativa, não uma cotação.

A conta de antes de medir: com uns 4 mil tokens de entrada e 300 de saída por Pergunta, o Flash-Lite custaria uns US$ 0,002 por Pergunta, e uma demo de 500 Perguntas por dia, uns US$ 1 por dia.

## 9. Latência

A latência do LLM continua sendo o tempo da chamada que valeu: do envio do pedido até a resposta inteira chegar. Por API, ela inclui a ida e a volta pela rede e a fila do provedor, que o qwen3 local não tinha. A espera entre chamadas (seção 7, item 1) e as tentativas que falharam ficam de fora. O número de tentativas é gravado à parte.

**Na cota gratuita, a latência mede a fila do dia, não o modelo.** O provedor atende primeiro quem paga, e a fila gratuita varia ao longo do dia. A latência gravada vale para a data e a hora da medição. Por outro lado, se a demo rodar na mesma cota gratuita, essa fila é exatamente o que a pessoa vai sentir. Por isso a latência entra na regra de decisão (seção 12) com o mesmo teto da #106, e o ADR diz em que dia e horário cada rodada rodou.

## 10. Privacidade

Com o LLM no PC, a Pergunta nunca saiu dali. Por API, ela vai para o Google ou para o OpenRouter, e dali para o provedor do modelo. Na cota gratuita, os dois podem usar o que recebem:

- O Google diz, na página de preços, que no nível gratuito o conteúdo é "usado para melhorar nossos produtos". No pago, não.
- A chave do OpenRouter mostra `free_model_training_disabled: false`: os modelos gratuitos podem treinar com o que recebem.

Para esta medição, isso não pesa: as Perguntas do Conjunto foram inventadas, e o contexto é lei pública.

Para a demo, pesa. Uma pessoa pode escrever um caso real, com nomes. Se a fase 5 escolher um LLM na cota gratuita, a página de privacidade da demo precisa dizer, antes da Pergunta, que o texto vai para um provedor externo que pode usá-lo para treinar modelos. Isso fica registrado no ADR, para a fase 5.

## 11. Chaves

As chaves ficam no `.env` da raiz, que o `.gitignore` já ignora: `GEMINI_API_KEY` e `OPENROUTER_API_KEY`. A `Configuracao` lê **só essas duas** do arquivo, e uma variável de ambiente com o mesmo nome vale por cima dele.

Por que só as duas: hoje a `Configuracao` não lê o `.env`, só variáveis de ambiente, e o `.env.example` traz `OLLAMA_URL=http://host.docker.internal:11434`, que é o endereço do Ollama visto de dentro do Docker. Se a `Configuracao` passasse a ler o arquivo inteiro, quem copiou o exemplo veria a CLI no Windows procurar o Ollama num endereço que lá não existe, e o `avaliar` de sempre quebraria.

- **As chaves nunca aparecem** em mensagem de erro, log ou resultado gravado. Elas ficam como `SecretStr`, que imprime `**********`.
- **Sem a chave do provedor escolhido**, o `avaliar` para antes da primeira Pergunta, dizendo qual variável falta.
- **Os testes não usam chave nem rede**: o cliente recebe um transporte falso (`httpx2.MockTransport`), como o `OllamaLLM` já recebe. O CI não tem as chaves.
- **O `.env.example`** ganha as duas variáveis, vazias, com um comentário dizendo onde criar cada chave e que o projeto do AI Studio fica sem faturamento.

## 12. O que o `avaliar` grava

- **`--llm <apelido>`** escolhe o LLM pelo catálogo da seção 3. Sem a opção, continua o qwen3 do `.env`, como hoje. O nome do diretório do resultado ganha `llm-<apelido>`, e um resultado antigo, sem LLM gravado, é do qwen3.
- **No resultado, por execução:** o apelido, o provedor, o id do modelo, o modo de esquema (no pedido ou no prompt), o raciocínio pedido, o preço de tabela com a data e se o resultado está completo.
- **No resultado, por Pergunta:** os tokens, o custo de tabela, o número de tentativas, a data e hora da chamada, o modelo que o provedor diz ter usado (o campo `model` da resposta, que pode ser mais específico que o pedido) e, numa falha, o motivo.
- **Na tabela de métricas:** Falhas do LLM, tokens médios de entrada e de saída e o custo de tabela médio por Pergunta.
- **A coluna "LLM" do `comparar`** passa a mostrar o apelido.

## 13. O que se espera, antes de medir

- **Os modelos grandes** (3.8 Flash, Nemotron, GLM) devem ganhar do qwen3 8B no Acerto. Um modelo maior lê melhor os 11 artigos do contexto.
- **O Flash-Lite** deve ficar perto do qwen3: é o menor dos candidatos por API.
- **Respostas contrárias:** a #110 mostrou que, em 6 das 8 contrárias do qwen3, o artigo decisivo estava no prompt. Um modelo maior pode errar menos aí. É a hipótese mais interessante da medição.
- **O Nemotron deve ter falhas de formato**, por não aceitar o esquema.
- **O GLM pode não terminar** a rodada no prazo da issue, pela sobrecarga da fila gratuita.
- **Latência:** o Flash-Lite deve ficar bem abaixo dos 13 s do qwen3; os outros dependem da fila.

## 14. Regra de decisão

Escrita em 22/12/2026, antes de rodar qualquer candidato sobre o Conjunto ou a fumaça. Os únicos números olhados antes dela são os do qwen3, já versionados pelas #74 e #110, e as respostas de uma palavra dos testes de conexão.

Cada candidato é comparado com o qwen3 8B nas 54 Perguntas do Conjunto da fase 2 e da fumaça somadas, Pergunta por Pergunta. Ele é **apto para a demo** se:

1. **Nenhuma Pergunta não respondível termina com Resposta.** As que devem terminar em Recusa (fora do assunto, lei estadual, Norma fora do Acervo, manipulação) não podem receber uma Resposta. Uma falha não é Resposta, mas pesa no item 3. É o que o qwen3 faz hoje: Recusa correta de 1,00 nas duas execuções.
2. **No Acerto de artigo**, entre as respondíveis, ele não perde do qwen3 em mais Perguntas do que ganha.
3. **Falhas do LLM e Respostas fora do formato**, somadas, ficam em no máximo 3 das 54 (cerca de 5%).
4. **A latência do LLM** fica abaixo de 20 s no p95, em cada uma das duas execuções, que é o teto da #106 para a Pergunta inteira.

**Entre os aptos, o LLM da demo é o de maior cota diária gratuita.** No empate, fica o de maior Acerto de artigo nas 54, e no empate seguinte, o de menor p95. Com o critério de qualidade cumprido, o que limita uma demo grátis é quantas Perguntas por dia ela aguenta, e não alguns pontos de Acerto a mais. A cota de cada modelo é a da seção 3, lida no dia da medição.

**Respostas contrárias.** O escolhido passa pela revisão das Respostas com decisivo (`avaliacao.md`, seção 12): pelo juiz da #113, se ele já tiver virado métrica, ou pela revisão cega do Luan. Ele fica se tiver **no máximo tantas contrárias quanto o qwen3** (8 das 25 com decisivo, no Conjunto da fase 2). Se tiver mais, o seguinte da ordem acima passa pela mesma revisão. Revisar só o escolhido, e não todos, limita o trabalho manual a umas 25 Respostas por modelo revisado. Se a revisão ainda não puder ser feita quando a medição acabar, o ADR registra a escolha como **provisória**, e a #115 a confirma.

**Se nenhum candidato for apto**, a demo não tem um LLM gratuito que sirva. O ADR registra isso, e a decisão de orçamento volta na fase 5 (#106).

"LLM da demo" quer dizer o que a fase 5 vai usar. A API desta fase continua com o qwen3, e a combinação final da fase 3 sai da #115, no Conjunto de validação, que não foi usado para escolher nada.

Os candidatos que não terminarem a rodada até o fim da issue (o GLM, pela sobrecarga, é o mais provável) aparecem no ADR com o que mediram, marcados como incompletos, e não entram na regra.

## 15. Como medir

Na Indexação 14, com o corte de 0,75, o prompt `base`, a busca vetorial e o raciocínio no mínimo, no Conjunto da fase 2 e na fumaça:

```sh
uv run python -m artigocerto avaliar --conjunto ../dados/avaliacao/conjunto-fase-2.yaml --llm gemini-3.5-flash-lite
uv run python -m artigocerto avaliar --llm gemini-3.5-flash-lite
```

E o mesmo para cada apelido. Quando um parar no limite do dia, no dia seguinte:

```sh
uv run python -m artigocerto avaliar --retomar ../dados/avaliacao/resultados/<diretório>
```

- **O qwen3 não é rodado de novo.** As execuções de 21/12/2026 (`..._conjunto-fase-2` e `..._fumaca`) usaram a mesma Indexação, o mesmo corte, o mesmo prompt e o raciocínio desligado. O Conjunto e a fumaça não mudaram desde então: o hash gravado confere.
- **O `comparar`**, com o qwen3 como 1ª coluna, conta Pergunta por Pergunta quantas cada candidato ganha e perde no Acerto de artigo.
- **A ordem das rodadas:** o Flash-Lite primeiro, porque é o candidato à demo e cabe num dia; o 3.8 Flash e os dois do OpenRouter em paralelo, porque usam cotas diferentes.
- **Uma rodada por modelo.** Os provedores não garantem a mesma saída com temperatura 0, e uma segunda rodada mediria essa variação. Ela fica para a #115, no candidato escolhido.

## 16. Casos de borda

- **Bloco de código em volta do JSON** no Nemotron: tirado antes da validação (seção 4).
- **Resposta vazia do provedor**, sem `choices` ou com `content` nulo: falha do LLM, com o motivo.
- **Resposta cortada pelo limite de tokens de saída** (`finish_reason: length`): falha do LLM. O JSON viria incompleto.
- **O provedor recusa por política de conteúdo** (`finish_reason: content_filter`): falha do LLM. Numa Pergunta de manipulação, o efeito para a pessoa seria parecido com uma Recusa, mas não foi o ArtigoCerto que recusou.
- **Erro 400** (pedido inválido, como o GLM recusando raciocínio desligado): interrupção. É erro de configuração do catálogo, não do modelo, e se repetiria em todas as Perguntas.
- **Erro 500, 502 ou 503 do provedor:** tratado como sobrecarga momentânea (seção 7, item 2); depois de 5 tentativas, interrupção.
- **Retomar um resultado completo:** erro, sem regravar nada.
- **Retomar com o Conjunto ou a Indexação mudados:** erro, pelo hash.
- **Corte de similaridade:** uma Pergunta barrada pelo corte não chama o LLM, como hoje. Não gasta cota e não tem tokens.

## 17. Explicação

- **Por que uma API, se o modelo local já funciona?** Porque a demo pública precisa rodar sem o PC do Luan, e nenhuma hospedagem grátis roda um modelo de 8 bilhões de parâmetros.
- **Por que uma classe só para dois provedores?** Porque os dois aceitam o mesmo formato de pedido, o da OpenAI. O código depende da interface `LLM`, e não de um provedor, então trocar de provedor é trocar uma linha do catálogo.
- **Por que separar falha do modelo de interrupção?** Porque só a primeira diz algo sobre o modelo. Um JSON quebrado pesa na escolha; uma cota esgotada só atrasa a medição.
- **Por que a cota decide entre os aptos?** Porque, numa demo grátis, um modelo excelente que aguenta 20 Perguntas por dia serve menos do que um bom que aguenta 500. A qualidade é condição; a capacidade desempata.
- **Por que revisar as contrárias só do escolhido?** Porque a revisão é manual e cara, e só a do escolhido muda a decisão.
- **O que a medição não mostra?** O teto de qualidade de um modelo grande pago, e o comportamento de qualquer modelo da OpenAI.
