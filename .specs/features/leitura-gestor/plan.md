# Leitura das conversas pelo gestor

**Approved**: 2026-12-03 - user: "aprovado, pode commitar"
**Settled mid-build:** none
**Review:** <escrito quando a revisão for enviada>
**Fix pass:** <escrito quando o passe de correção for feito>

## Ordem

É o penúltimo item da fila a sair (`.prd/chat-corporativo-com-switch.md:73`), logo depois da economia estimada, que está fechada nos commits `70419b8` e `2673efd`. Segue a ordem que a economia estimada registrou no `request.md` dela: a fila lida de trás para frente.

## Problem

O gestor não tem como ler as conversas da equipe. O PRD pede que ele leia as conversas das pessoas do próprio setor numa área própria, separada do chat dele, sem perguntar nelas (`.prd/chat-corporativo-com-switch.md:48`, `:150-151`). Hoje toda rota de conversa só aceita o dono: o gestor que abre a conversa da Ana recebe 403 "Esta conversa não é sua." e um `access_denied` (`switch/api.py:542-552`, `tests/test_conversas.py:507-530`). Não há rota que liste conversas por setor; `Store.conversations` filtra por `user_id` (`switch/store.py:578-591`). O `web/` não tem tela para isso (`web/src/routes.tsx:5-15`).

O colaborador também não sabe que o gestor pode ler. O PRD adotou como padrão um aviso fixo no chat (`.prd/chat-corporativo-com-switch.md:167`), e o plano do núcleo deixou o aviso para este plano, para ele não prometer algo que o produto não faz (`.specs/features/nucleo-chat/plan.md:348`).

Quem paga é o autor na banca: a leitura pelo gestor é a parte do PRD que mostra que o chat individual continua sob a vista da empresa, sem o administrador ler texto. O PRD não traz outra evidência.

Quando isto estiver pronto, o gestor abre "Conversas da equipe", vê cada colaborador do setor com as conversas dele e lê os turnos (texto, rota, motivo e tokens) sem poder perguntar. O colaborador vê no chat que o gestor do setor pode ler as conversas dele. O administrador e o colaborador não entram na área.

## Levantamento

**Rodado em 03/12/2026, na escrita:** `python -m pytest` na raiz: 228 passed, 2 avisos. `grep` em `switch/`, `web/src/` e `tests/` por `conversations`, `_own`, `access_denied`, `readHash` e `forbidden`. `grep` das props nos tipos instalados em `web/node_modules/antd/es` (`antd` 6.7.0).
**Só lido:** os arquivos citados abaixo. Nada foi aberto no browser. `tsc -b` e o build do `web/` não foram rodados nesta sessão.

| PRD pede | O que já existe (conferido no código) | O que falta |
| --- | --- | --- |
| Gestor lê as conversas das pessoas do próprio setor | `conversations.sector_id` gravado na criação (`switch/store.py:566-576`, `:869-876`); `Store.turns` devolve pergunta, anexo, resposta, rota, motivo, modelo, tokens e custo de uma conversa (`store.py:601-618`); `present_turn` e `present_conversation` (`switch/conversa.py:52-75`) | consulta por setor que traga só colaboradores; duas rotas de leitura; tela |
| Numa área própria, separada do chat dele | o menu sai de `routes.tsx` por perfil (`web/src/routes.tsx:10-24`); o chat do gestor lista só as dele (`switch/api.py:240-244`) | item de menu e tela novos |
| Ele não pergunta nelas | `_own` recusa anexo e turno de quem não é dono, com `access_denied` e sem turno (`switch/api.py:542-552`; `tests/test_conversas.py:507-530`) | nada: as rotas de escrita ficam como estão |
| As dele ninguém mais lê | não há rota de leitura de terceiro | a regra na consulta nova: só conversas de `role = 'colaborador'` |
| Administrador não lê conversa nenhuma | `_chatter` recusa o administrador nas rotas de conversa com 403 e `access_denied` (`switch/api.py:532-539`) | a mesma recusa nas rotas novas, com frase própria |
| Recusa de outro setor vira "entrada recusada" sem texto | `usage_events` com `event_type = 'access_denied'`, sem coluna de texto (`switch/store.py:833-847`) | nada no banco |
| Setor sem colaboradores: "Nenhuma conversa na equipe." | RH só tem a Lúcia (`switch/store.py:24-33`) | o estado vazio na tela |
| Aviso fixo no chat do colaborador (Open question 1) | nada (`web/src/pages/Chat.tsx` não tem aviso) | o campo na API e a linha no chat |
| Rota fora do perfil explica e oferece saída | `Result` 403 com "Ir para ..." (`web/src/components/Shell.tsx:207-218`) | nada: a rota nova entra no `routes` com `perfis: ["gestor"]` |

