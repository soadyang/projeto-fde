# Cópia fixa do Open WebUI como frontend do projeto

**Approved**: 2026-11-30 - user: "Sim, aprovo o plan.md e autorizo o commit local de frontend-open-webui/ + STATE.md (AD-017), sem push"
**Settled mid-build:** none
**Review:** sent at d205082
**Fix pass:** done - a faixa com dismissible false perde o botão de fechar e o clique não a esconde; os testes da coluna, do mês e das telas falham se o workspace voltar para o administrador, se um dos links perder o mês, se a query não for gravada, ou se o custo do colaborador sair do bloco do perfil. Em 2026-12-02, com o sim do usuário ("vamos pelo recomendado"), o volume existente ficou com ollama.enable e notes.enable em false e ui.banners só com seguranca. O volume não foi recriado e o container não foi iniciado.

## Problem

Hoje o chat roda na imagem pronta `ghcr.io/open-webui/open-webui:main` (`sha256:ff7f7cbb4545aacec2c22d085b2bc406b299c119bd98747421124a1a6c03795f`), onde a coluna da esquerda pertence ao upstream e não aceita menus próprios por configuração. Por isso, `Uso e limites` e `Registros` ficaram pendurados na faixa `INFORMAÇÃO` (`menu-switch`, tipo `info`) no topo do chat em vez de aparecerem como menus na coluna da esquerda, enquanto `Notas` e `Espaço de Trabalho` continuam ocupando a coluna (inclusive para o administrador, para quem `Sidebar.svelte` ignora as flags de permissão). Quando a pessoa abre `localhost:8000/uso` ou `localhost:8000/registros`, sai da porta `3000` e cai no HTML claro do `switch`, fora do tema escuro e da estrutura visual do Open WebUI. Além disso, o seletor de modelos do chat lista `qwen2.5:7b` diretamente do Ollama (`ollama.enable = true` persistido no volume `open-webui`) ao lado de `setor-financeiro`, `setor-juridico` e `setor-rh`; escolher `qwen2.5:7b` no seletor pula o `switch`, os limites, o registro e as regras das três rotas antes da tag de `12/12/2026` e da banca de `15/12/2026`.

Quando esta entrega entrar, o serviço `open-webui` sobe a partir da cópia própria e fixa do frontend neste repositório sobre o mesmo volume (preservando contas e canais): a coluna da esquerda traz `Uso e limites` e `Registros` sem `Notas` nem `Espaço de Trabalho`, a faixa `menu-switch` desaparece ficando apenas o aviso de segurança literal, o seletor do chat oferece somente os três setores (`setor-financeiro`, `setor-juridico`, `setor-rh`), e `Uso e limites` e `Registros` abrem dentro do próprio Open WebUI (`localhost:3000/uso` e `localhost:3000/registros`) no mesmo padrão visual do chat, consumindo a API já existente do `switch` identificada pelo cookie `token`.

## Shape

Reutiliza o runtime e backend já em execução de `ghcr.io/open-webui/open-webui@sha256:ff7f7cbb4545aacec2c22d085b2bc406b299c119bd98747421124a1a6c03795f` com o código-fonte SvelteKit da revisão exata da imagem (`926f826eaef6179c092a936eede6c7363e425975`, Open WebUI `0.13.5`) em `open-webui/`, além de `switch.api`, `switch.session`, `switch.usage`, `switch.limits`, `switch.pricing`, `switch.router`, `switch.store` e `switch.page` sem recriar o chat do zero e sem absorver o frontend no `switch`. Toda regra que muda resultado — escolha das três rotas, tetos, limites, bônus, escopo por perfil, ordenação e filtros de registros, frase de segurança, precedência do cookie `token` sobre `X-User-Email`/`user_email`, política de CORS credenciado para `OPENWEBUI_PUBLIC_URL` e contratos determinísticos de `docker-compose.yml` e da cópia `open-webui/` — roda onde `python -m pytest` alcança (complementada por `npm run build` da cópia e uso real no browser em `1280x800`).

