# Validação externa de 13/12: os achados corrigidos antes da tag

**Approved**: 2026-12-13 - user: "aprovado, pode commitar, vamos executar em nova sessao com outro modelo. como esta nas nossas regras"
**Settled mid-build:** none
**Review:** sent at 6e20080
**Fix pass:** done - P2: `tests/test_atalho_rebaixado.py` passa a ter um turno de verdade na conversa vista, confere que o texto da pergunta não vaza depois do rebaixamento e cobre `/api/equipe` no caso do gestor (os três casos de rebaixamento falham sem o conserto da S1); P3 fica (o filtro do setor segue guardado pelo caso do mês passado); P1 (a frase "igual à licença" com dois valores em real diferentes) e P4 (a mensagem de sucesso da mudança de setor sem o bônus futuro) são decisões de produto e ficam com o autor; P5 é esta linha e o item 106 do STATE. Suíte: 1072 passando.

Pedido em `request.md`. Relatório fora do git: `C:\Users\Yang Oliveira\WorkSpace\_validacao-externa\relatorio.md`, sobre o commit `e40c976`. O `main` está em `2704f10`, que só acrescenta itens ao STATE.

## Conferência dos achados

Cada achado foi conferido antes de entrar. "Rodado" quer dizer reproduzido em 13/12/2026 por um script fora do repositório, com `TestClient` sobre um banco temporário e dado sintético; "lido" quer dizer conferido no arquivo e na linha.

| Achado do relatório | Como foi conferido | Resultado |
| --- | --- | --- |
| 1 Alta: administrador rebaixado segue na sessão do atalho | Rodado | Confirma. `GET /api/sessao` devolve a Ana com `entrou_como` e `demo: false`; `GET /api/conversas/{id}` devolve 200 com a pergunta dela. `Store.session_user` (`switch/store.py:232-237`) confere só se a origem existe e está ativa |
| 2 Média: gestor movido vê o Início vazio | Rodado | Confirma, e é mais largo: `turnos` zerado com `conta.mes` em 1 turno; "Uso", "Registros" e "Ranking" dela também não mostram o turno, porque o gestor vê o setor atual (`scope_snapshot`, `switch/usage.py:564-574`). O autor decidiu corrigir só o Início (AD-081) |
| 3 Média: o exemplo grava `first_login_at` | Rodado | Confirma. `primeiro_acesso_pendente` do Leonardo passa de `true` a `false` e a coluna ganha a hora. `create_app` (`switch/api.py:157-161`) anula `add_event` e `record_swap`, não `record_first_login`. Achado a mais: a marca também cai enquanto a sessão por senha existe (`_PENDING`, `switch/store.py:1096-1099`), e sessão vencida não é apagada |
| 4 Média: bônus de outro mês acompanha a pessoa | Rodado | Confirma. Com limite 1.000 no Jurídico, `2026-11` e `2027-01` dão limite 1.500; sobram duas linhas em `user_month_bonuses` com o setor antigo. Achado a mais: nesses meses "Uso" diz distribuído 1.500 e a guarda de `set_limit` conta 1.000, porque `_distribution` filtra por setor e `snapshot` não |
| 5 Média: documentos dizem "tag de 12/12/2026" | Lido, e `git tag -l` rodado (vazio) | Confirma em `docs/01:75`, `docs/02:22,23,62,72`, `docs/06-case.md:3,72`, `docs/glossario-e-decisoes.md:34,54`, `CHANGELOG.md:3,5`. O relatório não viu `docs/Checklist de finalização…md:3,10,33,66`, que diz o mesmo. `docs/02:62` não traz a fila de 10/12 (PRD, linha 79) |
| 6 Média: três textos do Simulador só em dólar | Rodado com `SWITCH_USD_BRL=5.6696`, e lido `web/src/pages/Simulador.tsx:243` | Confirma: `cenario`, `frase` e a linha "Na licença de…". Um teste existente afirma a `frase` em dólar com cotação (`tests/test_simulador_empate.py:210`): por isso a `frase` não muda e entram campos novos |
| 7 Baixa: favicon 404 | Lido (`web/index.html`, `web/public/` só tem `fonts`) | Confirma. Entra |
| 8 Baixa: imagem conferida só pelos bytes iniciais | Não conferido | Fora: o pedido não o lista entre os baixos |
| 9 Baixa: avatar transparente sem fundo | Lido (`web/src/components/PessoaAvatar.tsx:41-52`) | Confirma. Entra |
| 10 Baixa: "Custo por pessoa" com 39 linhas | Lido (`web/src/pages/Indicadores.tsx:150-183`, sem rolagem) | Confirma. Entra |
| 11.1 Baixa: casas do custo por turno em real | Rodado | Confirma: `medido_brl_label` do `custo_turno` é `R$ 0,053328` ao lado de `US$ 0,0094`; `README.md:38` repete, `docs/02:36` e `docs/05:14` dizem `R$ 0,0533`. Entra |
| 11.2 a 11.4 Baixa: omissões nos documentos | Lido | Confirma: `README.md:34-40` tem quatro indicadores; `docs/01-ontologia.md:35,54` não citam a troca de pessoa; `docs/04-painel-de-evals.md:108-109` (o relatório diz 107-108) trazem "S6 da versão da banca". Entra |
| 12.1 Baixa: "Usuários" e "Pessoas" | Lido | Confirma: `web/src/routes.tsx:14` e `web/src/pages/Pessoas.tsx:31` dizem "Pessoas"; a aba (`routes.tsx:39`), a ajuda (`switch/jornada.py:191`), `switch/mudanca.py:152,154` e os documentos dizem "Usuários". Entra |
| 12.2 a 12.5 Baixa: esqueleto de "Uso", ícone do Início, ordem do Ranking, "send Enviar" | Não conferido | Fora: o pedido não os lista; 12.4 e 12.5 já estão nos itens 101 e 102 do STATE |
| 12.6 Baixa: e-mail pessoal em `.specs/` | Rodado (`git grep`) | Confirma em cinco arquivos. O autor decidiu que fica (AD-081): é o autor de todo commit do histórico |

