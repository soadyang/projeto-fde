# Revisão: pendencias-pre-tag

Revisor: subagente novo (Opus 5.5), que não escreveu o código. Escopo: os commits depois de `43c38de` (`74e4837` S1, `c3c07e2` S2, `129df54` linha de revisão). Não havia nada sem commit. A régua é o `request.md` (frase por frase), o `plan.md` (15 critérios, portas 1 e 2) e as AD-082 e AD-083.

## Veredito

**Aprovado.** P1 e P4 estão construídos como o autor decidiu e o plano especificou. Conferi na API, nos testes, com mutação e no browser. Nenhum achado de código. Há um achado baixo de texto no `plan.md` (R1) e duas observações anteriores a esta rodada (O1, O2). Nenhuma delas reabre uma decisão do autor.

## O que foi rodado

- `python -m pytest` na raiz, com `SWITCH_DB_PATH` num arquivo temporário do scratchpad: **1085 passed** em 5min40s.
- Os testes novos rodados contra o código de `43c38de` (cópia por `git archive`, fora do repositório): **8 falham**. São os dois de `test_simulador_real.py` que distinguem a regra (0,21/1 e a `frase` em dólar) e os seis de `test_bonus_futuro_devolvido.py`. Os outros 10 passam também no código antigo. Bate com a frase do commit: "os testes novos falhavam antes do código".
- `cd web && npm run typecheck` (`tsc -b`): sem erro. O `web/dist` servido já traz a frase nova ("meses seguintes também voltou"). Não rodei `npm run build`.
- Mutação, numa cópia por `git archive` fora do repositório. Para cada regra, quebrei o código e rodei `test_simulador_real.py`, `test_simulador_empate.py`, `test_bonus_futuro_devolvido.py` e `test_bonus_mudanca_setor.py`. Base: 53 passed. Todas as 8 mutações foram pegas:

  | Mutação | Testes que falham |
  | --- | --- |
  | M1: `situacao` volta a ser a do dólar com a cotação | 2: `..._equal_dollars_but_lower_reais_says_below` e `..._dollar_sentence_keeps_the_dollar_decision` |
  | M2: licença em real comparada sem arredondar aos centavos | 1: `..._equal_reais_says_equal` |
  | M3: a `frase` em dólar passa a seguir a decisão em real | 1: `..._dollar_sentence_keeps_the_dollar_decision` |
  | M4: `devolve_futuro` sempre 0 | 4 |
  | M5: `devolve_futuro` sem checar a mudança de setor | 2, entre eles o de só o perfil (critério 9) |
  | M6: `devolve_futuro` soma também o bônus do mês | 2 |
  | M7: `bonus_futuro_devolvido` sempre na resposta | 1: `test_without_a_sector_or_role_change_neither_key_comes` (critério 10) |
  | M8: `limite_devolvido` soma o futuro | 3 |

- `git tag -l`: vazio. A `v1.0` não foi criada.
- `docs/06-case.md`, procurados "igual à", "no ponto", "voltaram", "meses seguintes", "11,73" e "empate": nada. O case não cita texto que mudou, então não há PDF a reimprimir (item 3 do pedido).
- `git diff 43c38de HEAD`, procurados os termos da origem: nada. O autor dos commits é o e-mail combinado, e as mensagens estão em pt-BR.
- `git status` ao fim: limpo. As capturas ficaram em `.playwright-mcp/`, que o git ignora.

### Banco, porta e dado

- Subi uma cópia minha na **8053** com `SWITCH_USD_BRL=5.6696`, senha sintética e banco novo no scratchpad (`...\scratchpad\srv\switch.db`), fora do repositório. As portas 8000 e 8001, o `data/switch.db` e o `.env` não foram tocados.
- Os estados que o seed não tem foram criados nesse banco descartável, pela API, com um script fora do repositório:
  - teto de 50.000 no Jurídico;
  - Carla com limite 1.000, bônus de 500 em 2026-12 (mês corrente) e 500 em 2027-01;
  - Diego sem limite, com 400 em 2027-01;
  - Diego com limite 800 e sem bônus futuro.
- Nenhuma resposta foi simulada no browser.

## Capturas

A pasta `captures/` não existe. O `plan.md` diz em "Differences from the source": "o pedido não traz captura". Por isso não houve captura para comparar. Usei as telas pelo critério 7 e pelo critério 15, nos tamanhos do plano.

## O pedido, frase por frase

