# Review

**Verdict:** Não fecha. `python -m pytest` na raiz falha em `test_migration_keeps_the_four_real_events`: `data/switch.db` tem 5 eventos e o teste espera 4. Esse teste não está no diff depois de `8e2f42c`. O chat que está no ar também não tem o banner `menu-switch`. No código dos dois commits, a identificação pelo cookie e a barra de `/uso` e `/registros` fazem o que os critérios 1–10 pedem. Vi isso num processo temporário.

Commits: `c2c48f5` (S1, critérios 1–7), `7628d64` (S2, critérios 8–10). Fora deles, a árvore só tem a linha `**Review:** sent at 7628d64` em `plan.md`. Não há pasta `captures/`.

Como cheguei lá: li o pedido frase a frase, o plano e o diff `8e2f42c..HEAD`. Rodei `python -m pytest`. As telas saíram do código deste repositório, em `http://127.0.0.1:8765`, com `SWITCH_DB_PATH` num arquivo novo sob a pasta temporária, `OPENWEBUI_PUBLIC_URL=http://localhost:3000` e `OPENWEBUI_BASE_URL` apontando para um stub em `127.0.0.1:8766` que responde `GET /api/v1/auths/`. O viewport medido foi 1280×800. O stub, o processo e o banco temporário foram encerrados e apagados no fim. Não reescrevi `data/switch.db`, não atualizei banner no Open WebUI e não recriei container. Um `GET /uso` na porta 8000 só leu o HTML. A linha `ui.banners` do volume do chat foi lida em modo somente leitura.

## Request

O pedido desta rodada era escrever o plano e não implementar naquela sessão. O que está em `main` depois de `8e2f42c` é o plano já aprovado ("Aprovo o plan.md e autorizo o commit local..."). As frases que continuam valendo para o código:

- O menu leva gestor e colaborador a `/uso` e `/registros` no próprio perfil. No código, o cookie `token` válido prevalece sobre `X-User-Email` e `user_email`. Sem cookie, ou com 401/403 do chat, o fallback antigo continua. Isso está em `switch/session.py` e `switch/api.py`.
- Sem plugin e sem frontend próprio. O diff é `docker-compose.yml`, `switch/api.py`, `switch/page.py`, `switch/session.py` e três testes. Não há loader, CSS injetado no Open WebUI nem fork.
- Canais e contas do elenco não foram recriados. Nenhuma migração mexe em `data/switch.db` nem no volume `open-webui`.
- A rota simples não mudou. Não há diff em `litellm/`. `cheap-gemini` segue no teste de compose, apontando para `gemini/gemini-3.1-flash-lite`.
- A frase de segurança é a do PRD, caractere por caractere. O diff só tira dela o link `Ver uso e limites` e abre o segundo banner, como a porta 2 do plano.
- Não há máquina a precificar. Na página temporária do gestor, a linha continua "custo da máquina não incluído".
- `medicoes/20261129T204522561359.md` não está no diff. `medicoes/` segue no `.gitignore`. O arquivo de 30/11 não entrou no Git.
- Não há valor de chave no diff. As linhas com `KEY` no compose usam `${...}`. Não copiei segredo para este arquivo.
- Não houve push.

## Screen

Não há arquivo em `captures/`. Comparei os estados do critério 8, no viewport 1280×800 que o plano fixa. A captura da ferramenta saiu com 797×863 pixels e corta a direita do layout de 1280; a posição veio de `getBoundingClientRect`, não dessa imagem.

Banco temporário, fallback `?user_email=`, 1280×800:

- Helena em `/uso?month=2026-11`: "Helena Prado · Gestor" com a borda direita em 1164, dentro da largura útil 1265. `Chat` vai para `http://localhost:3000`. `Uso e limites` tem `aria-current="page"`. `Registros` é `/registros?user_email=gestor.financeiro%40empresa.ficticia&month=2026-11`, `id="nav-registros"`, sem `target`. A cor do link é `rgb(191, 69, 32)` (`#bf4520`); a do item atual, `rgb(45, 49, 66)` (`#2d3142`). A fonte do corpo é Geist; a do nome, Geist Mono. `documentElement.scrollWidth` igual a `clientWidth`: a página não rola na horizontal. A tabela de pessoas do gestor rola dentro de `.table-scroll` (1168 contra 1064). Isso é a tabela que já existia, não a barra.
- Trocar `#month` para `2026-10` reescreve o `href` de `Registros` para `month=2026-10` e mantém o `user_email` da Helena. A barra de endereço também fica em `month=2026-10`.
- Ana em `/registros?month=2026-11`: "Ana Lima · Colaborador" dentro da viewport, `Registros` com `aria-current="page"`, `Uso e limites` com `id="back-uso"`, `Chat` em `http://localhost:3000`, sem `target`. O texto da página não tem `US$`, `Custo` nem `cost_usd`. Sem rolagem horizontal da página. Trocar o mês para `2026-10` põe `month=2026-10` no `href` de `back-uso`.
- Administrador em `/uso`: "Administrador · Administrador", `Uso e limites` atual, `Chat` em `http://localhost:3000`. As três tabelas cabem em 1064 pixels. Sem rolagem horizontal da página.

