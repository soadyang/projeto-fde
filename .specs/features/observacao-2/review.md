# Revisão: segunda sessão de observação

Revisor: subagente novo (Opus 5.5), que não escreveu o código. Data: 15/12/2026. Escopo: commits `0fa1101`, `0ea677d`, `37eba5d` e `2db4a4d` (tudo depois de `0f78aa3`); a worktree estava limpa, sem nada fora de commit.

## Veredito

**Aprovado com ressalvas.** S1 a S3 estão construídas e, no que o texto dos critérios pede, conferem com o plano: 80 perguntas de cinco setores novos, salvas antes da rota obtida, rótulos de outro subagente, rota pelo switch num banco temporário, E38 a E41 com a origem escrita, placar de 31 de 41 (75,6%) e 19 de 41 casos de falha observada no README, no `docs/02`, no `docs/04`, no Checklist, no CHANGELOG e na tela. Nenhum código de rota mudou. Há um problema médio que pede decisão do autor (a causa de cinco das treze falhas), um médio de força de teste e três baixos.

## O que rodei

- `python -m pytest` na raiz da worktree: `1412 passed, 2 warnings in 520.61s` (avisos `StarletteDeprecationWarning`), a mesma contagem que o item 152 dá para a S3.
- A API da worktree na porta 8775, com `SWITCH_DB_PATH` num arquivo temporário do scratchpad, `SWITCH_DEMO_PASSWORD` sintética e `LITELLM_BASE_URL=http://127.0.0.1:9`, sem modelo pago, servindo o `web/dist` que já estava na worktree (a rodada não mudou `web/`). Entrei como `admin@empresa.ficticia`. No fim, parei o processo e apaguei o banco temporário. Nenhum estado foi forjado: o cartão de qualidade lê `evals/casos.jsonl`, não o banco, então não precisei de resposta dublê.
- No Chromium (Playwright), a tela "Indicadores" em 1440x900 e 390x844, no claro e no escuro, trocando pelo botão do cabeçalho: o cartão "Rotas certas nos casos de avaliação" mostra "31 de 41 (75,6%)", "10 de 10 casos de número na rota de número", "meta não atingida" e 41 etiquetas, E38 a E41 em vermelho com E11, E16, E21, E22, E36 e E37. `scrollWidth` igual a `clientWidth` (1425/1425 e 375/375). Logo depois de redimensionar para 390, uma medida deu 514/375; medida de novo, sem nenhum elemento além da borda e `window.scrollTo(500, y)` parando em 0, deu 375/375; li como medida durante o redimensionamento, não como rolagem. O único erro do console é o 401 de `/api/sessao` antes de entrar, esperado. As capturas ficaram na pasta `.playwright-mcp/` da pasta principal (ignorada pelo git) e foram apagadas.
- Comparei o arquivo da sessão com os arquivos brutos que o build deixou no scratchpad desta máquina (`prompt_perguntas.txt`, `resposta_perguntas_1.txt`, `resposta_rotulos.txt`, `rotulos/pedido.md`): os quatro são iguais, byte a byte, a `prompt_perguntas`, `resposta_perguntas`, `resposta_rotulos` e `prompt_rotulos`. Há uma só resposta de perguntas, o que bate com "nenhuma resposta foi descartada".
- Script sobre `medicoes/observacao-20261215.json`: 80 perguntas, 16 por setor, 30 conversas; 67 iguais (30 número/número, 29 simples/simples, 8 forte/forte) e 13 forte esperada contra simples obtida, todas "pedido curto e direto". Para cada falha de continuação, conferi a rota, o anexo, a palavra de trabalho pesado (`switch.router._has_keyword`) e o tamanho dos turnos anteriores (problema 1).
- Mutação numa cópia descartável do repositório (`git archive HEAD` no scratchpad, apagada depois): troquei na tabela de indicadores do README "31 de 41 (75,6%)" por "31 de 37 (83,8%)" e rodei `tests/test_casos.py`, `tests/test_docs_tag.py`, `tests/test_checklist_aulao.py` e `tests/test_observacao.py`: 113 passed, 3 skipped (os testes que leem o histórico do git, ausente na cópia) (problema 2).

Só lido, sem rodar: que cada subagente recebeu só o pedido salvo e não abriu outro arquivo (o `como` afirma; o arquivo não prova); que os rótulos vieram antes da rota obtida, além do que o commit `0fa1101` mostra (ele tem rótulos e não tem `resultado`, e o teste confere isso pelo git).

Capturas: a pasta `.specs/features/observacao-2/captures/` não existe e o plano diz que a rodada não muda tela. Comparei a tela com os critérios 22 e 27.

