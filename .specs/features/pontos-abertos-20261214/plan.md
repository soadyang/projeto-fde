# Pontos abertos de 14/12: Registros paginado, conversas com tema e a conferência no navegador

**Approved**: 2026-12-14 - user: "plano aprovado, me forneça o prompt para nova sessao"
**Settled mid-build:** 2026-12-14, depois da S4, autor: "(b). Deixe a reconstrução das imagens e os critérios 37 a 43 para quando as duas rodadas estiverem no main." E depois dos tempos do 8001 (STATE 142 e 143): "pode fazer nesta rodada a mudança do 8001 para volume do Docker, com o teste junto. Atualize também o README onde ele diz que o exemplo fica na pasta data-exemplo/, porque a S5 da pendencias-aulao segue só o README num clone limpo. Como a mudança vem depois da revisão desta rodada, passe ela por um revisor novo, só sobre essa mudança, antes de avançar o main." (AD-109)
**Review:** sent at 67b273b; a mudança do volume do 8001 (AD-109), só ela, sent at af170a6
**Fix pass:** done - review.md achados 1 e 2 anotados em Differences; 3 e 4 levados ao autor; 5 e 6 sem mudança (pasta captures nunca existiu; .mcp.json e evaluations fora da rodada); mudança do volume (review-volume.md): achado 1, o teste do README passa a conferir a frase do volume e os três comandos na ordem; achado 2, gerar de novo apaga o banco dentro do volume do próprio clone, sem nomear o volume; 3 a 5 informativos, sem mudança no código

## Problem

A rodada `revisao-3-8-10` fechou com três pontos abertos (STATE, itens 133 a 136), e o autor quer os três resolvidos antes da banca.

O primeiro é de tempo. No 8001, "Registros" de um mês passado inteiro baixa 4,3 MB (5.943 eventos em novembro) para mostrar 20 linhas, e só a API leva de 1,67 a 1,80 s no contêiner (item 135); com o desenho da tela, passa de 2 s. "Uso" do mesmo mês baixa 3,4 MB, dos quais 35 kB são o que a tela desenha: o resto é a lista de eventos, que a tela nova não lê. O critério de 2 s da rodada anterior cobria só o mês corrente, que em 15/12 tem metade do volume. Quem paga é o autor, na banca, ao trocar o mês no seletor.

O segundo é de conteúdo. No exemplo, cada turno de uma conversa é sorteado à parte: uma conversa do Financeiro começa em "Monte um relatório curto do fechamento" e segue com "Qual o prazo para lançar uma nota fiscal de fornecedor no mês?" (achado 6 da revisão). O título, que é a primeira pergunta, se repete: cada setor tem uns 15, e uma pessoa do Financeiro tem cerca de 375 conversas. A saída do modelo forte ficou em uns 1.095 tokens por turno, contra "uns 800" do pedido (achado 5).

O terceiro é de prova. Depois das imagens novas, as telas do 8000 e do 8001 não foram usadas no navegador, porque a entrada pede a senha do `.env`, que o agente não lê. O que se sabe delas vem de teste e de script de API.

Medido em 14/12/2026 num banco de exemplo gerado em pasta temporária (TestClient, na máquina): `/api/registros?month=2026-11` 4,32 MB em 0,43 a 0,46 s; `/api/uso?month=2026-11` 3,41 MB em 0,41 a 0,47 s; `/api/indicadores?month=2026-11` 0,01 MB em 0,21 a 0,27 s; `/api/uso/serie?periodo=ano` em 0,67 a 0,73 s; `/api/indicadores/serie?periodo=mes` em 0,50 a 0,53 s. Sem a lista, a resposta de Registros tem 17,5 kB mais 15 kB das 20 linhas.

Quando isto sair, o autor troca o mês em "Uso" e em "Registros" do 8001 e a tela abre em até 2 s, com a tabela pedindo uma página por vez e os mesmos números de turnos nas três telas. Abre uma conversa do exemplo e lê um assunto só, do começo ao fim. E as telas do 8000 e do 8001 foram usadas no navegador, com ele digitando a senha.

## Shape

Reaproveita `usage.present_registros`, que já recorta por pessoa, tipo, rota e modelo e conta o `summary`, e `usage.report`, que já soma tokens e custo como `company`; reaproveita `switch.exemplo.gerar`, com a mesma semente, as mesmas 40 pessoas, as mesmas situações, `decide` para a rota e `cost_usd` para o custo. O corte da página, o `total` e os `totais` ficam em `switch/usage.py`, a leitura de `page` e de `events` em `switch/api.py`, os tokens e a montagem da conversa em `switch/exemplo.py`, e os temas em `switch/temas/` (um arquivo por setor, AD-105): o `python -m pytest` chega a eles por `tests/test_registros*.py`, `tests/test_usage.py`, `tests/test_cotacao.py` e `tests/test_exemplo*.py`.