1. No build da imagem (conforme door 1), `open-webui` (door 1) compila o frontend SvelteKit copiado neste repositório via `Dockerfile` próprio e substitui `/app/build` sobre a imagem fixa `sha256:ff7f7cbb4545aacec2c22d085b2bc406b299c119bd98747421124a1a6c03795f`, montando o mesmo volume `open-webui:/app/backend/data`.
2. Pessoa autenticada no `open-webui` (door 1) vê apenas o banner `seguranca` (conforme door 3), escolhe no seletor apenas `setor-financeiro`, `setor-juridico` ou `setor-rh` (com modelos `ollama` filtrados na cópia e `ENABLE_OLLAMA_API` desligado, conforme door 3), e aciona `Uso e limites` (`/uso`) ou `Registros` (`/registros`) direto na coluna da esquerda (`Sidebar.svelte` em `open-webui`, door 3), sem `Notas` nem `Espaço de Trabalho`.
3. As telas SvelteKit `/uso` e `/registros` em `open-webui` (door 3) chamam `GET /api/uso`, `GET /api/registros`, `PUT /api/setores/{slug}/teto`, `PUT /api/pessoas/{email}/limite`, `POST /api/pessoas/{email}/bonus` e `POST /api/setores/{slug}/bonus` em `switch.api` (exists) com `credentials: "include"`, recebendo cabeçalhos CORS restritos a `OPENWEBUI_PUBLIC_URL` (conforme door 2).
4. `switch.api` (exists) delega a identificação a `switch.session` (exists), que valida o cookie `HttpOnly` `token` em `GET {OPENWEBUI_BASE_URL}/api/v1/auths/` no próprio `open-webui` (door 1), mantendo precedência do cookie válido sobre `X-User-Email`/`user_email` e `503` sem fallback quando a validação falha.
5. `switch.api` (exists) consulta `switch.store` (exists) e calcula o retorno em `switch.usage` (exists) ou aplica `switch.limits` (exists), devolvendo o JSON exato do perfil (`admin`, `gestor` ou `colaborador`), enquanto `switch.page` (exists) permanece intacto como fallback técnico na porta `8000`.
6. out: `open-webui` renderiza `/uso` e `/registros` no tema visual nativo do chat ao lado da coluna da esquerda, preservando o mês escolhido ao alternar entre as duas telas e mantendo a rota de número em `qwen2.5:7b` exclusivamente por dentro do `switch`.

```mermaid
sequenceDiagram
    participant U as Navegador (localhost:3000)
    participant OW as open-webui (door 1)
    participant API as switch.api (exists)
    participant SES as switch.session (exists)
    participant DB as switch.store (exists)
    participant USG as switch.usage (exists)
    participant LIM as switch.limits (exists)
    participant PG as switch.page (exists)
    U->>OW: 1-2. Abre /uso ou /registros na coluna da esquerda (sem menu-switch, sem Notas/Workspace, seletor sem qwen2.5:7b)
    U->>API: 3. fetch /api/uso, /api/registros ou PUT/POST limites/bonus (credentials: include, CORS door 2)
    API->>SES: 4. resolve(request, user_email) com cookie token
    SES->>OW: 4. GET /api/v1/auths/ (Bearer token)
    OW-->>SES: 4. 200 {email} ou 401/403
    SES-->>API: 4. E-mail resolvido (cookie prevalece) ou 503
    API->>DB: 5. user_by_email / snapshot / set_cap / set_limit / bonus
    API->>USG: 5. report + present / present_registros
    API->>LIM: 5. parse_token_amount / validações de teto e reserva
    API-->>U: 6. JSON do perfil + CORS para localhost:3000 (switch.page permanece na porta 8000)
    Note over PG: 5. Mantido intacto na porta 8000 para os testes existentes
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | `Uso e limites` (`/uso`) e `Registros` (`/registros`) passam a ser rotas internas da cópia do Open WebUI em `http://localhost:3000/uso` e `http://localhost:3000/registros`, abertas pela coluna da esquerda no mesmo padrão visual do chat. No seletor do chat, apenas os três modelos de setor do `switch` ficam disponíveis (`qwen2.5:7b` deixa de ser listado diretamente no Open WebUI e segue usado apenas na rota de número via `switch` -> LiteLLM -> Ollama). |
| stored data | Nada é recriado nem apagado. O volume `open-webui` (8 contas, grupos `Financeiro`, `Jurídico`, `RH` e canais `#financeiro`, `#juridico`, `#rh`) e `data/switch.db` (com os 5 turnos reais já gravados) são preservados. Em 2026-12-02 as chaves `ollama.enable`, `notes.enable` e `ui.banners` em `webui.db` foram alinhadas no volume existente, sem apagar dados e sem iniciar o container. |
| readers | `Sidebar.svelte`, `+layout.svelte` e as novas rotas `(app)/uso` e `(app)/registros` em `open-webui/`; `switch/api.py` (adição de `CORSMiddleware` credenciado para `OPENWEBUI_PUBLIC_URL`, mantendo `switch/session.py` e `switch/page.py` intactos); `docker-compose.yml` (`build: ./open-webui`, remoção de `menu-switch`, flags nativas de `AD-010` e `ENABLE_OLLAMA_API: "false"`); `tests/test_compose.py` e `tests/test_limits.py` (`test_migration_keeps_the_four_real_events` ajustado para preservar os 4 primeiros eventos aceitando `>= 4` linhas reais em `data/switch.db`). |

