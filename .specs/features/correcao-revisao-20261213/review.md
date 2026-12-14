# Review

Revisor: subagente novo, que não escreveu o código. Base `fe07308`, trabalho `872e7a9..0d37e99` (cinco commits, S1 a S5) mais o não commitado (`plan.md` com a linha `**Review:**`; `.mcp.json` com o servidor `stitch`, que não é desta rodada).

## Verdict

Pronto, com um achado médio e três pequenos. Os critérios 1 a 30 estão construídos e os números conferem. Cada regra do plano tem um teste que falha se a regra estiver errada, com uma exceção: o E30 não reproduz a falha de 29/11 que diz registrar (M1). A tag e o `main` não foram tocados, e nada foi enviado ao remoto.

## Request

- **"Leia .specs/STATE.md e .specs/evaluations/revisao-sessao-20261213.md."** Lidos. O plano cita as seções certas da revisão.
- **"Faça o passe de correção dos problemas 4, 2, 5, 7 e 9 dessa revisão, nessa ordem"**: os commits seguem essa ordem: S1 (problema 4) `872e7a9`, S2 (2) `086becb`, S3 (5) `f13cdb6`, S4 (7) `e19d03a`, S5 (9) `0d37e99`.
- **"pelo tlc-spec-lean"**: há plano aprovado, um commit por fatia com os critérios no título, e a revisão foi enviada em `0d37e99`. O registro do build ficou faltando (P1).
- **"na branch vitrine-camadas"**: sim.
- **"Comece cada conserto por um teste que falha."** Pelo git não dá para ver a ordem: teste e conserto estão no mesmo commit, e os cinco commits saíram entre 11:10 e 11:17. Rodei os testes de hoje (`test_relatorio_impacto.py`, `test_casos.py`, `test_capacidade.py`, `test_indicadores.py`) sobre uma cópia do `fe07308` (`git archive` para o scratchpad): 43 falham, uma ou mais por fatia. Então cada conserto tem um teste que falhava antes dele. A exceção de fundo é o E30 (M1).
- **"Não mova a tag, não avance o main e não faça push sem o meu sim."** `v1.0^{commit}` = `7dfa8ad`, como antes. O `main` está em `080db48` desde 09:53 de 14/12 (reflog), antes do `fe07308` (11:08). Não existe `origin/vitrine-camadas`. Cumprido.
- **"A medição de capacidade refeita está no scratchpad ...: copie para medicoes/ ou rode o script de novo."** Copiada: `cmp` dá `medicoes/capacidade.py` e `medicoes/capacidade-20261214.json` idênticos byte a byte aos arquivos do scratchpad da revisão. O JSON só tem números e metadados do Ollama, sem texto de resposta.

## Rules

Rodado: os quatro arquivos de teste da rodada mais `test_readme.py`, 105 passando. Suíte inteira: ver o fim.

