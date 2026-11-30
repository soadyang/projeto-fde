# Fila do Chat Corporativo com Switch

**Approved**: 2026-11-29 - user: "aprovado."
**Settled mid-build:** none
**Review:** sent at a70d21c
**Fix pass:** done - a página /uso do gestor mostra o custo da máquina e, quando ele não vem, a frase "custo da máquina não incluído"

## Problem

O núcleo entregue em `main` até `9037233` já roteia nas três rotas, registra eventos sem texto, exibe `/uso` para o administrador e mede as duas passagens sobre o conjunto de 20 perguntas (`medicoes/20261129T204522561359.md`: Passagem A US$ 0,471712; Passagem B US$ 0,168036). Mesmo assim, hoje não existe controle de uso por setor nem por pessoa: a rota forte responde sem limite, o colaborador não vê o próprio saldo nem recebe aviso ao se aproximar do teto, o gestor não enxerga nem distribui limites do próprio setor, o administrador não define tetos nem vê economia estimada frente ao modelo forte, e não há tela dedicada de registro nem bônus mensal para destravar quem atingiu o limite. Sem esses estados de uso e limite, a demonstração da banca em 15/12/2026 (tag de 12/12/2026, com corte da fila em 09/12/2026) não mostra colaborador, gestor e administrador cada um no seu papel nem demonstra que a empresa consegue ver, limitar e conferir o consumo.

Quando esta entrega entrar, fatia a fatia na ordem inversa de corte do PRD, o administrador define o teto de cada setor e acompanha uso, limites e economia estimada da empresa; o gestor enxerga apenas o próprio setor, distribui os limites das pessoas preservando a reserva e concede bônus mensais quando necessário; e o colaborador consulta seus próprios tokens e limite sem valores em dinheiro, recebe o contador e o aviso aos 80% no chat, tem a rota forte bloqueada aos 100% mantendo a máquina local disponível, e cada perfil confere o registro dentro do próprio alcance.

## Shape

Reutiliza o Open WebUI como interface de chat (com link clicável no `WEBUI_BANNERS`), o LiteLLM e o Ollama do núcleo, o banco SQLite `data/switch.db` (`switch.store`), o roteador das três rotas (`switch.router`), a tabela oficial de preços (`switch.pricing`) e a estrutura de `switch.api`, `switch.usage` e `switch.page`, sem duplicar o chat nem alterar a medição (`switch.medicao`). Todas as regras que mudam resultado — gasto mensal na rota forte, limite efetivo (base + bônus do mês), reserva do setor, validação de distribuição e redução de teto, gatilho de aviso aos 80%, decisão de bloqueio (sem teto, sem limite ou 100%), isolamento por perfil (incluindo remoção de dinheiro para colaborador), economia estimada no preço do modelo forte e filtragem/ordenação de registros — rodam em módulos Python puros em `switch/` cobertos diretamente por `python -m pytest`.

1. Administrador ou gestor submete alteração de teto base, limite por pessoa ou bônus do mês pela página `/uso` (`switch.page`, exists) -> `switch.api` (exists) valida perfil (`X-User-Email` ou `user_email`) e delega para `switch.limits` (new)
2. `switch.limits` (new) valida as invariantes de teto, distribuído, reserva e bônus do mês e persiste em `switch.store` (exists, migrado por door 1)
3. Pergunta chega em `POST /v1/chat/completions` (`switch.api`, exists) -> `switch.auth` (exists) valida permissão do setor -> `switch.router` (exists) escolhe `numero`, `simples` ou `forte`
4. Na rota `forte`, `switch.limits` (new) consulta o gasto real na rota forte do mês corrente e o limite efetivo em `switch.store` (exists): se o setor estiver sem teto, a pessoa sem limite ou o gasto já em `>= 100%` (S2), `switch.api` (exists) grava `blocked_by_limit` sem texto em `switch.store` (door 2) e devolve HTTP `429` sem chamar o `litellm` (exists) e sem gravar no histórico
5. Nas rotas liberadas (`numero`, `simples` ou `forte` com saldo), `switch.gateway` (exists) chama o `litellm` (exists), `switch.pricing` (exists) calcula o custo real, `switch.store` (exists) grava `turn` sem texto, e `switch.limits` (new) calcula o saldo atualizado e eventual aviso aos 80% para o rodapé devolvido ao `open-webui` (exists, door 3)
6. Qualquer pessoa do elenco acessa `GET /uso` ou `GET /api/uso` (e, em S4, `GET /registros` ou `GET /api/registros`) em `switch.api` (exists) -> `switch.usage` (exists) lê `switch.store` (exists), aplica o alcance do perfil (`admin`, `gestor` ou `colaborador` sem valores em dinheiro), calcula percentual do limite, reserva e economia estimada (S3, via `switch.pricing`, exists), e `switch.page` (exists) renderiza a página com os controles do perfil

