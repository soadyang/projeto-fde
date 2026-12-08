# Pesquisa nas próprias conversas

**Approved**: 2026-12-08 - user: "plano aprovado, forneça o prompt para nova sessao"
**Settled mid-build:** 08/12/2026, no build da S1. O `Typography.Text mark` do antd 6.7.0 pinta o fundo com `gold[2]` fixo (`web/node_modules/antd/es/typography/style/mixins.js:90-94`), `#FFE58F` com texto preto nos dois modos, medido no browser: o contraste passa, mas a cor não é a do tema, e nenhum token do `ConfigProvider` a troca. Pergunta: "Como a marca fica?" Resposta do autor: "Regra no index.css (Recomendado)": uma regra em `web/src/index.css`, `.ant-typography mark` com fundo `var(--ant-color-primary)` e texto `var(--ant-color-text-light-solid)` (o `on-accent` do tema), sem hex; o par `accent`/`on-accent` já está no `DESIGN.md` e em `tests/test_design_tokens.py`, e nada novo entra neles.
**Build:** S1 (critérios 1 a 21) construída em 08/12/2026 no Opus 5.5. `switch/pesquisa.py` (novo): `parse_texto` (texto reduzido, 2 a 100 caracteres, as duas frases de recusa da A6) e `search` (compara sem caixa nem acento caractere por caractere e devolve a posição no texto guardado, para o `achado` sair com a caixa e os acentos dele; pergunta, nome do anexo, resposta, depois o título; turno de maior id; 40 antes e 80 depois com "…"; `updated_at` e id decrescentes; corte em 50). `Store.search_turns` (só leitura, sem `attachment_text`). `POST /api/pesquisa` em `switch/api.py`, com `_chatter` antes da leitura do corpo; a porta 1 é a AD-053. `tests/test_pesquisa.py` (67 testes) com os exemplos do plano e os casos fortes (empate, 50 e 51, 40 e 80 exatos, espaços reduzidos dentro do `achado`, sinais de regex, o banco inteiro igual antes e depois). No front: `api.pesquisar` e os tipos `OndePesquisa`, `TrechoPesquisa`, `ResultadoPesquisa` e `Pesquisa` em `web/src/api.ts`; em `web/src/pages/Chat.tsx`, o campo no bloco da lista (o `Drawer` "Conversas" no celular), a pausa de 300 ms e o Enter, `Resultados` e `ResultadoView` com o trecho desenhado como veio, a contagem e o vazio numa região `role="status"` que fica montada do carregando ao resultado, o `Skeleton` no formato das linhas, o `BlockError` com "Tentar de novo" que refaz o mesmo texto, um número por pedido para ignorar a resposta de um texto que já saiu do campo, e os resultados sem clique enquanto um turno ou anexo espera. A tela só decide se já dá para pedir (2 caracteres depois de reduzir os espaços) e não filtra, não ordena nem corta. Três ajustes que o uso no browser pediu: (1) a regra da marca em `web/src/index.css` (ver **Settled mid-build:**); (2) o botão de limpar sai do `pt_BR` do antd 6.7.0 com o nome "Clear" (`node_modules/antd/es/locale/pt_BR.js:18`), e o campo passa `allowClear={{ label: "Limpar a pesquisa" }}`; (3) ao virar a conversa ativa o antd troca `variant` de `text` para `filled`, embrulha o botão num `Wave` (`node_modules/antd/es/button/Button.js:301`) e o recria, e o foco caía no `body`: o resultado devolve o foco ao botão novo quando quem abriu estava com o foco nele; o resultado usa o raio `borderRadiusLG`, porque a pílula numa linha de quatro linhas cortava o texto no contorno de foco. Rodado: `python -m pytest` (594 passando, eram 527; `data/switch.db` com a mesma data e o mesmo tamanho antes e depois, só `stat`), `tsc -b`, `npm run build` (só o aviso de pedaço acima de 500 kB, que já existia); 32 mutações numa cópia no scratchpad, todas derrubam teste (sem tirar acento, diferenciando caixa, sem reduzir espaços no guardado e no digitado, procurando no texto do PDF, sem a resposta, sem o nome do anexo, a resposta antes da pergunta, o turno mais antigo, `turnos_com_texto` sempre 1, sem o título, ordem crescente, empate sem id, ordem só por id, corte em 51, `mais` com 50, 41 antes, 79 depois, sem "…" de cada lado, mínimo 1, máximo 101, número virando texto, conversas do setor, conversa sem turno entrando, o termo como regex, `achado` em minúsculas, o administrador passando, a pesquisa gravando evento, a pesquisa tocando em `updated_at`, a última ocorrência no lugar da primeira, `total` depois do corte). No browser, pelo MCP `playwright`, com o `switch` real na porta 8066, banco descartável no scratchpad, gateway que recusa (porta 9) e turnos sintéticos gravados direto no banco: o fluxo do critério 21 em 1440 px no escuro (com mouse) e no claro (só teclado, inclusive a troca para a Helena e o menu), e em 390 px no claro e no escuro (com toque no painel); "Registros" da Ana igual, campo por campo, antes e depois das pesquisas, em 1440 e em 390 px; a marca medida nos dois modos, `#FFD60A` com `#111111`, 13,38:1; os estados do erro (o `fetch` da página recusando uma vez), da resposta atrasada (a de "nota" chegando 1,5 s depois da de "rescisão") e do turno esperando, com o `fetch` da página embrulhado; 51 conversas do Bruno com "multa" para o aviso de "há mais" e o "em 2 turnos"; o administrador sem "Chat" no menu e sem o campo; o texto pesquisado não aparece no log do servidor nem no banco. Não rodado: a Helena em 390 px foi conferida pela API (`POST /api/pesquisa` com a sessão dela), não pela tela; o leitor de tela não foi usado, só o `role="status"` lido no DOM; nenhuma pergunta foi feita a modelo; a porta 8000, `data/switch.db` e o Compose não foram tocados. Aberto, fora do plano: a lista de conversas que já existia perde o foco do mesmo jeito ao abrir uma conversa pelo teclado (o `Button` recriado pelo `Wave`), e todo `allowClear` do app herda o "Clear" do `pt_BR`; nenhum dos dois foi mexido. S2 (critérios 22 a 26) construída em 08/12/2026 no Opus 5.5, só no front. `web/src/components/Turno.tsx`: `Entra` ganhou duas props opcionais, `ancora` (o id do turno, escrito como `data-turno` no bloco, que é o ponto de rolagem) e `destaque` (um número; cada valor novo acende o fundo). Com `ancora`, o bloco tem um fundo atrás do turno com `token.colorPrimaryBg` e `token.borderRadiusLG`, animado por `useAnimate` em `opacity` `[1, 1, 0]`, 1,6 s, `times` `[0, 0.35, 1]`; com `useReducedMotion`, o fundo vai a 1 e volta a 0 aos 1,6 s sem transição; ao ser interrompido, o fundo vai a 0. Sem `ancora`, como em `web/src/pages/Equipe.tsx`, o bloco sai igual ao de antes. `web/src/pages/Chat.tsx`: `abrir(id, turno)` guarda `irPara` (`turno` e um número por abertura); o `useLayoutEffect` que rolava sempre para o fim agora, uma vez por abertura, procura `[data-turno]` do turno pedido e rola o painel até ele (16 px acima do topo do bloco), com `behavior` `"smooth"`, ou `"auto"` com movimento reduzido, e acende o destaque; sem `irPara`, ou sem o turno na tela, rola para o fim como antes. O resultado passa `trecho.turno_id`, nulo no de título, e a lista passa só o id. Abrir um resultado da conversa que já está aberta e pronta não pede `GET /api/conversas/{id}`: só rola. Abrir pela lista, "Nova conversa" e o resultado de título limpam `irPara` e o destaque. Depois de um turno gravado, se o campo tem 2 caracteres ou mais, a pesquisa se refaz com o texto que está no campo (lido de uma `ref`), pelo mesmo `pesquisar` da S1 e com a mesma guarda de resposta atrasada; o turno novo muda `turnos.length`, e a conversa vai ao fim. Nenhuma mudança no `switch`, nenhuma frase nova na tela. Rodado: `python -m pytest` (594 passando; `data/switch.db` com a mesma data e o mesmo tamanho antes e depois, só `stat`), `tsc -b`, `npm run build` (só o aviso de pedaço acima de 500 kB, que já existia). No browser, pelo MCP `playwright`, com o `switch` real na porta 8066, banco descartável no scratchpad e um gateway falso local que devolve texto fixo e 4 + 6 tokens, como o `SpyGateway` de `tests/test_conversas.py`, sem rede nem modelo; a Ana com quatro conversas sintéticas gravadas pelo `Store` antes de subir, uma de 12 turnos com "aditamento contratual de fornecedor" e "altera prazo" só no turno 2, e uma com "ditames" só no título, gravado direto no banco. O fluxo do critério 26, uma vez por passada, cada uma com um texto que até ali só estava no turno 2: 1440 px no claro ("aditamento"), 1440 px no escuro ("fornecedor"), 390 px no escuro ("assinaturas", com o painel "Conversas"), 390 px no claro ("contratual") e 1440 px no claro com `reducedMotion: reduce` e a página recarregada ("altera prazo"). Em cada uma, pelo DOM: o turno 2 à vista e o 12 fora; depois da pergunta nova com o mesmo texto, o resultado com "em 2 turnos" e o painel no fim, no turno novo. A opacidade do fundo medida de 200 em 200 ms: sem a preferência, 1 até ~0,4 s e 0 aos 1,8 s, com uma animação WAAPI; com ela, 1 sem animação até 1,5 s, 0 aos 1,7 s, e o `scrollTop` já no lugar aos 85 ms. Critério 23: dois cliques no resultado da conversa aberta e um só `GET /api/conversas/3`, o da abertura pela lista (lista de pedidos do browser). Critério 25: a conversa longa aberta pela lista com os turnos 10 a 12 à vista e o painel no fim. O resultado de "ditames" (`onde` "titulo") abriu no fim, sem destaque. "Conversas da equipe" com a Helena: a conversa da Ana abre como antes, sem `data-turno` nem fundo no DOM. O texto sobre o fundo do destaque usa os pares de `accent-bg` que `tests/test_design_tokens.py:73-77` já confere; nenhum par novo. Não rodado: um leitor de tela; a troca da preferência de movimento com a página aberta (o `useReducedMotion` lê a preferência ao montar, como no `Entra` de antes; só a passada com a página recarregada foi feita). Visto no caminho, fora da S2 e sem código: uma pergunta que caiu na rota forte recebeu 429, porque o gestor da Ana não tinha definido limite no banco de teste; a pergunta voltou ao campo e a pesquisa não se refez, como manda o critério 24 (só turno gravado). Nenhuma pergunta foi feita a modelo; a porta 8000, `data/switch.db` e o Compose não foram tocados.
**Review:** sent at 1209fef
**Fix pass:** done - corrigido só o O4, em 08/12/2026, no Opus 5.5. Em `web/src/pages/Chat.tsx`, `mudarBusca` não põe mais a pesquisa em "carregando" na tecla: durante a pausa de 300 ms (A5) a lista mostra o que mostrava (a lista de conversas, o resultado ou o erro anterior), e o `Skeleton` entra quando o pedido sai, em `pesquisar`, pela pausa, pelo Enter, pelo "Tentar de novo" ou pela pesquisa refeita depois de um turno gravado, e fica até a resposta ou o erro. A guarda do critério 19 (o número por pedido, que sobe a cada tecla), o `role="status"`, o critério 24 e a volta à lista abaixo de 2 caracteres não mudaram. Uma linha tirada e um comentário; nenhum outro arquivo do front nem do `switch`, nenhuma frase nova. O1, O2 e O3 ficaram como estão, por decisão do autor ("corrigir só o O4"). Rodado: `python -m pytest` (594 passando; `data/switch.db` com a mesma data e o mesmo tamanho antes e depois, só `stat`), `npx tsc -b`, `npm run build` (só o aviso de pedaço acima de 500 kB, que já existia). No browser, pelo MCP `playwright`, com o `switch` real (`create_app`) na porta 8068, banco descartável no scratchpad, `SWITCH_DEMO_PASSWORD` sintética, gateway falso de texto fixo como o `SpyGateway` e as conversas sintéticas da revisão gravadas pelo `Store`; `POST /api/pesquisa` atrasado por `page.route` (1,5 s, 100 ms num texto, e um pedido abortado para o erro). Em 1440 px no claro e em 390 px no escuro (modo trocado pelo botão "Usar o modo escuro", painel "Conversas"), digitando tecla a tecla, lido no DOM depois de cada tecla: nenhum `Skeleton` e nenhum pedido durante a pausa, a lista de conversas na tela; o `Skeleton` (3 linhas em `aria-label="Pesquisando"`) e o `role="status"` montado logo que o pedido sai, até a resposta; com resultado na tela, mais uma tecla mantém o resultado anterior até o pedido novo sair; Enter mostra o `Skeleton` em 50 ms; 1 caractere e o campo limpo voltam à lista. Critério 19: a resposta de "rescisão" chegando depois da do texto que entrou no lugar foi ignorada, nos dois tamanhos. Erro e "Tentar de novo" (1440 px): o erro no bloco, e o `Skeleton` ao refazer. Critério 24 (1440 px claro e 390 px escuro): depois de um turno gravado numa conversa nova, a pesquisa se refez com o texto do campo e passou de 1 para 2 conversas. Fica como já era: se a pessoa muda o texto com um pedido em andamento, o `Skeleton` daquele pedido segue na tela durante a pausa (a lista mostrava o `Skeleton`), e a resposta dele é ignorada. Não rodado: leitor de tela. O servidor foi parado; a porta 8000, `data/switch.db` e o Compose não foram tocados.