| Critério | Teste | Falharia com a regra errada? |
| --- | --- | --- |
| 1, 2 (838) | `_escala` com `math.ceil`; parâmetro `838 -> 837` | Sim. Com o texto de antes (837), `conferir` falha (rodado no `fe07308`) |
| 3 (200 pessoas) | `conferir` refaz economia e diferença; dois parâmetros de centavo | Sim. Conferi à mão: 200 × 0,459712 = US$ 91,9424 → R$ 521,28; 385,17 − 91,9424 = US$ 293,2276 → R$ 1.662,48 |
| 4, 5 (E30 a E33, 29 de 33) | `test_the_route_failures_of_29_11_are_cases_that_pass`, `test_cases_that_miss_are_exactly_the_known_failures` | Mutantes em `switch/router.py`, numa cópia: palavra como trecho → E31 falha; sem `if attachment: return False` → E30 falha; sem o CPF da conversa anterior → E33 falha. Mas ver M1 |
| 6 (registro só com falha observada) | `test_the_failure_log_lists_only_cases_whose_origin_is_an_observed_failure` | Sim. O painel de antes, com E11 a E22 no registro, falha |
| 7 (11 de 33 a partir de `origem`) | `test_the_panel_states_the_observed_count_against_the_checklist` | Sim, conta pelo campo `origem` |
| 8 (cartão e documentos) | `test_eval_card_shows_hits_and_number_cases`; `test_every_document_shows_the_score_the_cases_give` | Sim para o cartão e para "29 de 33". O "10 de 10" só é conferido no cartão, não nos documentos (P2) |
| 10 a 16 (o que o 12,7% supõe) | `conferir`, com 10 parâmetros novos; `test_the_case_says_what_the_server_number_supposes` | Sim. 105 pessoas, −4,0% e 15º mês, 4,9% e 11º mês saem da conta; a T4 sob demanda tem de estar na linha da pesquisa sem reserva em São Paulo ou Brazil South |
| 17 (70 linhas, 8 blocos) | teste já existente (`<= 70`) | Sim. O relatório tem exatamente 70 linhas |
| 18 a 22 (capacidade) | `tests/test_capacidade.py` | Sim. Refaz resumo, tabela, soma de geração contra lote, ocupação (367,8 ÷ 14,88 = 24,7 s; 41%) e proíbe "em paralelo" na seção |
| 23 (README) | `test_the_readme_gives_a_range_from_the_stored_measurement` | Sim para a faixa, a data e o arquivo. "A conclusão vem dos picos" só é conferida pela expressão "nos picos" (P2) |
| 24 a 28, 30 (texto em volta dos números) | cinco parâmetros com as mutações da revisão | Sim. Rodei cada uma, e cada uma cai na conferência dela, não por acaso: "hipótese", descrição do servidor, "ligado o mês inteiro", cenário do teto, data da consulta. Testei mais dois: "T4 reservada por 1 ano nos EUA" e "Com as 120 pessoas", e os dois falham |
| 29 (case contra relatório) | `conferir_case` e quatro parâmetros | Sim: servidor, ROI, payback e 105 pessoas |

## Screen

Não há pasta `captures/`, e o plano não cita captura. A única tela é a do critério 9. Subi a API com `SWITCH_DEMO=1` num banco descartável no scratchpad, porta 8000, e o front na porta 5185, porque a 5175 já estava ocupada por outro processo, que não toquei. Entrei como administrador em "Indicadores":

- 1440 claro: cartão "Rotas certas nos casos de avaliação", "29 de 33 (87,9%)", "10 de 10 casos de número na rota de número", "meta não atingida", 33 etiquetas, E11, E16, E21 e E22 em vermelho. O tooltip do E30 diz "E30: esperada forte, obtida forte".
- 1440 escuro, 390 claro e 390 escuro: o mesmo texto, sem rolagem horizontal (`scrollWidth` 375 em 390).
- Console: só os dois 401 de `/api/sessao` antes do login.

Não precisei de stub, e nenhum dado foi gravado fora do banco descartável.

## Problems

### M1. O E30 não reproduz a falha de 29/11 e passaria sem o conserto dela (médio)

A falha registrada no problema 1 de `.specs/features/nucleo-switch/review.md` está no caminho do cache de anexo da API. Com o texto fora da memória, a pergunta e o PDF chegavam a `decide` como uma mensagem só, com `attachment=None`. O conserto, no `cd480cc`, mexeu em `switch/api.py`: tirou o prazo de 120 s do `AttachmentCache`. O E30 passa o anexo separado para `decide`, pelo `run_casos`, e nunca passa pelo cache. Quem faz o E30 dar "forte" é `if attachment: return False` em `_is_simple`, que existe desde `1d9ce22`, antes da falha. Desfazer o conserto de 29/11 deixaria o E30 verde. Hoje quem protege esse caminho é `tests/test_api.py::test_a_short_pdf_without_a_keyword_stays_strong_after_the_upload` (linha 334).