## O pedido, frase por frase

| Frase do autor | O que foi feito | Situação |
| --- | --- | --- |
| "Rodada nova do tlc-spec-lean: uma segunda sessão de observação para o painel de evals." | `request.md`, `plan.md`, três fatias commitadas, revisão enviada | atendido |
| "Comece lendo .specs/STATE.md (AD-096, AD-107, AD-108, itens 139 a 141), ... docs/04-painel-de-evals.md." | O plano cita essas fontes; não há como provar a leitura | só lido |
| "Parta do main em aaa7d66." | Partiu de `3dd2bdd`, que é `aaa7d66` mais o item 150 do STATE; registrado nas suposições do plano como "n", não confirmado | atendido com desvio declarado |
| "Hoje: 15 de 37 casos vêm de falha observada (campo origem); o aulão pede 20." | Agora 19 de 41; Checklist segue "não cumprido" | atendido |
| "um subagente escreve as perguntas no papel de colaborador, sem conhecer a regra" | Pedido de 14/12 com só cargos e quantidades trocados; o teste refaz o de 14/12 a partir do novo e confere as palavras proibidas | atendido |
| "outro dá a rota esperada só com as linhas 186 a 190 do PRD" | `prompt_rotulos` traz as cinco linhas e as 80 perguntas, e nada da regra do código | atendido |
| "o switch dá a rota obtida num banco temporário, sem modelo pago" | `medicoes/observacao.py` com `TestClient`, banco temporário e `GatewayDuble` | atendido |
| "Até 10 casos novos por sessão, no máximo dois da mesma causa" | 4 casos, dois por causa; os testes pegam um terceiro da mesma causa e mais de 10 | atendido, mas a causa depende da `razao` (problema 1) |
| "nenhuma pergunta escrita para falhar" | O pedido não traz regra; as perguntas são a resposta do subagente sem edição | atendido |
| "Defeito de implementação se conserta com teste; limite do desenho entra como falha conhecida; a regra das rotas não se reabre." | Nenhum defeito achado; 13 limites do desenho; `switch/router.py` sem mudança | atendido |
| "setores e pessoas diferentes dos de 14/12" | Compras, Marketing, TI, Atendimento ao cliente e Controladoria, um cargo cada | atendido |
| "a sessão salva em medicoes/" | `medicoes/observacao-20261215.json` | atendido |
| "cada caso com a origem escrita" | E38 a E41, com as marcas do critério 21 testadas | atendido |
| "o placar refeito no README, no docs/04 e no Checklist" | Mais `docs/02` e CHANGELOG | atendido (teste fraco no README, problema 2) |
| "e os testes que conferem a contagem" | `test_casos.py`, `test_checklist_aulao.py`, `test_indicadores.py`, `test_observacao.py` | atendido |
| "Me mostre o plano para aprovar antes de qualquer build." | `Approved: ... "plano aprovado, pode commitar"` no commit `0f78aa3`, antes do build | atendido |

## Critérios

