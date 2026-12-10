# Achados da revisão da versão da banca

**Approved**: 2026-12-10 - user: "aprovo o plano, realizar em nova sessao, forneça o prompty"
**Settled mid-build:** 2026-12-10 - user, sobre os três testes da V1 que prendem o `percent_label` (`tests/test_bonus.py:94`, `tests/test_limits.py:586-587`): "Mudar junto (Recommended)", eles mudam com o critério 5. Sobre o critério 27 do plano da versão da banca, que a procura do critério 6 acha: a opção "(Recommended)", trocar só o trecho que cita a origem; as categorias e a regra ficam. Depois do passe: "sim, pode reconstruir a imagem do Compose".
**Review:** sent at b6b870b
**Fix pass:** done - a linha Settled mid-build deste plano e as citações do achado 1 no `review.md` deixaram de citar a origem (achado 1 da revisão). Não mudaram: o texto do critério 6 (linhas 108 e 109), que é critério aprovado e fica para o autor; a mensagem do commit `b6b870b`, porque o histórico do git está fora do escopo; e o real calculado a partir do dólar arredondado (achado 2), que é o que o exemplo do critério 1 pede.

## Problem

A revisão da versão da banca (`.specs/features/versao-banca/review.md`) deixou quatro achados sem correção, listados no ponto (4) do "Aberto" do item 81 do STATE. O autor respondeu um por um (`request.md`). Três pedem mudança:

- Em "Indicadores", os cartões de custo escrevem a baseline e a meta só em dólar ("US$ 0,492972, o conjunto todo no modelo forte"), enquanto o valor medido, logo acima, sai em real com o dólar na nota. Quem lê o cartão compara duas moedas.
- O texto do limite sai sem ponto de milhar ("5405 / 6200 tokens (87%)") na barra do chat, no Início e na coluna de limite de "Uso", e o resto do app escreve "5.405".
- Três arquivos de `.specs/` ainda citam a origem do material de referência (o nome do material e o caminho da pasta da análise): o `request.md` e o `plan.md` da versão da banca e os itens 76 e 77 do STATE.

Depois desta rodada, quem abre "Indicadores" com a cotação configurada lê a baseline e a meta em real, com o dólar entre parênteses. Os números de tokens do limite saem com ponto de milhar em todas as telas novas. E `.specs/` não cita mais a origem.

O quarto achado, a cotação com duas casas na tela, fica como está, por decisão do autor.

## Shape

Esta rodada reusa o que já existe: `format_brl` e a cotação de `with_brl` em `switch/usage.py`, e o `_mil` que o `tokens_label` já usa. As duas regras de texto moram no `switch`, onde o pytest chega. O front não muda: ele já mostra `card.baseline`, `card.meta`, `conta.texto`, `pessoa.texto` e `percent_label` como vêm.

1. `GET /api/indicadores` -> `switch/api.py` (exists): lê a cotação por `_rate()` e a passa a `build_indicators`.
2. `switch/indicators.py` (exists): com a cotação, a baseline e a meta dos três cartões de custo saem como "R$ x (US$ y), resto da frase". Sem cotação, a frase é a de hoje.
3. `switch/conversa.py` (exists), `switch/inicio.py` (exists) e `switch/usage.py` (exists): o gasto e o limite passam por `_mil` antes de entrar no texto.
4. Saída: os mesmos campos de hoje, com o texto novo. As telas (exist) mostram esses campos sem mudança no código.