```mermaid
flowchart TD
    UI["switch.page (exists)"] -->|1. altera teto, limite ou bonus| API["switch.api (exists)"]
    API -->|1. valida perfil| LIM["switch.limits (new)"]
    LIM -->|2. grava invariantes| DB[("switch.store (exists, door 1)")]
    OW["open-webui (exists, door 3)"] -->|3. POST /v1/chat/completions| API
    API -->|3. checa setor| AUTH["switch.auth (exists)"]
    AUTH -->|3. decide rota| RTR["switch.router (exists)"]
    RTR -->|4. rota forte checa saldo| LIM
    LIM -.->|4. HTTP 429 + blocked_by_limit sem texto| DB
    LIM -->|5. rota liberada| GW["switch.gateway (exists)"]
    RTR -->|5. numero ou simples| GW
    GW -->|5. chama modelo| LL["litellm (exists)"]
    GW -->|5. tokens reais e custo| PRC["switch.pricing (exists)"]
    PRC -->|5. grava turn sem texto| DB
    LIM -->|5. contador + aviso 80% no rodape| OW
    API -->|6. GET /uso e GET /registros| USG["switch.usage (exists)"]
    USG -->|6. consulta eventos e limites| DB
    USG -->|6. economia estimada S3| PRC
    USG -->|6. HTML por perfil| UI
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | `GET /uso` e `GET /api/uso` antes respondiam `403` para `gestor` e `colaborador` (`test_other_profiles_cannot_read_usage` em `tests/test_usage.py`); agora atendem os três perfis no próprio alcance, mantendo `403` apenas para e-mail ausente ou desconhecido. O rodapé de `POST /v1/chat/completions` (`footer` em `switch/api.py`) ganha o contador mensal da rota forte contra o limite e o aviso aos 80%, preservando as linhas `Rota:`, `Motivo:`, `Modelo:` e `Tokens:`. |
| stored data | Migração idempotente em `Store.init()` sobre `data/switch.db` preservando as linhas existentes (`AD-007`): adiciona `monthly_cap_tokens` em `sectors` (`NULL` no seed) e `monthly_limit_tokens` em `users` (`NULL` no seed), cria `sector_month_bonuses` e `user_month_bonuses`, e recria `usage_events` ampliando o `CHECK` de `event_type` para incluir `blocked_by_limit` (doors 1 e 2). |
| readers | `switch.usage`, `switch.page` e `switch.api` passam a ler tetos, limites, bônus mensais e eventos `blocked_by_limit` em `/uso`, `/api/uso`, `/registros`, `/api/registros` e no rodapé do chat. `switch.medicao` não é alterada e segue sem ler nem gravar `data/switch.db`. |
| config | `WEBUI_BANNERS` em `docker-compose.yml` preserva literalmente a frase de segurança do PRD e acrescenta link clicável para `/uso` (door 3), sem alterar segredos nem recriar os canais `#financeiro`, `#juridico` e `#rh`. |

```mermaid
erDiagram
    Sector ||--o{ User : "tem"
    Sector ||--o{ UsageEvent : "recebe"
    User ||--o{ UsageEvent : "gera"
    Sector ||--o{ SectorMonthBonus : "recebe no mes"
    User ||--o{ UserMonthBonus : "recebe no mes"
```

New: colunas `sectors.monthly_cap_tokens` e `users.monthly_limit_tokens` (`NULL` no seed), tabelas `sector_month_bonuses` e `user_month_bonuses`, e o valor `blocked_by_limit` em `usage_events.event_type` (doors 1 e 2). One-way constraints: `usage_events` continua sem nenhuma coluna de texto da conversa/anexo e restringe `event_type` a `('turn', 'access_denied', 'attachment_rejected', 'blocked_by_limit')`; `monthly_cap_tokens >= 0`, `monthly_limit_tokens >= 0`, `tokens > 0` em bônus; soma de `monthly_limit_tokens` do setor nunca excede `monthly_cap_tokens` e soma de limites + bônus no mês nunca excede teto + bônus de teto do mês (door 1).