| # | Situação | Prova |
| --- | --- | --- |
| 1 | ok | `test_each_session_has_its_questions_per_sector_and_its_quotas[observacao-20261215.json]`, `test_the_second_session_hears_none_of_the_sectors_of_the_first`; contagem minha: 30 conversas, 50 continuações, 14 com número, 9 com PDF. Nomes de empresa e pessoa nas perguntas ("Papelaria Horizonte Ltda", "Construtora Pedra Azul", "Carlos Menezes", "Rafael Duarte") parecem inventados; não conferi se existem |
| 2 | ok | `CARGOS_1512` no teste é o texto do critério 2, e o teste do pedido falha se ele não estiver no pedido |
| 3 | ok | `test_the_second_writer_prompt_is_the_first_with_only_the_people_and_the_quantities_changed` refaz o pedido de 14/12 byte a byte; `test_the_writer_prompt_carries_no_rule_and_forbids_the_folders`; pedido e resposta iguais aos brutos do scratchpad |
| 4 | ok | `test_the_conversations_are_the_writer_answer_untouched` falha com uma palavra mudada |
| 5 | ok | `como` diz que nenhuma resposta foi descartada; só um arquivo bruto de resposta |
| 6 | ok | `test_the_labeller_prompt_carries_the_prd_lines_word_for_word_and_every_question` |
| 7 | ok | `test_the_s1_commit_had_the_labels_and_no_result_and_no_classification` (lê `0fa1101` pelo git; pula sem histórico) |
| 8 | ok | `test_the_session_of_14_12_did_not_change` contra `3dd2bdd`; `git diff` não mostra o arquivo |
| 9 | ok | `test_every_session_file_has_a_declared_composition` falha com um terceiro arquivo |
| 10 | ok | `rodar` usa `create_app(db_path=<temp>, gateway=GatewayDuble())` |
| 11 | ok | `test_a_sector_the_product_does_not_have_goes_through_as_someone_of_the_cast` (escrito antes, segundo o item 152; não verifiquei a ordem); a sessão de 14/12 rodada de novo dá as mesmas rotas e motivos |
| 12 | ok | `test_every_question_has_the_fields_and_one_verdict`, `test_running_the_session_again_gives_the_same_obtained_routes` |
| 13, 14 | ok, sem caso | Nenhum rótulo descartado nem defeito; os testes de `veredito` são os da rodada anterior e cobrem os exemplos |
| 15 | ok | `switch/router.py` fora do diff |
| 16 | parcial | Cada diferença tem veredito e `razao`; mas a `razao` de cinco falhas é discutível e o teste que a confere fixa a escolha do construtor, não o critério (problema 1) |
| 17 | ok | `problemas_da_sessao` refaz os turnos de cada caso a partir da sessão; E01 a E37 sem mudança no diff (não há teste que congele E23 a E37) |
| 18, 19 | ok | `test_a_third_case_of_the_same_cause_is_caught`, `test_more_than_ten_cases_in_a_session_are_caught` |
| 20 | não se aplica | Houve falhas |
| 21 | ok | `test_a_new_case_whose_origin_misses_a_mark_is_caught` (parametrizado por marca) |
| 22 | ok | `test_eval_card_shows_hits_and_number_cases`, `test_cases_that_miss_are_exactly_the_known_failures`; a tela mostra o mesmo |
| 23 | ok | `test_the_panel_says_how_the_second_session_was_done`, `test_the_panel_lists_each_new_case_in_the_table_and_in_the_failure_log` |
| 24 | parcial | Os números estão nos cinco documentos; o teste só exige a presença do número certo, não a ausência do velho (problema 2); duas frases perderam um "e" (problema 3) |
| 25 | ok | `test_a_situation_that_does_not_follow_the_count_against_twenty_is_caught[19-cumprido]` e `[20-não cumprido]`, `test_a_row_that_misses_a_session_file_is_caught` |
| 26 | ok, com a ressalva do 24 | Os quatro casos do critério têm teste |
| 27 | ok | Navegador, 1440 e 390, claro e escuro, acima |
| 28 | ok | Suíte acima; item 152 no STATE com o rodado, o achado e o não verificado |

## Problemas

### 1. Médio: cinco das oito falhas postas na causa do E37 não têm o mecanismo do E37, e a escolha decide se o item 4 do Checklist fica cumprido

A AD-108 e a origem do E37 descrevem a causa assim: o assunto que levaria à forte (o contrato e o anexo) está num turno anterior, que foi para a forte, e a pergunta seguinte, curta, cai na simples porque a regra da simples olha só o próprio turno. A `razao` dada às oito continuações repete isso ("o assunto está nos turnos anteriores ... porque a regra da simples olha só a mensagem e o anexo do próprio turno (AD-108): é a causa do E37").

Conferi os turnos anteriores de cada uma (rota obtida, anexo, palavra de trabalho pesado, tamanho):

| Falha | Turnos anteriores | Tem o mecanismo do E37? |
| --- | --- | --- |
| c02-2 (E38) | c02-1 forte, com anexo | sim |
| c02-3 (E39) | c02-1 forte, com anexo; c02-2 simples | sim |
| c25-2 | c25-1 forte, com anexo | sim |
| c05-2 | c05-1 simples, sem anexo, sem palavra, 129 car. (ela mesma uma falha da causa do E36) | não |
| c06-2 | c06-1 simples, sem anexo, sem palavra, 96 car. (rótulo simples, igual) | não |
| c14-2 | c14-1 simples, sem anexo, sem palavra, 100 car. (falha da causa do E36) | não |
| c16-2 | c16-1 simples, sem anexo, sem palavra, 100 car. (falha da causa do E36) | não |
| c16-3 | c16-1 e c16-2, os dois simples, sem anexo nem palavra | não |

