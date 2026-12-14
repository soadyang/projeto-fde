# Revisão de 13/12: problemas 3, 8 e 10

**Approved**: 2026-12-14 - user: "plano aprovado, me forneça o prompt para nova sessao."
**Settled mid-build:** 2026-12-14, S1 - o teste `test_the_chat_search_answers_in_the_example_and_writes_nothing` quebrou com o volume (ele buscava a primeira conversa da pessoa, e a busca devolve as 50 mais recentes). user: "Usar a conversa mais recente (Recomendado)" - só a escolha da conversa muda; a afirmação do teste fica. 2026-12-14, S1 - critério 16: no servidor de desenvolvimento do `web/` as telas ficaram em 1,8 a 2,1 s, e o banco antigo, quase vazio, já dava 1,45 a 1,6 s ali (o modo dev pede cada chamada duas vezes); no app compilado servido pelo `switch`, como no 8001, 0,6 a 1,1 s. user: "No app compilado (Recomendado)" - o critério 16 e o 24 se medem no build servido pelo `switch`, o volume fica (US$ 110 a 123 nos meses completos recentes) e o dev segue para clicar e conferir claro e escuro. 2026-12-14, S2 - critério 24: a lista de conversas de uma pessoa do Financeiro (394 conversas) levava 20 s no app compilado, porque `Store.conversations` varre `turns` inteira para cada conversa, sem índice; descer o volume não alcançava 2 s. user: "Índice só no banco de exemplo (Recomendado)" - o gerador cria `turns_conversation` em `turns(conversation_id)` no `exemplo.db`; Store, API, telas e o banco medido não mudam.
**Review:** sent at 3fbf22d
**Fix pass:** done - achado 1: as situações do mês corrente (a bloqueada, a acima de 80%, a troca de setor, a desativada) passam a ser montadas no primeiro e no último dia do mês até a geração, úteis ou não, e um teste gera em quatro datas do começo do mês (um sábado dia 1 entre elas); achado 2: a decisão da tag diz que ela está em `352a296`, no `main`; achado 3: AD-103 com os números do volume, o índice e onde se mede o tempo, e os registros da rodada renumerados para AD-102, AD-103 e itens 131 a 133, porque o `main` já usa AD-098 a AD-101 e itens 128 a 130. Sem mudança: achado 4 (folga de tempo; o critério cobre o mês corrente), 5 (volume dentro das faixas, por decisão do autor), 6 (conversas que pulam de assunto: decisão de produto, levada ao autor), 7 (horário depois da geração, como no gerador antigo) e 8 (sobras de ferramenta, limpas antes do commit).

## Problem

A revisão de 13/12/2026 (`.specs/evaluations/revisao-sessao-20261213.md`) deixou três problemas abertos, e o autor quer os três resolvidos antes da banca, porque o projeto só existe para ela.

O 8 pesa mais. O produto de exemplo (porta 8001, AD-069) é o que a banca vê de uma empresa usando o chat, e hoje parece vazio: de 63 a 116 perguntas por mês para 40 pessoas, menos de US$ 1 por mês, nenhum anexo e a mesma resposta, "Resposta fictícia do exemplo.", em toda conversa. O plano `exemplo-volume` (AD-094) pretendia encher isso, mas a revisão mostrou que ele não fechava. Com 10 perguntas por pessoa por dia, o custo ficava em uns US$ 34, não nos US$ 150 pedidos. Metade dos 24 meses some do seletor de 12. "Registros" e a lista de conversas não tinham teto. A suíte podia dobrar de tempo. Os testes fixam 30/11/2026, não 13/12. Quem paga é o autor, na banca: entra no 8001 e não tem dado na tela para mostrar.

O 10 é o que um avaliador acha no README e no contrato. O aulão pede `src/`, e o código está em `switch/` e `web/`. Pede de três a cinco indicadores, e o README tem seis. O `docs/02` diz "Não há preço de máquina da empresa" sem citar a faixa que o relatório traz desde a AD-095.

