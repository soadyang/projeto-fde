# Versão da banca, R3b: o uso no tempo e o produto com dados de exemplo

**Approved**: 2026-12-10 - user: "aprovo os três planos como estão, recomendado."
**Settled mid-build:** 10/12/2026 - user: "Libero a busca do chat no produto de exemplo: POST /api/pesquisa só lê e passa a responder no exemplo, com teste. Aceito o ranking só com quem tem turno no mês; o critério 38 vale e o 45 passa a ser lido assim." 10/12/2026 - user: "No exemplo, a troca de pessoa funciona e não grava em person_swaps, como o registro de eventos. A cor de \"Meu perfil\" fica bloqueada no exemplo: o seletor aparece desativado, com o texto \"Dados de exemplo: só leitura.\", em vez de aceitar o clique e mostrar erro. O gerador do exemplo não muda: sem trocas geradas. O critério 34 é provado no produto medido, com teste em banco temporário; no exemplo o tipo \"troca de pessoa\" fica sem ocorrências." 10/12/2026 - user: "Cada uma tem teste: a troca no exemplo não cria linha em person_swaps, a troca no medido continua criando, e PUT /api/perfil/cor no exemplo responde 403."
**Review:** sent at cd034be
**Fix pass:** done - (1) no exemplo, `add_event` não grava: a leitura fora do perfil e a entrada recusada deixam de virar evento no banco de exemplo, com teste que reproduzia o achado e um que confirma o medido intacto; (5) teste de que o serviço `switch-exemplo` não lê `env_file`; (6) vazio de "Uso no tempo" e de "No tempo" sem o vão; (7) o seletor de período fica na tela quando a primeira série falha; (9) no celular o ranking não abre rolagem própria e o nome quebra linha; (12) eixo do custo em "Uso no tempo" com R$ ou US$. Ficaram, com o motivo no `review.md`, "Para o STATE": 2 e 4 (decisão do autor), 3 (espera o rebase), 8, 10, 11, 13 e 14

Plano de 10/12/2026, sessão do Fable 5.2 (AD-004). É a segunda das três rodadas da R3 (a tabela "Ordem" e as respostas do autor estão em `.specs/features/versao-banca-r3/plan.md`). Constrói-se depois da R3a. O build, a revisão por subagente novo e o passe de correção rodam no Opus 5.5.

## Problem

O PRD de 10/12/2026 pede o uso ao longo do tempo, e o produto só conhece o mês. Lido no código em 10/12, sem rodar nada:

- `GET /api/uso` filtra por `month_key` e agrupa por empresa, setor, pessoa, modelo e rota (`switch/store.py:604`, `switch/usage.py:217-368`). Não há agrupamento por dia, semana nem ano.
- "Indicadores" mostra o mês corrente e não tem seletor de período (`web/src/pages/Indicadores.tsx:320`).
- "Registros" conta os eventos do mês por tipo em quatro cartões (`switch/usage.py:462-489`, `web/src/pages/Registros.tsx:79-140`). Não mostra em que dia cada um aconteceu.
- Não existe ranking de pessoas por rota e motivo. O motivo de cada turno está gravado (`usage_events.route_reason`) e só aparece linha a linha.
- O front não tem biblioteca de gráfico: `@ant-design/charts` não está em `web/package.json` nem em `web/node_modules`, e não há `web/src/theme/chart-theme.ts`.
- O banco medido tem 17 turnos de um dia só (item 74 do STATE). Qualquer série desenhada sobre ele é uma barra. E a AD-056 proíbe pôr dado sintético nele.
- O `switch` sobe um banco só (`SWITCH_DB_PATH`, `switch/api.py:947`) e a interface não tem como dizer "isto é exemplo": o único sinal de ambiente é `demo` (`switch/api.py:235`).

Quem paga: o autor, na dimensão de adoção e impacto da banca. Ele pediu "os kpis anual, mensal, semanal", e hoje não tem como mostrá-los sem inventar número no produto medido.

Quando isto fechar: em "Uso", cada pessoa escolhe dia, semana, mês ou ano e vê os tokens e o custo por rota no próprio alcance. Em "Indicadores", o administrador vê o custo por pessoa e as pessoas ativas no tempo. "Registros" mostra os eventos por dia, e "Uso" ganha o ranking por rota e motivo. Num segundo endereço, o mesmo produto abre só com dados fictícios, 40 pessoas e 12 meses, com a marca "dados de exemplo" em toda tela e sem aceitar escrita; o produto medido continua só com o que foi medido.

## Shape

Reusa o recorte por perfil (`usage.scope_snapshot`), o real ao lado do dólar (`usage.with_brl`), a lista de meses (`switch/meses.py`), o `Block` e o `BlockError` de "Uso", o `MesSelect` e as abas do `Shell`; o segundo endereço é a mesma imagem do `switch`, com outro banco e uma variável. Toda regra que muda o que a pessoa vê (a janela de cada período, a soma por rota, a média e a mais cara, a contagem por dia e por tipo, a ordem do ranking, o que o exemplo recusa e o que ele esconde) roda no `switch`, onde o `pytest` alcança; o front só entrega os pontos ao gráfico.

1. Pessoa escolhe o período em "Uso" -> `switch/api.py` (exists) -> `switch/series.py` (new) monta a janela e soma os turnos por período e por rota, no alcance de `switch/usage.py` (exists) -> `web/src/pages/Uso.tsx` (exists) entrega os pontos a `web/src/components/Grafico.tsx` (new), tematizado por `web/src/theme/chart-theme.ts` (door 1).
2. O `docker-compose.yml` (exists) sobe o segundo serviço (door 2) -> `switch/api.py` (exists) vê a variável do exemplo -> `switch/exemplo.py` (new) gera o banco de exemplo (door 3) por `switch/store.py` (exists), se o arquivo ainda não existe.
3. Qualquer pedido de escrita no exemplo -> `switch/api.py` (exists) recusa (door 4); `GET /api/ambiente` diz que é exemplo -> `web/src/components/Shell.tsx` (exists) e `web/src/pages/Entrada.tsx` (exists) mostram a marca.
4. Administrador escolhe o período em "Indicadores" -> `switch/api.py` (exists) -> `switch/series.py` (new) calcula a média, a mais cara e as ativas -> `web/src/pages/Indicadores.tsx` (exists).
5. Pessoa abre "Registros" -> `switch/api.py` (exists) -> `switch/usage.py` (exists) conta por dia e por tipo o mesmo recorte da tabela -> `web/src/pages/Registros.tsx` (exists).
6. Pessoa abre a aba "Ranking" -> `web/src/routes.tsx` (exists) -> `switch/api.py` (exists) -> `switch/ranking.py` (new) conta e ordena -> `web/src/pages/Ranking.tsx` (new); `switch/jornada.py` (exists) dá a ajuda da chave nova.
7. out: os documentos da banca dizem o que é medido e o que é exemplo.

