# Economia estimada na página de uso

**Approved**: <a ser escrito quando o autor aprovar>
**Settled mid-build:** none
**Review:** <a ser escrito quando a revisão for enviada>
**Fix pass:** <a ser escrito quando o passe de correção for feito>

## Ordem

O pedido diz que o build começa pelo último item a sair da fila. Confere com o PRD: a regra de corte diz "Fila, do primeiro ao último a sair" e termina em "a leitura das conversas pelo gestor; a economia estimada na página de uso, ficando o custo por modelo" (`.prd/chat-corporativo-com-switch.md:73`). Em 12/12 os itens saem na ordem da fila, então o último a sair é o que mais vale ter pronto. A ordem do pedido (economia estimada, leitura das conversas pelo gestor, registro em tela própria) é a fila lida de trás para frente. Concordo com ela.

## Problem

O `switch` já calcula a economia estimada, mas a tela nova não a mostra. Hoje `GET /api/uso` devolve só o total do alcance de quem pergunta (`switch/usage.py:326`, `:330-361`): a empresa para o administrador, o setor para o gestor. Não há economia por setor nem por pessoa, e o PRD pede as duas: o gestor vê "Por pessoa e no total do setor: ... custo por modelo e economia estimada", e o administrador "Por setor e no total da empresa: os mesmos números" (`.prd/chat-corporativo-com-switch.md:153-154`). A tela "Uso" do `web/` não lê nenhum campo `estimated_*` (`web/src/pages/Uso.tsx:271-309`; o tipo `UsoEquipe` em `web/src/api.ts:64-72` não os tem). O custo da máquina só entra pela query `machine_monthly_usd`, que o front não manda, então a tela nunca mostra saldo; a frase "custo da máquina não incluído" fica solta no rodapé (`Uso.tsx:256-260`), longe de qualquer economia.

Quem paga é o autor na banca de 15/12/2026: a economia estimada é o último item da fila e o que sustenta, na tela, a aposta de que a troca custa menos. Sem ela, a página de uso mostra o custo e nunca o que a rota de número e a rota simples deixaram de gastar.

Quando isto estiver pronto, o administrador e o gestor abrem "Uso" e veem, no alcance deles, a economia estimada separada por rota (número e simples), o total, e o custo da máquina com o saldo ou "custo da máquina não incluído"; e veem a economia de cada setor e de cada pessoa ao lado do custo dela. O colaborador continua sem economia nenhuma.

## Levantamento

**Rodado em 03/12/2026:** `python -m pytest` na raiz: 194 passed, 2 avisos. `grep` por `estimated`, `machine` e `econom` em `switch/`, `web/src/` e `tests/`. `grep` das props nos tipos instalados em `web/node_modules/antd/es` (`antd` 6.7.0).
**Só lido:** os arquivos citados abaixo. Nada foi aberto no browser nesta sessão.

