# Revisão: tela de modelos

**Revisado:** os commits depois de `1a4fc30` (só `561f548`, S1, critérios 1 a 19) e a mudança não commitada em `plan.md` (a linha **Review:**).
**Revisor:** subagente novo do Opus 5.5, que não escreveu o código (AD-004). Lidos: `request.md`, `plan.md` e o diff inteiro.
**Veredito:** aprovado, sem bloqueador. Os 19 critérios passam. Duas observações de teste, ambas baixas.

## O que foi rodado

- `python -m pytest`: 632 passando. `data/switch.db` conferido só por `stat`, com o mesmo tamanho (86016) e a mesma data (2026-12-07 21:15:13) antes e depois. O arquivo não foi aberto.
- `npx tsc -b` e `npm run build` em `web/`: sem erro. O aviso de chunk acima de 500 kB já existia.
- `validate_plan.py tela-de-modelos`: 0 erros e 0 avisos.
- `grep` de apelidos, nomes do gateway, "US$" e "R$ " em `web/src/pages/Modelos.tsx`: nada encontrado (critério 12). O `grep` dos nomes da origem no diff `1a4fc30..HEAD` também não achou nada.
- Mutações num `git archive HEAD` no scratchpad, rodando só `tests/test_modelos.py`. Detalhe na seção abaixo.
- Browser pelo MCP `playwright`. O `create_app` real servia `web/dist` na porta 8095 (`SWITCH_USD_BRL=5.50`) e na 8096 (sem cotação), cada uma com um banco descartável no scratchpad, `SWITCH_DEMO=1`, senha sintética e gateway falso (120 tokens de entrada e 50 de saída). Pela própria API, Ana Lima fez um turno de cada rota em conversas separadas. Para que ela pudesse usar a rota forte, o banco descartável recebeu um teto no Financeiro (feito pelo administrador) e um limite para ela (feito pela Helena). Os dois servidores foram parados no fim, e `.playwright-mcp/` foi apagada.
- Não foram tocados: o Compose, a porta 8000 e qualquer modelo.

## Capturas

`.specs/features/tela-de-modelos/captures/` não existe. O plano registra que o pedido veio sem captura (`plan.md:143`, `:205`). Sem captura para comparar, a tela foi medida contra a seção Design, os critérios 12 a 19 e o Gate.

## O pedido, frase a frase

O pedido (`request.md`) era para o plano. O build é o que o plano aprovado diz.

| Frase do pedido | Como está |
| --- | --- |
| "o administrador vê os três modelos, a rota que cada um atende e o preço de cada um. Só leitura." | Atendido. Três cartões com a rota (`rota_nome` mais o ícone), o preço por 1 milhão de tokens e uma nota dizendo que a tela é só de leitura. A página não tem campo nem ação. |
| Trocar fornecedor e escolher modelo por pessoa ficam fora | Atendido. Não existe ação nenhuma. |
| "A regra que decide o que a tela mostra fica numa camada que o pytest alcança, em função pura no switch" | Atendido. `switch/modelos.py:build(rate)` não usa banco e lê `RATES` na hora da chamada. O front só desenha o que recebe (o `grep` do critério 12 confirma). |
| As decisões P1 a P7 (nome, unidade, uso, modelo local, menu, desenho, nota) | Todas no código: papel, apelido e modelo do gateway; dólar por 1 milhão, entrada e saída, com o real quando há cotação; nenhum número de uso; "Sem custo por uso" com o aviso; o item depois de "Pessoas"; três cartões; a nota fixa. |
| Portas de mão única viram AD na fatia | Atendido. AD-055 em `.specs/STATE.md`. |
| Sem gráfico se o dado não pedir | Atendido. Nenhum gráfico entrou. |
| Corte 12/12 e o que sai se apertar | Nada saiu. O `Reveal`, a vigência e o modelo do gateway estão na tela. |

## Critérios

