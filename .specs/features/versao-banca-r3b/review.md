# Revisão: versão da banca, R3b (S1 a S6)

Revisão de 10/12/2026, subagente novo do Opus 5.5, sobre os commits `e91c5ff..cd034be` do branch `r3b` (tudo depois de `32faa08`) e o `plan.md` com a linha **Review** ainda sem commit. Nada no código, no git, no banco das duas cópias de pé nem fora do repositório foi alterado por esta revisão.

## Veredito

**Aprovado com correções.** Os 51 critérios estão construídos, menos três partes que dependem da R3a e esperam o rebase da AD-072 (item 3). A suíte passa, o front compila, e as telas funcionam no browser nos dois produtos. Os itens 1 e 2 pedem o passe de correção, ou uma decisão do autor: no produto de exemplo, um GET grava evento no banco de exemplo, e a busca do chat é recusada como se fosse escrita. Os itens 3 a 5 são de registro e de plano. Os itens 6 a 14 são menores e ficam a critério do autor.

## O que foi rodado

- `python -m pytest` na raiz da worktree: **862 passed**, 2 warnings, em 258 s.
- `npm run typecheck` em `web/`: passou. `vite build` com `--outDir` numa pasta temporária, para não reescrever o `web/dist` que as cópias servem: passou. Os nomes dos arquivos gerados são os mesmos do `web/dist` servido (`index-BypJfxcQ.js`, `GraficoG2-BUZHvrpf.js`), então as cópias servem o código de `cd034be`. O `@ant-design/charts` sai num pedaço à parte (`GraficoG2`, 1,47 MB), como pede a porta 1.
- Browser (MCP `playwright`) em `http://127.0.0.1:8011` (exemplo) e `http://127.0.0.1:8010` (medido, banco descartável com turnos sintéticos), a 1440×900 e 390×844, escuro e claro. Pessoas: Renata Campos (administradora do exemplo), Otávio Reis (gestor), Beatriz Rocha e Leonardo Assis (colaboradores) no exemplo; `admin@` e `ana@` no medido. Entrar, sair e trocar de pessoa foram os únicos pedidos que gravaram algo nas cópias (sessões). Uma tentativa de salvar o teto do Comercial no exemplo foi recusada pelo `switch` com 403 e não gravou nada.
- Estados que os dados não têm, simulados com `page.route` no browser: falha de `GET /api/uso/serie` (500) e demora de 4 s em `GET /api/uso/serie` e `GET /api/uso/ranking`.
- Efeitos de GET no modo exemplo: medidos num banco de exemplo descartável, gerado por `exemplo.gerar` numa pasta temporária e aberto por `TestClient`, com `PYTHONPATH` na worktree. As cópias de pé não foram usadas para isso.
- Capturas: a pasta `.specs/features/versao-banca-r3b/captures/` não existe, e o plano diz "nenhuma captura veio com o pedido" (Differences from the source). Não houve captura a comparar. Conferi as telas contra a seção Design do plano e o Gate de estados: elemento focal, carregando, vazio, erro por bloco, claro e escuro, 1440 e 390.
- Lido sem rodar: o pedido frase a frase, as respostas 3, 5, 12, 13, 14, 15, 16 e 21, o diff inteiro, os cinco arquivos de teste novos e os dois que mudaram.

## Problemas

### 1. No produto de exemplo, um GET grava evento no banco de exemplo. Médio

A recusa da porta 4 olha só o método (`POST`, `PUT`, `DELETE`, `PATCH`, em `switch/api.py`, `so_leitura`). Cinco rotas GET gravam `access_denied` quando o perfil não pode vê-las (`_chatter`, `_deny`, `_own`), e no exemplo elas continuam gravando. Num banco de exemplo descartável, como administradora, `GET /api/conversas`, `/api/inicio`, `/api/equipe`, `/api/equipe/conversas/1` e `/api/conta` responderam 403 com a frase de cada rota, e a contagem de `usage_events` foi de 1057 para 1062. O banco de exemplo muda com o uso, e a contagem "Entradas recusadas" de "Registros" cresce.