```mermaid
stateDiagram-v2
    [*] --> SetorSemTeto : seed inicial (teto e limites NULL)
    SetorSemTeto --> SemLimiteDefinido : admin define teto do setor
    SemLimiteDefinido --> AbaixoDe80 : gestor define limite > 0
    AbaixoDe80 --> Aviso80 : turno forte leva gasto a >= 80% e < 100%
    Aviso80 --> Bloqueada100 : turno forte leva gasto a >= 100% (S2)
    AbaixoDe80 --> Bloqueada100 : turno forte leva gasto a >= 100% (S2)
    SemLimiteDefinido --> Bloqueada100 : gestor define limite = 0 (S2)
    Bloqueada100 --> AbaixoDe80 : gestor da bonus (S5) ou sobe limite deixando gasto < 80%
    Bloqueada100 --> Aviso80 : gestor da bonus (S5) ou sobe limite deixando gasto entre 80% e 99%
    Aviso80 --> AbaixoDe80 : virada do mes (contadores zeram, bonus acabam)
    Bloqueada100 --> AbaixoDe80 : virada do mes (contadores zeram, bonus acabam)
```

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `POST /v1/chat/completions` | `model`, `messages`, `stream`, `Authorization`, `X-OpenWebUI-User-Email` | resposta OpenAI (JSON ou SSE) com rodapé contendo rota, motivo, modelo, tokens, contador do limite mensal na rota forte e aviso aos 80%; ou erro `{"detail": "..."}` em bloqueio | `200`, `401`, `403`, `422`, `429`, `502` | Pessoas cadastradas com acesso ao setor; desconhecido recebe `401`; admin e pessoa de outro setor recebem `403`; setor sem teto, pessoa sem limite ou consumo >= 100% (S2) na rota forte recebem `429` |
| `GET /uso` | query `month` (opcional, `YYYY-MM`), `machine_monthly_usd` (opcional), header `X-User-Email` ou query `user_email` | HTML adaptado ao perfil: `admin` (empresa toda, tetos, economia estimada em S3, bônus de teto em S5, link `/registros` em S4), `gestor` (próprio setor, teto/distribuído/reserva, limites por pessoa, economia estimada em S3, bônus em S5, link `/registros` em S4), `colaborador` (só seus tokens, limite, percentual e turnos, sem valores em dinheiro) | `200`, `403`, `422` | `admin`, `gestor` e `colaborador` do elenco; ausência de identificação ou e-mail desconhecido recebem `403` |
| `GET /api/uso` | query `month` (opcional), `machine_monthly_usd` (opcional), header `X-User-Email` ou query `user_email` | JSON com `viewer`, `month`, `safety` e dados restritos ao perfil (`admin`: empresa + setores + limites + economia estimada S3; `gestor`: só próprio setor + limites + economia estimada S3; `colaborador`: só próprio resumo e eventos sem `cost_usd`/`cost_label`) | `200`, `403`, `422` | `admin`, `gestor` e `colaborador` do elenco; ausência de identificação ou e-mail desconhecido recebem `403` |
| `PUT /api/setores/{slug}/teto` | JSON `{"monthly_cap_tokens": <int >= 0>}`, header `X-User-Email` ou query `user_email` | JSON com teto base, teto efetivo do mês, distribuído e reserva do setor | `200`, `403`, `404`, `422` | Somente `admin`; demais perfis ou sem identificação recebem `403` |
| `PUT /api/pessoas/{email}/limite` | JSON `{"monthly_limit_tokens": <int >= 0 ou null>}`, header `X-User-Email` ou query `user_email` | JSON com limite base, limite efetivo da pessoa e resumo atualizado do setor (teto, distribuído e reserva) | `200`, `403`, `404`, `422` | Somente `gestor` do mesmo setor da pessoa alvo (inclusive para o próprio limite); gestor de outro setor, `admin`, `colaborador` ou sem identificação recebem `403` |
| `GET /registros` | query `month` (opcional), `event_type` (opcional), `route` (opcional), header `X-User-Email` ou query `user_email` | página HTML dedicada do registro com filtros de mês, tipo e rota e link para `/uso`, sem texto da conversa nem conteúdo de anexo | `200`, `403`, `422` | `admin` (empresa toda), `gestor` (próprio setor), `colaborador` (apenas próprios registros, sem dinheiro); ausência de identificação ou e-mail desconhecido recebem `403` |
| `GET /api/registros` | query `month` (opcional), `event_type` (opcional), `route` (opcional), header `X-User-Email` ou query `user_email` | JSON com `viewer`, `month`, filtros aplicados e `events` no alcance do perfil (sem `cost_usd`/`cost_label` para colaborador) | `200`, `403`, `422` | `admin`, `gestor` e `colaborador` do elenco; ausência de identificação ou e-mail desconhecido recebem `403` |
| `POST /api/pessoas/{email}/bonus` | JSON `{"tokens": <int > 0>, "month": "<YYYY-MM opcional>"}`, header `X-User-Email` ou query `user_email` | JSON com bônus gravado, limite efetivo atualizado da pessoa no mês e reserva restante do setor | `200`, `403`, `404`, `422` | Somente `gestor` do mesmo setor da pessoa alvo; gestor de outro setor, `admin`, `colaborador` ou sem identificação recebem `403` |
| `POST /api/setores/{slug}/bonus` | JSON `{"tokens": <int > 0>, "month": "<YYYY-MM opcional>"}`, header `X-User-Email` ou query `user_email` | JSON com bônus gravado, teto efetivo atualizado e nova reserva do setor no mês | `200`, `403`, `404`, `422` | Somente `admin`; demais perfis ou sem identificação recebem `403` |

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Esquema de tetos, limites e bônus mensais em `data/switch.db` (`AD-009`) | Migração idempotente em `Store.init()` adiciona `sectors.monthly_cap_tokens INTEGER CHECK (monthly_cap_tokens IS NULL OR monthly_cap_tokens >= 0)` e `users.monthly_limit_tokens INTEGER CHECK (monthly_limit_tokens IS NULL OR monthly_limit_tokens >= 0)` (ambas `NULL` no seed) e cria `sector_month_bonuses(id, sector_id, month_key, tokens INTEGER NOT NULL CHECK (tokens > 0), created_at)` e `user_month_bonuses(id, user_id, sector_id, month_key, tokens INTEGER NOT NULL CHECK (tokens > 0), created_at)`. Toda escrita em teto, limite ou bônus executa em transação `BEGIN IMMEDIATE` garantindo `distribuido_base <= teto_base` e `distribuido_mes <= teto_efetivo_mes`. | Gravar tetos e limites por mês (`sector_month_caps`) exigindo cópia automática na virada do mês — cria rotina agendada desnecessária e arrisca perder limites base na troca de mês, contrariando o PRD ("Limites e tetos continuam"). |
| 2. Evento `blocked_by_limit` em `usage_events` sem texto e resposta HTTP `429` (`AD-009`) | Migração idempotente em `Store.init()` preserva todos os registros existentes em `usage_events` e atualiza o `CHECK` de `event_type` para `('turn', 'access_denied', 'attachment_rejected', 'blocked_by_limit')`, mantendo zero colunas de texto de conversa ou anexo. Bloqueios na rota forte gravam `blocked_by_limit` sem texto e respondem HTTP `429` antes de chamar o LiteLLM. | Responder HTTP `200` com mensagem de bloqueio no corpo da resposta — o Open WebUI persiste respostas `200` no histórico do canal, violando a regra do PRD ("Nada entra no histórico"). |
| 3. Contador/aviso no rodapé do turno + link de `/uso` no `WEBUI_BANNERS` (`AD-008`) | `footer()` em `switch/api.py` inclui a linha de contador mensal contra o limite na rota forte e a linha de aviso aos 80% no próprio turno; `docker-compose.yml` preserva a frase de segurança literal em `WEBUI_BANNERS` e adiciona link clicável `<a href="http://localhost:8000/uso" target="_blank">Ver uso e limites</a>` abrindo `/uso`, sem plugin interno no Open WebUI. | Plugin `Filter` dentro do Open WebUI para controlar cotas ou injetar cabeçalho — acopla regra de negócio ao runtime do Open WebUI fora do alcance de `pytest`. |

