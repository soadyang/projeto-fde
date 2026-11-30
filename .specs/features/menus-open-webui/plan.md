# Menus no Open WebUI

**Approved**: 2026-11-30 - user: "Aprovo o plan.md e autorizo o commit local com menus-open-webui/ + STATE.md (AD-015 e AD-016), sem push"
**Settled mid-build:** none
**Review:** sent at 7628d64
**Fix pass:** done - os testes passam a exigir a frase literal do 503, um erro de conexão, os títulos dos banners e o listener de mudança do mês. O banner no Open WebUI em execução e o quinto evento de data/switch.db ficam à espera de um sim.

## Problem

Hoje o único acesso às páginas do `switch` dentro do Open WebUI é o link `"Ver uso e limites"` misturado ao fim do banner de segurança em `WEBUI_BANNERS` (`docker-compose.yml`), apontando para `http://localhost:8000/uso` em nova aba sem enviar identificação. Como `switch/api.py` exige `X-User-Email` ou `user_email`, qualquer pessoa do elenco — colaborador, gestor ou administrador — que clica no link recebe HTTP `403` (`"Não reconheço este usuário."`) e precisa montar manualmente `?user_email=...` na URL para entrar no próprio painel. Também não existe atalho direto no Open WebUI para `/registros` nem barra de navegação completa em `/uso` e `/registros` mostrando quem está logado e permitindo voltar ao chat na mesma aba. Na demonstração de 6 minutos na banca (15/12/2026, sobre a tag de 12/12/2026), depender de editar query strings à mão quebra o fluxo de mostrar colaborador, gestor e administrador cada um no seu perfil.

Quando esta entrega entrar, quem estiver logado no Open WebUI vê um segundo banner fixo de navegação (separado do aviso de segurança literal) com acesso direto em 1 clique a `Uso e limites` e `Registros` na mesma aba, chega automaticamente identificado no próprio perfil pelo cookie de sessão do Open WebUI (sem plugin, sem frontend próprio e sem `?user_email=` na URL), e navega de volta ao chat ou entre `/uso` e `/registros` por uma barra de menu no padrão visual das páginas de uso.

## Shape

Reutiliza o Open WebUI nativo (`WEBUI_BANNERS` e o cookie `HttpOnly` `token` emitido em `POST /api/v1/auths/signin` e validado em `GET /api/v1/auths/`), `switch.api`, `switch.usage`, `switch.page` e `switch.store`, sem plugin, sem frontend próprio (`AD-008`), sem JS/CSS injetado (`AD-010`) e sem migração de banco. Toda regra que muda resultado — resolução do visualizador a partir do cookie `token` do Open WebUI, precedência sobre `X-User-Email`/`user_email`, tratamento de sessão inválida ou Open WebUI indisponível, omissão de `user_email` na URL quando autenticado por cookie e construção da barra de menu por perfil — roda em módulos Python em `switch/` cobertos diretamente por `python -m pytest`.

1. Pessoa logada no Open WebUI (`http://localhost:3000`, `open-webui` exists) vê o banner de segurança (`seguranca`) e o banner de menu (`menu-switch`, door 2) e clica em `Uso e limites` (`/uso`) ou `Registros` (`/registros`) na mesma aba; o navegador envia automaticamente o cookie `HttpOnly` `token` (compartilhado entre portas de `localhost`) para `switch.api` (exists).
2. `switch.api` (exists) delega a resolução da identidade para `switch.session` (new, door 1): quando o cookie `token` está presente, `switch.session` consulta `GET {OPENWEBUI_BASE_URL}/api/v1/auths/` (`http://open-webui:8080/api/v1/auths/`) com `Authorization: Bearer <token>`.
3. `switch.session` (new) decide a precedência (door 1): se a sessão no Open WebUI for válida (`200` com `email`), esse e-mail prevalece sobre qualquer `X-User-Email` ou `user_email`; se o Open WebUI retornar `401`/`403` (sessão expirada/encerrada) ou não houver cookie, entra o fallback `X-User-Email` e depois `user_email`; se houver erro de rede/timeout/5xx ao validar um cookie presente, responde `503` sem cair no fallback.
4. `switch.api` (exists) busca o e-mail resolvido em `switch.store` (exists): se não pertencer ao elenco (ou faltar identificação), responde `403` (`"Não reconheço este usuário."`); pertencendo ao elenco, executa `switch.usage` (exists) ou as rotas de escrita de teto, limite e bônus no alcance exato do perfil (`admin`, `gestor` ou `colaborador`).
5. `switch.page` (exists) renderiza `/uso` e `/registros` com a barra de menu no padrão visual das páginas de uso (`Chat`, `Uso e limites`, `Registros`, item ativo e nome + perfil da pessoa identificada), preservando o mês escolhido ao alternar entre `/uso` e `/registros` e omitindo `user_email` das URLs e chamadas `fetch` quando a autenticação vier do cookie.
6. out: HTML de `/uso` ou `/registros` (ou JSON de `/api/*`) no perfil da pessoa logada, navegando de volta para `OPENWEBUI_PUBLIC_URL` (`http://localhost:3000`) na mesma aba.

