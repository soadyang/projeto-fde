# Revisão: o simulador de retorno

**Data:** 2026-12-07
**Revisor:** subagente novo no Fable 5.2, que não escreveu o código
**Alcance:** os commits depois de `a47d06f` até `7411faa` (S1 `34ec517`, S2 `f40e691`); árvore de trabalho limpa, nada sem commit
**Veredito:** aprovado, com um passe de correção curto. Nenhum problema bloqueia. Os 29 critérios estão atendidos no que foi rodado; há 1 defeito de tela de gravidade média (P1), 3 de gravidade baixa (P2 a P4) e 4 observações (O1 a O4).

## Como foi conferido

**Rodado**

- `python -m pytest` na raiz: 366 passed. `npx tsc -b` e `npm run build` no `web/`: passam.
- `git diff a47d06f..HEAD --stat`: `switch/breakeven.py`, `switch/medicao.py`, `switch/router.py`, `switch/limits.py`, `tests/test_indicadores.py`, `tests/test_medicao.py`, `tests/test_design_tokens.py` e `web/package.json` fora do diff (critério 10, restrições da S2, P6).
- 28 mutações da regra numa cópia de `switch/` e `tests/` no scratchpad (o repositório não foi alterado), contra `tests/test_simulador.py` e `tests/test_simulador_empate.py`: 25 derrubam teste, 3 sobrevivem (P3).
- O `switch` real em três portas, com `.playwright-mcp/serve.py`, bancos descartáveis em `.playwright-mcp/`, `SWITCH_DEMO=1` e gateway falso: 8070 (medição de 30/11), 8071 (`SWITCH_MEDICAO` num arquivo que não existe), 8072 (`SWITCH_USD_BRL=5,50` e `SWITCH_MACHINE_MONTHLY_USD=1500`). Os três foram parados no fim e os bancos e cookies descartáveis apagados. A porta 8000, `data/switch.db` e o Compose não foram tocados. Nenhuma pergunta foi feita a modelo.
- A tela usada pelo Playwright MCP em 1440x900 e 390x844, claro e escuro, pelo clique e pelo teclado: menu e clique no item; cenário inicial; licença 30; 96 e 97 perguntas (Enter e espera); "24,90"; um valor recusado em cada campo e dois ao mesmo tempo; "Voltar ao cenário inicial"; valores máximos (100.000, 1.000, 1.000) e diferença negativa em 390 px; Tab pelos campos até o botão; gestor e colaborador; sem medição; com cotação; "Indicadores" para o custo por turno.
- Estados que o dado não tem, por stub da resposta no browser (`page.route`), sem tocar em banco: recálculo lento (1,5 s), duas respostas fora de ordem, 500 no recálculo, carregando e 500 na primeira carga, cenário `simples` sem custo por token, `ponto` sem custo por token.

**Só lido:** `plan.md`, `request.md`, o PRD nas linhas 42, 65, 122 e 162, `switch/simulador.py`, `switch/breakeven.py`, os diffs de `switch/api.py`, `switch/indicators.py`, `web/src/api.ts`, `routes.tsx`, `Shell.tsx`, `web/src/pages/Simulador.tsx`, os dois arquivos de teste, o trecho novo do `STATE.md`.

**Sem verificar:** o Gate do `DESIGN.md` não foi percorrido item a item (as capturas foram olhadas, o arquivo não foi relido); leitor de tela; `prefers-reduced-motion`; razão de contraste calculada (só as cores computadas foram lidas, e os pares de sucesso e erro já estão em `tests/test_design_tokens.py`); se os commits estão no GitHub.

**Capturas:** a pasta `.specs/features/simulador-retorno/captures/` não existe, e o plano diz "Nenhuma captura veio com o pedido" (`plan.md`, seção Design). Não houve captura de referência para comparar; a comparação foi contra a seção Design do plano e os critérios 11 a 21 e 27 a 28. As capturas desta revisão estão em `.playwright-mcp/rev-*.png` (fora do git).

## Pedido, frase a frase

| Pedido | Achado |
| --- | --- |
| Plano: `request.md` e `plan.md` com levantamento, fatias, portas e perguntas; sem código; sem aprovar pelo autor | Feito. Aprovação registrada com a frase do autor ("aprovado"); P1 a P6 e A1 a A8 com a resposta dele |
| S1: `switch.simulador`, `GET /api/simulador` com testes, `Simulador.tsx` e item de menu | Feito e rodado |
| S1: a porta 1 vira AD no `STATE.md` | AD-046 presente |
| S1 e S2: sem pergunta paga, banco descartável, sem tocar `data/switch.db` e Compose | O gateway de teste levanta erro se chamado; nada no diff toca `data/` |
| S1 e S2: pytest, build, tela usada no browser | Reproduzido nesta revisão. O `web/` não tem lint, como a linha **Build:** diz |
| S2: `load_medicao` lê `cost_per_token` sem mudar `indicators.build` nem `GET /api/indicadores` | `switch/indicators.py` só ganhou `custo_token` e `_custo_token`; `tests/test_indicadores.py` passa sem mudança |
| S2: `breakeven` com a licença informada; `empate` com ponto e faixa; `situacao` e `frase` | Feito; mutação "licença fixa" derruba teste |
| S2: bloco "Ponto de empate", situação como `Tag` com ícone além da cor | Feito: `check-circle`, `close-circle`, `minus-circle` com texto |
| S2: caso forte da licença 30 contra `medicoes/…md:432-434`, 96 para 97, sem custo por token | Testes presentes; conferido também na tela (1.581.205 / 1.911, 20.425.121 / 24.687, 2.638.710 / 3.189) |
| S2: `router.py`, `limits.py`, `medicao.py`, `breakeven.py` fora do diff; sem `@ant-design/charts` | Confirmado |
| S2: linha **Build:** no plano e item no `STATE.md`; acréscimos na AD-046 e em Landing | Presentes (itens 36 e 37, Landing com os dois acréscimos) |
| S1 e S2: "não rode o revisor ainda" | A linha **Review:** registra o envio só depois da S2 |