Isso contraria o Problem do plano ("sem aceitar escrita"), a linha da Surface "Toda rota que grava… 403 no exemplo" e o "sem gravar evento" do critério 19. O teste `test_every_write_route_is_refused_except_enter_leave_and_swap` não pega o caso, porque percorre só os métodos de escrita. Pela tela, nenhum caminho comum chama essas rotas com o perfil errado: o menu esconde as telas. O problema aparece a quem digita o endereço ou chama a API.

Evidência: `switch/api.py`, `so_leitura`, `_chatter`, `_deny`, `_own`. A sonda está descrita em "O que foi rodado".

### 2. A busca do chat é recusada no exemplo. Médio, decisão do autor

`POST /api/pesquisa` só lê: não grava texto, evento nem `updated_at` (comentário da rota, critério 12 de outra rodada). No exemplo ela cai na recusa da porta 4. Na tela, como Beatriz, digitar "reembolso" na busca do chat mostra "Não foi possível carregar. Dados de exemplo: só leitura." (`.playwright-mcp/r3b-ex-chat-busca.png`). O build seguiu o texto do plano: a porta 4 só livra entrar, sair e trocar. A resposta 12 do autor, porém, diz "entrar, trocar de pessoa e ver as telas funcionam", e buscar nas próprias conversas é ver. É um furo do plano, não do build. Ou a busca entra na lista livre, com teste, ou o autor confirma a recusa e ela fica escrita.

Evidência: `switch/api.py`, `ESCRITA_LIVRE`; `POST /api/pesquisa` respondeu 403 `{"detail": "Dados de exemplo: só leitura."}` no banco descartável.

### 3. Três partes de critério esperam o rebase, e `Settled mid-build` diz "none". Médio, de registro

Como manda a AD-072, a R3b foi construída num branch sem a R3a. Três partes dependem dela e não estão feitas:

- critério 34: o tipo "troca de pessoa" em `por_dia`, só para o administrador. Hoje vêm os quatro tipos para todos (`test_without_the_person_swap_table_only_the_four_types_come`);
- critério 42: o avatar do ranking são iniciais num `Avatar` do antd, com `pessoa.avatar` sempre `null`;
- critério 16, "primeiro acesso pendente": o teste só prova que Leonardo Assis não tem evento em três meses (`test_a_person_who_never_used_it`). A marca é da R3a e não pode ser conferida aqui.

O build escreveu as duas primeiras nas portas 7 e 8 do plano, e reescreveu a leitura do critério 45 (item 4). A linha `**Settled mid-build:**` continua "none", e o `.specs/STATE.md` não ganhou item desta rodada (o último é o 98). O CLAUDE.md, em "Fim da sessão", pede que o que ficou sem verificar seja nomeado lá. Depois do rebase, essas três partes precisam ser construídas ou conferidas, com a suíte rodada de novo.

Evidência: `git diff 32faa08..HEAD -- .specs/` mostra só o `plan.md`; `switch/ranking.py`, linha `"avatar": None`; `switch/api.py`, `registros_por_dia(..., SUMMARY_TYPES)`.

### 4. O critério 45 é impossível como escrito, e foi relido sem o autor. Baixo, decisão do autor

O critério 45 pede "as 40 pessoas fictícias" no ranking. O critério 38 pede uma linha só por pessoa com turno, a administradora não tem chat, e o critério 16 pede uma pessoa sem nenhum rastro. Então 40 não cabe. O build mostra quem tem turno no mês: 27 linhas em dezembro, para a administradora, com rolagem dentro do bloco (a área de 640 px rola, conferido no browser). A leitura é razoável, mas muda um critério aprovado. Deve ir para `Settled mid-build` com o sim do autor.

### 5. O teste do critério 26 não pega uma chave que chega por `env_file`. Baixo

`test_compose_has_the_example_service_without_data_and_without_the_gateway_key` procura `LITELLM_API_KEY` e `GEMINI` no texto do bloco. Um `env_file: .env` no serviço `switch-exemplo` levaria a chave e o teste continuaria passando. Hoje nenhum serviço usa `env_file`, então o Compose está certo. O teste afirma menos que o critério.

### 6. O vazio de "Uso no tempo" tem um vão grande entre o ícone e a frase. Baixo, visual

