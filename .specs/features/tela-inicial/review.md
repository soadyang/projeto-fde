# Revisão: a tela inicial do colaborador e do gestor

**Data:** 2026-12-07
**Revisor:** subagente novo no Fable 5.2, que não escreveu o código
**Alcance:** os commits depois de `c1c7f63` até `05e4cbe` (S1 `e21fee2`, S2 `05e4cbe`), mais o que está sem commit: só a linha `**Review:** sent at 05e4cbe` do `plan.md`
**Veredito:** aprovado. Nenhum problema bloqueia e nenhum defeito de comportamento foi achado. Os 28 critérios estão atendidos no que foi rodado. Há 2 lacunas de teste de gravidade baixa (P1 e P2), que cabem num passe de correção curto, e 5 observações (O1 a O5).

## Como foi conferido

**Rodado**

- `python -m pytest` na raiz: 442 passed. `npx tsc -b` no `web/`: saída 0.
- `git diff c1c7f63 HEAD --stat`: 12 arquivos; `switch/router.py`, `switch/limits.py`, `switch/usage.py`, `switch/conversa.py`, `switch/store.py`, `web/package.json`, `DESIGN.md` e `tests/test_design_tokens.py` fora do diff (critério 15 e restrições da S1 e da S2). Testes existentes alterados: só `tests/test_session.py` (duas linhas, o `inicio` no formato exato, pelo **Settled mid-build:**).
- Procura dos nomes da origem no diff inteiro: nada. `origin/main` e `HEAD` em `05e4cbe`. As duas mensagens de commit estão em pt-BR.
- 5 mutações da regra numa cópia de `switch/`, `tests/` e `data/` no scratchpad (o repositório não foi alterado), contra `tests/test_inicio.py` (68 testes): 3 derrubam teste (`acima_80` a partir de 81; a rota sem `scope_snapshot`; `voce` sempre falso) e 2 sobrevivem (P1 e P2). As seis mutações que o build registrou não foram repetidas.
- O `switch` real na porta 8062, com `serve_review.py`, banco descartável no scratchpad, `SWITCH_DEMO=1` e gateway que recusa qualquer chamada. Tetos, limites e bônus foram gravados pelas rotas reais (`PUT /api/setores/{slug}/teto`, `PUT /api/pessoas/{email}/limite`, `POST /api/setores/{slug}/bonus`, e o bônus da Ana pela tela "Limites"). Os turnos foram gravados direto no banco descartável com `Store.add_event`. Nenhuma pergunta foi feita a modelo.
- A tela usada pelo Playwright MCP em 1440x900 e 390x844, claro e escuro, pelo clique e pelo teclado:
  - entrar com e-mail e senha como Ana, como Helena e como administrador: `#/inicio`, `#/inicio`, `#/indicadores`;
  - "Trocar de pessoa" para as oito pessoas: todas em `#/inicio`, o administrador em `#/indicadores`; menus: colaborador "Início, Chat, Uso, Registros"; gestor "Início, Chat, Conversas da equipe, Limites, Uso, Registros"; administrador "Indicadores, Simulador de retorno, Limites, Uso, Registros";
  - colaborador: bloqueio (Ana, 2500 / 2500), aviso (Carla, 2000 / 2500, 80%), normal (Diego, 0% e depois 50%), sem limite (Bruno, com a frase e sem barra), sem turnos (Bruno e Diego, ícone e a frase do critério 11), turnos 2, 1, 3 e total 6 (Ana);
  - gestor: Helena com ela mesma em "Passaram de 80%" marcada "você", Ana em "Bloqueados", Bruno em "Sem limite definido", reserva 6.500, teto 10.000, distribuído 3.500; Igor com Carla acima de 80%, "Ninguém está bloqueado." e sem o cartão "Sem limite definido"; Lúcia com a frase do teto no lugar da reserva, as duas listas vazias com ícone e frase, e só a linha dela;
  - "Abrir o chat" por clique e por Enter: `#/chat`; "Ir para Limites" por Tab e Enter: `#/limites`, com contorno de foco visível (2,4 px);
  - bônus de 1.000 para a Ana dado na tela "Limites": "Início" da Helena passa a "Ninguém está bloqueado.", a Ana não entra em "Passaram de 80%" (71%), e a reserva é 5.500 em "Início", em "Limites" e em `GET /api/uso`; a tela da Ana mostra "2500 / 3500 tokens (71%)";
  - critério 14: depois de um turno forte de 500 tokens do Diego, "Início" e a faixa do chat mostram "500 / 1000 tokens (50%)", "Uso" mostra "50%" e "500 / 1.000 tokens", e as três telas mostram forte 1;
  - recarregar em `#/uso` fica; `#/naoexiste` vai para `#/inicio`; a Ana em `#/limites` vê o 403 com "Ir para Início"; o administrador em `#/inicio` vê "Esta tela não é do seu perfil" com "Ir para Indicadores", e o front não chama `GET /api/inicio`;
  - sem rolagem horizontal em nenhuma das 32 combinações (8 pessoas, 2 temas, 2 larguras); cartões de 16 a 359 px em 390.