| PRD pede | O que já existe (conferido no código) | O que falta |
| --- | --- | --- |
| Economia na rota de número: tokens da máquina ao preço do forte | `switch/usage.py:330-345`: para cada evento `turn` de `numero`, `cost_usd("strong-gemini", prompt, completion)` menos o custo gravado (zero na máquina). Preço do forte em `switch/pricing.py:4-8` | nada na regra |
| Economia na rota simples: forte menos barato; turno antigo da máquina pelo preço inteiro do forte | mesmo laço: forte menos `cost_usd` gravado; o `local-qwen` com custo zero dá o preço inteiro (`tests/test_estimate.py:117-142`, `:161-180`) | nada na regra |
| As duas rotas separadas, sempre com "estimado" | `estimated_numero_label`, `estimated_simples_label`, `estimated_gross_label` com " estimado" (`usage.py:347-356`) | a tela nova não mostra |
| Custo da máquina e saldo, quando informado; senão "custo da máquina não incluído" | `parse_machine` (`usage.py:51-64`), `machine_label`, `machine_notice`, `estimated_net_*` (`usage.py:306-321`, `:357-360`); entra só por `?machine_monthly_usd=` em `GET /api/uso` (`switch/api.py:357-362`, `:595-614`) | um jeito de informar o custo que a tela nova use (pergunta P1); a frase e o saldo dentro do bloco da economia |
| Gestor: economia por pessoa e no total do setor | o total do setor sai porque `scope_snapshot` corta os eventos do gestor ao setor (`usage.py:395-407`) antes do `_estimate` | economia em cada linha de pessoa (`usage.py:216-242` não calcula) |
| Administrador: por setor e no total da empresa | total da empresa sai | economia em cada setor (`usage.py:209-258` não calcula) |
| Colaborador: só tokens, limite, custo e turnos dele | `_colaborador` (`usage.py:420-467`) não leva nenhum `estimated_*` nem `machine_*`; `tests/test_estimate.py:100-114` afirma que "estimado" não aparece | nada |
| Real ao lado do dólar (AD-030, AD-033) | `with_brl` (`usage.py:96-111`) já põe `_brl` e `_brl_label` em todo campo `*_usd` em texto, inclusive nos `estimated_*` | nada na API; a tela mostra |
| Tela "Uso" do administrador e do gestor | `Equipe` (`web/src/pages/Uso.tsx:271-309`): total do mês, custo por modelo, um cartão por setor com a tabela de pessoas; `Block` com carregando, erro e erro de desenho por bloco (`Uso.tsx:22-79`) | bloco "Economia estimada"; linha de economia no cartão do setor; coluna na tabela de pessoas; tipos em `web/src/api.ts` |
| V1 | `switch/page.py:164-177` desenha a economia do total em `/uso` | nada; continua lendo os campos do total, que não mudam |

Banco: nada. A economia sai de `usage_events`, que já guarda rota, modelo, tokens e custo de cada turno. Nenhuma tabela nem coluna nova.

## Shape

Reusa a regra que já existe em `switch.usage._estimate` e o `with_brl` da AD-033: a economia por setor e por pessoa é a mesma função chamada sobre os eventos de cada um, sem segunda fórmula. A regra (o que entra, o preço do forte, o desconto do custo gravado, a soma por setor e por pessoa, a máquina e o saldo) roda no `switch`, que `python -m pytest` alcança; o front só desenha os rótulos prontos, sem conta.

1. A tela "Uso" chama `GET /api/uso` -> `switch.api._usage` (exists) - lê o mês e o custo da máquina: da query, quando vier; senão da variável da porta 1 (P1); hand-off para o relatório
2. `switch.usage.scope_snapshot` (exists) - corta setores, pessoas e eventos ao alcance de quem pergunta
3. `switch.usage.report` (exists) - monta o total como hoje e, em cada setor e em cada pessoa, chama `_estimate` sobre os eventos dela (porta 2)
4. `switch.usage.present` (exists) - colaborador sai sem `estimated_*` nem `machine_*`; gestor sem `company`
5. `switch.usage.with_brl` (exists) - põe o real ao lado de cada `estimated_*_usd`
6. out: o JSON de `GET /api/uso`; `web/src/pages/Uso.tsx` (exists) desenha o bloco "Economia estimada", a linha de economia no cartão do setor e a coluna na tabela de pessoas