Nas cinco últimas a conversa inteira ficou na simples: nenhum turno anterior deu à regra um sinal de forte. O teste `test_a_first_turn_with_its_own_context_names_e36_and_a_follow_up_names_e37` não confere a causa, só fixa "primeiro turno é E36, continuação é E37"; uma reclassificação dessas cinco o faria falhar, e uma classificação errada de outra continuação passaria. `test_the_same_cause_carries_the_same_reason_word_for_word` só olha se a mesma `razao` tem a mesma rota e motivo, e aqui as treze têm a mesma rota e motivo; ele não pode falhar com estes dados.

Por que importa: o item 152 do STATE já diz que ler essas continuações como uma terceira causa ("conversa de diagnóstico que fica na simples pergunta a pergunta") daria dois casos a mais e 21 de 43, acima dos 20; o item 4 do Checklist mudaria para "cumprido". O construtor escolheu a leitura mais estreita e deixou para o autor confirmar, mas o plano diz "Settled mid-build: none", e o `docs/04`, o README e o CHANGELOG afirmam como fato que as oito "são continuação de conversa com o assunto nos turnos anteriores, a causa do E37". A tabela acima mostra que, para cinco delas, a afirmação "porque a regra da simples olha só o próprio turno" não explica a falha: olhar os turnos anteriores com a mesma regra não daria sinal de forte.

Isso não é motivo para escolher a leitura que chega aos 20 (a AD-107 proíbe correr atrás do número). É uma decisão do autor sobre o termo "mesma causa", que hoje está só no STATE. Pedido: o autor decide; a decisão entra no plano ("Settled mid-build") ou numa AD; a `razao` das cinco e o texto do `docs/04`, do README e do CHANGELOG seguem a decisão; o teste confere a causa por um fato da sessão (rota e anexo dos turnos anteriores), não pela posição do turno.

### 2. Médio: o teste do placar nos documentos não pega um número velho ao lado do novo

O exemplo do critério 24 diz: "um documento com '31 de 37' depois de um caso novo → `test_every_document_shows_the_score_the_cases_give` falha". O teste só exige que o placar certo apareça em algum lugar do documento (`assert f"{acertos} de {len(results)} ({pct}%)" in texto or f"{acertos} de {len(results)} na rota esperada" in texto`) e só proíbe "25 de 29". Na cópia descartável, com a linha da tabela de indicadores do README voltando a "31 de 37 (83,8%)", os quatro arquivos de teste passaram (113 passed), porque o parágrafo de "Falhas conhecidas e limites" ainda diz "31 de 41 na rota esperada". O mesmo vale para `docs/04`, que tem o placar no topo e na frase dos casos. Pedido: o teste reprova qualquer "N de M (" ou "N de M na rota esperada" diferente do placar atual, fora das linhas que contam história datada (o CHANGELOG guarda "31 de 37" de 14/12 de propósito).

### 3. Baixo: duas frases perderam um "e" na troca

- `README.md`, "Falhas conhecidas e limites": "cuja resposta na máquina não serviu as duas falhas da sessão de observação de 14/12/2026". Antes: "não serviu e as duas falhas".
- `docs/04-painel-de-evals.md`, "Casos": "(E34 e E35) as duas falhas da sessão de observação de 14/12/2026". Antes: "(E34 e E35) e as duas falhas".

As duas frases agora leem como se a resposta "não serviu as duas falhas". Pedido: devolver o "e" e pôr "e" antes de "quatro da segunda sessão".

### 4. Baixo: E38 e E39 são a mesma conversa

As duas vagas da causa do E37 ficaram com c02-2 e c02-3, e o E39 contém os turnos do E38: o E39 erra no segundo turno pelo mesmo motivo do E38 e no terceiro. O critério 18 manda pegar as duas primeiras na ordem da sessão, então o build seguiu o plano; mas o painel ganha um só exemplo dessa causa, e c25-2 (Controladoria, a outra com o mecanismo do E37) fica de fora. Fica para o autor saber, junto com o problema 1; não pede mudança sem a decisão dele.

### 5. Baixo: o cabeçalho do Checklist segue com a data de 14/12

`docs/Checklist de finalização · Chat corporativo com switch.md` diz "Versão de 14/12/2026", e o conteúdo mudou em 15/12 (o `docs/04` trocou a data). O plano não pede; anoto porque o leitor da banca compara as datas.

## Fora do escopo, só relato

- `tests/test_casos.py` congela E01 a E22, e nada congela E23 a E37; o critério 17 ("as linhas de E01 a E37 não mudam") foi conferido por mim no `git diff`, não por teste.
- As perguntas citam "Excel" (as de 14/12 também) e "LinkedIn" (as de 14/12 não) pelo nome; é a fala do colaborador, não marca do projeto. Fica para o autor ver se isso conflita com a regra de repositório independente do `CLAUDE.md`.
