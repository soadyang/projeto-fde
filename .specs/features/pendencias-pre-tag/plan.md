# Pendências antes da tag: o "igual" em real no Simulador e o bônus futuro no aviso do setor

**Approved**: 2026-12-13 - user: "aprovado, pode commitar e dar push"
**Settled mid-build:** none
**Review:** sent at c3c07e2
**Fix pass:** done - R1 corrigido (o título da S2 dizia "P1", é P4). O1 (a prévia de quem não tem limite diz "nada volta" e depois "o bônus ... também volta") e O2 (a Tag "No ponto de empate" ao lado da diferença de -R$ 0,93 nos totais) vêm de rodadas anteriores e são decisão de texto e de regra do autor: ficam, registrados no STATE. Nenhum código mudou

Pedido em `request.md` (o primeiro pedido, as respostas do autor e o pedido deste plano). Achados de origem: P1 e P4 de `.specs/features/validacao-externa/review.md`. O `main` está em `f147372`.

## Problem

Com a cotação informada, o Simulador decide "abaixo", "acima" ou "igual" pelos centavos de dólar e mostra os valores em real (AD-058). No ponto de empate, quem lê a tela vê "custa R$ 1,17 (US$ 0,21) por pessoa no mês, igual à licença de R$ 1,19 (US$ 0,21)": dois reais diferentes chamados de iguais, e a Tag "No ponto de empate" ao lado. Quem paga é o administrador que usa o Simulador para decidir licença contra uso, e a banca, que lê uma contradição no número em destaque. Evidência: revisão da `validacao-externa`, P1, rodada na porta 8052 com licença 0,21 e 1 pergunta por dia.

Na mudança de setor, a prévia diz "O bônus de 500 tokens de meses seguintes também volta para a reserva do Jurídico.", e o aviso de sucesso depois de salvar diz só "1.500 tokens voltaram para a reserva do Jurídico.". O administrador lê na confirmação menos do que a prévia prometeu e não sabe se o bônus futuro voltou. Evidência: revisão da `validacao-externa`, P4, rodada na porta 8052 com a Carla.

Quando isto sair: com a cotação, a Tag e a frase em real do Simulador concordam com os reais que mostram; e o aviso de sucesso da mudança de setor diz também quanto bônus de meses seguintes voltou, com o número que a prévia mostrou.

## Shape

Reusa a conta do Simulador (`switch/simulador.py`, `_situacao`, `_frase`, `_brl`) e a decisão da mudança (`switch/mudanca.py`, `decidir`, que já recebe `bonus_futuro` de `Store._decidir`); não há rota nova nem leitura nova do banco. As duas regras que mudam resultado moram na API, onde o `pytest` alcança: a comparação em real em `switch/simulador.py` e o número do bônus futuro devolvido em `Decisao` e no `PUT /api/pessoas/{email}`. O front só escolhe a frase a partir dos campos prontos, porque não tem script de teste.

**P1 (S1)**

1. `GET /api/simulador` com cotação -> `switch.api` (exists) - chama `simular(entrada, medicao, rate)`
2. `switch.simulador._resultado` (exists) - calcula em dólar `situacao` e `frase`, como hoje
3. `switch.simulador._brl` (exists) - com cotação, recalcula `situacao` comparando `uso_pessoa_brl` e `licenca_brl` nos centavos de real (os que o rótulo mostra) e monta `frase_real` com essa `situacao`; `frase` fica com a decisão em dólar
4. out: `resultado.situacao`, `resultado.frase`, `resultado.frase_real`; `web/src/pages/Simulador.tsx` (exists) mostra a Tag de `situacao` e `frase_real ?? frase`, sem mudar

```mermaid
sequenceDiagram
    participant T as Simulador.tsx
    participant A as switch.api
    participant R as switch.simulador._resultado
    participant B as switch.simulador._brl
    T->>A: 1. GET /api/simulador
    A->>R: 2. situacao e frase em dólar
    R->>B: 3. com cotação: situacao em real, frase_real
    B-->>T: 4. situacao, frase, frase_real
```

**P4 (S2)**