| # | Resultado | Evidência |
| --- | --- | --- |
| 1 | passa | `test_admin_gets_three_models_in_route_order`, `test_body_is_the_same_in_two_calls_and_after_usage`, `test_body_does_not_depend_on_the_month`; o JSON real na 8095 está no formato da seção Surface |
| 2 | passa | testes de 401, 403 e 200 conferem que `usage_events` fica igual. Pelo `curl`: Helena 403, Ana 403, sem sessão 401, cada um com só `detail` |
| 3 | passa | `ids == set(RATES) == {…}` e `decide` com CPF, "Bom dia." e 201 caracteres |
| 4 | passa | `cost_usd(id, 1e6, 0)` e o inverso; `test_price_follows_rates` troca `RATES` e o corpo acompanha |
| 5 | passa, com a O1 | local com `preco` `null` e sem "US$ 0,00" nem "R$ 0,00"; com `RATES` do local trocado, o preço aparece |
| 6 | passa | o teste lê `litellm/config.yaml` e confere `endswith("/" + modelo)` |
| 7 | passa | igualdade com `GET /api/como-funciona` e `responde` de acordo com `onde` |
| 8 | passa, com a O2 | unidade exata, a nota por trechos e a vigência só no forte |
| 9 | passa | os rótulos R$ 22,00, R$ 110,00, R$ 1,375 e R$ 8,25, mais "", "abc", "0" e sem variável. Na 8096 a resposta veio com `cotacao` `null` e sem `_brl` |
| 10 | passa | menu do administrador: Indicadores, Simulador de retorno, Pessoas, Modelos, Limites, Uso, Registros, Como funciona. Só com teclado (Tab até o menu, setas, Enter): `#/modelos`, item marcado e contorno de foco amarelo de 2,4 px |
| 11 | passa | Helena e Ana sem o item. Pelo endereço, "Esta tela não é do seu perfil", "Ir para Início" e nenhuma chamada a `/api/modelos` |
| 12 | passa | título "Modelos" e três cartões na ordem com papel, `id` em `code`, modelo, etiqueta da rota com o ícone de `ROTA`, `responde` e `limite` |
| 13 | passa | "Entrada" e "Saída" com os rótulos e a unidade. Com cotação, "R$ 22,00 estimado, cotação de R$ 5,50" abaixo de cada preço; sem cotação, só o dólar. No forte, "preço desde 01/12/2026" |
| 14 | passa | "Sem custo por uso" com "custo da máquina não incluído", sem valor |
| 15 | passa | no escuro o cartão do forte tem fundo `rgb(255, 214, 10)` e título `rgb(17, 17, 17)`. No claro, a etiqueta é amarela, como em "Como funciona". A frase "Gasta o limite…" também está escrita |
| 16 | passa | `Alert` com `role="note"`, sem `closable`. A página não tem campo, e o único botão é o "Tentar de novo" do erro |
| 17 | passa | carregando por `page.route` segurando a resposta: título, três cartões de `Skeleton` e `aria-busy`. Erro por `page.route` com 500: "Não foi possível carregar." (AD-043) só no bloco, com 8 itens de menu e o cabeçalho de pé. "Tentar de novo" fez a segunda chamada e mostrou os 3 cartões |
| 18 | passa | sem preferência, os cartões sobem 16 px em escada. Com `reducedMotion: reduce`, `transform` fica `none` e só a opacidade muda. Nenhum componente do antd foi reanimado |
| 19 | passa | 1440 px: três cartões lado a lado, com a mesma largura e altura. 390 px: empilhados, sem rolagem horizontal (`scrollWidth` igual a `clientWidth`). Claro e escuro. Menor contraste medido com o alfa composto: 6,23:1 no claro (o apelido) e 7,18:1 no escuro (texto secundário). Os apelidos dos cartões batem com "Custo por modelo" de "Uso" e com "Registros", um turno de cada rota. O turno forte custou US$ 0,00148 = (120 × 4 + 50 × 20) / 1e6, que bate com o preço do cartão. `GET /api/uso` e `GET /api/registros` tiveram o mesmo md5 antes e depois de `GET /api/modelos`, e o texto de "Uso" no browser foi igual antes e depois de abrir a página* |

