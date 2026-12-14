# Correção da revisão de 13/12: problemas 4, 2, 5, 7 e 9

**Approved**: 2026-12-14 - user: "plano aprovado, vamos construir com o fable em nova sessao e executar em outra nova janela com opus?"
**Settled mid-build:** none
**Review:** sent at 0d37e99
**Fix pass:** done - (M1) a origem do E30 e a linha dele no registro de falhas dizem que o caso alcança só a regra de rota e que o caminho do cache de 29/11 é coberto por `tests/test_api.py::test_a_short_pdf_without_a_keyword_stays_strong_after_the_upload`, com teste que exige as duas menções; (P1) item 125 no `STATE.md` com commits, suíte e uso no navegador, e esta linha; (P2) o teste exige o detalhe de casos de número (10 de 10, de `run_casos`) no README, no contrato e no painel, e a frase inteira dos picos no README, com a ocupação de 41% derivada do JSON. Não mudou: (P3) o `.mcp.json` com o servidor `stitch` e o arquivo da revisão de 13/12 ficam sem commit, porque não são desta rodada e pedem decisão do autor.

## Problem

A revisão de 14/12/2026 (`.specs/evaluations/revisao-sessao-20261213.md`) achou, na branch `vitrine-camadas` (`080db48`), cinco defeitos que a banca de 15/12 pode atacar:

- Problema 4: o relatório e a AD-095 dizem que a rota de número paga o servidor "a partir de 837 pessoas". A conta dá 837,85, então são 838. O teste exige o número errado, porque `int(-(-x // y))` com `Decimal` trunca em vez de arredondar para cima. E o texto não diz o que o número significa para 200 pessoas.
- Problema 2: o painel de evals tem 7 casos de falha observada, contra os "pelo menos 20" do checklist. `docs/04-painel-de-evals.md:101-104` põe E11, E16, E21 e E22 no "Registro de falhas observadas", e a `origem` deles diz o contrário. Quatro falhas de rota registradas em 29/11 (`.specs/features/nucleo-switch/review.md`, problemas 1, 2 e 4) nunca viraram caso.
- Problema 5: o ROI de 12,7% com a T4 tem quatro pontos fracos que o texto não diz: sob demanda em São Paulo o ROI fica negativo, a capacidade da T4 não foi medida, a adoção mínima com a T4 é 105 pessoas (não 73) e o servidor de referência é de nuvem, enquanto o README promete "sem sair da empresa". O teto e a escala estão colados no mesmo item sem dizer que respondem a perguntas diferentes.
- Problema 7: a medição de capacidade de 13/12 é apresentada como "Fato, medido" sem script nem saída no repositório, e as medianas não se reproduziram em 14/12. A linha 181 da pesquisa diz que o Ollama atendeu em paralelo; a medição refeita mostra fila. O README diz "uma resposta leva uns 15 s", e a mediana refeita é 19,7 s.
- Problema 9: o teste do custo da máquina deixa passar cinco trocas de texto (a palavra hipótese no §6, a descrição do servidor, "ligado o mês inteiro", o cenário do teto, a data da pesquisa), e nenhum teste liga os números do case aos do relatório.

Quem paga: o autor na banca, diante de um número errado (837), de uma contagem fraca apresentada como se fosse maior (evals) e de um "fato medido" sem artefato.

Quando isto ficar pronto, cada número da máquina e dos evals que a banca ler na branch sai de uma conta ou de um arquivo que o teste refaz. A contagem de falhas observadas é dita como é: 11 de 33. A medição de capacidade fica guardada em `medicoes/`. Nada disto entra na tag `v1.0` nem no `main`: mover a tag e avançar o `main` são decisões à parte, com o sim do autor.

## Shape

Reaproveita o `conferir` de `tests/test_relatorio_impacto.py`, o `run_casos` de `switch/indicators.py` e o script de medição da revisão. Não cria módulo novo no `switch`. As regras que mudam resultado são contas e conferências de texto, e moram nos testes em `tests/` que o `python -m pytest` roda: `tests/test_relatorio_impacto.py` (relatório e case contra a conta), `tests/test_casos.py` (casos e painel), `tests/test_indicadores.py` (placar na API) e o novo `tests/test_capacidade.py` (pesquisa e README contra a medição guardada).