```mermaid
erDiagram
    Sector ||--o{ User : "tem"
    User ||--o{ UsageEvent : "gera"
    Sector ||--o{ UsageEvent : "agrupa"
```

New: nothing - read only para o schema (`data/switch.db` e `webui.db` não ganham tabelas nem colunas novas).

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `GET /uso` (`open-webui` porta `3000`) | sessão ativa do Open WebUI (`localStorage.token` + cookie `token`), query opcional `month`, `machine_monthly_usd` | Tela SvelteKit `Uso e limites` no padrão visual do chat ao lado da coluna da esquerda, renderizando os dados e ações do perfil retornado por `GET /api/uso` | `200`, `302`, `403`, `503` | Pessoa autenticada no Open WebUI pertencente ao elenco; sem login no Open WebUI redireciona para `/auth` (`302`/navegação cliente); fora do elenco exibe erro `403`; falha de sessão exibe erro `503` |
| `GET /registros` (`open-webui` porta `3000`) | sessão ativa do Open WebUI (`localStorage.token` + cookie `token`), query opcional `month`, `event_type`, `route` | Tela SvelteKit `Registros` no padrão visual do chat ao lado da coluna da esquerda, com filtros e tabela retornados por `GET /api/registros` | `200`, `302`, `403`, `503` | Pessoa autenticada no Open WebUI pertencente ao elenco; sem login redireciona para `/auth` (`302`/navegação cliente); fora do elenco exibe `403`; falha de sessão exibe `503` |
| `GET /api/uso`, `GET /api/registros`, `PUT /api/setores/{slug}/teto`, `PUT /api/pessoas/{email}/limite`, `POST /api/pessoas/{email}/bonus`, `POST /api/setores/{slug}/bonus` (`switch` porta `8000`) | cookie `token` (com `Origin: http://localhost:3000` e `credentials: "include"`), fallback `X-User-Email` / `user_email`, parâmetros atuais e `OPTIONS` preflight | Mesmo JSON atual + cabeçalhos CORS `Access-Control-Allow-Origin: {OPENWEBUI_PUBLIC_URL}` e `Access-Control-Allow-Credentials: true` apenas para a origem do chat | `200`, `403`, `404`, `422`, `503` | Mesmas regras de perfil atuais via `switch.session` (cookie válido prevalece); origens fora de `OPENWEBUI_PUBLIC_URL` não recebem permissão CORS; não reconhecido ou sem permissão recebe `403` |

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Cópia fixa do frontend do Open WebUI em `open-webui/` presa ao digest em execução (`AD-017`) | `open-webui/` versiona o workspace frontend do commit `926f826eaef6179c092a936eede6c7363e425975` (`src/`, `static/`, `scripts/`, `crypto/`, `package.json`, `package-lock.json`, configs SvelteKit/Vite/Tailwind/TS e arquivos `LICENSE`, `LICENSE_HISTORY`, `LICENSE_NOTICE`, preservando logo e `#sidebar-webui-name` exigidos pela licença). `open-webui/Dockerfile` compila `/app/build` em `node:22-alpine3.20` e copia `/app/build` sobre `FROM ghcr.io/open-webui/open-webui@sha256:ff7f7cbb4545aacec2c22d085b2bc406b299c119bd98747421124a1a6c03795f`. Em `docker-compose.yml`, `open-webui` usa `build: ./open-webui` (sem `image: ghcr.io/open-webui/open-webui:main`), `volumes: [open-webui:/app/backend/data]` e `WEBUI_SECRET_KEY_FILE: ${WEBUI_SECRET_KEY_FILE:-/app/backend/data/.webui_secret_key}`. | (a) Continuar na imagem `:main` com `/static/loader.js` injetado — depende de seletores internos mutáveis de `:main` e não integra rotas nativas SvelteKit; (b) copiar `backend/` inteiro e reconstruir `python:3.12-slim-trixie` do zero — exige baixar e recompilar ~4 GB de PyTorch/Whisper/SentenceTransformers e deixa de prender o runtime diretamente ao digest `sha256:ff7f7cbb...` já validado; (c) fazer um chat do zero — excluído pelo `Out` do PRD. |
| 2. Comunicação browser -> `switch` via CORS credenciado restrito a `OPENWEBUI_PUBLIC_URL`, mantendo `switch/session.py` e `switch/page.py` (`AD-017`) | `switch/api.py` registra `CORSMiddleware` com `allow_origins=[public_url()]` (default `http://localhost:3000`), `allow_credentials=True`, `allow_methods=["GET", "PUT", "POST", "OPTIONS"]` e `allow_headers=["Content-Type", "X-User-Email"]`. As telas SvelteKit em `open-webui/` usam `PUBLIC_SWITCH_URL` (default `http://localhost:8000`) com `fetch(..., { credentials: "include" })`. `switch/session.py` e `switch/page.py` (`GET /uso` e `GET /registros` na porta `8000`) permanecem sem remoção. | (a) Absorver o frontend no `switch` ou embutir `<iframe>` de `localhost:8000/uso` — mantém o HTML claro fora do padrão visual do chat ou mistura camadas; (b) alterar o backend Python do Open WebUI para criar proxy reverso — acopla código Python dentro da imagem do Open WebUI fora do alcance de `pytest`; (c) apagar `switch/page.py` — descumpre "não apaga o switch" e quebra os testes de regressão existentes. |
| 3. Coluna da esquerda, banners e seletor de modelos controlados na cópia `open-webui/` + Compose (`AD-017`) | Em `Sidebar.svelte`, a navegação fixa da coluna da esquerda (expandida e recolhida, nos três perfis, ignorando `pinnedMenuItems` legados de `notes`/`workspace`) exibe `Uso e limites` (`href="/uso"`, `id="sidebar-uso-button"`) e `Registros` (`href="/registros"`, `id="sidebar-registros-button"`), removendo `Notas` e `Espaço de Trabalho` (e redirecionando `/notes` e `/workspace` para `/`). Em `+layout.svelte`, `banners` descarta `id === "menu-switch"` e `models` descarta itens com `owned_by === "ollama"`. Em `docker-compose.yml`, `WEBUI_BANNERS` declara apenas `id: "seguranca"` (`type: "warning"`, `title: "Aviso"`, `dismissible: false`, frase literal do PRD, sem `<a`), `ENABLE_OLLAMA_API: "false"`, `ENABLE_NOTES: "false"`, `ENABLE_CODE_EXECUTION: "false"`, `ENABLE_CODE_INTERPRETER: "false"`, `ENABLE_COMMUNITY_SHARING: "false"`, `ENABLE_API_KEYS: "${ENABLE_API_KEYS:-false}"`, `ENABLE_WEB_SEARCH: "false"`, `ENABLE_IMAGE_GENERATION: "false"`, `USER_PERMISSIONS_WORKSPACE_MODELS_ACCESS: "false"`, `USER_PERMISSIONS_WORKSPACE_KNOWLEDGE_ACCESS: "false"`, `USER_PERMISSIONS_WORKSPACE_PROMPTS_ACCESS: "false"`, `USER_PERMISSIONS_WORKSPACE_TOOLS_ACCESS: "false"`, `USER_PERMISSIONS_WORKSPACE_SKILLS_ACCESS: "false"`, `USER_PERMISSIONS_CHAT_CONTROLS: "false"`, `USER_PERMISSIONS_CHAT_EXPORT: "false"`, `USER_PERMISSIONS_CHAT_IMPORT: "false"` e `USER_PERMISSIONS_CHAT_FILE_UPLOAD: "true"`. | Confiar apenas em variáveis de ambiente do `docker-compose.yml` — falha em dois pontos reais já observados: `webui.db` mantém `ollama.enable = true`, `notes.enable = true` e `ui.banners` gravados anteriormente (`ENABLE_PERSISTENT_CONFIG=true`), e `Sidebar.svelte` exibe `Espaço de Trabalho` para `role === "admin"` mesmo com todas as permissões `USER_PERMISSIONS_WORKSPACE_*` desligadas. |

