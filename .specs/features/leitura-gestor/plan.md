# Leitura das conversas pelo gestor

**Approved**: 2026-12-04 - user: "aprovado, A1 a A5 confirmadas, pode commitar" (a versão anterior à revisão do plano tinha sido aprovada em 2026-12-03 com "aprovado, pode commitar")
**Settled mid-build:** none
**Build:** S1 (critérios 1 a 22) no commit "S1 da leitura das conversas pelo gestor". Decisão que outlive a fatia: AD-041 (porta 1 e o módulo `web/src/components/Turno.tsx`). No `switch`: `switch/equipe.py` (frases das recusas e `present_team`, que decide `vazio`), `Store.team` e `Store.team_author` em `switch/store.py` (colaborador do setor e conversa gravada no setor, A1), e em `switch/api.py` as duas rotas com `_manager` (sessão, perfil) antes do id e da equipe, e `_deny` para cada 403 com `access_denied`. `tests/test_equipe.py` tem 21 testes para os critérios 1 a 11, com o caso forte da A1 gravado direto no banco; nenhum teste existente mudou, e `tests/test_conversas.py:507-530` passa como está. No front: `web/src/pages/Equipe.tsx`, a rota `equipe` em `web/src/routes.tsx` (gestor, depois de "Chat", `TeamOutlined`), a página no `Shell`, os tipos `Equipe`, `PessoaEquipe` e `ConversaEquipe` e os métodos `api.equipe` e `api.conversaEquipe` em `web/src/api.ts`; `TurnoView`, `ConversaSkeleton`, `RotaTag`, `Pergunta`, `Entra` e `when` saíram do `Chat.tsx` para `web/src/components/Turno.tsx`, e `TurnoView` ganhou `leitura`, que só troca a dica da rota (critério 15). **Rodado:** `python -m pytest`, 249 passed (228 + 21); nove mutantes da regra (sem `conversations.sector_id` na lista e na leitura, sem `role` na leitura, desempate por e-mail invertido, ordem sem `updated_at`, conversa sem turno, `vazio` com `all`, sem o 404, sem o 403 do colaborador), cada um derrubou ao menos um teste; `tsc -b` e `npm run build` do `web/`. Uso no browser (critério 22) por script Playwright próprio, num perfil isolado, porque o Chrome do MCP `playwright` estava preso por outra instância: o `switch` real na porta 8020 com o `web/dist` buildado, `SWITCH_DEMO=1`, `SWITCH_DEMO_PASSWORD` de teste, `SWITCH_USD_BRL=5,50` e um gateway falso (1 s, 300 + 200 tokens), com conversas sintéticas da Ana (duas, nas rotas simples, forte e de número), do Bruno (uma) e da própria Helena, criadas pela API. Helena em 1440 e 390 px, claro e escuro: o menu "Chat, Conversas da equipe, Limites, Uso"; chegada sem conversa aberta, sem campo de pergunta, anexo nem "Nova conversa"; a conversa da Ana aberta pelo teclado (Tab e Enter) e marcada na lista, a do Bruno pelo clique; a dica "Modelo forte, gasta o limite do mês de quem perguntou." e a da rota simples lidas no tooltip; em 390 px "Ver as conversas" abre o `Drawer`, escolher uma conversa o fecha, sem rolagem lateral. `GET /api/uso`, `GET /api/registros` e o texto de "Uso" da Helena iguais antes e depois da leitura. Carregando da lista e da conversa (atraso de 3 s) e erro 500 de cada uma por stub: o erro fica no bloco dele, o outro continua de pé, e "Tentar de novo" volta. Lúcia no vazio (1440 claro, 390 escuro), sem lista. Ana e administrador em `#/equipe`: o 403 do `Shell`, nenhum pedido a `/api/equipe`, a contagem de `access_denied` no banco igual antes e depois, e a saída leva ao primeiro item do menu. O chat da Ana depois da extração: as dicas continuam "seu limite", e uma pergunta enviada virou turno. Gate do `DESIGN.md` conferido; nenhum hex nem `rgb()` nos arquivos novos; o único movimento é o `Entra` que já existia, sob o `MotionConfig reducedMotion="user"`. **Só lido:** os tipos do `antd` 6.7.0 das props novas, listadas no Sources. **Sem verificar:** nenhuma pergunta passou por modelo de verdade; os turnos são do gateway falso. **Limites conhecidos:** (1) na primeira rodada do script, dois `access_denied` do administrador entraram no banco de teste porque o script trocou o cookie com o chat da Ana ainda carregando; a rodada isolada mostrou que a visita a `#/equipe` não grava nada; (2) com a lista em erro em 1440 px, o `BlockError` fica espremido no cartão de 300 px, como já fica na lista do chat; o `BlockError` não foi mexido; (3) em 1440 px, sem conversa aberta, "Conversas da equipe" aparece no título dos dois cartões; (4) em 390 px, com a lista em erro, o erro aparece no cartão principal no lugar de "Escolha uma conversa para ler.", porque o `Drawer` fechado o esconderia. **S2** (critérios 23 a 26) no commit "S2 da leitura: o aviso no chat do colaborador". Decisão que outlive a fatia: AD-042 (porta 2). No `switch`: `NOTICE` e `notice(role)` em `switch/equipe.py`, a frase para `colaborador` e `null` para os outros; `GET /api/conversas` em `switch/api.py` devolve `aviso: notice(viewer["role"])`; o administrador continua saindo antes, no 403 do `_chatter`. `tests/test_equipe.py` ganhou 3 testes para o critério 23 (Ana sem conversa e com conversa, Helena e Lúcia com `null`); nenhum teste existente mudou. No front: o tipo de `api.conversas` em `web/src/api.ts` ganhou `aviso`; `web/src/pages/Chat.tsx` guarda a frase num estado próprio (`lidoPor`, separado do `aviso` de erro do envio), escrito só quando a lista chega e nunca apagado no carregando nem no erro (critério 25), e a mostra como `Typography.Text type="secondary"` com `EyeOutlined`, logo acima do campo de pergunta, sem botão de fechar. Nada mudou em `Turno.tsx` nem na tela da equipe. **Rodado:** `python -m pytest`, 252 passed (249 + 3); dois mutantes de `notice` (sempre a frase, nunca a frase), cada um derrubou ao menos um dos testes novos; `tsc -b` e `npm run build` do `web/`. Uso no browser (critérios 24 a 26) por script Playwright próprio, com o Chromium já instalado: o `switch` real na porta 8020 com o `web/dist` buildado, `SWITCH_DEMO=1`, `SWITCH_DEMO_PASSWORD` de teste, `SWITCH_USD_BRL=5,50`, banco temporário e um gateway falso na 8031 (1 s, 300 + 200 tokens); entrada pela tela de login. Em 1440 e 390 px, claro e escuro: Ana com a conversa vazia, depois de enviar uma pergunta pelo teclado e com quatro turnos, a frase inteira dentro da janela, por cima de tudo no ponto dela e sem rolar a página; sem rolagem lateral; lista atrasada 2 s, a frase ausente no carregando e presente quando a lista chega; lista em 500 por stub, o erro no bloco da lista com "Tentar de novo", o campo de pergunta de pé, sem a frase, e a frase depois de "Tentar de novo"; Bruno sem conversa nenhuma com a frase; Helena no chat sem a frase. A S1 conferida no mesmo passe: Helena em `#/equipe` chega com "Escolha uma conversa para ler.", abre a conversa da Ana (em 390 px por "Ver as conversas"), lê o nome da Ana e a resposta, sem campo de pergunta e sem a frase, sem rolagem lateral. Gate do `DESIGN.md`: sem hex nem `rgb()` no diff; o texto secundário do tema dá 6,9:1 sobre o branco e 7,2:1 sobre o cartão escuro; ícone de `@ant-design/icons`; nenhum movimento novo. **Só lido:** `Typography.Text` `type` em `typography/Base/index.d.ts:88` e `EyeOutlined` em `@ant-design/icons/es/icons/EyeOutlined.d.ts`, do `antd` 6.7.0 instalado. **Sem verificar:** a frase que já estava na tela continuando durante uma recarga da lista: o chat só recarrega a lista pelo "Tentar de novo" de um erro, e aí a frase ainda não tinha vindo; a regra está no código (o carregando e o erro não tocam em `lidoPor`), sem teste de front. Nenhuma pergunta passou por modelo de verdade. **Limites conhecidos:** (1) em 390 px, com o `Drawer` da lista aberto, a frase fica coberta por ele, como o plano já previa (Levantamento, item 7); (2) com a lista em erro em 1440 px, o `BlockError` continua espremido no cartão de 300 px, o limite (2) da S1; (3) uma captura tirada logo depois da resposta pega a animação da lista no meio, com dois itens sobrepostos; parado, a lista fica certa.
**Review:** sent at 82d208a
**Fix pass:** done - o revisor deu "pronto, com um achado médio e três pequenos" (`review.md`); nenhum critério de 1 a 26 falhou. Mudou um arquivo, `web/src/components/Turno.tsx`: o `Entra` lê `useReducedMotion` e, com `prefers-reduced-motion` ligado, anima só a opacidade (achado 1). A frase da linha `**Build:**` da S1, "sob o `MotionConfig reducedMotion="user"`", estava errada: o `MotionConfig` não desliga o `transform` escrito como texto, e o turno subia 8 px com a preferência ligada; o texto do `transform` ficou, porque a skill `motion` o prefere ao `y` (roda no compositor). **Rodado:** `python -m pytest`, 252 passed, nenhum teste mudou; `tsc -b` e `npm run build` do `web/`. No browser, por script Playwright próprio (Chromium 1228), com o `switch` real na 8020, o `web/dist` reconstruído, banco descartável e gateway falso na 8031: em 1440 e 390 px, claro e escuro, com a preferência ligada e desligada, a Helena abriu uma conversa da Ana em `#/equipe` (em 390 px por "Ver as conversas") e a Ana enviou uma pergunta no chat pelo teclado, com o deslocamento do turno amostrado a cada quadro: 0 px com a preferência ligada e 8 px sem ela, a opacidade animando nos dois casos, o turno parado no lugar e opaco, a frase do aviso visível no chat, sem campo de pergunta na leitura e sem rolagem lateral; 72 conferências, nenhuma falhou. **Não mudou, e por quê:** achado 2, o `BlockError` espremido no cartão de 300 px e na conversa em 390 px: o critério 20 passa, é o limite (2) já declarado, o mesmo componente serve o chat e "Uso", e mexer nele é uma mudança numa peça compartilhada, fora desta feature; fica para o autor decidir. Achado 3, a dica da rota num `Tooltip` sobre um `Tag` sem foco, fora do alcance do teclado: vem do núcleo e vale igual no chat; registrado no `STATE.md`. Achado 4, os critérios 12 a 21, 24 e 25 sem teste automático: o plano aceita a prova no browser. Fora do diff desta feature, com o mesmo defeito do achado 1: `pageVariants` e `Reveal` em `web/src/components/motion.tsx`; registrado no `STATE.md` como tarefa à parte. `switch/router.py` e `switch/limits.py` fora do diff.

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

