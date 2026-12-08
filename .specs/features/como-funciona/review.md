# Review - como-funciona

Revisor: subagente novo (Opus 5.5), em 08/12/2026. Não escreveu o código. Revisado: os commits depois de `1e81049` (`c26b989` S1, `46c29a3`); a árvore estava limpa, sem nada fora de commit. A spec é o `request.md` e o `plan.md` aprovado. Nenhum código, teste ou dado do repositório foi alterado nesta revisão; o único arquivo escrito no repositório é este (as capturas ficaram em `.playwright-mcp/`, que o `.gitignore` ignora).

## Veredito

**Aprovado. Nenhum bloqueador.**

Os 17 critérios estão construídos e se comportam como o plano diz. A rota é só leitura, igual para os três perfis, e não grava nada. A página desenha o que o `switch` manda, sem frase de regra própria. `switch/router.py`, `switch/limits.py`, `switch/usage.py` e o esquema de `usage_events` ficaram fora do diff. No browser, o fluxo do critério 17 funcionou em 1440 px e 390 px, no claro e no escuro, com movimento reduzido e só pelo teclado. Ficam três observações. A O1 é a única que eu corrigiria: a frase que a tela mostra sobre onde a rota é respondida e se ela gasta o limite não tem teste, só o campo que a tela não mostra.

## Como foi conferido

Rodado:

- `python -m pytest` na raiz: 609 passam. `data/switch.db` com a mesma data e o mesmo tamanho antes e depois (só `stat`, o arquivo não foi aberto).
- `npx tsc -b` em `web/`: sem erro. `npm run build`: passa, só com o aviso de pedaço acima de 500 kB, que já existia.
- `validate_plan.py como-funciona`: 0 erros, 0 avisos.
- Oito mutações numa cópia de `switch/`, `tests/` e `litellm/` em `C:\Users\Yang Oliveira\AppData\Local\Temp\claude\s\045749683676\scratchpad\mut`, rodando `tests/test_jornada.py` (tabela na O1). Script: `C:\Users\Yang Oliveira\AppData\Local\Temp\claude\s\045749683676\scratchpad\mut.py`.
- Browser pelo MCP `playwright`: o `switch` real (`create_app`) na porta 8094, servindo `web/dist`, com `SWITCH_DEMO=1`, `SWITCH_DEMO_PASSWORD` sintética, banco descartável em `C:\Users\Yang Oliveira\AppData\Local\Temp\claude\s\045749683676\scratchpad\review.db` e um gateway falso que devolve texto fixo e 12 + 30 tokens (`C:\Users\Yang Oliveira\AppData\Local\Temp\claude\s\045749683676\scratchpad\serve.py`). Nenhum modelo foi chamado. A Ana fez um turno simples sintético ("Qual o horário do almoço?") antes de abrir a página. O servidor foi parado no fim.
- Estados que o banco não tem: o carregando veio de `page.route` atrasando `GET /api/como-funciona` em 3 s; o erro, de `page.route` respondendo 500 `{"detail": "Falha simulada."}` no primeiro pedido e deixando passar o segundo.
- Depois do fluxo com os três perfis, `usage_events` do banco descartável tinha uma linha só: o turno da Ana. Nenhum `access_denied` para o administrador.

Só lido, sem rodar: o leitor de tela de verdade (conferi a árvore de acessibilidade, não um NVDA ou VoiceOver).

Porta 8000, `data/switch.db` e o Compose não foram tocados.

## Capturas

Não há capturas. A pasta `.specs/features/como-funciona/captures/` não existe, e o `request.md` e o `plan.md` (seção Design e "Differences from the source") dizem que nenhuma captura veio com o pedido. A tela foi conferida contra a seção Design do plano e o Gate do `DESIGN.md`, nas larguras que o plano fixa (1440 e 390 px).

## O pedido, frase a frase

