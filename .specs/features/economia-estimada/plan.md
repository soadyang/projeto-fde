# Economia estimada na página de uso

**Approved**: 2026-12-03 - user: "aprovado, pode commitar"
**Settled mid-build:** 03/12/2026, depois da revisão - user: "critério 12: reescrever como recomendado". O critério 12 passou a dizer o que a tela faz: o erro de desenho fica só no bloco; a falha de `GET /api/uso` aparece em cada bloco que lê a chamada, cada um com "Tentar de novo"
**Build:** S1 (critérios 1 a 15) no commit "S1 da economia estimada". Decisão que outlive a fatia: AD-038. `tests/test_economia.py` cobre os critérios 1 a 10 no `switch`; em `tests/test_estimate.py` só mudaram as linhas da gestora com a máquina informada, que agora afirmam a frase e a ausência de "Máquina no mês" e "Saldo estimado" (P4); nenhum outro teste mudou. A suíte tem 217 testes passando; `tsc -b` e o build do `web/` passam. Achado e corrigido na fatia, com teste: `format_brl` escrevia "R$ -US$ 549,89" para valor negativo, o que quebraria o saldo em real (critério 9); agora escreve "-R$ 549,89". Usado no browser (critério 15) com o `switch` real e um gateway falso que demora 1 s e devolve 300 + 200 tokens, porque o Compose desta pasta não sobe aqui: porta 8014 sem variáveis, 8015 com `SWITCH_MACHINE_MONTHLY_USD=100` e `SWITCH_USD_BRL=5,50`, 8016 com banco vazio. Administrador e gestora em 1440 e 390 px, claro e escuro, nas portas 8014 e 8015; a Ana em 1440 px claro nas duas; o vazio no 8016 (administrador, 1440 claro e 390 escuro) e com o Igor no 8014; o carregando (resposta atrasada 4 s, `Skeleton` de três linhas), o erro de rede (500) e o erro de desenho (rótulo inválido) por stub, com "Tentar de novo". Critério 14: a Helena perguntou "O que é uma nota de débito?" (rota simples, `cheap-gemini`) e uma pergunta com CPF formatado (rota de número, `local-qwen`), e o "Total bruto" foi de US$ 0,02 para US$ 0,030025, a soma de 0,004825 e 0,0052. Limites conhecidos da S1: (1) nenhuma pergunta passou por modelo de verdade; os tokens são os do gateway falso; (2) com o 500, os quatro blocos de "Uso" mostram o erro, porque leem a mesma chamada, como no núcleo; (3) em 390 px a linha do real ("R$ … estimado, cotação de R$ …") quebra em duas embaixo do valor, como já faz o `Dinheiro` em "Custo por modelo"; a página não rola de lado; (4) a 1440 px o bloco ficou ao lado do total do mês, e "Custo por modelo" desceu para a linha de baixo, inteiro: em três colunas a tabela de modelos quebrava o nome do modelo e o bloco quebrava "Máquina no mês"; (5) a `/uso` da V1 foi conferida só pelos testes, não no browser. S2 (critérios 16 a 24) no commit "S2 da economia estimada". Decisão que outlive a fatia: AD-039 (porta 2). `switch.usage.report` chama o mesmo `_estimate` sobre os eventos `turn` de cada setor (o setor gravado no evento) e de cada pessoa no setor, e guarda só os nomes da porta 2 (`_estimate_part`); `tests/test_economia_setor.py` cobre os critérios 16, 17, 19 e 20 com 11 testes, inclusive o turno gravado noutro setor e o turno sem setor. Nenhum teste existente mudou: `tests/test_estimate.py`, `tests/test_indicadores.py` e `tests/test_limits.py` estão como no commit da S1 (critérios 21 a 23). A suíte tem 228 testes passando; `tsc -b` e o build do `web/` passam. Na tela, `SectorCard` ganhou as linhas "Rota de número", "Rota simples" e "Economia estimada" embaixo dos tokens, com `Linha` e `Valor` da S1, e `PeopleTable` a coluna "Economia estimada" (com `scroll.x` de 520 para 680); os tipos `EconomiaSetor` e `EconomiaPessoa` em `web/src/api.ts`. Nenhum componente nem prop novos; nenhuma frase nova além dos rótulos que o critério 18 fixa. Usado no browser (critério 24) com o `switch` real e um gateway falso: porta 8021 sem variáveis e 8022 com `SWITCH_MACHINE_MONTHLY_USD=100` e `SWITCH_USD_BRL=5,50`, banco sintético com Ana (simples em `cheap-gemini`, 500 + 200, e um forte), Bruno (número, 1000 + 500) e Carla (simples, 300 + 200). Administrador e Helena em 1440 e 390 px, claro e escuro, nas duas portas; Ana em 1440 px claro nas duas. Na mesma tela do administrador, Financeiro US$ 0,019575 + Jurídico US$ 0,004825 + RH US$ 0,00 = "Total bruto" US$ 0,0244, e as rotas também batem (número 0,014; simples 0,0104); na da Helena, o setor bate com o "Total bruto" dela. Em 390 px, `scrollWidth` 375 com janela 390 (a barra vertical). "Limites" aberta como administrador (8022) e como Helena (8021). A `/uso` da V1 (critério 21) foi lida pelo `curl` na 8022, não aberta no browser: o administrador lê as três linhas, a máquina e o saldo; a Helena lê a frase, sem máquina nem saldo. Limites conhecidos da S2: (1) nenhuma pergunta passou por modelo de verdade; (2) em real a soma dos setores pode diferir do total em R$ 0,000001, porque cada campo `_usd` vira real e é arredondado sozinho (AD-033): R$ 0,107663 + R$ 0,026538 = R$ 0,134201 contra R$ 0,1342 no total; em dólar a soma é exata; (3) em 390 px, com cotação, o real embaixo das linhas do setor quebra em duas, como já faz o `Dinheiro`, e a tabela de pessoas rola dentro do cartão; (4) achado e não mexido, porque vem de antes desta feature: em 390 px com cotação, o custo com o real no `extra` do cartão de setor aperta o título ("Jurídi…").
**Review:** sent at 70419b8 - veredito: pronto, com um achado pequeno (`review.md`). Achado (1), pequeno: com `GET /api/uso` falhando (500 por stub), o erro aparece nos quatro blocos de "Uso", porque todos leem a mesma chamada; o critério 12 diz que os outros blocos continuam de pé. A outra metade (erro de desenho fica só no bloco) está cumprida. O revisor recomenda reescrever o critério 12 para dizer o que a tela faz, e deixa a decisão com o autor. Observações sem pedido de mudança: o título do setor apertado em 390 px com cotação (de antes desta feature), a diferença de R$ 0,000001 na soma em real (AD-033) e a `/uso` da V1 do administrador, que devolve a variável da máquina como query no refresh, sem efeito visível. O revisor confirmou os critérios 14 (Helena, "Total bruto" de 0,019575 para 0,0296) e 21 no browser, e cada regra derrubou ao menos um teste quando ele a quebrou numa cópia.
**Fix pass:** done - sem mudança de código. O achado (1) é decisão do autor: mudar o texto de um critério aprovado (recomendação: reescrever o critério 12 para "o erro de desenho fica só no bloco; a falha de `GET /api/uso` aparece em cada bloco que lê a chamada, cada um com 'Tentar de novo'", como o núcleo já faz) ou separar a chamada por bloco, que muda a API. O critério 12 continua como aprovado até a resposta. As observações ficam como estão: nenhuma é desta feature ou todas seguem uma regra já decidida. Resolvido em 03/12/2026: o autor escolheu reescrever o critério 12 (linha `**Settled mid-build:**`); o código fica como está.

