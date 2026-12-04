# Review: leitura-gestor

Revisor: subagente novo, que não escreveu o código. Base `5dd95c3`, HEAD `82d208a` (S1 `da9f5c7`, S2 `82d208a`), mais o `plan.md` não commitado (só a linha `**Review:**`). Data: 2026-12-04.

## Veredito

**Pronto, com um achado médio e três pequenos para o passe de correção.** S1 e S2 foram construídas, testadas, commitadas e enviadas como o pedido e o plano pedem. A regra de quem lê o quê mora no `switch`, e os 24 testes de `tests/test_equipe.py` derrubaram 29 das 30 mutações de regra que tentei; a que sobrou é equivalente. Na tela, Helena, Lúcia, Ana, Bruno e o administrador veem o que os critérios 12 a 26 pedem, em 1440 e 390 px, claro e escuro. Nenhum critério de 1 a 26 falhou.

O que sobra é do Gate do `DESIGN.md`: com `prefers-reduced-motion` ligado, o turno continua subindo 8 px ao abrir (achado 1). O defeito vem do núcleo, mas o `Entra` agora está no diff desta feature e a linha `**Build:**` afirma que o movimento respeita a preferência.

## Como foi conferido

- **Rodado:** `python -m pytest` na raiz: 252 passed, 2 avisos. `tests/test_equipe.py` e `tests/test_conversas.py` juntos: 48 passed. `npx tsc -p tsconfig.json --noEmit --incremental false` em `web/`: saída 0 (sem `-b`, para não reescrever o `tsconfig.tsbuildinfo`). `npx vite build --outDir <scratchpad>/rev/dist`: passou, e os arquivos saíram com os mesmos nomes do `web/dist` em uso (`index-alWzQLQS.js`, `index-BN7jtZ-r.css`), então o app em 8020 serve o HEAD.
- **Mutações:** numa cópia do HEAD por `git archive`, no scratchpad, fora do repositório. 30 mudanças de regra contra `tests/test_equipe.py`. Detalhe em "Regras e testes".
- **Browser:** scripts Playwright próprios (pacote do cache do `npx`, Chromium 1228 já instalado), no `switch` real em `http://127.0.0.1:8020` com o gateway falso. Não usei o MCP `playwright`. Entrada sempre pela tela de login. Clicar, digitar, Tab, Enter, Esc, hover e navegação pelo menu.
- **Banco:** o descartável do ambiente (`scratchpad/env/review.db`), que chegou sem conversas. Criei nele dados sintéticos pela API e pelo chat: teto do Financeiro em 1.000.000, limite da Ana em 200.000, seis conversas da Ana (uma com as três rotas, com um CPF sintético), uma do Bruno, uma da Helena, uma da Carla, e recusas feitas de propósito (Igor, Helena, Ana e administrador nas rotas novas). `data/switch.db` não foi tocado. Para contar `access_denied` li esse banco em modo só leitura.
- **Estados que os dados não têm, por stub no browser (`page.route`):** `GET /api/equipe` atrasado 2,5 s e em 500; `GET /api/equipe/conversas/{id}` atrasado e em 500; `GET /api/conversas` atrasado 2 s e em 500. "Bruno sem conversa" e o vazio da Lúcia são dado real.
- **Capturas:** a pasta `captures/` não existe e o `request.md` diz que nenhuma captura veio. Não houve captura para comparar. As telas foram julgadas contra os critérios, o `## Design` do plano e o Gate do `DESIGN.md`. As 51 imagens da revisão estão em `C:\Users\YANGOL~1\AppData\Local\Temp\claude\s\841665468250\scratchpad\rev\shots\`, fora do repositório.
- **Só lido:** o diff inteiro de `5dd95c3..82d208a`, o PRD nas linhas da leitura (`:48`, `:81-82`, `:96`, `:132`, `:150-151`, `:167`), o Gate do `DESIGN.md`, AD-040 a AD-042 e os itens 15 e 16 do `STATE.md`.
- **Não verificado:** nenhuma pergunta passou por modelo de verdade; o Compose não sobe aqui. A segunda metade do critério 25 (frase já mostrada continuando durante uma recarga da lista) não tem caminho na tela para acontecer, como o builder declarou; a regra foi só lida em `web/src/pages/Chat.tsx:121-130`. Toque de verdade em tela de 390 px não foi testado, só a janela nesse tamanho.

## Achados

### 1. Com `prefers-reduced-motion`, o turno ainda sobe 8 px ao abrir (médio)

O Gate pede "Movimento. Só com `motion`, só onde o antd não anima, e respeitando `prefers-reduced-motion`". A linha `**Build:**` diz que "o único movimento é o `Entra` que já existia, sob o `MotionConfig reducedMotion="user"`".

Evidência, rodada: contexto do Playwright com `reducedMotion: "reduce"` (`matchMedia("(prefers-reduced-motion: reduce)").matches` deu `true`), Helena em `#/equipe`, clique na conversa da Ana. Logo depois de o turno aparecer, o ancestral do "Rota forte" estava em `matrix(1, 0, 0, 1, 0, 6.02)` com opacidade 0,25. Amostrando a cada quadro, vi deslocamentos de até 8 px, iguais com a preferência ligada e desligada.

