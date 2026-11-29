# API oficial e preço por token: Gemini, Kimi, Claude, GLM e Qwen

Consulta feita em 21 de novembro de 2026. Fontes: páginas oficiais de preço, documentação oficial de API e documentação oficial do LiteLLM. Esta nota não escolhe fornecedor.

Os preços abaixo são os que a página do próprio fornecedor publica. Quando a página mostra cache, lote ou outra região, isso fica dito à parte. Preço copiado de blog, de tabela do LiteLLM ou de estimativa anterior do projeto não entra como preço.

## Resposta curta

Os cinco candidatos têm, nesta data, API oficial e preço por token publicado pelo próprio fornecedor:

| Candidato | API oficial | Preço por token publicado | Provedor na documentação do LiteLLM |
| :--- | :--- | :--- | :--- |
| Gemini | Sim. Gemini Developer API | Sim | Sim. Prefixo `gemini/` |
| Kimi | Sim. Kimi API Platform | Sim | Sim. Prefixo `moonshot/` |
| Claude (a API, não o Claude Code) | Sim. Claude API | Sim | Sim. Prefixo `anthropic/` |
| GLM | Sim. Z.AI | Sim | Sim. Prefixo `zai/` |
| Qwen | Sim. Alibaba Cloud Model Studio / DashScope | Sim | Sim. Prefixo `dashscope/` |

O que a documentação do LiteLLM mostra, e o que ela não nomeia:

- As cinco páginas dizem que o LiteLLM chama aquele provedor. Quatro delas dizem que aceitam todos os modelos do provedor, com o prefixo acima. A página da Anthropic diz "LiteLLM supports all anthropic models".
- O identificador que o fornecedor apresenta hoje como modelo principal **não aparece** na tabela de exemplos do LiteLLM em quatro casos: `gemini-4-carbon`, `kimi-k3.1-pro`, `glm-5.3` e `qwen4-max`.
- No Claude, a página do LiteLLM lista exemplos como `claude-opus-5` e `claude-sonnet-5`, e tem o alias `anthropic/claude-fable-latest`. O identificador `claude-fable-5-2` não está na lista de modelos dessa página.

Nenhuma chamada real foi feita. "A documentação diz que aceita todos" e "a tabela nomeia este id" são fatos diferentes, e os dois ficam separados nas seções abaixo.

## Gemini