## Ordem

É o terceiro dos seis itens da fila, lida de trás para frente (`.prd/chat-corporativo-com-switch.md:73`, AD-047). A tela inicial e o cadastro de pessoas fecharam. Depois deste vêm "Como funciona", a tela de modelos e a vitrine. Se sair no corte, o PRD não deixa nada no lugar: a pesquisa passa para Out com o motivo (`:75`).

## Problem

Quem usa o chat só acha uma conversa antiga pelo título e pela data na lista (`web/src/pages/Chat.tsx:52-94`). O título são os 60 primeiros caracteres da primeira pergunta (`switch/store.py:849-853`), então um assunto que apareceu no terceiro turno, ou só na resposta, não está em lugar nenhum da lista: a pessoa abre conversa por conversa e lê. O `switch` não tem rota nem método que procure texto; o PRD pede a pesquisa (`:43`, `:124`) e ela não existe em nenhuma camada.

Quando isto sair: no chat, a pessoa digita um texto no campo de pesquisa, vê as próprias conversas em que ele aparece, cada uma com o título, o trecho e a data e hora, ou "Nada encontrado.", e abre a conversa no turno em que o texto está.

## Levantamento

| Peça | Onde | O que faz hoje | O que falta |
| --- | --- | --- | --- |
| Texto das conversas | `turns` (`switch/store.py:997-1006`): `question`, `attachment_name`, `attachment_text`, `answer`; `conversations.title` (`:989-996`) | guardado em texto puro, por conversa, com `user_id` na conversa | nada no esquema; falta ler os turnos de uma pessoa de uma vez |
| Lista das conversas | `Store.conversations` (`switch/store.py:653-666`), `GET /api/conversas` (`switch/api.py:248-252`) | só as da pessoa, só as que têm turno (AD-037), por `updated_at` e id decrescentes | a pesquisa segue as mesmas três regras |
| Guarda do chat | `_chatter` (`switch/api.py:638-645`) | sem sessão 401; administrador 403 "O administrador não pergunta no chat." com `access_denied` (AD-034) | nada; a rota nova usa a mesma guarda |
| Abrir conversa | `GET /api/conversas/{id}`, `_own` (`switch/api.py:665-674`), `abrir` em `Chat.tsx:142-154` | abre só a da pessoa; a tela rola para o fim (`Chat.tsx:239-242`) | abrir no turno do resultado (S2) |
| Turno na tela | `TurnoView` e `Entra` (`web/src/components/Turno.tsx:69`, `:83`), usados em `Chat.tsx:303-307` | um bloco por turno, com `key` pelo id | um ponto de rolagem por turno (S2) |
| Data e hora | `when` (`web/src/components/Turno.tsx:26-29`) | dia, mês, hora e minuto em pt-BR | nada; o resultado usa a mesma função |