- Estados que o dado não tem, por stub da resposta no browser (`page.route`), sem tocar em banco: 500 em `GET /api/inicio` ("Não foi possível carregar." com "Tentar de novo", menu e cabeçalho de pé; "Tentar de novo" pede a rota outra vez e a tela volta); resposta lenta (2,5 s: cinco `Skeleton` no formato dos cartões do gestor); `pessoa.inicio` trocado na resposta de `POST /api/trocar` ("inicio" para o administrador cai em `#/indicadores`, o primeiro item do menu dele; "uso" para a Carla abre `#/uso`), que confere o critério 2 nos dois sentidos.
- Com a sessão do administrador, `GET /api/inicio` direto: 403 "O administrador abre no painel de indicadores.".
- Bônus de setor de 500 no Jurídico pela rota real: `setor.teto` 8.500, `reserva` 3.000, iguais a `effective_cap_tokens` e `reserve_tokens` de `GET /api/uso` do Igor.

**Só lido:** `request.md`, `plan.md`, o diff do `STATE.md` (AD-048, AD-049, itens 41 e 42), `switch/inicio.py`, os diffs de `switch/api.py`, `web/src/api.ts`, `routes.tsx`, `App.tsx` e `Shell.tsx`, `web/src/pages/Inicio.tsx` e `tests/test_inicio.py` inteiros.

**Sem verificar:** `npm run build` não foi rodado, para não reescrever o `web/dist` que o servidor da revisão servia (o `tsc -b` passou); o Gate do `DESIGN.md` não foi percorrido item a item (as capturas foram olhadas, o arquivo não foi relido); leitor de tela; razão de contraste calculada; `prefers-reduced-motion` só foi ligado uma vez e a tela carregou com os mesmos números, sem medir a animação. As partes de processo do pedido (em que modelo cada sessão rodou, a pergunta feita ao autor no build, a passagem pela `humanizer`) não têm como ser conferidas pelo repositório.

**Capturas:** a pasta `.specs/features/tela-inicial/captures/` não existe, e o plano diz "Nenhuma captura veio com o pedido" (seção Design). Não houve captura de referência para comparar; a comparação foi contra a seção Design do plano e os critérios 9 a 13 e 21 a 26. As minhas capturas ficaram em `.playwright-mcp/` com o prefixo `rev-` e foram apagadas no fim, com o snapshot e o log de console da sessão. O servidor da 8062 foi parado e o banco descartável apagado. `data/switch.db`, o Compose e a porta 8000 não foram tocados.

## Pedido, frase a frase