- Nothing else in this change is hard to reverse

## Criteria

### S1: Teto do setor, limite por pessoa, gestor no próprio setor, `/uso` nos três perfis, contador no chat e aviso aos 80% (P1)

Administrador define o teto de cada setor, gestor vê só o próprio setor e distribui os limites preservando a reserva, colaborador vê só seus próprios tokens e limite sem valores em dinheiro, e o chat mostra o contador contra o limite com aviso aos 80%, recusando a rota forte quando falta teto ou limite.

**Acceptance Criteria**

1. WHEN `Store.init()` executa sobre um `data/switch.db` já populado com eventos do núcleo THEN o sistema SHALL preservar integralmente todas as linhas existentes em `usage_events`, adicionar `sectors.monthly_cap_tokens` e `users.monthly_limit_tokens` como `NULL` para todo o elenco inicial e habilitar o `event_type` `blocked_by_limit` sem adicionar nenhuma coluna de texto de conversa ou anexo
   - Banco com 4 eventos reais antes da migração -> após `Store.init()` continua com os mesmos 4 eventos, `monthly_cap_tokens is None` nos 3 setores, `monthly_limit_tokens is None` nas 8 pessoas e `INSERT` com `event_type='blocked_by_limit'` é aceito; `event_type='outro'` falha no `CHECK`
2. WHEN o administrador envia `PUT /api/setores/{slug}/teto` com `monthly_cap_tokens >= 0` THEN o sistema SHALL gravar o teto base do setor (sem teto global da empresa) e retornar `200` com `monthly_cap_tokens`, `distributed_tokens` e `reserve_tokens`; IF o novo teto for negativo OU menor do que o total já distribuído no setor THEN o sistema SHALL recusar com `422` exibindo quanto do teto está distribuído; IF o chamador não for `admin` THEN SHALL responder `403`
   - Financeiro com 6.000 tokens distribuídos e teto 10.000 -> `PUT` com `5000` devolve `422` citando `6000` distribuídos; `PUT` com `6000` devolve `200` com reserva `0`; `PUT` por `gestor.financeiro@empresa.ficticia` devolve `403`