O `Empty` usa o ícone de 32 px dentro da caixa padrão de imagem do antd, que é mais alta. A frase "Nenhum uso neste período." fica uns 90 px abaixo do ícone (`.playwright-mcp/r3b-ex-uso-vazio.png`, Leonardo Assis). O ranking resolve o mesmo caso com `styles={{ image: { height: "auto" } }}`.

### 7. Se a primeira carga da série falha, o seletor de período some. Baixo

`periodos` vem da resposta. Com `GET /api/uso/serie` em 500 na primeira carga, o bloco mostra o erro e o "Tentar de novo", mas só o alternador Tokens e Custo fica de pé (`.playwright-mcp/r3b-ex-uso-erro.png`). O mesmo vale para "No tempo" de "Indicadores". O erro continua por bloco, como pede o critério 10.

### 8. No medido, a meta de custo achata as duas linhas. Baixo, visual

Em "Indicadores", período "Mês", a meta (R$ 54,00) fixa a escala, e a média e a mais cara, de centavos, viram uma reta no zero (`.playwright-mcp/r3b-med-ind-mes.png`). O elemento focal do Design, "a linha a mais cara contra a meta", não se lê. Os números estão certos: a série e o cartão do mês batem (a mais cara R$ 0,131404 = US$ 0,024334; meta US$ 10). É matéria do Gate do `DESIGN.md`.

### 9. Ranking a 390 px. Baixo, visual

A lista rola dentro de uma área de 640 px que, por sua vez, fica dentro da página que rola. A 390 px isso vira duas rolagens quase do mesmo tamanho, e os nomes cortam em cerca de oito letras ("Hugo Fre…") (`.playwright-mcp/r3b-ex-390-rank.png`). A coluna "Por rota" sai e volta na linha aberta, como o código pretende.

### 10. A faixa faz a tela de entrada rolar. Baixo, visual

No exemplo, o `padding-top` da faixa soma à altura de 100% da entrada, e aparece barra de rolagem a 1440×900 (`.playwright-mcp/r3b-ex-entrada.png`).

### 11. O gerador pode escrever turno no futuro do dia em que roda. Baixo

`_momento` sorteia a hora entre 8h e 18h em qualquer dia até `hoje`, inclusive o próprio `hoje`. Gerado às 9h, o banco pode ter turno às 17h do mesmo dia. A suposição do plano é "gera até o dia da geração", então passa, mas o registro mostraria um evento que ainda não aconteceu.

### 12. Em "Uso no tempo", o eixo do custo não tem unidade. Baixo

"No tempo" de "Indicadores" passa `yNome` ("R$" ou "US$"). "Uso no tempo" não passa, e com "Custo" o eixo mostra só 0 a 2 (`.playwright-mcp/r3b-ex-uso-mes-hover.png`). A dica traz a moeda, então o critério 9 está cumprido.

### 13. O front soma os totais da frase do leitor de tela de "Registros". Observação

`PorDiaBloco` monta "Total do mês: turno, 109; …" com `reduce` sobre `por_dia`. O critério 11 vale só para a série de "Uso", mas a Shape diz que "o front só entrega os pontos ao gráfico". Os números batem com as contagens da tela.

### 14. No escuro, o amarelo do gráfico do registro é "bloqueado por limite". Observação

O cartão focal "Turnos" é amarelo no escuro, e no gráfico ao lado o amarelo é "bloqueado por limite", enquanto "turno" é branco (`.playwright-mcp/r3b-ex-reg.png`). É o tom do ícone de cada contagem, então o critério 35 está cumprido ao pé da letra. A leitura cruzada pode confundir.

## O pedido, frase a frase

