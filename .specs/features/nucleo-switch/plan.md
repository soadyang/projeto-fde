# Núcleo do Chat Corporativo com Switch

**Approved**: 2026-11-29 - user: "eu aprovo o plano"
**Settled mid-build:** none
**Review:** sent at 3d2de55
**Fix pass:** done - PDF sem palavra-chave segue na rota forte; "compareço" fica na simples; q20 voltou a ser rota forte; o teste da medição olha data/switch.db. Canais do Open WebUI e o atalho "### Task:" não mudaram.

## Problem

Hoje uma empresa fictícia de 200 colaboradores paga licenças individuais de IA (US$ 20 a US$ 30 por usuário/mês, preço de tabela) sem visibilidade nem controle de uso por setor, e o protótipo ainda não existe para a entrega de 04/12/2026 (núcleo) e a tag de 12/12/2026 avaliada pela banca em 15/12/2026. Nenhum número foi medido ainda: não há medição do conjunto de perguntas no modelo forte versus pelo switch, não há ponto de empate calculado contra as licenças e não há demonstração de uso real com registro sem conteúdo e página de uso do administrador.

Quando esta entrega entrar, qualquer pessoa do elenco pergunta no Open WebUI dentro do seu setor com roteamento determinístico entre máquina local (rota de número e rota simples) e modelo de fora pago por uso (rota forte), o administrador enxerga tokens e custo reais por pessoa e por setor junto da frase de segurança, e o autor consegue rodar o conjunto de ~20 perguntas nas duas passagens para apresentar à banca o comparativo de custo, a referência de qualidade da rota simples e a faixa do ponto de empate.

## Shape

Reutiliza integralmente o Open WebUI como interface de chat (sem RAG), o LiteLLM como gateway OpenAI-compatível e o Ollama como executor local, sem duplicar UI de chat nem clientes de provedores. Todas as regras que mudam resultado — detecção de CPF/CNPJ formatado na mensagem/anexo/histórico, classificação de pedido curto e direto, autorização por setor, validação de PDF de texto, cálculo de custo pela tabela oficial, agregações da página de uso e cálculo do ponto de empate — rodam em módulos Python puros do pacote `switch/` cobertos diretamente por `pytest`, antes de qualquer chamada ao LiteLLM.

1. Pergunta ou anexo entra pelo Open WebUI (`open-webui`, door 1) -> para anexos, Open WebUI chama `PUT /process` em `switch.api` (door 1) -> `switch.pdf` (new) valida PDF com camada de texto e extrai o texto, ou recusa e grava `"anexo recusado"` em `switch.store` (door 2)
2. Mensagem de chat entra em `POST /v1/chat/completions` em `switch.api` (door 1) com `X-OpenWebUI-User-Email` e `model` indicando o setor -> `switch.auth` (new) verifica elenco e permissão do setor em `switch.store` (door 2); se negado (ou se for o administrador), recusa antes do LLM e grava `"entrada recusada"` sem texto
3. `switch.router` (new) inspeciona a mensagem atual, o texto extraído de anexo e os turnos anteriores da conversa para decidir a rota (`numero`, `simples` ou `forte`) e o motivo numa frase, sem segunda chamada a LLM
4. `switch.gateway` (new) encaminha a chamada ao `litellm` (door 1), que despacha `numero` e `simples` para `ollama` (`qwen2.5:7b`, door 4) e `forte` para Gemini (`gemini/gemini-4-carbon`, door 4)
5. `switch.pricing` (new) calcula o custo pelos tokens reais retornados pelo `litellm` usando a tabela oficial versionada (door 4); `switch.store` (door 2) grava o evento de turno sem texto; `switch.api` devolve a resposta com rodapé de rota, motivo, modelo e tokens para o Open WebUI
6. Administrador acessa `GET /uso` (que lê `GET /api/uso`) em `switch.api` (door 1) -> `switch.usage` (new) agrega tokens, custo e turnos por setor, por pessoa e por modelo a partir de `switch.store` (door 2) e renderiza a página com a frase de segurança
7. Autor executa `python -m switch.medicao` (`switch.measurement`, new) sobre o conjunto fixo de ~20 perguntas -> chama `switch.router`, `switch.gateway` e `switch.pricing` em duas passagens (tudo forte vs pelo switch) sem gravar em `switch.store`, gera o relatório de custos/respostas e calcula o ponto de empate em `switch.breakeven` (new)