3. WHEN o gestor envia `PUT /api/pessoas/{email}/limite` para uma pessoa do próprio setor (inclusive para si mesmo) com `monthly_limit_tokens >= 0` (ou `null` para remover) THEN o sistema SHALL atualizar o limite e retornar `200` mantendo `distributed_tokens + reserve_tokens == effective_cap_tokens`; IF o setor não tiver teto definido, o valor for negativo, o alvo for `admin`, OU a nova soma exceder o teto do setor THEN SHALL recusar com `422` sem alterar o banco; IF o chamador for `admin`, `colaborador` ou `gestor` de outro setor THEN SHALL responder `403`
   - Setor Financeiro com teto `10000`, Helena define `4000` para Ana e `3000` para si -> distribuído `7000`, reserva `3000`; tentar definir `3001` para Bruno -> `422` e reserva segue `3000`; definir `3000` para Bruno -> `200` e reserva `0`; Igor (gestor Jurídico) tentando editar Ana -> `403`
4. IF o setor estiver sem teto definido OU a pessoa estiver sem limite definido (`monthly_limit_tokens IS NULL`) AND uma pergunta for classificada na rota `forte` THEN `POST /v1/chat/completions` SHALL bloquear antes de chamar o LiteLLM com status `429`, gravar `blocked_by_limit` em `usage_events` sem texto da pergunta, e retornar `"O administrador ainda não definiu o teto do setor."` para gestor em setor sem teto, `"Seu gestor ainda não definiu o seu limite."` para colaborador sem limite (inclusive em setor sem teto) e `"Defina seu limite na página de uso antes de usar a rota forte."` para gestor sem limite próprio; WHILE nesse mesmo estado, perguntas nas rotas `numero` e `simples` SHALL continuar respondendo `200` no modelo local sem gastar limite
   - Ana sem limite manda `"Revise este contrato"` -> `429` `"Seu gestor ainda não definiu o seu limite."`, 0 chamadas ao LiteLLM, 1 linha `blocked_by_limit` sem `"contrato"`; Ana manda `"Qual a diferença entre nota de débito e crédito?"` -> `200` (`simples`, `local-qwen`); Helena em setor sem teto manda `"Revise este contrato"` -> `429` `"O administrador ainda não definiu o teto do setor."`
5. WHEN qualquer turno responde em `POST /v1/chat/completions` (com `stream: false` ou `stream: true`) THEN apenas tokens de turnos da rota `forte` no mês corrente SHALL contar contra o limite da pessoa, e o rodapé da resposta SHALL incluir o contador do consumo da rota forte contra o limite (`Limite do mês (rota forte): <gasto> / <limite> tokens (<pct>%)`, ou `sem limite definido` / `setor sem teto`); WHEN o consumo acumulado na rota forte atingir `>= 80%` do limite THEN nada SHALL ser bloqueado nesta fatia e o rodapé SHALL incluir o aviso literal `"Aviso: você atingiu 80% do seu limite mensal na rota forte."` (mostrando o percentual real quando acima de 80%)
   - Limite de Ana = `1000`; turno `simples` de 500 tokens -> consumo contra limite segue `0 / 1000 (0%)`; turno `forte` de 799 tokens -> `799 / 1000 (79%)` sem aviso; próximo turno `forte` de 1 token -> `800 / 1000 (80%)` com aviso no rodapé e status `200`
6. WHEN a data vira para o mês seguinte (`month_key` novo) THEN os contadores de consumo contra o limite e a página `/uso` do novo mês SHALL iniciar em `0` tokens enquanto `sectors.monthly_cap_tokens` e `users.monthly_limit_tokens` SHALL permanecer intactos
   - Ana gastou `900` de `1000` em `2026-11`; em `2026-12` `GET /api/uso?month=2026-12&user_email=ana@empresa.ficticia` mostra consumo `0`, limite `1000` e `0%`
7. WHEN qualquer pessoa do elenco abre `GET /uso` ou `GET /api/uso` (viewport `1280x800` sem corte horizontal, e link de acesso presente em `WEBUI_BANNERS` preservando a frase de segurança literal) THEN o sistema SHALL responder `200` no alcance do perfil:
   - Administrador vê empresa toda (sem teto global), teto/distribuído/reserva por setor, percentual do limite por pessoa e usa o formulário de teto do setor para salvar um novo teto vendo teto e reserva atualizados na tela;
   - Gestor vê apenas o próprio setor (zero dados de outros setores), vê teto/distribuído/reserva (ou `"o administrador ainda não definiu o teto do setor"` quando sem teto), percentual do limite por pessoa e usa o formulário de limite de uma pessoa (ou o próprio) vendo distribuído e reserva atualizados na tela;
   - Colaborador vê apenas seus próprios tokens, seu limite, percentual consumido (ou `"Seu gestor ainda não definiu o seu limite."` quando sem limite) e seus próprios turnos, com zero valores em dinheiro (`US$`, `cost_usd`, `cost_label`) no HTML e no JSON;
   - Requisição sem `X-User-Email`/`user_email` ou com e-mail desconhecido SHALL responder `403`.

### S2: Bloqueio aos 100% da rota forte (P1)

Quando uma pessoa atinge 100% do limite mensal na rota forte, novas perguntas na rota forte param de responder sem entrar no histórico e são registradas como bloqueio, enquanto a máquina local segue funcionando.