**Rodado em 03/12/2026, na revisão do plano** (sessão nova, modelo forte; o pedido está no fim do `request.md`): `python -m pytest`: 228 passed, 2 avisos. `validate_plan.py leitura-gestor` antes das mudanças (0 erros, 0 avisos) e depois, já em 04/12/2026 (0 erros, 1 aviso, o da pergunta P5 aberta; sem aviso depois da resposta). Cada linha de prop do Sources impressa de `web/node_modules/antd/es` (`antd` 6.7.0) e os dois ícones achados em `web/node_modules/@ant-design/icons/es/icons/`. `git rev-parse HEAD origin/main`: os dois em `fe79f99`.
**Só lido na revisão:** `switch/api.py`, `switch/conversa.py`, `web/src/pages/Chat.tsx`, `web/src/routes.tsx` e `web/src/components/Shell.tsx` inteiros; os trechos citados de `switch/store.py`, `tests/test_conversas.py`, `web/src/components/motion.tsx`, `web/src/pages/Uso.tsx`, `web/src/api.ts` e do plano do núcleo; o PRD e o Gate do `DESIGN.md`. Nada foi aberto no browser; `tsc -b` e o build do `web/` não foram rodados.

**O que a revisão achou e mudou.** Os arquivo:linha do Levantamento, do Shape e do Design batem com o código. Erravam a linha: a A1 citava o PRD em `:39` (é `:33`) e três props do Sources (`block`, `strong`, `type`). Mudanças no plano:

1. Porta 1: `GET /api/equipe` ganha `vazio`. O plano deixava o front contar as conversas para decidir o vazio, contra a frase do Shape de que o front só desenha; é o mesmo caso do `estimated_empty` da AD-038.
2. O 404 valia para qualquer um e o 403 de perfil também: para o colaborador com um id que não existe, os critérios se contradiziam. O perfil é conferido antes do id, como `_chatter` antes de `_own` (`switch/api.py:254-255`).
3. A A1 não tinha critério: os critérios 1 e 5 ganharam o exemplo da conversa gravada noutro setor.
4. O `TurnoView` reaproveitado diz "gasta o seu limite do mês" (`web/src/pages/Chat.tsx:36-37`); na leitura, "seu" seria o gestor. Critério 15.
5. O estado "nenhuma conversa aberta" estava no Design sem critério, e em 390 px a tela chegaria em branco. Critério 16 e pergunta P5, respondida em 04/12/2026.
6. O "próximo passo" do vazio não tinha texto. Critério 17 e A5.
7. O critério do aviso pedia a frase visível com o `Drawer` aberto em 390 px, e o `Drawer` cobre o chat. Saiu; entrou o que acontece enquanto a lista carrega ou falha (critério 25).
8. Critérios com dois requisitos foram separados (menu e 403 de perfil; vazio da equipe e pessoa sem conversa; carregando e erro). Eram 20, são 26.
9. As frases dos critérios ficam como estão escritas: o teste afirma a frase, então a `humanizer` foi passada na revisão e não as reescreve no build.
10. A linha do Out of scope sobre o critério 12 da economia estimada estava vencida: o autor respondeu em 03/12/2026.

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

