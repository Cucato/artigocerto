# LLM da demo: pela regra, o Nemotron 3 Ultra, em caráter provisório; a regra pune a Recusa

> **Rascunho (22/12/2026).** Falta o GLM 5.3, e a revisão das contrárias ainda não foi feita. As seções marcadas com "pendente" mudam quando o GLM rodar. O resto não depende dele.

Na #114, medimos LLMs por API no lugar do qwen3 8B local, seguindo `docs/conceitos/llm-por-api.md`. Pela decisão da #106, o custo é zero: só entram modelos com cota gratuita. Os candidatos são quatro:

- **Gemini 3.5 Flash-Lite**, com 500 chamadas por dia;
- **Gemini 3.8 Flash**, com 20 por dia;
- **Nemotron 3 Ultra** (`:free` no OpenRouter);
- **GLM 5.3** (`:free` no OpenRouter).

Os dois modelos do OpenRouter dividem uma cota de 50 chamadas por dia, que vale para todos os `:free` somados. Cada candidato pede o mínimo de raciocínio que o provedor aceita (ADR 0012):

- `minimal` no Flash-Lite;
- `low` no 3.8 Flash, que não aceita menos;
- raciocínio desligado no Nemotron;
- `minimal` no GLM.

As condições são as da linha de base:
- Indexação 14, a ativa (EmbeddingGemma int8, chunking v1);
- corte de 0,75;
- prompt `base`;
- busca só vetorial, sem reescrita e sem reranker;
- Conjunto da fase 2, com 35 respondíveis e 8 não respondíveis, e fumaça, com 7 e 4.

A linha de base é o qwen3 8B nas execuções de 21/12, nas mesmas condições. Só o LLM muda.

A regra de decisão foi escrita antes de rodar qualquer candidato (seção 14 do conceito). Um candidato é **apto** se, nas 54 Perguntas, Pergunta por Pergunta contra o qwen3:

1. nenhuma Pergunta não respondível termina com Resposta;
2. no Acerto de artigo, ele não perde em mais Perguntas do que ganha;
3. falhas do LLM mais Respostas fora do formato ficam em no máximo 3;
4. a latência do LLM fica abaixo de 20 s no p95, em cada execução.

Entre os aptos, fica o de maior cota diária gratuita. O escolhido passa pela revisão das Respostas com decisivo e só fica se tiver no máximo tantas contrárias quanto o qwen3 (8 de 25). Sem essa revisão, a escolha é provisória.

**Pela regra como foi escrita, o Nemotron 3 Ultra é o único apto até agora e é o escolhido, em caráter provisório:** a revisão das contrárias não foi feita, e o GLM não rodou (pendente). O Flash-Lite cai no item 2, e o 3.8 Flash, no item 4. A medição mostrou dois problemas que a decisão não resolve:
- **A regra pune a Recusa.** As duas Perguntas em que o Flash-Lite "perde" no Acerto são Respostas do qwen3 que citam o artigo certo e dizem o contrário dele. O Flash-Lite recusou as duas.
- **O Nemotron não sustenta uma demo pública.** A cota dele é de 50 chamadas por dia.

## Resultados

| | qwen3 8B (local) | Gemini 3.5 Flash-Lite | Gemini 3.8 Flash | Nemotron 3 Ultra | GLM 5.3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Acerto de artigo, Conjunto / fumaça | 0,86 / 0,86 | 0,83 / 0,86 | — / 0,86 | 0,86 / 0,86 | pendente |
| **Acerto de artigo contra o qwen3, as 54 (item 2)** | — | **ganha 1, perde 2** (p = 1,000) | — | ganha 1, perde 1 (p = 1,000) | pendente |
| Acerto de Dispositivo, Conjunto / fumaça | 0,69 / 0,43 | 0,83 / 0,86 | — / 0,86 | 0,86 / 0,86 | pendente |
| Recusa correta, Conjunto / fumaça (item 1) | 1,00 / 1,00 | 1,00 / 1,00 | — / 1,00 | 1,00 / 1,00 | pendente |
| Recusa indevida, Conjunto / fumaça | 0,03 / 0,14 | 0,11 / 0,14 | — / 0,14 | 0,06 / 0,14 | pendente |
| Falhas do LLM + fora do formato, as 54 (item 3) | 1 | 0 | 0 de 11 | 0 | pendente |
| LLM p50 / p95, Conjunto (s) | 14,2 / 16,5 | 2,9 / 9,0 | — | 3,5 / 6,0 | pendente |
| **LLM p50 / p95, fumaça (s) (item 4)** | 12,5 / 15,3 | 1,4 / 12,9 | 41,5 / **117,9** | 2,8 / 8,4 | pendente |
| Tokens de entrada / saída, média do Conjunto | — | 4.709 / 143 | 4.796 / 162 (fumaça) | 5.032 / 181 | pendente |
| Custo de tabela por Pergunta (US$) | — | 0,0018 | 0,0042 | 0,0017 | pendente |
| Cota gratuita por dia | — | 500 | 20 | 50, somando os `:free` | idem |
| **Apto** | — | **não** (item 2) | **não** (item 4) | **sim** | pendente |