- Nothing else in this change is hard to reverse

## Criteria

### S1: Cópia fixa do Open WebUI no Compose, coluna da esquerda limpa e seletor só com setores (P1)

O repositório passa a conter a cópia fixa do frontend do Open WebUI presa ao digest em execução, com `Uso e limites` e `Registros` na coluna da esquerda, sem `Notas`, sem `Espaço de Trabalho`, sem a faixa `menu-switch` e sem `qwen2.5:7b` no seletor do chat, mantendo `python -m pytest` verde.

**Acceptance Criteria**

1. WHEN `open-webui/Dockerfile` e `open-webui/package.json` são lidos THEN o estágio final de runtime SHALL referenciar literalmente `ghcr.io/open-webui/open-webui@sha256:ff7f7cbb4545aacec2c22d085b2bc406b299c119bd98747421124a1a6c03795f` (nunca `:main`), copiando `/app/build` compilado a partir da revisão `926f826eaef6179c092a936eede6c7363e425975` (`version` `"0.13.5"`) e preservando `open-webui/LICENSE`, `open-webui/LICENSE_HISTORY`, `open-webui/LICENSE_NOTICE`, o ícone da barra lateral e `#sidebar-webui-name`
   - `FROM ghcr.io/open-webui/open-webui:main` em `open-webui/Dockerfile` → falha no teste; `FROM ghcr.io/open-webui/open-webui@sha256:ff7f7cbb4545aacec2c22d085b2bc406b299c119bd98747421124a1a6c03795f` com `COPY --from=build /app/build /app/build` → aceito