| Pedido | Onde está | Conferido |
| --- | --- | --- |
| Plano: `request.md` e `plan.md` com o levantamento de `GET /api/uso` e `GET /api/conta` contra a tela, seções Design e Sources, prazo e corte | `plan.md` (Levantamento, Design, Sources, Prazo e corte); `request.md` com os três pedidos como vieram | lido |
| AD nova com a ordem da fila, o "Uso de preparação" e a frase de segurança; item novo na "Próxima sessão" | AD-047 e item 40 do `STATE.md` | lido |
| O colaborador vê o limite e os turnos por rota | `Inicio.tsx` (`Limite`, `TurnosBloco`) | rodado no browser |
| O gestor vê a reserva, quem passou de 80% e quem está bloqueado | `switch/inicio.py` (`_setor`), `Inicio.tsx` (`Reserva`, `Lista`) | rodado no browser e nos testes |
| O administrador continua abrindo em Indicadores | `HOME["admin"]` | rodado (senha e troca) |
| Um critério com teste para a tela em que cada perfil abre (J04.T1) | critério 1; `tests/test_inicio.py:98-122`, oito pessoas, entrar, sessão, troca e elenco | teste rodado e lido; a mutação `HOME["gestor"] = "chat"` é do build, não repeti |
| S1: `switch/inicio.py` com o mapa e a montagem; `inicio` em entrar, sessão, trocar e elenco; `GET /api/inicio` | `switch/inicio.py`, `switch/api.py:361-373` e `:644` | rodado |
| S1: casos fortes (elenco pedido pelo administrador com "inicio" na Ana; 1.999 de 2.500 dá 79% e "normal"; limite 0 sem gasto dá "bloqueio") | `test_cast_brings_each_person_home_from_their_profile_not_the_viewer`, `test_conta_follows_the_strong_spend_against_the_limit`, `test_conta_limit_zero_and_nothing_spent_is_blocked` | rodado |
| S1: `Inicio.tsx`, "Início" no menu, `App` e `Shell` abrindo em `pessoa.inicio` | `routes.tsx` (`homeFor`), `App.tsx:27`, `Shell.tsx:57` | rodado no browser, inclusive o valor fora do menu |
| S1: portas 1 e 2 viram AD | AD-048 e AD-049 | lido |
| S1 e S2: os cinco módulos da regra fora do diff | `git diff --stat` | rodado |
| S2: `setor` igual a `sectors[0]` de `GET /api/uso`; grupos; `setor` nulo para o colaborador; nada recalculado | `_setor` lê `effective_cap_tokens`, `distributed_tokens`, `reserve_tokens`, `cap_notice`, `percent` | rodado nos testes e no servidor |
| S2: casos fortes (1.999 em dia; 3.000 só em bloqueados; limite 0 em bloqueados; Ana com bônus a 71% em dia; Carla fora da Helena; dez turnos simples; empate por nome; `sem_limite` por nome) | `tests/test_inicio.py:402-544` | rodado; cada um tem o seu teste |
| S2: ajuste do teste da S1 só na parte do gestor | `tests/test_inicio.py:155` | lido; registrado no **Build:** da S2 |
| S2: cartão da reserva amarelo no escuro, limite do gestor como cartão comum, listas com vazio, "Sem limite definido" só com alguém, "você", frase de `aviso_teto`, "Ir para Limites" só para o gestor | `Inicio.tsx` | rodado no browser |
| S2: listas com `Flex`, sem `List`; nenhum par de cor novo; nenhum hex solto | `Inicio.tsx:319-323`; `DESIGN.md` e `tests/test_design_tokens.py` fora do diff; `grep` de hex em `Inicio.tsx` vazio | rodado |
| Linhas **Build:** no `plan.md` e itens no `STATE.md` | `plan.md:5-6`, itens 41 e 42 | lido |
| Commit e push pela AD-040, pt-BR, sem nomes da origem; nada de tag, PR ou deploy | dois commits, `origin/main` igual a `HEAD` | rodado |

## Regras e os testes delas

| Regra (critério) | Teste | Falharia se a regra estivesse errada? |
| --- | --- | --- |
| Tela de abertura por perfil (1) | `test_entering_...`, `test_swapping_...`, `test_cast_...` | sim: oito pessoas, quatro rotas, e o elenco visto por três perfis |
| 401, 403 com `access_denied` sem texto, 200 sem gravar (5) | `test_without_session_401...`, `test_admin_403...`, `test_colaborador_and_gestor_200...` | sim: contam as linhas de `usage_events` antes e depois |
| `conta` igual a `GET /api/conta` (6) | `test_conta_is_the_same_as_api_conta_without_cotacao` e os de 80, 79, 100, sem limite e limite 0 | sim |
| Turnos por rota, só da pessoa, só do mês, só `turn` (7) | seis testes, com a comparação contra `GET /api/uso` | sim |
| Real e `cotacao` (8) | `test_with_rate_...`, `test_without_valid_rate_...` | sim para `cotacao`; o `_brl` já vem de `account_view`, então o `with_brl` da rota não muda nada hoje (não há outro `_usd` na resposta) |
| `setor` igual a `GET /api/uso` (17) | `test_setor_reserve_matches_uso`, `..._after_a_bonus_...`, `test_setor_without_cap`, `test_lucia_sector_has_only_her` | em parte: ver P1 |
| Um grupo só por pessoa, limiares 80 e 100 (18) | `test_ana_group_by_strong_spend` e mais cinco | em parte: ver P2 |
| Campos, `voce`, ordem (19) | seis testes | sim: `voce` falso derruba; ordem por percentual e por nome tem teste com "Uso" na ordem contrária |
| Só a rota forte (20) | `test_only_the_strong_route_counts_for_groups` | sim |
| Sem escopo, o gestor veria outro setor (18) | `test_other_sector_never_appears` | sim: tirar `scope_snapshot` da rota derruba |

## Problemas

### P1 (baixa, teste). O teto "com o bônus do setor" não tem teste