**Acceptance Criteria**

8. WHILE uma pessoa com limite definido estiver com consumo mensal na rota forte `>= 100%` do limite efetivo (`spent_strong >= effective_limit`, incluindo o caso `effective_limit == 0`), WHEN ela enviar uma pergunta classificada na rota `forte` THEN `POST /v1/chat/completions` SHALL bloquear antes de chamar o LiteLLM com HTTP `429`, retornar `"Você atingiu 100% do seu limite mensal na rota forte. Peça aumento ao gestor do seu setor."` para colaborador (e `"Você atingiu 100% do seu limite mensal na rota forte. Ajuste seu limite ou use a reserva na página de uso."` para gestor), gravar `blocked_by_limit` em `usage_events` com `route='forte'`, `route_reason='bloqueado por limite'` e sem texto da pergunta, e não criar turno no histórico
   - Limite de Ana = `1000` e gasto `forte` = `950`: pergunta `forte` de 100 tokens -> responde `200` levando gasto a `1050` (`105%`); pergunta `forte` seguinte -> `429`, 0 chamadas ao LiteLLM, registro `blocked_by_limit` sem texto; limite = `0` e gasto = `0` -> primeira pergunta `forte` já devolve `429`
9. WHILE a pessoa estiver bloqueada aos 100%, WHEN ela enviar uma pergunta classificada na rota `numero` (com CPF/CNPJ formatado) ou `simples` (pedido curto e direto) THEN `POST /v1/chat/completions` SHALL responder `200` pelo `local-qwen`, gravar o turno normalmente e manter o consumo da rota forte inalterado
   - Ana com `1050 / 1000` manda `"Confira o CPF 123.456.789-00"` -> `200` (`numero`, `local-qwen`); manda `"Qual o prazo de emissão?"` -> `200` (`simples`, `local-qwen`); consumo na rota forte segue `1050`
10. WHEN administrador, gestor do setor ou a própria pessoa abre `/uso` com alguém em `>= 80%` ou `>= 100%` THEN a página SHALL exibir o percentual real e o estado explícito (`"acima de 80%"` entre 80% e 99%, `"bloqueado"` a partir de 100%)

### S3: Economia estimada na página de uso (P2)

Administrador e gestor enxergam quanto os tokens respondidos na máquina custariam no modelo forte, separando rota simples e rota de número, com o custo mensal da máquina e o saldo quando informado.

**Acceptance Criteria**

11. WHEN `switch.usage` monta o relatório para `admin` (empresa toda) ou `gestor` (próprio setor) THEN o sistema SHALL calcular a economia estimada somando `cost_usd('strong-gemini', prompt_tokens, completion_tokens) - cost_usd_real` de cada turno da rota `simples` e de cada turno da rota `numero` separadamente, rotulando todos os valores com a palavra `"estimado"`
    - 1 turno `simples` de `500` entrada + `200` saída no `local-qwen` (custo real 0) -> economia estimada simples = `US$ 0,006`; 1 turno `numero` de `1000` entrada + `500` saída no `local-qwen` -> economia estimada número = `US$ 0,014`; total bruto estimado = `US$ 0,02`
12. WHEN `machine_monthly_usd` for informado em `GET /uso` ou `GET /api/uso` (para `admin` ou `gestor`) THEN o sistema SHALL exibir economia estimada da rota simples, economia estimada da rota de número, total bruto estimado, custo mensal da máquina e saldo estimado (`total_bruto_estimado - machine_monthly_usd`, preservando sinal negativo quando a máquina excede a economia); WHILE `machine_monthly_usd` estiver ausente THEN o sistema SHALL exibir os valores estimados por rota e `"custo da máquina não incluído"` sem fabricar saldo
    - Economia estimada total `US$ 0,02` com `machine_monthly_usd=100` -> custo da máquina `US$ 100,00`, saldo estimado `-US$ 99,98`; sem `machine_monthly_usd` -> `estimated_net_usd is None` e texto literal `"custo da máquina não incluído"`
13. WHEN um `colaborador` acessa `GET /uso` ou `GET /api/uso` (mesmo passando `machine_monthly_usd` na query) THEN o sistema SHALL omitir totalmente economia estimada, custo da máquina e saldo no JSON e no HTML

### S4: Registro em tela própria (P2)

Cada perfil abre uma tela dedicada de registros para conferir turnos e recusas com filtros por mês, tipo e rota, sempre sem texto da conversa.

**Acceptance Criteria**