O 3 é a data da tag. O autor decidiu em 14/12/2026 que a data definitiva da `v1.0` é a do fechamento do projeto, que ainda não aconteceu.

Quando isto sair, o autor entra no 8001 e vê 24 meses de uma empresa média: uso crescendo, semana de trabalho, fechamento no Financeiro, cerca de US$ 150 por mês, conversas longas com perguntas e respostas de cada setor, anexos e a busca achando o que se procura. As situações de hoje continuam lá, e as telas abrem em até 2 s. No README, o avaliador acha cinco indicadores e o lugar do código. No contrato, acha a faixa de preço da máquina. O STATE diz qual é a data da tag.

## Shape

Reaproveita `switch/exemplo.py`: o mesmo `gerar`, a mesma semente, as mesmas 40 pessoas e as mesmas situações, `decide` para a rota e `cost_usd` para o custo, gravando nas mesmas tabelas que o chat usa. Nenhuma rota da API, tela ou regra de uso muda. As regras de volume, curva, conteúdo e limites ficam no gerador, e o `python -m pytest` chega a elas pelo banco gerado e pela API do exemplo (`tests/test_exemplo*.py`). As conferências de documento ficam em `tests/test_readme.py`, `tests/test_docs_tag.py` e `tests/test_relatorio_impacto.py`.

1. `switch.exemplo.preparar` (exists): na subida com `SWITCH_EXEMPLO=1`, um arquivo ausente ou vazio gera o banco; um banco de exemplo que já existe não é tocado.
2. `switch.exemplo.gerar` (exists): 24 meses até o dia da geração, o primeiro sem uso. Em cada dia, quem pergunta e quantas vezes, pela curva de adoção, pelo dia da semana e pelo fechamento do mês.
3. Conteúdo, em `switch.exemplo` (new): perguntas por setor, cada uma com a sua resposta, em conversas de 5 a 15 turnos, uma parte com anexo fictício. A rota vem de `switch.router.decide` (exists) e o custo de `switch.pricing.cost_usd` (exists).
4. Limites, em `switch.exemplo` (exists): limites e tetos proporcionais ao uso do mês corrente, com a bloqueada, a acima de 80% e a sem limite como hoje.
5. `switch.api` (exists): lê o `exemplo.db` em "Uso", "Registros", "Indicadores", "Ranking", "Equipe", "Início", "Limites", nas conversas e na busca.
6. `README.md` e `docs/02-contrato-de-sucesso.md` (exists): cinco indicadores, o lugar do código e a faixa da máquina. `tests/test_docs_tag.py`, `tests/test_readme.py` e `tests/test_relatorio_impacto.py` (exists) conferem.

