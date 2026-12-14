# Exemplo com volume de empresa

Substituído pelo plano `.specs/features/revisao-3-8-10/plan.md` (14/12/2026), que completa este e o constrói. Este arquivo fica como registro.

**Approved**:
**Settled mid-build:** none
**Review:**
**Fix pass:**

## Problem

O produto de exemplo (porta 8001, AD-069) é o que a banca vai ver de uma empresa usando o chat, e hoje ele parece vazio. Lido do `data-exemplo/exemplo.db` gerado em 11/12/2026: de 63 a 116 perguntas por mês para 40 pessoas, entre 35 e 72 mil tokens por mês, de US$ 0,26 a US$ 0,59 por mês, nenhum anexo e a mesma resposta, "Resposta fictícia do exemplo.", em toda conversa. Os gráficos de "Uso" e "Indicadores" nas visões dia, semana, mês e ano ficam baixos e retos. Não se vê adoção ao longo do tempo, nem diferença entre dia útil e fim de semana, nem custo que justifique o limite. Uma conversa aberta e a busca nas conversas também não mostram nada de uma empresa de verdade. Quem paga por isso é o autor, na banca de 15/12/2026: entra no 8001 e não tem dado na tela para mostrar.

Quando isto sair, o autor entra no 8001 como `renata.campos@empresa.ficticia` e vê 24 meses de uso de uma empresa média: o uso crescendo de um ano para o outro, a semana com cara de semana de trabalho, um custo de algumas centenas de dólares por mês, conversas por setor com respostas que fazem sentido, anexos e a busca encontrando o que se procura. Todas as situações de hoje continuam lá (bloqueada, acima de 80%, sem limite, desativada, pendente, troca de setor, bônus, recusas, RH sem uso). O produto medido (porta 8000) não muda em nada.

## Shape

Reaproveita `switch/exemplo.py`: o mesmo `gerar`, a mesma semente fixa, as mesmas 40 pessoas e as mesmas situações, `decide` para a rota e `cost_usd` para o custo, gravando pelas mesmas tabelas que o chat grava. Nenhuma tela, rota da API ou regra de uso muda. As regras do volume, da curva no tempo, do conteúdo e dos limites ficam no gerador, que `python -m pytest` alcança pelo banco gerado e pela API do exemplo (`tests/test_exemplo*.py`).

1. subida com `SWITCH_EXEMPLO=1` -> `switch.exemplo.preparar` (exists) - arquivo ausente ou vazio gera o banco; banco de exemplo que já existe não é tocado (regra de hoje)
2. `switch.exemplo.gerar` (exists) - 24 meses até o dia da geração, o primeiro sem uso; para cada dia, quem pergunta e quantas vezes, pela curva de adoção, pelo dia da semana e pelo fechamento do mês
3. `switch.exemplo` conteúdo (new) - perguntas por setor, cada uma com sua resposta, uma parte com anexo fictício; a rota sai de `switch.router.decide` (exists) e o custo de `switch.pricing.cost_usd` (exists)
4. `switch.exemplo` limites (exists) - limites e tetos proporcionais ao uso do mês corrente, com a bloqueada, a acima de 80% e a sem limite como hoje
5. out: `conversations`, `turns`, `attachments`, `usage_events`, bônus e `example_marker` no `exemplo.db`; `switch.api` (exists) lê o banco em "Uso", "Registros", "Indicadores", "Ranking", "Equipe", "Início", "Limites", conversas e busca

