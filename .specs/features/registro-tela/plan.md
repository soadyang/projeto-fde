# Registro em tela própria

**Approved**: 2026-12-04 - user: "aprovado, pode commitar"
**Settled mid-build:** 2026-12-04, Q1 do `review.md` (quando a chamada de um filtro falha, as contagens somem ou ficam?) - user: "concordo, vamos no recomendado." O recomendado: as contagens que estavam na tela ficam, e o erro aparece só no bloco da lista, porque `summary` não depende do filtro (AD-044). O critério 15 foi reescrito com essa exceção; a falha ao abrir a tela, no "Atualizar" e no "Tentar de novo" continua com o erro nos dois blocos. O código ainda não mudou: entra no passe de correção.
**Build:** S1 (critérios 1 a 18) no commit "S1 do registro em tela própria". Decisão que outlive a fatia: AD-044 (porta 1). No `switch`: `switch/usage.py`, `present_registros` conta os eventos do alcance por tipo antes dos filtros (`SUMMARY_TYPES`, os quatro sempre, com 0) e devolve `summary` (`total` primeiro) e `empty` (`summary.total == 0`); nada mais mudou em `switch/`, e `switch/router.py`, `switch/limits.py` e `switch/page.py` ficaram fora do diff. `tests/test_registros_resumo.py` tem 9 testes para os critérios 1 a 6, com os exemplos do plano: o novembro do administrador, da Helena, da Ana e do Igor; o turno de outubro fora de novembro; o tipo sem evento com 0 e a ordem das chaves; `summary` igual com `event_type`, com `route`, com os dois e na Helena; `empty` da Lúcia e do administrador com `route=numero`; os campos de hoje; nenhuma linha nova em `usage_events` depois de leituras, de um 401 e de um 422; `summary.turn` igual a `company.turns`, `sectors[0].turns` e `person.turns` de `GET /api/uso`, com um turno em cada rota e depois de um turno de outro setor. Nenhum teste existente mudou. No front: `web/src/pages/Registros.tsx`; a rota `registros` em `web/src/routes.tsx` (três perfis, depois de "Uso", `ProfileOutlined`); a página no `Shell`, que recebe a pessoa da sessão para o alcance e as colunas; os tipos `TipoRegistro`, `Registro`, `ResumoRegistros` e `Registros` e o método `api.registros` em `web/src/api.ts`, que chama a rota sem `event_type` e sem `route`; `monthLabel` passou a ser exportada de `web/src/pages/Uso.tsx`, sem outra mudança ali, para o mês por extenso sair do mesmo lugar. A tela reusa `BlockError`, `BlockBoundary`, `Dinheiro`, `when`, `RotaTag` (com `leitura`), `Reveal` e `CountUp`; não conta nem filtra, só pagina `events` 20 por página. O tipo é um `Tag` com ícone em tom de categoria (`palette.tone`, amarelo e laranja no escuro); o turno fica neutro, com `MessageOutlined`. Em 390 px a lista mostra quando, tipo e custo, e o resto abre na linha pelo botão de expandir do antd; em tela larga a coluna de custo fica presa à direita (`fixed`), com 200 px, e a tabela rola por dentro do cartão abaixo de 1100 px (administrador) ou 960 px. **Rodado:** `python -m pytest`, 261 passed (252 + 9); quatro mutantes da regra (`empty` por `events`, contagem vazia, contagem depois dos filtros, tipo com 0 sumindo), cada um derrubou ao menos um teste novo; `tsc -b` e `npm run build` do `web/`. Uso no browser (critério 18) por script Playwright próprio (Chromium 1228): o `switch` real na porta 8020 com o `web/dist` buildado, `SWITCH_DEMO=1`, `SWITCH_DEMO_PASSWORD` de teste, `SWITCH_USD_BRL=5,50`, banco descartável e um gateway falso na 8031 (0,5 s, 300 + 200 tokens). Pela interface, com entrada pela tela de login: a Ana perguntou na rota forte sem limite (429, bloqueado por limite), na de número (CPF formatado) e na simples; o administrador definiu o teto do Financeiro e a Helena o limite da Ana em "Limites"; a Ana perguntou de novo na rota forte (respondida); o Bruno anexou um `.txt` (422, anexo recusado); a Carla fez 18 perguntas simples. A entrada recusada saiu da Ana abrindo `/api/equipe` na barra de endereço, porque nenhuma tela dela chama rota fora do perfil. Administrador, Helena e Ana em 1440 e 390 px, claro e escuro: "Registros" logo depois de "Uso" no menu; título, mês por extenso, alcance e a frase do registro sem texto; as quatro contagens iguais a `summary`; "Turnos" é o cartão amarelo no escuro; as colunas por perfil (critério 10) e, em 390 px, só quando, tipo e custo; "—" em tokens e custo do anexo recusado e da entrada recusada, e nos campos vazios da linha aberta em 390 px, aberta pelo Tab e Enter; o turno com US$ e "R$ … estimado, cotação de R$ 5,50"; a dica da rota forte pelo foco diz "quem perguntou"; 20 linhas na página 1, "N registros" à vista e a página 2 do administrador com o resto; "Turnos" igual à soma das rotas em "Uso" para os três (24, 6 e 3 na rodada final); sem rolagem lateral em nenhuma combinação. Lúcia em 1440 claro e 390 escuro: as quatro contagens em 0, "Nenhum registro neste mês." com o próximo passo e sem lista, e "Ir para o chat" abre `#/chat`. Por stub, em 1440 claro e 390 escuro: `GET /api/registros` em 500 deixa "Não foi possível carregar." com "Tentar de novo" nos dois blocos, título e menu de pé; com atraso de 2,5 s, o `Skeleton` das contagens e o da lista; "Tentar de novo" da lista refaz a chamada; depois de um turno novo da Helena pela interface noutra janela, "Atualizar" leva "Turnos" de N para N+1. 154 conferências, nenhuma falhou. A primeira rodada mostrou o custo cortado em 1440 px (a tabela pedia 1180 px num cartão de uns 1130); a coluna presa à direita corrigiu, e a rodada final passou. Gate do `DESIGN.md`: sem hex nem `rgb()` no arquivo novo; ícones de `@ant-design/icons`; nenhum movimento novo além de `Reveal`, `CountUp` e da troca de página, que já respeitam `prefers-reduced-motion`. **Só lido:** nos tipos do `antd` 6.7.0 instalado, além do Sources, a coluna `width` (`@rc-component/table/lib/interface.d.ts:97`), `Skeleton.Input` `block` (`skeleton/Input.d.ts:9`), `Button` `loading` (`button/Button.d.ts:31`) e o tipo `TableColumnsType` (`index.d.ts:132`); `allowClear` do `Select` não foi usado (é da S2). **Sem verificar:** nenhuma pergunta passou por modelo de verdade; o contraste dos tons de categoria nos `Tag` do tipo não foi medido (o `DESIGN.md` os dá como pares do tema; `tests/test_design_tokens.py` passa); a tela não foi usada com `prefers-reduced-motion` ligado nesta fatia; o console do browser não foi lido. **Limites conhecidos:** (1) em 390 px a coluna de custo quebra o real em quatro ou cinco linhas ("R$ 0,002063 / estimado, / cotação de / R$ 5,50"), o que deixa as linhas de turno altas; (2) "Atualizar" e "Tentar de novo" voltam a lista à página 1; (3) a captura de página inteira em 390 px mostra o cabeçalho fixo no meio, efeito da captura, não da tela. S2 (critérios 19 a 24) no commit "S2 do registro em tela própria". Nenhuma decisão nova que outlive a fatia; o `switch` não mudou, e `switch/`, `tests/` e `page.py` ficaram fora do diff. Dois arquivos: `web/src/api.ts`, onde `api.registros` recebe `FiltroRegistros` (`{event_type, route}`, `null` é "Todos") e só põe na query o que está escolhido; e `web/src/pages/Registros.tsx`. No alto do cartão "Registros do mês" ficam dois `Select`, "Tipo" e "Rota", cada um com um `label` visível ligado pelo `id` (`registros-tipo`, `registros-rota`). As opções são as do critério 19, com os rótulos de `switch/usage.py:25-31`, e não há botão de consultar: escolher já chama `GET /api/registros`. Enquanto a chamada do filtro corre (`filtrando`), só a lista mostra o `Skeleton`; as contagens continuam com o `summary` que já estava na tela, e a resposta que chega também traz o mesmo `summary`. Um contador (`pedido`) descarta a resposta de um filtro que já foi trocado. "Atualizar" e "Tentar de novo" refazem a chamada com os filtros em uso, com o carregando nos dois blocos, como na S1. A `Lista` recebe uma chave pelo filtro e volta à página 1. Com `events` vazio e `empty` falso, a lista mostra `FilterOutlined`, "Nenhum registro com este filtro." e "Limpar filtros" (`ClearOutlined`), que volta os dois a "Todos" e refaz a chamada sem filtro. No mês vazio, os controles saem junto com a lista. O corpo do cartão ficou sem padding, e cada estado põe o próprio, para a barra e a tabela encostarem. **Rodado:** `python -m pytest`, 261 passed, sem teste novo nem mudado; `tsc -b` e `npm run build` do `web/`. Uso no browser (critério 24) por script Playwright próprio (Chromium 1228), com o `switch` real na 8020 e o `web/dist` buildado, `SWITCH_DEMO=1`, `SWITCH_DEMO_PASSWORD` de teste, `SWITCH_USD_BRL=5,50`, banco descartável e o gateway falso na 8031. Os eventos saíram pela interface, com o mesmo roteiro da S1: 22 turnos (1 de número, 20 simples, 1 forte), um bloqueio por limite, uma entrada recusada e um anexo recusado. Com o administrador em 1440 e 390 px, claro e escuro: os rótulos visíveis e ligados aos controles (o `combobox` acha-se pelo nome "Tipo" e "Rota"); nenhum botão de consultar; cada tipo e cada rota (em 1440 o tipo pelo clique e a rota pelo teclado, em 390 o inverso), com a query certa, a lista igual ao que a API devolve, as tags de rota só da rota escolhida em 1440 e as contagens iguais às de antes; os dois juntos (`?event_type=turn&route=forte`); da página 2 da lista inteira, o filtro volta à página 1; "Atualizar" com filtro manda os dois parâmetros e mantém os controles; o vazio do filtro (anexo recusado com rota forte) mostra o ícone e a frase, e "Limpar filtros", pelo clique e por Tab e Enter, volta os controles a "Todos" e a lista a 25; com a chamada do filtro atrasada 1,5 s por `route`, aparece o `Skeleton` da lista e as contagens ficam; o foco no `Select` tem contorno preto no claro e amarelo no escuro, sem o azul do antd; o console sem erro depois da entrada; sem rolagem lateral em nenhum passo. Helena e Ana em 1440 claro e 390 escuro: turno e turno com rota forte no próprio alcance, com as contagens iguais. Lúcia em 1440 e 390: o vazio do mês sem os controles. 252 conferências, nenhuma falhou. Na primeira rodada falharam 20, todas por erro do script (esperava "simples" depois do laço das rotas, que termina em "forte", e contava o 401 do `GET /api/sessao` da tela de entrada); corrigido o script, a tela não mudou. O script da S1 (`registros.js`) rodou de novo sobre a tela nova: 165 conferências, nenhuma falhou. Gate do `DESIGN.md`: sem hex nem `rgb()` no que entrou; ícones de `@ant-design/icons`; nenhum movimento novo; pt-BR, sem emoji; erro por bloco como na S1. **Só lido:** nos tipos do `antd` 6.7.0 instalado, `Select` `id` (`@rc-component/select/lib/Select.d.ts:82`), `options`, `value` e `onChange` (`:108`, `:121`, `:124`), `style` e os atributos ARIA (`BaseSelect/index.d.ts:65`, `:63`); `allowClear` existe (`BaseSelect/index.d.ts:96`) e não foi usado, porque a opção "Todos" faz o papel de limpar; os ícones em `@ant-design/icons/es/icons/FilterOutlined.d.ts` e `ClearOutlined.d.ts`. **Sem verificar:** nenhuma pergunta passou por modelo de verdade; a tela não foi usada com `prefers-reduced-motion` ligado (a S2 não traz movimento); leitor de tela de verdade não foi usado, só o nome acessível pelo Playwright; o contraste do rótulo em `colorTextSecondary` não foi medido (é o par do tema que o `tests/test_design_tokens.py` cobre). **Limites conhecidos:** (4) uma chamada de filtro que falha põe o erro nos dois blocos, como o critério 15 pede para qualquer falha, e as contagens que estavam de pé somem até "Tentar de novo"; (5) no vazio do filtro em 390 px, o ícone fica longe da frase, pela altura fixa da imagem do `Empty`, como no vazio do mês.
**Review:** sent at 0199e23. Em 04/12/2026 o revisor do spec-lean (subagente novo, Fable 5.2) deu "não está pronta: um achado alto de tela, dois médios" (`review.md`). A regra passa: critérios 1 a 6 e a porta 1 (AD-044) conferem, e os 17 mutantes de `present_registros` foram derrubados por `tests/test_registros_resumo.py`. Falham o critério 9 em 1440 px para o administrador e o gestor (A1: a etiqueta do tipo passa da coluna e fica coberta pela da rota; "bloqueado por limite" não se lê) e o critério 18, porque o Gate não fecha em "Interação" e "Contraste" (M2: o número da página ativa fica amarelo sobre amarelo sob o ponteiro; falta `itemActiveColorHover` em `web/src/theme/antd-theme.ts:167`). M1: em 390 px o custo quebra em quatro a seis linhas com espaço livre ao lado. Pequenos: P1 (Sources sem `rowKey`, `current` e `onChange`), P2 (o mês some do cabeçalho no erro), P3 (botão de expandir com 16 px), P4 (ícone longe da frase nos vazios). Uma pergunta espera o autor, a Q1: quando a chamada de um filtro falha, as contagens somem (critério 15) ou ficam (critério 20)? Recomendado: ficam, com o erro só na lista. Rodado pelo revisor: `python -m pytest` (261 passed, antes e depois), `npm run build`, o `switch` real na 8040 com banco descartável e gateway falso na 8041, 652 conferências no browser em 1440 e 390 px, claro e escuro. Nenhum código mudou nesta sessão.
**Fix pass:**