```mermaid
flowchart LR
    A["switch.exemplo.preparar (exists)"] -- "banco de exemplo já existe" --> F["switch.api (exists)"]
    A -- "ausente ou vazio" --> C["switch.exemplo.gerar (exists)"]
    C --> D["switch.exemplo conteúdo (new), switch.router.decide (exists), switch.pricing.cost_usd (exists)"]
    D --> E["switch.exemplo limites (exists)"]
    E --> F
    G["README.md e docs/02-contrato-de-sucesso.md (exists)"] --> H["tests/test_docs_tag.py, tests/test_readme.py, tests/test_relatorio_impacto.py (exists)"]
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | O "banco de exemplo" deixa de ter 12 meses e cerca de 100 perguntas por mês e passa a ter 24 meses com volume de empresa média (AD-094, detalhada nesta rodada). Nenhum código decide por esse número: `preparar` olha só a marca `example_marker`. "Indicadores do README" passam de seis para cinco; o custo por turno continua na tela "Indicadores", no relatório e no case. A data da `v1.0` é a do fechamento do projeto |
| stored data | Nada a migrar. O `data-exemplo/exemplo.db` da máquina do autor só é refeito se for apagado antes da subida. Apagar o arquivo, reconstruir a imagem e recriar o contêiner é um ato à parte, com o sim do autor |
| readers | "Uso", "Registros", "Indicadores", "Ranking", "Equipe", "Início", "Limites", a lista de conversas e a busca do 8001 passam a ler o banco novo. O seletor de mês continua com 12 meses (`switch/meses.py`, `QUANTOS = 12`), e os 12 mais antigos aparecem só na visão "Ano". O produto medido (8000) lê o mesmo de antes |
| docs | `README.md` (linhas 30 a 44, 45, 105 e 154), `docs/02-contrato-de-sucesso.md`, `docs/03-sistema.md`, `docs/glossario-e-decisoes.md`, o docstring de `switch/exemplo.py` e `CHANGELOG.md` ("12 meses" vira 24; cinco indicadores) |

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

New: nada. As tabelas e colunas são as mesmas; o banco de exemplo só ganha mais linhas, e `attachments` e `turns.attachment_name` passam a ter linhas nele.

## Surface

None - nada consumido de fora muda: nenhuma rota nova, nenhuma assinatura alterada.

## Landing

None - o único dado gravado é o `exemplo.db`, que sai da semente fixa e se refaz apagando o arquivo; nenhum esquema, contrato ou dependência nova.

- Found in build (S2): the example bank gets `CREATE INDEX turns_conversation ON turns(conversation_id)`, written only by `switch.exemplo.gerar`. Reversible: deleting `exemplo.db` and regenerating. Rejected: the index in the `Store` schema, which would write it into the measured `data/switch.db` on the next start of the 8000.
- Nothing else in this change is hard to reverse

## Criteria

"Gerado" quer dizer gerado com a data que o teste fixa, `HOJE = 30/11/2026`. A janela vai de `2024-12` a `2026-11`. "Mês completo" é um mês da janela que não é o primeiro nem o corrente (`2026-11`).

### S1: 24 meses com volume e curva de empresa média - problema 8 (P1)

O autor entra no 8001 e vê os gráficos de "Uso" e "Indicadores" cheios nas visões dia, semana, mês e ano, com as situações de hoje no lugar.

**Acceptance Criteria**

1. WHEN o banco de exemplo é gerado THEN o gerador SHALL gravar turnos em 23 dos 24 meses da janela, com as três rotas em cada um, e nenhum turno no primeiro
   - `2024-12` sem turno; de `2025-01` a `2026-11`, turnos de `numero`, `simples` e `forte`
2. WHEN o banco de exemplo é gerado THEN o custo da empresa em cada um dos três últimos meses completos SHALL ficar entre US$ 100 e US$ 250, somado de `usage_events.cost_usd`
   - de agosto a outubro de 2026: cada mês entre 100 e 250; o gerador de hoje (menos de US$ 1) é reprovado
3. WHEN o banco de exemplo é gerado THEN, nos três últimos meses completos, a média de turnos por pessoa com turno por dia útil SHALL ficar entre 10 e 20, e a rota forte SHALL responder entre 40% e 60% dos turnos, com média entre 2.000 e 4.000 tokens de entrada e entre 500 e 1.200 de saída por turno forte
4. WHEN o banco de exemplo é gerado THEN os turnos dos três últimos meses completos SHALL somar pelo menos o dobro dos turnos dos três primeiros meses com uso, AND os três últimos meses completos entre os 12 que a visão "Mês" mostra SHALL somar pelo menos 1,3 vez os três primeiros desses 12
   - visão "Mês" de 30/11/2026: de `2025-12` a `2026-11`; compara `2025-12` a `2026-02` com `2026-08` a `2026-10`
5. WHEN o banco de exemplo é gerado THEN os turnos de sábado e domingo juntos SHALL ser menos de 10% dos turnos dos 24 meses, AND nenhum dia útil de um mês completo SHALL ficar sem turno na empresa
6. WHEN o banco de exemplo é gerado THEN o Financeiro SHALL ter, nos últimos 5 dias úteis de cada mês completo, uma média de turnos por dia de pelo menos 1,5 vez a média dos outros dias úteis do mesmo mês
7. WHEN o banco de exemplo é gerado THEN cada turno SHALL custar o que `cost_usd` dá para o modelo e os tokens dele, AND a rota e o motivo SHALL ser os que `decide` devolve para a pergunta, o anexo e as perguntas anteriores da conversa
8. WHEN o banco de exemplo é gerado THEN o mês corrente SHALL manter as situações de hoje: a bloqueada com 100% ou mais; a acima de 80% entre 80% e 99%; a sem limite; a desativada com turno; a pendente sem evento; a troca de setor com turnos no Comercial e em Operações; o bônus de 5.000 tokens da pessoa e o de 10.000 do setor; um anexo recusado, uma entrada recusada e um bloqueio por limite; e o RH sem uso nos 24 meses
9. WHEN o banco de exemplo é gerado THEN nenhuma pessoa além da bloqueada e da acima de 80% SHALL passar de 80% do próprio limite no mês corrente, AND o teto de cada setor SHALL ser a soma dos limites do setor mais 10% dela, arredondada para cima ao milhar
10. WHEN o banco é gerado duas vezes com a mesma data THEN as linhas SHALL ser as mesmas (semente fixa), AND as pessoas, os setores, o domínio `empresa.ficticia` e o CPF `000.000.000-00` SHALL ser os de hoje
11. WHEN `renata.campos@empresa.ficticia` pede a série de "Uso" (`GET /api/uso/serie`) em "dia", "semana", "mês" e "ano" no banco gerado THEN cada período com turno SHALL vir com total maior que zero, AND "ano" SHALL trazer 2025 e 2026, com 2026 maior que 2025
12. WHEN a administradora abre "Uso", "Registros" e "Indicadores" do mesmo mês no 8001 THEN o custo e os turnos do mês SHALL bater entre as três telas
13. WHEN o gestor do RH (`paulo.teixeira@empresa.ficticia`) abre "Uso" no 8001 THEN a tela SHALL mostrar o estado vazio de hoje
14. WHILE o produto roda sem `SWITCH_EXEMPLO` (porta 8000) the system SHALL abrir o banco medido como hoje, sem nenhuma linha do gerador
15. WHEN o banco de exemplo é gerado na máquina do autor THEN a geração SHALL levar menos de 30 s, AND a suíte SHALL gerar o banco uma vez por sessão de teste e copiar o arquivo para cada teste que precisa dele
16. WHEN a administradora abre "Uso", "Registros" e "Indicadores" do mês corrente no navegador, contra a API do exemplo sobre o banco gerado THEN cada tela SHALL terminar de carregar em até 2 s; IF uma delas passar disso THEN o volume SHALL descer dentro das faixas dos critérios 2 e 3, sem mudar tela
17. WHEN alguém lê `README.md`, `CHANGELOG.md`, `docs/03-sistema.md`, `docs/glossario-e-decisoes.md` ou o docstring de `switch/exemplo.py` THEN o produto de exemplo SHALL ter 24 meses de uso, e nenhum deles SHALL dizer 12 meses

### S2: conversas, anexos e busca de empresa - problema 8 (P1)

O autor abre conversas no 8001 e elas parecem de uma empresa: pergunta do setor, resposta que responde, anexo, e a busca acha o que procura.

**Acceptance Criteria**

18. WHEN o banco de exemplo é gerado THEN cada setor com uso SHALL ter pelo menos 8 perguntas próprias, cada uma gravada sempre com a mesma resposta, que é só dela, AND nenhum turno SHALL ter a resposta "Resposta fictícia do exemplo."
    - pergunta do Jurídico sobre contrato → resposta sobre contrato; a mesma resposta para duas perguntas diferentes → reprovado
19. WHEN o banco de exemplo é gerado THEN toda conversa fora das situações do mês corrente (critério 8) SHALL ter de 5 a 15 turnos, todos no mesmo dia, AND nenhuma pessoa SHALL ter mais de 60 conversas num mês
20. WHEN o banco de exemplo é gerado THEN pelo menos 5% dos turnos SHALL ter anexo, com `turns.attachment_name` terminado em `.pdf`, `turns.attachment_text` não vazio e uma linha em `attachments` na mesma conversa, AND a rota do turno com anexo SHALL ser a que `decide` devolve com o texto do anexo
    - anexo sem CPF nem CNPJ → `forte`; anexo com `000.000.000-00` → `numero`, "havia CPF no anexo"
21. WHEN o banco de exemplo é gerado THEN toda pergunta, resposta e texto de anexo SHALL ser ficção: CPF só `000.000.000-00`, CNPJ só `00.000.000/0000-00`, e nenhum nome completo, nome ou sobrenome do elenco medido (`switch/store.py`, `USERS`) como palavra com inicial maiúscula
22. WHEN uma pessoa do Jurídico com uso entra no 8001 e busca "contrato" nas conversas THEN a busca SHALL trazer pelo menos um resultado
23. WHEN a administradora troca para uma pessoa do Financeiro no 8001 e abre uma conversa com anexo THEN a tela SHALL mostrar as perguntas, as respostas e o nome do anexo, como mostra uma conversa do produto medido
24. WHEN uma pessoa do Financeiro com uso abre o chat no navegador, contra a API do exemplo sobre o banco gerado THEN a lista de conversas SHALL terminar de carregar em até 2 s; IF passar disso THEN o volume SHALL descer como no critério 16
25. WHEN alguém tenta perguntar no chat do 8001 THEN o produto SHALL responder "Dados de exemplo: só leitura.", como hoje, sem chamar modelo

### S3: o README e o contrato como o aulão lê - problema 10 (P1)

O avaliador acha no README cinco indicadores e o lugar do código, e no contrato a faixa de preço da máquina.

**Acceptance Criteria**

26. WHEN alguém lê a seção "Indicadores" do `README.md` THEN a tabela SHALL ter cinco linhas (custo do conjunto pelo switch, custo por pessoa no mês, rotas certas nos casos de avaliação, pessoas ativas no mês e turnos com CPF ou CNPJ formatado respondidos fora), AND logo abaixo dela uma frase SHALL dar o custo por turno com baseline, meta e medido iguais aos de hoje, dizendo que ele é a mesma medição de 30/11/2026 do custo do conjunto
27. WHEN alguém lê o `docs/02-contrato-de-sucesso.md` THEN o texto SHALL dizer quais são os cinco indicadores do README, AND a linha "Custo por turno" da tabela de métricas SHALL continuar com os mesmos números, marcada como apoio do custo do conjunto
28. WHEN alguém procura o código da entrega 3 no `README.md` THEN a linha da entrega 3 em "Equipe" e o começo de "Como funciona" SHALL dizer que o código está em `switch/` (API e regras, Python) e `web/` (telas, React), e que não há `src/`
29. WHEN alguém lê os campos Problema, Linha de base e Riscos conhecidos do `docs/02-contrato-de-sucesso.md` THEN eles SHALL dizer que a demonstração não tem máquina da empresa e que a faixa de preço de um servidor para a rota de número, com o efeito no ROI, está no relatório de impacto e em `docs/pesquisa-custo-maquina.md`, AND os números que o contrato citar (preço do servidor em real e em dólar, ROI e payback com ele) SHALL ser os do relatório, conferidos por teste

### S4: a data da tag e o registro do processo - problemas 3 e 10 (P2)

O STATE diz qual é a data da tag e o que a revisão achou no processo.

**Acceptance Criteria**

30. WHEN alguém lê o `.specs/STATE.md` THEN uma decisão SHALL dizer que a data definitiva da tag `v1.0` é a do fechamento do projeto, com as palavras do autor de 14/12/2026, e que o `CHANGELOG.md` recebe essa data no commit que for tagueado (detalha a AD-080 e a AD-097)
31. WHEN alguém lê o `.specs/STATE.md` THEN um item SHALL registrar os pontos de processo do problema 10: a rodada `custo-maquina` passou de três arquivos sem `plan.md`, e o passe de correção dela ninguém revisou; e o `75e0e0f` mistura duas rodadas. O item 127, que ainda diz que mover a tag espera o sim do autor, SHALL ganhar a correção num item novo
32. WHEN alguém lê o `.specs/features/exemplo-volume/plan.md` THEN a primeira linha depois do título SHALL dizer que ele foi substituído por este plano

## Out of scope

| Excluded | Why |
| --- | --- |
| Mudar o banco medido ou a porta 8000 | o relatório de impacto e o case usam só o que foi medido (AD-069) |
| Liberar o chat no exemplo | muda a regra de só leitura |
| Seletor de mês com 24 meses | o autor escolheu "Fica com 12 na tela (Recomendado)" |
| Paginar "Registros" ou a lista de conversas no servidor | o autor escolheu "Conversas longas e teto (Recomendado)": se a tela passar de 2 s, desce o volume |
| Tirar o custo por turno da tela "Indicadores", do relatório ou do case | a regra do aulão é sobre os indicadores do README; a tela e os documentos de conta continuam com ele |
| Mover arquivos para `src/` | o autor escolheu "Uma frase no README (Recomendado)" |
| Apagar o `data-exemplo/exemplo.db`, reconstruir as imagens, recriar os contêineres, mover a tag, avançar o `main`, push | cada um é um ato à parte, com o sim do autor |
| Registrar busca como evento | a busca não grava nada hoje, nem no medido |
| Mais pessoas ou setores | as 40 pessoas e os 5 setores ficam (AD-069) |
| Data no `CHANGELOG.md` | ela muda no commit que for tagueado, no fechamento (critério 30) |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Volume | umas 15 perguntas por pessoa ativa por dia útil, cerca de metade na rota forte, uns 3 mil tokens de entrada e 800 de saída por turno forte, cerca de US$ 150 por mês | autor: "Mais forte e maior (Recomendado)" | y |
| 24 meses na tela | o seletor fica com 12; o crescimento aparece também nos 12 da visão "Mês" (critério 4); o mês vazio fica no total de 2025 | autor: "Fica com 12 na tela (Recomendado)" | y |
| Telas pesadas | conversas de 5 a 15 turnos; até 2 s em "Uso", "Registros", "Indicadores" e na lista de conversas; se passar, desce o volume | autor: "Conversas longas e teto (Recomendado)" | y |
| Indicadores do README | cinco na tabela; custo por turno numa frase abaixo; README e contrato mudam juntos | autor: "Cinco na tabela (Recomendado)" | y |
| `src/` | uma frase no README, em "Equipe" e em "Como funciona" | autor: "Uma frase no README (Recomendado)" | y |
| `docs/02` | cita a faixa da máquina nos três campos, com os números conferidos contra o relatório | autor: "Citar a faixa (Recomendado)" | y |
| Data da tag | a do fechamento do projeto | autor, no pedido: "a data definitiva é a data de quando fehcar o projeto" | y |
| Mês vazio, respostas plausíveis, 24 meses, só leitura | como na AD-094 | respostas do autor de 13/12/2026 | y |
| Data dos critérios | 30/11/2026, a `HOJE` que os testes já fixam | a revisão mostrou que o plano anterior dizia 13/12 e os testes fixam 30/11 | n |
| Teto do setor | soma dos limites mais 10%, arredondada para cima ao milhar | o plano anterior dizia "mais uma reserva" sem número; a reserva de hoje (20.000 tokens) some perto de limites de centenas de milhares | n |
| Onde se mede o tempo das telas | API do exemplo num banco gerado em pasta temporária, servidor de desenvolvimento do `web/`, navegador do Playwright, 1440 px | não toca no contêiner nem no `data-exemplo/`; o contêiner só muda com o sim do autor | n |

**Open questions:** none - all resolved or logged above.

## Differences from the source

None - the product matches the source

## Sources

- `.specs/evaluations/revisao-sessao-20261213.md` - binding - os problemas 3, 8 e 10 e as contas do problema 8
- `.specs/features/exemplo-volume/request.md` e `plan.md` - binding - o pedido de 13/12 e as respostas da AD-094, que este plano completa
- `.specs/features/revisao-3-8-10/request.md` - binding - o pedido e as respostas de 14/12
- AD-069, AD-070, AD-080, AD-094, AD-095 e AD-097 em `.specs/STATE.md`
