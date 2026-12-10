# Revisão: achados da banca

Revisor: subagente novo (Opus 5.5), que não escreveu o código. Escopo: commits `2ff1a8e`, `d11076f` e `b6b870b` depois de `f9f3c86`, mais a mudança sem commit em `plan.md` (só a linha `**Review:** sent at b6b870b`).

## Veredito

Aprovado, com dois achados baixos e nenhum que mude resultado. Os critérios 1 a 6 estão cumpridos. Cada regra tem um teste que falha quando a regra está errada, conferido por mutação. As telas mostram o texto novo.

## O que foi rodado

- `python -m pytest` na raiz: 763 passed (2min58s).
- Mutações numa cópia de `switch/`, `tests/` e `data/conjunto_medicao.json` no scratchpad. O repositório não foi tocado. Cada mutação foi desfeita antes da próxima:
  - M1, dólar antes do real em `_em_real` → `test_indicadores_real.py`: 4 falham.
  - M2, `pessoa.texto` do Início sem `_mil` no limite → `test_inicio.py`: 3 falham.
  - M3, `percent_label` sem `_mil` → `test_inicio.py`, `test_limits.py` e `test_bonus.py`: 3 falham.
  - M4, `conta.texto` sem `_mil` no gasto → `test_conta.py` e `test_inicio.py`: 8 falham.
  - M5, meta do custo por pessoa sem real → `test_indicadores_real.py`: 2 falham.
- No browser, pelo MCP `playwright`, no app da porta 8010 (cópia descartável do banco, `SWITCH_USD_BRL=5.6696`). A porta 8000 e o `data/switch.db` não foram tocados. Não houve stub de resposta e nada foi enviado ao chat: o banco da 8010 não mudou, só a sessão de login.
  - Como gestor (Helena): o Início mostra "1.168 / 8.000 tokens (14%)" e, para Bruno, "5.405 / 6.200 tokens (87%)". O `#conta-texto` da barra do chat mostra "1.168 / 8.000 tokens (14%)". Limites mostra os mesmos dois textos com ponto. Em "Uso", nenhum número de quatro dígitos aparece sem ponto.
  - Como administrador: `GET /api/uso` devolve `percent_label` com ponto em todas as linhas ("5.405 / 6.200 (87%) acima de 80%", "2.312 / 1.500 (154%) bloqueado", "sem limite").
  - "Indicadores" como administrador. `GET /api/indicadores` devolve "R$ 2,794954 (US$ 0,492972), o conjunto todo no modelo forte", "até R$ 1,397477 (US$ 0,246486), a metade do baseline", "R$ 0,1395 (US$ 0,0246), …", "até R$ 0,0697 (US$ 0,0123), a metade", "R$ 113 a 170 (US$ 20 a 30), licença a preço de tabela" e "até R$ 57 (US$ 10)". Os cartões de pessoas ativas e rotas não têm R$. A cotação continua "R$ 5,67" (achado 2, deixado como está).
  - Tela usada em 1440 escuro (`.playwright-mcp/rev-indicadores-1440-a.png`), 1440 claro, 390 claro (`rev-indicadores-390-claro.png`) e 390 escuro (`rev-indicadores-390-escuro.png`). Em 390 px a baseline e a meta quebram dentro do cartão: o texto termina em x=338 e o cartão em x=359, sem rolagem horizontal (scrollWidth 375 = clientWidth). No cartão amarelo do escuro o texto é preto.
- Procura do critério 6 (lista do `CLAUDE.local.md` mais os dois termos do critério) nos três arquivos: nada. Em `.specs/` inteiro: só o `plan.md` desta rodada (ver achado 1) e "Figtree" em `showcase-visual-proprio/plan.md`, que é nome de fonte e não da origem.

## Capturas

`.specs/features/achados-banca/captures/` não existe, e o plano não cita captura: a seção `## Design` diz que o front não muda. Não havia captura com que comparar. A tela foi conferida nos quatro tamanhos e temas que o plano pede, contra o critério e contra a quebra do cartão.

## Critérios, um a um

