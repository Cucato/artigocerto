# ArtigoCerto

Responde perguntas em linguagem natural sobre a legislação federal brasileira citando o dispositivo exato e a fonte oficial.

## Linguagem

### Normas

**Norma**:
Ato normativo federal que o ArtigoCerto conhece (Constituição, lei, lei complementar, decreto-lei, decreto), identificado pela sua URN LexML.
_Evitar_: lei (como termo genérico), legislação, documento

**Acervo**:
O conjunto de Normas que o ArtigoCerto conhece e sobre as quais pode responder.
_Evitar_: base, corpus, base de conhecimento

**Assunto**:
O tema do dia a dia em que uma Norma se encaixa para quem pergunta (consumo, trabalho e previdência, moradia e família, saúde, direitos de grupos, trânsito, internet e dados, acesso à Justiça). Cada Norma tem um só, vindo do manifesto, e a página do Acervo agrupa as Normas por ele. Não confundir com a Pergunta "fora do assunto" (ver Tipo de pergunta).
_Evitar_: categoria, área do direito, ramo

**Tipo de norma**:
A espécie da Norma (constituição, lei, lei complementar, decreto-lei, decreto). "Lei" só nomeia uma Norma cujo tipo é lei.
_Evitar_: categoria, classe

**Nome oficial**:
Como a fonte oficial identifica a Norma (ex.: "Lei nº 8.078, de 11 de setembro de 1990"). Citações usam o nome oficial, nunca o apelido.
_Evitar_: título

**Apelido**:
Nome popular da Norma (ex.: "CDC", "Lei do SAC"), usado apenas na interface para ajudar o usuário a reconhecê-la.
_Evitar_: nome curto, alias

**Dispositivo**:
Unidade da estrutura de uma Norma (artigo, parágrafo, inciso, alínea, item), identificada por um rótulo oficial como "art. 49, parágrafo único".
_Evitar_: cláusula, item (como termo genérico), chunk

**Situação**:
Se um Dispositivo está vigente, revogado ou vetado hoje. Só Dispositivos vigentes podem ser encontrados pela busca.
_Evitar_: status, vigência (sozinha)

**Texto vigente**:
A redação de um Dispositivo em vigor hoje, sem as notas de alteração. O ArtigoCerto não responde sobre redações passadas.
_Evitar_: texto atual, texto compilado

**Nota de alteração**:
Anotação da fonte oficial dizendo qual Norma incluiu, alterou ou revogou um Dispositivo (ex.: "Redação dada pela Lei nº 14.181, de 2021").
_Evitar_: observação, histórico

**Correção de fonte**:
Ajuste curado à mão na Situação ou no Texto vigente de Dispositivos quando a fonte oficial ainda não refletiu uma alteração, sempre registrando a Norma que causou a mudança e a referência consultada.
_Evitar_: patch, override, errata

**Divergência**:
Diferença, apontada por comparação com outra fonte oficial, entre o que o ArtigoCerto tem e o que essa fonte publica para um Dispositivo. Só vira Correção de fonte depois de revisada.
_Evitar_: inconsistência, erro de fonte

### Busca e resposta

**Indexação**:
Um conjunto completo de Trechos do Acervo produzido com um modelo de embedding e uma estratégia de chunking específicos. Várias Indexações podem coexistir para comparação; só uma responde às Perguntas.
_Evitar_: índice (reservado ao índice do banco), versão do índice, coleção

**Trecho**:
Texto de um ou mais Dispositivos recortado e indexado para a busca por similaridade; é o que a busca devolve.
_Evitar_: pedaço, bloco, documento, chunk (fora de conversa técnica)

**Citação**:
Referência a um artigo de uma Norma que acompanha a resposta, podendo destacar Dispositivos internos dele (ex.: "CF, art. 5º, inciso LXVIII"): nome oficial da Norma, rótulos, texto e link da fonte oficial. Sempre aponta para Dispositivos que existem, nunca para um Trecho.
_Evitar_: referência, fonte (sozinha)