Banco: nada muda. Nenhuma tabela nem coluna nova; a leitura não grava nada além do `access_denied` que já existe.

## Shape

Reusa `Store.turns`, `present_turn`, `present_conversation`, `rate_info` e o `access_denied` que o chat já tem, e no front o `TurnoView`, o `BlockError` e o padrão de lista com `Drawer` do chat, sem segunda forma de mostrar um turno. A regra de quem lê o quê (só gestor, só colaboradores do setor dele, nunca o administrador, nunca outro gestor) e a ordem da lista rodam no `switch`, que `python -m pytest` alcança; o front só desenha o que a API devolve.

1. A tela "Conversas da equipe" chama `GET /api/equipe` -> `switch.api` (exists) - lê a sessão; quem não é gestor sai em 403 com `access_denied` (door 1)
2. `switch.store.Store` (exists) - consulta nova: os colaboradores do setor do gestor, por nome, cada um com as conversas que têm turno, por `updated_at` e id, como o chat (AD-037)
3. out: a lista por pessoa; a tela abre uma conversa com `GET /api/equipe/conversas/{id}` -> `switch.api` (exists) - confere que a conversa é de um colaborador do setor do gestor; senão 403 ou 404, com `access_denied` no 403
4. `switch.store.Store.turns` (exists) e `switch.conversa.present_turn` (exists) - os turnos como o chat os mostra, com a cotação
5. out: os turnos, só leitura; `web/src/pages/Equipe.tsx` (new) desenha sem campo de pergunta e sem anexo
6. O chat do colaborador chama `GET /api/conversas` (exists) - a resposta ganha `aviso` (door 2): a frase para colaborador, `null` para gestor; `web/src/pages/Chat.tsx` (exists) mostra a frase fixa