1. `evals/casos.jsonl` (exists) ganha E30 a E33 -> `switch.indicators.run_casos` (exists) passa cada turno por `decide` -> `GET /api/indicadores` (exists) devolve o placar 29 de 33 -> a tela "Indicadores" (exists) mostra o cartão.
2. `medicoes/capacidade-20261214.json` (door 1) e `medicoes/capacidade.py` (door 1) -> `tests/test_capacidade.py` (new) refaz o resumo a partir das linhas e confere a tabela de `docs/pesquisa-custo-maquina.md` (exists) e a faixa do `README.md` (exists).
3. `docs/05-relatorio-de-impacto.md` (exists) e `docs/06-case.md` (exists) -> `conferir` (exists) refaz ROI, escala, adoção mínima com a T4 e as frases novas, e confere o case contra o relatório.

```mermaid
flowchart LR
    C["evals/casos.jsonl (exists)"] -->|1| R["switch.indicators.run_casos (exists)"] -->|1| A["GET /api/indicadores (exists)"] -->|1| T["tela Indicadores (exists)"]
    M["medicoes/capacidade-20261214.json (door 1)"] -->|2| TC["tests/test_capacidade.py (new)"] -->|2| P["docs/pesquisa-custo-maquina.md (exists) + README.md (exists)"]
    D["docs/05-relatorio-de-impacto.md (exists) + docs/06-case.md (exists)"] -->|3| CF["conferir (exists)"]
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | "falha observada" passa a excluir caso escrito pelo autor que falha desde que foi escrito (E11, E16, E21, E22); só a `origem` decide (AD-096) |
| stored data | nada: o banco não muda. `evals/casos.jsonl` ganha quatro linhas |
| readers | a tela "Indicadores" e `GET /api/indicadores` passam a mostrar 29 de 33 (87,9%), "meta não atingida"; README, `docs/02`, `docs/04` e o checklist em `docs/` repetem o placar |

Data: none - nenhum dado gravado no banco muda.

## Surface

None - nothing consumed outside. `GET /api/indicadores` mantém a forma; muda só o valor do cartão.

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| medição de capacidade guardada | `medicoes/capacidade.py` e `medicoes/capacidade-20261214.json`, só números (tokens, segundos), sem texto de resposta | rodar de novo agora: o resultado mudaria de novo (as respostas variam de tamanho) e o JSON de 14/12 já é o que a revisão citou |

- Nothing else in this change is hard to reverse

## Criteria

### S1: o 838 e o que ele significa para 200 pessoas - problema 4 (P1)

O relatório diz o número certo e a conclusão para esta empresa, e o teste refaz os dois.

**Acceptance Criteria**

1. The `_escala` of `tests/test_relatorio_impacto.py` SHALL round up (`math.ceil`), and `conferir` SHALL fail when the report says "a partir de 837 pessoas"
   - US$ 385,17 ÷ US$ 0,459712 = 837,85 → 838; 837 pessoas economizam US$ 384,78 (menos que o servidor) → 837 é erro
2. The report §6 SHALL say "a partir de 838 pessoas", and AD-095 in `.specs/STATE.md` SHALL say 838
3. The report §6 SHALL say, for the 200 people, what the number route saves and what it costs more than it saves, each `R$ (US$)` computed by `conferir`
   - economia com 200: R$ 521,28 (US$ 91,94); diferença: R$ 1.662,48 (US$ 293,23); um valor digitado errado → `conferir` falha

### S2: os casos de falha observada contados como são - problema 2 (P1)

O painel diz 11 de 33 de frente, sem caso inventado e sem a contradição do registro.

**Acceptance Criteria**

4. The cases file `evals/casos.jsonl` SHALL have E30 to E33, each with an `origem` citing `.specs/features/nucleo-switch/review.md` and 29/11/2026:
   - E30: "Qual o prazo?" com o anexo "Prestacao de servicos entre as partes por doze meses." → forte (problema 1 da revisão, o PDF curto que caiu na simples)
   - E31: "Como compareço à reunião?" → simples (problema 2)
   - E32: "Como compareco a reuniao?" → simples (problema 2, sem acento)
   - E33: T1 "O cadastro antigo tem o CPF 987.654.321-00." → numero; T2 "Reescreva o documento em linguagem simples." → numero (problema 4, a q20 depois da q19)
5. WHEN the cases run THEN `run_casos` SHALL give 29 of 33 on the expected route, the misses being exactly E11, E16, E21 and E22, and E30 to E33 SHALL pass
6. IF a case in the "Registro de falhas observadas" table of `docs/04-painel-de-evals.md` has an `origem` with "Proposto pelo autor" THEN the test SHALL fail - E11, E16, E21 and E22 leave that table for a separate line that says they are boundary cases written by the author that fail since written (AD-096)
7. The panel `docs/04-painel-de-evals.md` SHALL state the count "11 de 33" casos de falha observada and that the checklist asks for 20, and the test SHALL derive 11 and 33 from the `origem` field
8. The route `GET /api/indicadores` SHALL show the card `medido` "29 de 33 (87,9%)", `detalhe` "10 de 10 casos de número na rota de número" (E33 is a number case), `estado` "meta não atingida" and 33 cases; the README, `docs/02-contrato-de-sucesso.md`, `docs/04-painel-de-evals.md` and `docs/Checklist de finalização · Chat corporativo com switch.md` SHALL show the same placar
9. WHEN the administrator opens "Indicadores" THEN the screen SHALL show the eval card with 29 de 33, in light and dark, at 1440 and 390 px

### S3: o que o 12,7% supõe, dito no relatório e no case - problema 5 (P1)

**Acceptance Criteria**

10. The report §1 SHALL say, next to 12,7%, that it holds "se uma T4 bastar, o que não foi medido"
11. The report §5 SHALL give the minimum adoption with the T4, computed by `conferir`: 105 pessoas (52,5%)
12. The report §6 SHALL say that with the T4 on demand in São Paulo the ROI is already negative, with the ROI and payback computed by `conferir` from the pesquisa row: −4,0%, 15º mês
13. The report §6 SHALL say that the ceiling and the scale answer different questions (the troca inteira vs. só os tokens da rota de número)
14. The report §6 SHALL say that the cloud price is only the cost reference of a server GPU, and that an own machine was not priced
15. The report §7 SHALL give the costlier turn with the T4, computed by `conferir`: ROI de 4,9% e payback no 11º mês
16. The case §6 SHALL give the 105 people (52,5%) with the T4 and the case §7 SHALL say "se uma T4 bastar"
17. The report SHALL keep at most 70 lines and the eight blocks

### S4: a medição de capacidade guardada e a fila dita como fila - problema 7 (P1)

**Acceptance Criteria**

18. The repository SHALL hold `medicoes/capacidade-20261214.json` and `medicoes/capacidade.py`, copied from the review's scratchpad, with numbers only
19. The capacity table in `docs/pesquisa-custo-maquina.md` SHALL show the 14/12/2026 measurement, and `tests/test_capacidade.py` SHALL recompute each value (respostas, tokens, média de tokens, mediana, mínimo, máximo, lote, vazão) from the JSON lines
   - um por vez: 12 respostas, média de 368 tokens, mediana de 19,7 s, de 5,8 s a 77,6 s, 14,9 tokens/s; 5 juntos: 991 tokens, mediana de 46,5 s, lote em 66,7 s, 14,9 tokens/s; 10 juntos: 3.273 tokens, mediana de 83,9 s, lote em 215,3 s, 15,2 tokens/s
20. The pesquisa SHALL say that the simultaneous requests were answered one at a time (fila), and SHALL NOT say "em paralelo"; the test SHALL check the sum of generation times against the batch time from the JSON (5 juntos: 65,8 s de geração, lote de 66,7 s)
21. The pesquisa SHALL say that the 13/12/2026 run has no saved output and its numbers are not used
22. The occupancy estimate SHALL use the stored mean (368 ÷ 14,9 = 24,7 s por resposta; 60 por hora → 41%), recomputed by the test
23. The README SHALL replace "uma resposta leva uns 15 s" by the range "de 5 s a mais de 1 minuto, 20 s na mediana", SHALL cite `medicoes/capacidade-20261214.json` and 14/12/2026, and SHALL say the server conclusion comes from the peaks; the test SHALL derive the range from the JSON

### S5: o teste do custo da máquina pega o texto, não só o número - problema 9 (P2)

**Acceptance Criteria**

24. IF "hipótese" leaves the machine item of report §6 THEN `conferir` SHALL fail
25. IF the server description in §1 ("T4 reservada por 1 ano no Brasil") does not match the pesquisa row whose 24x7 value is the server value (GPU, reserva de 1 ano, Brazil South ou São Paulo) THEN `conferir` SHALL fail
    - "L4 sob demanda nos EUA" com US$ 385,17 → falha
26. IF "ligado o mês inteiro" leaves §6 while the range uses the 24x7 column THEN `conferir` SHALL fail
27. IF the ceiling names a scenario other than the one it is computed for ("no cenário de 60%") THEN `conferir` SHALL fail
28. IF the pesquisa date cited in §6 differs from the "Consulta feita em" date of `docs/pesquisa-custo-maquina.md` THEN `conferir` SHALL fail
29. IF the case (`docs/06-case.md` §6 and §7) gives a machine number (R$ e US$ do servidor, 12,7%, 9º mês, 105 pessoas) different from the report THEN the test SHALL fail
30. The test SHALL have each of the five mutations of the review that passed on 14/12 as a parametrized case that fails `conferir`

## Out of scope

| Excluded | Why |
| --- | --- |
| mover a tag `v1.0`, avançar o `main`, push | o pedido proíbe sem o sim do autor (problema 1 da revisão é decisão dele) |
| gerar de novo `docs/06-case.pdf` (problema 6) | não está entre os problemas pedidos; o PDF fica diferente do `.md` na branch até o autor gerar de novo |
| caso para a observação de 07/12 (CNPJ curto sem pontuação) | a pergunta literal não foi registrada; o autor escolheu só as quatro de rota |
| eval de resposta (as inversões da AD-013, q01 e q02) | o painel mede rota; avaliar resposta é o item candidato C-002 |
| frase nova no README sobre o servidor de nuvem | o autor escolheu "Relatório e case" |
| CHANGELOG | ele descreve a `v1.0`; esta rodada não está na tag |
| problemas 3, 6, 8 e 10 da revisão | não pedidos |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| leitura de E11, E16, E21, E22 | vale a `origem`: casos de fronteira escritos pelo autor, fora do registro de falhas observadas | autor: "Vale a origem (Recomendado)" | y |
| casos novos | só as quatro falhas de rota de 29/11, E30 a E33 | autor: "Só as quatro de rota (Recomendado)" | y |
| onde entram as frases dos problemas 4 e 5 | relatório (§1, §5, §6, §7) e case (§6, §7); README sem mudança nesse ponto | autor: "Relatório e case (Recomendado)" | y |
| tabela de capacidade | só a medição de 14/12, guardada; a de 13/12 marcada como sem saída guardada | autor: "Só a de 14/12 (Recomendado)" | y |
| copiar ou rodar de novo | copiar o JSON e o script do scratchpad da revisão | o pedido deixa escolher; rodar de novo mudaria os números que a revisão já citou | n |
| E33 muda o detalhe do cartão | "10 de 10 casos de número na rota de número" | E33 tem dois turnos esperando número; o detalhe sai de `run_casos` | n |

**Open questions:** none - all resolved or logged above.

## Differences from the source

None - the product matches the source

## Sources

- `.specs/evaluations/revisao-sessao-20261213.md` - binding - os problemas 2, 4, 5, 7 e 9 e as contas
- `.specs/features/nucleo-switch/review.md` - binding - as falhas de rota de 29/11 que viram E30 a E33
- `C:\Users\Yang Oliveira\AppData\Local\Temp\claude\s\312893527588\scratchpad\capacidade-20261214.json` - binding - a medição de 14/12