Reusa `Store.turns`, `present_turn`, `present_conversation`, `rate_info` e o `access_denied` que o chat já tem, e no front o `TurnoView`, o `BlockError` e o padrão de lista com `Drawer` do chat, sem segunda forma de mostrar um turno. A regra de quem lê o quê (só gestor, só colaboradores do setor dele, nunca o administrador, nunca outro gestor), a ordem da lista e se a equipe está vazia rodam no `switch`, que `python -m pytest` alcança; o front só desenha o que a API devolve.

1. A tela "Conversas da equipe" chama `GET /api/equipe` -> `switch.api` (exists) - lê a sessão; quem não é gestor sai em 403 com `access_denied` (door 1)
2. `switch.store.Store` (exists) - consulta nova: os colaboradores do setor do gestor, por nome e e-mail, cada um com as conversas gravadas naquele setor que têm turno, por `updated_at` e id, como o chat (AD-037)
3. out: a lista por pessoa e `vazio`; a tela abre uma conversa com `GET /api/equipe/conversas/{id}` -> `switch.api` (exists) - confere o perfil, depois se o id existe, depois se a conversa é de um colaborador do setor do gestor; 403, 404 e 403, com `access_denied` nos 403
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
| `GET /api/conversas` | ganha `aviso`; o único leitor é `web/src/pages/Chat.tsx` (critério 23) |
| `TurnoView` do chat | passa a servir duas telas, em `web/src/components/Turno.tsx` (AD-041); as dicas da rota que dizem "seu limite" só valem no chat (critério 15) |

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
| `GET /api/equipe` | sessão | `pessoas[]`: `email`, `nome`, `conversas[]` (`id`, `titulo`, `atualizada_em`); `vazio` | `200`; `401` sem sessão; `403` colaborador e administrador, com `access_denied` | gestor |
| `GET /api/equipe/conversas/{id}` | sessão, `id` | `id`, `titulo`, `atualizada_em`, `pessoa` (`email`, `nome`), `turnos[]` como no chat, `cotacao` | `200`; `401` sem sessão; `403` colaborador e administrador, com `access_denied`, exista o id ou não; para o gestor, `404` conversa que não existe e `403` conversa fora da equipe, com `access_denied` | gestor do setor do colaborador que escreveu |
| `GET /api/conversas` (muda) | sessão | `conversas[]` e `aviso` (texto ou `null`) | como hoje: `200`, `401`, `403` administrador | colaborador e gestor |

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Rotas e campos da leitura | `GET /api/equipe` -> `{"pessoas": [{"email": "...", "nome": "...", "conversas": [{"id": 1, "titulo": "...", "atualizada_em": "..."}]}], "vazio": false}`; `GET /api/equipe/conversas/{id}` -> `{"id", "titulo", "atualizada_em", "pessoa": {"email", "nome"}, "turnos": [<present_turn>], "cotacao": <rate_info>}`; tipos `Equipe`, `PessoaEquipe` e `ConversaEquipe` em `web/src/api.ts` | abrir a conversa do colaborador por `GET /api/conversas/{id}` com uma exceção para o gestor: as rotas de conversa passam a ter dois donos, e a mesma exceção chegaria perto de `/anexo` e `/turnos`, onde o PRD proíbe o gestor (`.prd/...md:82`) |
| 2. Aviso na lista do chat | `GET /api/conversas` -> `{"conversas": [...], "aviso": "O gestor do seu setor pode ler estas conversas." \| null}`; tipo de `api.conversas` em `web/src/api.ts` | o front decidir pelo `perfil` da sessão: a regra de quem é lido ficaria fora do que os testes alcançam. Levar a frase na sessão (`_pessoa`, `switch/api.py:560-567`), que a tela já tem antes de qualquer pedido: o mesmo dicionário sai em `/api/entrar`, `/api/trocar`, `/api/sessao` e em cada pessoa de `/api/elenco`, e o contrato da sessão (AD-031) mudaria por causa de uma frase do chat. O que ela dava a mais, a frase sem depender da lista carregar, fica dito no critério 25 |

- Nothing else in this change is hard to reverse

## Criteria

### S1: O gestor lê as conversas da equipe (P1)

A Helena abre "Conversas da equipe", vê a Ana e o Bruno, abre uma conversa da Ana e lê os turnos, sem campo de pergunta. A Lúcia vê o vazio. O administrador e o colaborador não entram.

**Acceptance Criteria**

1. WHEN um gestor chama `GET /api/equipe` THEN o `switch` SHALL responder 200 com uma entrada em `pessoas` para cada pessoa de `role = 'colaborador'` do setor dele, por nome e, no empate, por e-mail, e em cada uma as conversas dela gravadas naquele setor que têm ao menos um turno, por `updated_at` decrescente e, no empate, por id decrescente
   - Helena -> Ana Lima, Bruno Dias; uma conversa da Ana com turno aparece; uma conversa da Ana sem turno não aparece; a conversa da própria Helena não aparece; a conversa da Carla (Jurídico) não aparece
   - o caso forte (A1): uma conversa da Ana com turno e `conversations.sector_id` do Jurídico, gravada direto no banco, não aparece para a Helena nem para o Igor