```mermaid
sequenceDiagram
    participant W as web Equipe.tsx
    participant A as switch.api
    participant S as switch.store.Store
    participant C as switch.conversa
    W->>A: 1. GET /api/equipe
    A->>S: 2. colaboradores do setor e conversas com turno
    S-->>A: pessoas
    A-->>W: 3. pessoas[] com conversas[]
    W->>A: 3. GET /api/equipe/conversas/{id}
    A->>S: 4. conversation + turns
    A->>C: 4. present_turn
    A-->>W: 5. turnos, só leitura
    participant H as web Chat.tsx
    H->>A: 6. GET /api/conversas
    A-->>H: 6. conversas[] e aviso
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | nada: "conversa" continua de quem a escreveu; o gestor ganha leitura, não posse |
| stored data | nada a migrar |
| readers | "Uso" e "Registros" leem `usage_events`; a leitura só acrescenta `access_denied` na recusa (critério 11) |
| `GET /api/conversas` | ganha `aviso`; o único leitor é `web/src/pages/Chat.tsx` (critério 18) |

```mermaid
erDiagram
    sectors ||--o{ users : "tem"
    users ||--o{ conversations : "escreve"
    sectors ||--o{ conversations : "grava na criação"
    conversations ||--o{ turns : "tem"
    turns ||--|| usage_events : "registra"
    users ||--o{ usage_events : "access_denied"
```

New: nothing - read only. A recusa grava `usage_events` com `access_denied`, que já existe.

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `GET /api/equipe` | sessão | `pessoas[]`: `email`, `nome`, `conversas[]` (`id`, `titulo`, `atualizada_em`) | `200`; `401` sem sessão; `403` colaborador e administrador, com `access_denied` | gestor |
| `GET /api/equipe/conversas/{id}` | sessão, `id` | `id`, `titulo`, `atualizada_em`, `pessoa` (`email`, `nome`), `turnos[]` como no chat, `cotacao` | `200`; `401` sem sessão; `403` colaborador, administrador ou conversa fora da equipe, com `access_denied`; `404` conversa que não existe | gestor do setor do colaborador que escreveu |
| `GET /api/conversas` (muda) | sessão | `conversas[]` e `aviso` (texto ou `null`) | como hoje: `200`, `401`, `403` administrador | colaborador e gestor |

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Rotas e campos da leitura | `GET /api/equipe` -> `{"pessoas": [{"email": "...", "nome": "...", "conversas": [{"id": 1, "titulo": "...", "atualizada_em": "..."}]}]}`; `GET /api/equipe/conversas/{id}` -> `{"id", "titulo", "atualizada_em", "pessoa": {"email", "nome"}, "turnos": [<present_turn>], "cotacao": <rate_info>}`; tipos `Equipe`, `PessoaEquipe` e `ConversaEquipe` em `web/src/api.ts` | abrir a conversa do colaborador por `GET /api/conversas/{id}` com uma exceção para o gestor: as rotas de conversa passam a ter dois donos, e a mesma exceção chegaria perto de `/anexo` e `/turnos`, onde o PRD proíbe o gestor (`.prd/...md:82`) |
| 2. Aviso na lista do chat | `GET /api/conversas` -> `{"conversas": [...], "aviso": "O gestor do seu setor pode ler estas conversas." \| null}`; tipo de `api.conversas` em `web/src/api.ts` | o front decidir pelo `perfil` da sessão: a regra de quem é lido ficaria fora do que os testes alcançam |

- Nothing else in this change is hard to reverse

## Criteria

### S1: O gestor lê as conversas da equipe (P1)

A Helena abre "Conversas da equipe", vê a Ana e o Bruno, abre uma conversa da Ana e lê os turnos, sem campo de pergunta. A Lúcia vê o vazio. O administrador e o colaborador não entram.

**Acceptance Criteria**

1. WHEN um gestor chama `GET /api/equipe` THEN o `switch` SHALL responder 200 com uma entrada em `pessoas` para cada pessoa de `role = 'colaborador'` do setor dele, por nome, e em cada uma as conversas dela que têm ao menos um turno, por `updated_at` decrescente e, no empate, por id decrescente
   - Helena -> Ana Lima, Bruno Dias; uma conversa da Ana com turno aparece; uma conversa da Ana sem turno não aparece; a conversa da própria Helena não aparece; a conversa da Carla (Jurídico) não aparece
2. WHEN um colaborador do setor não tem conversa com turno THEN `GET /api/equipe` SHALL trazê-lo com `conversas: []`
   - Bruno sem conversa -> `{"nome": "Bruno Dias", "conversas": []}`
3. WHEN o gestor de um setor sem colaboradores chama `GET /api/equipe` THEN o `switch` SHALL responder 200 com `pessoas: []`
   - Lúcia (RH) -> `pessoas: []`
4. WHEN um gestor chama `GET /api/equipe/conversas/{id}` de uma conversa de um colaborador do setor dele THEN o `switch` SHALL responder 200 com `pessoa` (email e nome de quem escreveu), `titulo` e cada turno com pergunta, nome do anexo, resposta, rota, motivo, modelo, tokens de entrada, de saída e total, e custo em dólar e, com cotação, em real, na ordem em que foram gravados
5. IF a conversa pedida em `GET /api/equipe/conversas/{id}` é de outro setor, do próprio gestor ou de outro gestor THEN o `switch` SHALL responder 403 "Esta conversa não é da sua equipe." e gravar um `access_denied` com quem pediu e o setor dele, sem texto, e nenhum turno
   - Igor pede a conversa da Ana -> 403; Helena pede a própria -> 403; o evento não contém o texto da conversa
6. IF o `id` não existe THEN `GET /api/equipe/conversas/{id}` SHALL responder 404 "Esta conversa não existe." sem gravar evento
7. IF um colaborador chama `GET /api/equipe` ou `GET /api/equipe/conversas/{id}` THEN o `switch` SHALL responder 403 "Só o gestor lê as conversas da equipe." e gravar um `access_denied`
   - Ana pede a conversa do Bruno pelo id -> 403, não 200
8. IF o administrador chama `GET /api/equipe` ou `GET /api/equipe/conversas/{id}` THEN o `switch` SHALL responder 403 "O administrador não lê conversas." e gravar um `access_denied`
9. IF não há sessão THEN as duas rotas SHALL responder 401 "Entre com seu e-mail e senha."
10. WHILE o gestor lê a conversa de um colaborador, WHEN ele chama `PUT /api/conversas/{id}/anexo` ou `POST /api/conversas/{id}/turnos` nela THEN o `switch` SHALL responder 403 "Esta conversa não é sua.", como hoje, sem turno e sem chamar o gateway (`tests/test_conversas.py:507-530` continua passando sem mudança)
11. WHEN um gestor lê uma conversa da equipe THEN o `switch` SHALL não gravar nada: o número de linhas de `usage_events` e de `turns` e o `updated_at` da conversa ficam iguais, e `GET /api/uso` e `GET /api/registros` devolvem o mesmo antes e depois
12. WHEN um gestor entra THEN o menu SHALL trazer "Conversas da equipe" logo depois de "Chat"; o colaborador e o administrador não o veem, e quem abre `#/equipe` fora do perfil vê "Esta tela não é do seu perfil" com a saída, como em `web/src/components/Shell.tsx:207-218`
13. WHEN a Helena abre "Conversas da equipe" e clica numa conversa da Ana THEN a tela SHALL mostrar o nome da Ana e o título da conversa e os turnos como o chat os mostra (pergunta, rota com motivo, resposta, modelo, tokens e custo), sem campo de pergunta, sem botão de anexo e sem "Nova conversa"
14. WHEN a lista não tem nenhuma conversa (setor sem colaboradores, ou nenhum colaborador com conversa) THEN a tela SHALL mostrar um ícone, "Nenhuma conversa na equipe." e o próximo passo; WHEN só um colaborador não tem conversa THEN o nome dele SHALL aparecer com "Nenhuma conversa ainda."
15. WHILE a lista ou a conversa carregam THEN a tela SHALL mostrar um `Skeleton` no formato de cada bloco; IF uma das duas chamadas falha THEN só o bloco dela SHALL mostrar o erro com "Tentar de novo", e o outro continua de pé
16. WHILE a janela tem 390 px THEN a lista SHALL abrir num `Drawer`, como no chat, e a página não rola de lado
17. WHEN a fatia fecha THEN a tela SHALL ter sido usada no browser com o `switch` real e um gateway falso: Helena em 1440 e 390 px, claro e escuro, abrindo conversas da Ana e do Bruno; Lúcia no vazio; Ana e administrador em `#/equipe`; o erro e o carregando por stub; e "Uso" e "Registros" da Helena conferidos antes e depois da leitura

### S2: O colaborador vê o aviso no chat (P1)

A Ana abre o chat e lê, sem rolar, que o gestor do setor pode ler as conversas dela. A Helena não vê o aviso no chat dela.

**Acceptance Criteria**

18. WHEN um colaborador chama `GET /api/conversas` THEN o `switch` SHALL responder com `aviso` igual a "O gestor do seu setor pode ler estas conversas."; WHEN um gestor chama THEN `aviso` SHALL ser `null`
    - Ana -> a frase; Helena -> `null`; Ana sem nenhuma conversa -> a frase
19. WHILE o colaborador está no chat THEN a frase SHALL ficar visível sem rolar, com a conversa vazia, com turnos e com a lista aberta no `Drawer` em 390 px; ela não fecha
20. WHEN a fatia fecha THEN o chat SHALL ter sido usado no browser: Ana em 1440 e 390 px, claro e escuro, enviando uma pergunta com o gateway falso, e Helena conferida sem a frase

## Design

Nenhuma captura veio com o pedido. A tela segue o `DESIGN.md` e o chat que o núcleo montou; o Gate do `DESIGN.md` fecha as duas fatias.

| Peça | Elemento focal (o que se lê em dois segundos) | Padrões compostos | Motion | Estados |
| --- | --- | --- | --- | --- |
| "Conversas da equipe" (S1) | o nome do colaborador e o título da conversa aberta, acima dos turnos | o `Card` de duas colunas do chat (`web/src/pages/Chat.tsx:194-473`): lista à esquerda e `Drawer` em 390 px; a lista agrupada por pessoa com o botão de conversa da `Lista` (`Chat.tsx:149-192`); `TurnoView` (`Chat.tsx:94-114`) e `ConversaSkeleton` (`Chat.tsx:132-147`) reaproveitados; `BlockError` (`web/src/pages/Uso.tsx:22`) | `Entra` dos turnos (`Chat.tsx:86`) e a troca de página do `Shell` (`web/src/components/motion.tsx:25`); nada novo | carregando (lista e conversa), vazio da equipe, pessoa sem conversa, nenhuma conversa aberta, erro por bloco, 403 de perfil pelo `Shell` |
| Aviso no chat (S2) | a frase, uma linha, com o ícone `EyeOutlined` | o chat já tem um `Alert` de segurança que fecha (`Chat.tsx:373`); o aviso fica fora dele, porque não fecha: `Typography.Text type="secondary"` junto ao campo de pergunta, ou `Alert` `type="info"` sem `closable`; o build escolhe o que passa no Gate em claro e escuro sem azul padrão | nenhum | sempre visível ao colaborador; ausente ao gestor |

O `TurnoView` e o `ConversaSkeleton` saem do `Chat.tsx` para um módulo compartilhado sem mudar o que desenham; é a única mudança no chat na S1. O ícone do menu é `TeamOutlined`. As frases novas (critérios 5, 7, 8, 14, a frase do aviso e o próximo passo do vazio) passam pela `humanizer` no build, sem mudar o sentido.

## Out of scope

| Excluded | Why |
| --- | --- |
| Gravar no registro que o gestor leu uma conversa | o registro guarda o que o PRD lista (turno, bloqueado, entrada recusada, anexo recusado) e essa regra não se reabre |
| Aviso ao colaborador de que uma conversa foi lida | capacidade nova; o PRD pede só o aviso fixo |
| Pesquisa nas conversas da equipe | a pesquisa do PRD é só nas próprias conversas, e é outro item da fila |
| Pessoa desativada na lista | o cadastro com desativação ainda não existe; o plano do cadastro decide se o gestor continua lendo as conversas de quem saiu |
| Gestor lendo a conversa de outro gestor, administrador lendo qualquer conversa | proibido pelo PRD (`:48`, `:81`, `:150`) |
| Tela da V1 (`switch/page.py`) | não tem conversas |
| Critério 12 da economia estimada | é da outra feature; continua esperando a resposta do autor |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| A1. Quem conta como "da equipe" | colaborador cujo `users.sector_id` é o do gestor, e a conversa com `conversations.sector_id` igual; os dois coincidem hoje porque ninguém troca de setor | o PRD não prevê troca de setor no cadastro (`:39`); exigir os dois evita que uma troca futura exponha conversa antiga ao gestor novo | n |
| A2. Frases das recusas | "Esta conversa não é da sua equipe.", "Só o gestor lê as conversas da equipe.", "O administrador não lê conversas." | seguem o tom de `ADMIN_DENIED` e `NOT_YOURS` (`switch/conversa.py:12-14`); passam pela `humanizer` | n |
| A3. Nome e lugar do menu | "Conversas da equipe", depois de "Chat", ícone `TeamOutlined`, rota `#/equipe` | é o nome que a Journey usa (`:150`) | n |
| A4. A conversa aberta não muda de lugar na lista | a leitura não toca em `updated_at` | ler não é escrever; a lista do colaborador não pode mudar porque o gestor leu | n |
| P1. Texto e lugar do aviso no chat do colaborador | "O gestor do seu setor pode ler estas conversas.", fixo, visível sem rolar, sem botão de fechar, só para o colaborador (critérios 18 e 19) | padrão que o PRD adotou (`:167`); um aviso que fecha deixa de avisar na visita seguinte; ninguém lê as conversas do gestor - user, 03/12/2026: "P1 a P4: recomendado" | y |
| P2. Custo de cada turno na leitura | aparece, igual ao chat: dólar e, com cotação, real (critério 4) | o gestor já vê o custo de cada pessoa do setor em "Uso"; o turno tem uma forma só (`TurnoView`) - user, 03/12/2026: "P1 a P4: recomendado" | y |
| P3. Colaborador sem conversa | aparece com "Nenhuma conversa ainda."; "Nenhuma conversa na equipe." quando ninguém da equipe tem conversa (critérios 2 e 14) | o gestor vê quem ainda não usou o chat - user, 03/12/2026: "P1 a P4: recomendado" | y |
| P4. Ordem das pessoas | por nome (critério 1) | elenco pequeno e fixo; a ordem não muda entre ensaios - user, 03/12/2026: "P1 a P4: recomendado" | y |

**Open questions:** none - P1 a P4 respondidas pelo autor em 03/12/2026 ("P1 a P4: recomendado") e registradas acima.

## Prazo e corte

Cabe até 08/12. A regra é uma consulta e duas rotas sobre tabelas que existem, com o 403 e o `access_denied` que o chat já tem; a tela reaproveita o chat inteiro menos o campo de pergunta. Estimativa: S1 um dia com o uso no browser, S2 meio dia, revisão e passe de correção no meio dia seguinte; fica até 05/12 ou 06/12. Se apertar, não se corta só uma fatia: o aviso só faz sentido com a leitura, e a leitura sem aviso deixa o colaborador sem saber. Se for preciso cortar, sai a feature inteira, como a regra de corte já prevê.

## Differences from the source

None - nenhuma fonte visual veio com o pedido; o PRD é a fonte, e o plano segue o que ele diz.

## Sources

- `.prd/chat-corporativo-com-switch.md:48`, `:81-82`, `:96`, `:132`, `:150-151`, `:167` - binding - quem lê, quem não lê, a recusa, o vazio e o aviso
- `.specs/features/nucleo-chat/plan.md:348` - binding - o aviso entra neste plano
- AD-034 (rotas de conversa, `access_denied` do administrador), AD-037 (conversa sem turno fora da lista), AD-033 (real ao lado do dólar) - binding
- Componentes e props, conferidos nos tipos instalados (`web/node_modules/antd/es`, antd 6.7.0) e já usados no `web/` que compila:
  - `Alert` `title`, `showIcon`, `type`: `alert/Alert.d.ts:48`, `:65`; uso em `web/src/pages/Chat.tsx:373`, `:428`
  - `Button` `variant`, `color`, `block`: `button/Button.d.ts:22-23`; uso em `Chat.tsx:160-172`
  - `Drawer` `open`, `size`, `placement`: `drawer/Drawer.d.ts:17`, `:19`, `:39`; uso em `Chat.tsx:349`
  - `Empty` `image`, `description`: `empty/index.d.ts:28-29`; uso em `Chat.tsx:158`, `:384-393`
  - `Skeleton` `paragraph`, `Skeleton.Button`: `skeleton/Skeleton.d.ts:41`; uso em `Chat.tsx:132-147`
  - `Typography.Text` `ellipsis`, `code`, `strong`, `type`: `typography/Base/index.d.ts:90`, `:92`, `typography/Text.d.ts:4`; uso em `Chat.tsx:175`, `:388`
  - `Grid.useBreakpoint`: `grid/index.d.ts:3`; uso em `web/src/components/Shell.tsx:50`
  - `Card`, `Flex`, `Tag`, `Result`: já usados em `Chat.tsx:16` e `Shell.tsx:2`, sem prop nova
  - Ícones `TeamOutlined` e `EyeOutlined` de `@ant-design/icons`; `TeamOutlined` já importado em `web/src/pages/Uso.tsx:1`