| Frase do pedido | O que foi feito | Conferido |
| --- | --- | --- |
| P1: com a cotação, decidir o "igual" em real | `_brl` em `switch/simulador.py:299-304` recalcula `situacao` nos centavos de real. `frase_real` usa essa `situacao`, e `frase` fica com a do dólar | API, testes, mutação, browser |
| "Sem cotação, segue em dólar" | `_brl` sai antes, com `rate is None` (`simulador.py:282-283`) | `test_without_the_rate_the_dollar_cents_decide` e `test_simulador_empate.py` inalterado |
| "O 'R$ 11,73' não muda" | O cenário inicial dá a mesma `frase_real` | `test_with_the_rate_the_initial_scenario_stays_below`, e na tela antes de digitar |
| P4: o aviso de sucesso cita o bônus dos meses seguintes que voltou, como a prévia | `Decisao.devolve_futuro`, `bonus_futuro_devolvido` no PUT e a frase em `salva()` | API, testes, mutação, browser |
| "O `limite_devolvido` não muda" | Mesmo cálculo. Os testes antigos de `limite_devolvido` não mudaram | M8 pego por 3 testes, e `git diff` sem mudança em teste antigo |
| Conserto dos testes sem `SWITCH_DB_PATH` antes da tag | Já existia (`tests/conftest.py`, `tests/test_banco_da_suite.py`). O `request.md` registra a conferência | Os dois arquivos existem. Não reexecutei `env -u SWITCH_DB_PATH` para não tocar no `data/switch.db` |
| Reimprimir o PDF se o case citar texto mudado | Não cita | `grep` acima |
| Tag por último, só com o sim | Não criada | `git tag -l` vazio |
| Pedido do build: as duas portas viram AD na fatia | AD-082 em `74e4837` e AD-083 em `c3c07e2` | `git show --stat` |
| Pedido do build: só `test_at_the_break_even_...` muda entre os existentes | Renomeado para `test_with_the_rate_equal_dollars_but_lower_reais_says_below`, com nova afirmação | No diff de `tests/`, o resto é teste novo |
| Pedido do build: fix pass, conferência do case e item novo no STATE | Ainda não feitos: vêm depois desta revisão | Não é defeito. Fica pendente para a sessão do build |

## Critérios no browser (Playwright MCP, Chromium, porta 8053)

Usar a tela aqui foi digitar nos campos, sair do campo, escolher o setor no Select e clicar em "Salvar". O texto foi lido do DOM (`innerText`) e as capturas ficaram em `.playwright-mcp/`.

**Critério 7, Simulador com cotação 5,6696.** Em 1440 claro, 1440 escuro, 390 claro e 390 escuro, sempre:

- 0,21/1: Tag "Abaixo da licença" e "... custa R$ 1,17 (US$ 0,21) por pessoa no mês, abaixo da licença de R$ 1,19 (US$ 0,21)."
- 0,62/3: Tag "No ponto de empate" e "... custa R$ 3,52 (US$ 0,62) por pessoa no mês, igual à licença de R$ 3,52 (US$ 0,62)."
- Em 1440 claro também 0,20/1: "Acima da licença" e "... acima da licença de R$ 1,13 (US$ 0,20)."

Nada cortado em 390 (`sim-390-escuro-062-3.png`).

**Critérios 13, 14 e 15, "Usuários", mudança para o Financeiro:**

- Carla, em 1440 claro, 1440 escuro, 390 claro e 390 escuro:
  - prévia: "O bônus de 500 tokens de meses seguintes também volta para a reserva do Jurídico.";
  - aviso: "Carla Nunes agora está no Financeiro, sem limite definido. 1.500 tokens voltaram para a reserva do Jurídico. O bônus de 500 tokens de meses seguintes também voltou para a reserva do Jurídico."
  - Numa execução em 390 escuro, com o bônus semeado duas vezes, a prévia e o aviso disseram os mesmos 2.000 e 1.000.
- Diego sem limite, com 400 no mês seguinte, em 390 escuro: "Diego Paz agora está no Financeiro, sem limite definido. Não havia limite. O bônus de 400 tokens de meses seguintes voltou para a reserva do Jurídico." (critério 14)
- Diego com limite 800 e sem bônus futuro, em 390 escuro: "... 800 tokens voltaram para a reserva do Jurídico.", sem a frase nova (critério 13, segundo exemplo).
- Em 390 o aviso quebra em 4 linhas dentro de 342 px, sem corte (`pt-aviso-390-claro-carla.png`, `scrollWidth == clientWidth`). Em 1440 escuro cabe numa linha (`pt-aviso-1440-escuro-carla-b.png`).
- Limite do que vi: nas execuções em 1440 claro e na primeira de 1440 escuro, a captura saiu antes de o `message` entrar na tela. O texto desses casos foi lido do DOM, não da imagem.

## Achados

### R1 (baixo, texto do plano): o título da S2 diz "(P1)"

`plan.md`, "### S2: O aviso de sucesso da mudança de setor cita o bônus futuro que voltou (P1)". A S2 é o achado P4 da `validacao-externa`, como dizem o "Problem" e a AD-083. É só o rótulo e não muda nenhum critério.

## Observações anteriores a esta rodada (não são defeito desta feature)

- **O1, a prévia de quem não tem limite e tem bônus futuro.** Diz "Diego Paz não tinha limite definido no Jurídico: nada volta para a reserva." e, logo abaixo, "O bônus de 400 tokens de meses seguintes também volta para a reserva do Jurídico." As duas frases se contradizem ("nada volta" e "também volta"). Vêm de `_frases` em `switch/mudanca.py`, da rodada `validacao-externa`. O aviso novo (critério 14) evita a contradição, mas a prévia acima dele continua com ela. Se mudar, a decisão de texto é do autor.
- **O2, totais no ponto de empate.** Com 0,62/3 e a cotação, a Tag diz "No ponto de empate", mas os totais do mês dizem pago por uso R$ 703,96 e licenças R$ 703,03, "Diferença no cenário -R$ 0,93". Sem a cotação, o mesmo acontece em dólar (US$ 124,16 contra US$ 124,00). A Tag compara o valor por pessoa nos centavos, que é a regra do critério 24 de `simulador-retorno` e da AD-082, e os totais não são arredondados por pessoa. É anterior a esta rodada e fica fora do pedido. Registro porque a banca pode ler as duas coisas na mesma tela.