2. WHEN `docker-compose.yml` é lido THEN o serviço `open-webui` SHALL usar `build: ./open-webui` (sem `image:`), manter o volume `open-webui:/app/backend/data`, declarar `ENABLE_CHANNELS: "True"`, `USER_PERMISSIONS_CHAT_FILE_UPLOAD: "true"`, `ENABLE_OLLAMA_API: "false"`, `ENABLE_NOTES: "false"` e as demais flags de `Landing` door 3, declarar em `WEBUI_BANNERS` exclusivamente um item `id: "seguranca"` (`type: "warning"`, `title: "Aviso"`, `dismissible: false`, `content` idêntico à frase de segurança literal do PRD e sem `<a`), manter `OPENWEBUI_BASE_URL` e `OPENWEBUI_PUBLIC_URL` no serviço `switch` sem `depends_on` circular e não expor nenhum valor literal em linhas com `KEY`, `PASSWORD` ou `SECRET`
   - Presença de `menu-switch` ou `ghcr.io/open-webui/open-webui:main` em `docker-compose.yml` → falha no teste; apenas `seguranca` + `build: ./open-webui` → aceito
3. WHEN colaborador, gestor ou administrador abre o chat em `open-webui` (com a barra lateral aberta ou recolhida) THEN a coluna da esquerda SHALL exibir os itens `Uso e limites` (`href="/uso"`, `id="sidebar-uso-button"`) e `Registros` (`href="/registros"`, `id="sidebar-registros-button"`) com `aria-current="page"` quando na respectiva rota, e SHALL NOT exibir `Notas` (`/notes`) nem `Espaço de Trabalho` (`/workspace`), mesmo que a conta seja `admin` ou possua `pinnedMenuItems` antigos salvos nas configurações do usuário; WHEN alguém navega para `/notes` ou `/workspace` THEN o frontend SHALL redirecionar para `/`
   - Administrador com `pinnedMenuItems: ["notes", "workspace"]` salvo no banco → vê `Uso e limites` e `Registros`, não vê `Notas` nem `Espaço de Trabalho`
4. WHEN os modelos disponíveis e os banners são carregados em `open-webui` THEN o frontend SHALL descartar qualquer banner com `id === "menu-switch"` (preservando o banner `seguranca` com a frase literal do PRD) e SHALL descartar da lista `$models` qualquer modelo com `owned_by === "ollama"`, de modo que o seletor do chat exiba apenas `setor-financeiro`, `setor-juridico` e `setor-rh`, enquanto `litellm/config.yaml` e `switch/router.py` mantêm `local-qwen` (`ollama_chat/qwen2.5:7b`) para a rota de número
   - Backend do Open WebUI retornando `[setor-financeiro, setor-juridico, setor-rh, qwen2.5:7b (owned_by: "ollama")]` → seletor mostra apenas os três setores; pergunta com CPF formatado em `setor-financeiro` → continua respondida por `local-qwen` dentro do `switch`
5. WHEN `python -m pytest` é executado na raiz do repositório THEN `tests/test_limits.py::test_migration_keeps_the_four_real_events` SHALL preservar intactos todos os eventos reais de `data/switch.db` (`len >= 4`, mantendo os totais `[367, 375, 675, 733]` nas quatro primeiras posições) e verificar que `Store.init()` numa cópia não altera nem apaga nenhuma linha existente, sem falhar quando novos turnos reais são gravados em `data/switch.db`
   - `data/switch.db` com os 5 turnos reais atuais → teste passa sem apagar o 5º turno; se um dos 4 turnos históricos iniciais mudar → teste falha

### S2: Tela nativa `Uso e limites` (`/uso`) dentro do Open WebUI nos três perfis (P1)

Colaborador, gestor e administrador clicam em `Uso e limites` na coluna da esquerda e usam a tela `/uso` dentro do próprio Open WebUI (`localhost:3000/uso`), no padrão visual escuro/claro do chat, com todas as leituras e edições de teto, limite e bônus processadas pelo `switch` via cookie `token`.