- "uma página aberta a todos os perfis, com o diagrama da jornada de uma mensagem e a frase de segurança": feito. Ana, Helena e o administrador abrem `#/como-funciona` e leem o mesmo texto (`innerText` do `main` idêntico nos três).
- O que o diagrama conta: seis passos na ordem do código, cada um com arquivo:linha na tabela Levantamento do plano. Conferi as frases contra o código: a ordem de `decide` (`switch/router.py:35-41`), a conversa anterior (`switch/conversa.py:19-27`), a linha `rota` antes do modelo (`switch/conversa.py:111`), o bloqueio só na forte com 429 e evento antes do gateway (`switch/api.py:312-323`), o aviso a 80% e o bloqueio a 100% (`switch/conversa.py:91`, `switch/limits.py:107`), a falha do modelo sem gravar (`switch/conversa.py:112-132`), o evento sem texto. Batem.
- Como o diagrama é desenhado: `Timeline` do antd e três `Card`, sem SVG nem gráfico, como P5.
- Animação: só o `Reveal` que já existia, como P6.
- De onde vem a frase: `frase_seguranca` de `GET /api/como-funciona`, que devolve `SAFETY`; a página não copia o texto. Igual para todos, sem dado da pessoa (P4).
- Menu: "Como funciona" é o último item nos três perfis (`web/src/routes.tsx` no diff).
- Nomes de modelos e fornecedores: não aparecem (P8); o teste do critério 4 procura os apelidos, as partes dos modelos do `litellm/config.yaml` e os fornecedores.
- Restrições: nenhuma dependência nova (`web/package.json` fora do diff); nenhum termo da origem no diff.

## Critérios

| # | Resultado | Evidência |
| --- | --- | --- |
| 1 | ok | `test_three_profiles_get_the_same_body_in_the_surface_shape` compara o corpo byte a byte; `test_body_carries_nothing_about_who_asked` |
| 2 | ok | `test_without_session_is_401_and_nothing_is_recorded`, `test_reading_records_nothing_for_any_profile`; no browser, nenhum evento novo depois dos três perfis |
| 3 | ok, com a O2 | `test_motivos_are_exactly_what_decide_returns_for_each_route` |
| 4 | ok na letra, com a O1 | `test_where_each_route_is_answered_without_model_or_vendor_names` |
| 5 | ok na letra, com a O1 | `test_only_the_strong_route_spends_the_limit`, `test_at_the_limit_only_the_strong_route_is_blocked` |
| 6 | ok | `test_simple_rule_number_and_words_match_the_router`, `test_simple_rule_boundaries_behave_as_the_page_says` |
| 7 | ok | `test_warning_and_block_percentages_are_the_limit_boundaries`, `test_limit_step_says_the_rule` |
| 8 | ok | `test_registry_step_names_the_eight_data_the_text_and_the_three_cases`, `test_no_column_of_the_event_keeps_the_text_and_the_page_knows_every_column` |
| 9 | ok | `test_safety_sentence_is_the_same_on_the_page_the_session_and_usage`; no browser, o texto do `Alert` da página aparece igual no botão "Segurança" do chat e no rodapé de "Uso" |
| 10 | ok | menus no browser: Ana `Início, Chat, Uso, Registros, Como funciona`; Helena `Início, Chat, Conversas da equipe, Limites, Uso, Registros, Como funciona`; administrador `Indicadores, Simulador de retorno, Pessoas, Limites, Uso, Registros, Como funciona`. Item ativo depois do clique e depois do Enter |
| 11 | ok | título nível 2 "Como funciona"; seis passos numerados de 1 a 6 com `titulo`, `texto` e `pontos` como vieram. O rótulo "Motivo no registro" é da tela, mas não é frase de regra |
| 12 | ok | três cartões com o ícone de `ROTA` do chat. Forte no claro: etiqueta `rgb(255, 214, 10)` com texto `rgb(17, 17, 17)` e cartão branco; no escuro: cartão `rgb(255, 214, 10)` com texto `rgb(17, 17, 17)`, os outros em `rgb(38, 41, 45)`. A frase `limite` diz a diferença |
| 13 | ok | `Alert` com título "Segurança", ícone de segurança, `role="note"`, sem botão de fechar, aberto sem clique |
| 14 | ok | carregando: título de pé, `aria-busy`, seis avatares de `Skeleton` e o bloco da frase. Erro: "Não foi possível carregar." (AD-043) com "Falha simulada." e "Tentar de novo", menu e cabeçalho de pé. "Tentar de novo" pelo teclado fez o segundo pedido e a página apareceu com seis `li` |
| 15 | ok | `ol.jornada` com seis `li`; a árvore de acessibilidade lê `list` com os seis `listitem`, cada um com título nível 3, texto e lista de pontos, e no segundo as três rotas pelo nome. Os números dos passos têm `aria-hidden`. Nenhum texto em imagem ou canvas |
| 16 | ok | sem a preferência, logo depois da entrada, os três primeiros passos estavam com `translateY` de 2,4 / 5,9 / 12,7 px e opacidade subindo; com `prefers-reduced-motion: reduce`, `transform: none` e só a opacidade mudando. Nenhum Modal, Drawer, Dropdown, Collapse ou message reanimado |
| 17 | ok | 1440 px: as três rotas lado a lado (x = 323, 688, 1052, mesma altura), sem rolagem horizontal (`scrollWidth` 1425). 390 px: empilhadas (largura 308 cada), `scrollWidth` 375. Claro e escuro conferidos; varredura de cor azul no `main` vazia nos dois modos. Teclado em 390 px no claro: Tab até "Abrir menu", Enter, Shift+Tab até o menu, setas até "Como funciona" com o anel amarelo visível, Enter abre `#/como-funciona`. "Registros" da Ana mostra o mesmo turno antes e depois |

