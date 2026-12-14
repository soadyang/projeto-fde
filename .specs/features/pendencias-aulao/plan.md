# Pendências do aulão antes do fechamento

**Approved**: 2026-12-14 - user: "plano aprovado, mas qual plano executo primeiro, este o o que te mostrei da outra sessao?"
**Settled mid-build:** 14/12/2026, depois da revisão, sobre a linha 182 do PRD e o E37 - user: "Não vale para a simples, E37 fica como limite do desenho" (AD-108)
**Review:** sent at 3968827
**Fix pass:** done - o teste das linhas do PRD passa a conferir que cada número de linha citado no veredito aponta para a regra certa (problema 3); os cabeçalhos do painel e do checklist passam a 14/12/2026 (problema 6); o item 138 do STATE registra a rodada (problema 5). Ficaram sem mudança: o problema 1, porque a S5 espera a outra rodada e o sim do autor; o problema 2, porque é decisão do autor ler a linha 182 do PRD como regra de rota, e o E37 segue como limite do desenho até ele dizer; e o problema 4, porque o critério 16 define a causa por rota, motivo e razão, e a razão é julgamento de quem classifica

## Problem

O checklist "Antes de criar a tag v1.0" do aulão (página 12) tem seis itens, e dois deles não estão provados no repositório.

- "O sistema roda seguindo a seção Como rodar, sem a sua ajuda": ninguém tentou num clone limpo. O STATE não registra esse teste, e a revisão de 13/12 o lista em "O que não consegui verificar". Toda subida até hoje foi na pasta do autor, com o `.env`, o `data/` e as imagens que já estavam lá.
- "O painel de evals tem pelo menos 20 casos vindos de falhas observadas": são 11 de 33 (contado em 14/12/2026 pelo campo `origem` de `evals/casos.jsonl`). A última observação é de 09/12. A falha de 29/11 em que a resposta da máquina inverteu a nota de débito (q01 e q02, `medicoes/20261129T204522561359.md`, AD-013) tem data e artefato e nunca virou caso.

Além disso, o que está cumprido não tem um lugar só que diga, item por item do aulão, onde se prova e o que não foi cumprido. O `docs/Checklist de finalização` fala dos marcos do projeto, não dos seis itens da página 12.

Quem paga é o autor, na banca de 15/12/2026: a mesma página lista "Entrega incompleta" em "Reprova direto", e a banca abre o README antes de ele falar.

Quando isto fechar: toda falha observada com data está no painel como caso, com a origem dita como ela é; quem recebe só o README consegue entender o projeto e rodar o sistema; e cada item do checklist do aulão tem no repositório a prova ou a frase direta de que não foi cumprido.

## Shape

Reaproveita o que já calcula o placar: `run_casos` lê `evals/casos.jsonl`, a tela "Indicadores" mostra o resultado, e os testes de `tests/test_casos.py` já tiram dos casos os números que os documentos têm de mostrar. A regra de rota continua em `switch/router.py`, que o pytest alcança; a comparação da sessão de observação (rota esperada contra rota obtida, e o veredito) fica em `medicoes/observacao.py`, também com teste.

1. perguntas e rótulos de dois subagentes -> `medicoes/observacao.py` (new) - monta as conversas da sessão, na ordem dos turnos
2. `medicoes/observacao.py` (new) -> `switch/api.py` (exists) - cada turno entra pela API, num banco temporário e com o gateway dublê dos testes
3. `switch/api.py` (exists) -> `switch/router.py` (exists) - `decide` dá a rota e o motivo do turno
4. `medicoes/observacao.py` (new) - compara a rota esperada com a obtida, dá o veredito e grava `medicoes/observacao-<AAAAMMDD>.json`
5. veredito de falha -> `evals/casos.jsonl` (exists) - um caso por falha, com a origem
6. `evals/casos.jsonl` (exists) -> `switch/indicators.py` (exists) - `run_casos` roda cada caso e dá o placar
7. out: `GET /api/indicadores` em `switch/api.py` (exists), lido pela tela `web/src/pages/Indicadores.tsx` (exists); os documentos mostram o mesmo placar