Causa, lida: `Entra` anima a string `transform: "translateY(8px)"` (`web/src/components/Turno.tsx:70`). O `reducedMotion="user"` do Motion só desliga as chaves de `positionalKeys` (`x`, `y`, `translateY`, `scale`... em `web/node_modules/motion-dom/dist/es/render/utils/keys-position.mjs`); a chave `transform` não está lá, então a animação roda inteira.

O defeito nasceu no núcleo (`5d93b1f`), e `pageVariants` e `Reveal` em `web/src/components/motion.tsx:7-29` têm a mesma forma. Mas o `Entra` foi movido para `Turno.tsx` neste diff e a tela nova depende dele para passar o Gate. Saídas: (a) no passe de correção, trocar no `Entra` a string por `y` (ou ler `useReducedMotion`) e conferir no browser com a preferência ligada; `pageVariants` e `Reveal` ficam anotados no `STATE.md` para uma tarefa à parte, porque estão fora desta feature; (b) corrigir os três de uma vez. Recomendo (a), pela regra da mudança cirúrgica. Em qualquer das duas, a frase da linha `**Build:**` precisa dizer o que foi medido.

### 2. O erro da lista fica espremido no cartão de 300 px e no de 390 px (pequeno, já declarado)

Com `GET /api/equipe` em 500, o `BlockError` mede 290 x 220 px em 1440 e o título "Não foi possível carregar. Tentar de novo" quebra em cinco linhas, ao lado do botão "Tentar de novo" (`shots/c20-lista-erro-1440-light.png`). Em 390 px o mesmo acontece com o erro da conversa (`shots/c20-conversa-erro-390-light.png`). O critério 20 está cumprido: o erro fica no bloco dele, o outro continua de pé e "Tentar de novo" volta. O builder declarou isso como limite (2) e não mexeu no `BlockError`, que é de `Uso.tsx`. Fica para o autor decidir se o passe de correção empilha o botão embaixo do texto nos blocos estreitos ou se isso entra com o fechamento do Gate da página.

### 3. A dica da rota só aparece no hover (pequeno, herdado, parte inferida)

O critério 15 está cumprido no hover: li as duas frases no tooltip, em claro e escuro. Mas a dica mora num `Tooltip` sobre um `Tag` que não recebe foco (`web/src/components/Turno.tsx:38-42`), então pelo teclado ela não se lê, e o Gate pede "a tela inteira se usa pelo teclado". É o mesmo desenho do chat desde o núcleo. Rodado: o Tab chega às conversas da lista e não para na etiqueta da rota. Inferido: o comportamento com toque de verdade. Não peço mudança nesta feature; registro para o fechamento do Gate.

### 4. As regras da tela não têm teste automatizado (pequeno)

Os critérios 12 a 21, 24 e 25 só se provam no browser: o menu por perfil (`web/src/routes.tsx`), as duas dicas do critério 15, as frases da A5, o vazio pelo campo `vazio`, o `Drawer`. Não há suíte de front neste repositório, e o plano aceita o uso no browser (critérios 22 e 26). O que protege o dado está coberto: o colaborador e o administrador recebem 403 no `switch` com ou sem o item no menu. Conferi cada um desses critérios abaixo. Sem pedido de mudança.

### Observações (sem pedido de mudança)