## Ordem

É o terceiro item da fila a sair, lida de trás para frente (`.prd/chat-corporativo-com-switch.md:73`): a economia estimada e a leitura pelo gestor estão fechadas. Se sair no corte, o PRD diz o que fica: "o motivo da rota e os tokens no turno do chat", que o chat já mostra.

## Problem

O registro existe e ninguém o vê na interface nova. O `switch` grava cada turno e cada recusa em `usage_events`, e `GET /api/registros` devolve isso por perfil, com filtro de tipo e de rota (`switch/api.py:456-463`, `:661-680`; `tests/test_registros.py:44-155`). O `web/` não tem tela nem chamada para essa rota (`web/src/routes.tsx:5-18`, `web/src/api.ts:161-180`). Quem quer ver o registro precisa digitar `/registros` no endereço e cai no HTML da V1 (`switch/page.py:811-1010`), com outra fonte, outras cores, fora do menu e sem o real ao lado do dólar.

Quem paga é o autor na banca. O PRD promete que a empresa "consegue ver, limitar e conferir" o uso (`:15`), e que o registro guarda também o que não virou resposta: a pergunta bloqueada, a entrada recusada e o anexo recusado (`:62`). Na interface nova, uma recusa não aparece em lugar nenhum: "Uso" só soma turnos. O colaborador também não tem onde ver "os seus turnos no registro, cada um com o custo" (`:152`). O PRD não traz outra evidência.