O critério 17 diz que `teto` é "o teto do mês, com o bônus do setor". Nenhum teste de `tests/test_inicio.py` dá bônus a um setor: `_bonus` (linha 325) é só o da pessoa. Com o teto sem bônus, `effective_cap_tokens` e `monthly_cap_tokens` têm o mesmo valor, e a comparação de `_same_as_uso` não distingue um do outro.

Evidência: na cópia do scratchpad, trocar `"teto": sector["effective_cap_tokens"]` por `"teto": sector["monthly_cap_tokens"]` em `switch/inicio.py` deixa os 68 testes passando. O comportamento de hoje está certo: no servidor da 8062, depois de `POST /api/setores/juridico/bonus` com 500, `setor.teto` veio 8.500 e `GET /api/uso` trouxe `monthly_cap_tokens` 8.000 e `effective_cap_tokens` 8.500.

Conserto sugerido: um teste com teto 10.000 e bônus de setor de 500 que afirma `teto` 10.500 e a reserva correspondente, igual a `GET /api/uso`.

### P2 (baixa, teste). O topo da faixa "de 80% a 99%" não está preso

O critério 18 diz `acima_80` de 80% a 99% e `bloqueados` a partir de 100%. Os exemplos testados são 80, 83, 84, 85 e 90 de um lado e 100 e 120 do outro. Nada entre 91 e 99.

Evidência: trocar `pessoa["percentual"] >= 100` por `>= 95` em `_setor` deixa os 68 testes passando. As mutações que o build registrou (`> 100`) e a que rodei (`>= 81`) derrubam teste; a fronteira de baixo e o 100 exato estão presos, o 99 não.

Conserto sugerido: um caso a mais em `test_ana_group_by_strong_spend`, 2.499 de 2.500 (99%) em `acima_80`.

## Observações

- **O1. Critério 27 e a tela "Uso".** O critério pede a mesma reserva em "Início", "Limites" e "Uso". A tela "Uso" do gestor não mostra reserva em lugar nenhum (conferi o texto inteiro da tela). O build declarou isso e conferiu contra `GET /api/uso`; eu também: 5.500 nas duas telas que mostram e na rota. O critério está atendido no que existe; a frase dele cita uma tela que não tem o número. O plano põe "Mudar Uso" fora do escopo.
- **O2. Critério 14 sem turno pelo chat.** O gateway da revisão recusa toda chamada, então o turno forte do Diego foi gravado no banco descartável, não feito pelo chat. As três telas bateram depois. O build da S1 diz ter feito o turno pelo chat com gateway falso; não repeti esse caminho.
- **O3. Duas grafias da mesma frase na tela da Lúcia.** Com o setor sem teto, o cartão da reserva mostra "o administrador ainda não definiu o teto do setor" (minúscula, sem ponto, vindo de `cap_notice`) e o cartão ao lado mostra "O administrador ainda não definiu o teto do setor." (de `conta.mensagem`), as duas em 18 px. O critério 23 manda mostrar a frase como vem, e as duas frases são de módulos fora do diff, então não é defeito desta feature. Fica feio lado a lado; decidir se a tela capitaliza é do autor.
- **O4. Gestor sem setor na resposta (só lido).** Em `Inicio.tsx:69` e nas listas, `setor` nulo com a resposta pronta mostra `Skeleton` para sempre. Hoje não acontece: todo gestor do elenco tem setor e `build` só devolve `setor` nulo para o gestor quando `payload["sectors"]` vem vazio. Vale lembrar no cadastro de pessoas, se um gestor puder existir sem setor.
- **O5. Texto do erro.** O bloco de erro mostra o `detail` da resposta embaixo de "Não foi possível carregar." (no meu stub, "Internal Server Error"). É o `BlockError` que "Uso" já usa, sem mudança nesta feature.

## Critérios

| Critérios | Estado |
| --- | --- |
| 1, 5 a 8 (regra da S1) | atendidos; testes rodados |
| 2 a 4, 9 a 13 (tela da S1) | atendidos; usados no browser |
| 14 | atendido, com a ressalva da O2 |
| 15 | atendido, com os dois testes de `test_session.py` ajustados por decisão do autor (**Settled mid-build:**) |
| 16 | o roteiro foi repetido por mim, menos o Gate item a item |
| 17 a 20 (regra da S2) | atendidos; P1 e P2 são lacunas de teste, não de comportamento |
| 21 a 26 (tela da S2) | atendidos; usados no browser |
| 27 | atendido, com a ressalva da O1 |
| 28 | o roteiro foi repetido por mim, menos o Gate item a item |