1. A pessoa escolhe o mês, um filtro ou uma página em `web/src/pages/Registros.tsx` (exists) -> `api.registros` em `web/src/api.ts` (exists) pede `GET /api/registros` com os filtros de hoje e `page=<n>` (door 1).
2. `switch.api._registros` (exists): sessão, mês e filtros como hoje; lê `page` e recusa o que não é inteiro a partir de 1.
3. `Store.snapshot`, `usage.scope_snapshot` e `usage.report` (exists): os eventos do mês no alcance de quem pede, como hoje.
4. `usage.present_registros` (exists): recorta por pessoa e conta `summary`, `empty` e `totais`; recorta por tipo, rota e modelo e conta `total`; só então corta a página para `events`.
5. `series.registros_por_dia` (exists): o gráfico sai da lista filtrada inteira, antes do corte da página.
6. out: a página, `total` e `totais`; a `Table` desenha as 20 linhas e a paginação com `total`.
7. `api.uso` em `web/src/api.ts` (exists) pede `GET /api/uso` com `events=0` (door 2) -> `switch.api._usage` (exists) devolve o mesmo corpo sem `events`; a página da V1 (`switch/page.py`, exists) pede sem o parâmetro e recebe a lista.
8. `switch.exemplo` (exists): o conteúdo passa a ser por tema, em `switch/temas/` (new, AD-105); `gerar` monta cada conversa de um tema só e sorteia a saída forte perto de 800; `switch.router.decide` e `switch.pricing.cost_usd` (exists) dão rota e custo; persiste em `exemplo.db`, que `switch.api` (exists) lê como hoje.

```mermaid
sequenceDiagram
    participant T as web Registros.tsx e api.ts
    participant A as switch.api._registros
    participant S as Store.snapshot e usage.report
    participant P as usage.present_registros
    participant D as series.registros_por_dia
    T->>A: 1. GET /api/registros com os filtros e `page=<n>`
    A->>A: 2. page inteiro a partir de 1, senão 422
    A->>S: 3. eventos do mês no alcance
    S-->>P: 4. summary, empty, totais, total, corte da página
    P->>D: 5. lista filtrada inteira
    D-->>T: 6. events da página, total, totais, por_dia
```