## Critérios

| Critério | Resultado | Evidência |
| --- | --- | --- |
| 1 | atende | tela e API: 413,88 / 4.000,00 / 3.586,12 / 10%; 300 perguntas dá -US$ 8.416,32 e 310%. Mutações de dias, diferença e custo por turno arredondado derrubam teste. Ver P3 para o arredondamento do percentual |
| 2 | atende | "US$ 0,0094" e 827 na tela e em "Indicadores"; `test_turn_cost_follows_the_file` falha se o simulador usar outra passagem. Ver P3 para o turno médio |
| 3 | atende | abertura chama a rota sem parâmetros; testes cobrem parte dos parâmetros |
| 4 | atende | três avisos na ordem; mutação da ordem derruba teste. Ver P3 |
| 5 | atende | todos os exemplos do plano estão nos parâmetros dos testes; seis mutações de faixa e leitura derrubam teste ("24,90" como 2490 inclusive) |
| 6 | atende | 401, 403 e contagem de `usage_events`; remover o 403 ou deixar o gestor passar derruba teste |
| 7 | atende | porta 8071: sem número de custo, dois avisos |
| 8 | atende | porta 8072: R$ 2.276,32, R$ 22.000,00, cotação R$ 5,50 |
| 9 | atende | porta 8072 com a máquina informada: mesmos números da 8070; o módulo não lê a variável |
| 10 | atende | arquivos fora do diff |
| 11 | atende | menu do administrador: Indicadores, Simulador de retorno, Limites, Uso, Registros; gestor e colaborador sem o item, tela "Esta tela não é do seu perfil" com "Ir para Chat", API 403 |
| 12 a 14 | atende | rótulos, campos "200", "20,00", "10", "Simulação", avisos sem botão de fechar |
| 15 | atende | chamada 428 ms depois da última tecla; Enter chama na hora; a URL leva o texto como digitado (`licenca_usd=24,90`, `1.000`, `2,5`) |
| 16 | atende | recusa no campo certo, resultado e linha do cenário do último aceito |
| 17 | atende | botão chama sem parâmetros, repõe os campos e tira a recusa |
| 18 | atende, com P1 | três `Skeleton` na primeira carga; recálculo lento mantém os valores e mostra "Recalculando"; 500 mostra o erro no bloco com os campos de pé; respostas fora de ordem: vale a última |
| 19 | atende | ícone, "Ainda não medido." e o próximo passo; sem bloco de empate |
| 20 | atende, com O3 | real ao lado dos quatro valores e do custo por turno |
| 21 | atende | `scrollWidth` igual a `clientWidth` em 390 px, inclusive com US$ 100.000.000,00; foco visível nos três campos (borda e sombra) e no botão (contorno de 2,4 px) |
| 23 | atende | licenças 20 e 30 iguais ao relatório; mutações de ordem da faixa, troca forte/simples, arredondamento para baixo e turno médio arredondado derrubam teste |
| 24 | atende | 96: "Abaixo da licença", US$ 19,87; 97: "Acima da licença", US$ 20,07; "no ponto" em 0,21. Ver O1 |
| 25 | atende | bloco igual ao trocar pessoas e perguntas; só a frase muda |
| 26 | atende | por stub na tela: o cenário sem custo mostra o aviso e os outros ficam calculados |
| 27 e 28 | atende, com P2 | ponto como número maior, rótulo, turnos, tokens, faixa, licença na frase de abertura, situação com ícone |
| 22 e 29 | atende | o uso descrito na linha **Build:** foi reproduzido aqui, menos o Gate item a item |

## Problemas

### P1 (média): o bloco do resultado fica vazio depois de uma falha na primeira carga seguida de digitação