## Problem

O produto que a banca avalia em 15/12/2026 tem seis defeitos que uma validação de fora achou em 13/12 e que a suíte de 1.037 testes não pega.

Um administrador que troca para ver outra pessoa e é rebaixado continua, por até 12 horas, vendo a conta e lendo as conversas dela. Uma gestora que muda de setor abre o Início e lê "Nenhuma pergunta neste mês" ao lado de uma conta do mês que mostra os turnos dela. No produto de exemplo, que é só de leitura, entrar com a senha de quem está "primeiro acesso pendente" apaga a marca para sempre. O bônus que um setor deu a uma pessoa para outro mês soma no limite dela no setor novo, e nesse mês a tela e a guarda do limite discordam do distribuído. Com a cotação informada, três textos do Simulador mostram só dólar, contra a AD-058. E seis documentos que a banca lê afirmam uma tag de 12/12/2026 que não existe, e o contrato não traz a fila de corte de 10/12.

Quem paga: a Ana, cuja conversa um colaborador lê; o gestor do setor novo, que vê um limite que não deu; o autor, diante da banca, com um documento que contradiz o repositório.

Quando isto entra: quem deixa de ser administrador para de ver a outra pessoa no pedido seguinte; o Início de quem mudou de setor bate com a conta do mês; o exemplo não muda ao entrar; o bônus de outro mês não atravessa setor; o Simulador mostra o real em todo texto; e nenhum documento afirma uma data de tag.

## Shape

Reusa o que já existe: a sessão com origem (AD-066), `decidir` e `update_person` da mudança de setor (AD-071), a anulação de escritas do exemplo em `create_app` (item 100 do STATE), `_em_real` de `switch/indicators.py` para o texto "R$ … (US$ …)" e `moeda()` do front. Toda regra que muda resultado roda no pacote `switch`, que `python -m pytest` alcança: quem a sessão vê (`switch/store.py`), quais turnos o Início conta (`switch/inicio.py`), qual bônus soma e qual é apagado (`switch/store.py`, `switch/mudanca.py`), o texto em real (`switch/simulador.py`, `switch/indicators.py`). O front só mostra o que chega pronto.

O pedido mais sensível, o da sessão depois do rebaixamento:

1. O pedido com o cookie da sessão do atalho -> `switch/api.py` (exists) - a função que identifica quem vê pede a pessoa da sessão
2. `Store.session_user` (exists) - lê a sessão e a origem; se a origem não é mais administradora, devolve a origem como a pessoa da sessão, sem `origin` (AD-078)
3. `switch/api.py` (exists) - a rota responde para quem a sessão diz: a conversa da pessoa que era vista não é mais dela, 403
4. out: `GET /api/sessao` devolve quem entrou, com o perfil novo, `entrou_como: null` e `demo: false`

```mermaid
sequenceDiagram
    participant B as Browser do ex-administrador
    participant A as switch/api.py
    participant S as Store.session_user
    B->>A: 1. GET /api/conversas/{id da Ana}, cookie do atalho
    A->>S: 1. quem é a pessoa desta sessão?
    S-->>A: 2. a origem não é mais admin: a pessoa é a origem
    A-->>B: 3. 403, a conversa não é dela
    B->>A: GET /api/sessao
    A-->>B: 4. quem entrou, perfil novo, entrou_como nulo, demo falso
```