**Acceptance Criteria**

6. WHEN uma requisição ou preflight `OPTIONS` chega às rotas `/api/*` de `switch` com `Origin` igual a `OPENWEBUI_PUBLIC_URL` (definido em `Landing` door 2) THEN `switch.api` SHALL responder com `Access-Control-Allow-Origin` igual a `OPENWEBUI_PUBLIC_URL` e `Access-Control-Allow-Credentials: true` para `GET`, `PUT`, `POST` e `OPTIONS`, mantendo `switch/session.py` e `switch/page.py` (`GET /uso` e `GET /registros` na porta `8000`) sem regressão; IF `Origin` for diferente de `OPENWEBUI_PUBLIC_URL` THEN `switch.api` SHALL NOT emitir `Access-Control-Allow-Origin` para aquela origem
   - `OPTIONS /api/setores/financeiro/teto` com `Origin` de `OPENWEBUI_PUBLIC_URL` → `200` com `Access-Control-Allow-Credentials: true`; mesma chamada com `Origin` externa desconhecida → sem `Access-Control-Allow-Origin`
7. WHEN administrador, gestor ou colaborador clica em `Uso e limites` (`#sidebar-uso-button`) na coluna da esquerda (em viewport `1280x800`) THEN o `open-webui` SHALL abrir `/uso` na mesma aba sem sair da porta `3000`, mantendo a coluna da esquerda visível, sem rolagem horizontal da página (`scrollWidth <= clientWidth`), usando os tokens visuais nativos do Open WebUI (`bg-base-0 dark:bg-base-900`, `text-base-700 dark:text-base-100`), exibindo a identificação `<nome> · <perfil>`, a frase de segurança literal do PRD (`safety`), o seletor `#month` (`input[type="month"]`) e buscando `GET /api/uso` com `credentials: "include"` sem expor `user_email` na URL
   - Trocar `#month` para `2026-10` em `/uso` → atualiza `?month=2026-10` na barra de endereço e recarrega os dados daquele mês via `GET /api/uso?month=2026-10`
8. WHEN o administrador abre `/uso` em `open-webui` THEN a tela SHALL exibir o bloco `Empresa` (tokens totais, custo formatado, turnos `número · simples · forte` e `"A empresa não tem teto."`), o bloco `Economia estimada` (`Rota simples`, `Rota de número`, `Total bruto`, todos terminando em `estimado`, mais `"custo da máquina não incluído"` quando `machine_monthly_usd` não for informado ou `Saldo estimado` e `Máquina no mês` quando informado na query string), o bloco `Setores` (com `Teto · distribuído · reserva` ou `"o administrador ainda não definiu o teto do setor"`, aviso `"nenhum uso neste mês"` para setor sem uso, tabela de pessoas com percentual/estado, e controles `Salvar teto` e `Subir teto do mês`), o bloco `Modelos` (ou `"Nenhum modelo neste mês."`) e o bloco `Registros` (ou `"Nenhum registro neste mês."`); WHEN o administrador aciona `Salvar teto` ou `Subir teto do mês` THEN a tela SHALL enviar `PUT /api/setores/{slug}/teto` ou `POST /api/setores/{slug}/bonus` ao `switch`, recarregar `/api/uso` em caso de `200`, ou exibir a mensagem de erro retornada pelo `switch` em `#form-error` em caso de `422`/`403`
   - Administrador tenta salvar teto menor que o total já distribuído no setor → `switch` devolve `422` e a tela mostra o `detail` em `#form-error` mantendo os números anteriores
9. WHEN o gestor abre `/uso` em `open-webui` THEN a tela SHALL exibir apenas o próprio setor (sem bloco `Empresa` e sem outros setores), com `Economia estimada`, dados do setor, `Modelos`, `Registros` do setor e, em cada linha de pessoa do setor, os controles `Salvar limite` (aceitando vazio para limpar para `null` `"sem limite"` ou inteiro `>= 0`) e `Dar bônus` (inteiro `> 0` no mês selecionado); WHEN o gestor aciona `Salvar limite` ou `Dar bônus` THEN a tela SHALL enviar `PUT /api/pessoas/{email}/limite` ou `POST /api/pessoas/{email}/bonus` ao `switch`, atualizar o painel em `200` ou mostrar o `detail` em `#form-error` em `422`/`403`
   - Helena (`gestor.financeiro@empresa.ficticia`) abre `/uso` → vê `Helena Prado · Gestor` e `Financeiro`, não vê `Empresa`, `Jurídico` nem `RH`, e consegue definir limite e bônus dentro da reserva
