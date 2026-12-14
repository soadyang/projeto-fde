# Revisão: pontos-abertos-20261214

Revisor: subagente novo, que não escreveu a mudança. Base `3472400` (plano aprovado), revisado até `33270a8` (S1 `865288d`, S2 `7becada`, S3 `67b273b`, registro `33270a8`). Fora dos commits há o `.mcp.json` modificado e o `.specs/evaluations/revisao-sessao-20261213.md` sem commit. Nenhum dos dois é desta rodada (achado 6).

## Veredito

**S1 a S3 aprovadas, sem achado que bloqueie. O pedido ainda não está cumprido inteiro: falta a S4.** Os critérios 1 a 32 estão cumpridos. Rodei a suíte, usei as telas no app compilado e medi os tempos. Para as regras novas, usei mutação numa cópia descartável. O ponto 1 do pedido e a medida no 8001 do ponto 2 são a S4: as telas do 8000 e do 8001 usadas no navegador, com o autor digitando a senha. Pelo plano, a S4 vem depois do passe de correção e dos atos 2 a 6, que esperam o sim do autor. Até lá, o ponto 1 está aberto como estava em 14/12. Os achados abaixo são baixos ou só informativos.

## O que foi rodado

Tudo ficou em `C:\Users\Yang Oliveira\AppData\Local\Temp\claude\s\916111501517\scratchpad\rev\`. Não toquei em contêiner, em `data/`, em `data-exemplo/`, no `.env` nem na worktree `../chat-switch-aulao`, e não fiz commit nem push. O `npm run build` reescreveu o `web/dist`, que está no `.gitignore`.

- `python -m pytest` na raiz, com `SWITCH_DB_PATH` num arquivo temporário: **1324 passed**, 2 warnings de dependência, em 10 min 38 s.
- `npm run build` no `web/` (sem erro de tipo) e o `switch` na porta 8051 com `SWITCH_EXEMPLO=1 SWITCH_DEMO=1`, senha sintética, banco gerado no dia (14/12/2026) em pasta temporária e uma cópia do `web/dist`. O servidor foi parado no fim.
- API com `curl` e um script em Python, como a administradora: tamanho, tempo e o cruzamento dos totais de `registros`, `uso` e `indicadores` em 2026-12, 2026-11, 2026-10 e 2025-12.
- Navegador: o MCP `playwright` não foi usado. Usei um Chromium isolado (`chromium-1243`, `playwright-core` instalado no scratchpad), headless, a 1440 × 900 e a 390 × 844, no claro e no escuro. Para chegar a um estado que o banco não tem, **interceptei a resposta no navegador** (`page.route`): atraso de 1,5 s na página 2 e de 2,5 s na página 3, `500` sintético na página 4, e a reescrita de `events=0` para o pedido sem o parâmetro, na comparação de "Uso" e "Limites". O banco do app não mudou.
- Mutação numa cópia por `git archive` (apagada no fim), rodando só os testes que cobrem cada regra (ver "Os testes").
- As medidas de tempo do navegador rodaram junto com a suíte, que ocupava a máquina. Elas tendem a ser piores do que seriam numa máquina parada.

## O pedido, frase por frase

| Frase do pedido | Onde está | Resultado |
| --- | --- | --- |
| Ponto 1: usar no navegador Uso, Registros, Indicadores, a lista de conversas e a entrada nova do 8000 e do 8001 | S4 (critérios 35 a 44) | **não feito**. Pelo plano vem depois do passe de correção, com o autor. O STATE 137 diz isso |
| Ponto 2: Registros de um mês passado inteiro em até 2 s | S1 e S3 | feito na máquina e no ensaio em contêiner (STATE 137). Medi de novo na máquina, até 1,41 s. O 8001 fica para a S4 |
| Ponto 3a: a conversa não pula de assunto | S2 | feito. Uma conversa, um tema (ver achado 3 sobre o que é "continuação") |
| Ponto 3b: saída forte perto de 800 | S2 | feito. Média de 750 a 850 nos três últimos meses, nas duas datas |
| "Paginar no servidor": página de linhas, totais do mês à parte, a tabela pede a próxima página, os totais batem | S1 | feito. Ver critérios 1 a 16 |
| "Um assunto por conversa": tema do setor, continuações do tema, volume e rotas nas faixas | S2 | feito |
| "Baixar para uns 800": custo do mês de US$ 100 a 250 | S2 | feito. No banco de 14/12, US$ 121,04 em novembro e US$ 123,25 em outubro (API) |
| "Três telas, local e 8001": Uso sem a lista na tela nova, a página antiga com a lista | S3 | feito. `api.uso` sempre manda `events=0`; `_usage` sem o parâmetro devolve a lista |
| "Só na API": a tela não ganha número; a API traz turnos, tokens e custo; um teste confere com Uso e Indicadores; no navegador, os turnos entre as três telas | S1 e S3 | feito, com uma ressalva sobre "Indicadores" (achado 1) |
| "8 temas, 3 aberturas": 24 títulos por setor, continuações com resposta própria, de 5 a 15 turnos | S2 | feito |
| "Você entra duas vezes" no 8000 | S4 | não feito (é a S4) |

## Critérios, um a um

| # | Resultado | Prova |
| --- | --- | --- |
| 1 | ok | `test_a_page_is_20_rows_in_todays_order_with_page_size_and_total`, `test_the_pages_one_after_the_other_are_the_list_without_page_with_the_swaps_in_place`, `test_a_whole_month_of_the_example_in_pages`. No 8051, novembro: `page=1` traz 20 linhas, `total` 7.764, igual a `summary.total` |
| 2 | ok | `test_without_page_the_body_has_no_new_key`, e os testes antigos de `registros` passam sem mudar (o diff de `tests/` só toca o `test_exemplo_volume.py` na faixa da saída, que o critério 23 manda trocar) |
| 3 | ok | teste parametrizado com `0`, `-1`, `abc`, `1.5`, vazio, ` 1` e `1e2`. No 8051, `page=0` dá `422` |
| 4 | ok | `test_total_counts_after_the_cuts_and_por_dia_is_of_the_whole_filtered_list`, `test_total_follows_type_model_and_person`, `test_route_forte_page_2_of_the_example` |
| 5 | ok | `test_totais_have_the_shape_of_company...`, `test_type_route_and_model_do_not_change_totais_but_the_person_does`, `test_totais_of_the_colaborador_are_only_hers`, `test_totais_carry_the_real_when_there_is_a_rate` |
| 6 | ok | `test_usage_records_with_page_and_indicators_agree` (três meses), `test_the_cost_of_all_pages_is_totais`. No 8051 (banco de 14/12), custo e turnos por rota iguais em `registros.totais`, `uso.company` e na soma de `custo_pessoa`, nos meses 2026-12, 2026-11, 2026-10 e 2025-12 |
| 7 | ok | `test_the_pages_of_gestor_and_colaborador_stay_in_their_reach_without_swaps` e `test_the_example_pages_of_gestor_and_colaborador_stay_in_reach` |
| 8 | ok | `test_page_1_of_a_whole_month_is_under_100_kb`. No 8051, a página 1 de novembro tem 30.588 bytes (a lista inteira tem 5.670.704) |
| 9 | ok | no navegador, a tela pede `/api/registros?page=1` ao abrir; em novembro o rodapé mostra "7764 registros", igual ao `total`, e as 20 linhas têm os mesmos `id` da API |
| 10 | ok | página 2 com 1,5 s de atraso: durante a espera, a tabela tem o `Spin` do antd, as 20 linhas de antes continuam na tela, sem `Skeleton`, e contagens, gráfico, filtros e paginação ficam no lugar. Depois vêm as linhas certas da página 2. Com o teclado: Tab do item ativo leva a "Página 3", e Enter pede `month=2026-11&page=3`; o foco continua em "Página 3" |
| 11 | ok | da página 3: rota, tipo e mês pedem `page=1`; "Atualizar", a busca por pessoa e "Limpar filtros" voltam à página 1 |
| 12 | ok | página 3 atrasada em 2,5 s e, antes de ela voltar, um clique na 5: fica ativa a 5, com as linhas da 5 |
| 13 | ok | `500` sintético na página 4: o erro aparece só no bloco da lista, com "Tentar de novo"; as contagens e o gráfico continuam (captura `c13-erro.png`). "Tentar de novo" pede `month=2026-11&page=4` e mostra as 20 linhas |
| 14 | ok | clique numa linha da página 3 abre "Detalhe do registro" com os campos daquela linha; Enter numa linha focada também abre |
| 15 | ok | "bloqueado por limite" com a rota "simples" mostra "Nenhum registro com este filtro." e "Limpar filtros"; o gestor do RH vê "Nenhum registro neste mês." |
| 16 | ok | 390 px, claro e escuro: as colunas Quando, Tipo e Custo e o botão de expandir em cada linha; a paginação ocupa 356 px, sem rolagem lateral (`scrollWidth` 390); o toque em "próxima" pede `page=2` |
| 17 | ok | AD-104 no STATE, que diz "Detalha a AD-044" |
| 18 | ok | `test_four_sectors_with_eight_themes...`, `test_each_question_has_an_answer_that_is_only_its_own`, `test_the_24_openings_of_a_sector_differ_in_the_first_60_characters` |
| 19 | ok | `test_every_conversation_is_one_theme_of_its_sector_in_order_without_repeats`, `test_the_review_case_does_not_mix_topics`, `test_situation_conversations_of_this_month_also_keep_one_theme`. Olhei uma conversa do Jurídico no banco de 14/12: 14 turnos sobre privacidade de dados, do começo ao fim |
| 20 | ok | `test_cpf_or_cnpj_only_in_the_last_turn_and_as_a_closing_of_the_theme` |
| 21 | ok | `test_attachments_are_the_pdfs_the_theme_declares` e o teste antigo dos 5% (`test_exemplo_conteudo.py:124`) |
| 22 | ok | `test_each_sector_shows_at_least_20_different_titles` |
| 23 | ok | `test_the_strong_output_is_near_800_and_the_bands_hold_on_30_11`, `test_the_strong_case_a_bank_generated_on_15_12`, e a faixa trocada em `test_exemplo_volume.py` |
| 24 | ok | os mesmos dois testes (custo, forte, turnos por dia útil, de 5 a 15 turnos no mesmo dia, até 60 conversas) |
| 25 | ok | a suíte passa, e nenhum teste antigo mudou além da faixa do critério 23. As duas falhas antigas que o build achou foram resolvidas no gerador, não no teste. Ver achado 2 |
| 26 | ok | teste antigo `test_exemplo_conteudo.py:212`. No navegador, a lista de conversas da Larissa (Financeiro) abriu em até 1,72 s, com "Dados de exemplo: só leitura." |
| 27 | ok | `test_the_docstring_and_the_changelog_say_one_theme_and_one_page_at_a_time`; li o docstring e a linha do CHANGELOG |
| 28 | ok | `tests/test_uso_sem_eventos.py`, nos três perfis e com seis valores inválidos. No 8051, novembro com `events=0`: 32.600 bytes; sem o parâmetro: 4.438.345 |
| 29 | ok | no navegador, "Uso" pede `/api/uso?events=0` e "Limites" também. Com o pedido reescrito para ir sem `events=0`, o texto das duas telas sai igual, caractere por caractere, para a administradora, o gestor do Financeiro e a colaboradora. "Limites" não abre para a colaboradora: não fez pedido |
| 30 | ok | `test_the_three_screens_of_a_whole_month_answer_in_under_2_seconds`. No 8051, sem cache: registros `page=1` 0,50 s, uso `events=0` 0,42 s, indicadores 0,45 s |
| 31 | ok | refeito por mim no 8051, a 1440 px, três medidas, vale a pior. Contei do gesto até a resposta e até não haver `Skeleton` nem `Spin`. Registros: mês novembro 1,41 s, página 2 1,23 s, uma página do meio (`•••`, página 6) 0,86 s, última 0,77 s, rota forte 1,14 s. Uso: mês novembro 1,43 s, Semana 1,44 s, Mês 1,14 s, Ano 1,76 s. Indicadores: abrir pelo menu 1,60 s, Dia 0,29 s, Semana 0,58 s, Mês 1,53 s, Ano 1,54 s. Lista de conversas: 1,72 s |
| 32 | ok para "Uso" e "Registros"; "Indicadores" não tem turnos | novembro: "Turnos 7.764" em Registros e número 261 + simples 3629 + forte 3874 = 7.764 em Uso. Mês corrente: 3.503 nas duas (API). Ver achado 1 |
| 33 | não acionado | nenhum gesto passou de 2 s |
| 34 | ok segundo o STATE 137 | não refiz: o ensaio foi removido e o ato 1 era do build. O STATE registra a imagem, a porta, o banco e a remoção |
| 35 a 44 | **não feito** | S4, depois do passe de correção |

## Achados

### 1. Baixo: "Indicadores" não mostra o número de turnos, e o plano diz que mostra

O critério 32 e a decisão do autor ("No navegador, confere-se o número de turnos entre as três telas, como hoje") pedem o mesmo número de turnos em "Uso", "Registros" e "Indicadores". "Indicadores" mostra custo por pessoa, pessoas ativas ("32 de 39, com ao menos um turno no mês"), custo por turno e o cartão de CPF. A única contagem de turnos ali é "3189 de 3189 turnos com CPF ou CNPJ formatado ficaram na máquina", que não é o total do mês. O build viu isso e conferiu o custo do mês corrente nas três telas (US$ 54,317415), segundo o STATE 137. Pela API o custo bate, e eu conferi em quatro meses. A diferença não está escrita no plano: a seção "Differences from the source" diz "None", e a linha `Settled mid-build` também. A revisão da rodada anterior diz que os turnos batiam "em Uso, Registros e Indicadores", o que pode ter levado o plano a escrever "como hoje". O que fazer: anotar no `plan.md`, no passe de correção, que em "Indicadores" o número conferido é o custo, e conferir assim de novo no 8001 (critério 39).

### 2. Baixo: uma regra nova do gerador decidida no meio do build, sem lugar no plano

Dois pontos do gerador entraram no build e estão só na AD-105 e no STATE 137. Primeiro, todo dia útil de um mês com uso ganha ao menos uma conversa (`switch/exemplo.py`: `if util and len(g.conversas) == antes: conversa_no_dia(rnd.choice(usam), dia)`). Segundo, `DUAS_CONVERSAS` foi de 0,2 para 0,65. O segundo o plano delegou ("o volume sobe"). O primeiro é regra nova: ela faz passar um teste antigo (critério antigo 5) que o conteúdo novo quebrou num dia de fevereiro de 2025. O critério 25 é cumprido, porque o teste não mudou, e a AD registra a regra. Mas a linha `**Settled mid-build:** none` do plano não está mais certa. A pessoa sorteada para o dia vazio pode ser qualquer uma de `usam`, inclusive a desativada antes de ela ser desativada, o que é coerente com o resto do gerador. O que fazer: anotar no `plan.md`.

### 3. Baixo, de produto: "continuação" é uma pergunta do tema, não uma resposta ao turno anterior

Toda conversa fica num tema só, como os critérios 18 e 19 pedem e os testes provam. Mas as continuações de um tema são perguntas soltas do mesmo assunto, sorteadas e postas na ordem em que o tema as escreve. Uma não retoma a resposta da outra. Exemplo do banco de 14/12, Jurídico: "Um cliente pediu para ver todos os dados pessoais que temos dele. Como atendo?", depois "Por quanto tempo podemos guardar currículo de candidato não aprovado?", depois "Faça uma análise dos riscos de mandar a base de clientes para a agência de marketing." Lida na banca, a conversa é uma pessoa fazendo várias perguntas de privacidade, não um diálogo que avança. O plano aceita isso ("continuação ou fecho do mesmo tema"), e o autor pediu "perguntas de continuação desse tema". Fica para o autor decidir se basta. Não é defeito contra o plano.

### 4. Informativo: as telas não têm teste automático

Os critérios 9 a 16 e 29 (tela) não têm teste no repositório. O plano deixa a suíte de Playwright de fora. Só o uso no navegador os prova: o do build (STATE 137) e o desta revisão. Uma mudança futura em `Registros.tsx` pode quebrar a página 1 depois do filtro, ou a corrida da página 3 contra a 5, sem que a suíte acuse.

### 5. Informativo: as capturas citadas no pedido da revisão não existem

O pedido da revisão fala das capturas de design citadas pelo plano, em `.specs/features/pontos-abertos-20261214/captures/`. A pasta não existe, e o plano não cita captura: o `## Design` diz que nada novo entra na tela. Comparei com o `## Design`. O elemento focal "Turnos" continua: cartão amarelo no escuro, o maior número no claro. A paginação tem `showTotal`. O `Skeleton` aparece na primeira carga e no filtro, o `loading` da `Table` na troca de página, e o erro fica no bloco. A tela foi vista a 1440 e a 390 px, no claro e no escuro. As capturas desta revisão estão no scratchpad (`pw\*.png`), fora do repositório.