## Ordem

O pedido diz que o build começa pelo último item a sair da fila. Confere com o PRD: a regra de corte diz "Fila, do primeiro ao último a sair" e termina em "a leitura das conversas pelo gestor; a economia estimada na página de uso, ficando o custo por modelo" (`.prd/chat-corporativo-com-switch.md:73`). Em 12/12 os itens saem na ordem da fila, então o último a sair é o que mais vale ter pronto. A ordem do pedido (economia estimada, leitura das conversas pelo gestor, registro em tela própria) é a fila lida de trás para frente. Concordo com ela.

## Problem

O `switch` já calcula a economia estimada, mas a tela nova não a mostra. Hoje `GET /api/uso` devolve só o total do alcance de quem pergunta (`switch/usage.py:326`, `:330-361`): a empresa para o administrador, o setor para o gestor. Não há economia por setor nem por pessoa, e o PRD pede as duas: o gestor vê "Por pessoa e no total do setor: ... custo por modelo e economia estimada", e o administrador "Por setor e no total da empresa: os mesmos números" (`.prd/chat-corporativo-com-switch.md:153-154`). A tela "Uso" do `web/` não lê nenhum campo `estimated_*` (`web/src/pages/Uso.tsx:271-309`; o tipo `UsoEquipe` em `web/src/api.ts:64-72` não os tem). O custo da máquina só entra pela query `machine_monthly_usd`, que o front não manda, então a tela nunca mostra saldo; a frase "custo da máquina não incluído" fica solta no rodapé (`Uso.tsx:256-260`), longe de qualquer economia. E, com a máquina informada, o gestor vê hoje um saldo que tira da economia do setor o custo da máquina da empresa inteira (`tests/test_estimate.py:87-92`).

Quem paga é o autor na banca de 15/12/2026: a economia estimada é o último item da fila e o que sustenta, na tela, a aposta de que a troca custa menos. Sem ela, a página de uso mostra o custo e nunca o que a rota de número e a rota simples deixaram de gastar.

Quando isto estiver pronto, o administrador e o gestor abrem "Uso" e veem, no alcance deles, a economia estimada separada por rota (número e simples) e o total; o administrador vê o custo da máquina com o saldo, ou "custo da máquina não incluído"; o gestor vê sempre "custo da máquina não incluído"; e os dois veem a economia de cada setor e de cada pessoa ao lado do custo dela. O colaborador continua sem economia nenhuma.