```mermaid
sequenceDiagram
    participant T as Tela
    participant A as switch/api.py
    participant I as switch/indicators.py
    participant U as switch/usage.py
    participant C as switch/conversa.py
    participant N as switch/inicio.py
    T->>A: GET /api/indicadores
    A->>I: build(..., rate)
    I->>U: format_usd, format_brl
    I-->>A: baseline e meta em "R$ x (US$ y)"
    A-->>T: o mesmo JSON, texto novo
    T->>A: GET /api/conta, /api/inicio, /api/uso
    A->>C: texto da conta
    A->>N: texto de cada pessoa
    C->>U: _mil
    N->>U: _mil
    A-->>T: gasto e limite com ponto de milhar
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | nada |
| stored data | nada a migrar; nada é lido nem escrito no `data/switch.db` |
| readers | `Indicadores` (baseline e meta), `BarraUso` e `Inicio` (`conta.texto`), `Inicio` (`pessoa.texto`), `Uso` (`percent_label`) e o HTML da V1, que também lê `percent_label` |

Data: none - nada é lido nem escrito no banco; só o texto de campos que já existem muda.

New: nothing - read only.

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `GET /api/indicadores` | igual | `indicadores[].baseline` e `.meta` dos cartões `custo_conjunto`, `custo_turno` e `custo_pessoa` em "R$ x (US$ y), ..." quando há cotação | 200, 403 | só o administrador, como hoje |
| `GET /api/conta` e a linha `resposta` do envio | igual | `texto` com ponto de milhar | 200, 401 | quem está na sessão, como hoje |
| `GET /api/inicio` | igual | `conta.texto` e `pessoas[].texto` com ponto de milhar | 200, 401 | quem está na sessão, como hoje |
| `GET /api/uso` | igual | `percent_label` com ponto de milhar | 200, 401, 422 | quem está na sessão, como hoje |

## Landing

- Nothing else in this change is hard to reverse. Nenhum campo novo, nenhum campo some, nada se grava.

## Design

O front não muda. O elemento focal de cada tela continua o mesmo. Na baseline e na meta de "Indicadores", o real vem primeiro, como já acontece no valor medido. Não há motion nem estado novo. A tela é usada no browser em 1440 e 390 px, no claro e no escuro, para conferir que o texto mais longo da baseline não quebra o cartão.

## Criteria

### S1: a baseline e a meta de "Indicadores" em real (P1)

O administrador lê a baseline e a meta dos cartões de custo na mesma moeda do valor medido.

**Acceptance Criteria**

1. WHEN o administrador abre "Indicadores" com a cotação configurada THEN the system SHALL escrever a baseline e a meta dos cartões de custo como "R$ x (US$ y)", seguidas da frase de hoje, com o real calculado pelo valor em dólar e a cotação, e com o mesmo número de casas do dólar
   - cotação 5,50, custo do conjunto → baseline "R$ 2,711346 (US$ 0,492972), o conjunto todo no modelo forte", meta "até R$ 1,355673 (US$ 0,246486), a metade do baseline"
   - cotação 5,50, custo por turno → baseline "R$ 0,1353 (US$ 0,0246), a média do conjunto no modelo forte", meta "até R$ 0,0677 (US$ 0,0123), a metade"
   - cotação 5,50, custo por pessoa → baseline "R$ 110 a 165 (US$ 20 a 30), licença a preço de tabela", meta "até R$ 55 (US$ 10)"
2. IF não há cotação configurada THEN the system SHALL escrever a baseline e a meta só em dólar, como hoje
   - sem `SWITCH_USD_BRL` → "US$ 0,492972, o conjunto todo no modelo forte"; "até US$ 10"
3. WHEN o cartão não é de custo (pessoas ativas, rotas certas, proteção) THEN the system SHALL manter a baseline e a meta de hoje, com ou sem cotação

### S2: o ponto de milhar no texto do limite (P1)

Os números de tokens do limite saem com ponto de milhar em todas as telas novas.

**Acceptance Criteria**

4. WHEN o gasto ou o limite tem quatro dígitos ou mais THEN the system SHALL escrever o texto da conta (`GET /api/conta`, a linha `resposta` do envio e `GET /api/inicio`) e o texto de cada pessoa no Início com ponto de milhar
   - gasto 5405, limite 6200 → "5.405 / 6.200 tokens (87%)"; gasto 900, limite 1000 → "900 / 1.000 tokens (90%)"
5. WHEN o gestor ou o administrador abre "Uso" THEN the system SHALL escrever o `percent_label` de cada pessoa com ponto de milhar
   - gasto 5405, limite 6200 → "5.405 / 6.200 (87%)", seguido do estado quando houver

### S3: `.specs/` sem a origem (P2)

6. WHEN se procura a origem do material de referência no `request.md` e no `plan.md` da versão da banca e no `.specs/STATE.md` THEN the system SHALL não encontrar as aulas, a pasta das transcrições nem o nome da origem; cada trecho vira um termo neutro ("o material de referência", "a pasta da análise, fora do repositório"), sem mudar decisão, critério, data ou número
   - a procura dos termos da origem (a lista do `CLAUDE.local.md`), mais "aula" e "transcri", nesses três arquivos → nada

## Out of scope

| Excluded | Why |
| --- | --- |
| A cotação com quatro casas na tela | O autor decidiu deixar como está |
| "FDE" no contrato, no case e no PRD | O autor decidiu manter: é o nome do papel e não cita terceiro |
| O rodapé da API compatível com OpenAI (`switch/limits.py`, `usage_counter`) | Não é tela do front novo |
| O texto do HTML da V1 que monta o contador por conta própria (`switch/page.py`) | A V1 sai quando as telas novas a cobrirem; ela só recebe o `percent_label` novo, sem mudança no código dela |
| O critério 27 do plano da versão da banca | Ele nomeia categorias ("curso, professor, aluno"), não a origem, e mudar o texto mudaria um critério |
| O histórico do git | Os commits antigos continuam com o texto antigo |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Casas do real | As mesmas do dólar ao lado: seis no conjunto, quatro no turno, inteiro no custo por pessoa quando dá inteiro | É o que `format_brl` e `with_brl` já fazem no resto do app | y |
| Testes que mudam | Os de `test_indicadores.py` não mudam (rodam sem cotação). Mudam os de `test_conta.py` e `test_inicio.py` que prendem o texto do limite com quatro dígitos, junto com o critério 4 | Teste muda só junto com o critério que prova | y |
| O pedido verbatim da versão da banca | Os trechos com a origem no `request.md` dela viram termo neutro, mesmo sendo texto do autor | É a decisão 4 do autor | y |

**Open questions:** none - all resolved or logged above.

## Differences from the source

None - no binding source.

## Sources

- `.specs/STATE.md`, item 81, ponto (4) do "Aberto" - binding - os quatro achados
- `.specs/features/versao-banca/review.md` - binding - os achados 6, 7, 9 e 11b
- `request.md` desta rodada - binding - as respostas do autor
- Nenhum componente nem prop do antd novo; o front não muda
