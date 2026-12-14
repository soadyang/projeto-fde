# Revisão: pendências do aulão

Revisor: subagente novo (Opus 5.5), que não escreveu o código. Data: 14/12/2026. Escopo: commits `9ac7578` a `fa29c5c` (tudo depois de `7f69e24`); a worktree estava limpa, sem nada fora de commit.

## Veredito

**Aprovado com ressalvas.** S1 a S4 estão construídas e conferem com o plano e com o pedido; a S5 (Compose num clone limpo) não foi feita, como o plano manda (critério 34: espera a outra rodada e o sim do autor). Nenhum problema alto. Há dois médios e quatro baixos, abaixo.

## O que rodei

- `python -m pytest` na raiz da worktree: `1297 passed, 2 warnings in 613.33s`. Os avisos são `StarletteDeprecationWarning`.
- A API da worktree na porta 8765, com `SWITCH_DB_PATH` num arquivo temporário do scratchpad, `LITELLM_BASE_URL=http://127.0.0.1:9`, sem modelo pago. Entrei como `admin@empresa.ficticia`. Parei o processo e apaguei o banco temporário no fim. Nenhum estado foi forjado: o cartão de qualidade não depende do banco, então não precisei de resposta dublê no browser.
- No Chromium (Playwright), a tela "Indicadores" em 1440x900 e em 390x844, no claro e no escuro, alternando pelo botão do cabeçalho: o cartão "Rotas certas nos casos de avaliação" mostra "31 de 37 (83,8%)", "10 de 10 casos de número na rota de número", "meta não atingida", 37 etiquetas de E01 a E37, com E34 e E35 em verde e E11, E16, E21, E22, E36 e E37 em vermelho. `scrollWidth` igual a `clientWidth` nos quatro casos (1425/1425 e 375/375): sem rolagem horizontal. O único erro do console é o 401 de `/api/sessao` antes de entrar, esperado.
- Script de contagem sobre `medicoes/observacao-20261214.json`: 15 conversas, 40 perguntas, 8 por setor, 25 turnos de continuação, 7 perguntas com o CPF ou CNPJ fictício, 5 com anexo; `resposta_perguntas` igual a `conversas`; 38 "igual" e 2 "limite do desenho" (c02-1 e c04-3); a pergunta do E36 tem 192 caracteres.
- Li as páginas 7 e 12 do `docs/Aulao-Trabalho-Final-FDE.pdf` (pasta principal, só leitura, extração de texto). Os seis itens da seção nova do Checklist batem, palavra por palavra e na ordem, com a página 12.

Só lido, sem rodar: os dois clones da S3 (o `clone-limpo.md` diz o que foi feito; os clones não existem mais para conferir) e a ordem em que os subagentes da S2 responderam (o arquivo diz que os rótulos vieram antes da rota obtida; não há como provar isso pelo arquivo).

Capturas: a pasta `.specs/features/pendencias-aulao/captures/` não existe, e o plano não tem seção `## Design` nem cita captura (a rodada não muda tela, só os dados que o cartão mostra). Comparei a tela com os critérios 7 e 22.

## O pedido, frase por frase

| Frase do autor | O que foi feito | Situação |
| --- | --- | --- |
| "Avaliadores com leitura no repositório privado ... eu libero por último" | Linha "Dar leitura aos avaliadores no repositório privado", "No fechamento", na tabela "O que falta" do Checklist | atendido |
| "Roda pelo como rodar sem ajuda. Precisamos verificar isso para resolver." | Testes num clone limpo, duas vezes, com correção do README (Python 3.12, ambiente virtual, tempo da suíte) e teste. O sistema pelo Compose (S5) não rodou | parcial, como planejado (ver problema 1) |
| "De 3 a 5 indicadores. Vamos resolver." | Já havia cinco no README; a linha 3 do checklist os nomeia e aponta o teste | atendido |
| "SRC já está explicado no README." | Nada a fazer; `test_the_readme_says_where_the_code_is` continua passando | atendido |
| "A tag ... a data ... de quando eu falar finalizamos" | A tag não foi tocada | atendido |
| "Qualidade pelo painel e evals. Vamos atacar o evals." | E34 a E37, placar 31 de 37 em todos os documentos e na tela | atendido |
| "Case assinado ... por último" | Linha 5 do checklist: "fica para o fechamento", protótipo com empresa fictícia | atendido |
| "Produto declarado na primeira linha." | O README já começa "Produto para empresas ..." em "Em uma frase"; o leitor da S3 respondeu "produto" | atendido (já estava) |
| "Novas sessões, equipe sintética." | A sessão de observação com dois subagentes | atendido |
| "a gente vai chegar no máximo a 10" | Quatro casos novos (E34 a E37) | atendido |
| "O que não for possível ... não vamos inventar" | O painel diz 15 de 37 contra os 20, "o painel não inventa falha" | atendido |