2. WHEN um colaborador do setor não tem conversa com turno THEN `GET /api/equipe` SHALL trazê-lo com `conversas: []`
   - Bruno sem conversa -> `{"nome": "Bruno Dias", "conversas": []}`
3. WHEN um gestor chama `GET /api/equipe` THEN o `switch` SHALL responder com `vazio` verdadeiro se nenhuma pessoa de `pessoas` tem conversa, e falso se alguma tem
   - Lúcia (RH, sem colaboradores) -> `pessoas: []`, `vazio: true`; Helena com Ana e Bruno sem conversa -> duas pessoas, `vazio: true`; a Ana faz um turno -> `vazio: false`; a Ana só tem uma conversa sem turno -> `vazio: true`
4. WHEN um gestor chama `GET /api/equipe/conversas/{id}` de uma conversa de um colaborador do setor dele THEN o `switch` SHALL responder 200 com `pessoa` (email e nome de quem escreveu), `titulo` e cada turno com pergunta, nome do anexo, resposta, rota, motivo, modelo, tokens de entrada, de saída e total, e custo em dólar e, com cotação, em real, na ordem em que foram gravados
   - a conversa da Ana ainda sem turno, pedida pelo id -> 200 com `turnos: []`, como a rota da dona (AD-037); o texto do anexo não vem em nenhum campo
5. IF um gestor pede em `GET /api/equipe/conversas/{id}` uma conversa de outro setor, dele mesmo ou de outro gestor THEN o `switch` SHALL responder 403 "Esta conversa não é da sua equipe." e gravar um `access_denied` com quem pediu e o setor dele, sem texto, e nenhum turno
   - Igor pede a conversa da Ana -> 403; Helena pede a própria -> 403; o evento não contém o texto da conversa
   - o caso forte (A1): a conversa da Ana com `conversations.sector_id` do Jurídico -> 403 para a Helena e para o Igor
6. IF um gestor pede em `GET /api/equipe/conversas/{id}` um `id` que não existe THEN o `switch` SHALL responder 404 "Esta conversa não existe." sem gravar evento
7. IF um colaborador chama `GET /api/equipe` ou `GET /api/equipe/conversas/{id}` THEN o `switch` SHALL responder 403 "Só o gestor lê as conversas da equipe." e gravar um `access_denied`, exista o `id` ou não
   - Ana pede a conversa do Bruno pelo id -> 403, não 200; Ana pede o id 9999 -> 403, não 404
8. IF o administrador chama `GET /api/equipe` ou `GET /api/equipe/conversas/{id}` THEN o `switch` SHALL responder 403 "O administrador não lê conversas." e gravar um `access_denied`, exista o `id` ou não
9. IF não há sessão THEN as duas rotas SHALL responder 401 "Entre com seu e-mail e senha." sem gravar evento
10. WHEN o gestor chama `GET /api/conversas/{id}`, `PUT /api/conversas/{id}/anexo` ou `POST /api/conversas/{id}/turnos` na conversa de um colaborador do setor dele THEN o `switch` SHALL responder 403 "Esta conversa não é sua.", como hoje, sem turno e sem chamar o gateway (`tests/test_conversas.py:507-530` continua passando sem mudança)
11. WHEN um gestor lê a lista ou uma conversa da equipe THEN o `switch` SHALL não gravar nada: o número de linhas de `usage_events` e de `turns` e o `updated_at` da conversa ficam iguais, e `GET /api/uso` e `GET /api/registros` devolvem o mesmo antes e depois
12. WHEN um gestor entra THEN o menu SHALL trazer "Conversas da equipe" logo depois de "Chat"; o menu do colaborador e o do administrador não o trazem
13. IF um colaborador ou o administrador abre `#/equipe` THEN a tela SHALL mostrar "Esta tela não é do seu perfil" com a saída, como em `web/src/components/Shell.tsx:207-218`, sem chamar `GET /api/equipe`: "Registros" não ganha uma entrada recusada por isso
14. WHEN a Helena clica numa conversa da Ana na lista THEN a tela SHALL mostrar o nome da Ana, o título da conversa e os turnos como o chat os mostra (pergunta, rota com motivo, resposta, modelo, tokens e custo), sem campo de pergunta, sem botão de anexo e sem "Nova conversa", e a conversa clicada SHALL ficar marcada na lista
15. WHILE o gestor lê um turno THEN a dica da rota SHALL falar de quem perguntou, nunca "seu limite": rota simples "Modelo barato, não gasta o limite de quem perguntou.", rota forte "Modelo forte, gasta o limite do mês de quem perguntou."; no chat as dicas ficam como estão
16. WHEN o gestor abre "Conversas da equipe" e a equipe tem conversa THEN a tela SHALL chegar sem nenhuma conversa aberta, com um ícone e "Escolha uma conversa para ler." no lugar dos turnos, e em 390 px com um botão "Ver as conversas" que abre a lista (P5)
17. WHEN `GET /api/equipe` responde `vazio` verdadeiro THEN a tela SHALL mostrar um ícone, "Nenhuma conversa na equipe." e "As conversas aparecem aqui quando alguém da equipe usar o chat.", sem a lista
18. WHEN `vazio` é falso e uma pessoa vem com `conversas: []` THEN a lista SHALL mostrar o nome dela com "Nenhuma conversa ainda."
19. WHILE a lista ou a conversa carregam THEN a tela SHALL mostrar um `Skeleton` no formato de cada bloco
20. IF `GET /api/equipe` ou `GET /api/equipe/conversas/{id}` falha THEN só o bloco dela SHALL mostrar o erro com "Tentar de novo", e o outro continua de pé
21. WHILE a janela tem 390 px THEN a lista SHALL abrir num `Drawer`, como no chat, fechar quando o gestor escolhe uma conversa, e a página não rola de lado
22. WHEN a fatia fecha THEN a tela SHALL ter sido usada no browser com o `switch` real e um gateway falso: Helena em 1440 e 390 px, claro e escuro, chegando sem conversa aberta e abrindo conversas da Ana e do Bruno; a dica da rota forte lida num turno; Lúcia no vazio; Ana e administrador em `#/equipe`; o erro e o carregando por stub; e "Uso" e "Registros" da Helena conferidos antes e depois da leitura

