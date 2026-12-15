# Segunda sessão de observação

**Approved**: 2026-12-15 - user: "plano aprovado, pode commitar"
**Settled mid-build:** 2026-12-15, depois da revisão (problema 1), sobre como agrupar c05-2, c06-2, c14-2, c16-2 e c16-3 - user: "Cause of E36 (Recommended)" (AD-111)
**Review:** sent at 37eba5d
**Fix pass:** done - problema 1: com a resposta do autor (AD-111), a causa de cada falha passa a ser decidida pelo fato da conversa (algum turno anterior forte: E37; nenhum: E36), num teste que reprova a classificação anterior; c05-2, c06-2, c14-2, c16-2 e c16-3 vão para a causa do E36, e o E41 passa a ser c05-2 em vez de c14-1 (continuam 4 casos, 31 de 41 e 19 de 41); `docs/04` e README dizem 10 e 3 por causa. Problema 2: `tests/test_casos.py` confere o placar na linha em que cada documento o dá, com o exemplo da revisão (a tabela do README em 31 de 37) reprovando. Problema 3: as duas frases que perderam o "e" foram refeitas. Problema 5: o Checklist diz "Versão de 15/12/2026". Problema 4 sem mudança: E38 e E39 da mesma conversa seguem o critério 18, e o c25-2 fica fora pelo limite de dois por causa

## Problem

O painel de evals tem 15 de 37 casos vindos de falha observada (contado em 15/12/2026 pelo campo `origem` de `evals/casos.jsonl`), e o checklist do aulão pede pelo menos 20. A linha 4 da seção "Checklist do aulão, antes da tag" diz "não cumprido".

Só existe uma sessão de observação, a de 14/12/2026 (`medicoes/observacao-20261214.json`): 40 perguntas, cinco cargos, os cinco setores que o produto de exemplo tem. Dela saíram duas falhas, as duas da fronteira entre a rota simples e a forte (E36 e E37). Quem trabalha em Compras, Marketing, TI, Atendimento ao cliente ou Controladoria nunca teve uma pergunta passada pelo switch, e 19 das 40 perguntas foram para a rota de número, onde o rótulo e o switch quase não divergem. O painel afirma "não há outra falha de rota registrada com data" a partir de uma amostra só.

Quem paga é o autor, diante da banca: a contagem fica abaixo do pedido e a evidência de que não há mais falha é fina.

Quando isto fechar: o painel tem uma segunda sessão, com 80 perguntas de cinco setores que a primeira não ouviu; cada falha de verdade dela é um caso, até dez, com a origem escrita; e o README, o `docs/04`, o Checklist e a tela "Indicadores" mostram o mesmo placar e a mesma contagem, a que `evals/casos.jsonl` dá. A meta não é chegar aos 20: entra o que a sessão achar.

## Shape

Reaproveita o que a rodada `pendencias-aulao` deixou: `medicoes/observacao.py` passa as conversas pela API e dá o veredito, `run_casos` calcula o placar, e os testes de `tests/test_casos.py` e de `tests/test_checklist_aulao.py` já tiram de `evals/casos.jsonl` os números que os documentos têm de mostrar. A regra de rota continua em `switch/router.py` e a comparação entre rota esperada e obtida em `medicoes/observacao.py`; o pytest alcança as duas.