- **Onde:** `web/src/pages/Simulador.tsx:332-335` (o 422 faz `setFalha(null)`) e `:372-375` (sem `falha` e sem `data`, `bloco` fica indefinido).
- **Como reproduzir (rodado, 500 por stub na primeira chamada, porta 8070):** abrir a tela com a primeira chamada falhando; os campos aparecem vazios com "Não foi possível carregar." e "Tentar de novo". Digitar "50" em "Pessoas". A tela chama `?pessoas=50&licenca_usd=&perguntas_dia=`, recebe 422 da licença, e o cartão "Resultado do mês" fica só com o título: sem erro, sem "Tentar de novo", sem vazio. Captura: `.playwright-mcp/rev-light-1440-edge-vazio.png`.
- **Por que conta:** o critério 18 pede o erro no bloco quando a chamada falha; aqui o erro some sem que nenhuma resposta boa tenha chegado. A saída que resta é "Voltar ao cenário inicial", que funciona.
- **Sugestão:** não limpar `falha` num 422 enquanto `data` for nulo, ou mostrar o erro quando `data` é nulo e não há resposta.

### P2 (baixa): "1 perguntas por pessoa por dia"

- **Onde:** `web/src/pages/Simulador.tsx:205` e `:246`, texto fixo no plural.
- **Como reproduzir (rodado):** licença "0,21" e 1 pergunta: o bloco diz "Na licença de US$ 0,21, o pago por uso empata em 1 perguntas por pessoa por dia". O `switch` já trata o singular na linha do cenário (`switch/simulador.py:227-229`), a tela não.
- **Alcance:** só com licença de até cerca de US$ 0,31; fora do que a banca vai digitar.

### P3 (baixa): três regras que o teste não seguraria

Mutações que passaram com os 84 testes verdes:

- **Turno médio fixo em 827** (`switch/simulador.py:121`): o critério 4 diz que "o número de perguntas e o turno médio da terceira [frase] saem do arquivo", e o critério 2 que `turno_medio_tokens` é o do painel. `test_third_notice_comes_from_the_file` só troca o número de perguntas (`tests/test_simulador.py:165-171`); nenhum teste muda `breakeven.avg_turn_tokens`. Um 827 escrito à mão passaria.
- **Percentual truncado em vez de arredondado** (`switch/simulador.py:132`): os três exemplos testados (10,35; 310,4; 2.069.386,0) dão o mesmo inteiro nos dois jeitos. O plano diz só "inteiro" (critério 1, A5); o código arredonda meio para cima, e essa escolha não está presa por teste. Um caso como 96 perguntas na licença 20 (99,34%) contra 97 (100,37%) não distingue; um com fração acima de 0,5 distinguiria.
- **"conjunto de 20 perguntas" fixo na `origem`** (`switch/simulador.py:122`): não é critério, mas o campo vai para a tela.

### P4 (baixa): a data da medição é uma constante

- **Onde:** `switch/simulador.py:38`, `DATA_MEDICAO = "30/11/2026"`, usada em `premissas.origem`.
- **Por que conta:** o custo, o número de perguntas e o turno médio saem do arquivo de `SWITCH_MEDICAO`; a data não. Com outro arquivo (o teste `test_turn_cost_follows_the_file` já faz isso), a tela diria "medição de 30/11/2026" para números de outra medição. O arquivo traz `run_id` "20261130T081633329158", de onde a data pode sair. Hoje não há outra medição e o plano deixa refazê-la fora do escopo; o risco é só futuro.

## Observações (sem pedido de correção)

- **O1. O ponto de empate e a situação se encontram em 97.** A tela diz "empata em 97 perguntas por pessoa por dia" e, com 97 digitado, "Acima da licença", "100% do custo das licenças" e diferença de -US$ 14,61 (`.playwright-mcp/rev-dark-1440-acima-recusa.png`). É o que os critérios 23 e 24 pedem (2.126 / 22 = 96,6, arredondado para 97; a situação compara em centavos), e o build está certo contra o plano. Fica anotado porque a banca pode perguntar; mudar isso é decisão de plano, não do passe de correção.
- **O2. Sem captura de referência.** O pedido da revisão cita capturas de design; a pasta não existe e o plano registra que nenhuma veio.
- **O3. A frase da situação não ganha o real.** Com cotação, os quatro valores e o custo por turno mostram o real; os dois valores dentro de `frase` não. O critério 20 fala em "cada valor em dólar do resultado"; `test_empate_com_cotacao_nao_ganha_real` fixa o comportamento atual de propósito. Leitura estrita do critério pediria uma decisão do autor.
- **O4. Dois detalhes visuais.** No claro, a `Tag` "Simulação" tem fundo `rgb(245, 245, 245)` sobre a página `rgb(244, 244, 242)`: a palavra se lê (critério 14 atendido), mas a pílula não aparece. No sem medição, o `Empty` deixa um vão grande entre o ícone de 32 px e a frase (`.playwright-mcp/rev-light-1440-sem-medicao.png`). A captura de página inteira não dispara o `Reveal` dos cartões abaixo da dobra, como a linha **Build:** já avisa; rolando até eles a opacidade vai a 1 (conferido).

## Para o passe de correção

1. P1: manter o erro no bloco enquanto não houver resposta boa.
2. P2: singular em "pergunta por pessoa por dia" (de preferência vindo pronto do `switch`, que já é quem formata).
3. P3: um teste com `avg_turn_tokens` trocado no arquivo (critérios 2 e 4) e um exemplo de percentual com fração acima de 0,5.
4. P4: tirar a data do arquivo, ou registrar no `STATE.md` que ela é fixa de propósito.