### S2: O colaborador vê o aviso no chat (P1)

A Ana abre o chat e lê, sem rolar, que o gestor do setor pode ler as conversas dela. A Helena não vê o aviso no chat dela.

**Acceptance Criteria**

23. WHEN um colaborador chama `GET /api/conversas` THEN o `switch` SHALL responder com `aviso` igual a "O gestor do seu setor pode ler estas conversas."; WHEN um gestor chama THEN `aviso` SHALL ser `null`
    - Ana -> a frase; Helena -> `null`; Ana sem nenhuma conversa -> a frase
24. WHILE o colaborador está no chat com a lista carregada THEN a frase SHALL ficar visível sem rolar, em 1440 e em 390 px, com a conversa vazia e com turnos; ela não tem botão de fechar
25. IF `GET /api/conversas` falha THEN o chat SHALL mostrar o erro da lista com "Tentar de novo", como hoje, e a frase SHALL aparecer quando a lista carregar; uma frase já mostrada não some enquanto a lista recarrega
26. WHEN a fatia fecha THEN o chat SHALL ter sido usado no browser: Ana em 1440 e 390 px, claro e escuro, enviando uma pergunta com o gateway falso, e Helena conferida sem a frase

## Design

Nenhuma captura veio com o pedido. A tela segue o `DESIGN.md` e o chat que o núcleo montou; o Gate do `DESIGN.md` fecha as duas fatias.

| Peça | Elemento focal (o que se lê em dois segundos) | Padrões compostos | Motion | Estados |
| --- | --- | --- | --- | --- |
| "Conversas da equipe" (S1) | o nome do colaborador e o título da conversa aberta, acima dos turnos; antes de abrir uma, a lista por pessoa | o `Card` de duas colunas do chat (`web/src/pages/Chat.tsx:194-473`): lista à esquerda e `Drawer` em 390 px; a lista agrupada por pessoa com o botão de conversa da `Lista` (`Chat.tsx:149-192`); `TurnoView` (`Chat.tsx:94-114`) e `ConversaSkeleton` (`Chat.tsx:132-147`) reaproveitados; `BlockError` (`web/src/pages/Uso.tsx:22`) | `Entra` dos turnos (`Chat.tsx:86`) e a troca de página do `Shell` (`web/src/components/motion.tsx:25`); nada novo | carregando (lista e conversa), vazio da equipe, pessoa sem conversa, nenhuma conversa aberta, erro por bloco, 403 de perfil pelo `Shell` |
| Aviso no chat (S2) | a frase, uma linha, com o ícone `EyeOutlined` | o chat já tem um `Alert` de segurança que fecha (`Chat.tsx:373`); o aviso fica fora dele, porque não fecha: `Typography.Text type="secondary"` junto ao campo de pergunta, ou `Alert` `type="info"` sem `closable`; o build escolhe o que passa no Gate em claro e escuro sem azul padrão | nenhum | visível ao colaborador com a lista carregada; ausente ao gestor |

O `TurnoView` e o `ConversaSkeleton` saem do `Chat.tsx` para um módulo compartilhado, com o que eles usam (`Pergunta`, `RotaTag`, `Entra`). O `TurnoView` desenha o mesmo; a única diferença é a dica da rota, que na leitura fala de quem perguntou (critério 15). É a única mudança no chat na S1. O `Chat.tsx` já tem um estado chamado `aviso` para o erro do envio (`Chat.tsx:207`); o aviso da S2 é outro estado. O ícone do menu é `TeamOutlined`. As frases dos critérios 5, 7, 8, 15, 16, 17, 18 e 23 passaram pela `humanizer` na revisão do plano e são as que os testes afirmam; o build não as reescreve.