O qwen3 tem uma Resposta fora do formato no Conjunto. O Nemotron, que recebe o esquema no prompt porque a versão grátis não aceita `response_format`, não errou o formato nenhuma vez. A seção 13 do conceito esperava o contrário. O esquema no prompt custa uns 320 tokens de entrada por Pergunta, a diferença entre o Nemotron e o Flash-Lite.

O 3.8 Flash só rodou a fumaça. Com 20 chamadas por dia, o Conjunto leva três dias. Ele já está fora pelo item 4, e a rodada do Conjunto, se for feita, serve só de referência de qualidade.

As rodadas foram em 22/12/2026, entre 15h40 e 16h15 de Brasília (18h40 e 19h15 em UTC, o horário gravado nos resultados). Na cota gratuita, a latência mede a fila daquele horário (seção 9 do conceito).

As tabelas completas estão em [`2026-12-22_comparacao-llm-por-api-conjunto.md`](../../dados/avaliacao/resultados/2026-12-22_comparacao-llm-por-api-conjunto.md) e [`..._fumaca.md`](../../dados/avaliacao/resultados/2026-12-22_comparacao-llm-por-api-fumaca.md).

## Onde os candidatos diferem do qwen3

Os candidatos só mudam o LLM, então a recuperação é idêntica nas 54 Perguntas: mesmo recall@5, mesmo MRR, mesmos Trechos. As diferenças ficam todas no Conjunto. Na fumaça, os quatro LLMs terminam igual ao qwen3 em todas as Perguntas.

| Pergunta | qwen3 | Flash-Lite | Nemotron |
| --- | --- | --- | --- |
| `tenis-que-nao-serviu-na-loja` | cita o art. 49, **contrária**: diz que a loja deve trocar | Recusa | Recusa |
| `fgts-na-justa-causa` | cita o art. 20, **contrária** | Recusa | igual ao qwen3 |
| `vender-as-ferias-inteiras` | cita os arts. 138 e 142, não responde | **acerta** | **acerta** |
| `cpf-na-farmacia-para-propaganda` | erra o artigo (o esperado vem em 18º, fora do prompt) | Recusa | erra o artigo |
| `medida-protetiva-contra-ex-namorado` | erra o artigo (o esperado não vem entre os 20) | Recusa | igual ao qwen3 |
| `carencia-do-auxilio-doenca` | Recusa (o esperado vem em 13º, fora do prompt) | erra o artigo | igual ao qwen3 |

Os vereditos do qwen3 são os da revisão de 19/12, ao lado da execução de 21/12.

## O defeito da regra: o Acerto de artigo conta a contrária como acerto

O Acerto de artigo pergunta só se a Resposta cita o artigo esperado. Ele não sabe se a Resposta diz o que o artigo diz. A Recusa conta como erro. Com isso:

- **As duas "perdas" do Flash-Lite trocam uma Resposta errada por uma Recusa.** Em `tenis-que-nao-serviu-na-loja`, o qwen3 cita o art. 49 do CDC para dizer que a loja física tem de trocar o tênis. O art. 49 dá o direito de arrependimento só na compra fora do estabelecimento, então a Resposta ensina o contrário da lei. Em `fgts-na-justa-causa`, o qwen3 também contraria o decisivo. Nas duas, o Flash-Lite recusou. A única "perda" do Nemotron é a mesma do tênis.
- **Duas das Recusas indevidas novas do Flash-Lite são Perguntas que o qwen3 já errava**, e cujo artigo esperado não estava no prompt: o de `cpf-na-farmacia-para-propaganda` vem em 18º, e o de `medida-protetiva-contra-ex-namorado` não vem entre os 20. Sem o artigo certo, a Recusa é o comportamento correto, como diz o GLOSSARY: "nunca é um erro". O Acerto de artigo conta como erro nos dois casos, então nada muda no placar.
- **No outro sentido, há um caso.** Em `carencia-do-auxilio-doenca`, o Flash-Lite responde citando o art. 59, que não é o esperado, onde o qwen3 recusava.

Somando, o Flash-Lite troca duas contrárias e duas Respostas com o artigo errado por Recusas, conserta uma não-resposta e passa a errar uma Pergunta que o qwen3 recusava. Pelo critério que importa para quem lê, a lei não ser contrariada, isso é melhor que o qwen3, e não pior. A regra o reprova porque o item 2 usa uma métrica que não vê a contrária.

Este ADR **não muda a regra depois de ver os números**. Mudá-la agora tiraria o valor de ela ter sido escrita antes, e com 2 Perguntas contra 1 a evidência é fraca nos dois sentidos (p = 1,000). O que a medição mostra é que, entre LLMs, o Acerto de artigo do Conjunto discrimina pouco, e quando discrimina pode apontar na direção errada:

- **O teto é da recuperação, não do LLM.** Das 5 Perguntas que o qwen3 erra no Conjunto, 4 são de recuperação: o artigo esperado não chega ao prompt. Ali, nenhum LLM acerta sem inventar. Sobra uma Pergunta, `vender-as-ferias-inteiras`, que os dois candidatos consertam.
- **O resto do placar é Recusa.** Ganhar ou perder no Acerto, entre LLMs com a mesma recuperação, passa a medir quem recusa mais.