Na linha do E30 em "Registro de falhas observadas" (`docs/04-painel-de-evals.md`), a coluna Reteste diz "14/12/2026, na forte". Lida assim, parece que o caso testou de novo o conserto, e não testou. O formato do E30 vem do critério 4 do plano, então a falha está no plano, não no build. Mesmo assim, a banca pode contar o E30 entre os 11 "de falha observada" e perguntar o que ele pega.

Correção sugerida, sem mudar a contagem: dizer na `origem` do E30, ou no Reteste, que o caso confere a regra de `decide` (anexo nunca vai para a simples) e que o caminho do cache é coberto pelo teste da API citado acima. Outra saída: um teste que rode o E30 pela API com o cache vazio.

### P1. O build não deixou registro no STATE nem no plano (pequeno)

Pelo `CLAUDE.md` ("Fim da sessão"), o que mudou de estado fica escrito no `plan.md`, no `review.md` ou no `STATE.md`. O `STATE.md` ganhou a AD-096 e a correção da AD-095, mas nenhum item numerado desta rodada. Faltam a suíte rodada e o resultado, o uso da tela "Indicadores" no browser (critério 9) e a origem da medição (cópia ou nova rodada). O `plan.md` não tem linha de build. A linha `**Review:** sent at 0d37e99` está só na árvore, sem commit. O passe de correção precisa fechar isso.

### P2. Dois critérios com conferência mais frouxa que o texto (pequeno)

- Critério 8: `test_every_document_shows_the_score_the_cases_give` procura "29 de 33" nos quatro documentos, mas não "10 de 10". Um "9 de 9" esquecido num documento passaria. Hoje os quatro dizem 10 de 10 (lido).
- Critério 23: "a conclusão do servidor vem dos picos" é conferida pela expressão "nos picos" em qualquer ponto do README. O texto de hoje atende ("é nos picos que a fila cresce. Por isso, ...").

### P3. Fora da rodada, na árvore (informativo)

O `.mcp.json` tem o servidor `stitch`, não commitado, com a chave por variável de ambiente e sem valor. Não é desta rodada e não deve entrar no commit do passe de correção sem decisão do autor. O `.specs/evaluations/revisao-sessao-20261213.md`, fonte desta rodada, também não está no git.

## O que conferi e está certo

- Contas refeitas por fora do teste: 838 (837,85 sobe), R$ 521,28 e R$ 1.662,48. Os números da medição batem com o JSON: média 367,8 → 368; mediana 19,7; de 5,8 a 77,57; 14,88 → 14,9; 5 juntos com 991 tokens, 46,5 s e lote de 66,7 s; 10 juntos com 3.273 tokens, 83,9 s, lote de 215,3 s e 15,21 tokens/s.
- Nenhum número da medição de 13/12 ficou em README, `docs/` ou STATE (`grep` de 226,7, 119,6, 110,9, 112,5, 14,7 s, 317, 35%, "em paralelo", "uns 15 s"). Também não sobrou "837", fora da nota histórica da AD-095.
- E30 a E33 batem com os problemas 1, 2 e 4 da revisão do núcleo: mesmas frases, mesmo anexo, mesma data.
- Termos da origem (lista do `CLAUDE.local.md`) no diff da rodada: nenhum.
- Fora do escopo, como o plano diz: `docs/06-case.pdf`, CHANGELOG, tag e `main` intocados.

## Suíte

`python -m pytest` na raiz, com `SWITCH_DB_PATH` apontando para um arquivo descartável no scratchpad, em `0d37e99` com a árvore desta revisão: 1188 passando, 2 avisos de depreciação, 6min26s. Os servidores que subi (API na 8000, Vite na 5185) foram parados e o browser foi fechado. As capturas que tirei estão em `.playwright-mcp/`, ignorada pelo git: `rev-ind-1440-claro.png` e `rev-ind-390-escuro.png`.