14. WHEN uma pessoa do elenco abre `GET /registros` (ou consulta `GET /api/registros`) THEN o sistema SHALL responder `200` exibindo a tabela de registros sem corte horizontal em `1280x800` (scroll interno na tabela se necessário), ordenada do mais recente ao mais antigo, com quando foi, quem perguntou, setor, tipo (`turno`, `bloqueado por limite`, `entrada recusada`, `anexo recusado`), rota, motivo numa frase, modelo, tokens e link de volta para `/uso`, sem nunca incluir texto da pergunta, resposta ou anexo
15. WHEN o usuário altera o filtro de mês, tipo de evento ou rota na página `/registros` THEN a página SHALL consultar `GET /api/registros` com os parâmetros escolhidos e atualizar a lista exibida e a URL; IF `month`, `event_type` ou `route` for inválido THEN `GET /api/registros` SHALL responder `422`
    - Filtro `event_type=blocked_by_limit` devolve apenas bloqueios por limite; `route=forte` devolve apenas eventos com rota `forte`; `event_type=invalido` devolve `422`
16. WHEN o perfil que abre `/registros` ou `/api/registros` é `admin`, `gestor` ou `colaborador` THEN `admin` SHALL ver todos os registros da empresa com custo, `gestor` SHALL ver apenas os registros do próprio setor com custo, `colaborador` SHALL ver apenas os próprios registros sem coluna nem campos de dinheiro (`cost_usd`, `cost_label`), e requisição sem e-mail válido SHALL receber `403`

### S5: Bônus do mês pela reserva e subida do teto do mês (P3)

Gestor dá bônus do mês saindo da reserva do setor para destravar uma pessoa bloqueada, administrador sobe o teto de um setor para aquele mês quando a reserva zera, e os bônus expiram na virada do mês.

**Acceptance Criteria**

17. WHEN o gestor usa o controle de bônus na página `/uso` (`POST /api/pessoas/{email}/bonus` com `tokens > 0`) para uma pessoa do próprio setor que possui limite base definido AND a reserva do setor no mês é `>= tokens` THEN o sistema SHALL gravar o bônus em `user_month_bonuses` para o mês indicado (padrão mês atual), reduzir a reserva do setor, aumentar o limite efetivo da pessoa apenas naquele mês, atualizar reserva e limite na tela, e voltar a liberar a rota forte caso `spent_strong < effective_limit`
    - Ana bloqueada com `1050 / 1000` (teto do setor `10000`, distribuído `9000`, reserva `1000`); Helena dá bônus de `500` para Ana -> reserva vai para `500`, limite efetivo de Ana no mês vai para `1500` (`70%`), e a próxima pergunta `forte` de Ana responde `200`
18. IF a reserva do setor estiver em `0` (ou `< tokens`), `tokens <= 0`, o setor não tiver teto, OU a pessoa alvo não tiver limite base definido THEN `POST /api/pessoas/{email}/bonus` SHALL recusar com `422` informando a reserva atual (`0` quando zerada) sem gravar bônus; IF o chamador for `admin`, `colaborador` ou `gestor` de outro setor THEN SHALL responder `403`
    - Reserva `0`, gestor tenta dar bônus de `100` -> `422` citando reserva `0`; reserva `200`, gestor tenta dar `201` -> `422`; Ana sem limite definido -> `422`
19. WHEN o administrador usa o controle de bônus de teto do mês na página `/uso` (`POST /api/setores/{slug}/bonus` com `tokens > 0`) para um setor que possui teto base definido THEN o sistema SHALL gravar em `sector_month_bonuses`, aumentar o teto efetivo e a reserva do setor apenas naquele mês (sem criar teto global da empresa) e exibir os novos valores para o administrador e para o gestor do setor; IF o setor não tiver teto base ou `tokens <= 0` THEN SHALL responder `422`; IF o chamador não for `admin` THEN SHALL responder `403`
    - Setor Financeiro com teto `10000` e reserva `0`; admin adiciona bônus de teto de `2000` em `2026-11` -> teto efetivo `12000`, reserva `2000`, e Helena já consegue conceder bônus de `500` para Ana
20. WHEN a data avança para o mês seguinte (`month_key` seguinte) THEN bônus em `user_month_bonuses` e `sector_month_bonuses` do mês anterior SHALL deixar de somar no limite efetivo e no teto efetivo (expiram na virada do mês), enquanto teto base e limite base continuam e os contadores voltam a `0`
    - Financeiro com teto base `10000` + bônus de teto `2000` e Ana com limite base `1000` + bônus `500` em `2026-11` -> em `2026-12` teto efetivo volta a `10000`, limite efetivo de Ana volta a `1000` e consumo volta a `0`

## Out of scope