10. WHEN o colaborador abre `/uso` em `open-webui` THEN a tela SHALL exibir apenas os dados dele (`<tokens> tokens no mês`, `"Seu gestor ainda não definiu o seu limite."` quando sem limite ou `Limite do mês (rota forte): <gasto> / <efetivo> tokens (<pct>%)`, estado `acima de 80%` / `bloqueado`, aviso literal aos 80%, contagem `número · simples · forte` e tabela `Turnos` sem coluna de custo ou `"Nenhum turno neste mês."`) e SHALL NOT exibir nenhum valor em dinheiro (`US$`), `Economia estimada`, `Modelos` ou dados de outra pessoa
    - Ana (`ana@empresa.ficticia`) abre `/uso` → vê `Ana Lima · Colaborador`, seus tokens e limite, e zero ocorrências de `US$` na tela
11. IF `GET /api/uso` responder `403` ou `503` (ou falhar por rede) quando `/uso` é aberta em `open-webui` THEN a tela SHALL exibir a mensagem de erro correspondente em português (`detail` retornado pelo `switch` ou aviso de indisponibilidade) sem renderizar números vazios fabricados e mantendo a coluna da esquerda navegável
    - Sessão de conta fora do elenco (`403`) → exibe `"Não reconheço este usuário."`; falha de sessão (`503`) → exibe `"Não foi possível confirmar sua sessão no chat agora. Tente novamente."`

### S3: Tela nativa `Registros` (`/registros`) dentro do Open WebUI com filtros e mês sincronizado (P1)

Colaborador, gestor e administrador clicam em `Registros` na coluna da esquerda, filtram eventos por mês, tipo e rota no mesmo padrão visual do chat e alternam entre `Uso e limites` e `Registros` mantendo o mês escolhido.

**Acceptance Criteria**

12. WHEN administrador, gestor ou colaborador clica em `Registros` (`#sidebar-registros-button`) na coluna da esquerda (em viewport `1280x800`) THEN o `open-webui` SHALL abrir `/registros` na mesma aba na porta `3000`, sem rolagem horizontal da página (`scrollWidth <= clientWidth`), no padrão visual nativo do Open WebUI, exibindo `<nome> · <perfil>`, os controles `#month`, `#event_type` (`Todos os tipos`, `turno`, `bloqueado por limite`, `entrada recusada`, `anexo recusado`) e `#route` (`Todas as rotas`, `número`, `simples`, `forte`) e buscando `GET /api/registros` com `credentials: "include"`
    - Alterar `#event_type` para `blocked_by_limit` ou `#route` para `forte` → atualiza a query string (`event_type`, `route`, `month`) sem `user_email` e recarrega as linhas de `GET /api/registros`
13. WHEN `/registros` renderiza a tabela de eventos em `open-webui` THEN para administrador e gestor a tabela SHALL mostrar as colunas `Quando`, `Quem`, `Setor`, `Tipo`, `Rota`, `Motivo`, `Modelo`, `Tokens` e `Custo` (no alcance de empresa toda para admin e do próprio setor para gestor), e para colaborador SHALL mostrar apenas os próprios registros **sem** a coluna `Custo` e **sem** `US$`; IF não houver eventos para o filtro selecionado THEN a tabela SHALL exibir `"Nenhum registro neste mês."`
    - Ana em `/registros` → vê apenas eventos de `ana@empresa.ficticia`, sem coluna `Custo` e sem `US$`; mês sem eventos → exibe `"Nenhum registro neste mês."`
14. WHEN a pessoa seleciona um mês em `#month` em `/uso` (ou `/registros`) e em seguida clica em `Registros` (ou `Uso e limites`) na coluna da esquerda THEN a navegação SHALL preservar `?month=AAAA-MM` na rota de destino e carregar diretamente aquele mês
    - Em `/uso` após trocar `#month` para `2026-10`, clicar em `#sidebar-registros-button` → abre `/registros?month=2026-10` com `#month` igual a `2026-10`

## Out of scope