```mermaid
flowchart LR
    A["1. `switch.exemplo.preparar` (exists)"] -- "banco de exemplo já existe" --> F["5. `switch.api` (exists)"]
    A -- "ausente ou vazio" --> C["2. `switch.exemplo.gerar` (exists)"]
    C --> D["3. `switch.exemplo` conteúdo (new), `switch.router.decide` (exists), `switch.pricing.cost_usd` (exists)"]
    D --> E["4. `switch.exemplo` limites (exists)"]
    E --> F
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | "banco de exemplo" significava 12 meses com cerca de 100 perguntas por mês; passa a significar 24 meses com volume de empresa média. Ninguém ramifica nesse número: `preparar` decide só pela marca `example_marker` |
| stored data | nada a migrar. O `data-exemplo/exemplo.db` da máquina do autor só é refeito se for apagado antes da subida, porque `preparar` não toca num banco de exemplo que já existe. Apagar o arquivo e recriar o contêiner pede o sim do autor (como na AD-089) |
| readers | "Uso", "Registros", "Indicadores", "Ranking", "Equipe", "Início", "Limites", lista de conversas e busca do 8001 leem o banco novo. O seletor de mês continua com os 12 meses recentes (`switch/meses.py`, `QUANTOS = 12`): os 12 meses mais antigos aparecem só na visão "Ano" |
| docs | `README.md` (linha 105), `CHANGELOG.md`, `docs/03-sistema.md` e `docs/glossario-e-decisoes.md` dizem "12 meses": passam a dizer 24 |

```mermaid
erDiagram
    users ||--o{ conversations : "escreve"
    conversations ||--o{ turns : "tem"
    conversations ||--o{ attachments : "guarda"
    turns ||--|| usage_events : "gera"
    users ||--o{ usage_events : "gasta"
    sectors ||--o{ users : "agrupa"
    sectors ||--o{ sector_month_bonuses : "recebe"
    users ||--o{ user_month_bonuses : "recebe"
```

New: nothing - mesmas tabelas e colunas; só mais linhas no banco de exemplo e `attachments`/`turns.attachment_name` passam a ter linhas nele.

## Surface

None - nada consumido de fora muda; nenhuma rota nova, nenhuma assinatura alterada.

## Landing

None - o único dado gravado é o `exemplo.db`, que sai da semente fixa e se refaz apagando o arquivo; nenhum esquema, contrato ou dependência nova.

- Nothing else in this change is hard to reverse

## Criteria

Os números abaixo valem para o banco gerado com a data de 13/12/2026, como o teste fixa `HOJE`. "Mês completo" é um mês da janela que não é o primeiro nem o corrente.

### S1: 24 meses com volume e curva de empresa média (P1)

O autor entra no 8001 e vê os gráficos de "Uso" e "Indicadores" cheios nas visões dia, semana, mês e ano, com as situações de hoje no lugar.

**Acceptance Criteria**

1. WHEN o banco de exemplo é gerado THEN o gerador SHALL gravar turnos em 23 dos 24 meses que terminam no mês da geração, nas três rotas em cada um desses 23, e nenhum turno no primeiro
   - gerado em 13/12/2026 → `2025-01` sem turno; `2025-02` a `2026-12` com turnos de `numero`, `simples` e `forte`
2. WHEN o banco de exemplo é gerado THEN o custo da empresa em cada um dos três últimos meses completos SHALL ficar entre US$ 100 e US$ 250, somado de `usage_events.cost_usd` dos turnos
   - novembro de 2026 → entre 100 e 250; um gerador que só multiplica o volume de hoje (cerca de US$ 0,50 × 20) → reprovado
3. WHEN o banco de exemplo é gerado THEN o número de turnos da empresa nos três últimos meses completos SHALL ser pelo menos o dobro do número nos três primeiros meses com uso (curva de adoção)
4. WHEN o banco de exemplo é gerado THEN os turnos de sábado e domingo juntos SHALL ser menos de 10% dos turnos dos 24 meses, e nenhum dia útil de um mês completo SHALL ficar sem turno na empresa
5. WHEN o banco de exemplo é gerado THEN o Financeiro SHALL ter, nos últimos 5 dias úteis de cada mês completo, uma média de turnos por dia pelo menos 1,5 vez a média dos outros dias úteis do mesmo mês (fechamento)
6. WHEN o banco de exemplo é gerado THEN cada turno SHALL custar o que `cost_usd` diz para o modelo e os tokens dele, e a rota e o motivo SHALL ser os que `decide` devolve para a pergunta, o anexo e as perguntas anteriores da conversa
7. WHEN o banco de exemplo é gerado THEN as situações de hoje SHALL continuar no mês corrente: a bloqueada com 100% ou mais, a acima de 80% entre 80% e 99%, a sem limite, a desativada com turno, a pendente sem evento, a troca de setor com turnos no Comercial e em Operações, o bônus de 5.000 tokens da pessoa e o de 10.000 do setor, um anexo recusado, uma entrada recusada, um bloqueio por limite e o RH sem uso nos 24 meses
8. WHEN o banco de exemplo é gerado THEN nenhuma pessoa além da bloqueada e da acima de 80% SHALL passar de 80% do próprio limite no mês corrente, e o teto de cada setor SHALL ser a soma dos limites do setor mais uma reserva
9. WHEN o banco é gerado duas vezes com a mesma data THEN as linhas SHALL ser as mesmas (semente fixa), e as pessoas, os setores, o domínio `empresa.ficticia` e o CPF `000.000.000-00` SHALL ser os de hoje
10. WHEN `renata.campos@empresa.ficticia` abre "Uso" no 8001 em "Dia", "Semana", "Mês" e "Ano" THEN cada visão SHALL mostrar barras em todos os períodos com uso, e "Ano" SHALL mostrar 2025 e 2026 com 2026 maior que 2025
11. WHEN a administradora abre "Uso", "Registros" e "Indicadores" do mesmo mês no 8001 THEN o custo e os turnos do mês SHALL bater entre as três telas
12. WHEN o gestor do RH (`paulo.teixeira@empresa.ficticia`) abre "Uso" no 8001 THEN a tela SHALL mostrar o estado vazio de hoje
13. WHILE o produto roda sem `SWITCH_EXEMPLO` (porta 8000) the system SHALL abrir o banco medido como hoje, sem nenhuma linha do gerador

### S2: conversas, anexos e busca de empresa (P1)

O autor abre conversas no 8001 e elas parecem de uma empresa: pergunta do setor, resposta que responde, anexo, e a busca acha o que procura.

**Acceptance Criteria**

14. WHEN o banco de exemplo é gerado THEN cada setor com uso SHALL ter pelo menos 8 perguntas próprias, cada uma gravada com a sua resposta, e nenhum turno SHALL ter a resposta "Resposta fictícia do exemplo."
    - uma pergunta do Jurídico sobre contrato → resposta sobre contrato; a mesma resposta para duas perguntas diferentes → reprovado
15. WHEN o banco de exemplo é gerado THEN pelo menos 5% dos turnos SHALL ter anexo, com `turns.attachment_name` terminado em `.pdf`, `turns.attachment_text` não vazio e uma linha em `attachments` na mesma conversa, e a rota do turno com anexo SHALL ser a que `decide` devolve com o texto do anexo
    - anexo sem CPF nem CNPJ → `forte`; anexo com `000.000.000-00` → `numero` "havia CPF no anexo"
16. WHEN o banco de exemplo é gerado THEN toda pergunta, resposta e texto de anexo SHALL ser ficção: CPF só `000.000.000-00`, CNPJ só `00.000.000/0000-00`, e nenhuma palavra dos nomes do elenco medido (`switch/store.py`, `USERS`)
17. WHEN uma pessoa do Jurídico com uso entra no 8001 e busca "contrato" nas conversas THEN a busca SHALL trazer pelo menos um resultado
18. WHEN a administradora troca para uma pessoa do Financeiro no 8001 e abre uma conversa com anexo THEN a tela SHALL mostrar as perguntas, as respostas e o nome do anexo como mostra uma conversa do produto medido
19. WHEN alguém tenta perguntar no chat do 8001 THEN o produto SHALL responder "Dados de exemplo: só leitura." como hoje, sem chamar modelo

## Out of scope

| Excluded | Why |
| --- | --- |
| Mudar o banco medido ou a porta 8000 | o relatório de impacto e o case usam só o que foi medido (AD-069) |
| Liberar o chat no exemplo | muda a regra de só leitura; seria outra rodada |
| Seletor de mês com 24 meses em "Uso" e "Registros" | muda uma regra de tela (`switch/meses.py`); os 12 meses antigos aparecem na visão "Ano" |
| Mostrar o mês vazio sozinho numa tela | com o seletor de 12 meses, ele só pesa no total de 2025; o estado vazio continua visível pelo RH (critério 12) |
| Registrar busca como evento | a busca não grava nada hoje, nem no medido; "buscas" do pedido é a busca encontrar conversa (critério 17) |
| Paginar "Registros" ou a lista de conversas no servidor | só se o volume escolhido deixar a tela inutilizável; ver Assumptions |
| Mais pessoas ou setores | o pedido é volume e conteúdo; as 40 pessoas e os 5 setores ficam (AD-069) |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Quando entra | depois da vitrine, numa branch própria a partir da branch da vitrine pronta; entra na v1.0 só se ficar pronta antes da tag; se não, a banca usa o exemplo de hoje | resposta do autor em 13/12/2026: "Depois da vitrine, antes da tag (Recomendado)" | y |
| Volume | ~US$ 150 por mês completo (faixa de US$ 100 a 250, critério 2), cerca de 10 perguntas por pessoa ativa por dia útil | resposta do autor: "Médio: ~US$ 150/mês (Recomendado)". A estimativa de 2 a 4 milhões de tokens dada na pergunta estava baixa: para esse custo, com a rota forte a US$ 4/US$ 20 por MTok, o mês fica em torno de 10 a 20 milhões de tokens. Vale o custo | y |
| Mês vazio | o primeiro dos 24 meses fica sem uso | resposta do autor: "Vazio no 1º dos 24 meses (Recomendado)" | y |
| Respostas | uma resposta curta e coerente para cada pergunta, escrita no gerador | resposta do autor: "Respostas plausíveis por pergunta (Recomendado)" | y |
| Tela lenta com o volume | se "Registros" ou a lista de conversas do 8001 ficar inutilizável no browser, o volume desce dentro da faixa do critério 2 e as telas não mudam | mexer em tela e paginação a dois dias da banca é mais arriscado que baixar o volume | n |
| Tempo da geração e da suíte | a geração na primeira subida leva menos de 30 s na máquina do autor; os testes geram o banco uma vez por sessão e copiam o arquivo, em vez de gerar a cada teste | hoje a geração leva 0,09 s e cinco testes a chamam; com cerca de 100 vezes o volume, gerar a cada teste deixaria a suíte lenta | n |
| Conversas | de 2 a 8 turnos por conversa, para que cada pessoa não tenha milhares de conversas na lateral | uma pessoa ativa faz cerca de 200 perguntas por mês | n |

**Open questions:** none - all resolved or logged above.

## Sources

- `data-exemplo/exemplo.db`, lido em 13/12/2026 - dá os números do problema; não há captura
- AD-069 e AD-070 em `.specs/STATE.md` - o exemplo e as séries no tempo que esta rodada enche