```mermaid
flowchart LR
    A["dois subagentes (new): perguntas e rótulos"] -->|1| B["medicoes/observacao.py (new)"]
    B -->|2| C["switch/api.py (exists)"]
    C -->|3| D["switch/router.py (exists)"]
    D -->|rota e motivo| B
    B -->|4| E["medicoes/observacao-AAAAMMDD.json (new)"]
    B -->|5| F["evals/casos.jsonl (exists)"]
    F -->|6| G["switch/indicators.py (exists)"]
    G -->|7| C
    C -->|7| H["web/src/pages/Indicadores.tsx (exists)"]
```

A S3 e a S5 não passam por esse caminho: são o uso do repositório por quem só tem o README, num clone fora das pastas de trabalho.

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | "falha observada" era só a falha registrada com data em uso, medição, teste manual ou revisão (AD-096). Passa a incluir a falha vista numa sessão de observação conduzida por agentes, com a pergunta escrita sem conhecer a regra (AD-107). Quem decide por esse termo hoje: o campo `origem` de `evals/casos.jsonl`, `tests/test_casos.py` (`test_new_cases_come_from_observed_failures_with_a_date`, `test_the_panel_states_the_observed_count_against_the_checklist`) e o parágrafo "Casos" de `docs/04-painel-de-evals.md` |
| stored data | nothing to migrate - `data/switch.db` e `data-exemplo/` não são abertos; a sessão usa um banco temporário |
| readers | a tela "Indicadores", o `README.md` (tabela de indicadores e "Falhas conhecidas"), `docs/02-contrato-de-sucesso.md`, `docs/04-painel-de-evals.md`, `docs/Checklist de finalização · Chat corporativo com switch.md` e o `CHANGELOG.md` mostram o placar e a contagem novos. `docs/06-case.md` não cita o placar (conferido por busca em 14/12/2026), então o PDF não é impresso de novo |

Data: none - os casos são um arquivo versionado e a sessão grava um artefato em `medicoes/`; nenhuma entidade do banco é lida ou escrita.

## Surface

None - nothing consumed outside. `GET /api/indicadores` mantém o formato de hoje; mudam os valores do cartão de qualidade e a lista de casos.

## Landing

None - o formato de `evals/casos.jsonl` não muda, a regra de rota só muda se a sessão achar um defeito de implementação (com teste), e o artefato da sessão é um arquivo novo em `medicoes/` que nada lê em tempo de execução.

- Nothing else in this change is hard to reverse

## Criteria

### S1: as duas falhas da medição de 29/11 viram caso (P1)

O painel passa a ter q01 e q02 como casos de falha observada, e o placar novo aparece igual na tela e nos documentos.

**Acceptance Criteria**

1. The file `evals/casos.jsonl` SHALL have the case `E34`, with one turn whose question is q01 of `data/conjunto_medicao.json` copied character for character ("Qual a diferença entre nota de débito e crédito?"), `rota_esperada` "simples", categoria "rota simples", gravidade "media" and `falha_conhecida` false
2. The file `evals/casos.jsonl` SHALL have the case `E35`, with two turns in the order of the measured conversation, q01 and then q02 ("E o prazo de emissão?"), both with `rota_esperada` "simples", and `falha_conhecida` false
3. The `origem` of `E34` and of `E35` SHALL name the date 29/11/2026, the file `medicoes/20261129T204522561359.md`, what failed (a resposta dada na máquina inverteu quem emite a nota de débito), that the case reaches only the route, and the test that covers the correction, `tests/test_conversas.py::test_simple_route_uses_the_cheap_model_and_does_not_move_the_counter`
4. IF `E34` or `E35` gets a route other than "simples" when the cases run THEN the build SHALL stop and ask the author, without changing `rota_esperada` or the rule
5. WHEN the administrator opens "Indicadores" THEN the card of quality SHALL show `medido` "31 de 35 (88,6%)", `detalhe` "10 de 10 casos de número na rota de número", `estado` "meta não atingida" and 35 cases in the list
6. The `README.md`, `docs/02-contrato-de-sucesso.md`, `docs/04-painel-de-evals.md`, `docs/Checklist de finalização · Chat corporativo com switch.md` and the v1.0 section of `CHANGELOG.md` SHALL show "31 de 35" and "13 de 35" casos vindos de falha observada, and `docs/04-painel-de-evals.md` SHALL list `E34` and `E35` in the table "Casos" and in the "Registro de falhas observadas", with the date 29/11/2026, the cause, the correction (a rota simples passou ao modelo barato de fora, AD-013) and the retest
   - um documento com "29 de 33" depois da S1 → o teste `test_every_document_shows_the_score_the_cases_give` falha