## Problemas

### 1. Médio: o item "O sistema roda seguindo a seção Como rodar" ainda não está provado para o sistema

O pedido diz "Roda pelo como rodar sem ajuda. Precisamos verificar isso para resolver." Só a suíte de testes foi rodada num clone limpo (`clone-limpo.md`, commits `7c633e2` e `63a40f3`). O `docker compose up --build`, a entrada nas portas 8000 e 8001 e as três rotas (critérios 34 a 42) não rodaram. O plano adia isso de propósito, e o Checklist diz "fica para o fechamento" e tem a linha "Subir o Compose num clone limpo". Não é defeito do build, mas a rodada não está fechada: a S5 continua pendente e precisa do sim do autor para parar os contêineres.

### 2. Médio: o veredito "limite do desenho" do E37 se apoia numa leitura do PRD que o próprio PRD não fecha

Evidência: a linha 182 do PRD diz "Continua de onde parou, com os turnos anteriores valendo para a rota", e `docs/01-ontologia.md:30` diz "Os turnos anteriores da mesma conversa valem para a rota". `switch/router.py` (`_is_simple`) olha só a mensagem e o anexo do próprio turno; a conversa anterior conta apenas para o número. O E37 cai na simples porque o contrato e o anexo estão nos turnos 1 e 2. O builder classificou como "limite do desenho" (critério 15: "the rule did what it was designed to do"), e a classificação é defensável, porque a AD-034 e as linhas 186 a 190 estendem a conversa só ao número. Mas o rotulador foi incoerente: para c04-3 usou o contrato dos turnos anteriores ("inclusive contrato"), e para c09-2, c12-2, c14-2 e c14-3 ignorou o anexo dos turnos anteriores ("só o anexo do próprio turno contou", nas notas finais de `resposta_rotulos`). Se o autor ler a linha 182 como regra de rota, o E37 é defeito de implementação, e o critério 14 manda parar e perguntar, porque a correção mudaria rotas de casos existentes. Pedido: o autor confirma que a linha 182 não estende a regra da simples aos turnos anteriores, e essa decisão fica escrita (STATE ou origem do E37). Nada no README nem no painel cita a linha 182.

### 3. Baixo: um teste da S2 é tautológico

`tests/test_observacao.py::test_the_prd_lines_are_the_ones_the_labeller_received` compara `LINHAS_DO_PRD[linha]` com `prd[linha - 1]`. Só que `medicoes/observacao.py` monta `LINHAS_DO_PRD` lendo essas mesmas linhas do PRD na hora da importação. O teste compara o PRD com ele mesmo e não falha nunca. Quem de fato prova o critério 10 é `test_the_labeller_prompt_carries_the_prd_lines_word_for_word_and_every_question`, que procura as linhas no prompt salvo. O comentário em `observacao.py` ("um teste confere contra o PRD") promete mais do que o teste entrega.

### 4. Baixo: o teste do critério 16 depende de texto livre do builder

`CAUSA` agrupa por `(obtida, motivo, razao)`, e `razao` é a frase que o builder escreveu em `classificacao`. Duas falhas com a mesma causa e frases diferentes passam como causas distintas, e o teste não acusa um terceiro caso da mesma causa. Nesta sessão não importa (duas falhas, causas diferentes), mas o teste não alcança a regra como ela está escrita.

### 5. Baixo: o STATE não registra o fim do build

`.specs/STATE.md` não mudou depois de `7f69e24`. O item 137 (renumerado 139 na junção com o `main`) descreve o plano; não diz que S1 a S4 foram construídas, que a suíte passou, nem que a S5 está parada à espera do sim do autor. O `CLAUDE.md` ("Fim da sessão") pede isso no `plan.md`, no `review.md` ou no `STATE.md`. O `plan.md` só ganhou "Review: sent at 3968827". A S3 está registrada em `clone-limpo.md`, e esta revisão registra o resto; falta a linha do STATE para a próxima sessão.

### 6. Baixo: cabeçalhos de versão desatualizados

`docs/04-painel-de-evals.md` e `docs/Checklist de finalização · Chat corporativo com switch.md` continuam com "Versão de 13/12/2026" e mudaram em 14/12/2026. O placar desses documentos é de 14/12.