| Frase do pedido | O que foi construído | Estado |
| --- | --- | --- |
| "séries em Uso e Indicadores" | "Uso no tempo" nas abas Resumo dos três perfis; "No tempo" no Painel de "Indicadores" | feito; usado no browser |
| "gráfico do registro" | "Eventos por dia" acima da tabela, do mesmo pedido | feito; a troca de pessoa espera o rebase (item 3) |
| "ranking por rota e motivo" | aba "Ranking" de "Uso", `#/ranking` | feito; avatar espera o rebase |
| "produto com dados de exemplo aberto à parte (AD-063)" | serviço `switch-exemplo` na porta 8001, `SWITCH_EXEMPLO=1`, outro banco | feito; o Compose não foi subido (fora de escopo do plano) |
| "como o produto com dados de exemplo é aberto, de onde vêm os dados fictícios e como a marca chega a toda tela, sem tocar o banco medido (AD-056)" | gerador de semente fixa, `example_marker`, as duas paradas na subida, faixa fixa e título da aba | feito; itens 1 e 2 |
| "quais testes existentes mudam … e quais são novos" | `test_ajuda.py` (14 chaves) e `test_registros_resumo.py` (`por_dia`); cinco arquivos novos | feito. Os testes de `sessao`/`entrar` que o plano previa mudar não mudaram, porque nenhum fixa o conjunto de chaves; `exemplo` é afirmado em `test_exemplo.py` |
| "os documentos da banca que cada rodada obriga a atualizar" | README, `docs/02`, `docs/03`, glossário, CHANGELOG | feito |
| "As três rotas, o limite, o que o registro guarda e a frase de segurança não se reabrem. O registro já gravado não é reescrito." | nenhuma tabela, coluna ou linha nova no banco medido; `snapshot_between` só lê | cumprido, lido no diff |
| "Dado de pessoa e imagem em exemplo e teste são sintéticos." | 40 nomes inventados em `@empresa.ficticia`; teste confere que nenhuma palavra repete o elenco medido | cumprido |
| "Nada versionado cita empresa, cliente ou projeto de terceiros…" | busca pelos termos da origem no diff inteiro | nada achado |
| "Plano de tela traz as seções Design e Sources, com cada componente e prop conferidos nos tipos instalados" | tabela de props do `@ant-design/charts` 2.6.7 em Sources, com arquivo e linha | feito |
| "Commit em pt-BR, passado pela humanizer, com push no main (AD-040)" | seis commits em pt-BR, autor com o e-mail do memory; o push foi para `origin/r3b`, como a AD-072 manda | cumprido conforme a AD-072; a humanizer não dá para verificar daqui |

## Critérios