### 6. Fora da rodada: o que está sem commit

O `.mcp.json` modificado acrescenta um sexto servidor MCP remoto, `stitch` (`https://stitch.googleapis.com/mcp`, chave por `${env:STITCH_API_KEY}`, sem valor no arquivo). O `CLAUDE.md` lista cinco servidores e não fala dele. O `.specs/evaluations/revisao-sessao-20261213.md` é a revisão de outra sessão. Nenhum dos dois é desta rodada, e nenhum deve entrar no commit do passe de correção sem uma decisão à parte.

## Os testes: falham se a regra estiver errada?

Lidos todos os testes novos (`test_registros_pagina.py`, `test_uso_sem_eventos.py`, `test_exemplo_temas.py`, `test_exemplo_saida.py`) e a faixa trocada em `test_exemplo_volume.py`. Mutações numa cópia descartável, rodando só os testes da regra:

| Regra quebrada de propósito | Resultado |
| --- | --- |
| `totais` contado depois dos filtros de tipo, rota e modelo | 1 teste falha |
| página de 25 em vez de 20 | 2 falham |
| `page=0` aceito | 1 falha |
| `por_dia` tirado da página, não da lista filtrada inteira | 1 falha |
| `events=0` ignorado em `/api/uso` | 3 falham |
| abertura sorteada de qualquer tema do setor e continuações fora de ordem | 3 falham (tema e mistura) |
| saída forte sorteada de 900 a 1.300 | o teste de 30/11 falha |

Lidos e não mutados: `page` depois da última (`events` vazio com o mesmo `total`), alcance do gestor e do colaborador, ausência de troca de pessoa fora do administrador, CPF só no último turno, PDFs do tema, 20 títulos por setor, 24 aberturas diferentes nos primeiros 60 caracteres, custo de 100 a 250 e de 5 a 15 turnos. Cada um tem uma asserção direta sobre o critério e falharia se a regra mudasse. O critério 6 (custo igual em Uso, Registros e Indicadores) se prova pela API em três meses, e é a camada certa. Um limite: os testes de tempo (critério 30) medem no `TestClient`, sem a rede e o desenho da tela. O tempo de ponta a ponta só se prova no navegador (critério 31).

## O que falta para a rodada fechar

1. O passe de correção: anotar no `plan.md` os achados 1 e 2. O 3 é decisão do autor.
2. Os atos 2 a 6 da tabela do plano, cada um com o sim do autor.
3. A S4 (critérios 35 a 44), com os tempos do 8001. Se algum passar de 2 s, a rodada não fecha (critério 40).