| Excluded | Why |
| --- | --- |
| Implementar código, copiar o código-fonte de `open-webui/`, construir imagem Docker ou recriar/reiniciar containers nesta sessão | Explicitamente fora desta sessão no pedido do usuário; esta sessão fecha apenas o planejamento |
| Fazer o chat do zero | Fora do recorte no `Out` do PRD |
| Absorver o frontend no `switch` ou remover `switch/session.py` e `switch/page.py` | Decisão do pedido e escolha `keep_switch_page_add_cors`: o `switch` continua dono das regras e da API onde `pytest` alcança |
| Recriar o volume `open-webui`, os canais `#financeiro`, `#juridico` e `#rh` ou as oito contas do elenco | Decisão fechada (`AD-007`, `AD-016`, `AD-017` e pedido) |
| Alterar `cheap-gemini`, a frase de segurança literal, `machine_monthly_usd` ou `medicoes/` | Decisões fechadas (`AD-012`, `AD-014`, `AD-015` e pedido); `medicoes/` continua fora do Git |
| Apagar ou reescrever `AD-008`, `AD-010` e `AD-016` em `.specs/STATE.md` | Decisão explícita do pedido: permanecem como o registro do que valeu para a imagem pronta, entrando a `AD-017` nova |
| Uso de preparação, `git push`, pull request, merge e deploy | Fora desta sessão; cada ato exige um sim explícito (`AGENTS.md`) |
| Ler `fde-acesso.txt` ou registrar valor de chave ou senha no repositório ou no chat | Regra de segredos de `AGENTS.md` e instrução expressa do pedido |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Formato da cópia e build da imagem `open-webui` | Copiar apenas o frontend da revisão `926f826eaef6179c092a936eede6c7363e425975` em `open-webui/` e compilar `/app/build` sobre `FROM ghcr.io/open-webui/open-webui@sha256:ff7f7cbb4545aacec2c22d085b2bc406b299c119bd98747421124a1a6c03795f` | Opção `frontend_over_digest` escolhida pelo usuário: prende ao digest em execução sem recompilar ~4 GB de backend Python/ML | y |
| Rotas HTML antigas em `switch/page.py` e comunicação entre portas `3000` e `8000` | Manter `GET /uso` e `GET /registros` em `switch/page.py` na porta `8000` e liberar `CORSMiddleware` credenciado para `OPENWEBUI_PUBLIC_URL` consumir `/api/*` | Opção `keep_switch_page_add_cors` escolhida pelo usuário: não apaga o `switch` e preserva todos os testes atuais em `pytest` | y |
| Quinto turno real em `data/switch.db` | Preservar os 5 turnos reais em `data/switch.db` e ajustar `test_migration_keeps_the_four_real_events` para exigir `>= 4` mantendo os 4 primeiros intactos | Opção `keep_events_fix_test` escolhida pelo usuário: respeita consumo real já gasto e destrava `python -m pytest` | y |
| Sincronia das chaves persistidas em `webui.db` na subida futura do build | Na sessão de build (quando o usuário autorizar subir o container novo), atualizar `ollama.enable = false`, `notes.enable = false` e `ui.banners` (apenas `seguranca`) em `webui.db` sem recriar o volume, além da filtragem defensiva no próprio código do frontend | `ENABLE_PERSISTENT_CONFIG` mantém valores antigos em `webui.db`; combinar o filtro no código da cópia com o ajuste das chaves garante consistência também no backend do Open WebUI | y - 2026-12-02, user: "vamos pelo recomendado" |
| Preservação de licença e marca do Open WebUI | Manter `LICENSE`, `LICENSE_HISTORY`, `LICENSE_NOTICE`, o ícone da barra lateral e `#sidebar-webui-name` intactos na cópia `open-webui/` | Exigência explícita da licença nos comentários de `Sidebar.svelte` e `+layout.svelte` do Open WebUI `0.13.5` | n |

**Open questions:** none - all resolved or logged above.

## Differences from the source

None - the product matches the source (`.prd/chat-corporativo-com-switch.md`, `AGENTS.md` e `AD-017` em `.specs/STATE.md`, sem reabrir Boundary nem Journey).

## Sources

- `.prd/chat-corporativo-com-switch.md` - binding - Boundary (`Out`: chat feito do zero; `In`: perfis, página de uso, limites, bônus, registros, frase de segurança literal) e Journey
- `.specs/STATE.md` (`AD-008`, `AD-010`, `AD-011`, `AD-012`, `AD-014`, `AD-015`, `AD-016`, `AD-017`) - binding - preservação do histórico da imagem pronta, abertura da cópia fixa do frontend presa ao digest `sha256:ff7f7cbb...` e manutenção do `switch`
- `AGENTS.md` - binding - precedência, método `tlc-spec-lean`, testes com `python -m pytest`, política de segredos e aprovação explícita para Git/Docker
- `.specs/features/menus-open-webui/plan.md`, `docker-compose.yml`, `switch/session.py` e `switch/page.py` - reference - contrato já entregue de sessão por cookie `token`, rotas `/api/*` e HTML atual da porta `8000`