- **Título repetido.** Em 1440 px, sem conversa aberta, "Conversas da equipe" aparece no título dos dois cartões (`shots/c16-chegada-1440-light.png`). Limite (3) do builder.
- **A lista não se atualiza sozinha.** `GET /api/equipe` roda uma vez, ao abrir a tela. Um turno novo da Ana só aparece para a Helena quando ela sai e volta. Nenhum critério pede outra coisa.
- **Filtro redundante.** Em `Store.team`, tirar `u.sector_id = ?` da consulta das conversas não derruba teste nenhum, porque `present_team` já descarta conversa de quem não está em `people`. É mutante equivalente, não falha de teste.
- **`.playwright-mcp/`** já existia na raiz do repositório, com arquivos de 03/12/2026, e está no `.gitignore`. Esta revisão não escreveu nela.

## Pedido, frase por frase

Os pedidos de plano e de revisão do plano estão fechados no `plan.md` (Levantamento com a lista do que a revisão mudou, 26 critérios, duas portas, A1 a A5 e P1 a P5 com "y", `**Approved**`). Daqui em diante, o pedido de build da S1, que é o que tem código.

| Frase do pedido | O que achei |
| --- | --- |
| Só a S1; a S2 e o revisor ficam para depois | `da9f5c7` tem só a S1. A S2 veio noutro commit (`82d208a`), prevista nos próximos passos do pedido. O pedido da S2 não está no `request.md`; conferi a S2 contra os critérios 23 a 26 do plano. |
| 1. As duas rotas nos nomes e campos da porta 1, com `vazio`; a tela em `#/equipe`; o banco não muda | Rodado no app: `GET /api/equipe` devolve `pessoas[]` (`email`, `nome`, `conversas[]` com `id`, `titulo`, `atualizada_em`) e `vazio`; a conversa devolve `id`, `titulo`, `atualizada_em`, `pessoa`, `turnos`, `cotacao`. Nenhuma migração no diff de `switch/store.py`. |
| 2. Regra no `switch`, com teste, em arquivo novo | `switch/equipe.py`, `Store.team`, `Store.team_author`, `_manager` e `_deny`; `tests/test_equipe.py` é novo. |
| Ordem: sessão (401), perfil (403), id (404 só gestor), equipe (403) | Rodado no app: sem sessão 401 nas duas; Ana e administrador 403 com o id 9999; Helena 404 no 9999; Igor 403 na conversa da Ana. A mutação "404 antes do perfil" cai. |
| Cada 403 grava `access_denied` sem texto; 401 e 404 não gravam | Testes dos critérios 5 a 9; as mutações "sem evento" e "evento sem setor" caem. No app, a recusa do Igor virou "entrada recusada" nos Registros dele, sem texto. |
| Critérios 1 a 11 com teste que cai, com os exemplos do plano e o caso forte da A1 | Ver "Regras e testes". O caso da A1 grava `conversations.sector_id` direto no banco em três testes. |
| A leitura não grava nada (11) | Teste do critério 11 e, no app, `GET /api/uso` e `GET /api/registros` da Helena iguais byte a byte antes e depois de toda a leitura pela tela. |
| As frases dos critérios não são reescritas | As cinco frases de recusa, as seis da tela e a do aviso estão como no plano (`switch/equipe.py:5-8`, `Equipe.tsx:9-14`, `Turno.tsx:20-23`). |
| Nenhum teste existente muda; `test_conversas.py:507-530` passa como está | `git diff 5dd95c3 HEAD --stat -- tests/` mostra só `tests/test_equipe.py`. A suíte passa. |
| 3. `Equipe.tsx`, rota (gestor, depois de "Chat", `TeamOutlined`), `Shell`, tipos em `api.ts` | Conferido no diff e na tela: o menu da Helena é "Chat, Conversas da equipe, Limites, Uso". |
| `TurnoView` e `ConversaSkeleton` saem para um módulo compartilhado; o chat desenha o mesmo | `web/src/components/Turno.tsx`; o código saiu do `Chat.tsx` sem mudança além de `leitura`. No chat da Ana as dicas continuam "seu limite" e uma pergunta enviada virou turno. |
| Dica fala de quem perguntou (15); chega sem conversa aberta (16); vazio pelo campo (17); Skeleton e erro por bloco; Drawer em 390 px | Tudo usado na tela; ver a tabela dos critérios. |
| Sem campo de pergunta, anexo e "Nova conversa" | Nenhum `textbox` nem botão desses em `#/equipe`, com e sem conversa aberta, nos dois tamanhos. |
| Componente do antd, ícone de `@ant-design/icons`, cor do token, animação só com `motion` | Lido: sem hex, `rgb()` nem `framer-motion` nas linhas novas. As props batem com os tipos (o `tsc` passa; `Drawer size` aceita número em `drawer/Drawer.d.ts:17`). Movimento: achado 1. |
| 4. Uso no browser | Refeito por mim nos mesmos pontos; ver abaixo. |
| 5. `pytest`, `tsc -b` e build passando; linha `**Build:**`; a porta vira AD; item na "Próxima sessão" | Rodado. `**Build:**` está escrita, com rodado, lido, sem verificar e limites. AD-041 e AD-042 e os itens 15 e 16 estão no `STATE.md`. |
| Commit em pt-BR, com fatia e critérios, autor `contato.yang@gmail.com`, sem nomes da origem; push | Os dois commits têm esse autor e o texto pedido. A busca dos termos da origem no diff e nas mensagens não achou nada. `origin/main` está em `82d208a`. |
| `switch/router.py` e `switch/limits.py` fora do diff; rotas de escrita como estão | Fora do diff. No app, a Helena recebe 403 "Esta conversa não é sua." em `GET /api/conversas/1` e em `POST .../turnos`. |