\* Numa primeira tentativa, o texto de "Uso" comparado no browser diferiu. Repeti três leituras com 2,2 s de espera (antes, de novo, depois de abrir "Modelos") e as três foram iguais, e o md5 da API também. Leio a diferença como uma captura feita no meio do carregamento, sem efeito da página nova.

## Os testes derrubam a regra quando ela está errada?

Mutações em `switch/modelos.py` e `switch/api.py`, cada uma rodada contra `tests/test_modelos.py`. A linha de base passou 22 de 22.

| Mutação | Resultado |
| --- | --- |
| `entrada == 0 and saida == 0` virou `entrada == 0 or saida == 0` | morre (1 falha) |
| `entrada == 0 and saida == 0` virou `entrada == 0` | **sobrevive** (O1) |
| a guarda passou a recusar só o colaborador (a gestora passa) | morre |
| `limite` tirado sempre da rota forte | morre |
| `with_brl(corpo, None)`, ignorando a cotação | morre |
| `responde` de fora ganhou "ou na máquina quando cai" | morre |
| a nota ganhou ", mas atualiza todo dia" depois de "não consulta o fornecedor" | **sobrevive** (O2) |

Some-se a isso as 14 mutações que o build registrou no `plan.md`. Cada regra que o plano nomeia tem um teste que cai: a ordem, o preço vindo de `RATES`, o "Sem custo por uso", o modelo do gateway, as rotas iguais às de "Como funciona", o 403 sem evento, o real e a vigência.

## Observações

**O1 (baixa).** O critério 5 diz "IF os dois preços de um modelo em `RATES` são zero". O único teste do caso misto usa entrada maior que zero e saída zero (`test_local_with_a_price_shows_it`). Por isso a condição `if entrada == 0` sozinha passa na suíte. Com ela, um modelo de entrada grátis e saída paga apareceria como "Sem custo por uso", sem o preço que ele cobra. Hoje nenhum modelo de `RATES` está nesse caso, então a tela não mostra nada errado. Recomendação: no passe de correção, só no teste, acrescentar o caso `(0, 0.10)` em que `preco` aparece. O código não muda.

**O2 (baixa).** O critério 8 confere a nota por trechos ("preço de tabela", "instalação", "não consulta o fornecedor", "só de leitura"). Um acréscimo que contradiz a frase passa. É a mesma classe de risco das frases de "Como funciona", e a frase só muda com intenção. Recomendação: não corrigir, ou trocar por igualdade exata com `NOTA` se o autor quiser a frase congelada.

**Informações, sem ação:**
- A vigência "01/12/2026" é escrita à mão em `switch/modelos.py:33` e não tem contra o que ser conferida, como o plano já diz (critério 8, A7). Se `pricing.py` mudar o preço do forte, o teste cai pelo critério 4, mas a data não acompanha sozinha.
- O seed tem um administrador só, então "não depende de quem é o administrador" (critério 1) não é exercitado com dois. Como `build()` não recebe o `viewer`, a afirmação vale pela leitura do código.
- No menu, o primeiro ArrowDown depois do Tab mantém o foco no item atual. É comportamento do `Menu` do antd e não vem desta fatia. O Tab que sai da lateral em 390 px (item 58 do `STATE.md`) segue aberto e também não é desta fatia.
- Os erros do console foram `favicon.ico` 404, o 401 de `/api/sessao` antes de entrar e o 500 que eu simulei. Os dois primeiros já existiam.

## Sem verificar

- Leitor de tela de verdade. Só conferi a árvore de acessibilidade e o foco.
- O Gate do `DESIGN.md` linha a linha. Conferi o que ele pede de foco, contraste, estados, claro e escuro e larguras.
- O MCP `motion`. A animação é o `Reveal` sem mudança, e foi medida no browser.