**Pergunta**:
O que a pessoa escreve em linguagem natural sobre a legislação federal.
_Evitar_: consulta, query, prompt

**Consulta reescrita**:
O texto que o LLM escreve a partir da Pergunta, só para a busca: a dúvida sem a história, com as palavras da lei (#108, uma opção do `avaliar`). Nunca substitui a Pergunta: a pessoa e o prompt da Resposta continuam vendo a Pergunta original, e o corte de similaridade mede a distância até ela. É o único uso de "consulta" no domínio, sempre com "reescrita".
_Evitar_: nova Pergunta, Pergunta limpa, query

**Resposta**:
Texto curto em linguagem simples que responde a uma Pergunta apoiado em pelo menos uma Citação válida.
_Evitar_: parecer, orientação, consultoria

**Recusa**:
O que o ArtigoCerto devolve quando não há Citação válida para a Pergunta, em vez de uma Resposta. Nunca é um erro: é o comportamento correto quando falta base.
_Evitar_: erro, falha, resposta vazia

**Bloqueio**:
O que o ArtigoCerto devolve quando não pode processar a Pergunta agora (limite de uso estourado, verificação anti-robô recusada ou Pergunta longa demais). Não diz nada sobre a base nas Normas; isso é a Recusa.
_Evitar_: erro, recusa (para este caso), rate limit

**Canais de ajuda**:
Bloco fixo com o Ligue 180 e o 190 que a tela mostra quando algum Trecho recuperado é da Lei Maria da Penha, seja Resposta ou Recusa. O texto é escrito no front e conferido no gov.br, nunca gerado pelo LLM.
_Evitar_: aviso, alerta, disclaimer

**Contribuição**:
Pergunta que a pessoa autorizou explicitamente guardar, sem identificação e por prazo limitado, para melhorar o ArtigoCerto. Sem essa autorização, nenhuma Pergunta é guardada.
_Evitar_: log de perguntas, histórico, feedback

### Avaliação

**Conjunto de avaliação**:
Lista versionada de Perguntas escritas na linguagem de quem pergunta, cada uma com seu tipo e, quando respondível, os artigos esperados; mede a qualidade do ArtigoCerto com números.
_Evitar_: benchmark, dataset de teste, gabarito

**Tipo de pergunta**:
Classificação de uma Pergunta do Conjunto de avaliação: respondível, fora do assunto, não federal, norma não ingerida ou manipulação. Só as respondíveis devem gerar Resposta; as demais devem gerar Recusa.
_Evitar_: categoria, label

**Dispositivo decisivo**:
Dispositivo marcado numa Pergunta respondível do Conjunto de avaliação porque, se a Resposta o ignora, ela diz o contrário da lei: em geral, a proibição, o limite ou a exceção que contraria o que a pessoa espera (#44).
_Evitar_: dispositivo crítico, pegadinha

**Caso difícil**:
Marca de uma Pergunta respondível do Conjunto de avaliação que exercita um defeito conhecido da busca: a história que desvia do assunto ou a palavra leiga no lugar da palavra da lei (#46).
_Evitar_: pergunta difícil, edge case

**LLM juiz**:
Um LLM que lê a Pergunta, a Resposta e o texto dos Dispositivos decisivos e propõe o veredito da revisão (respeita, contraria, não responde), com uma justificativa (#113). Grava os vereditos num arquivo próprio, `juiz.yaml`; quando uma pessoa deu um veredito no `revisao.yaml`, o dela prevalece. Só vira métrica se concordar o bastante com a pessoa (docs/conceitos/llm-juiz.md).
_Evitar_: avaliador automático, juiz (sozinho, fora da avaliação)

**Perguntas de fumaça**:
Conjunto de avaliação pequeno e fixo, num arquivo próprio (`dados/avaliacao/fumaca.yaml`): as 10 Perguntas da fase 1, com o mesmo texto e o mesmo id, mais uma da fase 2. É a única comparação direta entre as fases, porque o Conjunto de cada fase muda junto com o Acervo.
_Evitar_: smoke test, conjunto da fase 1