Página de preço lida: [Gemini Developer API pricing](https://ai.google.dev/gemini-api/docs/pricing). A página não mostra data de atualização. Os prazos de preço estão dentro das células.

O que a página chama de modelo mais capaz: **Gemini 4 Carbon**, id `gemini-4-carbon`. A frase da página é "Our most capable reasoning model". O preço é por 1 milhão de tokens, em dólar, no nível pago (Paid Tier). A saída inclui os tokens de raciocínio ("thinking tokens").

| | Até 30 de novembro de 2026 | A partir de 1 de dezembro de 2026 |
| :--- | :--- | :--- |
| Entrada | US$ 2,00 | US$ 4,00 |
| Saída | US$ 10,00 | US$ 20,00 |

Hoje é 21 de novembro de 2026, então o preço publicado que está em vigor nesta data é US$ 2 / US$ 10. O preço de US$ 4 / US$ 20 é o que a mesma célula agenda para 1º de dezembro. A página diz que o Gemini 4 Carbon não está no nível gratuito ("not available on the Free tier"). No nível pago, a linha "Used to improve our products" está como "No".

A mesma página também publica estes ids que aparecem em `IDEIA_ROUTER_LLM.md`. Eles estão na página oficial. Esta nota não usa o arquivo do projeto como fonte do preço.

| Id na página oficial | O que a página diz | Entrada / saída, por 1 milhão de tokens |
| :--- | :--- | :--- |
| `gemini-4-hydrogen` | Modelo com nível gratuito | Pago: US$ 1,50 / US$ 7,50. Nível gratuito: sem cobrança de entrada e saída |
| `gemini-3.8-flash` | "Our most intelligent Flash model" | Pago: US$ 0,75 / US$ 3,75 até 31 de dezembro de 2026; US$ 1,50 / US$ 7,50 a partir de 1º de janeiro de 2027. Nível gratuito: sem cobrança |
| `gemini-3.1-flash-lite` | "A cost-efficient model" | Pago: entrada US$ 0,25 (texto, imagem, vídeo) e US$ 0,50 (áudio); saída US$ 1,50. Nível gratuito: sem cobrança |
| `gemini-decision-1` | Modelo da Decisions API, não um modelo de chat. A página diz que a saída gera zero tokens | Entrada US$ 0,10. Saída: "Not applicable (0 output tokens)" |

Nos modelos com nível gratuito, a mesma tabela marca "Used to improve our products" como "Yes" no gratuito e "No" no pago. Isso vale para hydrogen, 3.8 Flash, 3.1 Flash-Lite e Decision 1. A página também diz, nas notas finais, que o uso do Google AI Studio é gratuito nas regiões disponíveis. Isso é uma frase sobre o AI Studio, separada da tabela da API.

LiteLLM: [Gemini - Google AI Studio](https://docs.litellm.ai/docs/providers/gemini). A página diz que o prefixo é `gemini/`, que a chave é `GEMINI_API_KEY`, e que o endpoint do provedor é `https://generativelanguage.googleapis.com`. Na seção "Chat Models" a frase é "We support ALL Gemini models, just set `model=gemini/` as a prefix". Os exemplos de chat dessa página usam `gemini/gemini-3.8-flash`. A tabela enumerada de chat não inclui `gemini-4-carbon`. `gemini-4-argon` aparece numa nota de mapa de custo sobre `supports_continuation`, não como o exemplo de chat. `gemini-decision-1` aparece num exemplo do endpoint `/v1/decisions` do proxy, não como o modelo de chat.

O que não foi verificado no Gemini:

- A página de preço não mostra uma data "atualizado em".
- Não foi encontrada, nesta leitura, uma frase que diga o tamanho da janela de contexto do `gemini-4-carbon`. A frase publicada é outra: geração longa ("long-decode") de até 1 milhão de tokens. Não transformei isso em janela de contexto.
- Não testei se o proxy aceita `gemini/gemini-4-carbon` só porque a página diz "ALL Gemini models".
- Não conferi se a assinatura do aplicativo Gemini dá crédito ou chave de API.

Em 29/11/2026 uma chamada direta, fora do LiteLLM, usou `GEMINI_API_KEY` em `https://generativelanguage.googleapis.com/v1beta/models/gemini-4-carbon:generateContent`. O Google aceitou a chave. A resposta foi HTTP 429: a cota do nível gratuito está em 0 para pedidos e para tokens de entrada. O valor da chave não está nesta nota. Mais tarde no mesmo dia, depois de crédito no projeto dessa chave, a mesma chamada devolveu HTTP 200. O corpo trouxe `modelVersion` `gemini-4-carbon` e `serviceTier` `standard`, com o texto `ok`.

## Kimi

Páginas lidas: [Kimi API Platform](https://platform.kimi.ai/) (preço na ficha dos modelos), [Model List](https://platform.kimi.ai/docs/models) e [Model Inference Pricing](https://platform.kimi.ai/docs/pricing/chat). Nenhuma dessas três páginas mostrou data de atualização.

O que o site chama de modelo principal: **Kimi K3.1 Pro**, id `kimi-k3.1-pro`. A lista de modelos diz: "Kimi's most capable flagship to date", com entendimento visual nativo e janela de 1 milhão de tokens. A página de preço diz que todos os modelos da série K3 têm janela de 1.048.576 tokens.

Preço na ficha da página inicial, por 1 milhão de tokens (MTok):

| Modelo na ficha | Entrada | Saída | Cache write | Cache hit |
| :--- | :--- | :--- | :--- | :--- |
| K3.1 Pro | US$ 2,00 | US$ 10,00 | US$ 2,00 | US$ 0,20 |
| K3.1 Pro Highspeed | US$ 4,00 | US$ 20,00 | US$ 4,00 | US$ 0,20 |
| K3 | US$ 3,00 | US$ 15,00 | US$ 3,00 | US$ 0,30 |

A página de preço, em texto, confirma o que a tabela numérica da mesma página não trouxe na extração: a API cobra por uso, sem assinatura; a série K3 cobra escrita de cache à parte, com TTL de 5 minutos e de 1 hora; `kimi-k3.1-pro` e `kimi-k3` têm Batch API a 60% do preço padrão. A extração em markdown dessa página de preço **não incluiu a tabela com os dólares**. Os números da tabela acima vêm da ficha na página inicial oficial, não dessa página de preço. Não inventei o preço da escrita de cache de 1 hora do K3.1 Pro: a ficha mostra um único "Cache Write", e a página de preço não entregou a tabela por TTL.

A API está documentada no guia [Kimi K3.1 Pro](https://platform.kimi.ai/docs/guide/kimi-k3-1-pro-quickstart): `POST https://api.moonshot.ai/v1/chat/completions`, com `"model": "kimi-k3.1-pro"`. A página de preço diz que essa cobrança é diferente da assinatura Kimi e do Kimi Code.

LiteLLM: [Moonshot AI](https://docs.litellm.ai/docs/providers/moonshot). A página diz que o prefixo é `moonshot/`, que a base implementada é `https://api.moonshot.ai/`, e que "We support ALL Moonshot AI models". Os exemplos nomeados são `moonshot/moonshot-v1-8k`, `moonshot-v1-32k`, `moonshot-v1-128k` e, em visão, `moonshot/kimi-k2.5`. Há o alias `moonshot/kimi-latest`, descrito só como família "Kimi". O id `kimi-k3.1-pro` não aparece nessa página. Na lista oficial da Kimi, `moonshot-v1-8k`, `kimi-k2.5` e `kimi-latest` estão na tabela "Deprecated Models" ([Model List](https://platform.kimi.ai/docs/models)). A página do LiteLLM ainda aponta o link `https://platform.moonshot.ai/`. Essa URL não foi a fonte do preço desta nota.

O que não foi verificado na Kimi:

- A tabela numérica dentro de `https://platform.kimi.ai/docs/pricing/chat` não veio na leitura. O preço citado é o da página inicial.
- O preço de cache write com TTL de 1 hora do `kimi-k3.1-pro`.
- Se `moonshot/kimi-latest` aponta hoje para `kimi-k3.1-pro`. A página do LiteLLM não diz o id de destino.
- Se uma chamada com o prefixo `moonshot/` e o id `kimi-k3.1-pro` funciona. A frase "ALL Moonshot AI models" está na página; o id novo não está nos exemplos.
- Preço de uma API só da China (`api.moonshot.cn`), se for diferente. O LiteLLM documenta essa base como alternativa. A Kimi, no guia lido, usa `api.moonshot.ai`.

## Claude (a API)

Páginas lidas: [Pricing da Claude Platform](https://platform.claude.com/docs/en/about-claude/pricing) e [Claude Platform release notes](https://platform.claude.com/docs/en/release-notes/overview). A página de preço não mostrou uma data "atualizado em". O lançamento do modelo está datado nas release notes.

O que a API publica como modelo de raciocínio exigente: **Claude Fable 5.2**, id `claude-fable-5-2`. As release notes de 9 de novembro de 2026 dizem que ele foi lançado "for demanding reasoning and long-horizon agentic work", na Claude API, com janela de 1 milhão de tokens, saída máxima de 128 mil tokens, e preço de US$ 8 por milhão de tokens de entrada e US$ 40 por milhão de tokens de saída. A tabela da página de preço repete esse par: Claude Fable 5.2, base input US$ 8 / MTok, output US$ 40 / MTok. MTok, na mesma página, significa 1 milhão de tokens.

A página de preço também lista Claude Mythos 5.2 com os mesmos US$ 8 / US$ 40, marcado como disponibilidade limitada. Não tratei Mythos como o modelo aberto a qualquer chave.

A página de planos do produto Claude, [anthropic.com/pricing](https://www.anthropic.com/pricing), chama Fable de "our top model" na pergunta sobre Max e Ultra. Essa frase é do plano de chat, não da tabela da API, e não diz "Fable 5.2". Os planos dessa página são assinatura (Free, Pro, Max, Ultra), com Claude Code incluso nos planos pagos. Isso é outro produto, tratado na seção própria abaixo.

A mesma tabela da API publica outros preços de entrada e saída. Não são o modelo que as release notes apresentam para raciocínio exigente. Ficam aqui só para não misturar com o Fable 5.2:

| Modelo na tabela da API | Entrada | Saída |
| :--- | :--- | :--- |
| Claude Opus 5.5 | US$ 4 / MTok | US$ 20 / MTok |
| Claude Sonnet 5.5 | US$ 2 / MTok | US$ 10 / MTok |
| Claude Haiku 5.5, prompt até 100.000 tokens | US$ 0,10 / MTok | US$ 0,50 / MTok |
| Claude Haiku 5.5, prompt acima de 100.000 tokens | US$ 0,50 / MTok | US$ 2,50 / MTok |

A página também publica cache, fast mode e lote. Fast mode do Fable 5.2, na mesma página, é US$ 16 / US$ 80 por MTok. Não substitui o preço base.

LiteLLM: [Anthropic](https://docs.litellm.ai/docs/providers/anthropic). A primeira frase é "LiteLLM supports all anthropic models". O prefixo é `anthropic/`. O endpoint indicado é `https://api.anthropic.com`. Os endpoints suportados listados são `/chat/completions` e `/v1/messages` (passthrough). A lista do topo da página inclui `claude-haiku-5-5`, `claude-sonnet-5` e `claude-opus-5`. Não inclui `claude-fable-5-2`. Os exemplos de chamada usam `claude-opus-5` e `claude-sonnet-5`. Existe o alias `anthropic/claude-fable-latest`, com a família "Claude Fable". A página não diz qual id esse alias envia hoje.

O que não foi verificado no Claude:

- A página [Models overview](https://platform.claude.com/docs/en/models/overview) respondeu HTTP 503 nesta consulta. Não usei o resumo de busca dessa URL como fonte.
- Se `anthropic/claude-fable-latest` aponta para `claude-fable-5-2`.
- Se o proxy aceita `anthropic/claude-fable-5-2`. A frase "all anthropic models" está na página; o id não está na lista.
- Descontos de contrato. A página de planos diz que a API enterprise pode ter desconto e que a Anthropic não publica a taxa do desconto.

## GLM

Páginas lidas: [Pricing da Z.AI](https://docs.z.ai/guides/overview/pricing), [GLM-5.3](https://docs.z.ai/guides/llm/glm-5.3) e [Chat Completion](https://docs.z.ai/api-reference/llm/chat-completion). Nenhuma mostrou data de atualização.

O que a Z.AI chama de modelo principal: **GLM-5.3**, id `glm-5.3`. A página do modelo diz "Z.ai's latest flagship model". A referência de Chat Completion descreve "GLM-5.3, GLM-5.2, GLM-5.1" como "the latest flagship model series" e usa `glm-5.3` no exemplo. A página do modelo diz que a entrada atual é só texto, com janela de 1 milhão de tokens e saída máxima de 128 mil tokens.

Preço na página de pricing, por 1 milhão de tokens, em dólar:

| Modelo | Entrada | Entrada em cache | Saída |
| :--- | :--- | :--- | :--- |
| GLM-5.3 | US$ 1,4 | US$ 0,26 | US$ 4,4 |
| GLM-5.3-Flash | US$ 0,15 | US$ 0,03 | US$ 0,50 |
| GLM-5.3-FlashX | US$ 0,37 | US$ 0,075 | US$ 1,25 |

O armazenamento de cache desses três está como "Limited-time Free". A mesma página também lista GLM-5.2 e GLM-5.1 a US$ 1,4 / US$ 4,4, e GLM-4.7 a US$ 0,6 / US$ 2,2. GLM-4.7-Flash e GLM-4.5-Flash estão como gratuitos.

A página do GLM-5.3 mostra mais de uma base. A tabela de protocolos lista Chat Completion em `https://api.z.ai/api/coding/paas/v4`. O exemplo em curl, na mesma página, envia `POST https://api.z.ai/api/paas/v4/chat/completions` com `"model": "glm-5.3"`. Há ainda `https://api.z.ai/api/v1` (Response) e `https://api.z.ai/api/anthropic` (Messages). Não escolhi qual URL vale para uma chave nova: a página oficial mostra as duas formas de Chat Completion.

LiteLLM: [Z.AI (Zhipu AI)](https://docs.litellm.ai/docs/providers/zai). A página diz que o prefixo é `zai/` e que "We support ALL Z.AI GLM models". A tabela chama `glm-4.7` de "Latest flagship, 200K context". `glm-5.3` não está nessa tabela nem na tabela de preços do próprio LiteLLM. O alias `zai/glm-latest` está como família "GLM", sem o id de destino. A tabela de preço do LiteLLM para `glm-4.7` (US$ 0,60 / US$ 2,20) coincide com a página da Z.AI para esse modelo antigo. Não usei a tabela do LiteLLM como preço do GLM-5.3.

O que não foi verificado no GLM:

- Qual das duas URLs de Chat Completion a página quer para uma conta sem GLM Coding Plan.
- A página em yuan `https://open.bigmodel.cn/pricing` apareceu na busca, com trechos em renminbi. Não foi lida por completo. Os preços em yuan não entram nesta nota.
- Se `zai/glm-latest` aponta para `glm-5.3`.
- Se o proxy aceita `zai/glm-5.3`. A frase "ALL Z.AI GLM models" está na página; o id não está na tabela, que ainda chama o 4.7 de flagship mais recente.

## Qwen

Páginas lidas: [Model Invocation Pricing](https://www.alibabacloud.com/help/en/model-studio/model-pricing), com "Last Updated: Nov 21, 2026", e [DashScope API Reference](https://docs.modelstudio.console.alibabacloud.com/en/model-studio/qwen-api-via-dashscope).

A página de preço não usa, no trecho lido, as palavras "flagship" ou "most capable" para um id. A seção se chama "Text Generation - Qwen" e, dentro dela, "Qwen Max". O primeiro id da tabela de Singapura é `qwen4-max`. Outros ids Max na mesma tabela têm preço unitário maior. Posição na tabela não foi tratada como prova de que este é o modelo mais forte.

Preço publicado para `qwen4-max`, por 1 milhão de tokens. A coluna de saída da página é "Chain-of-thought + response". A faixa de entrada da linha é `0 < Token ≤ 1M`. Modo: "Non-thinking and thinking modes".

| Região na página | Entrada | Saída |
| :--- | :--- | :--- |
| Singapore, escopo International | US$ 1,5 | US$ 4,5 |
| China (Beijing) | US$ 1,413 | US$ 4,24 |

A mesma página repete `qwen4-max` em outras regiões, com um desses dois pares. Cota gratuita anotada na linha de Singapura: 1 milhão de tokens, válida por 90 dias a partir da ativação do Model Studio, do lançamento do modelo ou da aprovação, o que for mais tarde. A nota da seção diz que essa cota gratuita vale só em Singapura. A página avisa que mostra o preço original e que promoções ficam no console.

Na mesma tabela de Singapura, só para não colar o preço errado num id parecido: `qwen3.8-max` está a US$ 2 / US$ 6, e `qwen3.7-max` a US$ 2,5 / US$ 7,5, também na faixa até 1 milhão de tokens de entrada.

A referência da API diz: "You can call Qwen models using the DashScope API". O exemplo de texto usa um endereço com o workspace em `ap-southeast-1`. O campo `model` diz que os modelos Qwen comerciais e abertos são aceitos, e manda ver a lista de modelos para o nome e o preço. Os exemplos de URL dessa página citam `qwen-plus` e `qwen3.7-plus`. `qwen4-max` não apareceu nesses exemplos. Ele aparece como id de cobrança na página de preço de invocação.

LiteLLM: [Dashscope API (Qwen models)](https://docs.litellm.ai/docs/providers/dashscope). A página diz "We support ALL Qwen models (from Alibaba Cloud)", com prefixo `dashscope/`. Também diz que a plataforma se chama QwenCloud fora da China continental e Qianwen AI Platform na China continental, e aponta os prefixos `qwencloud/` e `qwen_ai_platform/`. A tabela "All supported Models" lista `qwen-max`, `qwen-max-latest`, `qwen-plus`, `qwen-turbo` e modelos Qwen3. Não lista `qwen4-max`. O alias `dashscope/qwen-max-latest` está como família "Qwen Max". A página não diz que esse alias é `qwen4-max`. As bases que o LiteLLM publica são `https://dashscope-intl.aliyuncs.com/compatible-mode/v1` (internacional) e `https://dashscope.aliyuncs.com/compatible-mode/v1` (China/Pequim). Essas duas URLs estão na página do LiteLLM. Não as encontrei na referência DashScope lida acima, que usa outro host, com workspace.

O que não foi verificado no Qwen:

- Uma frase oficial, na página de preço, que chame `qwen4-max` de modelo mais forte.
- O exemplo de chamada da referência DashScope com o id `qwen4-max`.
- Se `dashscope/qwen-max-latest` envia `qwen4-max`.
- Se o proxy aceita `dashscope/qwen4-max`. A frase "ALL Qwen models" está na página; o id não está na tabela.
- Promoções do console. A página de preço diz que não as mostra.

## Claude Code e Codex

São outro tipo de produto: cada um traz a própria interface de agente de programação. Não são, nas páginas oficiais lidas, um id de chat com preço por token para um proxy encaminhar "o resto" das mensagens.

**Claude Code.** A visão geral oficial diz: "Claude Code is an agentic coding tool that reads your codebase, edits files, runs commands, and integrates with your development tools. Available in your terminal, IDE, desktop app, and browser." A mesma página descreve terminal, extensão de IDE, aplicativo desktop e web em `claude.ai/code`, e diz que a maior parte das superfícies pede assinatura Claude ou conta do Anthropic Console. Fonte: [Overview](https://code.claude.com/docs/en/overview). Na página de planos, Claude Code entra nos planos pagos e divide o limite de uso com o chat; a mesma página separa isso do crédito de API ([anthropic.com/pricing](https://www.anthropic.com/pricing)). O preço por token citado na seção Claude desta nota é o da Claude API (`claude-fable-5-2` e os outros ids da tabela). Não há, nas páginas lidas, um preço por token de um modelo chamado "Claude Code".

**Codex.** A página oficial diz: "Use Codex across ChatGPT, your editor, and the terminal, all connected by your ChatGPT account." Também diz "Codex is included in your ChatGPT plan" e "Now available in the ChatGPT app." Os preços nessa página são de plano: Plus US$ 20, Pro US$ 100, Business US$ 20. Não são preço por token de um modelo de chat. Fonte: [Codex](https://openai.com/codex/).

## Afirmações que esta nota não faz

A fonte oficial não estava na página lida, ou a página dizia outra coisa. Por isso estas frases não entram como fato:

1. Que um dos cinco é o melhor modelo para o projeto. A nota não escolhe.
2. Que o LiteLLM já chama, na prática, `gemini-4-carbon`, `kimi-k3.1-pro`, `glm-5.3` ou `qwen4-max`. A documentação diz que aceita todos os modelos do provedor. A tabela de exemplos não nomeia esses quatro ids.
3. Que `anthropic/claude-fable-latest`, `moonshot/kimi-latest`, `zai/glm-latest` ou `dashscope/qwen-max-latest` apontam para o id principal de hoje. A página do LiteLLM não publica o destino.
4. Que `gemini-4-carbon` tem janela de contexto de 1 milhão de tokens. A página de preço fala em geração longa de até 1 milhão de tokens, não em janela de contexto.
5. O preço de escrita de cache de 1 hora do `kimi-k3.1-pro`. A ficha oficial mostra um "Cache Write" de US$ 2. A tabela por TTL não veio na extração da página de preço.
6. Os preços em yuan de `https://open.bigmodel.cn/pricing`. A busca devolveu trechos. A página não foi lida por completo.
7. Qual URL de Chat Completion do GLM-5.3 vale para uma chave comum. A página do modelo mostra `https://api.z.ai/api/coding/paas/v4` na tabela e `https://api.z.ai/api/paas/v4/chat/completions` no curl.
8. Que `qwen4-max` é o modelo mais forte da Qwen. A página de preço não diz isso. Ela lista o id em "Qwen Max", e outros ids Max têm preço unitário diferente.
9. Um preço por token do Claude Code ou do Codex. As páginas oficiais descrevem agente com interface própria e, no Codex, preço de plano do ChatGPT. O preço por token do Claude nesta nota é o da Claude API.
10. Que a assinatura do aplicativo Gemini inclui chave ou crédito de API. A página de preço da API separa nível gratuito, nível pago e AI Studio. Não li uma página que ligue a assinatura do app à chave.
11. Qualquer preço vindo de blog, de comparativo de terceiros, do mapa de custo do LiteLLM, ou das contas antigas do projeto. O mapa de custo do LiteLLM para GLM para em `glm-4.7`. Não foi usado como preço do GLM-5.3.
12. Que a primeira chamada de 29/11/2026 ao `gemini-4-carbon` tenha gerado texto. A chave foi aceita e a resposta foi HTTP 429, cota do nível gratuito em 0. O proxy LiteLLM não entrou nessa chamada. A chamada seguinte, no mesmo dia e depois do crédito, devolveu HTTP 200 e o texto `ok`.