## Regras e testes

Cada linha diz o teste e a mutação que o derruba. Rodado numa cópia do HEAD.

| Critério | Teste | Cai se a regra estiver errada? |
| --- | --- | --- |
| 1 pessoas do setor, só colaborador | `test_manager_sees_each_collaborator_of_the_sector_by_name` | Sim: sem `role` entra "Helena Prado"; sem o setor, cinco testes caem. |
| 1 empate por e-mail | `test_a_name_tie_is_broken_by_email` | Sim: e-mail decrescente e ordem só por e-mail caem. |
| 1 só conversa com turno, do setor, de colaborador | `test_only_collaborators_conversations_with_a_turn_recorded_in_the_sector_appear` | Sim: sem o `EXISTS` a conversa sem turno aparece. |
| 1 caso forte da A1 | `test_a_conversation_recorded_in_another_sector_appears_for_nobody` | Sim: sem `c.sector_id` na lista, cai (e o do `vazio` também). |
| 1 ordem das conversas | `test_conversations_come_by_updated_at_then_id_descending` | Sim: só por id cai; id crescente no empate cai. |
| 2 | `test_a_collaborator_without_conversation_comes_with_an_empty_list` | Sim: afirma o dicionário inteiro do Bruno. |
| 3 | `test_a_sector_without_collaborators_is_empty`, `test_vazio_follows_whether_anyone_has_a_conversation`, `test_vazio_ignores_a_conversation_recorded_in_another_sector` | Sim: `all`, "pessoas vazia" e "sempre falso" caem. |
| 4 | `test_manager_reads_a_collaborators_conversation_turn_by_turn`, `..._without_turn_opens_by_id_with_no_turns`, `test_without_rate_the_turn_is_only_in_dollars` | Sim: `pessoa` trocada por quem pediu cai; os turnos são comparados com os da dona; o texto do anexo é procurado na resposta. |
| 5 | `test_a_manager_of_another_sector_is_refused_and_logged`, `..._their_own_or_another_managers...`, `..._recorded_in_another_sector_is_refused_to_both_managers` | Sim: sem `role`, sem `u.sector_id` e sem `c.sector_id` na leitura caem; 404 no lugar do 403 cai; evento ausente ou sem setor cai. |
| 6 | `test_a_missing_id_is_404_for_the_manager_without_event` | Sim: sem o 404 cai. |
| 7 e 8 | `test_collaborator_and_admin_are_refused_on_both_routes_whether_the_id_exists_or_not` | Sim: deixar o colaborador ou o administrador passar cai; frase trocada cai; 404 antes do perfil cai; 403 sem evento cai. |
| 9 | `test_both_routes_need_a_session_and_record_nothing` | Sim: afirma 401, a frase e os eventos iguais. |
| 10 | `test_the_chat_routes_still_refuse_the_manager_on_a_team_conversation` | Sim: afirma o 403, a frase, o gateway sem chamada e os turnos iguais. |
| 11 | `test_reading_writes_nothing` | Sim: um evento gravado na leitura cai. |
| 23 | os três testes do fim do arquivo | Sim: frase sempre, nunca, para o gestor e com outro texto caem. |