```mermaid
flowchart LR
    U["7. web api.uso (exists)"] -- "events=0" --> V["switch.api._usage (exists)"]
    W["switch/page.py, V1 (exists)"] -- "sem o parâmetro" --> V
    V -- "sem events" --> U
    V -- "com events" --> W
    G["8. switch.exemplo e switch/temas (new)"] --> H["gerar, switch.router.decide, switch.pricing.cost_usd (exists)"]
    H --> I["exemplo.db"]
    I --> J["switch.api (exists)"]
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | Em `GET /api/registros` com `page`, `events` passa a ser a página, não o mês; o mês inteiro fica em `total`, `summary`, `totais` e `por_dia`. Quem decide por `events` hoje: `web/src/pages/Registros.tsx` (pagina no navegador e mostra "Nenhum registro com este filtro." quando a lista vem vazia), que muda; a página da V1 (`switch/page.py:956,998`) e os testes de hoje, que pedem sem `page` e não mudam. "Conversa do exemplo" passa a ter um tema; "pergunta do setor" passa a ser abertura, continuação ou fecho de um tema |
| stored data | Banco medido: nada. Banco de exemplo: nada a migrar; o `data-exemplo/exemplo.db` do autor só muda se for apagado antes da subida, o que espera o sim dele |
| readers | "Registros" pede página. "Uso" e "Limites" (`web/src/pages/Uso.tsx:335`, `Limites.tsx:661,668`) recebem o uso sem `events`. No 8001, depois do banco novo: a lista de conversas, a busca, "Equipe", "Ranking" por rota e motivo, "Uso", "Registros" e "Indicadores". A página da V1 do 8000 lê o mesmo de hoje |
| docs | `CHANGELOG.md` (seção v1.0), o docstring de `switch/exemplo.py`, e três ADs novas no STATE: a AD-104 detalha a AD-044 (a página), a AD-106 registra `events=0` em `/api/uso` e a AD-105 detalha a AD-103 (os números do exemplo deixam de ser US$ 118 a 124 e 1.100 de saída) |

```mermaid
erDiagram
    users ||--o{ conversations : "escreve"
    conversations ||--o{ turns : "tem"
    conversations ||--o{ attachments : "guarda"
    turns ||--|| usage_events : "gera"
    users ||--o{ usage_events : "gasta"
    sectors ||--o{ users : "agrupa"
```

New: nada. As tabelas e as colunas são as mesmas; o banco de exemplo é gerado de novo com outras linhas.

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `GET /api/registros` | os de hoje (`month`, `event_type`, `route`, `pessoa`, `modelo`) e `page` (opcional, inteiro a partir de 1) | sem `page`: o corpo de hoje, sem campo novo. Com `page`: o corpo de hoje com `events` cortado na página, mais `page`, `page_size` (20), `total` e `totais` | `200`; `422` `{"detail": "Página inválida."}`; os `422` de hoje para mês, tipo, rota e modelo; `401` sem sessão | quem tem sessão, no alcance de hoje: administrador a empresa, gestor o setor, colaborador o próprio; sem sessão, `401` |
| `GET /api/uso` | os de hoje (`month`, `machine_monthly_usd`) e `events` (opcional, `0` ou `1`) | sem `events` ou com `1`: o corpo de hoje. Com `0`: o corpo de hoje sem a chave `events` | `200`; `422` `{"detail": "Valor inválido para events."}`; os `422` de hoje; `401` sem sessão | quem tem sessão, no alcance de hoje; sem sessão, `401` |

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. A página de `GET /api/registros`, que a tela nova consome | `GET /api/registros?month=2026-11&route=forte&page=2` -> `{..., "events": [<até 20 linhas, no formato de hoje>], "page": 2, "page_size": 20, "total": 3422, "totais": {"tokens": <int>, "cost_usd": "126.571443", "cost_label": "<format_usd>", "turns": {"numero": 164, "simples": 2357, "forte": 3422}}, "summary": {...}, "empty": false, "por_dia": [...]}`. `totais` tem o formato de `company` em `/api/uso` e soma os turnos que `summary.turn` conta. Sem `page`, a resposta é a de hoje, campo por campo | Cursor (`after=<id>`): a paginação da `Table` pula para a página N e mostra o total, e cursor só anda de vizinha em vizinha. Paginar sempre, com `page=1` por padrão: a página da V1 do 8000 e cerca de 60 afirmações dos testes leem `events` como o mês inteiro. `page_size` no pedido: mais uma entrada para recusar, e a tela usa 20 fixos desde a S1 do registro |
| 2. `events=0` em `GET /api/uso` | `GET /api/uso?month=2026-11&events=0` -> o corpo de hoje sem a chave `events`. Sem o parâmetro, ou com `events=1`, o corpo de hoje | Tirar `events` de `/api/uso` de vez: a página da V1 (`switch/page.py:146,267,550,779`) desenha os registros dela a partir dessa lista e continua de pé até as telas novas a cobrirem (`CLAUDE.md`). Rota nova `/api/uso/resumo`: repete a rota e o alcance por perfil em dois lugares |

- Um índice a mais no banco de exemplo, se o critério 33 precisar, não é porta: só o gerador o cria, como o `turns_conversation` da AD-103, e some apagando o `exemplo.db`.
- Nothing else in this change is hard to reverse

## Criteria

"Gerado" quer dizer gerado com a data que a suíte fixa, `HOJE = 30/11/2026`: a janela vai de `2024-12` a `2026-11`, e os três últimos meses completos são agosto, setembro e outubro de 2026. "Mês inteiro" é um mês com todos os dias passados: em 30/11/2026, `2026-10` e o próprio `2026-11`; no banco do dia (14 ou 15/12/2026), `2026-11`. "Os critérios antigos" são os do plano `revisao-3-8-10`, citados pelo número de lá.

### S1: Registros de um mês inteiro, uma página por vez (P1)

A administradora troca o mês em "Registros" e a tabela mostra 20 linhas de 5.943, pedindo cada página ao `switch`.

**Acceptance Criteria**

1. WHEN quem tem sessão pede `GET /api/registros` com `page=<n>`, inteiro a partir de 1 THEN o `switch` SHALL devolver em `events` só as linhas de posição (n-1)×20+1 a n×20 da lista filtrada, na ordem de hoje (a mais recente primeiro), AND `page` igual a n, `page_size` igual a 20 e `total` igual ao tamanho da lista filtrada
   - novembro de 2026 no exemplo, administradora, sem filtro: `page=1` -> 20 linhas e `total` igual a `summary.total`; a última página -> o resto; a página seguinte à última -> `200`, `events` vazio e o mesmo `total`
   - o caso forte: as páginas de 1 à última, uma depois da outra, dão os mesmos `id`, na mesma ordem, que `events` do pedido sem `page`, com as trocas de pessoa da administradora (`troca-<n>`) no lugar
2. WHEN o pedido vem sem `page` THEN o `switch` SHALL responder como hoje, com as mesmas chaves e `events` com a lista filtrada inteira
   - `tests/test_registros_resumo.py:150` (o conjunto de chaves) e os testes que somam `events` passam sem mudar
3. IF `page` não é um inteiro a partir de 1 THEN o `switch` SHALL responder `422` com `{"detail": "Página inválida."}`
   - `page=0`, `page=-1`, `page=abc`, `page=1.5` e `page=` vazio -> `422`; `page=1` -> `200`
4. WHEN o pedido traz `page` com `event_type`, `route`, `modelo` ou `pessoa` THEN `total` SHALL contar a lista depois desses recortes, `por_dia` SHALL sair da lista filtrada inteira e não da página, AND `summary` e `empty` SHALL valer o que valem hoje (AD-044: depois da busca por pessoa, antes de tipo, rota e modelo)
   - novembro, `route=forte`, `page=2`: 20 linhas, todas da rota forte; `total` é o número de eventos da rota forte; `summary.turn` é o de todos os turnos do mês; a soma dos `total` de `por_dia` é igual a `total`
5. WHEN o pedido traz `page` THEN a resposta SHALL trazer `totais` no formato de `company` em `/api/uso` (`tokens`, `cost_usd`, `cost_label`, `turns` por rota, e o real ao lado quando há cotação), somando os turnos que `summary.turn` conta
   - a soma de `totais.turns` é igual a `summary.turn`; com `route=forte` os `totais` são os mesmos do pedido sem filtro; com `pessoa=larissa` são só os turnos dela; para o colaborador, só os dele
6. WHEN a administradora pede "Uso", "Registros" (com `page=1`) e "Indicadores" do mesmo mês no exemplo THEN `registros.totais.cost_usd` SHALL ser igual a `uso.company.cost_usd` e à soma do custo das pessoas no indicador `custo_pessoa`, AND `registros.totais.turns` SHALL ser igual a `uso.company.turns`
   - em `2026-11`, `2026-10` e `2025-12`; o caso forte, num desses meses: a soma de `cost_usd` dos turnos de todas as páginas é igual a `totais.cost_usd`
7. WHEN o gestor ou o colaborador pede uma página THEN toda linha dela SHALL estar no alcance de hoje (o setor do gestor, a própria pessoa), AND nenhuma página SHALL trazer troca de pessoa para quem não é administrador
8. WHEN a administradora pede `page=1` de `2026-10` no exemplo THEN o corpo da resposta SHALL ter menos de 100 kB
   - hoje a resposta de novembro tem 4,3 MB; medido sem a lista, 17,5 kB mais 15 kB de 20 linhas
9. WHEN a pessoa abre "Registros" THEN a tela SHALL pedir a página 1 e mostrar as 20 linhas mais recentes, a paginação da tabela e, no rodapé, "N registros" com o `total` do `switch` ("1 registro" no singular, como hoje)
10. WHEN a pessoa escolhe outra página na paginação da tabela, com o mouse ou com Tab e Enter THEN a tela SHALL pedir essa página com o mês e os filtros em uso, manter as contagens, o gráfico, os filtros e a paginação no lugar enquanto espera, marcar a tabela como carregando, AND depois mostrar as linhas e a página escolhida na paginação
11. WHEN a pessoa troca o tipo, a rota, o modelo, a busca por pessoa ou o mês, usa "Limpar filtros" ou "Atualizar" THEN a tabela SHALL voltar à página 1 do recorte novo
12. WHEN a pessoa escolhe a página 3 e, antes da resposta, a página 5 THEN a tabela SHALL mostrar a página 5 e descartar a resposta da 3
13. IF o pedido de uma página falha THEN a tela SHALL mostrar o erro só no bloco da lista, com "Tentar de novo" pedindo a mesma página, AND as contagens e o gráfico SHALL continuar na tela
14. WHEN a pessoa clica, toca ou aperta Enter numa linha de qualquer página THEN a tela SHALL abrir "Detalhe do registro" com os campos daquela linha, como hoje
15. WHEN o mês não tem registro no alcance THEN a tela SHALL mostrar "Nenhum registro neste mês." com o próximo passo de hoje; WHEN o mês tem registro e o recorte tem `total` zero THEN a tela SHALL mostrar "Nenhum registro com este filtro." e "Limpar filtros"
16. WHILE a janela tem 390 px a tabela SHALL manter as três colunas e o botão de expandir de hoje, AND a paginação SHALL caber na largura e funcionar com o toque
17. WHEN a S1 é commitada THEN o `.specs/STATE.md` SHALL ter uma decisão nova com a forma da página de `GET /api/registros` (porta 1), dizendo que detalha a AD-044

### S2: uma conversa, um tema; saída forte perto de 800 (P1)

O autor abre uma conversa do 8001 e lê um assunto só, da abertura à última pergunta.

**Acceptance Criteria**

18. WHEN alguém lê o conteúdo do gerador THEN cada um dos quatro setores com uso (Financeiro, Jurídico, Comercial e Operações) SHALL ter 8 temas, cada tema com 3 aberturas e pelo menos 14 continuações, cada pergunta com uma resposta que é só dela, AND as 24 aberturas de um setor SHALL ser diferentes nos primeiros 60 caracteres
    - a mesma resposta em duas perguntas -> reprovado; duas aberturas do Jurídico que começam com os mesmos 60 caracteres -> reprovado
19. WHEN o banco de exemplo é gerado THEN toda conversa SHALL começar por uma abertura de um tema do setor em que foi gravada, AND todo outro turno dela SHALL ser uma continuação ou um fecho do mesmo tema, sem pergunta repetida na conversa e com as continuações na ordem em que o tema as escreve
    - o caso forte, visto pela revisão: "Monte um relatório curto do fechamento [...]" seguido de "Qual o prazo para lançar uma nota fiscal de fornecedor no mês?" na mesma conversa -> reprovado, a menos que as duas sejam do mesmo tema
    - vale também para as conversas das situações do mês corrente (a bloqueada, a acima de 80%, a troca de setor, a desativada)
20. WHEN um turno traz CPF ou CNPJ fictício THEN ele SHALL ser o último da conversa e um fecho do tema dela, como hoje o número só aparece no último turno
21. WHEN um turno tem anexo THEN o PDF (nome, texto, pergunta e resposta) SHALL ser um dos que o tema da conversa declara, AND pelo menos 5% dos turnos SHALL ter anexo, com a rota que `decide` devolve para o texto dele (critério antigo 20)
22. WHEN o banco de exemplo é gerado THEN as conversas de cada setor com uso SHALL mostrar pelo menos 20 títulos diferentes, o título sendo a abertura cortada em 60 caracteres, como hoje
23. WHEN o banco de exemplo é gerado THEN, em cada um dos três últimos meses completos, a saída média por turno da rota forte SHALL ficar entre 750 e 850 tokens, AND a entrada média por turno forte SHALL continuar entre 2.000 e 4.000
    - o gerador de hoje (1.095 de saída) é reprovado; esta faixa substitui a de 500 a 1.200 do critério antigo 3, e só ela muda no teste dele
24. WHEN o banco de exemplo é gerado THEN, nos três últimos meses completos, o custo da empresa em cada mês SHALL ficar entre US$ 100 e US$ 250, a rota forte SHALL responder de 40% a 60% dos turnos, a média de turnos por pessoa com turno por dia útil SHALL ficar entre 10 e 20, AND toda conversa fora das situações do mês corrente SHALL ter de 5 a 15 turnos no mesmo dia, com no máximo 60 conversas por pessoa por mês (critérios antigos 2, 3 e 19)
    - o caso forte: um banco gerado em 15/12/2026, cujos três últimos meses completos são setembro, outubro e novembro, cumpre o custo de 100 a 250 e a saída de 750 a 850
25. WHEN a suíte roda depois da S2 THEN os testes dos critérios antigos 1, 4 a 15, 17, 18, 21, 22 e 25 SHALL passar sem mudar: três rotas em 23 dos 24 meses, crescimento, fim de semana, fechamento do Financeiro, `decide` e `cost_usd` turno a turno, as situações e os limites do mês corrente em qualquer dia da geração, as mesmas linhas com a mesma data, a geração em menos de 30 s, só ficção, a busca "contrato" do Jurídico e a só leitura; IF um deles precisar mudar para passar THEN o build SHALL parar e perguntar ao autor
26. WHEN uma pessoa do Financeiro com uso pede `GET /api/conversas` no banco gerado THEN a resposta SHALL vir em menos de 2 s, como no teste de hoje (critério antigo 24), com o volume novo
27. WHEN alguém lê o docstring de `switch/exemplo.py` e a seção v1.0 do `CHANGELOG.md` THEN eles SHALL dizer que cada conversa do exemplo tem um tema e que "Registros" pede uma página por vez

### S3: três telas em até 2 s num mês inteiro (P1)

O autor troca o mês em "Uso" e em "Registros" e abre "Indicadores", e cada tela termina de carregar em até 2 s.

**Acceptance Criteria**

28. WHEN `GET /api/uso` recebe `events=0` THEN a resposta SHALL ter todas as chaves e valores da resposta sem o parâmetro, menos a chave `events`; WHEN vem sem o parâmetro ou com `events=1` THEN a resposta SHALL ser a de hoje; IF `events` tem outro valor THEN o `switch` SHALL responder `422` com `{"detail": "Valor inválido para events."}`
    - administradora, gestor e colaborador: mesma regra; `events=2` e `events=abc` -> `422`
    - `2026-10` no exemplo, administradora, `events=0`: corpo com menos de 100 kB (hoje 3,4 MB; medido 35 kB)
29. WHEN as telas "Uso" e "Limites" pedem o uso THEN o pedido SHALL levar `events=0`, AND as duas telas SHALL mostrar o mesmo que mostram hoje
30. WHEN a administradora pede, no banco gerado, `GET /api/registros?month=2026-10&page=1`, `GET /api/uso?month=2026-10&events=0` e `GET /api/indicadores?month=2026-10` THEN cada resposta SHALL vir em menos de 2 s no `TestClient`
31. WHEN a administradora, no app compilado servido pelo `switch` com `SWITCH_EXEMPLO=1` sobre um banco gerado no dia em pasta temporária, no navegador do Playwright a 1440 px, faz cada gesto abaixo THEN a tela SHALL terminar de carregar em até 2 s, contados do gesto até não haver `Skeleton` nem tabela carregando e o bloco estar desenhado, em três medidas, valendo a pior
    - "Uso": escolher novembro de 2026 no seletor de mês; trocar o período do gráfico para Semana, Mês e Ano
    - "Registros": escolher novembro de 2026; ir para a página 2, para uma página do meio e para a última; filtrar por rota forte
    - "Indicadores", que não tem seletor de mês: abrir pelo menu; trocar o período para Dia, Semana, Mês e Ano
    - a lista de conversas de uma pessoa do Financeiro com uso: abrir o chat
32. WHEN a administradora olha novembro de 2026 em "Uso" e em "Registros", e o mês corrente em "Uso", "Registros" e "Indicadores", nesse mesmo app THEN o número de turnos SHALL ser o mesmo entre as telas
33. IF um gesto do critério 31 passa de 2 s, na máquina ou no contêiner de ensaio THEN o build SHALL, nesta ordem, medir onde o tempo fica, criar um índice só no banco de exemplo, pelo gerador, se o tempo estiver na leitura do banco, e descer o volume dentro das faixas do critério 24; IF nenhum dos dois resolver THEN o build SHALL parar e levar o número ao autor, sem mudar o esquema do `Store` nem a tela
34. WHEN o autor dá o sim para o contêiner de ensaio THEN os gestos do critério 31 SHALL ser medidos também nele (imagem com tag própria, porta livre, banco gerado em pasta temporária), AND o ensaio SHALL ser removido no fim, sem tocar no 8000, no 8001, em `data/` nem em `data-exemplo/`

### S4: as telas do 8000 e do 8001 usadas no navegador, com o autor (P1)

O autor digita a senha na janela do Playwright, e o agente usa as telas dali em diante.

**Acceptance Criteria**

35. WHEN a conferência de um dos dois produtos começa THEN o agente SHALL abrir a entrada na janela do Playwright e usá-la antes de qualquer senha, em 1440 e 390 px, no claro e no escuro: "Esqueci a senha" até "Verifique seu e-mail" e de volta, "Primeiro acesso" e de volta
36. WHEN chega a hora de entrar THEN o agente SHALL pedir ao autor que digite o e-mail e a senha na janela e avise no chat, AND entre o pedido e o aviso o agente SHALL não digitar, não capturar a tela, não ler a estrutura da página, o console nem os pedidos de rede; o corpo de `POST /api/entrar` e o `.env` SHALL nunca ser lidos, e a senha SHALL não passar pelo chat nem por arquivo
37. WHEN o autor entra no 8001 como administradora THEN o agente SHALL usar "Uso" (mês corrente, novembro inteiro e os períodos), "Registros" (novembro inteiro: página 1, uma do meio e a última; rota forte na página 2; busca por pessoa; o detalhe de uma linha; 390 px; claro e escuro) e "Indicadores" (os períodos), AND cada gesto do critério 31 SHALL terminar em até 2 s, em três medidas, valendo a pior
38. WHEN o agente troca para uma pessoa do Financeiro no 8001 THEN a lista de conversas SHALL abrir em até 2 s, uma conversa aberta SHALL mostrar turnos de um tema só com o título igual à abertura, uma conversa com anexo SHALL mostrar o nome do PDF, AND o campo do chat SHALL estar desligado com "Dados de exemplo: só leitura."; WHEN troca para uma pessoa do Jurídico e busca "contrato" THEN a busca SHALL trazer resultado; WHEN troca para o gestor do RH THEN "Uso" SHALL mostrar o vazio
39. WHEN a administradora olha novembro de 2026 em "Uso" e em "Registros" do 8001, e o mês corrente nas três telas THEN o número de turnos SHALL ser o mesmo entre elas
40. IF alguma tela do 8001 passa de 2 s THEN a rodada SHALL ficar aberta, com a tela, o gesto e o tempo escritos no STATE e levados ao autor
41. WHEN o autor entra no 8000 como administrador THEN o agente SHALL só ler: usar "Uso", "Registros" (a paginação e os filtros, nos meses que têm registro) e "Indicadores", AND o total de registros do mês corrente SHALL ser o mesmo no começo e no fim da conferência do 8000
42. WHILE a conferência é no 8000 o agente SHALL não perguntar no chat, não anexar, não trocar de pessoa, não mudar limite, teto, bônus, cadastro nem cor, e não abrir o chat como administrador
43. WHEN o autor entra no 8000 pela segunda vez, como uma pessoa com conversas que já tinha entrado antes THEN o agente SHALL abrir a lista de conversas e uma conversa, sem enviar nada
44. WHEN a S4 termina THEN o `.specs/STATE.md` SHALL ter um item com o que foi usado em cada produto, os tempos medidos no 8001 e o que ficou aberto, AND o navegador e os processos que o agente abriu SHALL estar fechados, sem captura, trace nem relatório do Playwright no git

## Acts that wait for the author's yes

Plano aprovado autoriza editar e commitar na `vitrine-camadas`, subir processos temporários na máquina (o `switch` numa porta livre sobre banco em pasta temporária, o `web/` compilado numa pasta temporária) e abrir o navegador do Playwright. Cada ato abaixo espera um sim para aquele ato, na ordem em que aparece.

| # | Ato | Quando | O que toca |
| --- | --- | --- | --- |
| 1 | Construir uma imagem de ensaio, com tag própria, de uma cópia limpa do commit (`git archive`), subir um contêiner de ensaio numa porta livre com o banco de exemplo em pasta temporária, e remover os dois no fim | S3, critério 34 | Só o ensaio. Sem o sim, a S3 mede só na máquina, e o risco do 8001 fica para a S4 |
| 2 | Reconstruir a imagem `chatcorporativocomswitch-switch-exemplo` do commit revisado | depois do passe de correção | A imagem do exemplo |
| 3 | Apagar `data-exemplo/exemplo.db`, depois de olhar que é o banco de exemplo (tem `example_marker`) | antes do ato 4 | O banco de exemplo de hoje (82.253 turnos, de 14/12), que se refaz da semente |
| 4 | Recriar só o contêiner `switch-exemplo` (8001), que gera o banco novo na subida | depois do ato 3 | O contêiner do 8001. Não toca no LiteLLM, no Ollama nem no 8000 |
| 5 | Reconstruir a imagem `chatcorporativocomswitch-switch` e recriar só o contêiner `switch` (8000) | antes da conferência do 8000 | A imagem e o contêiner do 8000. O `data/switch.db` fica na pasta montada e não é tocado |
| 6 | Digitar a senha na janela do Playwright: uma vez no 8001, duas no 8000 | S4 | Do autor. No 8000, entrar grava a sessão; a segunda pessoa é uma que já entrou antes, porque o primeiro acesso de quem nunca entrou fica gravado |
| 7 | Avançar o `main` até o commit que fecha a rodada | depois da S4 | O `main` local |
| 8 | `git push` do `main` para o GitHub | depois do ato 7 | O remoto. A tag `v1.0` não se move nesta rodada (AD-102) |

## Design

A tela é "Registros", que já existe e passou pelo Gate do `DESIGN.md`. Nada novo entra nela: a mudança é de onde vêm as linhas.

- **Elemento focal**: o mesmo de hoje, a contagem "Turnos" (cartão amarelo no escuro, o maior número da tela no claro, `web/src/pages/Registros.tsx:89-125`). O que se lê em dois segundos é quantos turnos o mês teve; a tabela vem depois.
- **Padrões compostos**: a tabela de hoje (`web/src/pages/Registros.tsx:324-384`), com a paginação controlada pelo `total` do `switch`; a `Table` com `loading` e `pagination` com `showTotal` do showcase (`showcase/src/pages/DataDetails.tsx:186-209`).
- **Motion**: nenhum novo. O `Reveal` dos blocos entra só na primeira carga, como hoje. A troca de página não anima além do que a `Table` do antd já faz.
- **Estados**: primeira carga e troca de filtro, pessoa ou mês com o `Skeleton` de hoje (`ListaSkeleton`, `Registros.tsx:483-492`); troca de página com o `loading` da `Table`, que deixa as linhas anteriores e a paginação no lugar, para o foco do teclado não sair de baixo de quem pagina; mês vazio e filtro vazio com ícone e próximo passo, como hoje; erro por bloco, só na lista; 1440 e 390 px; claro e escuro; Tab e Enter na paginação e nas linhas.

## Out of scope

| Excluded | Why |
| --- | --- |
| Paginar no SQL (`LIMIT` e `OFFSET` no `Store`) ou pôr índice no banco medido | o corte da lista em `usage.py` já tira os 4,3 MB da resposta; mexer no esquema do `Store` grava no `data/switch.db` do 8000 na próxima subida |
| Custo do mês na tela "Registros" | o autor escolheu "Só na API (Recomendado)" |
| Seletor de tamanho de página | a tela usa 20 fixos desde a S1 do registro |
| Paginar a página da V1, a lista de conversas, "Equipe" ou "Ranking" | a V1 sai quando as telas novas a cobrirem; as outras não estão nos três pontos, e a lista de conversas fica no critério 26 |
| Seletor de mês em "Indicadores" | a tela mostra o mês corrente e a série por período; não foi pedido |
| Horário de turno depois da hora da geração (achado 7 da revisão) | não está nos três pontos; o gerador antigo já fazia |
| Perguntar no chat, trocar de pessoa ou mudar limite no 8000 | o autor escolheu "Você entra duas vezes (Recomendado)"; no 8000 o agente só lê |
| Mover a tag `v1.0` | ela vai para o commit que fechar o projeto (AD-102) |
| Mais pessoas, mais setores ou 24 meses no seletor | ficam como na AD-069 e na AD-094 |
| Suíte de Playwright versionada | o repositório não tem; a tela se usa pelo MCP `playwright`, e a saída não entra no git |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Registros de um mês inteiro | a API devolve uma página por vez e os totais do mês à parte | autor: "Paginar no servidor (Recomendado)" | y |
| Onde vale o limite de 2 s | "Uso", "Registros" e "Indicadores", na máquina e no 8001; se o 8001 passar, a rodada não fecha | autor: "Três telas, local e 8001 (Recomendado)" | y |
| Custo do mês em "Registros" | só na resposta da API; no navegador confere-se o número de turnos | autor: "Só na API (Recomendado)" | y |
| Temas | 8 por setor com uso, 3 aberturas cada | autor: "8 temas, 3 aberturas (Recomendado)" | y |
| Conversa com um assunto | um tema por conversa, com continuações | autor: "Um assunto por conversa (Recomendado)" | y |
| Saída do forte | perto de 800 | autor: "Baixar para uns 800 (Recomendado)" | y |
| O que compensa a saída menor | o volume sobe (turnos por pessoa por dia útil, dentro de 10 a 20) antes de a entrada subir; com a saída em 800, agosto e outubro de hoje ficariam abaixo de US$ 100 | user delegated: "o plano ajusta volume ou entrada para o custo do mês ficar na faixa de US$ 100 a 250" | y |
| Senha na conferência | o autor digita na janela do Playwright | autor: "Você entra, eu sigo (Recomendado)" | y |
| Lista de conversas do 8000 | o autor entra duas vezes; o agente só lê | autor: "Você entra duas vezes (Recomendado)" | y |
| "Perto de 800" em número | média entre 750 e 850 por mês | o pedido não dá a faixa; 50 para cada lado deixa o sorteio variar sem voltar aos 1.095 | n |
| Continuações por tema | pelo menos 14, para uma conversa de 15 turnos não repetir pergunta; são uns 544 pares no total | o autor ouviu "cerca de 500 pares"; com menos de 14, as conversas longas somem e o volume cai | n |
| `page` ausente | a resposta de hoje, sem campo novo | a página da V1 do 8000 e os testes de hoje leem `events` como o mês | n |
| Tamanho da página | 20, fixo no `switch`, sem `page_size` no pedido | é o da tela desde a S1 do registro | n |
| Carregando na troca de página | o `loading` da `Table`, não o `Skeleton` | o Gate pede `Skeleton` no formato do bloco; ele continua na primeira carga e na troca de filtro, mas na troca de página tiraria a paginação de baixo do foco | n |
| "Indicadores" de um mês inteiro | a tela não tem seletor de mês: mede-se a abertura e cada período; o mês inteiro entra pelo teste de API (critério 30) | a resposta do autor fala das três telas; em "Indicadores" o gesto de trocar o mês não existe | n |
| Como se medem os 2 s | do gesto até não haver carregando, três medidas, vale a pior, 1440 px | o critério 16 antigo não dizia de onde contar; a revisão mediu com recarga e 500 ms de rede ociosa | n |
| Datas dos critérios | 30/11/2026, que a suíte fixa, e 15/12/2026 como caso forte do custo e da saída | a revisão da rodada anterior achou uma regra que só valia numa data | n |
| Revisor | o subagente novo roda depois da S3; a S4 vem depois do passe de correção, sobre o código revisado, e o resultado dela vai para o STATE | as imagens se constroem do commit revisado; a S4 não muda código | n |

**Open questions:** none - all resolved or logged above.

## Differences from the source

- Critério 32: "Indicadores" não mostra o número de turnos. No mês corrente o build conferiu o custo do mês, igual nas três telas, e os turnos entre "Uso" e "Registros" (STATE item 137). A S4 confere o custo em "Indicadores" do mesmo jeito.
- Gerador: todo dia útil de um mês com uso ganha ao menos uma conversa. Regra decidida pelo agente no build, para o teste antigo de dia útil vazio passar sem mudar (AD-105). Não é decisão do autor, por isso fica fora de Settled mid-build.

## Sources

- `.specs/features/pontos-abertos-20261214/request.md` - binding - o pedido de 14/12, as quatro decisões de antes e as quatro desta sessão
- `.specs/features/revisao-3-8-10/plan.md` e `review.md` - binding - os critérios que continuam valendo e os achados 4, 5 e 6
- `.specs/STATE.md`, itens 133 a 136, AD-044, AD-069, AD-094, AD-102 e AD-103 - binding - o que já foi decidido sobre Registros, o exemplo e a tag
- `Table`: `dataSource`, `pagination`, `loading`, `scroll` - tipos instalados, `web/node_modules/antd/es/table/InternalTable.d.ts:47,50,51,59` (antd 6.7.0)
- `Table` `pagination`: `TablePaginationConfig` estende `PaginationProps` - `web/node_modules/antd/es/table/interface.d.ts:207`; `current`, `total`, `pageSize`, `onChange`, `showTotal` - `web/node_modules/@rc-component/pagination/es/interface.d.ts:24,26,28,53,56`; `showSizeChanger` - `web/node_modules/antd/es/pagination/Pagination.d.ts:34`
- `pagination` com `current`, `pageSize`, `showSizeChanger`, `onChange` e `showTotal` já em uso - `web/src/pages/Registros.tsx:377-383`; `total` é a prop nova, confirmada nos tipos acima
- `Table` com `loading` e `pagination` com `showTotal` - `showcase/src/pages/DataDetails.tsx:191,202-208` (referência local, fora do git)
- `Skeleton`, `Empty`, `Drawer`, `Select`, `Input`, `Tag`, `Card`, `Flex`: sem prop nova; ficam como em `web/src/pages/Registros.tsx`
- `@playwright/mcp@0.0.86` no `.mcp.json`, sem `--headless`: a janela aparece - lido, não rodado nesta sessão