Pesquisar não existe em lugar nenhum: nem rota, nem método do `Store`, nem campo na tela.

## Shape

Reusa a guarda `_chatter`, as tabelas `conversations` e `turns` como estão, a regra da lista (só as da pessoa, só com turno, mais recente primeiro) e a lista de conversas do chat, onde os resultados aparecem; nenhuma tabela, índice ou dependência entra. As regras (como o texto é comparado, em que campos, qual conversa entra, a ordem, o corte em 50, qual trecho e onde ele é cortado) rodam em `switch/pesquisa.py`, uma função pura sobre as linhas que o `Store` devolve, onde o `pytest` alcança; o front não filtra, não ordena, não corta trecho e não acha o termo: desenha `antes`, `achado` e `depois` como vieram.

1. A pessoa digita no campo de pesquisa do chat -> `web/src/pages/Chat.tsx` (exists) espera a pausa na digitação e envia `POST /api/pesquisa` com o texto no corpo
2. `switch/api.py` (exists) confere a sessão e o perfil com `_chatter` (exists)
3. `switch/pesquisa.py` (new) normaliza o texto digitado e o recusa se ficar com menos de 2 ou mais de 100 caracteres
4. `Store` (exists) devolve os turnos das conversas da pessoa (`conversations.user_id` igual ao da sessão), com o título e o `updated_at` de cada conversa; só leitura
5. `switch/pesquisa.py` (new) compara, agrupa por conversa, escolhe o trecho, ordena e corta em 50
6. out: a resposta do contrato da seção Surface (door 1); a lista do chat mostra os resultados no lugar das conversas
7. A pessoa clica num resultado -> `Chat.tsx` (exists) abre a conversa por `GET /api/conversas/{id}` (exists) e rola até o turno de `trecho.turno_id`