1. o pedido de 14/12, com os cinco cargos e as quantidades trocados -> subagente das perguntas (new) - devolve 80 perguntas em conversas, sem conhecer a regra
2. as 80 perguntas e as linhas 186 a 190 do PRD -> subagente dos rótulos (new) - devolve uma rota e uma frase por pergunta; o arquivo `medicoes/observacao-AAAAMMDD.json` (new), com o dia da sessão no nome, é commitado com perguntas e rótulos, ainda sem `resultado`
3. o arquivo da sessão -> `medicoes/observacao.py` (exists) - envia cada conversa em nome de uma pessoa do elenco do banco temporário, qualquer que seja o setor escrito na sessão
4. `medicoes/observacao.py` (exists) -> `switch/api.py` (exists) - cada turno entra pela API, com o gateway dublê
5. `switch/api.py` (exists) -> `switch/router.py` (exists) - `decide` dá a rota e o motivo do turno
6. `medicoes/observacao.py` (exists) - compara, dá o veredito e grava `resultado` no arquivo da sessão
7. veredito de falha -> `evals/casos.jsonl` (exists) - um caso por falha, de E38 em diante, com a origem
8. `evals/casos.jsonl` (exists) -> `switch/indicators.py` (exists) - `run_casos` roda cada caso e dá o placar
9. out: `GET /api/indicadores` em `switch/api.py` (exists), lido por `web/src/pages/Indicadores.tsx` (exists); os documentos mostram o mesmo placar