| # | Estado | Teste e se pega a regra errada |
| --- | --- | --- |
| 1 | ok | `test_indicadores_real.py::test_cost_cards_write_real_then_dollar_when_the_rate_is_set` compara as seis frases exatas com cotação 5,50, e `test_real_follows_the_rate_and_keeps_the_dollar_places` faz o mesmo com 5,6696. Os testes falham se a ordem, as casas ou o real mudarem (M1, M5). |
| 2 | ok | `test_without_a_rate_the_cost_cards_stay_in_dollars` cobre a variável ausente, vazia e "abc" e afirma que não há "R$". Falha se o real aparecer sem cotação. |
| 3 | ok | `test_cards_that_are_not_cost_keep_their_text_with_or_without_rate` compara o texto com e sem cotação e procura "R$" em pessoas ativas, rotas e proteção. |
| 4 | ok | `test_conta.py`: `test_account_text_has_the_thousands_point`, `test_turn_line_two_text_has_the_thousands_point` (a linha `resposta` do envio), `test_three_digits_stay_without_a_point` e os parametrizados ajustados. `test_inicio.py::test_conta_person_and_usage_label_have_the_thousands_point` cobre `conta.texto` e `pessoa.texto` ("900 / 1.000"). Pega a regra errada (M2, M4). |
| 5 | ok | O mesmo teste do Início confere o `percent_label` do gestor. `test_limits.py:586-589` e `test_bonus.py:94` conferem a página `/uso` da V1 como administrador. Pega a regra errada (M3). |
| 6 | ok | A procura nos três arquivos não acha nada. O diff troca só o trecho, sem mudar data, número ou decisão. O verbatim do autor no `request.md` da versão da banca foi trocado, como a suposição aprovada previa. |

## Pedido, frase por frase

- Achado 1, "Real com dólar": feito. O `switch` escreve "R$ x (US$ y)" e os testes vêm com critério novo (1 a 3).
- Achado 2, "Deixar como está": nada mudou, e a tela continua com "R$ 5,67".
- Achado 3, "Pôr o ponto", na barra do chat, no Início e em Limites: feito nas três telas e no `percent_label` de "Uso". Os testes que prendiam o texto mudaram junto, com os critérios 4 e 5.
- Achado 4, "Limpar origem, manter FDE": feito nos três arquivos que o plano nomeia, e "FDE" ficou. O pedido diz "em `.specs/`", sem restringir a três arquivos, e daí vem o achado 1 abaixo.

## Problemas

### 1. A própria rodada pôs um termo da origem de volta em `.specs/`. Baixo

`.specs/features/achados-banca/plan.md:4`, a linha `**Settled mid-build:**` escrita em `2ff1a8e`, cita a resposta do autor com o termo da origem. As linhas 108 e 109 (o texto do critério 6, já no plano aprovado) citam a origem, a pasta da análise e os dois termos da procura. A mensagem do commit `b6b870b` também cita o termo da origem. O critério 6 passa, porque olha só os três arquivos. O pedido, porém, diz que "as referências à origem em `.specs/` viram termos neutros". Evidência: a procura dos dois termos em `.specs` acha só `achados-banca/plan.md:4,108,109`. O commit já existe localmente e mudar a mensagem pede reescrever o histórico, o que o plano deixou fora. O que cabe aqui é trocar o texto da linha 4 (e, se o autor quiser, o das 108 e 109) por termo neutro.

### 2. O real da baseline sai do dólar arredondado, não do valor medido. Baixo, de leitura

`_brl_like` (`switch/indicators.py:188-192`) multiplica o dólar já impresso ("0,0246") pela cotação. Com 5,6696, o custo por turno sai "R$ 0,1395". O valor bruto (0,492972 / 20 × 5,6696) daria 0,1397. No mesmo JSON, `baseline_brl` (de `with_brl`, sobre o valor bruto) vale 0,139747. Isso segue o plano: o exemplo do critério 1 ("até R$ 0,0677 (US$ 0,0123)" com 5,50) só fecha com o dólar arredondado, e a docstring diz "o real sai do valor que se lê". Nenhuma tela mostra `baseline_brl`, então hoje nada aparece em conflito. A suposição "Casas do real … é o que `format_brl` e `with_brl` já fazem" descreve as casas, não a base do cálculo. Fica registrado, sem pedido de mudança.

## Informativo

- O `STATE.md` ainda não tem o item desta rodada (S1 a S3 feitas, revisão enviada). O `CLAUDE.md` pede que ele fique escrito ao fim da sessão.
- O critério 2 foi conferido só pelo teste. O app da 8010 roda com cotação, e o front só repassa a string.
- Problemas que já existiam e que esta rodada não tocou: em 390 px, os nomes da lista do custo por pessoa saem cortados ("Br…", "Carla Nu…"). Os cartões de rotas e proteção só aparecem depois da rolagem, e por isso não saem numa captura de página inteira sem rolar.