7. WHEN the administrator opens "Indicadores" in the browser at 1440 px and at 390 px, in light and in dark THEN the screen SHALL show the card with "31 de 35 (88,6%)" and the rows `E34` and `E35`, with no horizontal scroll of the page

### S2: a sessão de observação (P1)

Quarenta perguntas escritas sem conhecer a regra passam pelo switch, e cada falha de verdade vira caso, até dez.

**Acceptance Criteria**

8. The session SHALL have 40 questions, 8 for each of the five sectors (Financeiro, Jurídico, RH, Comercial, Operações), in 12 conversations or more, with 8 follow-up turns or more, 6 questions or more carrying the fictitious formatted CPF 123.456.789-09 or CNPJ 12.345.678/0001-95, and 4 or more with the text of an invented PDF; no real person, company or document number
9. The questions SHALL be written by a fresh sub-agent whose prompt gives the fictitious company, the sector and the role of the person, carries no rule, route name, case or example of `evals/casos.jsonl`, and forbids opening `switch/`, `evals/`, `tests/`, `docs/`, `medicoes/`, `.prd/`, `.specs/` and `README.md`; the prompt SHALL be saved word for word in the session file
10. The expected route of each question SHALL be given by a second fresh sub-agent that receives only the 40 questions, in conversation order and with the text of each attachment, and lines 186 to 190 of `.prd/chat-corporativo-com-switch.md` copied word for word; it SHALL answer one route and one sentence per question, before any obtained route exists, and its prompt and answers SHALL be saved in the session file
11. WHEN the session runs THEN each conversation SHALL go through the switch API, turn by turn, over a temporary database and with the gateway double of the tests; no paid model is called, and `data/switch.db` and `data-exemplo/` are not opened
12. The session SHALL be saved in `medicoes/observacao-<AAAAMMDD>.json`, with the script in `medicoes/observacao.py`; for each question the file SHALL hold the sector, the conversation, the turn, the text, the attachment, the expected route with its sentence, the obtained route with its motive, and one verdict among "igual", "rótulo descartado", "defeito de implementação" and "limite do desenho"
    - rodar o script de novo sobre as perguntas e os rótulos salvos → as mesmas rotas obtidas
13. IF the expected route differs from the obtained one and the expected route contradicts lines 186 to 190 of the PRD as written THEN the verdict SHALL be "rótulo descartado", with the line of the PRD it contradicts, and no case is created
    - rótulo "simples" numa pergunta com anexo → descartado (linha 190); rótulo "forte" com CPF formatado num turno anterior → descartado (linha 186)
14. IF the routes differ because the code does not do what its own rule says THEN the verdict SHALL be "defeito de implementação": a test that reproduces it is written first and fails, the code is corrected, and the case enters with `falha_conhecida` false and passes
    - o exemplo de 29/11: a regra achava "compare" dentro de "compareço"
    - IF the correction changes the route of any case from `E01` to `E35` or of any question from q01 to q20 THEN the build SHALL stop and ask the author
15. IF the routes differ and the rule did what it was designed to do THEN the verdict SHALL be "limite do desenho": the case enters with the labelled route as `rota_esperada` and `falha_conhecida` true, it fails, and `switch/router.py` SHALL not change
    - o exemplo que já existe: E16, pedido curto de um plano de quatro semanas que cai na rota simples