Sobrou viva uma mutação, a do filtro redundante descrito nas observações.

## Tela, critério por critério

Sem captura para comparar. Rodado no app em 8020.

| Critério | Resultado |
| --- | --- |
| 12 | Helena: "Chat, Conversas da equipe, Limites, Uso". Ana: "Chat, Uso". Administrador: "Indicadores, Limites, Uso". |
| 13 | Ana e administrador em `#/equipe`: "Esta tela não é do seu perfil", nenhum pedido a `/api/equipe`, a contagem de `access_denied` no banco igual antes e depois, e a saída leva a "Chat" e a "Indicadores". |
| 14 | Conversa da Ana aberta por Tab e Enter e por clique; a do Bruno por clique. Cabeçalho com o nome e o título; os três turnos com pergunta, rota e motivo, resposta, modelo, "300 + 200 = 500 tokens", dólar e real. Conversa marcada na lista (`aria-current`), e a marca muda ao trocar. Clicar na Ana com a resposta atrasada e logo no Bruno deixa a do Bruno na tela. |
| 15 | Tooltip da rota forte: "Modelo forte, gasta o limite do mês de quem perguntou."; da simples: "Modelo barato, não gasta o limite de quem perguntou.". Nenhum "seu limite" na leitura. No chat da Ana: "Modelo forte, gasta o seu limite do mês.". |
| 16 | Chega com "Escolha uma conversa para ler." e o ícone, sem conversa marcada e sem pedir conversa nenhuma. Em 390 px, o botão "Ver as conversas" abre a lista. |
| 17 | Lúcia, em 1440 e 390, claro e escuro: ícone, "Nenhuma conversa na equipe." e a frase do próximo passo, sem lista nem botão de lista. |
| 18 | Dado real: com a Ana com conversas e o Bruno sem, "Nenhuma conversa ainda." sob o nome do Bruno. |
| 19 | Lista atrasada: `Skeleton` no cartão da lista (no `Drawer` em 390). Conversa atrasada: `Skeleton` no cabeçalho e no corpo, com a lista de pé. |
| 20 | Conversa em 500: um erro no bloco dela, a lista de pé, os turnos da conversa anterior fora da tela, "Tentar de novo" abre a conversa. Lista em 500: um erro, "Escolha uma conversa para ler." de pé em 1440, "Tentar de novo" traz a lista. Em 390 o erro da lista aparece no cartão principal (limite 4 do builder). Forma do erro: achado 2. |
| 21 | Em 390 px a lista abre no `Drawer`, Esc fecha, escolher uma conversa fecha, e a conversa fica marcada ao reabrir. Sem rolagem lateral em nenhum estado. |
| 22 | Refeito por mim em 1440 e 390, claro e escuro, com os pontos que o critério lista. |
| 24 | Ana em 1440 e 390, claro e escuro: a frase uma vez, inteira dentro da janela e por cima no ponto dela, com a conversa vazia, depois de enviar uma pergunta e com três turnos, sem rolar a página. Sem botão de fechar (lido no código e visto nas imagens). Contraste medido: 6,92:1 no claro e 7,18:1 no escuro. |
| 25 | Lista atrasada: frase ausente e depois presente. Lista em 500: erro com "Tentar de novo", campo de pergunta de pé, sem a frase; depois de "Tentar de novo", a frase. A segunda metade ficou sem verificar, como dito acima. |
| 26 | Ana enviou uma pergunta pelo teclado nas quatro combinações: a rota apareceu antes e o turno chegou. Helena e Lúcia no chat sem a frase, em 1440 e 390. Trocar de Ana para Helena pelo elenco tira a frase. |

**Gate do `DESIGN.md`:** Tema, Fonte, Cor, Carregando, Vazio, Erro, Sem permissão, Modos, Contraste, Texto, Ícones e No browser passam. Interação: foco visível nas conversas da lista (contorno de 3 px, preto no claro e amarelo no escuro); a dica da rota fica fora do teclado (achado 3). Movimento: não passa com `prefers-reduced-motion` (achado 1).

## Para o passe de correção

1. Achado 1: decidir entre (a) e (b) e corrigir; depois medir de novo com a preferência ligada e acertar a frase da linha `**Build:**`.
2. Achado 2: decisão do autor, corrigir agora ou anotar para o fechamento do Gate.
3. Achados 3 e 4: só registro.