| # | Estado | Prova |
| --- | --- | --- |
| 1 | ok | `test_serie_uso.py`, janelas e 422; no browser, Dia (31), Semana (12, 21/09 a 13/12), Mês (12), Ano (2026) |
| 2 | ok | `test_only_turns_count`, `test_a_turn_belongs_to_the_day_written_in_created_at`, `test_day_series_of_a_month_sums_to_what_uso_shows` em cinco perfis |
| 3 | ok | testes do colaborador e do gestor |
| 4 | ok | dois testes de moeda; tela em R$ com cotação |
| 5 | ok | `test_window_without_turns_is_empty_with_zero_points` |
| 6 | ok | browser: barras empilhadas, cores da rota, abre em Dia e Tokens |
| 7 | ok | browser: trocar período e medida não recarrega o resto; trocar o mês (Ana, medido) muda a janela para "Novembro de 2026, por dia" |
| 8 | ok, item 6 | browser, Leonardo Assis |
| 9 | ok | mouse e teclado: Tab, setas e Esc abriram e fecharam a dica "02/12, Rota número 621 tokens…"; `aria-label` com o total por rota |
| 10 | ok, item 7 | `Skeleton` na altura do gráfico; erro só no bloco, os outros cartões de pé |
| 11 | ok | `tokens_label`, `custo_label` e `resumo_*` vêm do `switch` |
| 12 | ok | `test_starting_on_a_missing_file…`, `…empty_file…`, `test_starting_again_generates_and_changes_nothing` (depois da primeira subida, que grava as senhas) |
| 13 | ok | dois testes de parada, com a cópia byte a byte igual |
| 14 | ok | `test_two_generations_on_the_same_day_have_the_same_rows` |
| 15 | ok | dois testes; 1 admin, 5 gestores, 34 colaboradores |
| 16 | ok, menos a marca de pendente (item 3) | sete testes, pela API, no perfil que vê cada situação |
| 17 | ok | `test_each_turn_costs_what_the_price_table_says` |
| 18 | ok | `test_conversation_text_is_short_fiction_with_the_dummy_cpf` |
| 19 | ok para os métodos de escrita; ver itens 1 e 2 | teste percorre as rotas do app; na tela, o teto recusado mostrou a frase no bloco |
| 20 | ok | dois testes; `GET /api/ambiente` nas duas cópias |
| 21 | ok | teste; no browser, menu do exemplo sem "Simulador", e no medido as abas são Painel e Simulador |
| 22 | ok | dois testes |
| 23 | ok | browser: faixa na entrada e em toda tela, título "Dados de exemplo · Chat corporativo com switch"; item 10 |
| 24 | ok | chat: campo, anexo e Enviar desligados, com a frase; teto: a frase embaixo do campo |
| 25 | ok | medido sem faixa e com o título de sempre; nenhuma ligação para 8001 em `web/src` nem em `switch/` |
| 26 | ok, item 5 | dois testes |
| 27 | ok | `test_average_is_over_who_used_and_the_most_expensive_is_the_top` com 0,30, 0,10 e 0,20 |
| 28 | ok | testes do total e das metas; no medido, meta R$ 54,00 e 6 só em Mês |
| 29 | ok | teste compara o 403 com o do painel |
| 30 | ok, item 8 | browser: duas linhas, colunas, tracejado "meta" nos dois gráficos |
| 31 | ok | código igual ao de "Uso"; erro simulado só no bloco de "Uso" |
| 32 | ok | browser: nota "O que foi medido está no produto da demonstração.", sem os três cartões |
| 33 | ok | `test_sum_per_type_equals_the_rows_of_that_type_in_the_same_response` e os três filtros |
| 34 | parcial (item 3) | alcance testado; a troca de pessoa não existe no branch |
| 35 | ok, item 14 | browser |
| 36 | ok | browser: filtro "anexo recusado" fez um pedido só, gráfico e tabela juntos (1 linha) |
| 37 | ok | browser, Janeiro de 2026: sem gráfico, com o vazio de hoje; `test_items_carry_no_conversation_text` |
| 38 | ok | testes |
| 39 | ok | Ana 5, Bruno 5, Carla 9 → 1, 2, 3; empate pelo e-mail |
| 40 | ok | três e dois motivos, soma igual ao total |
| 41 | ok | colaborador sem posição; gestor conta só os turnos do setor |
| 42 | parcial (item 3) | browser: posição em `Badge`, nome, total, rotas com ícone e cor, motivos ao abrir |
| 43 | ok | browser: vazio de Leonardo, `Skeleton` de lista com a demora simulada |
| 44 | ok | `test_ajuda.py` com 14 chaves; `#/ranking` abre "Uso" na aba |
| 45 | relido (item 4) | 27 linhas, rolagem no bloco |
| 46 | ok | README, "Como rodar" |
| 47 | ok | README, `docs/03`, glossário |
| 48 | ok | `docs/02`: "Evolução no tempo" saiu do Fora de escopo, a frase do banco medido ficou |
| 49 | sem verificação automática | não há trava no build. Procurei números do exemplo (159.185, R$ 9,8…, 27 de 39) em README e `docs/` e não achei |
| 50 | não se aplica | `docs/06-case.md` não mudou |
| 51 | ok | busca pelos termos da origem no diff: nada |

## Cada regra e o teste que a guarda

- Janela de cada período (porta 9): os testes fixam a primeira e a última chave, o número de períodos e a segunda-feira da semana. Uma janela de 11 semanas, de domingo a sábado, ou de meses fora de `meses.py` faria o teste falhar.
- Soma por rota igual a `GET /api/uso`: o teste compara tokens, custo em dólar e turnos por rota em cinco perfis. Uma soma que entrasse com bloqueio, outro mês ou outro setor falharia. A igualdade do custo em real não é testada; o arredondamento por ponto poderia, em tese, divergir do total do mês na sexta casa.
- Média de quem usou e a mais cara: o exemplo do critério 27 e o da pessoa com dois turnos pegam média sobre todos, ou contagem por turno.
- Ativas e total: comparados com o cartão do mês, e com a desativada que só conta onde usou.
- Metas só em Mês e só no medido: testadas nos quatro períodos e no exemplo.
- Contagem por dia e por tipo: a soma por tipo é comparada às linhas da tabela no mesmo pedido, com cada filtro. Como `por_dia` é contado da própria lista, o teste pega um filtro que esqueça o gráfico.
- Ordem do ranking: o exemplo Ana, Bruno e Carla pega ordem por nome antes do total e posição repetida no empate; o teste do e-mail pega o segundo desempate.
- O que o exemplo recusa: o teste deriva as rotas de escrita do próprio app, então uma rota nova de escrita aberta falharia. Não pega GET que grava (item 1).
- O que o exemplo esconde: Simulador (403), páginas da V1 (404) e cartões da medição (só dois ids). Um cartão da medição a mais falharia.
- As duas paradas da subida: com o banco byte a byte igual. Um `preparar` que gravasse antes de conferir falharia.