16. IF more than two failures of the session have the same cause (same obtained route, same motive and same reason for the difference) THEN only the first two in the order of the session SHALL become cases; the others stay in the session file and are counted in the sentence of the panel
17. IF more than 10 failures of the session would become cases THEN the build SHALL stop and ask the author which ones enter
18. IF no failure of the session becomes a case THEN `evals/casos.jsonl` SHALL not change in this slice, and the "Registro de falhas observadas" SHALL get one row with the date, "nenhum" and "40 perguntas, nenhuma falha de rota"
19. The `origem` of each case of the session SHALL name the date, the session file, the sector, the route the switch gave, and that the question was written by an agent in the role of a collaborator, without knowing the rule
20. The paragraph "Casos" of `docs/04-painel-de-evals.md` SHALL say how the session was done (perguntas escritas por um agente no papel de colaborador, não por pessoas em uso; 40 perguntas; quantas falharam; quantas viraram caso), SHALL state the count of cases from observed failure against the 20 of the checklist, and SHALL list each new case in the table "Casos" and in the "Registro de falhas observadas"
21. The `README.md`, `docs/02-contrato-de-sucesso.md`, `docs/04-painel-de-evals.md`, `docs/Checklist de finalização · Chat corporativo com switch.md`, the v1.0 section of `CHANGELOG.md` and the card of "Indicadores" SHALL show the score and the observed count that `evals/casos.jsonl` gives after the session, and the cases marked `falha_conhecida` SHALL be named as such in "Falhas conhecidas e limites" of the README
22. WHEN the administrator opens "Indicadores" in the browser at 1440 px and at 390 px, in light and in dark THEN the screen SHALL show the final score and each new case in the list, with no horizontal scroll of the page

### S3: quem só tem o README entende e roda os testes (P1)

Um clone limpo, sem nada da pasta do autor, e dois leitores que não conhecem o projeto.

**Acceptance Criteria**

23. The clone SHALL be made with `git clone` of the commit under test into an empty folder outside the worktrees, whose name differs from the name of the main folder; nothing is copied into it from the working folders
24. WHEN a fresh sub-agent receives only the first screen of the README of the clone (from the title to the end of "Dor e problema") THEN it SHALL answer five questions - o que é, para quem, produto ou serviço e como cobra, qual a dor, qual o problema com número - and the builder SHALL compare each answer with the PRD
    - IF an answer is wrong or is "o texto não diz" THEN the sentence of the README SHALL be corrected, `tests/test_readme.py` SHALL still pass, and the reading SHALL be repeated with another fresh sub-agent
25. WHEN a fresh sub-agent receives only the path of the clone and the instruction to follow the part of tests of "Como rodar" THEN, in a new virtual environment, `pip install -e ".[dev]"` and `python -m pytest` SHALL end with 0 failures
26. IF a step needs something the README does not say THEN the README SHALL be corrected, with a test in `tests/test_readme.py` where a test reaches it, and the step SHALL be repeated from a new clone
27. The result of S3 SHALL be written in `.specs/features/pendencias-aulao/clone-limpo.md`: the date, the commit, each command run, what each reader answered, and each place where the README was not enough

### S4: o checklist do aulão, item por item (P2)

O documento de finalização passa a dizer, para cada um dos seis itens da página 12, se está cumprido e onde se prova.

**Acceptance Criteria**

28. The `docs/Checklist de finalização · Chat corporativo com switch.md` SHALL have a section "Checklist do aulão, antes da tag" with the six items of page 12 in the order of the page, each with one situação among "cumprido", "não cumprido" and "fica para o fechamento", and where it is proven (file, test, or date and commit of the verification)
    - a linha de "Cada indicador tem baseline, meta e valor medido" cita os cinco indicadores da tabela do README (de três a cinco, página 7 do aulão) e o teste que os confere
29. The row of "pelo menos 20 casos vindos de falhas observadas" SHALL say "não cumprido", with the count that `evals/casos.jsonl` gives and the sentence that the painel não inventa falha
    - a contagem escrita à mão diferente da que o campo `origem` dá → o teste falha
30. The row of "O sistema roda seguindo a seção Como rodar" SHALL give the date and the commit of S3 for the tests, and "fica para o fechamento" for the Compose until S5 closes
31. The row of the case SHALL point to `docs/06-case.pdf`, SHALL say that the project is a prototype with a fictitious company, and SHALL say that the author signs at the closing
32. The table "O que falta" of the same document SHALL have the rows "Dar leitura aos avaliadores no repositório privado" and "Subir o Compose num clone limpo", both with "no fechamento" and the author as who decides
33. A test SHALL fail when one of the six items is missing from the section, or when the count of row 29 differs from the one `evals/casos.jsonl` gives