```mermaid
sequenceDiagram
    participant U as Navegador (localhost)
    participant OW as open-webui (exists)
    participant API as switch.api (exists)
    participant SES as switch.session (new, door 1)
    participant DB as switch.store (exists)
    participant PG as switch.page (exists)
    U->>OW: 1. Clica em Uso e limites ou Registros no banner menu-switch (door 2)
    U->>API: 1. GET /uso ou /registros com Cookie token=...
    API->>SES: 2. Resolve identidade (cookie, X-User-Email, user_email)
    SES->>OW: 2. GET http://open-webui:8080/api/v1/auths/ (Bearer token)
    OW-->>SES: 3. 200 {email} ou 401/403
    SES-->>API: 3. E-mail resolvido + origem (cookie ou fallback) ou 503
    API->>DB: 4. user_by_email(email)
    DB-->>API: 4. Perfil do elenco (admin, gestor ou colaborador)
    API->>PG: 5. Renderiza tela com barra de menu e perfil
    PG-->>U: 6. HTML na mesma aba com links Chat, Uso e limites e Registros
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | A identificação do visualizador em `/uso`, `/registros` e `/api/*` (`_viewer` / `_viewer_email` em `switch/api.py`) deixa de aceitar apenas `X-User-Email` ou `user_email` e passa a priorizar o cookie `token` validado no Open WebUI (`AD-016`), mantendo `X-User-Email` e `user_email` apenas como fallback quando não há cookie válido. |
| stored data | Nada a migrar. Nenhuma tabela ou coluna é alterada em `data/switch.db`, e nenhum dado do volume `open-webui` (canais `#financeiro`, `#juridico`, `#rh` e contas do elenco) é recriado. |
| readers | `switch.page` (`/uso` nos três perfis e `/registros`), `switch.api` (todas as rotas `/uso`, `/registros`, `/api/uso`, `/api/registros`, `/api/setores/*` e `/api/pessoas/*`) e `tests/test_compose.py` (que hoje checa o link único antigo `"Ver uso e limites"` com `target="_blank"` no banner único). |
| config | `docker-compose.yml` divide `WEBUI_BANNERS` em dois banners fixos (`seguranca` só com a frase literal do PRD e `menu-switch` com `Uso e limites` e `Registros` na mesma aba) e adiciona `OPENWEBUI_BASE_URL` e `OPENWEBUI_PUBLIC_URL` no serviço `switch` (sem criar `depends_on` circular). Como o volume `open-webui` já existe (`AD-007`), na etapa de build a configuração de banners também é espelhada em `ui.banners` (Admin Panel / endpoint nativo de banners) sem recriar o volume. |

```mermaid
erDiagram
    Sector ||--o{ User : "tem"
```

New: nothing - read only (`switch.store` continua apenas lendo `users` e `sectors` já existentes; nenhuma tabela ou coluna é adicionada).

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `GET /uso` | cookie `token` (opcional), header `X-User-Email` (fallback), query `user_email` (fallback), `month`, `machine_monthly_usd` | HTML no perfil resolvido com barra de menu (`Chat`, `Uso e limites` ativo, `Registros`, nome e perfil) | `200`, `403`, `422`, `503` | Elenco autenticado por cookie `token` válido ou fallback `X-User-Email`/`user_email`; ausente/desconhecido recebe `403`; falha ao validar cookie presente no Open WebUI recebe `503` |
| `GET /registros` | cookie `token` (opcional), header `X-User-Email` (fallback), query `user_email` (fallback), `month`, `event_type`, `route` | HTML no perfil resolvido com barra de menu (`Chat`, `Uso e limites`, `Registros` ativo, nome e perfil) | `200`, `403`, `422`, `503` | Elenco autenticado por cookie `token` válido ou fallback; ausente/desconhecido recebe `403`; falha ao validar cookie presente recebe `503` |
| `GET /api/uso`, `GET /api/registros`, `PUT /api/setores/{slug}/teto`, `PUT /api/pessoas/{email}/limite`, `POST /api/pessoas/{email}/bonus`, `POST /api/setores/{slug}/bonus` | cookie `token` (opcional), header `X-User-Email` (fallback), query `user_email` (fallback), mais parâmetros atuais de cada rota | JSON idêntico ao atual, no perfil e permissões da identidade resolvida | `200`, `403`, `404`, `422`, `503` | Mesmas regras de perfil já existentes, agora aceitando cookie `token` válido com precedência sobre `X-User-Email`/`user_email`; falha ao validar cookie presente recebe `503` |

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Contrato de sessão via cookie `token` do Open WebUI com precedência sobre `X-User-Email`/`user_email` (`AD-016`) | `switch.session` lê `request.cookies.get("token")` e valida via `GET {OPENWEBUI_BASE_URL}/api/v1/auths/` com `Authorization: Bearer <token>` (timeout curto, default `OPENWEBUI_BASE_URL=http://open-webui:8080`). Quando `200` com `email`, esse e-mail prevalece e ignora `X-User-Email`/`user_email`; em `401`/`403` ou sem cookie, aplica fallback `X-User-Email` -> `user_email`; em falha de rede/timeout/5xx com cookie presente, devolve HTTP `503` (`"Não foi possível confirmar sua sessão no chat agora. Tente novamente."`) sem fallback silencioso. | (a) Ler `WEBUI_SECRET_KEY` ou abrir o SQLite interno do Open WebUI — duplica segredo entre containers ou acopla o `switch` ao schema interno do Open WebUI; (b) dar precedência a `?user_email=` sobre o cookie — permitiria a um colaborador logado trocar o e-mail na barra de endereço para abrir o painel de gestor ou administrador. |
| 2. Menu nativo em dois banners no `WEBUI_BANNERS` (mesma aba) + barra de menu em `/uso` e `/registros` (`AD-016`) | Em `docker-compose.yml`, `WEBUI_BANNERS` declara exatamente dois itens `dismissible: false`: `id: "seguranca"` (`type: "warning"`, `title: "Aviso"`, `content` apenas com a frase literal de segurança do PRD) e `id: "menu-switch"` (`type: "info"`, `title: "Menu"`, `content: '<a href="http://localhost:8000/uso">Uso e limites</a> · <a href="http://localhost:8000/registros">Registros</a>'`, sem `target="_blank"`). Em `switch`, `OPENWEBUI_PUBLIC_URL` (default `http://localhost:3000`) define o destino do link `Chat` na barra de menu de `/uso` e `/registros`. | Injetar `/static/loader.js` e `/static/custom.css` ou fazer fork do frontend SvelteKit — viola a opção escolhida (100% nativo conforme `AD-008`, `AD-010` e `AD-011`) e acopla o menu ao DOM interno da imagem `open-webui:main`. |

- Nothing else in this change is hard to reverse

## Criteria

### S1: Identificação automática pelo cookie do Open WebUI e banners nativos no Compose (P1)

Quem está logado no Open WebUI clica em `Uso e limites` ou `Registros` no banner de menu e abre `/uso`, `/registros` e as operações de `/api/*` já no próprio perfil, sem passar `?user_email=` na URL e sem conseguir forjar outro perfil pela query string.

**Acceptance Criteria**

1. WHEN uma requisição chega a `/uso`, `/registros`, `/api/uso`, `/api/registros`, `PUT /api/setores/{slug}/teto`, `PUT /api/pessoas/{email}/limite`, `POST /api/pessoas/{email}/bonus` ou `POST /api/setores/{slug}/bonus` com cookie `token` válido no Open WebUI (`GET {OPENWEBUI_BASE_URL}/api/v1/auths/` retorna `200` com `email` do elenco) e sem `X-User-Email` nem `user_email` THEN o sistema SHALL autenticar o visualizador pelo e-mail devolvido pelo Open WebUI e responder `200` no alcance daquele perfil
   - Cookie de `ana@empresa.ficticia` em `GET /uso` → `200` visão colaborador sem valores em dinheiro (`US$`); cookie de `gestor.financeiro@empresa.ficticia` em `PUT /api/pessoas/ana@empresa.ficticia/limite` → `200`; cookie de `admin@empresa.ficticia` em `GET /api/uso` → `200` visão empresa toda
2. WHEN a requisição traz um cookie `token` válido no Open WebUI AND também traz `X-User-Email` ou `user_email` de outra pessoa THEN o sistema SHALL ignorar `X-User-Email` e `user_email` e usar apenas o e-mail do cookie de sessão
   - Cookie de `ana@empresa.ficticia` + `?user_email=admin@empresa.ficticia` em `GET /api/uso` → `200` com `viewer.role == "colaborador"` e sem `"company"` nem `"US$"`; cookie de `ana@empresa.ficticia` + header `X-User-Email: admin@empresa.ficticia` em `PUT /api/setores/financeiro/teto` → `403`
3. IF o cookie `token` for válido no Open WebUI mas o e-mail devolvido não estiver cadastrado no elenco do `switch` THEN o sistema SHALL responder `403` com `"Não reconheço este usuário."` e SHALL NOT cair no fallback de `X-User-Email` ou `user_email`
   - Cookie válido de `visitante@empresa.ficticia` + `?user_email=admin@empresa.ficticia` em `GET /uso` → `403` `"Não reconheço este usuário."`
4. IF a requisição não trouxer cookie `token` OU o Open WebUI responder `401`/`403` para o cookie enviado THEN o sistema SHALL aplicar o fallback `X-User-Email` e depois `user_email`, mantendo `403` com `{"detail": "Não reconheço este usuário."}` quando não houver e-mail válido no elenco
   - Sem cookie e sem `user_email` em `GET /uso` e `GET /api/uso` → `403` `{"detail": "Não reconheço este usuário."}`; cookie expirado (`401` do Open WebUI) sem fallback → `403`; sem cookie + `?user_email=admin@empresa.ficticia` → `200` visão admin
5. IF a requisição trouxer cookie `token` AND a validação em `{OPENWEBUI_BASE_URL}/api/v1/auths/` falhar por erro de rede, timeout ou resposta `5xx` THEN o sistema SHALL responder `503` com `{"detail": "Não foi possível confirmar sua sessão no chat agora. Tente novamente."}` e SHALL NOT usar `X-User-Email` ou `user_email` como fallback
   - Cookie presente + timeout no Open WebUI + `?user_email=admin@empresa.ficticia` em `GET /api/uso` → `503`, sem vazar dados do admin
6. WHEN a pessoa troca de conta no Open WebUI (novo cookie `token`) THEN a requisição seguinte a `/uso` ou `/registros` SHALL refletir imediatamente o novo perfil sem reiniciar o `switch` e sem manter cache de sessão entre contas
   - Primeira chamada com cookie de Helena (`gestor`) → `viewer.email == "gestor.financeiro@empresa.ficticia"`; chamada seguinte com cookie de Ana (`colaborador`) → `viewer.email == "ana@empresa.ficticia"`
7. WHEN `docker-compose.yml` é lido THEN `WEBUI_BANNERS` SHALL conter exatamente dois banners com `dismissible: false`: `id: "seguranca"` (`type: "warning"`) contendo literalmente a frase de segurança do PRD e nenhum link `<a>`, e `id: "menu-switch"` (`type: "info"`) contendo exatamente os dois links de `Landing` door 2 (`Uso e limites` para `/uso` na porta `8000` e `Registros` para `/registros` na porta `8000`, ambos em `localhost` e sem `target="_blank"`); o serviço `switch` SHALL declarar `OPENWEBUI_BASE_URL` apontando para o serviço `open-webui` na porta `8080` e `OPENWEBUI_PUBLIC_URL` apontando para `localhost` na porta `3000` (conforme `Landing` doors 1 e 2), sem `depends_on` circular para `open-webui`, mantendo `ENABLE_CHANNELS: "True"` e nenhuma chave ou senha literal

### S2: Barra de menu unificada em `/uso` e `/registros` na mesma aba (P1)

Colaborador, gestor e administrador navegam na mesma aba entre o chat, `Uso e limites` e `Registros` por uma barra de menu no padrão visual das páginas de uso, vendo quem está identificado e preservando o mês selecionado sem expor `user_email` na URL quando a sessão vier do cookie.

**Acceptance Criteria**

8. WHEN colaborador, gestor ou administrador abre `GET /uso` ou `GET /registros` (em viewport `1280x800`, sem corte horizontal) THEN o topo da página SHALL exibir uma barra de menu `<nav>` estilizada com a paleta (`#f5f5f5`, `#2d3142`, `#4f5d75`, `#bf4520`) e fontes (`Geist`, `Instrument Serif`, `Geist Mono`) já usadas nas páginas, contendo na mesma aba (sem `target="_blank"`) os links `Chat` (apontando para `OPENWEBUI_PUBLIC_URL`, padrão em `Landing` door 2), `Uso e limites` (preservando `id="back-uso"` em `/registros`) e `Registros`, com `aria-current="page"` no destino atual, e a identificação da pessoa (`<nome> · <perfil>`, ex.: `Helena Prado · Gestor`, `Ana Lima · Colaborador`, `Administrador · Administrador`)
   - Helena em `/uso` → vê `Helena Prado · Gestor`, `Uso e limites` com `aria-current="page"`, link `Registros` e link `Chat` apontando para o valor de `OPENWEBUI_PUBLIC_URL`; Ana em `/registros` → vê `Ana Lima · Colaborador`, `Registros` com `aria-current="page"`, link `Uso e limites` (`id="back-uso"`) e zero valores em dinheiro (`US$`, `cost_usd`, `cost_label`, `>Custo<`)
9. WHEN a página `/uso` ou `/registros` é aberta por cookie `token` válido (sem usar fallback de `user_email`) THEN os links internos da barra de menu (`Uso e limites` e `Registros`) e as chamadas `fetch` da página (`/api/uso`, `/api/registros`, `PUT`/`POST` de teto, limite e bônus) SHALL omitir `user_email` da query string (mantendo `data-user-email=""`) e funcionar via envio automático do cookie na mesma origem; WHEN aberta via fallback `?user_email=...` (sem cookie válido) THEN os links e chamadas `fetch` SHALL continuar propagando `user_email` como hoje
   - Cookie de Helena em `GET /uso?month=2026-11` → link de `Registros` é `/registros?month=2026-11` (sem `user_email=`) e `data-user-email=""`; fallback `GET /uso?user_email=admin@empresa.ficticia&month=2026-11` sem cookie → link de `Registros` contém `user_email=admin%40empresa.ficticia` e `month=2026-11`
10. WHEN a pessoa altera o seletor `#month` em `/uso` ou `/registros` THEN o link para a outra tela na barra de menu (`Registros` em `/uso`, `Uso e limites` em `/registros`) SHALL atualizar o parâmetro `month` para o mês escolhido, de modo que clicar na aba irmã abra diretamente o mesmo mês
    - Em `/uso` no mês `2026-11`, trocar `#month` para `2026-10` → `href` de `Registros` passa a conter `month=2026-10`

## Out of scope

| Excluded | Why |
| --- | --- |
| Simplificação visual nativa do Open WebUI (`AD-010`: desligar Notes, Code Execution, Workspace e `UI_VISIBILITY`) | Decisão do usuário nesta rodada: manter esta feature enxuta e focada nos menus e na identificação (`AD-011`) |
| Plugin, `Filter`, fork de frontend SvelteKit ou injeção de `/static/loader.js` e `/static/custom.css` no Open WebUI | Decisão do usuário + `AD-008`, `AD-010` e `AD-011`: 100% nativo com `WEBUI_BANNERS` |
| Implementar código, recriar containers Docker, aplicar banners no volume vivo ou fazer uso de preparação nesta sessão | Explicitamente fora desta sessão no pedido do usuário; o build acontece apenas após aprovação do plano em outra rodada |
| Recriar os canais `#financeiro`, `#juridico` e `#rh` ou as 8 contas do elenco | Decisão fechada (`AD-007`, `AD-011` e pedido): o volume `open-webui` existente é preservado |
| Alterar a rota simples (`cheap-gemini`), a frase de segurança, `machine_monthly_usd` ou `medicoes/` | Decisões fechadas (`AD-012`, `AD-014`, `AD-015` e pedido); `medicoes/20261129T204522561359.md` não é reescrito e `medicoes/` não entra no Git |
| `git push`, pull request, merge e deploy | Cada ato espera um sim explícito (`AGENTS.md`) |
| Gravar valor de chave ou senha no repositório ou no chat | Regra de segredos em `AGENTS.md` e no pedido |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Lugar do menu no Open WebUI | Dois banners em `WEBUI_BANNERS` (`seguranca` + `menu-switch`), 100% nativo, sem plugin e sem JS/CSS, + barra de menu em `/uso` e `/registros` | Opção `two_banners` escolhida pelo usuário nesta rodada | y |
| Mecanismo de identificação ao sair do Open WebUI | Validar cookie `HttpOnly` `token` no `switch` via `GET http://open-webui:8080/api/v1/auths/` | Opção `cookie_verify` escolhida pelo usuário nesta rodada | y |
| Precedência de autenticação | Cookie de sessão válido prevalece sobre `X-User-Email` e `user_email`; `X-User-Email` e `user_email` ficam como fallback quando não há cookie válido | Opção `cookie_first` escolhida pelo usuário nesta rodada | y |
| Escopo de `AD-010` | Fora deste plano | Opção `exclude_ad010` escolhida pelo usuário nesta rodada | y |
| Abertura dos links do menu | Mesma aba (sem `target="_blank"`), com link `Chat` em `/uso` e `/registros` | Opção `same_tab` escolhida pelo usuário nesta rodada | y |
| Espelhamento no volume `open-webui` existente no build | No momento do build (fora desta sessão), espelhar os dois banners em `ui.banners` (Admin Panel / API nativa) além de atualizar `docker-compose.yml`, sem apagar o volume | `ui.banners` é persistido no volume `open-webui` (`AD-007`, `AD-010`), evitando recriar canais e contas | n |
| Timeout da chamada interna `switch` -> Open WebUI | 3 segundos em `httpx`, devolvendo HTTP `503` em timeout/falha de rede/5xx | Rede local Docker responde em milissegundos; falha rápida evita travar `/uso` ou cair em fallback inseguro | n |

**Open questions:** none - all resolved or logged above.

## Differences from the source

None - o plano atende `.prd/chat-corporativo-com-switch.md`, `AD-008`, `AD-010` e `AD-011` sem reabrir Boundary nem Journey.

## Sources

- `.prd/chat-corporativo-com-switch.md` - binding - perfis fixos (administrador, gestor, colaborador), alcance de `/uso` e `/registros`, frase de segurança literal e `Out` ("Chat feito do zero")
- `.specs/STATE.md` (`AD-008`, `AD-010`, `AD-011`, `AD-012`, `AD-014`, `AD-015`, `AD-016`) - binding - sem plugin/frontend próprio, preservação do volume `open-webui` e canais, rota simples em `cheap-gemini`, contrato do menu e sessão por cookie
- `AGENTS.md` - binding - método `tlc-spec-lean`, testes com `python -m pytest`, política de segredos e aprovação de Git/deploy
- `docker-compose.yml`, `switch/api.py`, `switch/page.py` e `tests/test_compose.py` - reference - implementação atual de `WEBUI_BANNERS`, `_viewer`, páginas `/uso` e `/registros` e cobertura de testes