## Fora desta revisão

- O Compose não foi subido, nem o `data-exemplo/` criado. O plano deixa isso para um sim do autor.
- Firefox, WebKit e leitor de tela não foram usados.
- A humanizer nos commits e nos textos da S6 não dá para conferir daqui.

## Passe de correção

Feito pelo construtor, depois desta revisão, num commit só.

- Corrigidos: 1, 5, 6, 7, 9 e 12. O item 1 tem teste que falhava antes (o banco de exemplo ganhava 5 eventos) e passa depois; outro teste confirma que o produto medido continua gravando a leitura recusada.
- Não corrigidos, para o autor: 2 (liberar `POST /api/pesquisa` no exemplo mudaria a regra da porta 4, que só libera entrar, sair e trocar) e 4 (o critério 45 pede as 40 pessoas, e o critério 38 pede só quem tem turno; a tela segue o 38).
- Não corrigidos, de propósito: 8 (a meta de R$ 54 é o número medido; esconder a linha da meta para as outras ficarem altas mudaria o que o gráfico diz), 10 (a tela de entrada é da R3a; a faixa fica e o ajuste entra depois do rebase), 11 (o gerador escreve no dia da geração, com hora sorteada de 8h a 18h; a hora pode passar da hora em que rodou, sem efeito em nenhuma janela, que é por dia), 13 (a frase do leitor de tela de "Registros" soma no front o que já veio somado por dia; não muda número da tela) e 14 (as cores são as das contagens, como o plano manda).
- Rodado depois do passe: `python -m pytest` com 865 passando; `npm run typecheck` e `npm run build` em `web/`; no browser, o ranking a 390 px, o erro e o vazio de "Uso no tempo" no exemplo.

## Depois do rebase

Em 10/12/2026, com o sim do autor, o `r3b` foi rebaseado sobre o `main` em `1dafa7c` (R3a fechada). Os conflitos foram resolvidos como na tabela que o autor aprovou: `CHANGELOG.md`, `README.md` e `docs/03-sistema.md` somam os dois lados; em `switch/api.py`, `sessao` e `_opened` ficam com o corpo da R3a e a chave `exemplo`, e o `demo` sai do `_demo(...)` da R3a; em `web/src/App.tsx`, o `AtualizarPessoa.Provider` da R3a fica dentro do `AmbienteProvider`. Nenhum conflito novo nos commits seguintes.

Completado depois do rebase, com as decisões do autor na linha **Settled mid-build:** do plano:

- Critério 34: `por_dia` traz o quinto tipo, "troca de pessoa", só quando a lista traz as trocas, isto é, para o administrador; o gráfico de "Registros" usa o neutro da lateral para ele.
- Critério 42: `ranking.build` devolve o avatar da R3a (`avatar(email, cor)`), e a tela usa o `PessoaAvatar`.
- Critério 16: a marca "primeiro acesso pendente" vem pela API no exemplo; teste novo. A marca aparece em 7 pessoas: Leonardo Assis e as seis do setor RH, que o gerador deixa sem uso nos 12 meses; pela regra da R3a, quem não tem rastro é pendente.
- Achado 10: a tela de entrada desconta a faixa do exemplo da altura e não rola; no exemplo o campo de e-mail vem com renata.campos@empresa.ficticia (constante `EMAIL_ENTRADA_EXEMPLO` em `Exemplo.tsx`, com teste que a compara ao gerador).
- Achado 2: `POST /api/pesquisa` responde no exemplo (decisão do autor), com teste que confirma que nada grava.
- No exemplo a troca de pessoa funciona e não grava em `person_swaps`; no medido continua gravando; `PUT /api/perfil/cor` responde 403 no exemplo, e o seletor de cor de "Meu perfil" vem desativado com "Dados de exemplo: só leitura.". Cada um com teste.
- README e `docs/03-sistema.md`: a frase "o chat fica desligado" passou a dizer que a pergunta fica desligada e a busca responde, e que a troca não entra no registro.