1. `PUT /api/pessoas/{email}` com `setor` -> `switch.api.editar_pessoa` (exists) - chama `Store.update_person`
2. `Store._decidir` (exists) - soma o bônus do mês e o dos meses seguintes do setor atual e chama `decidir(..., bonus_futuro=...)`
3. `switch.mudanca.decidir` (exists) - guarda em `Decisao` o bônus futuro que volta quando o setor muda (campo novo, door 1); `Store.update_person` (exists) apaga as linhas, como hoje
4. out: a resposta traz `bonus_futuro_devolvido` ao lado de `limite_devolvido` (door 1); `web/src/pages/Pessoas.tsx` `salva()` (exists) acrescenta a frase do bônus futuro ao aviso

```mermaid
sequenceDiagram
    participant P as salva()
    participant A as api.editar_pessoa
    participant S as Store
    participant M as switch.mudanca.decidir
    P->>A: 1. PUT /api/pessoas/{email}
    A->>S: 2. update_person, _decidir
    S->>M: 3. bonus_mes, bonus_futuro
    M-->>S: Decisao.devolve, Decisao.devolve_futuro
    A-->>P: 4. limite_devolvido, bonus_futuro_devolvido
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | `resultado.situacao` do Simulador era sempre a decisão em dólar; com a cotação passa a ser a decisão em real (AD-082). Quem ramifica nela: a Tag de `web/src/pages/Simulador.tsx:226`. Sem cotação nada muda. `resultado.frase` continua a decisão em dólar nos dois casos |
| domain | `limite_devolvido` não muda de sentido (limite mais bônus do mês corrente). Entra `bonus_futuro_devolvido` (bônus dos meses seguintes apagados na mudança) (AD-083) |
| stored data | Nada a migrar: as duas regras leem o que já existe e não gravam nada novo |
| readers | A Tag e a frase do Simulador (S1); o aviso de sucesso de "Salvar" em "Usuários" (S2). O modal de desativar não lê o campo novo |

```mermaid
erDiagram
    users ||--o{ user_month_bonuses : "recebe"
    sectors ||--o{ user_month_bonuses : "concede"
    sectors ||--o{ users : "tem"
```

New: nothing - read only (S1 não lê o banco; S2 lê `user_month_bonuses` como hoje e apaga as mesmas linhas de hoje). One-way constraints: nenhuma no banco; o contrato da resposta está na door 1.

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `PUT /api/pessoas/{email}` | igual a hoje | o mesmo corpo, mais `bonus_futuro_devolvido` (inteiro, tokens) sempre que `limite_devolvido` vem | `200`, `401` sem sessão, `403` fora do administrador, `404`, `422`, como hoje | só o administrador, como hoje |

`GET /api/simulador` não muda de assinatura: as chaves são as mesmas; muda o valor de `situacao` com a cotação (Changes underneath).

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Campo novo na resposta de `PUT /api/pessoas/{email}` | `"bonus_futuro_devolvido": 500`, inteiro de tokens, presente exatamente quando `limite_devolvido` está presente (mudou setor ou perfil); `0` quando nada de bônus futuro voltou. No front, `Salva = PessoaCadastro & { limite_devolvido?: number; bonus_futuro_devolvido?: number }` em `web/src/pages/Pessoas.tsx` e o tipo de `api.editarPessoa` em `web/src/api.ts`. Em `Decisao`, `devolve_futuro: int = 0` | (a) Somar o futuro em `limite_devolvido`: muda o sentido de um campo que o critério 18 da `validacao-externa` manteve e que a tela de desativar também lê. (b) A API devolver a frase pronta: as outras frases do aviso de "Salvar" são montadas no front a partir dos números, e a frase mudaria de lugar sem pedido. (c) O front somar a partir da prévia: o número ficaria onde nenhum teste alcança |
| 2. `situacao` do Simulador decidida em real com a cotação | `situacao` em `{"abaixo", "acima", "no ponto"}` compara `uso_pessoa_brl` e `licenca_brl` arredondados a duas casas (ROUND_HALF_UP); sem cotação, os centavos de dólar como hoje. Substitui, só com a cotação, a regra do critério 24 de `simulador-retorno` (vira AD no build) | (a) Converter o uso já arredondado em dólar para o real sair igual: o uso deixaria de ser o real medido e mudaria "R$ 11,73" (US$ 2,07 vira R$ 11,74). (b) Decidir também a `frase` em dólar pelo real: a `frase` em dólar diria "abaixo da licença de US$ 0,21" com dois US$ 0,21, a mesma contradição do outro lado |

- Nothing else in this change is hard to reverse

## Criteria

### S1: Com a cotação, a Tag e a frase em real do Simulador seguem os reais (P1)

O administrador, com a cotação informada, vê "abaixo", "igual" ou "acima" coerente com os dois valores em real da frase.

**Acceptance Criteria**

1. WHILE a cotação está informada, WHEN `GET /api/simulador` calcula o `resultado` THEN `resultado.situacao` SHALL ser "abaixo" se o uso por pessoa em real, nos centavos, é menor que a licença em real nos centavos, "acima" se é maior, e "no ponto" se é igual
   - com `SWITCH_USD_BRL=5.6696`: US$ 0,62 e 3 perguntas por dia → R$ 3,52 contra R$ 3,52 → "no ponto" (caso forte); US$ 0,21 e 1 pergunta → R$ 1,17 contra R$ 1,19 → "abaixo"; US$ 0,20 e 1 pergunta → R$ 1,17 contra R$ 1,13 → "acima"; cenário inicial (200, 20,00, 10) → "abaixo"
2. WHILE a cotação está informada, WHEN o `resultado` é calculado THEN `resultado.frase_real` SHALL usar o texto da `situacao` em real ("abaixo da", "acima da", "igual à")
   - US$ 0,62 e 3 → "Neste cenário o pago por uso custa R$ 3,52 (US$ 0,62) por pessoa no mês, igual à licença de R$ 3,52 (US$ 0,62)."; US$ 0,21 e 1 → "Neste cenário o pago por uso custa R$ 1,17 (US$ 0,21) por pessoa no mês, abaixo da licença de R$ 1,19 (US$ 0,21)."
3. WHILE a cotação está informada, the system SHALL manter `resultado.frase` com a decisão em dólar, idêntica à resposta sem cotação
   - US$ 0,21 e 1 → `frase` = "Neste cenário o pago por uso custa US$ 0,21 por pessoa no mês, igual à licença de US$ 0,21." com `situacao` "abaixo"
4. The system SHALL manter o cenário inicial com cotação exatamente como hoje: `frase_real` = "Neste cenário o pago por uso custa R$ 11,73 (US$ 2,07) por pessoa no mês, abaixo da licença de R$ 113,39 (US$ 20,00)." (o teste `test_with_the_rate_the_three_texts_come_in_real_first` não muda)
5. IF a cotação não está informada THEN `resultado.situacao` SHALL seguir os centavos de dólar como hoje, e `frase_real` não vem
   - US$ 0,21 e 1 sem cotação → "no ponto" (o teste `test_situacao_no_ponto` de `tests/test_simulador_empate.py` não muda)
6. The system SHALL trocar a afirmação de `test_at_the_break_even_the_real_sentence_says_equal` (`tests/test_simulador_real.py:52`) junto com a regra que ela prova: o caso US$ 0,21 e 1 passa a afirmar `situacao` "abaixo" e a `frase_real` do critério 2; o caso US$ 0,62 e 3 passa a ser o "no ponto" com cotação. É o único teste existente que muda, e muda porque a regra do critério 24 de `simulador-retorno` muda com a cotação (AD do critério 1); o nome do teste muda com ele
7. WHEN o administrador, com a cotação informada, digita licença 0,21 e 1 pergunta por dia no Simulador e calcula THEN a tela SHALL mostrar a Tag "Abaixo da licença" e a frase do critério 2; com 0,62 e 3, a Tag "No ponto de empate" e "igual à licença de R$ 3,52 (US$ 0,62)."; em 1440 e 390 px, claro e escuro

### S2: O aviso de sucesso da mudança de setor cita o bônus futuro que voltou (P4)

O administrador que muda alguém de setor lê no aviso de "Salvar" o mesmo bônus de meses seguintes que a prévia citou.

**Acceptance Criteria**

8. WHEN o administrador muda de setor uma pessoa com bônus em mês futuro dado pelo setor atual THEN `PUT /api/pessoas/{email}` SHALL devolver `bonus_futuro_devolvido` com a soma desses bônus, igual ao número da frase da prévia, e `limite_devolvido` como hoje
   - Carla com limite 1.000, bônus de 500 no mês corrente e 500 no mês seguinte → `limite_devolvido` 1.500 e `bonus_futuro_devolvido` 500; bônus de 300 e 200 em dois meses seguintes → 500; bônus só em mês passado → 0
9. WHEN a mudança troca só o perfil, sem trocar de setor THEN a resposta SHALL trazer `bonus_futuro_devolvido` 0, e os bônus continuam gravados (o teste `test_changing_only_the_role_keeps_every_bonus` não muda)
10. IF o pedido não muda setor nem perfil THEN a resposta SHALL vir sem `limite_devolvido` e sem `bonus_futuro_devolvido`, como hoje
11. IF a pessoa não tem limite definido e tem bônus futuro THEN a resposta SHALL trazer `limite_devolvido` 0 e `bonus_futuro_devolvido` com a soma
12. The system SHALL manter `limite_devolvido` e o corpo de `POST /api/pessoas/{email}/desativar` sem mudança (os testes existentes de `limite_devolvido` não mudam)
13. WHEN o administrador salva a mudança de setor de quem tinha bônus futuro em "Usuários" THEN o aviso de sucesso SHALL acrescentar "O bônus de 500 tokens de meses seguintes também voltou para a reserva do Jurídico.", com o número de `bonus_futuro_devolvido` e o setor de origem, depois da frase de hoje
   - Carla do Jurídico para o Financeiro → "Carla agora está no Financeiro, sem limite definido. 1.500 tokens voltaram para a reserva do Jurídico. O bônus de 500 tokens de meses seguintes também voltou para a reserva do Jurídico."; sem bônus futuro → o aviso de hoje, sem a frase nova
14. IF a pessoa não tinha limite e tinha bônus futuro THEN o aviso SHALL trocar "Não havia limite, então a reserva do {setor} não mudou." por "Não havia limite. O bônus de N tokens de meses seguintes voltou para a reserva do {setor}."
15. WHEN o administrador faz o gesto do critério 13 no browser, em 1440 e 390 px, claro e escuro THEN o aviso SHALL mostrar a frase nova e a prévia antes de salvar SHALL mostrar o mesmo número

## Design

- **Elemento focal:** nenhum novo. S1 muda o valor da Tag e da frase que já são o foco do bloco de resultado do Simulador (`web/src/pages/Simulador.tsx:272-277`). S2 muda o texto de um `message.success` que já existe (`web/src/pages/Pessoas.tsx:723`).
- **Padrões compostos:** nenhum padrão novo do showcase; as duas telas mantêm o que já foi aprovado pelo Gate.
- **Motion:** nenhum. O `message` do antd já anima e não se reanima.
- **Estados:** carregando, vazio e erro do Simulador e de "Usuários" não mudam. O aviso de sucesso com frase mais longa não pode cortar em 390 px: conferido no browser (critério 15).

## Out of scope

| Excluded | Why |
| --- | --- |
| O conserto da suíte sem `SWITCH_DB_PATH` | Já existe desde `5558f14`; conferido e registrado no item 107 do STATE |
| O bônus futuro na desativação (`POST /api/pessoas/{email}/desativar`) | O pedido fala da mudança de setor; o modal de desativar não lê o campo novo |
| A frase "do {setor}" sem o artigo certo para "Operações" no aviso de "Salvar" | Anterior a esta rodada, no padrão que o aviso já usa; a prévia usa `_do`. Relatar no fim, não mudar aqui |
| Reimprimir `docs/06-case.pdf` | O `docs/06-case.md` não cita a frase do Simulador nem o aviso do setor (item 107); volta a ser conferido depois do build |
| A tag `v1.0`, a assinatura do PDF e a reconstrução das imagens do Compose | Do autor, cada um com o seu sim (AD-061, AD-080) |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Com cotação, qual decisão segue cada texto | `situacao` e `frase_real` seguem o real; `frase` segue o dólar | Pedido do autor: "Decidir no plano: com cotação, a frase em dólar (frase) segue a decisão em dólar, e situacao e frase_real seguem a decisão em real." A tela mostra a Tag de `situacao` e `frase_real`, então o que se lê concorda; a `frase` em dólar continua coerente com os dois valores em dólar | y |
| Comparar em real com que precisão | Os centavos de real, os mesmos que o rótulo `R$` mostra (ROUND_HALF_UP) | Mesma regra do critério 24 de `simulador-retorno`, que compara nos centavos que a frase mostra; dá os casos que o autor citou (R$ 3,52 = R$ 3,52; R$ 1,17 < R$ 1,19) | y |
| Texto do aviso com bônus futuro | "O bônus de N tokens de meses seguintes também voltou para a reserva do {setor}." | A frase aprovada da prévia (critério 18 da `validacao-externa`) no passado, como o resto do aviso ("voltaram") | n |
| Sem limite e com bônus futuro | O aviso diz "Não havia limite. O bônus de N tokens de meses seguintes voltou para a reserva do {setor}." | "a reserva não mudou" seria falso. Raro: o bônus pede limite, mas o limite pode voltar a nulo depois (`Store.set_limit` aceita `None`). A prévia já trata as duas frases separadas | n |
| Nome do campo | `bonus_futuro_devolvido` | Segue `limite_devolvido` e o `bonus_futuro` que `decidir` já recebe | n |

**Open questions:** none - all resolved or logged above.

## Testes

- S1, em `tests/test_simulador_real.py`: o teste do critério 6 trocado (afirmação e nome); casos novos para 0,62 e 3 com cotação ("no ponto" e a `frase_real` exata), 0,20 e 1 ("acima"), e a `frase` em dólar igual à da resposta sem cotação no caso 0,21 e 1. Os testes de `tests/test_simulador_empate.py` rodam sem cotação e não mudam.
- S2, em `tests/test_bonus_mudanca_setor.py` ou arquivo novo: `bonus_futuro_devolvido` nos critérios 8 a 11, igual ao número da prévia no mesmo estado, e em `decidir` (unidade) o `devolve_futuro`. Cada teste novo falha antes do conserto.
- Suíte inteira com `python -m pytest`, `npm run typecheck` e `npm run build` em `web/`. O front não tem script de teste: critérios 7, 13, 14 e 15 conferidos no browser, em porta de teste com banco temporário, dado sintético e `SWITCH_USD_BRL` só na S1. As portas 8000/8001, o `data/switch.db` e o `.env` não são tocados.

## Differences from the source

None - o pedido não traz captura; as frases citadas vêm da prévia aprovada e da revisão.

## Sources

- `.specs/features/pendencias-pre-tag/request.md` - binding - as decisões P1 e P4 do autor e o pedido deste plano
- `.specs/features/validacao-externa/review.md`, P1 e P4 - binding - os defeitos rodados na porta 8052
- `.specs/features/validacao-externa/plan.md:181-182` - binding - o critério 18 (a frase da prévia; `limite_devolvido` não muda)
- `.specs/features/simulador-retorno/plan.md:151` - binding - o critério 24 que a door 2 substitui só com a cotação
- Componentes da tela, sem componente nem prop nova: `Tag` com `color`, `variant`, `icon` em `web/src/pages/Simulador.tsx:273`, já em uso e aprovado; `message.success({ content, duration })` em `web/src/pages/Pessoas.tsx:723`, já em uso. Nenhuma prop nova a confirmar no MCP `antd` ou nos tipos instalados
- Conta conferida em 13/12/2026 nesta sessão, chamando `simular` sobre `medicoes/20261130T081633329158.json` com cotação 5.6696, sem banco: 0,62/3 → R$ 3,52 (US$ 0,62) contra R$ 3,52; 0,21/1 → R$ 1,17 contra R$ 1,19; 0,20/1 → R$ 1,17 contra R$ 1,13; 200/20,00/10 → R$ 11,73