```mermaid
flowchart LR
    P["subagente das perguntas (new)"] -->|1| Q["subagente dos rótulos (new)"]
    Q -->|2| S["medicoes/observacao-AAAAMMDD.json (new)"]
    S -->|3| O["medicoes/observacao.py (exists)"]
    O -->|4| A["switch/api.py (exists)"]
    A -->|5| R["switch/router.py (exists)"]
    R -->|rota e motivo| O
    O -->|6| S
    S -->|7| C["evals/casos.jsonl (exists)"]
    C -->|8| I["switch/indicators.py (exists)"]
    I -->|9| A
    A -->|9| T["web/src/pages/Indicadores.tsx (exists)"]
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | "A sessão de observação" era uma só. Passa a ser uma série: cada arquivo `medicoes/observacao-*.json` é uma sessão, com o seu tamanho, os seus setores e as suas cotas. Quem decide por esse termo hoje: `tests/test_observacao.py` (`_sessao` exige um arquivo só, e os testes fixam 40 perguntas, 8 por setor, "14/12/2026", E36 e E37) e o parágrafo "Casos" de `docs/04-painel-de-evals.md` |
| domain | "Setor", no arquivo da sessão, era um dos cinco do produto de exemplo. Passa a poder ser um setor que o produto não tem: é o setor de quem pergunta, escrito na sessão e na `origem` do caso, e não uma linha da tabela de setores. Quem decide por ele hoje: o dicionário `PESSOA` de `medicoes/observacao.py`, que só conhece os cinco de 14/12 |
| domain | O limite de dois casos da mesma causa conta dentro de cada sessão (resposta do autor). O E36 e o E37 não ocupam vaga na sessão nova |
| testes com número fixo | `tests/test_indicadores.py` (E01 a E37, os seis que erram, "31 de 37 (83,8%)"), `tests/test_casos.py` (`range(23, 38)`), `tests/test_checklist_aulao.py` (a linha 4 fixada em "não cumprido") e `tests/test_observacao.py` mudam junto com a afirmação que provam: o arquivo de casos cresce e as sessões passam a ser duas |
| stored data | nothing to migrate - `data/switch.db` e `data-exemplo/` não são abertos; a sessão usa um banco temporário |
| readers | a tela "Indicadores", o `README.md` (tabela de indicadores e "Falhas conhecidas e limites"), `docs/02-contrato-de-sucesso.md`, `docs/04-painel-de-evals.md`, `docs/Checklist de finalização · Chat corporativo com switch.md` e a seção v1.0 do `CHANGELOG.md` mostram o placar e a contagem novos. `docs/06-case.md` não cita o placar (busca de 15/12/2026), então o PDF não é impresso de novo. As imagens dos contêineres das portas 8000 e 8001 trazem o `evals/casos.jsonl` de `aaa7d66` e mostram o placar antigo até serem reconstruídas (fora desta rodada) |

Data: none - os casos são um arquivo versionado e a sessão grava um artefato em `medicoes/`; nenhuma entidade do banco é lida ou escrita.

## Surface

None - nothing consumed outside. `GET /api/indicadores` mantém o formato de hoje; mudam os valores do cartão de qualidade e a lista de casos.

## Landing

None - o formato de `evals/casos.jsonl` não muda, o arquivo da sessão nova segue as chaves do de 14/12, e a regra de rota só muda se a sessão achar um defeito de implementação (com teste).

- Nothing else in this change is hard to reverse

## Criteria

### S1: as perguntas e os rótulos, salvos antes de existir rota (P1)

Quem abre o arquivo da sessão vê as 80 perguntas e a rota que o rótulo deu a cada uma, num commit em que o switch ainda não rodou.

**Acceptance Criteria**

1. The session SHALL have 80 questions, 16 for each of five sectors - Compras, Marketing, TI, Atendimento ao cliente and Controladoria -, in 24 conversations or more, with 16 follow-up turns or more, 12 questions or more carrying the fictitious formatted CPF 123.456.789-09 or CNPJ 12.345.678/0001-95, and 8 or more with the text of an invented PDF; no real person, company or document number
   - nenhum dos cinco setores é Financeiro, Jurídico, RH, Comercial ou Operações
2. The five people of the session SHALL be: Compras, compradora, que cuida de cotações, pedidos de compra e negociação com fornecedores; Marketing, analista de marketing, que cuida de campanhas, do catálogo de produtos e das redes sociais; TI, analista de suporte, que cuida de acessos, equipamentos e dos sistemas internos; Atendimento ao cliente, atendente de pós-venda, que cuida de trocas, reclamações e prazos de entrega; Controladoria, analista de controladoria, que cuida do orçamento, do fechamento do mês e dos indicadores para a diretoria
3. The questions SHALL be written by a fresh sub-agent whose prompt is the `prompt_perguntas` of `medicoes/observacao-20261214.json` with only the five people and the quantities (80, 16, 24, 16, 12, 8) changed; it carries no rule, route name, case or example of `evals/casos.jsonl`, no question of the session of 14/12, and forbids opening `switch/`, `evals/`, `tests/`, `docs/`, `medicoes/`, `.prd/`, `.specs/` and `README.md`; the prompt and the answer SHALL be saved word for word in the session file
4. The `conversas` of the session file SHALL be the JSON of the sub-agent's answer, with no question edited, added, removed or reordered by the builder
   - uma pergunta de `conversas` com uma palavra diferente da de `resposta_perguntas` → o teste falha
5. IF the answer of the sub-agent misses a quota of criterion 1, or carries a formatted document number other than the two fictitious ones THEN the builder SHALL ask another fresh sub-agent for a whole new set with the same prompt, and the session file SHALL say in `como` how many answers were discarded and why
   - IF the third answer also misses THEN the build SHALL stop and ask the author
6. The expected route of each question SHALL be given by a second fresh sub-agent that receives only the 80 questions, in conversation order and with the text of each attachment, and lines 186 to 190 of `.prd/chat-corporativo-com-switch.md` copied word for word; it SHALL answer one route and one sentence per question, and its prompt and answers SHALL be saved in the session file
7. The commit of S1 SHALL hold the session file `medicoes/observacao-<AAAAMMDD>.json`, named by the day the questions were written, with the prompts, the answers, `conversas` and `rotulos`, and without `resultado` and without `classificacao`; no label SHALL change after that commit
   - um rótulo de `rotulos` diferente do de `resposta_rotulos` → o teste falha
8. The file `medicoes/observacao-20261214.json` SHALL not change in this round
9. The tests of `tests/test_observacao.py` SHALL check each session file of `medicoes/` against its own composition: the one of 14/12 with 40 questions, 8 per sector and the quotas it had; the new one with criterion 1
   - um terceiro arquivo `observacao-*.json` sem composição declarada no teste → o teste falha

### S2: as rotas obtidas e os vereditos (P1)

As 80 perguntas passam pelo switch e cada uma ganha um veredito.

**Acceptance Criteria**

10. WHEN the session runs THEN each conversation SHALL go through the switch API, turn by turn, over a temporary database and with the gateway double of the tests; no paid model is called, and `data/switch.db` and `data-exemplo/` are not opened
11. WHEN `medicoes/observacao.py` receives a session whose sector is not one of the five of 14/12 THEN it SHALL send the conversation as a person of the cast the new database seeds and SHALL write the sector of the session in each line of `resultado`
    - rodar o script sobre o arquivo de 14/12 → as mesmas 40 rotas e os mesmos motivos que ele já guarda
12. The session file SHALL hold, for each question, the sector, the conversation, the turn, the text, the attachment, the expected route with its sentence, the obtained route with its motive, and one verdict among "igual", "rótulo descartado", "defeito de implementação" and "limite do desenho"
    - rodar o script de novo sobre o arquivo salvo → as mesmas rotas obtidas
    - depois da S2, um arquivo de sessão sem `resultado` → a suíte falha
13. IF the expected route differs from the obtained one and the expected route contradicts lines 186 to 190 of the PRD as written THEN the verdict SHALL be "rótulo descartado", with the line of the PRD it contradicts, and no case is created
    - rótulo "simples" numa pergunta com anexo → descartado (linha 190); rótulo "forte" com CNPJ formatado num turno anterior → descartado (linha 186)
14. IF the routes differ because the code does not do what its own rule says THEN the verdict SHALL be "defeito de implementação": a test that reproduces it is written first and fails, the code is corrected, and the case enters with `falha_conhecida` false and passes
    - IF the correction changes the route of any case from `E01` to `E37`, of any question from q01 to q20 or of any question of the session of 14/12 THEN the build SHALL stop and ask the author
15. IF the routes differ and the rule did what it was designed to do THEN the verdict SHALL be "limite do desenho", and `switch/router.py` SHALL not change
    - o assunto está só nos turnos anteriores e a pergunta curta cai na simples → limite do desenho (AD-108)
16. The `classificacao` of the session file SHALL give each difference between the simple and the strong route the verdict and one `razao`; two failures with the same obtained route, the same motive and the same reason SHALL carry the same `razao`, word for word, and a `razao` that is the cause of a case already in the panel SHALL name that case
    - uma falha por pedido com contexto em menos de 200 caracteres → a `razao` cita o E36

### S3: as falhas viram caso e o placar é refeito (P1)

Cada falha de verdade da sessão entra no painel, e a tela e os documentos mostram o mesmo número.

**Acceptance Criteria**

17. The file `evals/casos.jsonl` SHALL get one case for each failure of the session ("defeito de implementação" or "limite do desenho"), numbered from `E38` in the order of the session, whose turns are the conversation up to the question that failed, each with the route of its label as `rota_esperada`; `falha_conhecida` SHALL be true for "limite do desenho" and false for "defeito de implementação"; the lines of `E01` to `E37` SHALL not change
    - um turno anterior cujo rótulo foi descartado entra com a rota obtida
18. IF more than two failures of this session have the same cause (same obtained route, same motive and same `razao`) THEN only the first two in the order of the session SHALL become cases; the others stay in the session file and are counted in the sentence of the panel; the cases of the session of 14/12 SHALL not count against the two
    - três falhas com a causa do E36 nesta sessão → entram as duas primeiras, a terceira fica só no arquivo
19. IF more than 10 failures of the session would become cases THEN the build SHALL stop and ask the author which ones enter
20. IF no failure of the session becomes a case THEN `evals/casos.jsonl` SHALL not change, the "Registro de falhas observadas" SHALL get one row with the date, "nenhum" and "80 perguntas, nenhuma falha de rota", and the documents SHALL keep "31 de 37" and "15 de 37"
21. The `origem` of each case of the session SHALL name the date, the session file, the id of the question, the sector, the route the switch gave with its motive, that the question was written by an agent in the role of a collaborator, without knowing the rule, whether it is a limite do desenho or a defeito de implementação (with the test that covers the correction), and, when the cause is the one of a case already in the panel, that case
22. WHEN the administrator opens "Indicadores" THEN the card of quality SHALL show in `medido` the hits and the total that `run_casos` gives over `evals/casos.jsonl`, with the percentage, the `estado` "meta não atingida" while the hits are under 90% of the cases, and every case in the list; `tests/test_indicadores.py` SHALL fix those numbers and the set of cases that miss, which SHALL be exactly the ones marked `falha_conhecida`
23. The paragraph "Casos" of `docs/04-painel-de-evals.md` SHALL say how the second session was done (perguntas escritas por um agente no papel de colaborador, não por pessoas em uso; 80 perguntas; os cinco setores pelo nome; quantas falharam; quantos rótulos foram descartados; quantos defeitos de implementação; quantas viraram caso; quantas ficaram de fora pelo limite de duas por causa), SHALL name the session file, SHALL say which new cases repeat a cause already registered, and SHALL state the count of cases from observed failure against the 20 of the checklist; each new case SHALL be in the table "Casos" and in the "Registro de falhas observadas", with the date, what failed, the cause, the correction and the retest
24. The `README.md` (the row of the indicator table and the paragraph of "Falhas conhecidas e limites"), `docs/02-contrato-de-sucesso.md`, `docs/04-painel-de-evals.md`, `docs/Checklist de finalização · Chat corporativo com switch.md` and the v1.0 section of `CHANGELOG.md` SHALL show the score and the observed count that `evals/casos.jsonl` gives after the session, and each case marked `falha_conhecida` SHALL be named as such in "Falhas conhecidas e limites" of the README
    - um documento com "31 de 37" depois de um caso novo → `test_every_document_shows_the_score_the_cases_give` falha
25. The row "O painel de evals tem pelo menos 20 casos vindos de falhas observadas" of the Checklist SHALL give the count that the field `origem` gives and name the two sessions; IF the count is 20 or more THEN the situação SHALL be "cumprido"; IF it is under 20 THEN the situação SHALL be "não cumprido", with the sentence that o painel não inventa falha
    - 19 casos de falha observada com "cumprido" → o teste falha; 20 com "não cumprido" → o teste falha
26. The tests SHALL fail when: a case cites a session file and no line of that session points to it, or the reverse; a session has more than two cases of the same cause or more than 10 cases; a new case has no `origem` with the marks of criterion 21; the count written in a document differs from the one `evals/casos.jsonl` gives
27. WHEN the administrator opens "Indicadores" in the browser at 1440 px and at 390 px, in light and in dark THEN the screen SHALL show the final score and each new case in the list, with no horizontal scroll of the page
28. WHEN S3 ends THEN `python -m pytest` SHALL end with 0 failures, and `.specs/STATE.md` SHALL get one item with what was run, what was found and what was not verified

## Out of scope

| Excluded | Why |
| --- | --- |
| Chegar a 20 casos de falha observada | Autor, em 15/12/2026: "podemos chegar a 10 nao precisa de 20 nao". Entra o que a sessão achar, até 10, e os documentos dizem a contagem (AD-107, AD-110) |
| Mudar a regra das rotas para o placar subir | A regra não se reabre (`CLAUDE.md`, AD-107). Só defeito de implementação é consertado |
| Uma terceira sessão | Rodada própria, se o autor pedir |
| Criar os cinco setores novos no produto ou no produto de exemplo | Na sessão o setor é o de quem pergunta, escrito no arquivo; a rota não depende dele. Setor novo no produto é capacidade nova |
| Avaliar a resposta do modelo, e não só a rota | É o candidato C-002 do STATE, uma feature própria |
| Mexer na sessão de 14/12, no E36 ou no E37 | Critérios 8 e 17 |
| Reconstruir as imagens das portas 8000 e 8001 com os casos novos | Ato com o sim do autor, depois de a rodada entrar no `main` |
| Avançar o `main`, mover a tag `v1.0` e imprimir de novo o `docs/06-case.pdf` | Avançar o `main` e mover a tag pedem o sim do autor para o ato (AD-040, AD-102); o case não cita o placar |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Setores da sessão | Compras, Marketing, TI, Atendimento ao cliente e Controladoria, um cargo em cada | Autor: "Cinco setores novos (Recomendado)" | y |
| Tamanho e cotas | 80 perguntas, 16 por setor, com as cotas de 14/12 em dobro | Autor: "80 perguntas (Recomendado)" | y |
| Limite de dois casos da mesma causa | Conta dentro de cada sessão | Autor: "Por sessão (Recomendado)" | y |
| A meta da rodada | Não é chegar aos 20; entram até 10 casos novos, o que a sessão achar | Leitura de "podemos chegar a 10 nao precisa de 20 nao", junto com a AD-107 | n |
| O texto dos cinco cargos | O do critério 2 | Mesma forma do pedido de 14/12 ("cargo, que cuida de A, B e C"), com o dia a dia de cada cargo; escrito sem olhar a lista de palavras da regra | n |
| Ponto de partida | O `main` em `3dd2bdd`, não em `aaa7d66` | `3dd2bdd` é `aaa7d66` mais o item 150 do STATE; partir de `aaa7d66` repetiria o número do item | n |
| Onde a rodada corre | Worktree `../chat-switch-observacao-2`, branch `observacao-2` | A pasta principal está na `vitrine-camadas` com mudança sem commit | n |
| Quem envia cada conversa | Uma pessoa do elenco que o banco novo semeia, a mesma para todas as conversas de um setor | `decide(message, attachment_text, history)` não recebe pessoa nem setor | n |
| Data da sessão | O dia em que o subagente escrever as perguntas; dá o nome do arquivo e a data da `origem` | Como em 14/12 | n |
| Quem constrói e quem revisa | O build e o passe de correção numa sessão nova do Opus 5.5; o revisor é um subagente novo do Opus 5.5 | AD-004 e a orientação do autor de 08/12/2026 | y |
| Rota obtida sem modelo pago | API com banco temporário e o gateway dublê | A rota não depende da resposta do modelo | n |
| Tela no navegador na worktree | `npm ci` no `web/` da worktree e a API num banco temporário, numa porta livre; as portas 8000 e 8001 não são tocadas | A worktree não tem `node_modules` | n |
| CHANGELOG | Uma linha da sessão na seção v1.0; a data do título da seção não muda | A data da tag é a do fechamento (AD-102) | n |
| Números do registro | AD-110 e item 151, escritos na sessão do plano; o build segue do item 152; na junção com o `main` em `012de8a`, que já tinha um item 151, os da rodada passaram a 152 a 154; renumerados se o `main` andar antes da junção | Outra sessão pode usar os mesmos números (item 141) | n |

**Open questions:** none - all resolved or logged above.

## Differences from the source

| Source shows | Product shows | Confirmed |
| --- | --- | --- |
| "O painel de evals tem pelo menos 20 casos vindos de falhas observadas" | De 15 a 25 casos, o que as duas sessões derem; a linha do Checklist diz a contagem e só diz "cumprido" com 20 ou mais | y - AD-107 |

## Sources

- `docs/Aulao-Trabalho-Final-FDE.pdf`, na pasta principal e fora do git, lido em 14/12/2026 pela rodada `pendencias-aulao` - binding - o item "pelo menos 20 casos vindos de falhas observadas" da página 12
- `.specs/features/pendencias-aulao/plan.md`, S2 (critérios 8 a 22) - o modelo desta rodada
- `.specs/STATE.md`, AD-096, AD-107 e AD-108, itens 139 a 141 - o que é falha observada, como a sessão é feita e por que o E37 é limite do desenho
- `.prd/chat-corporativo-com-switch.md`, linhas 186 a 190 - o texto que o subagente dos rótulos recebe
- `medicoes/observacao-20261214.json` e `medicoes/observacao.py` - o pedido de 14/12, as chaves do arquivo e o script
- A rodada não muda tela: `web/` fica como está, por isso o plano não tem as seções de desenho de tela