## Levantamento

**Rodado em 03/12/2026, na escrita:** `python -m pytest` na raiz: 194 passed, 2 avisos. `grep` por `estimated`, `machine` e `econom` em `switch/`, `web/src/` e `tests/`. `grep` das props nos tipos instalados em `web/node_modules/antd/es` (`antd` 6.7.0).
**Rodado em 03/12/2026, na revisão do plano:** `python -m pytest`: 194 passed, 2 avisos. Cada linha de props do Sources aberta em `web/node_modules/antd/es`; `rowKey` achada em `@rc-component/table/lib/Table.d.ts:51`. `validate_plan.py`.
**Só lido:** os arquivos citados abaixo. Nada foi aberto no browser.

| PRD pede | O que já existe (conferido no código) | O que falta |
| --- | --- | --- |
| Economia na rota de número: tokens da máquina ao preço do forte | `switch/usage.py:330-345`: para cada evento `turn` de `numero`, `cost_usd("strong-gemini", prompt, completion)` menos o custo gravado (zero na máquina). Preço do forte em `switch/pricing.py:4-8` | nada na regra |
| Economia na rota simples: forte menos barato; turno antigo da máquina pelo preço inteiro do forte | mesmo laço: forte menos `cost_usd` gravado; o `local-qwen` com custo zero dá o preço inteiro (`tests/test_estimate.py:117-142`, `:161-180`) | nada na regra |
| As duas rotas separadas, sempre com "estimado" | `estimated_numero_label`, `estimated_simples_label`, `estimated_gross_label` com " estimado" (`usage.py:347-356`) | a tela nova não mostra |
| Custo da máquina e saldo, quando informado; senão "custo da máquina não incluído" | `parse_machine` (`usage.py:51-64`), `machine_label`, `machine_notice` (`usage.py:306-314`), `estimated_net_*` (`usage.py:357-360`); entra só por `?machine_monthly_usd=` em `GET /api/uso` (`switch/api.py:357-362`, `:595-614`) | a variável da porta 1 (P1); a frase e o saldo dentro do bloco da economia; o gestor sem máquina nem saldo (P4) |
| Gestor: economia por pessoa e no total do setor | o total do setor sai porque `scope_snapshot` corta os eventos do gestor ao setor (`usage.py:395-407`) antes do `_estimate` | economia em cada linha de pessoa (`usage.py:216-242` não calcula) |
| Administrador: por setor e no total da empresa | total da empresa sai | economia em cada setor e em cada pessoa (`usage.py:209-258` não calcula) |
| Colaborador: só tokens, limite, custo e turnos dele | `_colaborador` (`usage.py:420-467`) não leva nenhum `estimated_*` nem `machine_*`; `tests/test_estimate.py:100-114` afirma que "estimado" não aparece | nada |
| Real ao lado do dólar (AD-030, AD-033) | `with_brl` (`usage.py:96-111`) já põe `_brl` e `_brl_label` em todo campo `*_usd` em texto, inclusive nos `estimated_*` | nada na API; a tela mostra |
| Tela "Uso" do administrador e do gestor | `Equipe` (`web/src/pages/Uso.tsx:271-309`): total do mês, custo por modelo, um cartão por setor com a tabela de pessoas; `Block` com carregando, erro e erro de desenho por bloco (`Uso.tsx:22-79`) | bloco "Economia estimada"; linhas de economia no cartão do setor; coluna na tabela de pessoas; tipos em `web/src/api.ts` |
| V1 | `switch/page.py:164-177` desenha a economia do total em `/uso` | nada no código; para o gestor, deixa de mostrar máquina e saldo porque a API deixa de mandar (P4) |

Outros leitores de `GET /api/uso`: a tela "Limites" (`web/src/pages/Limites.tsx:352`) e o painel, que lê `report` em `switch/indicators.py:110`. Os dois ignoram campo novo.

Banco: nada. A economia sai de `usage_events`, que já guarda rota, modelo, tokens e custo de cada turno. Nenhuma tabela nem coluna nova. `usage_events.sector_id` aceita nulo (`switch/store.py:838`).

## Shape

Reusa a regra que já existe em `switch.usage._estimate` e o `with_brl` da AD-033: a economia por setor e por pessoa é a mesma função chamada sobre os eventos de cada um, sem segunda fórmula. A regra (o que entra, o preço do forte, o desconto do custo gravado, a soma por setor e por pessoa, a máquina, o saldo e quem os vê) roda no `switch`, que `python -m pytest` alcança; o front só desenha os rótulos prontos, sem conta e sem formatar número.