## Out of scope

| Excluded | Why |
| --- | --- |
| Gravar no registro que o gestor leu uma conversa | o registro guarda o que o PRD lista (turno, bloqueado, entrada recusada, anexo recusado) e essa regra não se reabre |
| Aviso ao colaborador de que uma conversa foi lida | capacidade nova; o PRD pede só o aviso fixo |
| Pesquisa nas conversas da equipe | a pesquisa do PRD é só nas próprias conversas, e é outro item da fila |
| Pessoa desativada na lista | o cadastro com desativação ainda não existe; o plano do cadastro decide se o gestor continua lendo as conversas de quem saiu |
| Gestor lendo a conversa de outro gestor, administrador lendo qualquer conversa | proibido pelo PRD (`:48`, `:81`, `:150`) |
| Texto do anexo na leitura | o dono também não o vê no chat; `present_turn` devolve só o nome (`switch/conversa.py:59`) |
| Ordem dos nomes sem diferenciar maiúscula e acento | o elenco é fixo e não tem nome que mude de lugar; o plano do cadastro decide quando houver nomes livres |
| Tela da V1 (`switch/page.py`) | não tem conversas |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| A1. Quem conta como "da equipe" | colaborador cujo `users.sector_id` é o do gestor, e a conversa com `conversations.sector_id` igual; os dois coincidem hoje porque ninguém troca de setor (critérios 1 e 5) | o PRD não prevê troca de setor no cadastro (`:33`); exigir os dois evita que uma troca futura exponha conversa antiga ao gestor novo, e é a mesma regra do custo na AD-039: o que foi gravado num setor conta lá - user, 04/12/2026: "aprovado, A1 a A5 confirmadas, pode commitar" | y |
| A2. Frases das recusas | "Esta conversa não é da sua equipe.", "Só o gestor lê as conversas da equipe.", "O administrador não lê conversas." | seguem o tom de `ADMIN_DENIED` e `NOT_YOURS` (`switch/conversa.py:12-14`); conferidas pela `humanizer` na revisão do plano - user, 04/12/2026: "aprovado, A1 a A5 confirmadas, pode commitar" | y |
| A3. Nome e lugar do menu | "Conversas da equipe", depois de "Chat", ícone `TeamOutlined`, rota `#/equipe` | é o nome que a Journey usa (`:150`) - user, 04/12/2026: "aprovado, A1 a A5 confirmadas, pode commitar" | y |
| A4. A conversa aberta não muda de lugar na lista | a leitura não toca em `updated_at` (critério 11) | ler não é escrever; a lista do colaborador não pode mudar porque o gestor leu - user, 04/12/2026: "aprovado, A1 a A5 confirmadas, pode commitar" | y |
| A5. Frases novas da tela | "Escolha uma conversa para ler.", "Ver as conversas", "As conversas aparecem aqui quando alguém da equipe usar o chat.", "Nenhuma conversa ainda." e as duas dicas da rota do critério 15 | o PRD só dá "Nenhuma conversa na equipe." (`:151`); o Gate pede o próximo passo no vazio - user, 04/12/2026: "aprovado, A1 a A5 confirmadas, pode commitar" | y |
| P1. Texto e lugar do aviso no chat do colaborador | "O gestor do seu setor pode ler estas conversas.", fixo, visível sem rolar, sem botão de fechar, só para o colaborador (critérios 23 e 24) | padrão que o PRD adotou (`:167`); um aviso que fecha deixa de avisar na visita seguinte; ninguém lê as conversas do gestor - user, 03/12/2026: "P1 a P4: recomendado" | y |
| P2. Custo de cada turno na leitura | aparece, igual ao chat: dólar e, com cotação, real (critério 4) | o gestor já vê o custo de cada pessoa do setor em "Uso"; o turno tem uma forma só (`TurnoView`) - user, 03/12/2026: "P1 a P4: recomendado" | y |
| P3. Colaborador sem conversa | aparece com "Nenhuma conversa ainda."; "Nenhuma conversa na equipe." quando ninguém da equipe tem conversa (critérios 2, 3, 17 e 18) | o gestor vê quem ainda não usou o chat - user, 03/12/2026: "P1 a P4: recomendado" | y |
| P4. Ordem das pessoas | por nome (critério 1) | elenco pequeno e fixo; a ordem não muda entre ensaios - user, 03/12/2026: "P1 a P4: recomendado" | y |
| P5. O que o gestor vê ao abrir "Conversas da equipe", antes de escolher uma conversa | nenhuma conversa aberta, com "Escolha uma conversa para ler." e, em 390 px, o botão "Ver as conversas" que abre a lista (critério 16) | quem decide de quem ler é o gestor; a lista sai por nome e a conversa mais recente da equipe pode não ser a primeira, então abrir uma sozinha mostraria na banca um texto que ninguém escolheu. Recusada: abrir sozinha a conversa mais recente - user, 04/12/2026: "pode fazer o recomendado" | y |