Quando isto estiver pronto, colaborador, gestor e administrador abrem "Registros" no menu e veem, cada um no próprio alcance, quantos turnos e quantas recusas o mês teve e a lista de cada registro com quando, quem, setor, tipo, rota, motivo, modelo, tokens e custo, sem texto de conversa. Filtram por tipo e por rota.

## Levantamento

**Rodado em 04/12/2026:** `python -m pytest` na raiz: 252 passed, 2 avisos. `git log`: `main` e `origin/main` em `6a8b1ff`, um commit depois do `bef984c` que o pedido cita; o commit a mais só muda a AD-004. `grep` das props nos tipos instalados em `web/node_modules/antd/es` (`antd` 6.7.0) e dos ícones em `@ant-design/icons/es/icons/`.
**Só lido:** os arquivos citados abaixo, o PRD, o `CLAUDE.md`, o `DESIGN.md`, o `showcase/INDEX.md` e o `STATE.md` inteiro. Nada foi aberto no browser; `tsc -b` e o build do `web/` não foram rodados.

| PRD pede | O que já existe (conferido no código) | O que falta |
| --- | --- | --- |
| De cada turno: quando, quem, setor, rota, motivo, modelo, tokens e custo, sem texto (`:62`, `:158`) | cada evento sai com `when`, `created_at`, `name`, `email`, `sector`, `event_type`, `event_label`, `route`, `route_label`, `route_reason`, `model_id`, `tokens_label` e `cost_usd`/`cost_label` (`switch/usage.py:286-319`); com cotação, `cost_brl_label` (`:106-121`); `usage_events` não tem coluna de texto | a tela |
| O que não virou resposta: bloqueado, entrada recusada, anexo recusado (`:62`, `:132`, `:139`, `:141`) | os quatro tipos e os rótulos (`usage.py:26-31`); gravados em `switch/api.py:273-277`, `:308-314`, `:560-592` | a tela; a contagem por tipo |
| Colaborador vê só os dele; gestor, os do setor; administrador, todos (`:152-154`) | `scope_snapshot` corta por perfil antes de montar a resposta (`usage.py:432-444`); provado em `tests/test_registros.py:122-155` | nada na regra |
| Mais novo primeiro | por `created_at` e, no empate, por id, decrescentes (`usage.py:286-290`; `test_registros.py:44-72`) | nada |
| Filtro | `event_type` e `route` na query, 422 se inválidos (`usage.py:401-429`; `test_registros.py:84-119`); a V1 oferece mês, tipo e rota (`switch/page.py:858-870`, `:907-909`) | os controles na tela |
| Custo em dólar e, com cotação, em real (AD-030, AD-033) | `with_brl` e `cotacao` em `_registros` (`api.py:677-679`) | nada na API |
| Tela com elemento focal, vazio, carregando e erro (`CLAUDE.md`, Gate do `DESIGN.md`) | `BlockError`, `BlockBoundary` e `Dinheiro` em `web/src/pages/Uso.tsx:22`, `:41`, `:93`; `when` e `RotaTag` em `web/src/components/Turno.tsx:25-48`; `Reveal` e `CountUp` em `web/src/components/motion.tsx:22`, `:58` | a contagem por tipo e o vazio decididos na API |