```mermaid
sequenceDiagram
    participant T as Chat.tsx
    participant A as switch/api.py
    participant P as switch/pesquisa.py
    participant S as Store
    T->>A: 1. POST /api/pesquisa {"texto"}
    A->>A: 2. _chatter: sessão e perfil
    A->>P: 3. normaliza e valida o texto
    P-->>A: texto normalizado, ou 422
    A->>S: 4. turnos das conversas da pessoa
    S-->>A: linhas com título e updated_at
    A->>P: 5. compara, agrupa, escolhe o trecho, ordena, corta
    P-->>A: resultados
    A-->>T: 6. 200 com resultados, total, mais, vazio
    T->>A: 7. GET /api/conversas/{id}
    A-->>T: a conversa; a tela rola até trecho.turno_id
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | "Pesquisa" não existia. Passa a ser: procurar um texto nas próprias conversas, no chat. Não é a leitura do gestor ("Conversas da equipe"), que segue sem pesquisa. |
| stored data | nada: nenhuma coluna, tabela ou índice; a pesquisa não grava. O texto digitado não é guardado. |
| readers | só o chat (`web/src/pages/Chat.tsx`). "Uso", "Registros", "Início", "Indicadores" e "Conversas da equipe" não leem nada novo: critério 12 prova que a pesquisa não cria evento nem mexe em `updated_at`. |

Dos módulos que não se reabrem: `switch/router.py`, `switch/limits.py`, `switch/usage.py`, a frase de segurança e o esquema de `usage_events` ficam fora do diff. `web/src/routes.tsx` também: não entra item de menu.

```mermaid
erDiagram
    USERS ||--o{ CONVERSATIONS : "escreve"
    CONVERSATIONS ||--o{ TURNS : "tem"
```

New: nothing - read only.

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `POST /api/pesquisa` | `{"texto": "<o que a pessoa digitou>"}` | `{"texto", "resultados": [<resultado>], "total", "mais", "vazio"}` | `200`, `401`, `403`, `422` com `{"detail"}` | colaborador e gestor, cada um nas próprias conversas; sem sessão 401 "Entre com seu e-mail e senha."; administrador 403 "O administrador não pergunta no chat." com `access_denied`, como as outras rotas de conversa (AD-034) |

`<resultado>` é `{"id", "titulo", "atualizada_em", "turnos_com_texto", "trecho"}`, com os três primeiros campos iguais aos de `present_conversation` (`switch/conversa.py:74`). `trecho` é `{"turno_id", "onde", "antes", "achado", "depois"}`: `onde` é `"pergunta"`, `"anexo"`, `"resposta"` ou `"titulo"`; `turno_id` é `null` só quando `onde` é `"titulo"`. `texto` devolve o texto pesquisado, já sem espaços nas pontas e com os espaços reduzidos a um. `total` é o número de conversas com o texto; `mais` diz se `total` passou de 50; `vazio` é `total == 0`.

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. O contrato de `POST /api/pesquisa` | o formato da seção Surface, com os nomes de campo em português como em `present_conversation` e `present_turn`, e o trecho já partido em `antes`, `achado` e `depois` | `GET /api/pesquisa?q=`: o texto procurado iria no endereço, e o endereço fica no log de acesso do servidor e no histórico do browser; a pesquisa pode trazer um nome ou um número, e o plano diz que o texto digitado não é guardado. `GET /api/conversas?q=`: mistura duas respostas de formato diferente na rota que a lista já usa (AD-042). Devolver só os ids e deixar o front achar e marcar o termo: a regra de comparação passaria a existir duas vezes, uma delas fora do alcance do `pytest`. |

- Nada mais nesta mudança é difícil de desfazer: nenhuma tabela, coluna, índice ou dependência nova, no `switch` ou no `web/`.
- A porta vira AD no `STATE.md` na fatia que a constrói.

## Criteria

Pessoas dos exemplos, todas do elenco fictício: Ana Lima e Bruno (colaboradores do Financeiro), Helena (gestora do Financeiro). Os textos das conversas são sintéticos, escritos nos testes; nenhum modelo é chamado (o gateway dos testes é falso, como em `tests/test_conversas.py`).

### S1: A pessoa pesquisa um texto no chat e abre a conversa encontrada (P1)

A Ana digita "rescisão" no campo de pesquisa do chat, vê as conversas dela em que a palavra aparece, com o trecho, e abre uma.

**Acceptance Criteria**

1. WHEN o colaborador ou o gestor envia `POST /api/pesquisa` com um texto válido THEN the system SHALL responder 200 com as conversas dele que têm ao menos um turno e em que o texto aparece na pergunta, no nome do anexo ou na resposta de algum turno, ou no título da conversa; o texto de dentro do PDF (`attachment_text`) não é pesquisado
   - Ana com "rescisão" só na resposta do turno 3 de uma conversa → a conversa vem; "contrato.pdf" como nome do anexo e pesquisa "contrato.pdf" → vem; a palavra "aditivo" só dentro do texto do PDF → `vazio` `true`; conversa criada sem turno, de título "Nova conversa", e pesquisa "nova" → não vem (AD-037)
2. The system SHALL comparar sem diferenciar maiúsculas de minúsculas e sem diferenciar letra com acento ou cedilha da letra sem, aceitar trecho parcial de palavra, e procurar o texto digitado como uma frase só, com qualquer sequência de espaços, tabulações e quebras de linha contando como um espaço, dos dois lados
   - "rescisao" acha "Rescisão"; "RESCISÃO" acha "rescisao"; "contrat" acha "contratos"; "aviso  prévio" (dois espaços) acha "aviso\nprévio" (quebra de linha no texto); "prévio aviso" não acha "aviso prévio"; "acao" acha "AÇÃO"
3. IF o texto, depois de tirados os espaços das pontas e reduzidos os do meio, tem menos de 2 caracteres, tem mais de 100, não é texto ou não veio THEN the system SHALL responder 422 com `{"detail"}` e não pesquisar
   - `""`, `"  "`, `"a"`, `" a "`, corpo sem `texto`, `{"texto": 12}`, corpo que não é objeto → "Digite ao menos 2 caracteres."; 101 caracteres → "A pesquisa tem até 100 caracteres."; `"ab"` e 100 caracteres → 200
4. The system SHALL procurar só nas conversas com `conversations.user_id` igual ao da pessoa da sessão, seja ela colaboradora ou gestora; a conversa de outra pessoa nunca vem, nem conta em `total`
   - Ana e Bruno com "reembolso" cada um numa conversa → a Ana recebe só a dela, `total` 1; a Helena, gestora das duas, pesquisa "reembolso" → `vazio` `true`, e depois de escrever ela mesma "reembolso" → só a conversa dela
5. IF quem chama é o administrador THEN the system SHALL responder 403 "O administrador não pergunta no chat." e gravar um `access_denied` sem texto, pela mesma guarda das rotas de conversa; sem sessão, 401 "Entre com seu e-mail e senha." sem gravar nada
6. The system SHALL devolver uma linha por conversa, na ordem da lista do chat (`updated_at` decrescente e, no empate, id decrescente), com `turnos_com_texto` igual ao número de turnos da conversa em que o texto aparece na pergunta, no nome do anexo ou na resposta
   - conversa A atualizada às 10h e B às 11h, as duas com o texto → B, depois A; texto na pergunta e na resposta do mesmo turno → `turnos_com_texto` 1; texto nos turnos 1 e 4 → 2
7. The system SHALL escolher o `trecho` de cada conversa assim: o turno mais recente (maior id) em que o texto aparece; dentro dele, a pergunta, depois o nome do anexo, depois a resposta, o primeiro que tiver o texto, na primeira ocorrência; `achado` são os caracteres do texto guardado, com a caixa e os acentos dele; `antes` traz até 40 caracteres e `depois` até 80, com os espaços reduzidos a um, e cada lado cortado ganha "…" na ponta cortada
   - pesquisa "rescisao", resposta "O prazo da Rescisão é de 30 dias." → `onde` "resposta", `antes` "O prazo da ", `achado` "Rescisão", `depois` " é de 30 dias."; texto nos turnos 1 e 4 → `turno_id` do 4; pergunta e resposta do turno 4 com o texto → `onde` "pergunta"; 200 caracteres antes da ocorrência → `antes` com 40 caracteres depois de "…"; `antes + achado + depois`, sem as reticências, é um pedaço contínuo do texto guardado com os espaços reduzidos
8. IF o texto aparece só no título da conversa, e em nenhum turno THEN the system SHALL trazer a conversa com `trecho.onde` "titulo", `trecho.turno_id` `null`, `turnos_com_texto` 0 e o trecho tirado do título
   - hoje o título nasce da primeira pergunta ou do nome do anexo, e esse caso só existe num teste que grava o título direto no banco; a regra fica escrita para o título poder mudar depois
9. The system SHALL devolver no máximo 50 resultados, com `total` igual ao número de conversas com o texto e `mais` `true` quando `total` passa de 50
   - 51 conversas com o texto → 50 resultados, as 50 mais recentes, `total` 51, `mais` `true`; 50 → `mais` `false`
10. IF nenhuma conversa da pessoa tem o texto THEN the system SHALL responder 200 com `resultados` `[]`, `total` 0, `mais` `false` e `vazio` `true`
    - pessoa sem nenhuma conversa → o mesmo
11. The system SHALL tratar `%`, `_`, aspas e barra invertida do texto digitado como caracteres comuns
    - "100%" acha "desconto de 100% no mês" e não acha "100 reais"; "a_b" não acha "axb"
12. WHEN uma pesquisa é respondida, com resultado ou sem THEN the system SHALL não gravar nada: o número de linhas de `usage_events`, o `updated_at` de cada conversa e `GET /api/registros` da pessoa ficam iguais aos de antes, e o texto pesquisado não aparece em nenhuma tabela do banco
13. WHEN o colaborador ou o gestor abre o chat THEN the system SHALL mostrar, junto da lista de conversas, um campo de pesquisa com nome acessível "Pesquisar nas suas conversas"; no celular o campo fica no painel "Conversas"; o administrador não tem o chat no menu e não vê o campo; nenhum item de menu novo aparece para perfil nenhum
14. WHEN a pessoa digita 2 caracteres ou mais no campo e para de digitar THEN the system SHALL pesquisar sem ela apertar nada e mostrar os resultados no lugar da lista de conversas, cada um com o título, o trecho com o `achado` marcado, de quem é o trecho (a pergunta dela, o anexo ou a resposta), a data e hora da conversa escrita por `when`, e "em N turnos" quando `turnos_com_texto` passa de 1; e SHALL dizer quantas conversas foram encontradas, num texto que o leitor de tela anuncia
    - com menos de 2 caracteres no campo a lista de conversas continua à vista e nada é pedido ao `switch`
15. WHEN a pessoa limpa o campo, pelo botão de limpar ou apagando o texto THEN the system SHALL voltar a mostrar a lista de conversas como estava, sem pedir a lista de novo
16. WHEN a pessoa clica num resultado, ou aperta Enter com o foco nele THEN the system SHALL abrir aquela conversa no chat, com os turnos dela, manter o texto no campo e os resultados na lista, e marcar o resultado aberto como a conversa ativa; no celular o painel fecha, e ao reabrir os resultados seguem lá
17. IF a resposta traz `vazio` `true` THEN the system SHALL mostrar, no lugar dos resultados, um ícone, "Nada encontrado." e o próximo passo (tentar outra palavra ou limpar a pesquisa); IF `mais` é `true` THEN the system SHALL dizer, depois dos 50 resultados, que há mais conversas e que um texto mais específico reduz a lista
18. WHILE a pesquisa espera a resposta the system SHALL mostrar um `Skeleton` no formato das linhas de resultado; IF a chamada falha THEN the system SHALL mostrar o erro no bloco da lista, com o título da AD-043 e "Tentar de novo", que refaz a mesma pesquisa; a conversa aberta ao lado não muda em nenhum dos dois casos
19. IF a resposta de uma pesquisa chega depois de a pessoa ter mudado ou limpado o texto THEN the system SHALL ignorá-la: a lista mostra sempre o resultado do texto que está no campo
    - digitar "resc", depois "rescisão", com a primeira resposta chegando por último → a lista mostra os resultados de "rescisão"
20. WHILE um turno ou um anexo espera resposta the system SHALL deixar os resultados sem clique, como a lista de conversas já fica (`Chat.tsx:51`, `:73`)
21. WHEN a fatia é usada no browser, em 1440 px e em 390 px, no claro e no escuro THEN the system SHALL passar no Gate do `DESIGN.md` neste fluxo, só com teclado numa das passadas: a Ana, com três conversas, pesquisa "rescisao", lê dois resultados com o trecho marcado, abre o segundo, volta e abre o primeiro, pesquisa um texto que não existe e lê "Nada encontrado.", limpa o campo e vê as três conversas; a Helena pesquisa o mesmo texto e não vê as conversas da Ana; "Registros" da Ana mostra os mesmos eventos de antes da pesquisa

### S2: A conversa abre no turno encontrado (P2)

A Ana clica no resultado e a conversa abre já no turno em que o texto está, com um destaque breve.

**Acceptance Criteria**

22. WHEN a pessoa abre um resultado com `trecho.turno_id` preenchido THEN the system SHALL rolar a conversa até aquele turno ficar à vista, no lugar de rolar para o fim, e destacá-lo por um instante; com `prefers-reduced-motion`, o turno fica à vista sem rolagem animada e o destaque aparece e some sem transição
    - conversa de 12 turnos, texto no turno 2 → o turno 2 fica à vista e o 12 não; resultado com `onde` "titulo" → a conversa abre no fim, como pela lista
23. WHEN a pessoa abre um resultado da conversa que já está aberta THEN the system SHALL rolar até o turno do resultado, sem pedir a conversa de novo
24. WHEN um turno novo é gravado enquanto o campo tem uma pesquisa THEN the system SHALL refazer a pesquisa com o mesmo texto, para a lista de resultados contar o turno novo, e a conversa aberta SHALL seguir no fim, no turno novo
25. WHEN a pessoa abre uma conversa pela lista, sem pesquisa THEN the system SHALL abri-la no fim, como hoje
26. WHEN a fatia é usada no browser, em 1440 px e em 390 px, no claro e no escuro, e uma vez com movimento reduzido THEN the system SHALL passar no Gate neste fluxo: a Ana pesquisa um texto que está no segundo turno de uma conversa longa, abre o resultado e lê o turno sem rolar; envia uma pergunta nova com o mesmo texto e vê "em 2 turnos" no resultado

## Design

Nenhuma captura veio com o pedido. A pesquisa mora no chat e segue o `DESIGN.md` e o que o `Chat.tsx` já desenha; o Gate fecha cada fatia. Sem captura, o plano diz o que se vê e o que se faz; onde cada coisa fica é do build.

| Peça | Elemento focal (o que se lê em dois segundos) | Padrões compostos | Motion | Estados |
| --- | --- | --- | --- | --- |
| Campo de pesquisa (S1) | o campo, com a lupa e o texto de exemplo | `Input` com `prefix` de `SearchOutlined` e `allowClear`, como a busca do showcase (`showcase/src/pages/MediaLibrary.tsx:160-165`, `showcase/src/components/CommandPalette.tsx:46-50`); dentro do bloco `Lista` do chat (`web/src/pages/Chat.tsx:52-94`) | nenhum | foco visível; com 1 caractere nada muda |
| Resultados (S1) | o trecho com o termo marcado; é o que diz por que a conversa apareceu | a linha da lista de conversas (`Chat.tsx:67-85`: `Button` `type="text"`, título em `Typography.Text` `ellipsis`, data em texto secundário por `when`), com o trecho em duas linhas e o `achado` em `Typography.Text` `mark` | a entrada das linhas como a da lista (`Chat.tsx:64-66`, `AnimatePresence` e `motion.div` com opacidade); nada novo | carregando: `Skeleton` no formato das linhas (`Chat.tsx:59`); erro: `BlockError` (`web/src/pages/Uso.tsx:22`) no bloco; resultado aberto com `aria-current`, como a conversa ativa (`Chat.tsx:72`) |
| Nada encontrado (S1) | "Nada encontrado." | `Empty` com ícone no `image` e o próximo passo no `description` (`Chat.tsx:61`; `showcase/src/pages/MediaLibrary.tsx:249`) | nenhum | só este |
| Turno encontrado (S2) | o turno do trecho, à vista ao abrir | o bloco do turno em `Chat.tsx:303-307` (`Entra` e `TurnoView`); o destaque é um fundo de `token` que some | `motion` no fundo do turno (o antd não anima isso); `useReducedMotion` como em `web/src/components/motion.tsx:23`: sem rolagem animada e sem transição | sem `turno_id`: abre no fim |

O termo marcado usa a marca do `Typography.Text` `mark` no tema do app. O par de cor da marca (texto sobre o fundo da marca) é conferido no build no claro e no escuro: se o antd puser um amarelo que não seja o do tema, ou se o par ficar abaixo de 4,5:1, o par entra no frontmatter do `DESIGN.md` e em `tests/test_design_tokens.py`, pelo `ConfigProvider`, sem hex no componente. Amarelo como fundo com texto preto está dentro da identidade (`CLAUDE.md`, "Identidade própria"). Nenhum gráfico entra. As frases da tela ("Pesquisar nas suas conversas", "Nada encontrado.", o próximo passo, "em N turnos", o aviso de que há mais) passam pela `humanizer` no build, sem mudar "Nada encontrado.", que é do PRD (`:124`).

## Out of scope

| Excluded | Why |
| --- | --- |
| Tela própria de pesquisa e item "Pesquisa" no menu | resposta do autor em 08/12/2026: "No chat (Recomendado)"; o chat já abre a conversa encontrada |
| O gestor pesquisar as conversas da equipe | o pedido diz: "o gestor não pesquisa as conversas da equipe por aqui"; a leitura dele é a tela "Conversas da equipe", sem pesquisa |
| O administrador pesquisar | ele não tem chat nem conversas (`PRD:54`, `:131`) e não lê texto (`PRD:81`) |
| Pesquisar o texto de dentro do PDF | resposta do autor: "Pergunta, resposta, título e nome do anexo (Recomendado)"; o texto do PDF não aparece na conversa aberta |
| Palavras em qualquer ordem, operadores (aspas, "ou", sinal de menos) e correção de digitação | resposta do autor: "Frase inteira, sem caixa nem acento (Recomendado)" |
| Evento de pesquisa no registro | resposta do autor: "Não grava nada (Recomendado)"; o registro não se reabre (`PRD:62`) |
| Marcar o termo dentro do texto da conversa aberta | a resposta é desenhada como texto formatado (`web/src/components/Resposta.tsx`), e marcar dentro dela mexe nesse componente; o autor escolheu "Abre no turno encontrado (Recomendado)", sem a marca no texto |
| Filtro por data, por rota ou por setor, e ordenação escolhida pela pessoa | o PRD pede o texto e a conversa (`:43`, `:124`) |
| Índice de texto no banco (FTS5) e paginação além dos 50 | o cenário tem oito pessoas; ver A2 |
| RAG, busca por significado e qualquer chamada a modelo | `CLAUDE.md` ("Sem RAG") e o pedido: "a pesquisa é texto no banco" |
| Histórico de pesquisas e pesquisa guardada no endereço | o texto digitado não é guardado (critério 12, porta 1) |
| Teste automatizado de tela | o `web/` não tem executor de teste (item 44 do `STATE.md`); a tela se usa no browser pelo MCP `playwright` |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| P1. Onde a pesquisa fica | no chat, junto da lista de conversas; sem tela nem item de menu. "A pesquisa" da lista de telas do PRD (`:31`) é atendida por esse bloco | resposta do autor: "No chat (Recomendado)" | y |
| P2. O que o resultado mostra | título, trecho com o termo marcado, de quem é o trecho, data e hora | resposta do autor, escrita por ele: "titulo, trecho, data e hora" | y |
| P3. Onde procura | pergunta, resposta, título e nome do anexo; não o texto do PDF | resposta do autor: "Pergunta, resposta, título e nome do anexo (Recomendado)" | y |
| P4. Como compara | frase inteira, sem caixa nem acento, trecho parcial, espaços reduzidos, mínimo de 2 caracteres | resposta do autor: "Frase inteira, sem caixa nem acento (Recomendado)" | y |
| P5. Quem pesquisa | colaborador e gestor, só as próprias; administrador com o 403 e o `access_denied` da guarda do chat | resposta do autor: "Administrador recusado, como no chat (Recomendado)" | y |
| P6. Registro | a pesquisa não grava nada | resposta do autor: "Não grava nada (Recomendado)" | y |
| P7. Ordem e quantidade | uma linha por conversa, mais recente primeiro, trecho da ocorrência mais recente, quantos turnos têm o texto, até 50 com aviso | resposta do autor: "Conversa mais recente primeiro (Recomendado)" | y |
| P8. Ao abrir | a conversa abre no turno encontrado, com destaque breve, e a pesquisa continua no campo | resposta do autor: "Abre no turno encontrado (Recomendado)" | y |
| A1. Qual data e hora | a da conversa (`atualizada_em`), a mesma da lista e a que ordena os resultados, e não a do turno encontrado | uma data só por linha, coerente com a ordem; a do turno aparece ao abrir | n |
| A2. Como a comparação é feita | em Python, sobre todos os turnos da pessoa lidos a cada pesquisa, sem índice | o SQLite não ignora acento sozinho, e a função pura é o que o teste alcança; no cenário de oito pessoas a leitura é pequena. Com muito texto por pessoa, pede índice, e isso seria outra porta | n |
| A3. Dentro do turno, de onde sai o trecho | pergunta, depois nome do anexo, depois resposta | o que a pessoa escreveu é o que ela reconhece mais rápido | n |
| A4. Tamanho do trecho e limites | 40 caracteres antes e 80 depois; texto de 2 a 100 caracteres | cabe em duas linhas da lista de 300 px; 100 é folga para uma frase | n |
| A5. Pausa na digitação | cerca de 300 ms antes de pesquisar; Enter pesquisa na hora | evita uma chamada por tecla; o valor é do build | n |
| A6. Frases de recusa | "Digite ao menos 2 caracteres." e "A pesquisa tem até 100 caracteres." | a tela não pede com menos de 2, então a primeira só aparece para quem chama a rota direto | n |
| A7. Larguras | 1440 px e 390 px, claro e escuro | o Gate do `DESIGN.md` | y |
| A8. Pesquisa e conversa nova | "Nova conversa" com pesquisa no campo mantém a pesquisa; a conversa nova entra nos resultados quando o turno dela tiver o texto (critério 24) | não há motivo para apagar o que a pessoa digitou | n |

**Open questions:** none - all resolved or logged above.

P1 a P8 foram perguntadas ao autor em 08/12/2026, em duas rodadas de quatro, cada uma com a recomendação e o motivo. As oito respostas estão na coluna Rationale, nas palavras dele. Essas respostas não são a aprovação do plano: a linha `**Approved**:` segue em branco. A1 a A6 e A8 são escolhas do assistente, sem resposta do autor; se alguma estiver errada, muda antes da aprovação.

## Prazo e corte

Hoje é 08/12; a tag é 12/12. O plano do cadastro previa a pesquisa para 09 à tarde e 10 de manhã, um dia. Ela não mexe no banco, na sessão nem em outra tela, e tem uma rota e um bloco: a estimativa é a S1 no dia 09 de manhã, a S2 no começo da tarde, a revisão e o passe de correção no fim do dia. Sobram os dias 10 e 11 e a manhã do dia 12 para "Como funciona", a tela de modelos, a vitrine, o "Uso de preparação" com a decisão do banco da demo, e a conferência final.

Se apertar: sai a S2. Sem ela a conversa encontrada abre no fim, como pela lista, e o PRD segue atendido (`:43`, `:124`). Se a S1 não fechar até o fim do dia 09, a recomendação é levar a decisão ao autor: pela regra de corte a pesquisa sai inteira para Out (`PRD:75`).

## Differences from the source

None - nenhuma captura veio com o pedido; a fonte que vale é o PRD, e o plano não se afasta dele.

## Sources

- `.prd/chat-corporativo-com-switch.md:31`, `:43`, `:73`, `:74`, `:75`, `:124` - binding - a pesquisa entre as telas, o que ela faz, a fila, o corte e a frase "nada encontrado"; `:54`, `:62`, `:81`, `:131` - binding - o administrador sem chat e o que o registro guarda
- `.specs/features/pesquisa/request.md` - binding - o pedido, as quatro decisões a perguntar e as restrições
- AD-031 (sessão), AD-034 (conversas, turnos e o 403 do administrador com `access_denied`), AD-037 (só conversa com turno), AD-041 (o turno desenhado num módulo só), AD-042 (o formato de `GET /api/conversas`), AD-043 (título do erro), AD-047 (a fila) - binding
- Rodado nesta sessão: a leitura de `switch/store.py`, `switch/api.py`, `switch/conversa.py`, `web/src/pages/Chat.tsx` e `web/src/routes.tsx` nas linhas citadas; os `grep` das props nos tipos instalados; `python -m pytest` (527 passando em `d3cc19b`, com `data/switch.db` na mesma data e tamanho depois); `validate_plan.py pesquisa` (0 erros, 0 avisos). Não rodado: o browser, o Compose e qualquer pergunta a modelo. `data/switch.db` não foi aberto
- Componentes e props, conferidos nesta sessão nos tipos instalados (`web/node_modules`, `antd` 6.7.0, `@ant-design/icons` 6.3.4), ou no uso que o `web/` já faz e que o `tsc -b` aceita:
  - `Input` `prefix`: `@rc-component/input/es/interface.d.ts:5`; `allowClear`: `:30`; `onClear`: `:46`; `maxLength`: `:62`; `onPressEnter`: `:78`; `value`, `onChange`, `placeholder` e `aria-label` vêm de `InputHTMLAttributes` (`:74`); `Input` já em uso em `web/src/pages/Chat.tsx:14`
  - `Typography.Text` `mark`: `antd/es/typography/Base/index.d.ts:93`; `ellipsis`: `:90`; `type`: `:88`; `strong`: `:96`; `TextProps extends BlockProps` em `antd/es/typography/Text.d.ts:3`; `ellipsis`, `strong` e `type` em uso em `web/src/pages/Chat.tsx:78-83`
  - `Button` `block`: `antd/es/button/Button.d.ts:40`; `variant`: `:23`; `color`: `:22`; `disabled`: `:30`; em uso em `web/src/pages/Chat.tsx:67-76`
  - `Empty` `image` e `description`: `antd/es/empty/index.d.ts:28-29`; em uso em `web/src/pages/Chat.tsx:61`
  - `Skeleton` `active`: `antd/es/skeleton/Skeleton.d.ts:33`; `title`: `:40`; `paragraph`: `:41`; em uso em `web/src/pages/Chat.tsx:59`
  - `Flex`, `Drawer`, `Card` e `Tag`: já usados em `web/src/pages/Chat.tsx:14`, sem prop nova; o erro de bloco é o `BlockError` de `web/src/pages/Uso.tsx:22`
  - Ícone em `@ant-design/icons/es/icons/SearchOutlined.d.ts`
  - `motion/react`: `motion`, `AnimatePresence` em uso em `web/src/pages/Chat.tsx:15`; `useReducedMotion` em uso em `web/src/components/motion.tsx:1`, `:23`
- `showcase/src/pages/MediaLibrary.tsx:160-165`, `:249`, `showcase/src/components/CommandPalette.tsx:46-50`, `showcase/src/pages/media-parts/search.ts:34-36` - referência local, `antd` `^6.7.0`, a mesma versão do front - o campo de busca com lupa e limpar, o vazio de busca e a normalização sem acento; copia-se o padrão, não o código nem os dados. No produto a normalização mora no `switch`, não no front
- Conferidos no build da S1, a mais do que o plano listava:
  - `Input` `allowClear` como objeto com `label`: `@rc-component/util/es/hooks/useAllowClear.d.ts:2-8` (`AllowClearConfig.label`, "Accessible name for the clear button"), repassado por `antd/es/_util/hooks/useAllowClear.js` (`label: allowClear.label ?? ... ?? defaultLabel`) a `@rc-component/input/es/BaseInput.js:68`
  - `Typography.Paragraph` `ellipsis={{ rows: 2 }}`: `antd/es/typography/Paragraph.d.ts:3` (`BlockProps`), `antd/es/typography/Base/index.d.ts:64-65` (`EllipsisConfig.rows`) e `:90`
  - `Button` `ref` (`React.RefAttributes<HTMLElement>`), já em uso no `web/`; a troca de árvore por `variant` em `antd/es/button/Button.js:301`
  - A cor da marca: `antd/es/typography/style/mixins.js:90-94` (`gold[2]` fixo, sem token); a regra em `web/src/index.css` usa `--ant-color-primary` e `--ant-color-text-light-solid`, que é o `onAccent` em `web/src/theme/antd-theme.ts:121`
- Conferidos no build da S2:
  - `useAnimate` de `motion/react` (13.4.4, que reexporta o `framer-motion` 13.5.1): `web/node_modules/framer-motion/dist/index.d.ts:1311` (`[AnimationScope<T>, animate]`, com `animate(element, keyframes, options)`); uso e limpeza ao desmontar pela página do MCP `motion` `motion://docs/react/react-use-animate`; `times` em `web/node_modules/motion-dom/dist/index.d.ts:2221`
  - `useReducedMotion` como em `web/src/components/motion.tsx:23` e no `Entra` de antes (`web/src/components/Turno.tsx`)
  - `theme.useToken()` com `colorPrimaryBg` (`web/src/theme/antd-theme.ts:97`, `accentBg` em `:30`) e `borderRadiusLG`, já em uso no `web/`
  - `Element.scrollTo({ top, behavior })` e `querySelector`, do DOM; nenhuma prop nova do antd
- Sem confirmação no plano, a conferir no build nos tipos instalados antes de usar: a cor da marca do `Typography.Text` `mark` no tema do app e o token que a muda no `ConfigProvider`; qualquer prop de `Input` além das listadas; e a API do `motion` usada para o destaque do turno, pelo MCP `motion`