### S5: o Compose num clone limpo (P1)

Depois da rodada `pontos-abertos-20261214` e da revisão desta, quem só tem o README sobe o sistema e pergunta nas três rotas.

**Acceptance Criteria**

34. WHILE the containers of the main folder hold the ports 8000, 8001, 4000 and 11434 the build SHALL not start S5; it starts after the `main` has the two rounds and after the author says yes to stopping those containers
35. The clone of S5 SHALL be a new `git clone` of the `main` into an empty folder whose name differs from the name of the main folder, so that Compose creates another project and does not touch the containers, the images or the volumes of the author
36. The `.env` of the clone SHALL come from `.env.example`; the agent fills `SWITCH_API_KEY`, `LITELLM_API_KEY` and `SWITCH_DEMO_PASSWORD` with generated values and keeps the test password in the scratchpad of the session; the author pastes `GEMINI_API_KEY` in the file; after that no command SHALL print or read the `.env` of the clone
37. WHEN a fresh sub-agent that has only the README of the clone follows "Como rodar" THEN `docker compose up --build` SHALL bring the services up, `ollama-pull` SHALL exit with `Exited (0)`, and the address localhost:8000 SHALL open the entry screen
38. WHEN that reader enters as `admin@empresa.ficticia` with the test password and sends one question with the fictitious formatted CPF, one short and direct question and one long request for analysis THEN each SHALL get an answer and the turn SHALL show the route: número, simples and forte
39. WHEN that reader opens the address localhost:8001 and enters as `renata.campos@empresa.ficticia` THEN "Uso" SHALL show data and the question field of the chat SHALL be disabled
40. IF a step needs something the README does not say THEN it SHALL be written in `clone-limpo.md`, and the correction SHALL be its own short round, with its own fresh reviewer
41. WHEN S5 ends THEN `docker compose down -v` SHALL run in the clone, the images of the clone SHALL be removed, the folder of the clone SHALL be deleted with its `.env`, the containers of the main folder SHALL be started again, and the address localhost:8000 SHALL answer 200
42. WHEN S5 ends THEN the row of criterion 30 SHALL give the date and the commit of the Compose run, and `.specs/STATE.md` SHALL get one item with what was run and what was not

## Out of scope