Banco: nada muda. Nenhuma regra de rota, de limite, de registro ou da frase de segurança muda: o que é gravado, quem vê o quê, a ordem e os filtros ficam como estão.

O endereço da tela nova é `#/registros`. O `/registros` da V1, sem `#`, continua respondendo.

## Shape

Reusa `GET /api/registros` inteiro (alcance por perfil, ordem, filtros, real ao lado do dólar) e, no front, `BlockError`, `BlockBoundary`, `Dinheiro`, `when`, `RotaTag`, `Reveal` e `CountUp`, sem segunda forma de mostrar custo, rota ou erro. A contagem por tipo e o vazio do mês rodam em `switch.usage.present_registros`, que `python -m pytest` alcança; o front desenha o que a API devolve, pagina a lista já ordenada e não conta nem filtra nada.

1. A tela "Registros" chama `GET /api/registros`, com `event_type` e `route` quando há filtro -> `switch.api._registros` (exists) - lê a sessão, valida os filtros, corta o mês pelo perfil com `scope_snapshot`
2. `switch.usage.report` (exists) - monta os eventos do alcance, mais novo primeiro
3. `switch.usage.present_registros` (exists) - conta os eventos do alcance por tipo antes de filtrar (`summary`, `empty`, door 1) e depois aplica os filtros a `events`
4. `switch.usage.with_brl` (exists) - põe o real ao lado de cada custo; `cotacao` entra na resposta
5. out: `events`, `summary`, `empty`, `cotacao`; `web/src/pages/Registros.tsx` (new) desenha as contagens, os filtros e a tabela

O item do menu entra em `routes.tsx` e a página no `Shell`, como as outras telas (AD-032).