Os outros consertos, cada um num módulo só:

5. `POST /api/entrar` no exemplo -> `switch/api.py` (exists) - na montagem do app, o exemplo não grava `first_login_at`, e a marca de pendente não lê sessão
6. `GET /api/inicio` -> `switch/inicio.py` (exists) - `turnos` sai dos turnos do mês da própria pessoa, a mesma fonte de `conta.mes`
7. `PUT /api/pessoas/{email}` com setor novo -> `Store.update_person` (exists) - apaga o bônus do mês corrente e dos seguintes; `Store.account` e `Store.snapshot` (exists) somam só o bônus do setor atual
8. `GET /api/simulador` com cotação -> `switch/simulador.py` (exists) - acrescenta os três textos com o real na frente
9. `GET /api/indicadores` com cotação -> `switch/indicators.py` (exists) - o real do custo por turno com quatro casas

```mermaid
flowchart LR
    API["switch/api.py"]
    API -->|"5. entrar no exemplo: sem first_login_at"| API
    API -->|"6. turnos do mês da própria pessoa"| INI["switch/inicio.py (exists)"]
    API -->|"7. setor novo: apaga bônus corrente e futuros"| UP["Store.update_person (exists)"]
    API -->|"7. limite com bônus só do setor atual"| ACC["Store.account (exists)"]
    API -->|"7. o mesmo em Uso"| SNAP["Store.snapshot (exists)"]
    API -->|"8. três textos em real"| SIM["switch/simulador.py (exists)"]
    API -->|"9. custo por turno com 4 casas"| IND["switch/indicators.py (exists)"]
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | "Sessão do atalho" queria dizer "vê outra pessoa enquanto a origem está ativa"; passa a "vê outra pessoa enquanto a origem está ativa e é administradora". Quem ramifica nisso hoje: `_swapper`, `_quem_entrou`, `_entrou_como`, `_demo` e `_dona_da_imagem` em `switch/api.py`, todos a partir de `person["origin"]` |
| domain | "Bônus da pessoa no mês" queria dizer "toda linha dela naquele mês"; passa a "as linhas dela naquele mês dadas pelo setor em que ela está". Quem lê: `Store.account`, `Store.snapshot`, `_decidir` |
| stored data | Nada a migrar. `user_month_bonuses` já guarda `sector_id`; linha de mês passado de quem já mudou de setor fica onde está e deixa de somar pela leitura. Nenhuma coluna nova |
| readers | "Uso", "Limites", o Início do gestor e a barra do chat leem o limite com o bônus: passam a mostrar o mesmo que a guarda de `set_limit`. "Editar pessoa" lê a prévia: ganha uma frase. "Usuários" lê `primeiro_acesso_pendente` |

```mermaid
erDiagram
    users ||--o{ sessions : "é vista em"
    users ||--o{ sessions : "entrou em (origin_user_id)"
    users ||--o{ user_month_bonuses : "recebe"
    sectors ||--o{ user_month_bonuses : "concede"
    users ||--o{ usage_events : "gera"
```

New: nothing - nenhuma entidade, coluna ou relação nova; mudam as regras de leitura e o que a mudança de setor apaga.

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `GET /api/simulador` | sem mudança | Só com cotação, a mais: `resultado.frase_real`, `resultado.cenario_real`, `entrada.licenca_real`. Sem cotação as três chaves não vêm. `frase`, `cenario` e `licenca_label` não mudam | `200`, `401`, `403`, `422` | administrador; sem sessão 401; outro perfil 403; no exemplo 403 |
| `GET /api/pessoas/{email}/mudanca` | sem mudança | `consequencias` ganha uma frase quando a pessoa muda de setor e tem bônus em mês futuro | `200`, `401`, `403`, `404` | administrador; sem sessão 401; outro perfil 403 |

As outras rotas tocadas (`/api/sessao`, `/api/inicio`, `/api/indicadores`, `/api/conta`, `/api/uso`, `/api/pessoas`) mantêm a forma: muda o valor de campos que já existem.

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| Os três textos em real do Simulador | Chaves presentes só com cotação: `resultado.frase_real` = `"Neste cenário o pago por uso custa R$ 11,73 (US$ 2,07) por pessoa no mês, abaixo da licença de R$ 113,39 (US$ 20,00)."`, `resultado.cenario_real` = `"200 pessoas, licença de R$ 113,39 (US$ 20,00), 10 perguntas por dia, 22 dias no mês, R$ 0,0533 (US$ 0,0094) por turno"`, `entrada.licenca_real` = `"R$ 113,39 (US$ 20,00)"`. O nome termina em `_real`, não em `_brl`: `simulador._brl` passa toda chave `_brl` por `Decimal` | Trocar o texto de `frase` e `cenario` quando há cotação: `tests/test_simulador_empate.py:210` afirma a `frase` em dólar com cotação, e nenhum teste existente muda. Montar o texto no front: o front não formata dinheiro (AD-058) |

- Nothing else in this change is hard to reverse: as outras mudanças são regra de leitura, uma exclusão a mais na mudança de setor e texto.

## Criteria

### S1: Quem deixa de ser administrador para de ver a outra pessoa (P1)

Achado 1, alta. A sessão do atalho volta a ser de quem entrou (AD-078).

**Acceptance Criteria**

1. WHILE uma sessão nasceu do atalho "Trocar de pessoa", IF quem entrou não é mais administrador THEN the system SHALL responder a todo pedido dessa sessão como a conta de quem entrou, com o perfil e o setor atuais dele
   - B (admin) troca para a Ana e é rebaixado a colaborador do RH → `GET /api/sessao` devolve `pessoa.email` de B, `perfil: "colaborador"`, `entrou_como: null`, `demo: false`
   - o caso forte: B é rebaixado a gestor do setor da Ana → `GET /api/conversas` devolve as conversas de B, nenhuma da Ana; a conversa da Ana só chega a ele por `GET /api/equipe`, pela regra do gestor
2. WHILE a mesma sessão, WHEN ela pede `GET /api/conversas/{id}` de uma conversa da pessoa que era vista THEN the system SHALL responder 403, sem o texto da conversa
3. WHILE a mesma sessão, WHEN ela pede `POST /api/trocar` ou `GET /api/elenco` THEN the system SHALL responder 403 com "Só quem entrou como administrador troca de pessoa." (`tests/test_mudanca_perfil.py:275`, que fica como está)
4. WHILE quem entrou continua administrador, the system SHALL manter a sessão do atalho como hoje: a pessoa vista, `entrou_como` com quem entrou e `demo: true`
5. IF quem entrou foi desativado THEN the system SHALL continuar respondendo 401 a essa sessão (critério 39 da R3a, sem mudança)
6. WHEN o ex-administrador recarrega a página com essa sessão THEN the system SHALL mostrar a conta dele, sem a faixa "Você entrou como…" e sem "Trocar de pessoa" no menu

### S2: O produto de exemplo não muda quando alguém entra (P1)

Achado 3. Entrar, sair e trocar continuam funcionando (AD-069); nenhuma linha de `users` muda.

**Acceptance Criteria**

7. WHILE `SWITCH_EXEMPLO` está ligado, WHEN uma pessoa entra com e-mail e senha THEN the system SHALL abrir a sessão sem gravar `users.first_login_at`
   - as linhas de `users` antes e depois da entrada são iguais, coluna por coluna
8. WHILE `SWITCH_EXEMPLO` está ligado, the system SHALL devolver o mesmo `primeiro_acesso_pendente` de cada pessoa antes de ela entrar, enquanto a sessão dela existe e depois de ela sair
   - Leonardo Assis, gerado como pendente: `true` antes, `true` com a sessão aberta, `true` depois de sair
   - o caso forte: ele entra e não sai (a linha da sessão fica) → continua `true`
9. WHILE `SWITCH_EXEMPLO` está desligado, WHEN uma pessoa entra com senha pela primeira vez THEN the system SHALL gravar `first_login_at` uma vez e tirar a marca de pendente, como hoje

### S3: O Início de quem mudou de setor conta o mês inteiro (P1)

Achado 2. Só o cartão do Início muda (AD-081).

**Acceptance Criteria**

10. The `GET /api/inicio` SHALL devolver em `turnos` os turnos da própria pessoa no mês corrente, por rota, em todos os setores em que ela os fez, com `total` e `vazio` saindo dessa conta
    - Helena, gestora, 1 turno simples no Financeiro, movida para o RH → `turnos` = `{numero: 0, simples: 1, forte: 0, total: 1}`, `vazio: false`
    - o caso forte: 1 turno no Financeiro antes e 2 no RH depois → `total: 3`
    - pergunta bloqueada, anexo recusado, turno de outra pessoa e turno do mês passado não contam (como hoje)
11. The `GET /api/inicio` SHALL devolver `turnos` igual a `conta.mes.turns`, rota por rota, na mesma resposta, para colaborador e para gestor, com ou sem mudança de setor
12. WHILE a pessoa é gestora, the `GET /api/inicio` SHALL continuar devolvendo em `setor` a reserva e os grupos do setor atual dela
13. The "Uso", "Registros" e "Ranking" do gestor SHALL continuar mostrando só o setor atual: o turno que a Helena fez no Financeiro aparece para o administrador no Financeiro, com `mudou_de_setor`, e não aparece no "Uso" dela no RH
14. WHEN a Helena, já no RH, abre "Início" THEN the system SHALL mostrar em "Suas perguntas no mês, por rota" o turno simples dela, e não "Nenhuma pergunta neste mês. Abra o chat para fazer a primeira."

### S4: O bônus fica no setor que o concedeu (P1)

Achado 4 (AD-079).

**Acceptance Criteria**

15. WHEN o administrador muda uma pessoa de setor THEN the system SHALL apagar o bônus dela do mês corrente e de todo mês seguinte, e manter o de mês anterior
    - Bruno com bônus de 500 em `2026-11`, no mês corrente e em `2027-01`, movido no mês corrente → sobra só a linha de `2026-11`
16. The limite com bônus de uma pessoa num mês SHALL somar só o bônus concedido pelo setor em que ela está, em `GET /api/conta`, `GET /api/uso`, `GET /api/inicio` e na decisão do bloqueio da rota forte
    - Bruno no Jurídico com limite 1.000 → em `2026-11` e em `2027-01`: bônus 0, limite 1.000
    - o caso forte: Bruno volta ao Financeiro e recebe limite 2.000 → em `2026-11` o limite é 2.500 (o bônus passado vale no setor que o deu) e em `2027-01` é 2.000 (o futuro foi apagado na primeira mudança)
17. The `distributed_tokens` e o `reserve_tokens` de um setor em `GET /api/uso` SHALL ser, em todo mês, os mesmos que `PUT /api/pessoas/{email}/limite` e `POST /api/pessoas/{email}/bonus` usam para aceitar ou recusar
    - depois da mudança do Bruno, o Jurídico em `2027-01`: distribuído 1.000 nos dois; o Financeiro em `2027-01`: a reserva volta ao teto
18. WHEN o administrador pede a prévia de uma mudança de setor de quem tem bônus em mês futuro THEN the system SHALL acrescentar às consequências a frase "O bônus de 500 tokens de meses seguintes também volta para a reserva do Financeiro.", com a soma dos meses futuros e o setor de origem
    - sem bônus futuro a frase não vem; a frase do mês corrente e `limite_devolvido` não mudam
19. WHEN o administrador muda só o perfil de uma pessoa, sem mudar o setor, THEN the system SHALL manter todo bônus dela

### S5: O real em todo texto do Simulador e no custo por turno (P2)

Achado 6 e o baixo 11.1 (AD-058, AD-081).

**Acceptance Criteria**

20. WHERE a cotação está informada, the `GET /api/simulador` SHALL trazer `resultado.frase_real`, `resultado.cenario_real` e `entrada.licenca_real` na forma da porta do Landing, com cada valor em real seguido do dólar entre parênteses
    - com `SWITCH_USD_BRL=5.6696` e o cenário inicial: os três textos do Landing, letra por letra
    - o caso forte: `licenca_usd=0.21`, situação "no ponto" → `frase_real` termina em "igual à licença de R$ 1,19 (US$ 0,21)."
21. WHERE a cotação não está informada, the `GET /api/simulador` SHALL responder sem as três chaves, com `frase`, `cenario` e `entrada` iguais aos de hoje
22. WHERE a cotação está informada, WHEN o administrador abre ou recalcula o Simulador THEN the system SHALL mostrar a linha do cenário, a frase da situação e "Na licença de …, o pago por uso empata em" com o real na frente e o dólar ao lado; sem cotação, os três textos ficam como hoje
23. WHERE a cotação está informada, the `GET /api/indicadores` SHALL trazer o `medido_brl_label` do indicador `custo_turno` com quatro casas
    - `SWITCH_USD_BRL=5.6696` → `"R$ 0,0533"`; o `medido_brl_label` do `custo_conjunto` continua com seis casas (`tests/test_indicadores.py:314`)

### S6: Quatro acertos pequenos de tela (P3)

Os baixos 7, 9, 10 e 12.1.

**Acceptance Criteria**

24. WHEN qualquer tela carrega THEN the system SHALL servir um ícone próprio da página, e o console do browser SHALL ficar sem o 404 de `/favicon.ico`
    - `web/index.html` aponta para um arquivo que existe em `web/public/`
25. WHEN uma pessoa tem imagem de avatar com transparência THEN the system SHALL mostrar a imagem sobre a cor de avatar da pessoa, em toda tela que mostra o avatar; o avatar desenhado não muda
26. WHEN o cartão "Custo por pessoa no mês" tem mais de 10 pessoas THEN the system SHALL mostrar 10 linhas e rolar as outras dentro do cartão, com a rolagem alcançável pelo teclado; com 10 ou menos, sem rolagem
27. The tela do cadastro SHALL se chamar "Usuários" no título da página e no rótulo da rota, igual à aba do menu e à ajuda; "Nova pessoa", "Editar pessoa" e o campo "Pessoas" do Simulador não mudam

### S7: Os documentos dizem o que o repositório tem (P2)

Achado 5 e os baixos 11.2 a 11.4 (AD-080).

**Acceptance Criteria**

28. The `docs/01-ontologia.md`, `docs/02-contrato-de-sucesso.md`, `docs/06-case.md`, `docs/glossario-e-decisoes.md`, `docs/Checklist de finalização · Chat corporativo com switch.md`, `CHANGELOG.md` e `README.md` SHALL citar a tag `v1.0` sem data e sem dá-la como criada
    - nenhum deles contém "tag de 12/12", "tag em 12/12" fora de linha de decisão datada, nem "Não depois de 12/12"
    - a linha de 02/12/2026 do glossário fica, marcada como substituída em 10/12, e entra a linha de 10/12/2026: a tag sem data, criada quando o autor avisar
29. The `CHANGELOG.md` SHALL abrir com o título `## v1.0`, sem data, dizer que a data entra no commit da tag, e listar o que esta rodada corrigiu
30. The seção "Regra de corte" de `docs/02-contrato-de-sucesso.md` SHALL trazer a fila dos nove itens de 10/12/2026, na ordem da linha 79 do PRD, antes da fila antiga, e dizer que o corte é no dia da tag
31. The tabela "Indicadores" do `README.md` SHALL ter os cinco indicadores do painel, com "Custo do conjunto pelo switch" e os valores de `docs/02-contrato-de-sucesso.md:35`, e o custo por turno medido como `R$ 0,0533 (US$ 0,0094)`
32. The `docs/01-ontologia.md` SHALL citar a troca de pessoa entre os registros sem turno, nas duas passagens que os enumeram
33. The `docs/04-painel-de-evals.md` SHALL descrever as correções de E27 e E28 no presente, sem "S6 da versão da banca"
34. The `docs/06-case.pdf` SHALL ser impresso de novo de `docs/06-case.md`, pelo caminho do item 80 do STATE, sem caminho local nos metadados e com o texto igual ao do `.md`
35. The linha de versão de cada documento alterado SHALL dizer "Versão de 13/12/2026"

## Design

Nenhuma tela nova. Os quatro pontos de tela mexem em telas que já passaram pelo Gate do `DESIGN.md`; o elemento focal de cada uma não muda.

- **Simulador** (critério 22): os três textos trocam de fonte, de `cenario`, `frase` e `licenca_label` para os campos `_real` quando eles vêm. Mesmo `Typography.Text`, mesmo lugar (`web/src/pages/Simulador.tsx:243,276` e a linha do cenário). Conferir em 390 px que a frase mais longa quebra sem estourar o `Flex wrap` do bloco da situação.
- **Avatar** (critério 25): `PessoaAvatar` passa `background` com a cor de `avatarFundo[avatar.cor]` no `style` do `Avatar` quando há imagem. Cor do tema, nenhum hex no componente.
- **Custo por pessoa** (critério 26): a lista de `Indicadores.tsx:155` ganha altura máxima de 10 linhas e `overflowY: auto`, com `tabIndex={0}` para rolar pelo teclado e foco visível. O padrão é o de `Ranking.tsx:17,137` (10 linhas, rolagem interna). A linha "mais cara" continua em destaque. Sem motion.
- **Favicon** (critério 24): um SVG próprio em `web/public/`, quadrado preto de canto arredondado com um sinal amarelo, cores dos tokens de `DESIGN.md`. Nenhuma marca de terceiros. É arquivo estático: a cor entra como valor do token, anotada no arquivo.
- **Usuários** (critério 27): só texto.
- Estados: carregando, vazio e erro das quatro telas não mudam. Motion: nenhum novo.
- No browser, porta de teste sobre banco temporário, claro e escuro, 1440 e 390 px: S1 (a troca, o rebaixamento por outra janela e a recarga), S3 (Início da gestora movida), S4 (a prévia com a frase nova e "Uso" de um mês futuro), S5 (Simulador com e sem cotação, Indicadores com cotação), S6 (as quatro), S2 no produto de exemplo (entrar como o pendente e conferir "Usuários").

## Out of scope

| Excluded | Why |
| --- | --- |
| Achado 8: imagem do avatar conferida só pelos bytes iniciais, EXIF não removido | O pedido não o lista entre os baixos. A entrega já sai com `Content-Type` da imagem e `nosniff` |
| Achados 12.2 a 12.5: esqueleto "Por pessoa" de "Uso", ícone genérico no Início do gestor, ordem do Ranking depois da mudança, "send Enviar" | O pedido não os lista. 12.4 e 12.5 seguem nos itens 101 (6) e 102 (3) do STATE |
| "Uso", "Registros" e "Ranking" do gestor que mudou de setor | Decisão do autor: só o cartão do Início (AD-081). Guardado pelo critério 13 |
| Tirar o e-mail de autor dos arquivos de `.specs/` | Decisão do autor: fica (AD-081) |
| `baseline_brl_label` e `meta_brl_label` do custo por turno (`R$ 0,13975`, `R$ 0,069872`) | Nenhuma tela os mostra: a tela usa os textos `baseline` e `meta`, que já dizem `R$ 0,1395` e `R$ 0,0697` |
| Bônus de quem é desativado | A desativação não é mudança de setor; a regra dela (critério 25 do cadastro) não está entre os achados |
| A assinatura do `docs/06-case.pdf`, a tag `v1.0` e a data no `CHANGELOG.md` | São do autor, cada uma com o próprio sim. Este plano deixa o PDF impresso e o CHANGELOG pronto para receber a data |
| Reconstruir a imagem do Compose (portas 8000 e 8001) | Pede um sim próprio do autor. Até lá as duas portas servem a versão de `823e9d3`, com os seis defeitos |
| `docs/analise-do-prd-2026-12-02.md` e a linha 10 do PRD, que citam a tag em 12/12 | A análise é registro datado, que o PRD diz não atualizar; o PRD só muda pela `tlc-prd` (item 96, ponto 4) |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| O que a sessão do atalho faz quando quem entrou deixa de ser administrador | Volta a ser de quem entrou, sem derrubar | Resposta do autor em 13/12/2026: "Volta a ser de quem entrou (Recomendado)". AD-078 | y |
| O bônus de meses passados e futuros na mudança de setor | Futuro e corrente apagados; passado fica e só conta no setor que o deu | Resposta do autor: "Futuro volta, passado fica (Recomendado)". AD-079 | y |
| O que corrigir para o gestor que mudou de setor | Só o cartão do Início | Resposta do autor: "Só o cartão do Início (Recomendado)". AD-081 | y |
| A data da tag nos documentos | Sem data; o CHANGELOG recebe a data no commit da tag | Resposta do autor: "Sem data (Recomendado)". AD-080 | y |
| O e-mail pessoal em `.specs/` | Fica como está | Resposta do autor: "Fica como está (Recomendado)". AD-081 | y |
| Baixos de tela que entram | Favicon, avatar transparente, rolagem do "Custo por pessoa", "Usuários" | Resposta do autor: os quatro, "recomendado" | y |
| Baixos de documento que entram | Custo por turno com 4 casas, omissões, Checklist de finalização | Resposta do autor: os três, "recomendado" | y |
| Quem entrou volta a ser administrador com a sessão do atalho ainda aberta | A sessão volta a ver a pessoa escolhida antes, com a faixa, porque a regra é lida a cada pedido e a linha da sessão não é reescrita | Um administrador pode ver essa pessoa; reescrever a sessão no rebaixamento seria um segundo mecanismo para um caso que não aparece na demonstração | n |
| A aba que já estava aberta na hora do rebaixamento | Mostra o nome de quem era visto até a próxima carga da sessão; nenhum dado dessa pessoa chega mais, e a recarga mostra a conta certa (critério 6) | O front guarda a sessão em memória; o que protege é a API | n |
| O registro na volta da sessão a quem entrou | Nenhuma linha nova em `person_swaps`: a troca de ida fica, a volta forçada não vira evento | Não houve gesto de troca; o registro guarda o que a pessoa fez (AD-073) | n |
| A marca de pendente no exemplo | Sai só dos dados gerados: `first_login_at` e eventos; a sessão não conta no exemplo | AD-069: o exemplo é só de leitura, e entrar não pode mudar o que "Usuários" mostra | n |
| A frase da prévia para o bônus futuro | "O bônus de N tokens de meses seguintes também volta para a reserva do Financeiro.", uma frase com a soma | Segue a forma da frase do mês corrente (`switch/mudanca.py:165`); passa pela `humanizer` no build | n |
| `docs/06-case.md:72`, "a dez dias da tag" | Passa a "a treze dias da banca": a interface foi refeita em 02/12 e a banca é em 15/12 | A frase media a distância até uma tag que não tem mais data | n |
| A linha de 12/12 do acompanhamento da meta (`docs/02:72`) | Vira "No dia da tag", sem data, com o mesmo conteúdo | AD-080 | n |
| Porta de teste do browser | 8050 (medido) e 8051 (exemplo), banco temporário fora do repositório, gateway falso | As portas 8000 e 8001 não são tocadas; 8040 e 8041 foram da validação externa | n |
| Quem constrói | O build, o passe de correção e a revisão são do Opus 5.5 (AD-004); o revisor é um subagente novo | Memória do projeto e AD-004 | n |

**Open questions:** none - all resolved or logged above.

## Testes

Cada conserto começa por um teste que reproduz o defeito, falhando, e termina com ele passando. Nenhum teste existente muda; se algum quebrar, o build para e pergunta.

| Fatia | Teste novo | Testes existentes que guardam a vizinhança, sem mudar |
| --- | --- | --- |
| S1 | `tests/test_troca.py` ou arquivo novo: critérios 1, 2 e 4 | `tests/test_mudanca_perfil.py:264,275`; `tests/test_troca.py:338-365` |
| S2 | `tests/test_exemplo.py`: critérios 7 e 8 | `tests/test_exemplo.py:305,325`; `tests/test_troca.py:287`; os de pendente em `tests/test_cargo.py` |
| S3 | `tests/test_inicio.py`: critérios 10 a 13 | `tests/test_inicio.py:263-320` |
| S4 | `tests/test_mudanca_setor.py` e `tests/test_bonus.py`: critérios 15 a 19 | `tests/test_mudanca_setor.py:102`; `tests/test_bonus.py` |
| S5 | `tests/test_simulador.py`, `tests/test_indicadores_real.py`: critérios 20, 21 e 23 | `tests/test_simulador.py:112,144,245`; `tests/test_simulador_empate.py:96-125,206-210`; `tests/test_indicadores.py:314` |
| S6 | Um teste que lê `web/index.html` e `web/public/` (critério 24) e o nome da tela em `web/src/routes.tsx` (critério 27); 25 e 26 só no browser, porque o front não tem script de teste | `tests/test_menu.py`, `tests/test_ajuda.py` |
| S7 | `tests/test_entregas.py`: critérios 28 a 31 | `tests/test_entregas.py:81,101,127`; `tests/test_readme.py`; `tests/test_relatorio_impacto.py` |

## Prazo e corte

A banca é em 15/12/2026 e a tag sai antes dela, com o sim do autor. As fatias vão em ordem, uma por commit com push no `main` (AD-040). Se o tempo apertar, sai primeiro a S6, depois o critério 34 (o PDF, que o autor pode imprimir), e o resto não sai: S1 a S5 e a S7 são o que a banca confere.

Depois da última fatia: um revisor novo (subagente do Opus 5.5) sobre a rodada inteira, um passe de correção e o item 105 do STATE.

## Differences from the source

None - o pedido não traz captura de tela a seguir: as capturas do relatório mostram os defeitos, não a tela esperada.

## Sources

- `request.md` desta pasta - binding - o pedido do autor, com as regras da rodada
- `C:\Users\Yang Oliveira\WorkSpace\_validacao-externa\relatorio.md` - non-binding - user: "O relatório foi escrito por outra LLM. Confira cada achado no código ou rodando antes de aceitá-lo." - a lista de achados, cada um conferido na tabela do começo
- `.prd/chat-corporativo-com-switch.md:11,79,82` - binding - a tag sem data e a fila de corte de 10/12
- `.specs/STATE.md` AD-058, AD-061, AD-062, AD-066, AD-069, AD-071, AD-075 e AD-078 a AD-081 - binding - as decisões que os consertos seguem

Componentes e props do front, com onde foram confirmados:

| Componente e prop | Onde é usado | Confirmado em |
| --- | --- | --- |
| `Avatar` `style` (`background`) | `PessoaAvatar` | `web/node_modules/antd/es/avatar/Avatar.d.ts:15`, antd 6.7.0 instalado |
| `Flex` `style`, `role`, `tabIndex` | lista de "Custo por pessoa" | já em uso em `web/src/pages/Indicadores.tsx:155`; `style` a conferir em `web/node_modules/antd/es/flex/interface.d.ts` na S6 |
| `Typography.Text` | os três textos do Simulador | já em uso em `web/src/pages/Simulador.tsx:242,276` |
| `Typography.Title` | título "Usuários" | já em uso em `web/src/pages/Pessoas.tsx:30` |