Cookie, no mesmo processo, com o stub no lugar do Open WebUI:

- Cookie da Helena em `/uso?month=2026-11`, sem `user_email` na URL: "Helena Prado · Gestor", `data-user-email=""`, links `/uso?month=2026-11` e `/registros?month=2026-11`.
- Cookie da Ana com `?user_email=admin@empresa.ficticia` na barra: título "Seu uso", "Ana Lima · Colaborador", sem `US$` e sem "Empresa". Os links da barra também saem sem `user_email`.

O Open WebUI em `http://127.0.0.1:3000/api/v1/auths/` responde 401 a um token que não é de ninguém. Não entrei na sessão de ninguém.

O processo da porta 8000 não tem `<nav>`. O container `projetofde-switch-1` foi criado em 2026-11-30T10:57:20Z, antes de `c2c48f5` (08:56 −0300) e `7628d64` (09:01 −0300). Os links do compose apontam para essa porta.

## Rules

1. Cookie abre o próprio perfil. `test_cookie_opens_each_profile_without_a_query_email` falharia se `/uso`, `/registros`, `/api/uso` ou `/api/registros` da Ana não fossem 200, se o HTML dela tivesse `US$`, se o JSON não fosse `colaborador` ou trouxesse `company`, se o admin não visse `company`, se o teto do admin, o limite da Helena ou os dois bônus não fossem 200, ou se a primeira chamada não fosse `http://open-webui:8080/api/v1/auths/` com timeout `3.0`. Cada rota do critério entra pelo menos uma vez. Não exercita os três perfis em todas as rotas; a resolução é a mesma função.

2. Cookie prevalece. `test_a_live_cookie_ignores_another_email` falharia se `?user_email=admin@empresa.ficticia` com cookie da Ana viesse `admin` ou com `company`, ou se `X-User-Email: admin@empresa.ficticia` no teto, com cookie da Ana, não fosse 403. No browser, o mesmo par mostrou "Seu uso" da Ana.

3. E-mail desconhecido não cai no fallback. `test_unknown_cookie_email_does_not_fall_back` falharia se o cookie de `visitante@empresa.ficticia` mais `?user_email=admin@empresa.ficticia` não fosse 403 com `"Não reconheço este usuário."`, ou se o HTML tivesse `company` ou `US$`.

4. Sem cookie, ou 401/403, volta o fallback. `test_missing_or_dead_cookie_uses_the_old_fallback` falharia se `/uso` ou `/api/uso` sem identificação não fossem 403 com esse detalhe, se o teste chamasse o Open WebUI sem cookie, se `?user_email=admin@empresa.ficticia` não viesse admin, se o header não ganhasse da query, se um 401 sem fallback não fosse 403, se o 401 com `user_email` do admin não fosse 200, ou se um 403 do chat com `X-User-Email` da Helena não devolvesse a Helena.

5. Cookie presente e chat fora do ar. `test_chat_outage_with_a_cookie_is_503_without_fallback` falharia se um timeout ou um HTTP 500, mesmo com `?user_email=admin@empresa.ficticia`, não fossem 503, se o corpo trouxesse `company`, o e-mail do admin, `US$` ou "Financeiro", ou se um 200 com e-mail em branco caísse no admin. Não falharia se a frase mudasse dentro de `switch/session.py`: o teste importa `UNAVAILABLE` de lá e compara com a constante, não com o literal do plano. A constante hoje é `"Não foi possível confirmar sua sessão no chat agora. Tente novamente."`. Também não falharia se o `except` pegasse só `httpx.TimeoutException` e deixasse passar um `ConnectError`: o teste só levanta timeout e status 500. O código pega `httpx.HTTPError`, que cobre os dois.

6. Trocar de conta. `test_a_new_cookie_is_the_next_profile` falharia se a segunda chamada continuasse com a Helena, se o papel não fosse `colaborador`, ou se a lista de tokens enviados ao chat não fosse `helena`, `ana`, `ana`. Um cache entre pedidos falharia essa lista.