```mermaid
sequenceDiagram
    participant W as web Registros.tsx
    participant A as switch.api._registros
    participant U as switch.usage
    participant S as switch.store.Store
    W->>A: 1. GET /api/registros?event_type&route
    A->>S: 1. snapshot do mês
    S-->>A: setores, pessoas, eventos
    A->>U: 2. report (alcance do perfil)
    A->>U: 3. present_registros: summary, empty, filtros
    A->>U: 4. with_brl
    A-->>W: 5. events, summary, empty, cotacao
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | nada: "registro" continua o que o PRD lista, sem texto |
| stored data | nada a migrar |
| `GET /api/registros` | ganha `summary` e `empty`; os campos de hoje ficam iguais |
| readers | a página `/registros` da V1 (`switch/page.py:811-822` e o script dela, `:939-958`) lê `events`, `month`, `event_type`, `route` e `viewer` e ignora chave nova (critério 4); `tests/test_registros.py`, `tests/test_cotacao.py:59-81`, `tests/test_equipe.py:417` e `tests/test_session.py:195-208` continuam passando sem mudança |
| `RotaTag` | passa a servir uma terceira tela; em "Registros" a dica fala de quem perguntou, como na leitura (critério 9) |

```mermaid
erDiagram
    sectors ||--o{ users : "tem"
    users ||--o{ usage_events : "gera"
    sectors ||--o{ usage_events : "grava no evento"
```

New: nothing - read only.

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `GET /api/registros` (muda) | sessão; `month`, `event_type`, `route` opcionais, como hoje | o de hoje, mais `summary` (`total`, `turn`, `blocked_by_limit`, `access_denied`, `attachment_rejected`) e `empty` | como hoje: `200`; `401` sem sessão; `422` mês, tipo ou rota inválidos | colaborador, gestor e administrador, cada um no próprio alcance |

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Contagem por tipo e vazio em `GET /api/registros` | `{"viewer": {...}, "month": "2026-12", "event_type": null, "route": null, "events": [...], "summary": {"total": 5, "turn": 2, "blocked_by_limit": 1, "access_denied": 1, "attachment_rejected": 1}, "empty": false, "cotacao": ...}`; `summary` conta o alcance de quem pede no mês, antes dos filtros, e traz os quatro tipos sempre, com 0 quando não há; `empty` é `summary.total == 0`; tipos `Registro`, `ResumoRegistros` e `Registros` em `web/src/api.ts` | o front contar a partir de `events`: a contagem ficaria fora do que os testes alcançam, e com um filtro aplicado a lista não traz mais os outros tipos. Uma rota à parte para o resumo: duas chamadas sobre o mesmo mês, que podem discordar se um turno entra entre uma e outra |

- Nothing else in this change is hard to reverse

## Criteria

### S1: Cada perfil vê o registro do mês no próprio alcance (P1)

A Ana abre "Registros" e vê as contagens e a lista dos registros dela, com o custo. A Helena vê os do Financeiro. O administrador vê os da empresa, com as recusas.

**Acceptance Criteria**

1. WHEN alguém com sessão chama `GET /api/registros` THEN o `switch` SHALL responder com `summary`, que traz `turn`, `blocked_by_limit`, `access_denied` e `attachment_rejected` com o número de eventos de cada tipo no alcance de quem pede e no mês pedido, e `total` com a soma dos quatro
   - novembro, com dois turnos e um bloqueio da Ana, um anexo recusado do Bruno e uma entrada recusada do Igor: administrador -> `{"total": 5, "turn": 2, "blocked_by_limit": 1, "access_denied": 1, "attachment_rejected": 1}`; Helena -> `total` 4, `access_denied` 0; Ana -> `total` 3, `turn` 2, `blocked_by_limit` 1; Igor -> `total` 1
   - o caso forte: um turno da Ana gravado em outubro não entra na contagem de novembro; um tipo sem evento vem com 0, não some da resposta
2. WHEN a chamada traz `event_type` ou `route` THEN `summary` SHALL ser igual ao da chamada sem filtro, e só `events` SHALL vir filtrado
   - o mesmo novembro, administrador com `event_type=turn` -> `events` com 2, `summary.total` 5; com `route=numero` e nenhum turno nessa rota -> `events: []`, `summary.total` 5
3. WHEN não há evento no alcance de quem pede naquele mês THEN `empty` SHALL ser verdadeiro, e falso se há ao menos um, com ou sem filtro
   - Lúcia sem evento -> `empty: true`, os cinco números em 0; administrador com `route=numero` sem turno nessa rota e `summary.total` 5 -> `empty: false`
4. The `switch` SHALL manter em `GET /api/registros` os campos, a ordem, o alcance por perfil, o 401 e os 422 de hoje, e a página `/registros` da V1 SHALL continuar respondendo: `tests/test_registros.py`, `tests/test_cotacao.py`, `tests/test_menu.py` e `tests/test_session.py` passam sem mudança
5. WHEN alguém chama `GET /api/registros` THEN o `switch` SHALL não gravar nada: o número de linhas de `usage_events` fica igual antes e depois
6. WHEN a mesma pessoa chama `GET /api/registros` e `GET /api/uso` no mesmo mês THEN `summary.turn` SHALL ser igual à soma dos turnos por rota que "Uso" mostra para o mesmo alcance
   - administrador -> `company.turns`; Helena -> `sectors[0].turns`; Ana -> `person.turns`; com um turno em cada rota, 3 nos dois lados
7. WHEN colaborador, gestor ou administrador entra THEN o menu SHALL trazer "Registros" logo depois de "Uso"
8. WHEN a pessoa abre "Registros" THEN a tela SHALL mostrar o título, o mês corrente por extenso, o alcance ("Seus registros", "Registros do setor Financeiro" ou "Registros da empresa") e a frase "O texto das conversas não entra no registro."
9. WHEN `GET /api/registros` responde THEN a tela SHALL mostrar quatro contagens vindas de `summary`, "Turnos", "Bloqueados por limite", "Entradas recusadas" e "Anexos recusados", e a lista na ordem de `events`, cada registro com quando (dia, mês, hora e minuto), quem (nome e e-mail), setor, tipo (`event_label`), rota, motivo, modelo, tokens (`tokens_label`) e custo em dólar e, com cotação, em real com "estimado, cotação de"; a dica da rota fala de quem perguntou e nunca diz "seu limite"
10. WHILE o perfil é colaborador THEN a lista SHALL não trazer "Quem" nem "Setor"; WHILE é gestor THEN SHALL não trazer "Setor"; o administrador vê todas (P4)
11. WHEN um registro não é um turno THEN a lista SHALL mostrar "—" em tokens e em custo, e "—" em rota, motivo ou modelo que vierem vazios (A2)
    - entrada recusada -> tipo e quem, o resto "—"; bloqueado por limite -> rota forte e o motivo "bloqueado por limite", tokens e custo "—"; turno da rota de número -> o custo que a API devolve, sem "—"
12. WHEN `events` tem mais de 20 registros THEN a lista SHALL mostrar 20 por página, com o total à vista; WHEN a pessoa vai à página 2 THEN a lista SHALL mostrar do 21º ao 40º, na mesma ordem (A1)
13. WHEN `empty` é verdadeiro THEN a tela SHALL mostrar um ícone, "Nenhum registro neste mês." e o próximo passo, sem a lista: para colaborador e gestor, "Os registros aparecem aqui depois da primeira pergunta no chat." com o botão "Ir para o chat", que abre o chat; para o administrador, "Os registros aparecem aqui quando alguém usar o chat.", sem botão (A3)
14. WHILE a resposta não chegou THEN a tela SHALL mostrar um `Skeleton` no formato das contagens e outro no formato da lista
15. IF `GET /api/registros` falha THEN o bloco das contagens e o bloco da lista SHALL mostrar cada um "Não foi possível carregar." com "Tentar de novo", o título e o menu continuam de pé, e "Tentar de novo" de qualquer um dos dois refaz a chamada; IF a chamada que falha é a da troca de um filtro, com as contagens já na tela, THEN as contagens SHALL ficar como estavam e só o bloco da lista SHALL mostrar o erro
16. WHEN a pessoa usa "Atualizar" THEN a tela SHALL refazer a chamada com os filtros em uso e mostrar o que voltou (A4)
17. WHILE a janela tem 390 px THEN a página SHALL não rolar de lado, a lista SHALL mostrar quando, tipo e custo de cada registro sem gesto, e os outros campos SHALL ser alcançáveis pelo toque e pelo teclado
18. WHEN a fatia fecha THEN a tela SHALL ter sido usada no browser com o `switch` real e um gateway falso, em 1440 e 390 px, claro e escuro: Ana, Helena e o administrador, depois de turnos nas três rotas, um bloqueio por limite, um anexo recusado e uma entrada recusada feitos pela interface; Lúcia no vazio; a página 2 com mais de 20 registros; o erro e o carregando por stub; "Turnos" conferido contra "Uso" para os três; e o Gate do `DESIGN.md`

### S2: A pessoa filtra o registro por tipo e por rota (P1)

O administrador escolhe "entrada recusada" e vê só as recusas; escolhe a rota de número e vê só os turnos respondidos na máquina. As contagens não mudam.

**Acceptance Criteria**

19. The tela SHALL trazer dois controles com rótulo visível, "Tipo" (Todos os tipos, turno, bloqueado por limite, entrada recusada, anexo recusado) e "Rota" (Todas as rotas, número, simples, forte), usáveis pelo teclado
20. WHEN a pessoa escolhe um tipo THEN a tela SHALL chamar `GET /api/registros` com `event_type` e mostrar só os registros que voltaram; as quatro contagens ficam como estavam
21. WHEN a pessoa escolhe uma rota THEN a tela SHALL chamar com `route` e mostrar só os registros que voltaram; com tipo e rota escolhidos, a chamada leva os dois
22. WHEN um filtro muda THEN a lista SHALL voltar à página 1
23. IF `events` vem vazio e `empty` é falso THEN a lista SHALL mostrar um ícone, "Nenhum registro com este filtro." e o botão "Limpar filtros", que volta os dois controles a "Todos" e mostra a lista inteira
24. WHEN a fatia fecha THEN os filtros SHALL ter sido usados no browser, em 1440 e 390 px, claro e escuro, pelo clique e pelo teclado: cada tipo, cada rota, os dois juntos, o vazio do filtro com "Limpar filtros", e a volta à página 1

## Design

Nenhuma captura veio com o pedido. A tela segue o `DESIGN.md` e as telas que o `web/` já tem; o Gate do `DESIGN.md` fecha as duas fatias.

| Peça | Elemento focal (o que se lê em dois segundos) | Padrões compostos | Motion | Estados |
| --- | --- | --- | --- | --- |
| "Registros" (S1) | as quatro contagens do mês: quantos turnos e quantas vezes algo não virou resposta. No escuro, "Turnos" é o cartão amarelo com texto `on-accent`; no claro, é o maior número da tela | cabeçalho de página de "Uso" (`web/src/pages/Uso.tsx:316-323`); número grande com `CountUp` (`Uso.tsx:120-127`; `showcase/src/components/StatCard.tsx:69-70`, com o número em 30 px, não 32, pelo desvio anotado no `DESIGN.md`); tabela dentro de cartão sem miolo, com `scroll`, `expandable` e `pagination` (`showcase/src/pages/DataDetails.tsx:186-202`; `Uso.tsx:224-238`); `Dinheiro` (`Uso.tsx:93`); `RotaTag` com `leitura` (`web/src/components/Turno.tsx:31-48`); `BlockError` (`Uso.tsx:22`) | `Reveal` nos blocos e `CountUp` nas contagens (`web/src/components/motion.tsx:22`, `:58`), e a troca de página do `Shell`; nada novo | carregando, vazio do mês, erro por bloco. Não há 403: a tela é dos três perfis |
| Filtros (S2) | os dois `Select` acima da lista | barra de filtros com `Select` (`showcase/src/pages/DataDetails.tsx:92-97`), sem o botão de consultar: escolher já filtra | nenhum; o `Select` fica com a animação do antd | vazio do filtro com "Limpar filtros"; enquanto a chamada do filtro corre, a lista mostra o carregando e as contagens ficam |

Em 390 px a lista esconde colunas pelo `responsive` e as mostra na linha expandida, ou rola dentro do cartão; o build escolhe o que passa no critério 17. O tipo é um `Tag` com ícone (`StopOutlined`, `LockOutlined`, `PaperClipOutlined`) em tom de categoria; verde e vermelho não entram como decoração. O ícone do menu é `ProfileOutlined`; o do vazio, `FileSearchOutlined`. A tela não tem gráfico. As frases dos critérios 8, 13 e 23 são as da tela; "Nenhum registro neste mês." é a da V1 (`switch/page.py:839`).

## Out of scope

| Excluded | Why |
| --- | --- |
| Escolher outro mês na tela | "Uso", "Limites" e "Indicadores" da interface nova só mostram o mês corrente; um seletor só em "Registros" faria as duas telas discordarem. A API já aceita `month` (P1) |
| Filtro por pessoa ou por setor, e busca | capacidade nova, com regra e parâmetro novos na API; o gestor e o colaborador já recebem o alcance cortado (P3) |
| Exportar o registro | capacidade nova; o PRD não pede |
| Tirar a página `/registros` da V1 e os testes dela | o `CLAUDE.md` manda tirar o HTML da V1 quando as telas novas cobrirem o que ele mostra; a V1 tem o filtro de mês, que esta tela não tem. Tarefa à parte, junto com o `/uso` da V1 |
| Paginação no servidor | o mês de uma demo tem dezenas ou poucas centenas de registros; `limit` e `offset` mudariam o contrato que a V1 lê |
| Atualização sozinha da lista | a tela recarrega ao ser aberta e pelo botão "Atualizar" |
| Abrir a conversa a partir de um registro | o registro não guarda texto nem a conversa (`.prd/...md:96`) |
| Gravar que alguém consultou o registro | o registro guarda o que o PRD lista, e essa regra não se reabre |
| O 403 de limite ou teto de outro setor sem `access_denied` | anotado no item 8 do `STATE.md`; é regra do registro, que não se reabre aqui |
| Pessoa desativada na lista | o cadastro com desativação ainda não existe; o PRD já diz que os turnos dela continuam no registro |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| A1. Lista longa | 20 por página, paginada no front sobre a lista que a API já devolve ordenada (critério 12) | paginar não muda o que entra nem a ordem; o volume da demo é pequeno - user, 04/12/2026: "A1 a A5 confirmadas" | y |
| A2. Registro que não é turno | "—" em tokens e custo, e em rota, motivo e modelo vazios (critério 11) | a API devolve "0 + 0 = 0" e "US$ 0,00" para uma recusa, e isso lido na tela parece um turno que não custou nada - user, 04/12/2026: "A1 a A5 confirmadas" | y |
| A3. Frases do vazio e do alcance | as dos critérios 8, 13 e 23 | "Nenhum registro neste mês." é a da V1; o Gate pede o próximo passo; o administrador não tem chat (`.prd/...md:131`) - user, 04/12/2026: "A1 a A5 confirmadas" | y |
| A4. Botão "Atualizar" | no cabeçalho da página (critério 16) | na banca o administrador fica em "Registros" enquanto outra pessoa pergunta; sem o botão, o registro novo só aparece saindo e voltando - user, 04/12/2026: "A1 a A5 confirmadas" | y |
| A5. Nome e lugar do menu | "Registros", depois de "Uso", para os três perfis, ícone `ProfileOutlined`, rota `#/registros` | é o nome da V1 e o que a Journey descreve para os três (`:152-154`) - user, 04/12/2026: "A1 a A5 confirmadas" | y |
| P1. Mês que a tela mostra | só o mês corrente, escrito no cabeçalho; sem seletor de mês (critério 8) | é o que "Uso", "Limites" e "Indicadores" fazem; com um seletor só aqui, "Registros" de novembro não teria um "Uso" de novembro para conferir. O seletor entra depois para as duas telas juntas, quando a V1 sair - user, 04/12/2026: "P1 a P4: recomendado" | y |
| P2. Elemento focal | as quatro contagens por tipo, vindas de `summary` (critérios 1 a 3 e 9, porta 1) | mostram em dois segundos que o registro guarda também o que não virou resposta; sem elas a tela é um cartão com uma tabela, que o `CLAUDE.md` chama de inacabada. Custa dois campos novos na API - user, 04/12/2026: "P1 a P4: recomendado" | y |
| P3. Filtros | tipo e rota, como na V1, sem filtro por pessoa (critérios 19 a 21) | os dois já existem na API com teste; filtro por pessoa pede regra e parâmetro novos, e a lista do administrador numa demo de oito pessoas se lê inteira - user, 04/12/2026: "P1 a P4: recomendado" | y |
| P4. Colunas por perfil | o colaborador sem "Quem" e "Setor", o gestor sem "Setor", o administrador com todas (critério 10) | nessas listas as duas colunas repetem o mesmo valor em toda linha e tiram espaço do motivo e do custo - user, 04/12/2026: "P1 a P4: recomendado" | y |

**Open questions:** none - P1 a P4 respondidas pelo autor em 04/12/2026 ("P1 a P4: recomendado") e A1 a A5 confirmadas no mesmo dia ("A1 a A5 confirmadas"), registradas acima.

## Prazo e corte

Cabe até 08/12. A regra nova é uma contagem sobre uma lista que já existe; o resto é tela sobre uma rota testada. Estimativa: S1 um dia com o uso no browser, S2 meio dia, revisão e passe de correção no meio dia seguinte. Se apertar, sai a S2: a S1 sozinha já mostra o registro, e os filtros não deixam a tela dizendo nada falso. Cortar a feature inteira depois do build é reverter os commits; o `/registros` da V1 continua de pé nos dois casos.

O que pesa no prazo continua fora desta feature: nenhuma pergunta passou por modelo de verdade na interface nova (critérios 22, 47, 63 e 76 do núcleo), e é isso que o "Going wrong" de 08/12 mede. Depende do `.env` do autor e das portas livres.

## Differences from the source

None - nenhuma fonte visual veio com o pedido; o PRD é a fonte, e o plano segue o que ele diz.

## Sources

- `.prd/chat-corporativo-com-switch.md:15`, `:31`, `:62`, `:73`, `:96`, `:132`, `:139`, `:141`, `:152-154`, `:158` - binding - o que o registro guarda, quem vê o quê e o lugar na fila
- AD-030 e AD-033 (custo próprio e real ao lado do dólar), AD-038 e AD-041 (o vazio decidido na API), AD-041 (a dica da rota que fala de quem perguntou), AD-043 (o título do erro por bloco), AD-032 (rotas por hash e menu por perfil) - binding
- Componentes e props, conferidos nos tipos instalados (`web/node_modules/antd/es`, antd 6.7.0) em 04/12/2026:
  - `Table` `dataSource`, `columns`, `pagination`, `size`, `locale`, `scroll`: `table/InternalTable.d.ts:47`, `:49`, `:50`, `:52`, `:54`, `:59`; `locale.emptyText`: `table/interface.d.ts:30`; coluna `responsive`, `fixed`, `align`: `table/interface.d.ts:139`, `:183`, `:188`; `expandable.expandedRowRender`, `rowExpandable`: `@rc-component/table/lib/interface.d.ts:149`, `:216`; uso em `web/src/pages/Uso.tsx:224-238` e `showcase/src/pages/DataDetails.tsx:186-202` (mesma versão do `antd`)
  - Paginação `showSizeChanger`: `pagination/Pagination.d.ts:34`; `pageSize`, `hideOnSinglePage`, `showTotal`: `@rc-component/pagination/lib/interface.d.ts:28`, `:30`, `:56`
  - `Select` `options`, `value`, `onChange`: `@rc-component/select/lib/Select.d.ts:108`, `:121`, `:124`; `variant`: `select/index.d.ts:77`; uso em `showcase/src/pages/DataDetails.tsx:94`. `allowClear` não foi achado nos tipos nesta sessão: o build confere antes de usar, ou não usa
  - `Tag` `variant`, `icon`: `tag/index.d.ts:30`, `:36`; uso em `web/src/components/Turno.tsx:39`
  - `Empty` `image`, `description`, `children`: `empty/index.d.ts:28-30`; uso em `Uso.tsx:161`
  - `Alert` `title`, `styles`, `action`, `Card` `title`, `styles`, `Skeleton` `paragraph`, `Flex`, `Row`, `Col`, `Typography`, `Button`, `Grid.useBreakpoint`: já usados em `Uso.tsx:24-36`, `:70-78`, `:207-216` e `web/src/components/Shell.tsx:52`, sem prop nova
  - Ícones de `@ant-design/icons` (`es/icons/*.d.ts`): `ProfileOutlined`, `FileSearchOutlined`, `StopOutlined`, `LockOutlined`, `PaperClipOutlined`, `ReloadOutlined` (este já em `Uso.tsx:1`)