**Open questions:** none - P1 a P4 respondidas pelo autor em 03/12/2026 ("P1 a P4: recomendado") e P5 em 04/12/2026 ("pode fazer o recomendado"), registradas acima. A1 a A5 confirmadas pelo autor em 04/12/2026 ("aprovado, A1 a A5 confirmadas, pode commitar").

## Prazo e corte

Cabe até 08/12. A regra é uma consulta e duas rotas sobre tabelas que existem, com o 403 e o `access_denied` que o chat já tem; a tela reaproveita o chat inteiro menos o campo de pergunta. Estimativa: S1 um dia com o uso no browser, S2 meio dia, revisão e passe de correção no meio dia seguinte; fica até 05/12 ou 06/12. A revisão do plano acrescentou seis critérios e nenhum trabalho de outro tamanho: um campo, uma ordem de conferência, três frases e um estado de chegada. Se apertar, não se corta só uma fatia: o aviso só faz sentido com a leitura, e a leitura sem aviso deixa o colaborador sem saber. Se for preciso cortar, sai a feature inteira, como a regra de corte já prevê; cortar depois do build é reverter os dois commits, porque o aviso sozinho diria algo que o produto não faz.

O que pesa no prazo não está nesta feature. O "Going wrong" do PRD (`:24`) é o chat novo não responder nas três rotas em 08/12, e até aqui nenhuma pergunta passou por modelo de verdade na interface nova: os critérios 22, 47, 63 e 76 do núcleo continuam abertos e dependem do `.env` do autor e das portas livres. Esse uso com o Compose vem antes de qualquer item da fila e não cabe ao build desta feature. Depois da leitura ficam nove itens da fila para os dias 06 a 12/12; em 12/12 cada um que não estiver pronto sai, na ordem.

## Differences from the source

None - nenhuma fonte visual veio com o pedido; o PRD é a fonte, e o plano segue o que ele diz.

## Sources

- `.prd/chat-corporativo-com-switch.md:48`, `:81-82`, `:96`, `:132`, `:150-151`, `:167` - binding - quem lê, quem não lê, a recusa, o vazio e o aviso
- `.specs/features/nucleo-chat/plan.md:348` - binding - o aviso entra neste plano
- AD-034 (rotas de conversa, `access_denied` do administrador), AD-037 (conversa sem turno fora da lista), AD-033 (real ao lado do dólar), AD-038 (o vazio decidido na API, `estimated_empty`), AD-039 (o que foi gravado num setor conta lá) - binding
- Componentes e props, conferidos nos tipos instalados (`web/node_modules/antd/es`, antd 6.7.0) na escrita e de novo na revisão do plano, e já usados no `web/` que compila:
  - `Alert` `title`, `showIcon`, `closable`: `alert/Alert.d.ts:48`, `:65`, `:38`; uso em `web/src/pages/Chat.tsx:373`, `:428`
  - `Button` `color`, `variant`, `block`: `button/Button.d.ts:22-23`, `:40`; uso em `Chat.tsx:164-172`
  - `Drawer` `size`, `open`, `placement`: `drawer/Drawer.d.ts:17`, `:19`, `:39`; uso em `Chat.tsx:349`
  - `Empty` `image`, `description`: `empty/index.d.ts:28-29`; uso em `Chat.tsx:158`, `:384-393`
  - `Skeleton` `paragraph`, `Skeleton.Button`: `skeleton/Skeleton.d.ts:41`, `:50`; uso em `Chat.tsx:132-147`
  - `Typography.Text` `type`, `ellipsis`, `code`, `strong`: `typography/Base/index.d.ts:88`, `:90`, `:92`, `:96`, `typography/Text.d.ts:4`; uso em `Chat.tsx:175`, `:388`
  - `Grid.useBreakpoint`: `grid/index.d.ts:3`; uso em `web/src/components/Shell.tsx:50`
  - `Card`, `Flex`, `Tag`, `Result`: já usados em `Chat.tsx:16` e `Shell.tsx:2`, sem prop nova
  - Na S1, além das de cima: `Card` `title`: `card/Card.d.ts:40`; `Empty` `children`: `empty/index.d.ts:30`; `Skeleton.Button` `size`: `skeleton/Button.d.ts:8`; `Drawer` `destroyOnHidden`: `drawer/Drawer.d.ts:26`; ícones `ReadOutlined`, `UserOutlined` e `UnorderedListOutlined` (`es/icons/*.d.ts`)
  - Ícones `TeamOutlined` e `EyeOutlined` de `@ant-design/icons` (`es/icons/TeamOutlined.d.ts`, `es/icons/EyeOutlined.d.ts`); `TeamOutlined` já importado em `web/src/pages/Uso.tsx:1`