| Excluded | Why |
| --- | --- |
| Refazer S1, S2 ou S3 do núcleo, editar `.specs/features/nucleo-switch/plan.md` ou rodar `python -m switch.medicao` | Núcleo já fechado e medido até `9037233` (`AD-007`) |
| Recriar canais `#financeiro`, `#juridico` e `#rh` ou grupos no Open WebUI | Já existem configurados nesta máquina (`AD-007`) |
| Reserva da rota simples (`gemini/gemini-3.1-flash-lite`) | Pelo PRD, só entra se o julgamento de qualidade de 04/12 reprovar a resposta na máquina (Pergunta Aberta #2) |
| Pedido de bônus dentro do produto | Explicitamente em `Out` no PRD (o gestor pede ao administrador pelos canais normais da empresa) |
| Teto global para a empresa toda | Explicitamente em `Out` no PRD |
| Plugin/Filter interno no Open WebUI ou chat próprio | Rejeitado em `AD-008` e fora do escopo do PRD (`Out`) |
| Uso de preparação (gerar conversas reais para popular os estados da banca) | Acontece na operação da demo após o build, nunca com números digitados no banco |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Recorte e ordem das fatias da fila | 5 fatias na ordem inversa de corte do PRD: S1 (teto, limite, gestor no setor, `/uso` 3 perfis, contador, 80%), S2 (bloqueio 100%), S3 (economia estimada), S4 (registro em tela própria), S5 (bônus do mês) | Cobre colaborador, gestor e administrador já em S1 e permite cortar em 09/12 na ordem exata do PRD sem retrabalho | y |
| Contador no chat e aviso aos 80% | No rodapé de cada turno respondido no chat + sempre visível em `/uso` do colaborador, sem plugin no Open WebUI (`AD-008`) | Mantém todas as regras testáveis no `switch` e evita acoplar ao runtime do Open WebUI | y |
| Onde editar teto, limites e bônus | Direto na página `/uso` adaptada ao perfil (`X-User-Email` ou `user_email`), com link de acesso no `WEBUI_BANNERS` (`AD-008`) | Open WebUI não possui menu nativo para gestor de setor nem cota seletiva por rota; evita alternar várias telas na demo de 6 minutos | y |
| Regra de bloqueio na rota forte | Checagem pré-chamada contra gasto real na rota forte (`>= 100%`, sem limite ou sem teto), respondendo HTTP `429` sem gravar no histórico e registrando `blocked_by_limit` sem texto (`AD-009`) | Evita estimativa imprecisa de tokens antes do Gemini e garante que todo token mostrado foi realmente gasto | y |
| Estado inicial de tetos e limites no seed | Todos os setores sem teto (`NULL`) e todas as pessoas sem limite (`NULL`) no seed de `data/switch.db` (`AD-009`) | Nenhum valor inventado no seed; estados "sem teto" e "sem limite" funcionam de verdade desde a subida | y |
| Limite mensal definido como `0` pelo gestor | Permitido (`>= 0`); na S2 bloqueia a rota forte (`0 >= 0`), enquanto campo vazio (`null`) representa "sem limite definido" | Distingue explicitamente "ainda não definido" de "zero tokens liberados" | n |
| Viewport de verificação de `/uso` e `/registros` | Desktop `1280x800` (sem captura vinculante nova) | Mantém o mesmo padrão adotado no núcleo | n |

**Open questions:**
- Pergunta Aberta #1 do PRD — valor mensal da máquina e fonte (preço de tabela para 200 colaboradores): `open` (prazo 04/12/2026, Yang Oliveira). Não trava o build da fila: `machine_monthly_usd` continua opcional por query e a tela exibe `"custo da máquina não incluído"` quando ausente.
- Pergunta Aberta #2 do PRD — se a resposta da rota simples na máquina serve: `open` (prazo 04/12/2026, Yang Oliveira). Não trava o build da fila: a fórmula da economia estimada em S3 (`custo_forte - custo_real`) já comporta ambos os desfechos.

## Differences from the source

| Source shows | Product shows | Confirmed |
| --- | --- | --- |
| Linha de Journey do PRD ("Pessoa com entrada abre um setor -> vê o histórico daquele setor, com a rota e os tokens de cada turno, e o total dela contra o limite") sugere o saldo contra o limite visível já ao abrir um setor vazio no chat | O total da pessoa contra o limite e o aviso aos 80% aparecem no rodapé de cada turno respondido no Open WebUI e sempre atualizados na página `/uso` do colaborador (acessível por link no `WEBUI_BANNERS`), sem criar frontend próprio nem plugin interno no Open WebUI | y - AD-008 |

## Sources

- `.prd/chat-corporativo-com-switch.md` - binding - define Boundary, regra de corte da fila (09/12), Journey de limites, perfis, economia estimada, registro e bônus
- `AGENTS.md` - binding - define Open WebUI na interface dele, switch na frente do LiteLLM, regras de testes (`python -m pytest`), segredos e Git
- `docs/diagramas/jornada-da-mensagem.html` - binding - fluxograma de bloqueio aos 100% / aviso aos 80% e diagrama de raias (administrador, gestor, colaborador, reserva, bônus e virada do mês)
- `.specs/STATE.md` - binding - decisões `AD-001` a `AD-009` (em especial `AD-007`, `AD-008` e `AD-009`)
- `.specs/features/nucleo-switch/plan.md` - reference - contratos e schema entregues no núcleo (S1–S3)
- `medicoes/20261129T204522561359.md` - reference - medição real em nível pago (Passagem A US$ 0,471712; Passagem B US$ 0,168036)