1. A tela "Uso" chama `GET /api/uso` -> `switch.api._usage` (exists) - lê o mês e o custo da máquina: da query, quando vier; senão da variável da porta 1; hand-off para o relatório
2. `switch.usage.scope_snapshot` (exists) - corta setores, pessoas e eventos ao alcance de quem pergunta
3. `switch.usage.report` (exists) - monta o total como hoje e, em cada setor e em cada pessoa, chama `_estimate` sobre os eventos dela, sem os campos `estimated_net_*` (porta 2)
4. `switch.usage.present` (exists) - colaborador sai sem `estimated_*` nem `machine_*`; gestor sai sem `company`, com `machine_monthly_usd`, `machine_label`, `estimated_net_usd` e `estimated_net_label` nulos e `machine_notice` "custo da máquina não incluído" (P4)
5. `switch.usage.with_brl` (exists) - põe o real ao lado de cada `estimated_*_usd`
6. out: o JSON de `GET /api/uso`; `web/src/pages/Uso.tsx` (exists) desenha o bloco "Economia estimada", as linhas de economia no cartão do setor e a coluna na tabela de pessoas; `switch/page.py` (exists) desenha o mesmo JSON na V1

```mermaid
sequenceDiagram
    participant W as web Uso.tsx
    participant A as switch.api._usage
    participant S as switch.usage.scope_snapshot
    participant R as switch.usage.report
    participant P as switch.usage.present
    participant B as switch.usage.with_brl
    participant V as switch/page.py
    W->>A: 1. GET /api/uso (custo da máquina: query ou variável)
    A->>S: 2. recorta ao alcance
    S->>R: 3. total, setores e pessoas, cada um com _estimate
    R->>P: 4. tira o que o perfil não vê (gestor: máquina e saldo)
    P->>B: 5. real ao lado do dólar
    B-->>W: 6. JSON com estimated_* no total, no setor e na pessoa
    B-->>V: 6. o mesmo relatório, desenhado na /uso da V1
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | nada: "economia estimada" continua com o sentido do PRD e de `_estimate`. O saldo passa a ser só do administrador (P4) |
| stored data | nada a migrar; nenhum dado gravado muda |
| readers | `web/src/pages/Uso.tsx` e os tipos de `web/src/api.ts` (critérios 1 a 15 e 16 a 20); `web/src/components/Shell.tsx` passa a pessoa da sessão para a página, e "Uso" desenha o carregando no formato do perfil (AD-038); `switch/page.py` da V1 (critério 21); `switch/indicators.py:110` lê `people[].cost_usd` e ignora campo novo (critério 22); `web/src/pages/Limites.tsx:352` lê teto, distribuído e reserva e ignora campo novo (critério 23) |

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
| `GET /api/uso` (assinatura de saída muda; AD-038, AD-039) | `month` (opcional), `machine_monthly_usd` (opcional, como hoje); sem a query, o custo da máquina vem de `SWITCH_MACHINE_MONTHLY_USD` | como hoje, e mais: `estimated_empty` no topo (S1, AD-038); em cada `sectors[]`, `estimated_numero_*`, `estimated_simples_*`, `estimated_gross_*` (`_usd`, `_label` e, com cotação, `_brl`, `_brl_label`); em cada `sectors[].people[]`, `estimated_gross_*`; para o gestor, `machine_monthly_usd`, `machine_label`, `estimated_net_usd` e `estimated_net_label` sempre nulos e `machine_notice` sempre "custo da máquina não incluído" | `200`; `422` com mês ou query de máquina inválidos, como hoje; `401` sem sessão | administrador (empresa) e gestor (setor); colaborador recebe a forma de hoje, sem economia; sem sessão, 401 "Entre com seu e-mail e senha." |

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Custo da máquina informado por quem instala (P1) | variável `SWITCH_MACHINE_MONTHLY_USD`, número em dólar com ponto ou vírgula, lida a cada pedido; no `docker-compose.yml` `SWITCH_MACHINE_MONTHLY_USD: ${SWITCH_MACHINE_MONTHLY_USD:-}` e no `.env.example` vazia; vazia, inválida ou negativa conta como não informada | campo na página de uso, como na V1: o número digitado muda o saldo só para quem digitou, e a cotação (AD-030) já firmou que valor de instalação vem de quem instala; nenhum jeito de informar: a tela nova nunca mostraria o saldo, e `switch/page.py` nunca sairia, porque seria o único lugar com ele |
| 2. Nome dos campos novos na resposta, que o front lê | os mesmos nomes do total: `estimated_numero_usd`, `estimated_numero_label`, `estimated_simples_usd`, `estimated_simples_label`, `estimated_gross_usd`, `estimated_gross_label` dentro de cada `sectors[]`; `estimated_gross_usd` e `estimated_gross_label` dentro de cada `people[]` (P2); sem `estimated_net_*` no setor nem na pessoa | um objeto `economia: {...}` aninhado: dois nomes para a mesma coisa entre o total e o setor; saldo por setor ou por pessoa: o custo da máquina é da empresa e dividi-lo seria uma regra que o PRD não tem |
| 3. O vazio do bloco vem da API (achado no build da S1, AD-038) | `estimated_empty` (booleano) no topo de `GET /api/uso` do administrador e do gestor: `true` quando não há evento `turn` das rotas de número e simples no alcance e no mês; o front mostra o vazio do critério 11 por ele | o front somar `turns.numero` e `turns.simples` do total: seria uma regra de contagem fora da camada que o teste alcança |

- Nothing else in this change is hard to reverse

## Criteria

### S1: Bloco "Economia estimada" no total, com a máquina (P1)

O administrador e o gestor abrem "Uso" e leem, no alcance deles, a economia separada por rota e o total; o administrador lê também a máquina com o saldo, ou a frase de que ela não está incluída; o gestor lê sempre a frase.

**Acceptance Criteria**

1. WHEN o administrador abre "Uso" THEN a tela SHALL mostrar o bloco "Economia estimada" com, do mês corrente e da empresa toda, as linhas "Rota de número: <valor>", "Rota simples: <valor>" e "Total bruto: <valor>", cada valor com a palavra "estimado", tirados de `estimated_numero_label`, `estimated_simples_label` e `estimated_gross_label`
   - Ana com um turno simples na máquina (500 + 200, custo 0) e um de número (1000 + 500) → "Rota simples: US$ 0,006 estimado", "Rota de número: US$ 0,014 estimado", "Total bruto: US$ 0,02 estimado"
2. WHEN um gestor abre "Uso" THEN o mesmo bloco SHALL mostrar a economia só do setor dele
   - Helena com os turnos da Ana → "Total bruto: US$ 0,02 estimado"; Igor, de outro setor sem turnos → o vazio do critério 11, sem as três linhas
3. The `switch` SHALL somar na economia só eventos `turn` das rotas de número e simples; turno da rota forte, "bloqueado por limite", "entrada recusada" e "anexo recusado" SHALL NOT entrar
   - um turno forte de 500 + 200 com custo US$ 0,006 ao lado dos dois do critério 1 → o total continua US$ 0,02; um `blocked_by_limit` → não muda nada
4. The `switch` SHALL calcular a economia de um turno simples como o preço do modelo forte para os tokens dele menos o custo gravado do turno, e a de um turno de número como o preço do forte inteiro
   - simples em `cheap-gemini` (500 + 200, custo US$ 0,000425) → "US$ 0,005575 estimado"; simples antigo em `local-qwen` com custo 0 → "US$ 0,006 estimado", o preço inteiro do forte
5. IF o custo da máquina não foi informado (variável ausente, vazia, não numérica ou negativa, e sem query) THEN o bloco do administrador SHALL mostrar "custo da máquina não incluído", SHALL NOT mostrar saldo, e a frase SHALL aparecer uma vez só na página
   - variável ausente → frase; "abc" → frase; "-1" → frase; "1.000,50" → frase
6. WHEN o custo da máquina foi informado THEN o bloco do administrador SHALL mostrar "Máquina no mês: <valor>" e "Saldo estimado: <total bruto menos a máquina> estimado", e SHALL NOT mostrar "custo da máquina não incluído"
   - máquina 100 e total bruto US$ 0,02 → "Máquina no mês: US$ 100,00" e "Saldo estimado: -US$ 99,98 estimado"; máquina "0" → "Máquina no mês: US$ 0,00" e saldo igual ao total bruto
7. WHEN `GET /api/uso` recebe `machine_monthly_usd` na query THEN a query SHALL valer no lugar da variável, e uma query inválida SHALL continuar respondendo 422 "Informe o custo da máquina em dólares."
   - variável 100 e query 50 → "Máquina no mês: US$ 50,00"; query "abc" → 422
8. WHEN um gestor abre "Uso" THEN a resposta SHALL trazer `machine_monthly_usd`, `machine_label`, `estimated_net_usd` e `estimated_net_label` nulos e `machine_notice` "custo da máquina não incluído", e o bloco SHALL mostrar essa frase uma vez e SHALL NOT mostrar "Máquina no mês" nem "Saldo estimado", com ou sem a variável e com ou sem a query
   - Helena com variável 100 → frase, sem saldo; Helena com query 100 → frase, sem saldo; o administrador, no mesmo banco e com variável 100 → "Saldo estimado: -US$ 99,98 estimado"
9. WHERE `SWITCH_USD_BRL` está definida THEN cada valor do bloco SHALL ter embaixo o real com "estimado" e a cotação, pela regra da AD-033
   - cotação 5,50 e total bruto US$ 0,02 → "R$ 0,11 estimado, cotação de R$ 5,50"; sem a variável → só dólar
10. WHEN o colaborador abre "Uso" THEN nem a resposta de `GET /api/uso` nem a tela SHALL trazer economia, custo da máquina, saldo ou "custo da máquina não incluído", com ou sem a variável da máquina
    - Ana com máquina 100 → a resposta não tem campo `estimated_*` nem `machine_*`, e a palavra "estimado" só aparece no real do custo próprio, quando há cotação
11. IF não há nenhum turno das rotas de número e simples no alcance e no mês THEN o bloco SHALL mostrar, no lugar das três linhas, um vazio com ícone e "Nenhum turno nas rotas de número e simples neste mês. A economia aparece depois da primeira resposta nessas rotas.", e SHALL continuar mostrando a máquina e o saldo, ou a frase da máquina
12. WHILE `GET /api/uso` não respondeu THEN o bloco SHALL mostrar um `Skeleton` com três linhas; IF o bloco quebra ao desenhar THEN o erro SHALL ficar só nele, com "Tentar de novo", e os outros blocos de "Uso" SHALL continuar de pé; IF `GET /api/uso` falha THEN cada bloco que lê a chamada SHALL mostrar o erro, cada um com "Tentar de novo" (reescrito em 03/12/2026, com o autor: "critério 12: reescrever como recomendado")
13. WHEN o administrador ou o gestor abre "Uso" THEN o "Total bruto" SHALL ser o maior texto do bloco "Economia estimada" (30 px, 700), mostrado como o rótulo pronto da API, sem contagem; no escuro o bloco SHALL NOT ser amarelo e o cartão amarelo SHALL continuar o do total do mês; e em 390 px a página SHALL NOT rolar de lado (`document.documentElement.scrollWidth` igual à largura da janela)
14. WHEN a Helena pergunta no chat uma pergunta curta e direta e uma com CPF formatado e depois abre "Uso" THEN o "Total bruto" SHALL subir exatamente a soma da economia dos dois turnos novos, igual à conta do critério 4 com os tokens que o turno mostra no chat
15. The tela SHALL ter sido usada no browser, com o `switch` real noutra porta e o gateway falso, como administrador e gestora em 1440 px e 390 px, claro e escuro, com e sem a variável da máquina, e como colaboradora em 1440 px claro, com o carregando e o erro do bloco abertos por stub

### S2: Economia por setor e por pessoa (P1)

O administrador vê a economia de cada setor; o administrador e o gestor veem a de cada pessoa, ao lado do custo dela.

**Acceptance Criteria**

16. The `switch` SHALL pôr em cada setor de `GET /api/uso` os campos `estimated_numero_*`, `estimated_simples_*` e `estimated_gross_*`, e em cada pessoa só `estimated_gross_*`, calculados pela mesma regra dos critérios 3 e 4 sobre os eventos do setor e da pessoa no setor, sem `estimated_net_*` em nenhum dos dois
    - Ana (Financeiro) simples na máquina US$ 0,006 e Bruno (Financeiro) número US$ 0,014 → Financeiro "US$ 0,02 estimado", com número "US$ 0,014 estimado" e simples "US$ 0,006 estimado"; Ana "US$ 0,006 estimado", Bruno "US$ 0,014 estimado"; Jurídico "US$ 0,00 estimado"
17. WHILE todo turno do mês tem setor THEN a soma do `estimated_gross_usd` dos setores SHALL ser igual ao da empresa; e a soma das pessoas de um setor SHALL ser igual à do setor quando todos os turnos do setor são de pessoas dele
    - os turnos do critério 16 → 0,006 + 0,014 = 0,02 no setor e na empresa; um turno gravado com o setor Jurídico de uma pessoa que hoje é do Financeiro → conta no Jurídico (o setor do evento) e não aparece na linha dela no Financeiro, como o custo dela já faz em `usage.py:220-222`; um turno com `sector_id` nulo → conta na empresa e em nenhum setor, como o custo
18. WHEN o administrador abre "Uso" THEN cada cartão de setor SHALL mostrar, junto do custo, "Rota de número: <valor>", "Rota simples: <valor>" e "Economia estimada: <valor>", cada um com "estimado", e a tabela de pessoas SHALL ter a coluna "Economia estimada" com o valor total da pessoa
19. WHEN o gestor abre "Uso" THEN o cartão do setor dele SHALL mostrar as mesmas três linhas, a tabela de pessoas SHALL ter a coluna "Economia estimada", e a resposta SHALL NOT trazer economia de outro setor
    - Helena → só Financeiro; Igor → só Jurídico, com "US$ 0,00 estimado" e "nenhum uso neste mês"
20. WHERE `SWITCH_USD_BRL` está definida THEN a economia do setor e da pessoa SHALL ter o real embaixo, como o custo da mesma linha
21. The `/uso` da V1 SHALL continuar mostrando ao administrador "Rota simples", "Rota de número", "Total bruto", a máquina e o saldo como hoje; ao gestor com a máquina informada SHALL mostrar "custo da máquina não incluído" e SHALL NOT mostrar "Máquina no mês" nem "Saldo estimado"
    - `tests/test_estimate.py` sem mudança, menos as linhas 87-92, que passam a afirmar a frase e a ausência de máquina e saldo para a Helena com `machine_monthly_usd=100` (P4)
22. The painel `GET /api/indicadores` SHALL continuar com os mesmos números (`tests/test_indicadores.py` sem mudança)
23. The tela "Limites" SHALL continuar com o mesmo teto, distribuído e reserva de cada setor (`tests/test_limits.py` sem mudança)
24. The tela SHALL ter sido usada no browser como no critério 15, com a soma das linhas conferida contra o "Total bruto" do bloco da S1 na mesma tela, e "Limites" aberta uma vez como administrador e como gestora

## Design

Nenhuma captura veio com o pedido. A tela segue o `DESIGN.md` e o padrão de "Uso" que o núcleo já montou. O Gate do `DESIGN.md` fecha a tela.

| Peça | Elemento focal (o que se lê em dois segundos) | Padrões compostos | Motion | Estados |
| --- | --- | --- | --- | --- |
| Bloco "Economia estimada" (S1) | o "Total bruto" em `display` 30 px 700, com as duas rotas embaixo | `Block` de `web/src/pages/Uso.tsx:57-79` (título, carregando, erro por bloco); o tamanho do `BigNumber` de `Uso.tsx:109-116`, com o rótulo pronto no lugar do `CountUp`; linhas de valor com o `Dinheiro` de `Uso.tsx:82-94`; KPI de `showcase/src/components/StatCard.tsx:27-71` sem a pílula de variação e sem a contagem | entrada ao rolar pelo `Reveal` (`web/src/components/motion.tsx:16`), já com `prefers-reduced-motion`; nada novo | carregando (`Skeleton` de três linhas), vazio (critério 11, ícone `FundOutlined`), erro do bloco, administrador com e sem máquina, gestor sempre com a frase, com e sem cotação |
| Linhas no cartão do setor e coluna na tabela de pessoas (S2) | o custo continua o número do cartão; a economia vem abaixo dele | `SectorCard` (`Uso.tsx:148-175`) e `PeopleTable` (`Uso.tsx:127-146`), com `scroll.x` aumentado para a coluna nova | nenhum | setor sem uso ("US$ 0,00 estimado" e "nenhum uso neste mês"), com e sem cotação |

O bloco entra na linha do total e do custo por modelo; o lugar exato e se ele divide a coluna com "Custo por modelo" ficam com o build, dentro do `gutter` de 16 px. A frase "custo da máquina não incluído" sai do rodapé (`Uso.tsx:256-260`) e vai para o bloco, para aparecer uma vez só. O bloco não ganha amarelo: o cartão focal do escuro continua sendo o total do mês. O "Total bruto" não conta até o valor: a API manda o rótulo pronto, e contar exigiria formatar dinheiro no front, o que o Shape não deixa. Verde e vermelho não entram: o saldo negativo é texto comum com o sinal de menos, porque não é estado nem delta. As frases novas (critério 11 e os rótulos das linhas que não vêm da V1) passam pela `humanizer` no build.

## Out of scope

| Excluded | Why |
| --- | --- |
| Economia para o colaborador | O PRD dá a ele tokens, limite, custo e turnos, e mais nada (`.prd/chat-corporativo-com-switch.md:152`); o teste atual já afirma isso |
| Custo da máquina e saldo para o gestor | O custo da máquina é da empresa; descontá-lo da economia de um setor daria um número que o PRD não pede (`.prd/chat-corporativo-com-switch.md:153`) (P4) |
| Economia por rota em cada pessoa | Na tabela de pessoas a economia é um valor só; as rotas aparecem separadas no bloco e no cartão do setor (P2) |
| Economia por turno no registro ou no chat | O registro em tela própria é outro item da fila, com plano próprio |
| Saldo por setor ou por pessoa | O custo da máquina é da empresa; o PRD não o divide (Landing 2) |
| Escolher outro mês na tela | O núcleo mostra só o mês corrente em "Uso"; a API já aceita `month` |
| Mudar a regra da economia, `decide`, as palavras-chave, o limite, o registro ou a frase de segurança | Não se reabre (pedido e `CLAUDE.md`); `switch/router.py` e `switch/limits.py` ficam fora do diff |
| Usar com o Compose e os modelos de verdade | As portas 8000, 4000 e 11434 estão com outro Compose e não há `.env`; o build usa o `switch` real noutra porta com gateway falso, e o uso de verdade fica com o autor, como no núcleo |
| Tirar a query `machine_monthly_usd` | A `/uso` da V1 depende dela até `switch/page.py` sair |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| P1: como o custo da máquina entra na tela nova | variável `SWITCH_MACHINE_MONTHLY_USD`, informada por quem instala (porta 1); na demo fica vazia (AD-012) e a tela mostra "custo da máquina não incluído"; o saldo fica provado pelo teste | o autor em 03/12/2026: "P1 a P4: recomendado". O PRD pede o saldo "quando esse custo for informado"; sem um jeito de informar, `switch/page.py` seria o único lugar com saldo e nunca sairia | y |
| P2: economia por rota no setor e na pessoa | no setor, as duas rotas e o total; na pessoa, um valor só, o total | o autor em 03/12/2026: "P1 a P4: recomendado". As rotas aparecem separadas no bloco e no setor; duas colunas a mais fazem a tabela de pessoas rolar de lado | y |
| P3: o administrador vê a economia de cada pessoa | sim, na tabela de pessoas de cada setor | o autor em 03/12/2026: "P1 a P4: recomendado". O PRD já dá ao administrador o custo por pessoa (`:72`) e "os mesmos números" do gestor (`:154`) | y |
| P4: o gestor vê o custo da máquina e o saldo | não; a API manda a máquina e o saldo nulos e a frase "custo da máquina não incluído" ao gestor, também na V1 | o autor em 03/12/2026: "P1 a P4: recomendado". O custo da máquina é da empresa; descontá-lo da economia de um setor daria um saldo enganoso | y |
| Rótulos das linhas | "Rota de número", "Rota simples", "Total bruto", "Máquina no mês", "Saldo estimado", copiados da V1 (`switch/page.py:168-174`) | a mesma página, nos dois fronts, diz a mesma coisa enquanto a V1 estiver de pé | n |
| Query e variável juntas | a query vale no lugar da variável (critério 7) | a `/uso` da V1 manda a query; a tela nova não manda e lê a variável | n |
| Variável inválida | conta como não informada, sem 422 | é a regra da cotação na AD-033: um valor errado de quem instala não derruba a página | n |

**Open questions:** none - all resolved or logged above.

## Prazo e corte

Cabe até 08/12. A regra já existe e está testada; o trabalho é chamar `_estimate` por setor e por pessoa, ler a variável da máquina, tirar a máquina e o saldo do gestor, e desenhar um bloco, três linhas e uma coluna numa tela que já tem carregando, erro e vazio. Estimativa: S1 meio dia com o uso no browser, S2 outro meio dia, revisão e passe de correção no terceiro meio dia. Fica até 05/12 e sobra 06 e 07/12 para o plano e o build da leitura das conversas pelo gestor.

Se apertar, o corte é na S2, de baixo para cima: primeiro a coluna da pessoa, depois as linhas do setor. A S1 sozinha cumpre a frase do PRD para o total ("economia estimada", as duas rotas separadas, a máquina), mas não o "por pessoa" do gestor nem o "por setor" do administrador. Se nem a S1 couber, o item sai pela regra de corte e fica o custo por modelo, que o núcleo já mostra.

## Differences from the source

None - nenhuma captura veio com o pedido; a fonte é o PRD.

## Sources

- `.prd/chat-corporativo-com-switch.md:58-59` (página de uso, economia estimada), `:72` (núcleo: uso do administrador por pessoa e por setor), `:73` (fila da regra de corte), `:152-154` (alcance de cada perfil em "Uso"), `:159` (economia, máquina e saldo) - binding - o que a página mostra e a quem
- `.specs/STATE.md` AD-012 (sem máquina da empresa; sem valor, "custo da máquina não incluído"), AD-014 (economia da rota simples: forte menos o barato gravado; turnos antigos não regravados), AD-030 e AD-033 (real ao lado do dólar, cotação informada por quem instala), AD-035 (`Uso` e a conta somam com o mesmo `_add`; "Limites" lê `GET /api/uso`) - binding
- `DESIGN.md` (Components, Estados de bloco, Movimento, Gate) - binding - a aparência e o Gate da tela
- `.specs/features/nucleo-chat/plan.md` (Design de "Uso") e `review.md` - non-binding - o que o núcleo entrega
- `showcase/src/components/StatCard.tsx:27-71` - padrão de KPI (número 700), copiado sem a pílula de variação e sem a contagem

Componentes e props, conferidos nos tipos instalados em `web/node_modules/antd/es` (`antd` 6.7.0, a mesma do showcase) em 03/12/2026 e de novo na revisão do plano. Todos já são usados em `web/src/pages/Uso.tsx`; nenhum componente novo entra.

| Componente | Props | Onde foi confirmado |
| --- | --- | --- |
| `Card` | `title`, `extra`, `styles` | `card/Card.d.ts:40`, `:41`, `:66` |
| `Flex` | `vertical`, `gap`, `wrap`, `align`, `justify` | `flex/interface.d.ts:8`, `:14`, `:10`, `:12`, `:11` |
| `Typography.Text` | `type`, `strong` | `typography/Base/index.d.ts:88`, `:96` |
| `Table` | `columns` (com `align`), `dataSource`, `pagination={false}`, `size`, `scroll` | `table/InternalTable.d.ts:49`, `:47`, `:50`, `:52`, `:59`; `align` em `table/interface.d.ts:188` |
| `Table` | `rowKey` | `web/node_modules/@rc-component/table/lib/Table.d.ts:51`, que o `TableProps` do antd herda; já usada em `Uso.tsx:134` |
| `Skeleton` | `active`, `title`, `paragraph` | `skeleton/Skeleton.d.ts:33`, `:40`, `:41` |
| `Empty` | `image`, `description`, `Empty.PRESENTED_IMAGE_SIMPLE` | `empty/index.d.ts:28`, `:29`, `:39` |
| `Alert` | `type`, `showIcon`, `title`, `description`, `action` | `alert/Alert.d.ts:31`, `:65`, `:48`, `:54`, `:80` |
| `FundOutlined`, `BarChartOutlined` | ícones | `@ant-design/icons` 6.3.4; `BarChartOutlined` já em `Uso.tsx:1`; `FundOutlined` em `web/node_modules/@ant-design/icons/es/icons/FundOutlined.js` |
| `Reveal` | `index` | `web/src/components/motion.tsx:16` |