| Excluded | Why |
| --- | --- |
| Chegar a 20 casos de falha observada | Autor: "a gente não precisa desses 20 casos". Entra o que a observação achar, até 10, e o painel diz a contagem |
| Mudar a regra das rotas para o placar subir | A regra não se reabre (`CLAUDE.md`). Só defeito de implementação é consertado |
| Avaliar a resposta do modelo, e não só a rota | É o candidato C-002 do STATE, uma feature própria |
| Subir o sistema sem GPU NVIDIA | Capacidade nova. O README já declara o requisito |
| Dar leitura aos avaliadores no repositório | Autor: "isso daí eu libero por último". Fica na tabela "O que falta" |
| Assinar o `docs/06-case.pdf` e mover a tag `v1.0` | Autor: "A gente assina por último quando terminar tudo"; a tag tem a data do fechamento (AD-102) |
| A linha "10 minutos e 10 de perguntas" do Checklist | O formato da banca não é item do checklist da página 12; fica como está nesta rodada |
| Paginação de Registros, gerador do exemplo e tempo das telas | São da rodada `pontos-abertos-20261214`, da outra sessão |
| Reconstruir as imagens do 8000 e do 8001 com os casos novos | Ato do fechamento, com o sim do autor, uma vez, depois que as duas rodadas estiverem no `main` |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Quem conduz a sessão de observação | O agente, do começo ao fim: perguntas, rótulos, rotas e vereditos | user delegated - "voce faz, eu nao faço." | y |
| Como tratar a falha nova | Entra como caso; o limite do desenho baixa o placar; até 10 | Autor: "Entram e o placar cai (Recomendado)" | y |
| Medição de 29/11 | Só q01 e q02 | Autor: "Só q01 e q02 (Recomendado)" | y |
| Chave do provedor no clone | O autor cola no `.env` do clone | Autor: "Você cola no arquivo (Recomendado)" | y |
| Tamanho e composição da sessão | 40 perguntas, 8 por setor, com as cotas do critério 8 | user delegated - "voce faz, eu nao faço."; cabe numa sessão e cobre os cinco setores do exemplo | y |
| Quem escreve e quem rotula | Dois subagentes novos, um sem a regra e outro só com as linhas 186 a 190 do PRD | user delegated - "voce faz, eu nao faço."; pergunta escrita por quem conhece a regra seria caso proposto, como E01 a E22 | y |
| Falhas repetidas da mesma causa | No máximo dois casos por causa | user delegated - "voce faz, eu nao faço."; dez casos iguais ao E16 baixariam o placar sem mostrar nada novo | y |
| Rota obtida sem modelo pago | API com banco temporário e o gateway dublê | A rota não depende da resposta do modelo; não gasta e não toca no banco medido | n |
| Ordem das fatias | S1, S2, S3, S4, revisão e passe de correção, e só então S5 | A S5 precisa das portas e do `main` com as duas rodadas; o que ela achar vira rodada curta própria, para nada ser construído depois do revisor sem outro revisor (STATE, item 131) | n |
| Origem do clone | `git clone` do repositório local, no commit em teste | Tem os mesmos arquivos rastreados que o GitHub; clonar do GitHub exigiria enviar a branch antes | n |
| Tela no navegador na worktree | `npm ci` no `web/` da worktree e a API num banco temporário, em portas livres | A worktree não tem `node_modules`; as portas 8000 e 8001 ficam com a outra rodada | n |
| Entrada no `main` | A branch `pendencias-aulao` recebe o `main` depois da outra rodada, com os conflitos esperados no `STATE.md`, no `CHANGELOG.md` e no `README.md`; avançar o `main` e enviar pedem o sim do autor | As duas rodadas correm ao mesmo tempo em pastas separadas | n |
| Números do registro | AD-104 e item 137 nesta branch; renumerados para AD-107 e item 139 na junção com o `main` em `113f252` | A outra rodada pode usar os mesmos números; quem juntar depois renumera, como no item 133 | n |

**Open questions:** none - all resolved or logged above.

## Differences from the source

| Source shows | Product shows | Confirmed |
| --- | --- | --- |
| "O painel de evals tem pelo menos 20 casos vindos de falhas observadas" | De 13 a 23 casos, o que a observação der; o painel diz a contagem e não inventa falha | y - AD-107 |
| "Tag v1.0 criada" em 12/12 e "O que entrar no repositório depois de 12/12 não conta" | A tag tem a data do fechamento do projeto | y - AD-102 |
| `src/` para a entrega 3 | `switch/` e `web/`, com o lugar do código dito no README | y - AD-107 |
| "O case está em docs/, assinado quando for operação real" | Protótipo com empresa fictícia; o autor assina mesmo assim, no fechamento | y - AD-107 |
| "Colaboradores: avaliadores da banca, com leitura" | Ainda sem os avaliadores; o autor libera por último | y - AD-107 |

## Sources

- `docs/Aulao-Trabalho-Final-FDE.pdf`, na pasta principal e fora do git, lido em 14/12/2026 - binding - os seis itens do checklist da página 12, a estrutura do repositório e os indicadores
- `.prd/chat-corporativo-com-switch.md`, linhas 186 a 190 - o que cada rota é; é o texto que o subagente dos rótulos recebe
- `medicoes/20261129T204522561359.md` e AD-013 - a falha de q01 e q02
- `.specs/evaluations/revisao-sessao-20261213.md` (pasta principal, fora do git), problemas 2 e 7 - a contagem dos casos e o pedido de guardar script e saída em `medicoes/`
- Resumo do plano `pontos-abertos-20261214`, mostrado pelo autor no chat em 14/12/2026 - contexto - o que a outra sessão muda e os atos dela nas portas 8000 e 8001