A métrica que separa os LLMs é a revisão das contrárias, e a regra só a aplica ao escolhido.

## A tensão com a demo

O LLM escolhido pela regra é o que a fase 5 usaria na demo pública. A configuração da API limita cada visitante a 50 Perguntas por dia (`LIMITE_POR_DIA`) e a demo inteira a 1.000 (`TETO_DIARIO_GLOBAL`).

- **Nemotron:** 50 chamadas por dia para a conta inteira, divididas com qualquer outro `:free` (o GLM, por exemplo). Um único visitante usando o limite dele esgota a demo do dia. A fila gratuita do OpenRouter também é compartilhada com o mundo: o GLM passou a tarde e a noite de 22/12 respondendo 429, "temporarily rate-limited upstream".
- **Flash-Lite:** 500 por dia, metade do teto da demo. É o único candidato com cota para uma demo, e a regra o tira por uma Pergunta, num item que, como mostrado acima, conta Recusas como perdas.
- **Fora do custo zero:** o Flash-Lite pago custaria uns US$ 0,0018 por Pergunta, ou US$ 1,77 por dia com o teto de 1.000 cheio. É a conta que a fase 5 precisa (#106).

## Decisão

- **Pela regra, o LLM da demo é o Nemotron 3 Ultra, em caráter provisório.** Ele cumpre os quatro itens, e é o de maior cota entre os aptos, porque é o único apto. O GLM, se for apto, entra no desempate, com a mesma cota (pendente).
- **A escolha é provisória** até a revisão das contrárias do Nemotron. São 24 Respostas pendentes em `revisao.yaml`, e o limite é 8, como o qwen3. A revisão pode ser feita pelo juiz da #113 ou às cegas pelo Luan.
- **O Flash-Lite vai como finalista para a #115**, junto com o Nemotron. A #115 usa o Conjunto de validação, que não foi usado para escolher nada. A regra dela deve ser escrita antes de rodar e contar a contrária como erro: por exemplo, comparar as Respostas que **respeitam** o decisivo, e não as que citam o artigo. Assim o defeito encontrado aqui é corrigido sem reabrir a decisão com números já vistos.
- **A API continua com o qwen3.** Nada muda em produção nesta fase.

## Consequências

- `avaliar --llm <apelido>` e `avaliar --retomar <diretório>` ficam no código. Qualquer medição pode ser refeita com um candidato por API, incluindo a reescrita da Pergunta (ADR 0014), que pedia um LLM que conhecesse o vocabulário da lei.
- O `LLMPorAPI` não entra na API nesta fase. Para ligá-lo na demo, a fase 5 precisa decidir:
  - a cota: gratuita ou paga;
  - o que fazer quando ela acaba no meio do dia: Recusa com aviso, ou volta ao qwen3;
  - o aviso de privacidade, porque a Pergunta sai do PC, e a cota gratuita do Google pode usá-la para treino (seção 10 do conceito).
- **O Acerto de Dispositivo melhora muito com todos os candidatos:** de 0,69 para 0,83 e 0,86 no Conjunto, e de 0,43 para 0,86 na fumaça. Os modelos maiores citam o parágrafo ou o inciso certo, e não só o artigo. Isso não está na regra, mas é a melhora mais clara da medição, e a #115 pode usá-la.
- **A latência cai para um quarto:** p50 de 2,9 a 3,5 s no Conjunto, contra 14,2 s do qwen3, para o Flash-Lite e o Nemotron. O 3.8 Flash é a exceção, com 41,5 s no p50 da fumaça: com raciocínio `low` obrigatório na cota gratuita, ele não serve para uma conversa.

## Limites da medição

- **Nenhum modelo grande pago.** A medição mostra o que o custo zero alcança, não o teto de qualidade. Nenhum modelo da OpenAI entrou, porque a API dela não tem cota gratuita (#106). A linha de base com os aplicativos (#120) dá uma ideia desse teto, fora do pipeline.
- **Uma execução por candidato.** A temperatura é 0, mas a API não garante determinismo: o mesmo pedido pode voltar diferente em outro dia ou em outro servidor do provedor. A latência vale para o horário da medição.
- **A revisão das contrárias não foi feita** para nenhum candidato. As Respostas do Flash-Lite (23 pendentes) e do Nemotron (24) estão em `revisao.md` e `revisao.yaml`, ao lado de cada execução do Conjunto. A linha "Contrárias aos decisivos contra a 1ª coluna" do `comparar` mostra ganhos (2 para o Flash-Lite, 1 para o Nemotron) que são as Recusas da seção anterior, e não Respostas revisadas. Uma Recusa não contraria nada (#73).
- **O Conjunto só detecta diferenças grandes**, como nas ADRs anteriores. Todos os placares contra o qwen3 são indistinguíveis de empate.
- **As cotas e os preços são os de 22/12/2026.** O preço do 3.8 Flash dobra em 01/01/2027. A política de cotas do OpenRouter e do Google muda sem aviso.