```mermaid
flowchart TD
    API["switch/api.py (exists)"]
    SER["switch/series.py (new)"]
    USA["switch/usage.py (exists)"]
    EXE["switch/exemplo.py (new)"]
    STO["switch/store.py (exists)"]
    RAN["switch/ranking.py (new)"]
    JOR["switch/jornada.py (exists)"]
    US["web/src/pages/Uso.tsx (exists)"]
    GR["web/src/components/Grafico.tsx (new)"]
    CT["web/src/theme/chart-theme.ts (door 1)"]
    IN["web/src/pages/Indicadores.tsx (exists)"]
    RE["web/src/pages/Registros.tsx (exists)"]
    RK["web/src/pages/Ranking.tsx (new)"]
    RT["web/src/routes.tsx (exists)"]
    SH["web/src/components/Shell.tsx (exists)"]
    EN["web/src/pages/Entrada.tsx (exists)"]
    API -->|1. período| SER
    SER -->|1. alcance| USA
    SER -->|1. pontos| US
    US -->|1. desenha| GR
    CT -->|1. tema| GR
    DC["docker-compose.yml (exists)"]
    DC -->|2. segundo serviço| API
    API -->|2. exemplo| EXE
    EXE -->|2. gera| STO
    API -->|3. marca| SH
    API -->|3. marca| EN
    SER -->|4. média, mais cara, ativas| IN
    USA -->|5. por dia e tipo| RE
    RT -->|6. aba| RK
    API -->|6. conta e ordena| RAN
    RAN -->|6. linhas| RK
    JOR -->|6. ajuda| RK
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | "Uso" era o mês; passa a ter também o período (dia, semana, mês, ano) com janela fixa. O resumo do mês de hoje não muda. Quem ramifica no mês hoje: `switch/usage.py:52-61` (`parse_month`), `switch/store.py:604`, `web/src/components/Mes.tsx:6-16` |
| domain | "Produto" era um banco; passa a haver o medido e o de exemplo, que nunca dividem arquivo nem tela. Quem lê o caminho do banco hoje: `switch/api.py:947`, `docker-compose.yml:43-53`, `tests/conftest.py:12-16` |
| domain | A meta e a baseline de "Indicadores" valem para o elenco medido; no exemplo, os cartões saem sem baseline e sem meta, e os três da medição viram uma nota. Quem monta os cartões hoje: `switch/indicators.py:134-154,267-318` |
| stored data | Nada a migrar no banco medido: nenhuma tabela, coluna ou linha nova nele por esta rodada. O banco de exemplo é um arquivo novo, noutra pasta, gerado na primeira subida do segundo endereço |
| readers | `web/src/pages/Uso.tsx`, `Indicadores.tsx` e `Registros.tsx` ganham um gráfico; `web/src/routes.tsx` ganha a chave `ranking`, e `tests/test_ajuda.py:28` (13 chaves) muda com o critério 44; `switch/page.py` (HTML da V1) não lê nada disto e, no exemplo, não é servido (critério 22) |
| readers | Os documentos que dizem "evolução no tempo" fora de escopo e "nenhum número foi digitado no banco": critérios 47 a 50 |

```mermaid
erDiagram
    users ||--o{ usage_events : "gera"
    sectors ||--o{ usage_events : "onde foi"
    users ||--o{ person_swaps : "entrou"
    example_marker ||--|| example_marker : "um por banco de exemplo"
```

New: `example_marker`, uma linha, só no banco de exemplo. No banco medido, nothing - read only. One-way constraints: um banco com `example_marker` só abre com `SWITCH_EXEMPLO=1`, e um banco sem ela não abre com `SWITCH_EXEMPLO=1` se já tiver pessoas (door 3).

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `GET /api/ambiente` | nada | `{exemplo, marca}`: `marca` é "dados de exemplo" no exemplo e `null` no medido | `200` | anyone |
| `GET /api/sessao`, `POST /api/entrar` | nada novo | acrescentam `exemplo` | `200`, `401` | como hoje |
| `GET /api/uso/serie` | `periodo` (`dia`, `semana`, `mes`, `ano`; padrão `dia`), `month` (só vale em `dia`) | a série da porta 5 | `200`, `401`, `422` | quem tem sessão, no próprio alcance: o colaborador o dele, o gestor o setor, o administrador a empresa |
| `GET /api/indicadores/serie` | `periodo`, `month` | a série da porta 6 | `200`, `401`, `403`, `422` | o administrador; os outros recebem o 403 de `GET /api/indicadores` |
| `GET /api/indicadores` | nada novo | no exemplo, os cartões saem sem baseline e sem meta, os três da medição não vêm, e vem `nota_medicao` | `200`, `401`, `403` | o administrador, como hoje |
| `GET /api/registros` | nada novo | acrescenta `por_dia` (porta 7) | `200`, `401`, `422` | quem tem sessão, no próprio alcance |
| `GET /api/uso/ranking` | `month` | o ranking da porta 8 | `200`, `401`, `422` | quem tem sessão, no próprio alcance |
| `GET /api/como-funciona` | nada novo | `ajuda` ganha a chave `ranking` | `200`, `401` | quem tem sessão |
| Toda rota que grava, menos `POST /api/entrar`, `POST /api/sair` e `POST /api/trocar` | como hoje | no exemplo, `{detail: "Dados de exemplo: só leitura."}` | `403` no exemplo; no medido, os de hoje | no exemplo, ninguém; no medido, como hoje |
| `GET /api/simulador` | nada novo | no exemplo, a recusa de cima | `403` no exemplo; no medido, os de hoje | no medido, o administrador; no exemplo, ninguém |

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. A biblioteca de gráfico | `@ant-design/charts` `2.6.7`, versão exata, sem `^`, em `web/package.json`; o tema em `web/src/theme/chart-theme.ts`, com `useChartTheme()` devolvendo `g2Theme` e as paletas tiradas de `palette`; o gráfico carregado sob demanda, fora do pacote inicial | Desenhar as barras à mão em SVG: o `CLAUDE.md` manda gráfico só com `@ant-design/charts`, e eixo, legenda e dica virariam código próprio |
| 2. O segundo endereço | No `docker-compose.yml`, o serviço `switch-exemplo`, da mesma imagem, com `ports: "8001:8000"`, `SWITCH_EXEMPLO=1`, `SWITCH_DB_PATH=/app/exemplo/exemplo.db`, o volume `./data-exemplo:/app/exemplo`, `SWITCH_DEMO=1`, `SWITCH_DEMO_PASSWORD` e `SWITCH_USD_BRL`; sem `./data` montado e sem `LITELLM_API_KEY`; `data-exemplo/` no `.gitignore` | Um alternador "exemplo" dentro do produto medido: um clique poria número fictício na tela do medido, e os dois bancos estariam abertos no mesmo processo |
| 3. A marca do banco de exemplo | Tabela `example_marker(seed INTEGER NOT NULL, generated_on TEXT NOT NULL)`, com uma linha, criada só por `switch/exemplo.py`. Com `SWITCH_EXEMPLO=1`: arquivo ausente ou vazio é gerado; arquivo com a marca abre; arquivo com pessoas e sem a marca faz o `switch` parar na subida com "Este banco não é de exemplo.". Sem `SWITCH_EXEMPLO`: arquivo com a marca faz o `switch` parar com "Este banco é de exemplo." | Confiar só no caminho do arquivo: um `SWITCH_DB_PATH` errado geraria 40 pessoas fictícias dentro do banco medido, e nada avisaria |
| 4. O exemplo só de leitura | No exemplo, todo `POST`, `PUT` e `DELETE` responde 403 `{"detail": "Dados de exemplo: só leitura."}`, menos `POST /api/entrar`, `POST /api/sair` e `POST /api/trocar`; a recusa é decidida num ponto só, antes da rota | Recusar rota por rota: uma rota nova de escrita nasceria aberta no exemplo |
| 5. A série de "Uso" | `{"periodo", "periodos": [{"valor", "label"}], "janela": "<título da janela>", "vazio": bool, "medida_custo": "brl" \| "usd", "pontos": [{"chave": "2026-12-09", "rotulo": "09/12", "rota": "numero" \| "simples" \| "forte", "rota_nome", "tokens": int, "turnos": int, "custo": número, "custo_label": texto}]}`; há um ponto por período da janela e por rota, com zero onde não houve uso. Acrescentado na S1 (build): `tokens_label` em cada ponto ("1.234 tokens") e `resumo_tokens` e `resumo_custo` no corpo (a frase do leitor de tela com o total da janela por rota), para a dica e a frase saírem prontas do `switch` (critério 11) | Devolver os eventos e somar no front: a janela e a soma virariam regra fora do `pytest` |
| 6. A série de "Indicadores" | `{"periodo", "periodos", "janela", "vazio", "custo": [{"chave", "rotulo", "serie": "média de quem usou" \| "a mais cara", "valor": número \| null, "valor_label"}], "ativas": [{"chave", "rotulo", "ativas": int, "total": int}], "meta_custo": {"valor", "label"} \| null, "meta_ativas": int \| null}`; as duas metas só vêm em `periodo=mes` e no produto medido. Acrescentado na S3 (build): `medida_custo`, como na porta 5, e `resumo_custo` e `resumo_ativas`, as frases do leitor de tela de cada gráfico. O custo de uma pessoa no período é a soma dos turnos dela por `user_id`, em qualquer setor; o `total` de `ativas` conta quem não é administrador, menos a desativada sem turno no período, a mesma regra do cartão. `meta_custo` sai na moeda de `valor` (real com cotação, dólar sem ela) e vem `null` quando o arquivo da medição não pode ser lido | Uma linha por pessoa: com 40 pessoas o gráfico não se lê (resposta 15) |
| 7. Os eventos por dia | Em `GET /api/registros`: `por_dia: [{"dia": "2026-12-09", "rotulo": "09/12", "tipo": "turn", "tipo_nome": "turno", "total": int}]`, um item por dia do mês e por tipo que o perfil enxerga, com zero onde não houve evento, sobre o mesmo recorte da tabela (mês, pessoa, tipo, rota e modelo) Na S4 (build): `por_dia` é contado da própria lista `events` que a resposta leva, depois de todos os recortes, por isso fecha com a tabela por construção. O tipo "troca de pessoa" depende da tabela `person_swaps`, que é da R3a e não existe no branch r3b: até o rebase, `por_dia` traz só os quatro tipos para todos os perfis, e a parte do critério 34 sobre esse tipo fica para depois do rebase. Com um filtro que não acha nada, o gráfico some junto com a lista, que mostra o vazio do filtro | Uma rota à parte para o gráfico: o gráfico e a tabela poderiam divergir de filtro |
| 8. O ranking | `{"mes_titulo", "meses", "vazio", "linhas": [{"posicao": int \| null, "pessoa": {"nome", "email", "avatar"}, "setor", "total": int, "rotas": {"numero": int, "simples": int, "forte": int}, "motivos": [{"motivo", "rota", "rota_nome", "total": int}]}]}`; a chave de rota do front é `ranking`, aberta como aba de "Uso" (`#/ranking`), no padrão da porta 5 do plano `versao-banca`. Na S5 (build): `pessoa.avatar` vem `null` no branch r3b, porque a coluna e o `PessoaAvatar` são da R3a; até o rebase a tela mostra as iniciais num `Avatar` do antd. O setor da linha é o do turno mais recente da pessoa no alcance. O corpo leva também `meses` e `mes_titulo`, como o registro. No exemplo, o ranking mostra quem tem turno no mês (27 das 39 pessoas com chat em dezembro de 2026), como manda o critério 38; o critério 45 se lê assim, e a lista rola dentro do bloco acima de dez linhas | O ranking dentro de `GET /api/uso`: o resumo carregaria a contagem por motivo de todo mundo a cada abertura |
| 9. As janelas | `dia`: os dias do mês de `month`; `semana`: as 12 semanas de segunda a domingo que terminam na semana corrente, com o rótulo "02/11 a 08/11"; `mes`: os 12 meses que terminam no corrente, os mesmos de `switch/meses.py`; `ano`: cada ano com ao menos um turno no alcance, do mais antigo ao corrente | Intervalo livre de datas: resposta 14 |

- Nothing else in this change is hard to reverse

## Criteria

### S1: O uso por período, em "Uso" (P1)

Quem abre "Uso" escolhe dia, semana, mês ou ano e vê os tokens ou o custo por rota, no próprio alcance.

**Acceptance Criteria**

1. WHEN `GET /api/uso/serie` recebe `periodo` THEN the `switch` SHALL devolver a série da porta 5, com a janela da porta 9 e um ponto por período e por rota; IF `periodo` não é um dos quatro THEN SHALL responder 422 com "Período desconhecido."
   - `periodo=dia&month=2026-11` → 30 períodos, 90 pontos; `periodo=semana` → 12 períodos; `periodo=mes` → 12 períodos, os de `meses`; `periodo=ano` com turnos só em 2026 → 1 período; `periodo=hora` → 422; sem `periodo` → `dia` do mês corrente
2. The série SHALL somar só eventos do tipo turno, pelo dia de `created_at`, e a soma dos pontos de `periodo=dia` de um mês SHALL ser igual aos tokens, ao custo e aos turnos por rota que `GET /api/uso` dá para o mesmo mês e o mesmo perfil.
   - mês com um bloqueio por limite e uma entrada recusada → os dois ficam fora; turno em 30/11 às 23:59 e outro em 01/12 às 00:00 → um em cada mês; semana que cruza a virada do mês → os dois turnos na mesma semana
3. The série SHALL respeitar o alcance de `GET /api/uso`: o colaborador recebe só os próprios turnos, o gestor os turnos gravados no setor dele, o administrador os da empresa.
   - a colaboradora pede a série → nenhum turno do colega entra; o gestor do Jurídico → nenhum turno do Financeiro
4. WHERE a cotação foi informada THEN `custo` SHALL vir em real e `medida_custo` SHALL ser `"brl"`, com `custo_label` no formato da AD-058; IF não foi THEN `custo` SHALL vir em dólar e `medida_custo` SHALL ser `"usd"`.
5. IF nenhum ponto da janela tem turno THEN `vazio` SHALL ser verdadeiro, e os pontos SHALL vir com zero.
6. WHEN a pessoa abre "Uso", aba Resumo THEN um bloco "Uso no tempo" SHALL mostrar as barras empilhadas por rota, com as cores de rota que o chat já usa, o seletor "Dia", "Semana", "Mês", "Ano" aberto em "Dia", e o alternador "Tokens" e "Custo" aberto em "Tokens".
7. WHEN a pessoa escolhe outro período ou alterna entre tokens e custo THEN o gráfico SHALL trocar sem recarregar o resto da tela; WHEN ela troca o mês no seletor de mês da tela THEN o gráfico em "Dia" SHALL acompanhar.
8. WHILE `vazio` é verdadeiro the bloco SHALL mostrar o vazio com um ícone e "Nenhum uso neste período.", sem eixo e sem barra.
9. WHEN a pessoa passa o mouse ou foca uma barra THEN a dica SHALL mostrar o período, a rota e o valor com a unidade; the bloco SHALL trazer, para leitor de tela, uma frase com o total da janela por rota.
10. WHILE a série carrega the bloco SHALL mostrar um `Skeleton` na altura do gráfico; IF a série falha THEN só esse bloco SHALL mostrar o erro com "Tentar de novo", e o resto de "Uso" continua de pé.
11. The front SHALL não somar, converter nem formatar valor da série: o gráfico recebe `pontos` como vêm.

### S2: O produto com dados de exemplo, num segundo endereço (P1)

Quem abre a porta 8001 vê o mesmo produto com 40 pessoas fictícias e 12 meses, com a marca "dados de exemplo" em toda tela, e não consegue gravar nada.

**Acceptance Criteria**

12. WHEN o `switch` sobe com `SWITCH_EXEMPLO=1` sobre um arquivo ausente ou vazio THEN `switch/exemplo.py` SHALL gerar o banco de exemplo e a marca da porta 3; WHEN ele sobe de novo sobre o mesmo arquivo THEN nada SHALL ser gerado nem alterado.
13. IF o `switch` sobe com `SWITCH_EXEMPLO=1` sobre um banco que tem pessoas e não tem a marca THEN SHALL parar na subida com "Este banco não é de exemplo.", sem gravar nada; IF sobe sem `SWITCH_EXEMPLO` sobre um banco com a marca THEN SHALL parar com "Este banco é de exemplo."
    - banco medido copiado para o caminho do exemplo → para, e a cópia fica byte a byte igual; banco de exemplo aberto pelo serviço medido → para
14. The gerador SHALL ser determinístico: duas gerações com a mesma data SHALL produzir as mesmas linhas em todas as tabelas.
15. The banco de exemplo SHALL ter 40 pessoas em 5 setores (1 administrador, 5 gestores, um por setor, e 34 colaboradores), com nome inventado e e-mail em `@empresa.ficticia`, nenhuma com o nome ou o e-mail de uma pessoa do elenco medido, e turnos nas três rotas em 11 dos 12 meses até o mês da geração.
16. The banco de exemplo SHALL trazer cada situação abaixo, e o teste SHALL achar cada uma pela API, como o perfil que a vê:
    - uma pessoa bloqueada (100% ou mais); uma acima de 80%; uma sem limite definido; uma desativada com turnos no mês; uma com "primeiro acesso pendente"; uma que mudou de setor, com turnos nos dois; um setor sem uso nos 12 meses; o primeiro mês da janela sem uso na empresa; um bônus de pessoa e um de setor no mês corrente; um anexo recusado; uma entrada recusada; um bloqueio por limite
17. The custo de cada turno gerado SHALL sair de `switch/pricing.py`, pelos tokens e pelo modelo do turno, e a rota de número SHALL custar zero.
18. The texto das conversas de exemplo SHALL ser frase fictícia curta, sem nome de pessoa real, e, onde a rota de número pede um CPF formatado, SHALL usar "000.000.000-00".
19. WHILE o `switch` roda com `SWITCH_EXEMPLO=1` the `switch` SHALL responder 403 com "Dados de exemplo: só leitura." a todo pedido de escrita, menos entrar, sair e trocar de pessoa (porta 4), sem chamar modelo e sem gravar evento.
    - perguntar no chat → 403, nenhum turno; anexar PDF → 403; criar, editar ou desativar pessoa → 403; limite, bônus e teto → 403; cor do avatar → 403; entrar com a senha → 200; trocar de pessoa como administrador → 200
20. The `switch` SHALL devolver `{exemplo, marca}` em `GET /api/ambiente` e `exemplo` em `GET /api/sessao` e em `POST /api/entrar`: verdadeiro com `SWITCH_EXEMPLO=1`, falso sem ela.
21. WHILE o `switch` roda com `SWITCH_EXEMPLO=1` the `GET /api/indicadores` SHALL devolver o custo por pessoa, as pessoas ativas e a proteção calculados do banco de exemplo, sem baseline e sem meta, não devolver os cartões que vêm da medição e dos casos de avaliação, e trazer `nota_medicao` com "O que foi medido está no produto da demonstração."; the menu do administrador SHALL vir sem "Simulador", e `GET /api/simulador` SHALL responder 403.
22. WHILE o `switch` roda com `SWITCH_EXEMPLO=1` as páginas HTML da V1 (`switch/page.py`) SHALL responder 404.
23. WHEN alguém abre o segundo endereço THEN a tela de entrada e toda tela depois dela SHALL mostrar uma faixa fixa com "Dados de exemplo" e a frase "Tudo o que aparece aqui é fictício. O que foi medido está no produto da demonstração.", e o título da aba do navegador SHALL começar por "Dados de exemplo".
24. WHEN a pessoa tenta uma escrita no exemplo THEN a tela SHALL mostrar "Dados de exemplo: só leitura." no bloco onde ela agiu; no chat, o campo de pergunta SHALL aparecer desligado com essa frase.
25. The produto medido SHALL não mudar: sem `SWITCH_EXEMPLO`, `GET /api/ambiente` devolve `exemplo` falso, nenhuma faixa aparece, `GET /api/indicadores` responde como hoje e nenhuma tela traz ligação para o segundo endereço.
26. The `docker-compose.yml` SHALL trazer o serviço `switch-exemplo` da porta 2, e IF ele monta `./data` ou recebe `LITELLM_API_KEY` THEN `python -m pytest` SHALL falhar.

### S3: O custo por pessoa e as pessoas ativas no tempo, em "Indicadores" (P1)

O administrador escolhe o período e vê a média de quem usou, a pessoa mais cara e quantas pessoas usaram.

**Acceptance Criteria**

27. WHEN `GET /api/indicadores/serie` recebe `periodo` THEN the `switch` SHALL devolver a série da porta 6, com as janelas da porta 9.
    - período com três pessoas que gastaram US$ 0,30, US$ 0,10 e US$ 0,20 → média 0,20 e a mais cara 0,30; período sem turno → as duas em `null` e `ativas` 0; pessoa com dois turnos no período → conta uma vez em `ativas`
28. The `total` de cada ponto de `ativas` SHALL ser o número de pessoas com chat no período, e `meta_custo` e `meta_ativas` SHALL vir só com `periodo=mes` e sem `SWITCH_EXEMPLO`; nos outros casos SHALL vir `null`.
29. IF quem pede não é administrador THEN the `switch` SHALL responder o 403 de `GET /api/indicadores`.
30. WHEN o administrador abre "Indicadores", aba Painel THEN um bloco "No tempo" SHALL mostrar, com o mesmo seletor de período de "Uso", o custo por pessoa em duas linhas ("média de quem usou" e "a mais cara") e as pessoas ativas em colunas; WHERE a meta veio THEN cada gráfico SHALL mostrá-la como linha tracejada com o rótulo "meta".
31. WHILE a série não tem turno na janela the bloco SHALL mostrar o vazio com "Nenhum uso neste período."; IF a série falha THEN só esse bloco SHALL mostrar o erro.
32. WHEN o administrador abre "Indicadores" no exemplo THEN a tela SHALL mostrar os cartões do critério 21 e, no lugar dos três da medição, a nota de `nota_medicao`.

### S4: Os eventos por dia, acima da tabela do registro (P2)

Quem abre "Registros" vê em que dias do mês os eventos aconteceram, por tipo, com os mesmos filtros da tabela.

**Acceptance Criteria**

33. The `switch` SHALL devolver `por_dia` (porta 7) em `GET /api/registros`, e a soma de `por_dia` por tipo SHALL ser igual ao número de linhas daquele tipo na lista devolvida no mesmo pedido.
    - `pessoa=ana` → só os eventos da Ana no gráfico e na tabela; `event_type=turn` → os outros tipos em zero; `modelo=strong-gemini` → só os turnos desse modelo; mês sem evento → todos os dias em zero
34. The `por_dia` SHALL seguir o alcance da tabela: o colaborador só os próprios eventos, o gestor os do setor, o administrador todos; the tipo "troca de pessoa" SHALL vir só para o administrador.
35. WHEN a pessoa abre "Registros" THEN um gráfico de colunas empilhadas por tipo SHALL aparecer acima da tabela, um dia por coluna, com as cores de tipo que as contagens já usam.
36. WHEN a pessoa muda o mês ou um filtro THEN o gráfico e a tabela SHALL mudar juntos, do mesmo pedido.
37. WHILE o mês não tem evento no alcance the gráfico SHALL não aparecer, e o vazio de hoje SHALL continuar; the gráfico SHALL não mostrar texto de conversa em nenhuma dica.

### S5: O ranking por rota e motivo (P2)

Quem abre a aba "Ranking" de "Uso" vê quem fez mais turnos no mês, em que rota e por qual motivo.

**Acceptance Criteria**

38. WHEN `GET /api/uso/ranking` é pedido THEN the `switch` SHALL devolver o ranking da porta 8 do mês de `month`, contando só eventos do tipo turno, com uma linha por pessoa que tem ao menos um turno.
39. The `linhas` SHALL vir ordenadas por `total` do maior para o menor; no empate, pelo nome e depois pelo e-mail; `posicao` começa em 1 e pessoas empatadas recebem posições seguidas.
    - Ana 5, Bruno 5, Carla 9 → Carla 1, Ana 2, Bruno 3
40. The `motivos` de cada linha SHALL trazer a frase gravada em `route_reason`, a rota e o total, do maior para o menor, e a soma dos motivos SHALL ser igual a `total`; nenhum texto de conversa SHALL entrar.
    - três turnos "havia CPF na mensagem" e dois "pedido curto e direto" → dois motivos, 3 e 2, total 5
41. The ranking SHALL seguir o alcance de `GET /api/uso`: o colaborador recebe só a própria linha, com `posicao` nula; o gestor, as pessoas com turno gravado no setor dele, contando só esses turnos; o administrador, a empresa.
42. WHEN a pessoa abre "Uso", aba "Ranking" THEN a tela SHALL mostrar, por linha, a posição, o avatar e o nome, o total e os turnos por rota com o ícone e a cor de cada rota; WHEN ela abre uma linha THEN os motivos SHALL aparecer com o total de cada um.
43. WHILE o mês não tem turno no alcance the aba SHALL mostrar o vazio com um ícone e "Nenhum turno neste mês."; WHILE carrega, um `Skeleton` de lista; IF falha, o erro só nesse bloco.
44. The chave `ranking` SHALL entrar em `web/src/routes.tsx` para os três perfis, como aba de "Uso", e `switch/jornada.py` SHALL ter a ajuda dela; the endereço `#/ranking` SHALL abrir "Uso" na aba "Ranking".
45. WHEN a pessoa abre o ranking no exemplo THEN the tela SHALL mostrar as 40 pessoas fictícias no alcance do perfil, com a lista rolando dentro do bloco quando passa de dez linhas.

### S6: Os documentos separam o medido do exemplo (P2)

Quem lê as entregas sabe que o produto tem séries no tempo, que existe um segundo endereço só com dados fictícios, e que nenhum número dele é medido.

**Acceptance Criteria**

46. The `README.md` SHALL dizer, em "Como rodar", que `docker compose up --build` sobe também o produto de exemplo em `http://localhost:8001`, com que e-mail e senha se entra nele, e que ele é só de leitura.
47. The `README.md`, `docs/03-sistema.md` e `docs/glossario-e-decisoes.md` SHALL dizer que todo número do segundo endereço é fictício, que o produto da demonstração mostra só o medido, e que nenhum número de exemplo entra no relatório de impacto, no contrato nem no case.
48. The `docs/02-contrato-de-sucesso.md` SHALL deixar de listar "evolução no tempo" como fora de escopo, mantendo fora a projeção de economia dos 200 colaboradores como resultado medido; the frase "Nenhum número foi digitado no banco." SHALL continuar, dita do banco medido.
49. IF um arquivo de `docs/01` a `docs/06` ou o README apresenta como medido um número que só existe no banco de exemplo THEN the build SHALL parar antes do commit; the `CHANGELOG.md` SHALL ganhar a entrada desta rodada.
50. IF `docs/06-case.md` muda THEN the build SHALL imprimir `docs/06-case.pdf` de novo pelo caminho do item 89 do STATE e avisar o autor de que a assinatura vale para a versão nova.
51. IF um arquivo versionado por este plano cita empresa, cliente ou projeto de terceiros, ou a origem do material de referência THEN the build SHALL parar antes do commit.

## Design

Vale para S1 a S5. O Gate do `DESIGN.md` decide se cada tela está pronta; a tela é usada no browser em 1440 px e em 390 px, claro e escuro. As séries são usadas sobre o banco de exemplo gerado numa pasta temporária, e sobre uma cópia temporária do banco medido para conferir o caso de um dia só.

| Tela | Elemento focal | Padrões do showcase compostos | Motion | Estados |
| --- | --- | --- | --- | --- |
| "Uso no tempo" | As barras empilhadas por rota | `showcase/src/pages/Logs.tsx:250-296` (colunas empilhadas com `colorField` e `stack`, legenda no topo), `showcase/src/pages/Indicators.tsx:146,189-198` (`Segmented` de período no canto do cartão), `showcase/src/components/LazyMount.tsx:8-16` | o gráfico monta só perto da janela; nenhuma animação nova | carregando, vazio do período, erro por bloco |
| "Indicadores no tempo" | A linha "a mais cara" contra a meta | `showcase/src/pages/Summaries.tsx:60-64` (linha no tempo), `showcase/src/pages/Indicators.tsx:135` (linha de referência com `annotations`), `:201-216` (duas séries com `colorField`) | o mesmo | carregando, vazio, erro por bloco, sem meta (exemplo e períodos que não são mês) |
| Faixa "Dados de exemplo" | A própria faixa, fixa no topo | `showcase/src/pages/feedback-parts/Alerts.tsx:122-130` (`Alert` em faixa), `showcase/src/pages/Login.tsx:593` (aviso de ambiente na entrada) | nenhum | exemplo (aparece), medido (não existe) |
| Gráfico do registro | As colunas do dia com mais eventos | `showcase/src/pages/Logs.tsx:250-296` | o mesmo de "Uso no tempo" | mês sem evento: sem gráfico, vazio de hoje |
| Ranking | A primeira linha, com a posição 1 | `showcase/src/pages/Summaries.tsx:248-262` (posição em `Badge`, destaque nos três primeiros), `showcase/src/pages/DataDetails.tsx` (linha que se abre) | `Reveal` de hoje | carregando, vazio do mês, erro por bloco, colaborador com uma linha só |

Cores das rotas no gráfico, fixadas na S1 em `web/src/theme/chart-theme.ts`: a forte em `accent` (o amarelo que o chat dá a ela); a de número e a simples, que no chat são pílulas neutras, em dois neutros do modo (claro: `light.text` e `sidebarTextMuted`; escuro: `dark.text` e `tone.dark.slate`), com a legenda nomeando cada uma. A dica do gráfico é por período, com as três rotas juntas, e abre também pelo teclado: Tab foca o gráfico, as setas andam entre os períodos com uso, Esc fecha.

Cores: as três rotas usam, no gráfico, as cores que `web/src/components/Turno.tsx` já dá a cada rota, tiradas do tema; os tipos de evento usam os tons de `web/src/pages/Registros.tsx:65-70`. Verde e vermelho não são série (`DESIGN.md`). No escuro, o cartão focal amarelo de "Uso" e de "Indicadores" continua sendo o de hoje; o gráfico fica em cartão de superfície. Armadilhas do showcase que valem aqui: não sobrescrever `axis` nem `legend` no objeto `theme` do G2; passar objetos com `xField` e `yField`, nunca lista de números. Nada do showcase é importado; `showcase/src/data.ts` e `showcase/src/mocks/` não são copiados.

## Out of scope

| Excluded | Why |
| --- | --- |
| Comparação entre setores | Out do PRD (linha 110) |
| Ranking de temas por pessoa | Out do PRD (linha 111): o tema só sai do texto da conversa |
| Intervalo livre de datas, exportar série ou gráfico | Resposta 14; fora do pedido |
| Perguntar, criar pessoa ou mudar limite no exemplo | Resposta 12: o exemplo é só de leitura |
| "Simulador" e os cartões da medição no exemplo | Resposta 21 |
| Ligação do produto medido para o de exemplo | O PRD pede as duas aberturas à parte; uma ligação poria o exemplo a um clique da tela medida |
| Dado sintético no banco medido | AD-056 |
| Série por hora, projeção e tendência | O PRD pede dia, semana, mês e ano, e a projeção de economia segue fora |
| Troca de setor e de perfil na interface | R3c; o exemplo traz uma pessoa que mudou de setor, gravada pelo gerador |
| Subir o serviço novo no Compose de pé, reconstruir a imagem | Pede um sim próprio do autor, depois do passe de correção |
| Firefox, WebKit e leitor de tela | Não verificados, como nas rodadas anteriores |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Como o exemplo abre | Segundo endereço, porta 8001, só de leitura | Resposta 12 | y |
| De onde vêm os dados | Gerador de semente fixa: 40 pessoas, 5 setores, 12 meses, as situações da resposta | Resposta 13 | y |
| Períodos e janelas | Uma barra por período, janela fixa; abre em "Dia" | Resposta 14 | y |
| Série de "Indicadores" | Média de quem usou e a mais cara, com a meta só por mês; ativas em colunas | Resposta 15 | y |
| Ranking | Aba de "Uso", por total de turnos, empate pelo nome | Resposta 16 | y |
| "Indicadores" e "Simulador" no exemplo | Só o que sai do banco de exemplo; sem "Simulador" | Resposta 21 | y |
| A troca de pessoa no gráfico do registro | Conta como um quinto tipo, só para o administrador | Respostas 3 e 5 | y |
| O dia de um evento | O dia escrito em `created_at`, como está gravado; o build confere o fuso desse campo antes de fechar a S1 e escreve o que achou | O registro não é reescrito; converter fuso mudaria o dia de turnos já gravados | y |
| Os cinco setores do exemplo | Financeiro, Jurídico, RH, Comercial e Operações; o setor sem uso é o RH, como no medido | Mantém a leitura do produto medido | y |
| Pessoas do exemplo | Nenhuma com o nome ou o e-mail do elenco medido | Um número fictício não pode parecer de alguém que tem número medido | y |
| Quem entra no exemplo | Todas as 40 com a senha de `SWITCH_DEMO_PASSWORD`; o administrador do exemplo no README | É como o elenco entra hoje | y |
| O gerador pára no dia em que roda | Gera até o dia da geração; o arquivo fica no volume e não é regerado | O ensaio e a banca veem o mesmo banco | y |
| O alternador de "Uso no tempo" | "Tokens" e "Custo", aberto em "Tokens" | A resposta 14 pede a alternância; o limite é em tokens | y |
| Empate no ranking | Posições seguidas, sem posição repetida | A resposta 16 diz "empate pelo nome" | y |
| Revisão | Uma, por subagente novo do Opus 5.5, ao fim da S6 | AD-004 | y |

**Open questions:** none - all resolved or logged above.

**Fuso de `created_at` (conferido na S1, lendo o código e os testes, sem abrir o banco medido):** `switch/store.py` grava `created_at` e `month_key` do mesmo instante, `datetime.now().astimezone()`, isto é, a hora local do processo com o deslocamento escrito (`2026-11-30T23:59:00-03:00`); `add_event` com `at` também passa por `.astimezone()`. O dia de um evento é, então, `created_at[:10]`, do mesmo relógio que decide o mês, e a soma de "Dia" num mês fecha com `GET /api/uso` do mesmo mês (teste `test_day_series_of_a_month_sums_to_what_uso_shows`). A imagem do Compose (`python:3.12-slim`) não define `TZ`, então o `switch` no contêiner grava em UTC; o relógio da suíte está em -03:00 (`tests/conftest.py`). Nada é convertido: um turno gravado às 22:30 de Brasília num contêiner em UTC fica no dia seguinte, como já fica no mês. `series.py` lê o dia como está escrito.

## Testes

Os que existem e mudam, cada um com o critério que o faz mudar.

| Teste | Afirma hoje | Passa a afirmar | Critério |
| --- | --- | --- | --- |
| `tests/test_ajuda.py:26-28` `test_reads_the_route_keys_from_the_front` | 13 chaves de rota | 14, com `ranking` | 44 |
| Os testes que fixam as chaves do corpo de `GET /api/registros` | As chaves de hoje | Com `por_dia` | 33 |
| Os testes que fixam as chaves de `GET /api/sessao` e de `POST /api/entrar` | As chaves de hoje (e as da R3a) | Com `exemplo` | 20 |

Não mudam: os testes de `GET /api/uso` (o resumo do mês não muda), os de `GET /api/indicadores` sem `SWITCH_EXEMPLO`, `tests/test_readme.py` (nenhuma variável nova no `.env.example`: `SWITCH_EXEMPLO` vive só no Compose), os de limite, rota e registro.

Novos, no `pytest`: as janelas e a soma da série, com a igualdade contra `GET /api/uso` (1 a 5); o gerador determinístico, as 40 pessoas e cada situação (12 a 18); as duas paradas de subida da porta 3, com o banco intacto (13); a recusa de escrita no exemplo, rota por rota, a partir da lista de rotas do próprio app (19); `GET /api/ambiente` e `exemplo` (20); "Indicadores" e "Simulador" no exemplo (21); o serviço do Compose sem `./data` e sem chave (26); a série de "Indicadores" (27 a 29); `por_dia` contra a lista (33, 34); o ranking, a ordem e o alcance (38 a 41). O front não tem executor de teste: os critérios de tela se provam no browser.

## Prazo e corte

- Ordem de construção: S1, S2, S3, S4, S5, S6. É o inverso da fila de corte: o ranking sai primeiro, depois o gráfico do registro, depois as séries e o exemplo.
- Esta rodada começa depois do passe de correção da R3a. Se a R3a não tiver construído a S4 (a troca no registro), o critério 34 fica com quatro tipos e a linha da troca espera.
- Cada fatia fecha com `python -m pytest`, `npm run typecheck` e `npm run build` em `web/` passando, o commit e o push no `main` (AD-040). Fatia com tela é usada no browser antes de fechar.
- O `data/switch.db` não é aberto para escrita. O banco de exemplo do build é gerado numa pasta temporária; `data-exemplo/` só nasce na máquina quando o autor der o sim para subir o serviço novo no Compose.
- As frases de tela e os documentos da S6 passam pela `humanizer` antes do commit, sem mudar número, critério ou decisão.

Risco dito ao autor: `@ant-design/charts` é a primeira dependência nova do front desde 02/12 e aumenta o pacote; o gráfico é carregado sob demanda para a entrada e o chat não pagarem por ele. O produto medido, com um dia de uso, mostra uma barra em "Dia" e uma em cada outra janela: a forma das séries só aparece no segundo endereço, e a fala da demonstração precisa dizer qual dos dois está na tela.

## Differences from the source

None - nenhuma captura veio com o pedido. O plano segue o PRD de 10/12/2026.

## Sources

- `.specs/features/versao-banca-r3b/request.md` e `.specs/features/versao-banca-r3/request.md` - o pedido
- `.prd/chat-corporativo-com-switch.md`, com as emendas de 10/12/2026 - o que o produto é
- `.specs/features/versao-banca-r3/plan.md` - as respostas do autor e as portas da R3a (o avatar, a troca no registro)
- `showcase/` - non-binding - user: "parecido com oq temos no showcase" - o padrão dos gráficos, do seletor de período e do ranking

Componentes e props, conferidos em 10/12/2026 nos tipos instalados de `web/node_modules/antd/es` (antd 6.7.0):

| Componente e prop | Onde foi confirmado |
| --- | --- |
| `Segmented`: `options`, `value`, `onChange` | `segmented/index.d.ts:37`; `@rc-component/segmented/lib/index.d.ts:22,23` |
| `Alert`: `title`, `type`, `showIcon`, `banner`, `description` | `alert/Alert.d.ts:31,48,54,65,74` |
| `Card`: `title`, `extra`, `loading` | `card/Card.d.ts:40,41,49` |
| `Empty`: `image`, `description` | `empty/index.d.ts:28,29` |
| `Skeleton`: `active`, `paragraph`, `title` | `skeleton/Skeleton.d.ts:33,40,41` |
| `Table`: `columns`, `dataSource`, `rowKey`, `pagination`, `scroll`, `size`, `expandable` | `table/InternalTable.d.ts:47,49,50,52,59`; `@rc-component/table/lib/Table.d.ts:51,58`; `expandedRowRender` em `@rc-component/table/lib/interface.d.ts:149` |
| `Badge`: `count` | `badge/Badge.d.ts:20` |
| `Tabs`: `items`, `activeKey`, `onChange` | `tabs/index.d.ts:68`; `@rc-component/tabs/es/Tabs.d.ts:12-23`; já em uso nas abas de "Uso" |
| `Tag`: `color`, `variant`, `icon` | `tag/index.d.ts:29,30,36` |
| `Tooltip`: `title` | `tooltip/index.d.ts:85` |
| Ícones `BarChartOutlined`, `LineChartOutlined`, `TrophyOutlined`, `ExperimentOutlined` | os `.d.ts` existem em `web/node_modules/@ant-design/icons/lib/icons/` |

Gráficos: `@ant-design/charts` não está instalado em `web/`, então nenhuma prop dele está confirmada nos tipos do front. O que há é o uso no showcase, na versão 2.6.7 (`showcase/node_modules/@ant-design/charts/package.json:4`): `Column` com `data`, `xField`, `yField`, `colorField`, `stack`, `height`, `theme`, `scale` e `legend` (`showcase/src/pages/Logs.tsx:258-269`); `Line` com `data`, `xField`, `yField`, `height`, `theme` e `shapeField` (`showcase/src/pages/Summaries.tsx:63`); `colorField` com duas séries (`showcase/src/pages/Indicators.tsx:201-216`); `annotations` com `type: "lineY"` (`showcase/src/pages/Indicators.tsx:135`). A primeira tarefa da S1 é instalar a 2.6.7 em `web/` e conferir cada uma dessas props nos `.d.ts` de `web/node_modules/@ant-design/charts` e `@ant-design/plots`, escrevendo aqui o arquivo e a linha; prop que não estiver lá não é usada.

Conferido na S1, em 10/12/2026, nos tipos instalados de `web/node_modules` (`@ant-design/charts` 2.6.7, que resolve `@ant-design/plots` 2.6.8 e `@antv/g2` 5.4.9):

| Prop | Onde foi confirmado |
| --- | --- |
| `Column`, `Line` exportados | `@ant-design/charts/es/index.d.ts:2` (reexporta `@ant-design/plots`); `@ant-design/plots/es/components/index.d.ts:60` |
| `data`, `onReady` | `@ant-design/plots/es/interface.d.ts:49,28` |
| `xField`, `yField`, `colorField`, `shapeField`, `stack` | `@ant-design/plots/es/core/types/common.d.ts:15,19,31,35,43` |
| `height`, `autoFit` | `@ant-design/plots/es/core/types/common.d.ts:7,9` |
| `annotations` | `@ant-design/plots/es/core/types/common.d.ts:84` |
| `scale`, `animate`, `tooltip`, `axis`, `legend`, `theme` | `@antv/g2/lib/spec/mark.d.ts:49,54,56,57,58,63` |
| `tooltip.title` e `tooltip.items` com função | `@antv/g2/lib/spec/component.d.ts:49-72` |
| `Skeleton.Node`, `Skeleton.Input` | `antd/es/skeleton/Skeleton.d.ts:52,54` |

Nenhuma prop do material de referência faltou. `onReady` entrega o invólucro do `@ant-design/plots`; o gráfico G2 que abre a dica por código é o `chart` dele (`@ant-design/plots/es/core/base/index.js:69`).

`motion` 13.4.4: `useInView` para montar o gráfico perto da janela (padrão de `showcase/src/components/LazyMount.tsx:8-16`), e o `Reveal` já em uso.