7. Compose. `test_compose_shows_the_security_phrase_and_the_three_routes_setup` falharia se não houvesse exatamente `seguranca` e `menu-switch`, se algum fosse dispensável, se o primeiro não fosse `warning` com a frase do PRD e sem `<a`, se o segundo não fosse `info` com os dois links em `localhost:8000` e sem `target="_blank"`, se faltasse `OPENWEBUI_BASE_URL: http://open-webui:8080` ou `OPENWEBUI_PUBLIC_URL: http://localhost:3000` no serviço `switch`, se o `depends_on` do `switch` citasse `open-webui`, se faltasse `ENABLE_CHANNELS: "True"`, ou se uma linha com `KEY`, `PASSWORD` ou `SECRET` não tivesse `${`. Não falharia se `title` deixasse de ser `Aviso` e `Menu`. No arquivo, os dois títulos estão assim.

8. Barra nos três perfis. `test_each_profile_sees_the_menu_on_both_pages` falharia se faltasse "Helena Prado · Gestor", "Ana Lima · Colaborador" ou "Administrador · Administrador", se `aria-current="page"` não viesse colado no texto da página atual, se o primeiro `href` não fosse `http://localhost:3000`, se a barra tivesse `target=`, se sumisse a regra `.menu a { color: var(--color-accent);`, se o HTML perdesse as quatro cores ou os três nomes de fonte, se a Ana tivesse `US$`, `cost_usd`, `cost_label` ou `>Custo<`, ou se `/registros` perdesse `id="back-uso"`. Não mede viewport nem rolagem. Na página temporária, a 1280×800, a barra cabe e a página não rola na horizontal. As fontes medidas são Geist no corpo e Geist Mono no nome.

9. `user_email` só no fallback. `test_cookie_hides_user_email_and_fallback_keeps_it` falharia se o cookie da Helena em `/uso?month=2026-11` não tivesse `href="/registros?month=2026-11"`, se a barra tivesse `user_email`, se `data-user-email` não fosse vazio, se o fallback do admin não trouxesse `user_email=admin%40empresa.ficticia` e `month=2026-11` na barra e no `data-user-email`, ou se sumisse a linha `if (email) params.set("user_email", email)`. Essa linha é a que o `fetch` de `/api/uso`, `/api/registros` e dos `PUT`/`POST` usa. O teste não dispara o `fetch`. No browser, com cookie, os links saíram sem `user_email` e o atributo ficou vazio.

10. Mês na aba irmã. `test_the_month_control_rewrites_the_sibling_link` não falharia se o listener não estivesse ligado, desde que o HTML ainda contivesse `id="nav-registros"`, `url.searchParams.set("month", month.value)` e `getElementById("nav-registros") || document.getElementById("back-uso")`. São substrings. No browser, o `change` de `#month` para `2026-10` atualizou o `href` de `Registros` na página da Helena e o de `back-uso` na página da Ana.

## Problems

`python -m pytest` termina com 1 falha e 78 passes. `tests/test_limits.py::test_migration_keeps_the_four_real_events` lê `data/switch.db` e exige 4 linhas; achou 5. A quinta tem `created_at` `2026-11-30T10:59:14+00:00`. `tests/test_limits.py` não muda entre `8e2f42c` e `HEAD`. Esta revisão não abriu nem gravou esse arquivo. Corrigir a falha apagando o evento, ou afrouxando o teste para 5, não é correção do menu.

O banner do menu não está no chat que a pessoa abre. Em `docker-compose.yml` do commit, `WEBUI_BANNERS` tem `seguranca` e `menu-switch`. No volume do Open WebUI, a linha `ui.banners` (gravada em 2026-11-29T21:52:40Z, antes destes commits) tem só `seguranca`, com a frase e sem link. O `Config.Env` de `projetofde-open-webui-1`, criado em 2026-11-29T23:26:47Z, é o mesmo JSON de um banner. Nenhum arquivo do diff chama a API de banners. O plano pedia esse espelho no volume existente, na etapa de build, sem recriar o volume. Não está feito. Os links novos, no compose, apontam para `http://localhost:8000`, e o `GET /uso` dessa porta não traz `<nav>`.

O teste do critério 5 não prende a frase. `tests/test_session.py` importa `UNAVAILABLE` de `switch.session` e aceita o que a constante for. Trocar a frase no módulo deixa o teste verde. O texto no módulo, hoje, é o do plano.

O teste do critério 10 não roda o script. Ele procura três trechos no HTML. Tirar o `addEventListener` e deixar as strings no arquivo não o faria falhar. No browser, o `change` do mês reescreveu o link irmão.