Testes desta rodada que mudaram de afirmação com as decisões: `test_every_write_route_is_refused_except_enter_leave_and_swap` ganhou `/api/pesquisa` entre as escritas livres; em `test_registros_por_dia.py`, o marcador `test_without_the_person_swap_table_only_the_four_types_come` deu lugar ao teste do critério 34, e dois testes passaram a contar cinco tipos para o administrador, como a porta 7 previa para depois do rebase.

Rodado depois do rebase: `python -m pytest` com 969 passando; `npm run typecheck` e `npm run build` em `web/`; no browser, sobre bancos temporários (o medido semeado com dado sintético, o de exemplo gerado na subida), Indicadores, Uso, Registros, Ranking e Usuários no claro e no escuro, a 1440 e a 390 px, nos dois produtos, sem transbordar e sem erro; a entrada do exemplo sem rolar e com o e-mail certo; "Meu perfil" no exemplo sem pedido ao clicar numa cor; a busca do chat no exemplo como colaboradora; duas trocas no exemplo sem linha no registro e duas no medido no gráfico e no cartão. As telas batem entre si: no exemplo, dezembro tem 109 turnos em Registros, no gráfico por dia, no ranking e em Uso (34 + 45 + 30), e 27 pessoas no ranking e em "27 de 39" ativas; no medido, 23 turnos nos quatro e 5 pessoas no ranking e em "5 de 7".

Aberto: com a faixa da R3a "Você entrou como…", a página do chat passa 40 px da altura da janela, no medido e no exemplo; vem da R3a, que já está no `main`, e não foi mexido aqui.

## Para o STATE

100. Em 10/12/2026 a R3b foi construída no Opus 5.5 (AD-004), na worktree do branch `r3b` (AD-072), uma fatia por commit, e rebaseada sobre o `main` em `1dafa7c` com o sim do autor: S1 (`c407418`, critérios 1 a 11), S2 (`a795b6d`, 12 a 26), S3 (`edda8c4`, 27 a 32), S4 (`af93d3d`, 33 a 37), S5 (`0fb41a9`, 38 a 45), S6 (`987b113`, 46 a 51), o passe de correção (`165f5c7`) e o commit que completa o que esperava a R3a. A revisão de um subagente novo aprovou com correções (`.specs/features/versao-banca-r3b/review.md`). Decisões do autor, no **Settled mid-build:** do plano: a busca do chat responde no exemplo; o ranking mostra só quem tem turno no mês, e o critério 45 se lê assim; no exemplo a troca de pessoa funciona e não grava em `person_swaps`, a cor de "Meu perfil" fica desativada com "Dados de exemplo: só leitura." e o gerador não gera trocas. Depois do rebase: `python -m pytest` com 969 passando; `npm run typecheck` e `npm run build`; as telas usadas no browser, claro e escuro, 1440 e 390 px, nos dois produtos, sobre bancos temporários (nunca o `data/switch.db`), com Uso, Registros, Indicadores e Ranking batendo entre si. Decisões de build que a próxima rodada segue: `@ant-design/charts` fixo em 2.6.7 (`@antv/g2` 5.4.9); a dica do gráfico abre pelo teclado com `chart.emit("tooltip:show")`, `{x}` na linha e `{[xField]}` na coluna; `created_at` é a hora local do processo com fuso; no exemplo, `Store.add_event` e `Store.record_swap` viram nulos em `create_app`, e a lista de escritas livres é entrar, sair, trocar e pesquisar; o e-mail da entrada do exemplo é a constante `EMAIL_ENTRADA_EXEMPLO`, presa ao gerador por teste. Aberto: com a faixa "Você entrou como…" da R3a, a página do chat passa 40 px da janela, no medido e no exemplo (vem da R3a); subir o serviço `switch-exemplo` no Compose da pasta principal pede um sim próprio do autor; o `npm audit` aponta o `vite` 8.3.0 a 8.3.2 (alto, servidor de desenvolvimento), anterior à rodada; o build avisa de pedaços acima de 500 kB (o do gráfico, separado); `web/package.json` não tem script de lint.