## Observações

### O1 (média): a frase que a tela mostra sobre onde a rota é respondida e se gasta o limite não tem teste

O critério 4 testa o campo `onde`, e o critério 5 testa `gasta_limite`. A página não mostra `onde`: `RotaCard` (`web/src/pages/ComoFunciona.tsx:431-467`) desenha `responde` e `limite`, que são frases soltas em `switch/jornada.py:155`, `:158`, `:168`, `:171`, `:178` e `:181`. `gasta_limite` só escolhe a cor. Por isso `responde` pode dizer que a rota de número vai para fora, ou `limite` pode dizer que a simples gasta o limite, e a suíte continua verde. A mesma folga vale para as frases do `quando` das rotas de número e forte e para algumas frases dos passos.

Mutações em `switch/jornada.py`, rodando `tests/test_jornada.py`:

| Mutação | Resultado |
| --- | --- |
| M1: `quando` da forte sem "com anexo" | sobrevive |
| M2: o passo `rota` diz a ordem "simples, número, forte" | sobrevive |
| M3: `limite` da simples vira "Gasta o limite do mês." | sobrevive |
| M4: `responde` da rota de número vira "Um modelo de fora responde." | sobrevive |
| M5: "Se o modelo falha, o turno é gravado." | sobrevive |
| M6: `quando` da rota de número vira "Há um CPF na pergunta." | sobrevive |
| M7: `decide` ganha um nono motivo (`switch/router.py`) | sobrevive (O2) |
| M8: a conversa anterior sem "o texto do anexo" | sobrevive |

A letra dos critérios 4 e 5 está cumprida. Mas a porta 1 foi escolhida, segundo a coluna "Alternative rejected" do Landing, porque com texto fixo "nenhum teste perceberia a regra mudar e o diagrama ficar errado", e a M3 e a M4 deixam o cartão contradizer a própria cor ou o `onde`. Recomendação: corrigir no passe de correção, só no teste, sem mudar código. Basta conferir que `responde` diz "na máquina" quando `onde` é `"maquina"` e "de fora" quando é `"fora"`, e que `limite` começa com "Não gasta" se e só se `gasta_limite` for falso. Isso derruba M3 e M4. M1, M2, M5, M6 e M8 são texto que o plano não mandou testar e podem ficar como estão.

### O2 (baixa): "e só elas" do critério 3 cobre só os oito exemplos

O teste confere os motivos da resposta contra oito exemplos fixos. Se `decide` ganhasse um nono motivo, a página ficaria sem ele e o teste passaria (M7). O critério, como está escrito, pede exatamente o que o teste faz, e `switch/router.py` não se reabre. Recomendação: não corrigir.

### O3 (baixa): o cartão da forte não lista o motivo que o bloqueio grava

O cartão diz "Motivo no registro: nenhum dos dois". Quando a forte é bloqueada, o registro grava um evento `blocked_by_limit` com rota `forte` e motivo "bloqueado por limite" (`switch/api.py:313-319`). Quem abre "Registros" pode ver uma linha da forte com um motivo que o cartão não traz. O passo do limite já diz que o bloqueio fica no registro, e o critério 3 limita os motivos aos de `decide`. Recomendação: não corrigir.

## Fora desta feature

- Em 390 px, com o menu aberto pelo teclado, o foco vai para "Fechar menu", e o Tab seguinte sai da lateral para o cabeçalho ("Trocar de pessoa"). Ao menu se chega com Shift+Tab. Isso é do `Shell.tsx`, que esta fatia só tocou na linha de `PAGES`, e acontece com todo item do menu. Fica registrado, não corrigido.
- O console mostra `favicon.ico` 404 e o 401 de `GET /api/sessao` antes de entrar. Já existiam e não vêm desta fatia.