```mermaid
sequenceDiagram
    participant W as web Uso.tsx
    participant A as switch.api._usage
    participant S as switch.usage.scope_snapshot
    participant R as switch.usage.report
    participant P as switch.usage.present
    participant B as switch.usage.with_brl
    W->>A: 1. GET /api/uso (custo da máquina: query ou variável)
    A->>S: 2. recorta ao alcance
    S->>R: 3. total, setores e pessoas, cada um com _estimate
    R->>P: 4. tira o que o perfil não vê
    P->>B: 5. real ao lado do dólar
    B-->>W: 6. JSON com estimated_* no total, no setor e na pessoa
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | nada: "economia estimada" continua com o sentido do PRD e de `_estimate` |
| stored data | nada a migrar; nenhum dado gravado muda |
| readers | `web/src/pages/Uso.tsx` (critérios 1 a 14 e 16 a 19); `switch/page.py` da V1 lê só os campos do total, que não mudam (critério 20); `switch/indicators.py:111-120` lê `people[].cost_usd` e ignora campo novo (critério 21) |

```mermaid
erDiagram
    sectors ||--o{ users : "tem"
    users ||--o{ usage_events : "gera"
    sectors ||--o{ usage_events : "soma"
```

New: nothing - read only. A economia é calculada a cada pedido a partir de `usage_events`.

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `GET /api/uso` (assinatura de saída muda) | `month` (opcional), `machine_monthly_usd` (opcional, como hoje); sem a query, o custo da máquina vem de `SWITCH_MACHINE_MONTHLY_USD` (P1) | como hoje, e mais: em cada `sectors[]`, `estimated_numero_*`, `estimated_simples_*`, `estimated_gross_*` (`_usd`, `_label` e, com cotação, `_brl`, `_brl_label`); em cada `sectors[].people[]`, `estimated_gross_*` (e os dois por rota se P2 pedir) | `200`; `422` com mês ou query de máquina inválidos, como hoje; `401` sem sessão | administrador (empresa) e gestor (setor); colaborador recebe a forma de hoje, sem economia; sem sessão, 401 "Entre com seu e-mail e senha." |

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Custo da máquina informado por quem instala (se P1 = recomendada) | variável `SWITCH_MACHINE_MONTHLY_USD`, número em dólar com ponto ou vírgula, lida a cada pedido; no `docker-compose.yml` `SWITCH_MACHINE_MONTHLY_USD: ${SWITCH_MACHINE_MONTHLY_USD:-}` e no `.env.example` vazia; vazia, inválida ou negativa conta como não informada | campo na página de uso, como na V1: um número digitado na tela muda o saldo para quem digitou, e o PRD tira de Out os "números de exemplo digitados na página de uso"; só a query, sem variável: a tela nova nunca mostraria o saldo |
| 2. Nome dos campos novos na resposta, que o front lê | os mesmos nomes do total: `estimated_numero_usd`, `estimated_numero_label`, `estimated_simples_usd`, `estimated_simples_label`, `estimated_gross_usd`, `estimated_gross_label` dentro de cada `sectors[]`; `estimated_gross_usd` e `estimated_gross_label` dentro de cada `people[]`; sem `estimated_net_*` no setor nem na pessoa | um objeto `economia: {...}` aninhado: dois nomes para a mesma coisa entre o total e o setor; saldo por setor ou por pessoa: o custo da máquina é da empresa e dividi-lo seria uma regra que o PRD não tem |

- Nothing else in this change is hard to reverse

## Criteria

### S1: Bloco "Economia estimada" no total, com a máquina (P1)

O administrador e o gestor abrem "Uso" e leem, no alcance deles, a economia separada por rota, o total, e a máquina com o saldo ou a frase de que ela não está incluída.

**Acceptance Criteria**

1. WHEN o administrador abre "Uso" THEN a tela SHALL mostrar o bloco "Economia estimada" com, do mês corrente e da empresa toda, as linhas "Rota de número: <valor>", "Rota simples: <valor>" e "Total bruto: <valor>", cada valor com a palavra "estimado", tirados de `estimated_numero_label`, `estimated_simples_label` e `estimated_gross_label`
   - Ana com um turno simples na máquina (500 + 200, custo 0) e um de número (1000 + 500) → "Rota simples: US$ 0,006 estimado", "Rota de número: US$ 0,014 estimado", "Total bruto: US$ 0,02 estimado"
2. WHEN um gestor abre "Uso" THEN o mesmo bloco SHALL mostrar a economia só do setor dele
   - Helena com os turnos da Ana → "Total bruto: US$ 0,02 estimado"; Igor, de outro setor sem turnos → "Total bruto: US$ 0,00 estimado"
3. The `switch` SHALL somar na economia só eventos `turn` das rotas de número e simples; turno da rota forte, "bloqueado por limite", "entrada recusada" e "anexo recusado" SHALL NOT entrar
   - um turno forte de 500 + 200 com custo US$ 0,006 ao lado dos dois do critério 1 → o total continua US$ 0,02; um `blocked_by_limit` → não muda nada
4. The `switch` SHALL calcular a economia de um turno simples como o preço do modelo forte para os tokens dele menos o custo gravado do turno, e a de um turno de número como o preço do forte inteiro
   - simples em `cheap-gemini` (500 + 200, custo US$ 0,000425) → "US$ 0,005575 estimado"; simples antigo em `local-qwen` com custo 0 → "US$ 0,006 estimado", o preço inteiro do forte
5. IF o custo da máquina não foi informado (P1: variável ausente, vazia, não numérica ou negativa) THEN o bloco SHALL mostrar "custo da máquina não incluído", SHALL NOT mostrar saldo, e a frase SHALL aparecer uma vez só na página
   - variável ausente → frase; "abc" → frase; "-1" → frase; "1.000,50" → frase
6. WHEN o custo da máquina foi informado (P1) THEN o bloco SHALL mostrar "Máquina no mês: <valor>" e "Saldo estimado: <total bruto menos a máquina> estimado", e SHALL NOT mostrar "custo da máquina não incluído"
   - máquina 100 e total bruto US$ 0,02 → "Máquina no mês: US$ 100,00" e "Saldo estimado: -US$ 99,98 estimado"; máquina "0" → "Máquina no mês: US$ 0,00" e saldo igual ao total bruto
7. WHEN `GET /api/uso` recebe `machine_monthly_usd` na query THEN a query SHALL valer no lugar da variável, e uma query inválida SHALL continuar respondendo 422 "Informe o custo da máquina em dólares."
   - variável 100 e query 50 → "Máquina no mês: US$ 50,00"; query "abc" → 422
8. WHERE `SWITCH_USD_BRL` está definida THEN cada valor do bloco SHALL ter embaixo o real com "estimado" e a cotação, pela regra da AD-033
   - cotação 5,50 e total bruto US$ 0,02 → "R$ 0,11 estimado, cotação de R$ 5,50"; sem a variável → só dólar
9. WHEN o colaborador abre "Uso" THEN nem a resposta de `GET /api/uso` nem a tela SHALL trazer economia, custo da máquina, saldo ou "custo da máquina não incluído", com ou sem a variável da máquina
   - Ana com máquina 100 → a resposta não tem campo `estimated_*` nem `machine_*`, e a palavra "estimado" só aparece no real do custo próprio, quando há cotação
10. IF não há nenhum turno das rotas de número e simples no alcance e no mês THEN o bloco SHALL mostrar, no lugar das três linhas, um vazio com ícone e "Nenhum turno nas rotas de número e simples neste mês. A economia aparece depois da primeira resposta nessas rotas.", e SHALL continuar mostrando a máquina e o saldo, ou a frase da máquina
11. WHILE `GET /api/uso` não respondeu THEN o bloco SHALL mostrar um `Skeleton` com três linhas; IF a resposta falha ou o bloco quebra ao desenhar THEN o erro SHALL ficar só nele, com "Tentar de novo", e os outros blocos de "Uso" SHALL continuar de pé
12. WHEN o administrador ou o gestor usa "Uso" THEN o bloco SHALL ser o maior número do bloco no claro, o elemento focal da página SHALL continuar o total do mês (cartão amarelo no escuro), e o bloco SHALL caber em 390 px sem rolagem lateral
13. WHEN a Helena pergunta no chat uma pergunta curta e direta e uma com CPF formatado e depois abre "Uso" THEN o "Total bruto" SHALL subir exatamente a soma da economia dos dois turnos novos, igual à conta do critério 4 com os tokens que o turno mostra no chat
14. The tela SHALL ter sido usada no browser, com o `switch` real noutra porta e o gateway falso, como administrador e gestora em 1440 px e 390 px, claro e escuro, e como colaboradora em 1440 px claro, com o carregando e o erro do bloco abertos por stub

### S2: Economia por setor e por pessoa (P1)

O administrador vê a economia de cada setor; o administrador e o gestor veem a de cada pessoa, ao lado do custo dela.

**Acceptance Criteria**

15. The `switch` SHALL pôr em cada setor de `GET /api/uso` os campos `estimated_numero_*`, `estimated_simples_*` e `estimated_gross_*`, e em cada pessoa `estimated_gross_*`, calculados pela mesma regra dos critérios 3 e 4 sobre os eventos do setor e da pessoa no setor
    - Ana (Financeiro) simples na máquina US$ 0,006 e Bruno (Financeiro) número US$ 0,014 → Financeiro "US$ 0,02 estimado", Ana "US$ 0,006 estimado", Bruno "US$ 0,014 estimado", Jurídico "US$ 0,00 estimado"
16. The soma do `estimated_gross_usd` dos setores SHALL ser igual ao da empresa, e a soma das pessoas de um setor SHALL ser igual à do setor quando todos os turnos do setor são de pessoas dele
    - os turnos do critério 15 → 0,006 + 0,014 = 0,02 no setor e na empresa; um turno gravado com o setor Jurídico de uma pessoa que hoje é do Financeiro → conta no Jurídico (o setor do evento) e não aparece na linha dela no Financeiro, como o custo dela já faz em `usage.py:220-222`
17. WHEN o administrador abre "Uso" THEN cada cartão de setor SHALL mostrar "Economia estimada: <valor> estimado" junto do custo, e a tabela de pessoas SHALL ter a coluna "Economia estimada" com o valor da pessoa (o desenho por rota depende de P2; a coluna para o administrador depende de P3)
18. WHEN o gestor abre "Uso" THEN a tabela de pessoas do setor dele SHALL ter a coluna "Economia estimada" e a resposta SHALL NOT trazer economia de outro setor
    - Helena → só Financeiro; Igor → só Jurídico, com "US$ 0,00 estimado" e "nenhum uso neste mês"
19. WHERE `SWITCH_USD_BRL` está definida THEN a economia do setor e da pessoa SHALL ter o real embaixo, como o custo da mesma linha
20. The `/uso` da V1 SHALL continuar mostrando "Rota simples", "Rota de número", "Total bruto" e o saldo como hoje (`tests/test_estimate.py:45-114` sem mudança)
21. The painel `GET /api/indicadores` SHALL continuar com os mesmos números (`tests/test_indicadores.py` sem mudança)
22. The tela SHALL ter sido usada no browser como no critério 14, com a soma das linhas conferida contra o "Total bruto" do bloco da S1 na mesma tela

## Design

Nenhuma captura veio com o pedido. A tela segue o `DESIGN.md` e o padrão de "Uso" que o núcleo já montou. O Gate do `DESIGN.md` fecha a tela.

| Peça | Elemento focal (o que se lê em dois segundos) | Padrões compostos | Motion | Estados |
| --- | --- | --- | --- | --- |
| Bloco "Economia estimada" (S1) | o "Total bruto" em `display` 30 px 700, com as duas rotas embaixo | `Block` de `web/src/pages/Uso.tsx:57-79` (título, carregando, erro por bloco); `BigNumber` de `Uso.tsx:109-116`; linhas de valor com o `Dinheiro` de `Uso.tsx:82-94`; KPI de `showcase/src/components/StatCard.tsx:27-71` sem a pílula de variação | entrada ao rolar pelo `Reveal` (`web/src/components/motion.tsx:16`) e contagem até o valor pelo `CountUp` (`motion.tsx:32`), já com `prefers-reduced-motion`; nada novo | carregando (`Skeleton` de três linhas), vazio (critério 10, ícone `FundOutlined`), erro do bloco, com e sem máquina, com e sem cotação |
| Linha no cartão do setor e coluna na tabela de pessoas (S2) | o custo continua o número do cartão; a economia é a segunda linha | `SectorCard` (`Uso.tsx:148-175`) e `PeopleTable` (`Uso.tsx:127-146`), com `scroll.x` aumentado para a coluna nova | nenhum | setor sem uso ("US$ 0,00 estimado" e "nenhum uso neste mês"), com e sem cotação |

O bloco entra na linha do total e do custo por modelo; o lugar exato e se ele divide a coluna com "Custo por modelo" ficam com o build, dentro do `gutter` de 16 px. A frase "custo da máquina não incluído" sai do rodapé (`Uso.tsx:256-260`) e vai para o bloco, para aparecer uma vez só. O bloco não ganha amarelo: o cartão focal do escuro continua sendo o total do mês. Verde e vermelho não entram: o saldo negativo é texto comum com o sinal de menos, porque não é estado nem delta. As frases novas (critério 10 e os rótulos das linhas que não vêm da V1) passam pela `humanizer` no build.

## Out of scope

| Excluded | Why |
| --- | --- |
| Economia para o colaborador | O PRD dá a ele tokens, limite, custo e turnos, e mais nada (`.prd/chat-corporativo-com-switch.md:152`); o teste atual já afirma isso |
| Economia por turno no registro ou no chat | O registro em tela própria é outro item da fila, com plano próprio |
| Saldo por setor ou por pessoa | O custo da máquina é da empresa; o PRD não o divide (Landing 2) |
| Escolher outro mês na tela | O núcleo mostra só o mês corrente em "Uso"; a API já aceita `month` |
| Mudar a regra da economia, `decide`, as palavras-chave, o limite, o registro ou a frase de segurança | Não se reabre (pedido e `CLAUDE.md`); `switch/router.py` e `switch/limits.py` ficam fora do diff |
| Usar com o Compose e os modelos de verdade | As portas 8000, 4000 e 11434 estão com outro Compose e não há `.env`; o build usa o `switch` real noutra porta com gateway falso, e o uso de verdade fica com o autor, como no núcleo |
| Tirar a query `machine_monthly_usd` | A `/uso` da V1 depende dela até `switch/page.py` sair |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Rótulos das linhas | "Rota de número", "Rota simples", "Total bruto", "Máquina no mês", "Saldo estimado", copiados da V1 (`switch/page.py:168-174`) | a mesma página, nos dois fronts, diz a mesma coisa enquanto a V1 estiver de pé | n |
| Query e variável juntas | a query vale no lugar da variável (critério 7) | a `/uso` da V1 manda a query; a tela nova não manda e lê a variável | n |
| Variável inválida | conta como não informada, sem 422 | é a regra da cotação na AD-033: um valor errado de quem instala não derruba a página | n |

**Open questions:**

- P1 (blocks): Como o custo mensal da máquina entra na tela nova? Recomendado: uma variável `SWITCH_MACHINE_MONTHLY_USD`, informada por quem instala, como a cotação (AD-030); sem ela a página diz "custo da máquina não incluído". Motivo: o PRD pede o saldo "quando esse custo for informado", e hoje só a query da V1 informa; um campo na tela seria um número digitado na página de uso, que o PRD tira, e mudaria o saldo para quem digitou. Na demo a variável fica vazia (AD-012: não há máquina da empresa), então a banca vê a frase, e o saldo fica provado pelo teste. Outras saídas: campo na tela, como na V1; ou nenhum jeito, e a tela sempre mostra a frase.
- P2 (blocks): Na linha de cada setor e de cada pessoa, a economia sai num valor só ou separada por rota? Recomendado: no setor, as duas rotas e o total, como no bloco; na tabela de pessoas, um valor só, o total. Motivo: o PRD diz "As duas rotas aparecem separadas" na definição da economia, e o bloco e o cartão do setor cumprem isso; duas colunas a mais na tabela de pessoas a fazem rolar de lado já em 1440 px, e a separação por pessoa não muda decisão de ninguém.
- P3 (blocks): O administrador também vê a economia de cada pessoa, na tabela de pessoas de cada setor? Recomendado: sim. Motivo: o administrador já vê o custo de cada pessoa nessa tabela (núcleo, critério 14), o PRD diz que ele vê "os mesmos números" do gestor, e esconder a coluna só dele seria uma regra de perfil a mais.

## Prazo e corte

Cabe até 08/12. A regra já existe e está testada; o trabalho é chamar `_estimate` por setor e por pessoa, ler a variável da máquina, e desenhar um bloco, uma linha e uma coluna numa tela que já tem carregando, erro e vazio. Estimativa: S1 meio dia com o uso no browser, S2 outro meio dia, revisão e passe de correção no terceiro meio dia. Fica até 05/12 e sobra 06 e 07/12 para o plano e o build da leitura das conversas pelo gestor.

Se apertar, o corte é na S2, de baixo para cima: primeiro a coluna da pessoa, depois a linha do setor. A S1 sozinha cumpre a frase do PRD para o total ("economia estimada", as duas rotas separadas, a máquina), mas não o "por pessoa" do gestor nem o "por setor" do administrador. Se nem a S1 couber, o item sai pela regra de corte e fica o custo por modelo, que o núcleo já mostra.

## Differences from the source

None - nenhuma captura veio com o pedido; a fonte é o PRD.

## Sources

- `.prd/chat-corporativo-com-switch.md:58-59` (página de uso, economia estimada), `:73` (fila da regra de corte), `:152-154` (alcance de cada perfil em "Uso"), `:159` (economia, máquina e saldo) - binding - o que a página mostra e a quem
- `.specs/STATE.md` AD-012 (sem máquina da empresa; sem valor, "custo da máquina não incluído"), AD-014 (economia da rota simples: forte menos o barato gravado; turnos antigos não regravados), AD-030 e AD-033 (real ao lado do dólar, cotação informada por quem instala), AD-035 (`Uso` e a conta somam com o mesmo `_add`) - binding
- `DESIGN.md` (Components, Estados de bloco, Movimento, Gate) - binding - a aparência e o Gate da tela
- `.specs/features/nucleo-chat/plan.md` (Design de "Uso") e `review.md` - non-binding - o que o núcleo entrega
- `showcase/src/components/StatCard.tsx:27-71` - padrão de KPI (número 700, `CountUp`), copiado sem a pílula de variação

Componentes e props, conferidos nos tipos instalados em `web/node_modules/antd/es` (`antd` 6.7.0, a mesma do showcase) em 03/12/2026. Todos já são usados em `web/src/pages/Uso.tsx`; nenhum componente novo entra.

| Componente | Props | Onde foi confirmado |
| --- | --- | --- |
| `Card` | `title`, `extra`, `styles` | `card/Card.d.ts:40`, `:41`, `:66` |
| `Flex` | `vertical`, `gap`, `wrap`, `align`, `justify` | `flex/interface.d.ts:8`, `:14`, `:10`, `:12`, `:11` |
| `Typography.Text` | `type`, `strong` | `typography/Base/index.d.ts:88`, `:96` |
| `Table` | `columns` (com `align`), `dataSource`, `rowKey`, `pagination={false}`, `size`, `scroll` | `table/InternalTable.d.ts:49`, `:47`, `:50`, `:52`, `:59`; `table/interface.d.ts:188` |
| `Skeleton` | `active`, `title`, `paragraph` | `skeleton/Skeleton.d.ts:33`, `:40`, `:41` |
| `Empty` | `image`, `description`, `Empty.PRESENTED_IMAGE_SIMPLE` | `empty/index.d.ts:28`, `:29`, `:39` |
| `Alert` | `type`, `showIcon`, `title`, `description`, `action` | `alert/Alert.d.ts:31`, `:65`, `:48`, `:54`, `:80` |
| `FundOutlined`, `BarChartOutlined` | ícones | `@ant-design/icons` 6.3.4; `BarChartOutlined` já em `Uso.tsx:1`; `FundOutlined` em `web/node_modules/@ant-design/icons/es/icons/FundOutlined.js` |
| `Reveal`, `CountUp` | `index`; `value`, `format` | `web/src/components/motion.tsx:16`, `:32` |