## Critérios

| Critério | Situação | Evidência |
| --- | --- | --- |
| 1, 2 | ok | `evals/casos.jsonl` E34 e E35; `test_the_measurement_of_29_11_became_cases_that_reach_only_the_route` compara com `data/conjunto_medicao.json` |
| 3 | ok | origens com data, arquivo, "nota de débito", "só a rota" e o teste; o teste citado existe (`tests/test_conversas.py:283`); a AD-013 confirma a inversão em q01 e q02 |
| 4 | ok | o mesmo teste exige `bate` |
| 5, 6, 7 | superados pela S2, como o plano previa; os documentos e a tela mostram o placar final | ver 21 e 22 |
| 8 | ok | contagem acima; `test_the_session_has_40_questions_8_per_sector_with_the_quotas` |
| 9 | ok | prompt salvo, proíbe as pastas, sem "rota"/"simples"/"forte"; teste confere |
| 10 | ok, com a ressalva do problema 3 | linhas 186 a 190 no prompt salvo, as 40 perguntas e os anexos |
| 11 | ok | `observacao.py` usa `create_app` com banco temporário e `GatewayDuble`; força `SWITCH_DB_PATH` temporário antes de importar |
| 12 | ok | todos os campos; `test_running_the_session_again_gives_the_same_obtained_routes` roda de novo e compara rota e motivo |
| 13 | ok | testes de `veredito` para as linhas 186, 189 e 190; nenhum rótulo descartado na sessão |
| 14 | ok, nenhum defeito achado; ver problema 2 | testes de `veredito` para os três casos de defeito |
| 15 | ok | E36 e E37 com `falha_conhecida` true, a regra não mudou (`switch/router.py` sem diff) |
| 16 | ok, com a ressalva do problema 4 | duas falhas, causas diferentes |
| 17, 18 | não se aplicam | duas falhas |
| 19 | ok | `test_each_failure_that_entered_is_a_case_with_its_origin` |
| 20 | ok | parágrafo "Casos" e "Registro de falhas observadas" do painel; teste confere |
| 21 | ok | "31 de 37" e "15 de 37"/"15 dos 37" nos cinco documentos; "Falhas conhecidas e limites" do README nomeia E36 e E37 |
| 22 | ok | browser, 1440 e 390, claro e escuro, sem rolagem horizontal |
| 23 a 27 | ok pelo registro, sem reexecutar | `clone-limpo.md`; o teste do critério 26 existe e passa. O segundo leitor ainda adivinhou como ativar o ambiente virtual e se precisa de WSL; o builder não mudou o README porque nenhum passo travou. Fica para o autor |
| 28 | ok | seção com os seis itens da página 12, na ordem, situação e prova; a linha 3 cita os cinco indicadores e `tests/test_docs_tag.py:91` |
| 29 | ok | "não cumprido", 15 de 37, "o painel não inventa falha"; o teste troca a contagem e acusa |
| 30 | ok | 14/12/2026, `63a40f3`, Compose para o fechamento |
| 31 | ok | `docs/06-case.pdf`, protótipo, empresa fictícia, assina no fechamento |
| 32 | ok | as duas linhas em "O que falta", "No fechamento", Yang Oliveira |
| 33 | ok | `test_a_missing_item_is_caught` e `test_a_hand_written_count_different_from_the_cases_is_caught` fazem a mutação e esperam o erro |
| 34 a 42 | não feitos, como o plano manda | problema 1 |

## Cada regra e o teste dela: falharia se a regra estivesse errada?

- Placar e contagem nos documentos (`test_every_document_shows_the_score_the_cases_give`, `test_every_document_shows_the_observed_count_the_cases_give`, `test_the_v1_changelog_shows_the_score_the_cases_give`): sim. Calculam com `run_casos` e com o campo `origem` e procuram o número no texto.
- Casos que erram são exatamente as falhas conhecidas (`test_cases_that_miss_are_exactly_the_known_failures`): sim, o conjunto está fixo.
- Veredito da sessão (testes de `veredito`): sim, cada ramo tem um teste que quebraria se o ramo mudasse.
- Mesmas rotas ao rodar de novo: sim, roda a API de verdade sobre um banco novo.
- Linhas do PRD que o rotulador recebeu: um dos dois testes não (problema 3); o outro sim.
- Até dois casos por causa: só no que o builder escreveu (problema 4).
- Checklist do aulão (critério 33): sim, os dois testes de mutação provam.
- README diz o Python pedido: sim, lê o `requires-python` do `pyproject.toml`.