```mermaid
flowchart TD
    U["open-webui (door 1)"] -->|1. PUT /process| API["switch.api (door 1)"]
    API -->|1. valida PDF| PDF["switch.pdf (new)"]
    PDF -.->|1. anexo recusado sem texto| DB[("switch.store (door 2)")]
    U -->|2. POST /v1/chat/completions| API
    API -->|2. checa setor e perfil| AUTH["switch.auth (new)"]
    AUTH -.->|2. entrada recusada sem texto| DB
    AUTH -->|3. decide 1 de 3 rotas| RTR["switch.router (new)"]
    RTR -->|4. chama gateway| GW["switch.gateway (new)"]
    GW -->|4. numero ou simples| LL["litellm (door 1)"]
    LL -->|4. local| OL["ollama (door 4)"]
    LL -->|4. forte| GEM["strong-gemini (door 4)"]
    GW -->|5. tokens reais e custo| PRC["switch.pricing (new)"]
    PRC -->|5. grava turno sem texto| DB
    API -->|5. resposta + rota + tokens| U
    API -->|6. GET /uso e /api/uso| USG["switch.usage (new)"]
    USG -->|6. consulta eventos| DB
    MED["switch.measurement (new)"] -->|7. classifica sem gravar no SQLite| RTR
    MED -->|7. executa 2 passagens| GW
    MED -->|7. calcula empate| BRK["switch.breakeven (new)"]
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | Primeiro código do repositório; formaliza os termos do PRD (`setor`, `perfil`, `rota`, `turno`, `registro`, `passagem`, `ponto de empate`) sem alterar nenhum módulo existente |
| stored data | Novo banco SQLite `data/switch.db` inicializado com migração idempotente e seed do elenco fictício (8 pessoas em 3 setores); nada a migrar |
| readers | `switch.usage` (`GET /uso` e `GET /api/uso`) lê `usage_events`, `users` e `sectors`; `switch.measurement` nunca escreve nem lê `usage_events` |
| config | `SWITCH_API_KEY` autentica o Open WebUI no switch; `LITELLM_API_KEY` autentica o switch no LiteLLM (AD-005) |

```mermaid
erDiagram
    Sector ||--o{ User : "tem"
    Sector ||--o{ UsageEvent : "recebe"
    User ||--o{ UsageEvent : "gera"
```

New: `Sector`, `User` e `UsageEvent` em `data/switch.db` (door 2). One-way constraints: `User.email` único, `Sector.slug` único, `UsageEvent` sem coluna de texto da conversa nem conteúdo do anexo, e `UsageEvent.event_type` restrito a `turn`, `access_denied` e `attachment_rejected` (door 2).

```mermaid
stateDiagram-v2
    [*] --> Recebida : pergunta ou anexo chega ao switch
    Recebida --> AnexoRecusado : arquivo não é PDF de texto (PUT /process)
    Recebida --> EntradaRecusada : usuário sem acesso ao setor ou administrador
    Recebida --> RotaNumero : CPF ou CNPJ formatado na msg, anexo ou histórico
    Recebida --> RotaSimples : pedido curto e direto sem CPF/CNPJ
    Recebida --> RotaForte : demais perguntas sem CPF/CNPJ
    RotaNumero --> RespondidaLocal : Ollama qwen2.5:7b via LiteLLM
    RotaSimples --> RespondidaLocal : Ollama qwen2.5:7b via LiteLLM
    RotaForte --> RespondidaFora : Gemini 4 Carbon via LiteLLM
    RespondidaLocal --> Registrada : turno gravado sem texto (custo 0)
    RespondidaFora --> Registrada : turno gravado sem texto (custo oficial)
    AnexoRecusado --> Registrada : evento anexo_recusado gravado sem conteúdo
    EntradaRecusada --> Registrada : evento entrada_recusada gravado sem texto
```

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `GET /v1/models` | header `Authorization` | lista OpenAI de modelos por setor (`setor-financeiro`, `setor-juridico`, `setor-rh`) | `200`, `401` | Open WebUI com chave interna; sem chave válida recebe `401` |
| `POST /v1/chat/completions` | `model` (setor), `messages`, `stream`, header `X-OpenWebUI-User-Email` | resposta OpenAI (JSON ou SSE) com rodapé de rota, motivo, modelo e tokens | `200`, `401`, `403`, `422`, `502` | Pessoas cadastradas com acesso ao setor escolhido; administrador e pessoa sem acesso ao setor recebem `403` (e gravação de `access_denied`); usuário desconhecido recebe `401` |
| `PUT /process` | bytes brutos do arquivo, headers `Content-Type`, `X-Filename`, `X-OpenWebUI-User-Email`, `Authorization` | `{"page_content": "...", "metadata": {...}}` ou erro JSON `{"detail": "Só aceito PDF de texto. Este arquivo não pôde ser lido."}` | `200`, `401`, `422` | Open WebUI com `EXTERNAL_DOCUMENT_LOADER_API_KEY`; arquivo não-PDF ou PDF sem camada de texto recebe `422` (e gravação de `attachment_rejected`) |
| `GET /uso` | query `user_email` ou header `X-User-Email` (sessão do administrador na demo) | página HTML da visão do administrador (frase de segurança, totais, por setor, por pessoa, por modelo, registro) | `200`, `403` | Somente administrador; demais perfis ou ausência de identificação recebem `403` |
| `GET /api/uso` | query `month` (opcional, padrão `YYYY-MM` atual), `machine_monthly_usd` (opcional), header `X-User-Email` ou query `user_email` | JSON com totais da empresa, setores, pessoas, modelos, eventos recentes e `machine_monthly_usd` / aviso | `200`, `403`, `422` | Somente administrador; demais perfis recebem `403` |

*Interface CLI (`S3`):* `python -m switch.medicao` aceita `--dataset` (padrão `data/conjunto_medicao.json`), `--out-dir` (padrão `medicoes/`), `--machine-monthly-usd` (opcional), `--license-min` (padrão `20`), `--license-max` (padrão `30`) e `--employees` (padrão `200`); devolve exit `0` no sucesso, `2` para argumento/dataset inválido e `1` em falha de chamada ao LiteLLM.

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Orquestração local e serviço do switch na frente do LiteLLM | `docker-compose.yml` com 4 serviços: `open-webui`, `switch` (Python 3.12 + FastAPI na porta `8000`), `litellm` (porta `4000`) e `ollama` (GPU NVIDIA local, porta `11434`). Open WebUI usa `OPENAI_API_BASE_URL=http://switch:8000/v1`, `ENABLE_FORWARD_USER_INFO_HEADERS=True`, `BYPASS_EMBEDDING_AND_RETRIEVAL=True`, `RAG_FULL_CONTEXT=True`, `CONTENT_EXTRACTION_ENGINE=external`, `EXTERNAL_DOCUMENT_LOADER_URL=http://switch:8000` e `EXTERNAL_DOCUMENT_LOADER_API_KEY` | Plugin/Filter interno dentro do Open WebUI — acopla a regra das 3 rotas ao runtime do Open WebUI, dificulta testar isoladamente fora do container e mistura a camada de chat com a regra de negócio |
| 2. Esquema SQLite do registro sem texto (`data/switch.db`) | Tabelas `sectors(id, slug, name)`, `users(id, email, name, role, sector_id)` e `usage_events(id, created_at, month_key, user_id, sector_id, event_type, route, route_reason, model_id, prompt_tokens, completion_tokens, total_tokens, cost_usd)` com `CHECK (event_type IN ('turn', 'access_denied', 'attachment_rejected'))`, `CHECK (route IS NULL OR route IN ('numero', 'simples', 'forte'))`, sem nenhuma coluna de texto de mensagem/resposta/anexo. A medição (`switch.measurement`) nunca importa nem escreve em `usage_events` | Postgres separado + coluna `source='measurement'` na mesma tabela — adiciona container extra desnecessário para 8 usuários na demo local e permite que uma query sem filtro vaze tokens da medição na página de uso |
| 3. Mapeamento de setor no Open WebUI | 3 modelos expostos pelo switch (`setor-financeiro`, `setor-juridico`, `setor-rh`) + 3 Channels no Open WebUI (`#financeiro`, `#juridico`, `#rh`) com acesso por grupo para histórico compartilhado do setor; autorização real reforçada no switch pelo par `(X-OpenWebUI-User-Email, model)` | Chat próprio feito do zero — explicitamente em `Out` no PRD e vedado pelo `AGENTS.md` |
| 4. Modelos e tabela de custo oficial versionada | `litellm/config.yaml` expõe `local-qwen` -> `ollama_chat/qwen2.5:7b` e `strong-gemini` -> `gemini/gemini-4-carbon` (`GEMINI_API_KEY`). Custo em USD calculado por `switch/pricing.py` com tabela oficial versionada (`local-qwen`: US$ 0 / US$ 0; `strong-gemini`: US$ 4,00 entrada / US$ 20,00 saída por 1M tokens conforme `docs/pesquisa-modelo-pago.md`, vigência 01/12/2026) aplicada aos `prompt_tokens` e `completion_tokens` reais da resposta do LiteLLM | Confiar no header `x-litellm-response-cost` do mapa interno do LiteLLM — `docs/pesquisa-modelo-pago.md` registrou que `gemini-4-carbon` não consta na tabela de exemplos do LiteLLM, podendo retornar custo zero ou defasado |

- Nothing else in this change is hard to reverse

## Criteria

### S1: Pergunta no Open WebUI passa pelo switch das três rotas com PDF de texto e registro sem texto (P1)

Uma pessoa do elenco entra no Open WebUI no seu setor, faz perguntas com ou sem PDF de texto, recebe resposta da rota correta com rota/motivo/tokens visíveis no turno, e tem cada turno ou recusa gravado sem texto.

**Acceptance Criteria**

1. WHEN uma pergunta traz CPF formatado (`000.000.000-00`) ou CNPJ formatado (`00.000.000/0000-00`) na mensagem atual, no texto extraído do PDF anexo ou em qualquer turno anterior da mesma conversa THEN `switch.router` SHALL escolher a rota `numero`, encaminhar exclusivamente para `local-qwen` (`ollama_chat/qwen2.5:7b`) sem segunda chamada e gravar motivo explícito (ex.: `"havia CPF na mensagem"`, `"havia CNPJ no anexo"` ou `"havia CPF na conversa anterior"`)
   - `"Confira o CPF 123.456.789-00"` → `numero` (`local-qwen`); `"CNPJ 12.345.678/0001-99 no anexo"` → `numero` (`local-qwen`); turno 1 teve `"123.456.789-00"` e turno 2 diz `"resuma em 3 tópicos"` → `numero` (`local-qwen`); `"número 12345678900 sem formatação"` → não casa rota `numero` (regra do PRD cobre CPF/CNPJ formatado)
2. WHEN uma pergunta não traz CPF nem CNPJ formatado (mensagem, anexo nem histórico) e atende à regra determinística de pedido curto e direto (sem anexo PDF, até 200 caracteres na mensagem atual e sem termos de tarefa complexa/análise longa definidos em `Assumptions`) THEN `switch.router` SHALL escolher a rota `simples`, encaminhar para `local-qwen` (`ollama_chat/qwen2.5:7b`) e gravar motivo `"pedido curto e direto"`
   - `"Qual a diferença entre nota de débito e crédito?"` (sem anexo, 48 chars) → `simples`; `"Revise este contrato e aponte riscos trabalhistas"` → `forte`; mensagem de 250 caracteres sem CPF/CNPJ → `forte`; pergunta curta com PDF anexo sem CPF/CNPJ → `forte`
3. WHEN uma pergunta não se enquadra na rota `numero` nem na rota `simples` (inclusive contrato sem CPF/CNPJ na mensagem, no anexo nem no histórico) THEN `switch.router` SHALL escolher a rota `forte`, encaminhar para `strong-gemini` (`gemini/gemini-4-carbon`) via LiteLLM e gravar motivo `"nenhum dos dois"`
   - Contrato PDF sem CPF/CNPJ com `"liste as cláusulas de rescisão"` → `forte` (`strong-gemini`); pergunta longa de planejamento sem CPF/CNPJ → `forte` (`strong-gemini`)
4. WHEN qualquer uma das três rotas responde pelo `POST /v1/chat/completions` THEN `switch.api` SHALL retornar status `200` no formato OpenAI (suportando `stream: true` e `stream: false`) anexando ao final da resposta visível no turno a rota, o motivo numa frase, o modelo que respondeu e os tokens reais do turno (`prompt + completion = total`), e SHALL persistir um registro `turn` em `usage_events` contendo `created_at`, `user_id`, `sector_id`, `route`, `route_reason`, `model_id`, `prompt_tokens`, `completion_tokens`, `total_tokens` e `cost_usd` (`0.0` para `local-qwen`, valor oficial para `strong-gemini`) sem armazenar o texto da pergunta, do anexo nem da resposta
   - Inspeção direta do SQLite após um turno com `"CPF 123.456.789-00"` → tabela `usage_events` não possui coluna de texto e nenhum campo da linha contém `"123.456.789-00"`
5. IF uma pessoa sem permissão naquele setor ou o administrador (`role = 'admin'`) enviar `POST /v1/chat/completions` para um modelo de setor THEN `switch.api` SHALL recusar antes de chamar o LiteLLM com status `403`, retornar mensagem clara de recusa em português sem gerar turno de resposta, e gravar um evento `access_denied` em `usage_events` com `created_at`, `user_id`, `sector_id` e sem texto
   - Colaborador do Financeiro chamando `setor-juridico` → `403` + registro `access_denied`; Administrador chamando `setor-financeiro` → `403` + registro `access_denied`; Gestor do Financeiro chamando `setor-financeiro` → `200`
6. IF um arquivo enviado em `PUT /process` não for PDF (`Content-Type` diferente de `application/pdf` ou assinatura mágica diferente de `%PDF`) OU for um PDF escaneado sem texto extraível (texto vazio após strip) THEN `switch.api` SHALL recusar com status `422` e corpo `{"detail": "Só aceito PDF de texto. Este arquivo não pôde ser lido."}`, não encaminhar conteúdo a nenhum modelo, e gravar `attachment_rejected` em `usage_events` com `created_at`, `user_id`, `sector_id` e sem conteúdo do arquivo
   - Arquivo Excel (XLSX) → `422` + `attachment_rejected`; imagem PNG → `422` + `attachment_rejected`; PDF válido com página só-imagem (0 caracteres extraídos) → `422` + `attachment_rejected`; PDF válido com texto `"Contrato de prestação..."` → `200` com `page_content` preenchido
7. IF o Open WebUI estiver rodando com o compose local THEN o usuário SHALL ver a frase de segurança literal do PRD configurada no ambiente de chat (`"Quando a pergunta, o anexo ou a conversa anterior trazem um CPF ou CNPJ formatado, a resposta é dada na máquina e o texto não sai da empresa. Fora desse caso não há garantia: a pergunta pode ser respondida por um modelo de fora, mesmo que traga outro dado sensível."`) e SHALL conseguir enviar uma pergunta de cada rota pela interface do Open WebUI vendo a resposta com rota e tokens no histórico do setor
8. IF o LiteLLM ou o provedor upstream falhar ou retornar erro de rede/timeout THEN `switch.api` SHALL responder `502` com JSON `{"detail": "Não foi possível obter resposta do modelo agora. Tente novamente."}` sem gravar turno fantasma em `usage_events`

### S2: Página de uso do administrador com tokens, custo por pessoa e por setor e frase de segurança (P1)

O administrador abre `/uso` no browser e confere tokens e custo reais por setor, por pessoa e por modelo (sem números inventados), vendo o estado vazio do terceiro setor e a frase de segurança literal.

**Acceptance Criteria**

9. WHEN o administrador abre `GET /uso` (ou consulta `GET /api/uso`) THEN o sistema SHALL responder `200` exibindo a frase de segurança literal do PRD, os totais da empresa no mês (sem teto da empresa), o detalhamento por setor (tokens, custo em USD, turnos por rota), o detalhamento por pessoa dentro de cada setor (tokens, custo em USD, turnos por rota), o custo por modelo e a lista dos registros recentes (turnos, entradas recusadas e anexos recusados, sem nenhum texto de conversa)
10. WHILE um setor não tiver nenhum turno no mês selecionado (incluindo o terceiro setor do elenco fixo) THEN `GET /uso` e `GET /api/uso` SHALL exibir `0` tokens, `US$ 0,00` e o texto literal `"nenhum uso neste mês"` para esse setor, sem preencher números fictícios
11. WHILE o valor mensal da máquina não estiver informado (`machine_monthly_usd` vazio/nulo) THEN `GET /uso` e `GET /api/uso` SHALL exibir explicitamente `"custo da máquina não incluído"` na área de resumo de custo
12. WHEN um usuário com perfil `colaborador` ou `gestor`, ou sem identificação de administrador, tentar abrir `GET /uso` ou `GET /api/uso` THEN o sistema SHALL responder `403` sem expor dados de uso da empresa
13. WHEN o administrador seleciona um mês no controle de filtro de mês da página `/uso` THEN a página SHALL consultar `GET /api/uso?month=<YYYY-MM>` e atualizar todos os totais, tabelas de setores/pessoas e lista de registros para aquele mês, funcionando sem corte horizontal em viewport desktop `1280x800` (com scroll interno em tabelas largas se necessário)
14. The system SHALL calcular todos os números de `/api/uso` exclusivamente a partir de `usage_events` persistidos por turnos reais do chat, ordenando setores com uso antes dos sem uso (desempate alfabético) e pessoas por maior total de tokens no mês (desempate alfabético)
    - 2 turnos de `ana@empresa.ficticia` (100 tokens `simples` = US$ 0; 500 entrada + 200 saída `forte` = US$ 0,006) e 0 turnos no setor RH → Financeiro soma 800 tokens / US$ 0,006, RH aparece com `0` e `"nenhum uso neste mês"`; empate de tokens entre duas pessoas ordena por nome A→Z

### S3: Conjunto de ~20 perguntas, duas passagens medidas e cálculo do ponto de empate (P1)

O autor roda um comando reprodutível sobre o conjunto fixo de ~20 perguntas nas duas passagens (tudo forte vs switch), gera a evidência de custo lado a lado, preserva as respostas da rota simples contra a referência forte para o julgamento de 04/12 e calcula a faixa do ponto de empate sem poluir a página de uso.

**Acceptance Criteria**

15. The repository SHALL conter um arquivo versionado de conjunto de medição (`data/conjunto_medicao.json`) com 20 perguntas fictícias organizadas em conversas (incluindo ao menos 3 conversas multi-turno), cobrindo explicitamente as três rotas (`numero`, `simples`, `forte`) e incluindo ao menos um contrato sem CPF nem CNPJ
16. WHEN o autor executa `python -m switch.medicao` THEN o comando SHALL executar duas passagens completas sobre o mesmo conjunto — Passagem A forçando `strong-gemini` em todas as 20 perguntas, e Passagem B passando pelo `switch.router` real (rotas `numero` e `simples` no `local-qwen`, rota `forte` no `strong-gemini`) — e SHALL gravar `<out-dir>/<run_id>.json` e `<out-dir>/<run_id>.md` com o custo medido de cada passagem lado a lado, o detalhamento de tokens/turnos por rota e o par de respostas (referência forte vs resposta local) apenas das perguntas da rota `simples` (mantendo a rota `numero` separada fora da avaliação de qualidade)
17. WHEN `python -m switch.medicao` termina (com sucesso ou falha parcial) THEN `usage_events` em `data/switch.db` SHALL permanecer inalterada (zero eventos gravados pela medição)
    - Contagem de linhas em `usage_events` antes = N → após executar `python -m switch.medicao` → contagem em `usage_events` continua exatamente N
18. WHEN `switch.breakeven` calcula o ponto de empate para 200 colaboradores contra licenças de US$ 20 a US$ 30/usuário/mês (marcadas como `"preço de tabela"`) usando o custo médio por token e o tamanho médio de turno medidos no conjunto THEN o relatório SHALL exibir: (a) o extremo de uso 100% na rota forte, (b) o ponto da mistura observada no conjunto marcado explicitamente como `"escolha do autor"`, (c) a faixa em tokens/pessoa/mês e sua tradução aproximada em turnos/pessoa/mês, e (d) quando `--machine-monthly-usd` for informado, descontar `machine_monthly_usd / 200` do orçamento de licença por pessoa (sinalizando `"máquina sozinha já excede a licença"` se `machine_monthly_usd / 200 >= licença`); quando `--machine-monthly-usd` não for informado, SHALL marcar `"custo da máquina não incluído"` e calcular com parcela de máquina = 0
    - Licença US$ 20, 200 colaboradores, máquina US$ 400/mês → parcela da máquina = US$ 2/pessoa, saldo pago por uso = US$ 18/pessoa; se custo médio medido for US$ 0,000010/token e turno médio 1.000 tokens → empate = 1.800.000 tokens/pessoa/mês (~1.800 turnos/pessoa/mês); máquina US$ 5.000/mês contra licença US$ 20 (US$ 25/pessoa > US$ 20) → sinaliza impossibilidade sem dividir por zero nem gerar tokens negativos
19. IF `python -m switch.medicao` receber um `--dataset` inexistente/malformado ou `--employees <= 0` THEN o comando SHALL sair com código `2` e mensagem clara no stderr; IF uma chamada ao LiteLLM falhar no meio da execução THEN o comando SHALL sair com código `1` imprimindo o id da pergunta e a passagem em que falhou

## Out of scope

| Excluded | Why |
| --- | --- |
| Limites por setor/pessoa, aviso aos 80%, bloqueio aos 100%, reserva do setor, bônus e virada do mês | Pertencem à Fila do PRD (prazo 09/12/2026); entram no plano seguinte após o Núcleo fechado em 04/12 |
| Perfil de gestor e página de uso do colaborador (sem dinheiro) | Pertencem à Fila do PRD (prazo 09/12/2026); o Núcleo exige a página de uso do administrador |
| Economia estimada na página de uso e tela própria dedicada de registro | Pertencem à Fila do PRD; no Núcleo a página do administrador já mostra tokens, custo por pessoa/setor/modelo e os registros |
| Reserva da rota simples (`gemini/gemini-3.1-flash-lite`) | Pelo PRD, só entra se o julgamento de qualidade de 04/12 reprovar a resposta da máquina na rota simples |
| RAG, embeddings, skill, MCP, segunda chamada na rota de número, matriz configurável de permissões e detecção de outros dados sensíveis | Explicitamente em `Out` no PRD e vedados em `AGENTS.md` |
| Deploy na VPS da Hostinger | Decidido em `AD-003` manter a demo na máquina local (RTX 4050) alinhada ao `AGENTS.md` |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Recorte deste `plan.md` | Núcleo inteiro do PRD (04/12) fatiado em S1, S2 e S3 | Garante contrato único entre switch, registro, página de uso e medição | y |
| Anexo que não é PDF de texto (Pergunta Aberta #3 do PRD) | Recusa no envio com `"Só aceito PDF de texto. Este arquivo não pôde ser lido."` e grava `"anexo recusado"` no registro (`AD-001`) | Barra antes de virar turno e mantém registro fiel ao PRD | y |
| Provedor e modelo da rota forte | Gemini `gemini/gemini-4-carbon` (`GEMINI_API_KEY`), US$ 4 / US$ 20 por MTok a partir de 01/12/2026 (`AD-002`) | Escolhido pelo usuário a partir de `docs/pesquisa-modelo-pago.md` | y |
| Ambiente da demo e modelo local | Máquina local (RTX 4050 + 23,3 GB RAM) via Docker Compose com Ollama `qwen2.5:7b` (`AD-003`) | Escolhido pelo usuário; garante resposta rápida na banca e melhor português | y |
| Elenco fictício fixo (8 pessoas em 3 setores) | Setores: `Financeiro`, `Jurídico` e `RH` (sem uso). 1 admin (`admin@empresa.ficticia`, sem setor), 3 gestores (1 por setor) e 4 colaboradores (2 no Financeiro, 2 no Jurídico) | Cumpre exatamente a contagem do PRD ("oito pessoas em três setores... dois em cada um de dois setores. O terceiro setor fica sem uso") | n |
| Regra determinística para `"pedido curto e direto"` (rota simples) | Sem anexo PDF, mensagem atual com até 200 caracteres (após strip) e sem palavras-chave de tarefa complexa/longa (`contrato`, `cláusula`, `parecer`, `relatório`, `analise`, `análise`, `compare`, `comparação`, `estratégia`, `plano detalhado`, `reescreva o documento`) | Implementa o padrão adotado do PRD (`"pedido curto e direto"`) de forma 100% testável e sem segunda chamada a LLM | n |
| Viewport de verificação da página `/uso` | Desktop `1280x800` (sem captura vinculante prévia) | Resolução padrão de apresentação em notebook/projetor para a banca | n |
| Inicialização de Git local | Iniciar repositório Git local (`git init`) após aprovação do plano para permitir um commit por fatia sem `push` | A pasta ainda não possui `.git`, e o `tlc-spec-lean` exige 1 commit local por fatia; push/branch remota seguem exigindo sim explícito | n |

**Open questions:**
- Pergunta Aberta #1 do PRD — valor mensal da máquina e fonte (preço de tabela para 200 colaboradores): `open` (prazo 04/12/2026, Yang Oliveira). Não trava S1–S3: a página `/uso` e o relatório exibem `"custo da máquina não incluído"` até o valor ser informado por configuração/flag.
- Pergunta Aberta #2 do PRD — se a resposta da rota simples na máquina serve: `open` (prazo 04/12/2026, Yang Oliveira). Não trava S1–S3: S3 produz exatamente o par de respostas (forte vs local) para esse julgamento.

## Differences from the source

None - the product matches the source

## Sources

- `.prd/chat-corporativo-com-switch.md` - binding - define situação, problema, boundary, regra de corte do Núcleo (04/12), journey e frase de segurança
- `AGENTS.md` - binding - define Open WebUI, LiteLLM, Ollama, switch na frente do LiteLLM, sem RAG e regras de Git/segredos
- `docs/diagramas/jornada-da-mensagem.html` - binding - fluxograma das três rotas, histórico do setor e registro sem texto
- `docs/pesquisa-modelo-pago.md` - binding - preço oficial publicado do `gemini-4-carbon` (US$ 4 entrada / US$ 20 saída por MTok a partir de 01/12/2026) e prefixo `gemini/` no LiteLLM
- `.specs/STATE.md` - binding - decisões `AD-001`, `AD-002` e `AD-003` confirmadas nesta rodada
