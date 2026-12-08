# Review - cadastro-pessoas

Revisor: subagente novo, modelo forte (Fable 5.2), em 08/12/2026. Não escreveu o código. Revisado: `04fe25e` (S1), `42d5ff5` (S2) e `a3e4d4a` (S3) sobre `d7edd87`; fora dos commits só havia a linha `**Review:**` do `plan.md`. Nenhum código, teste ou dado do repositório foi alterado nesta revisão.

## Veredito

**Aprovado, com ressalvas. Nenhum bloqueador.**

Os 34 critérios do plano estão atendidos no que foi rodado: a suíte passa (525), o `tsc -b` e o build passam, e os fluxos dos critérios 15, 30 e 34 foram usados no browser em 1440 px e em 390 px, no claro e no escuro, com os números batendo entre as telas. As duas frases do pedido (criar com perfil e setor e sem limite, visível ao gestor; desativar sem entrar mais, com o limite de volta à reserva, os turnos no registro e no custo, e a marca) estão construídas. Das 27 regras que mutei numa cópia, 26 derrubam teste e uma sobrevive por falta de teste (B1).

O passe de correção tem um achado médio de processo (M1, o banco da demo), três baixos (B1 a B3) e o ponto aberto do autor, com parecer na seção própria. O resto são observações para registrar.

## Achados

### M1 (média, processo): `python -m pytest` abre e inicializa `data/switch.db`, e a frase "não foi tocado" não se sustenta

- `switch/api.py:899` monta `app = create_app(db_path=os.environ.get("SWITCH_DB_PATH", "data/switch.db"), ...)` na importação do módulo, e `create_app` chama `store.init()` e `store.seed_passwords(...)` na hora (`switch/api.py:119-120`). Todo arquivo de teste faz `from switch.api import create_app`, e `tests/conftest.py` não define `SWITCH_DB_PATH`. Então cada `python -m pytest` na raiz abre o banco da demo e roda o esquema nele, inclusive `_ensure_column(con, "users", "deactivated_at", ...)` (`switch/store.py:74`).
- Evidência indireta: `data/switch.db` tem data de modificação 2026-12-07 21:15, entre o commit da S1 (21:11) e o da S2 (21:41), que é quando a coluna nova passou a existir no código e a suíte foi rodada.
- Inferido, não verificado: que a coluna `deactivated_at` já está no banco da demo. A leitura do arquivo, mesmo só para consulta, foi negada nesta sessão, e eu não insisti.
- O que isso contradiz: `plan.md:82` ("A coluna entra ... na próxima subida, inclusive no banco da demo, sem ação nesta sessão") e os itens 46 a 48 do `STATE.md` ("`data/switch.db` ... não foram tocados").
- A minha própria rodada da suíte (08/12, 12:05) também abriu o arquivo antes de eu ver isso. A data de modificação dele continuou 07/12 21:15, então a minha rodada não gravou nada nele.
- Efeito no produto: nenhum conhecido. A coluna entra `NULL` em todas as linhas, que é o que a subida seguinte faria (porta 1).
- O mecanismo é anterior a esta feature; ela só foi a primeira, desde que a regra "não toque em `data/switch.db`" existe, a levar uma coluna nova por esse caminho.
- Sugestão: registrar no `STATE.md` o que aconteceu, e decidir à parte se `tests/conftest.py` passa a apontar `SWITCH_DB_PATH` para um arquivo temporário antes de qualquer importação. É mudança de teste fora deste plano; a decisão é do autor.

### B1 (baixa, teste): o teste do e-mail de pessoa desativada não desativa ninguém

- Critério 5, segundo exemplo: "o e-mail de uma pessoa desativada → 409".
- `tests/test_pessoas.py:237-242` (`test_email_de_pessoa_desativada_tambem_recebe_409`) cria a Elisa duas vezes e nunca chama a desativação. O comentário diz que a coluna era da S2; a S2 chegou e o teste não foi completado.
- Mutação M01: `create_person` passando a ignorar as desativadas na checagem de repetido (`... AND deactivated_at IS NULL`). A suíte de `test_pessoas.py` e `test_equipe.py` passa inteira (105 passando). Com essa mutação o `INSERT` bateria no `UNIQUE` da coluna e a rota responderia 500.
- O comportamento em si está certo: no browser, com a Ana desativada, `POST /api/pessoas` com `ANA@empresa.ficticia` respondeu 409 com `{"detail": "Já existe uma pessoa com este e-mail.", "campo": "email"}`.
- Correção: uma linha de desativação no teste antes da segunda criação.

### B2 (baixa, tela): a conversa aberta da colaboradora desativada não leva a marca

- P4 e critério 33: o gestor "segue lendo, com a marca". A marca está na lista (`web/src/pages/Equipe.tsx:46`), mas o cabeçalho da conversa aberta mostra só o nome (`web/src/pages/Equipe.tsx:161`), porque `pessoa` de `GET /api/equipe/conversas/{id}` é `{"email", "nome"}` e o plano manteve essa rota sem mudança.
- Visto no browser: em 1440 px a lista marcada fica ao lado e o conjunto se entende. Em 390 px a lista vive num painel que fecha quando a conversa abre, e o que fica na tela é "Ana Lima" sem marca nenhuma.
- Correção possível sem mexer no contrato: a tela já tem a lista de `GET /api/equipe` carregada e pode tirar dela o `desativada` da autora. Se o prazo apertar, registrar junto com o ponto aberto.

### B3 (baixa, desvio do texto): a linha de quem está vendo tem o botão, desligado

- Critério 28: "a linha de quem está vendo não tem o botão e diz por quê". A seção Design repete: "a linha de quem vê sem botão, com a dica".
- Construído: `web/src/pages/Pessoas.tsx:141-150` desenha o botão "Desativar" desligado dentro de um `span` focável com `Tooltip`. No browser a dica "Você não pode desativar a própria conta." aparece no ponteiro e no foco, e o `aria-label` traz a frase.
- A intenção (não dá para desativar a si mesmo, e a tela diz por quê) está atendida, e é o mesmo padrão dos botões desligados de "Limites". Mas não é o que o critério diz, e a S3 escolheu o contrário em "Limites" ("sem controle desligado", critério 32).
- Correção: ou tirar o botão e deixar a frase, ou o autor aceitar o que foi construído e a linha `**Settled mid-build:**` registrar. Recomendo aceitar: a dica no foco é melhor para o teclado do que um texto solto.

## Ponto aberto do autor: "Registros" e "Custo por pessoa no mês" sem a marca

Pergunta do autor: "Registros" e o cartão "Custo por pessoa no mês" de "Indicadores" mostram a Ana sem a marca de desativada. A recomendação do autor é deixar assim e só registrar.

**Parecer: concordo em deixar para depois da tag e registrar. Não é defeito contra o plano. Peço dois ajustes de texto para o registro não ficar em contradição com o plano.**

O que vi no browser, depois de desativar a Ana: "Registros" (do administrador e da Helena) lista os 4 turnos, três com "Ana Lima", sem marca; o cartão "Custo por pessoa no mês" lista "Ana Lima, mais cara, US$ 0,0106", sem marca. Nenhum número mudou.

Por que não é defeito:

- Os critérios 31, 32 e 33 nomeiam as telas da marca: "Uso", "Limites" e as conversas da equipe. A tabela "Changes underneath" do plano manda "Registros" para o critério 22 (os mesmos eventos, com o nome dela) e "Indicadores" para os critérios 10, 22 e 27 (os números). Nenhum pede a marca ali.
- O único texto que aponta para o outro lado é o do critério 34, "a Ana marcada onde aparece". Lido ao pé da letra, ele inclui "Registros" e "Indicadores"; lido com os critérios 31 a 33, não. É uma frase mais larga que o resto do plano, não uma regra a mais.

Por que deixar:

- "Registros" é o registro dos fatos. A linha diz quem perguntou naquele momento, e naquele momento a pessoa podia entrar. Pôr nela um estado de hoje mistura as duas coisas. Além disso a marca pediria um campo novo em cada evento de `GET /api/registros`, e o pedido diz que o registro não se reabre. Aqui eu deixaria mesmo sem prazo.
- "Custo por pessoa no mês" é o caso barato: a linha de `report` que o cartão lê já traz `desativada`, e levar o campo até a lista do cartão (`switch/indicators.py:266`) e desenhar a marca é pouca coisa, com um teste. Mas é acréscimo ao contrato da AD-036, e o prazo fecha sem folga, com cinco itens na fila. Vale fazer se sobrar tempo depois da fila, não antes.
- Risco de deixar: na banca, alguém vê a Ana como "a mais cara" em "Indicadores" e não sabe que ela foi desativada. O número está certo e "Uso" mostra a marca na mesma pessoa.

Os dois ajustes que peço, ambos de texto e ambos decisão do autor:

1. Trocar no critério 34 "a Ana marcada onde aparece" por "a Ana marcada em 'Uso', 'Limites', 'Conversas da equipe' e 'Pessoas'", com a resposta do autor na linha `**Settled mid-build:**`. Sem isso, a conferência contra o PRD antes da tag vai ler o critério ao pé da letra e marcar como não atendido.
2. Registrar no `STATE.md` as três telas em que a desativada aparece sem marca, e não duas: "Registros", o cartão de "Indicadores" e a conversa aberta em "Conversas da equipe" (B2).

## Observações (sem correção pedida)

- **O1. "sem limite" ao lado da marca.** Em "Uso", a coluna "Limite (rota forte)" da Ana desativada diz "sem limite" (visto no browser). É o que a porta 2 grava, mas ao lado de "desativada" pode ser lido como "pode gastar sem teto". Só texto.
- **O2. Dois administradores ao mesmo tempo.** O critério 23 garante que sobra um administrador porque ninguém desativa a si mesmo. Dois administradores desativando um ao outro no mesmo instante passam os dois pela conferência de sessão antes de qualquer gravação (`switch/api.py`, `_admin_pessoas` roda fora da transação de `Store.deactivate_person`) e ficam os dois desativados. Só lido, não reproduzido; numa demo com um administrador não acontece.
- **O3. Falha ao reler a lista depois de desativar.** Se `GET /api/pessoas` falha logo depois de uma desativação que deu certo, a linha vira "desativada" no lugar em que estava e o resumo fica com os números antigos, com o aviso "Não foi possível atualizar a lista agora." (`web/src/pages/Pessoas.tsx:395-400`). Só lido.
- **O4. Uma transação só e a ordem da senha.** "Numa transação só" (critério 16) e "a senha é conferida antes do estado" (A2) conferem na leitura (`Store.deactivate_person` dentro de `immediate()`; `switch/api.py:214`), mas nenhum teste falharia se a ordem mudasse ou se o `DELETE` saísse da transação. São difíceis de testar e o risco é baixo.
- **O5. "Naquele setor".** O critério 25 fala em turno "naquele setor". O teste usa só turnos no setor da própria pessoa; nenhum teste separa "tem turno" de "tem turno neste setor". Como não há mudança de setor no produto, os dois são o mesmo hoje.
- **O6. HTML da V1.** `/uso` da V1 (`switch/page.py:136`, `:204`) lê a mesma `people` e mostra a desativada sem marca e, para o gestor, com o campo de limite; o servidor recusa com o 422 do critério 24. Só lido. A V1 sai por plano próprio (AD-026).
- **O7. Nome do administrador.** Na frase de confirmação e nas mensagens o nome vem da linha, então a semente "Administrador" lê "Desativar Administrador?" para um segundo administrador. Só estética do dado da semente.

## Regras e testes: o teste falharia se a regra estivesse errada?

Mutações rodadas numa cópia do `HEAD` no scratchpad (`git archive`), uma por vez, com `python -m pytest tests/test_pessoas.py tests/test_equipe.py -x`. "Morta" quer dizer que um teste falhou.

| Regra (critério) | Mutação | Resultado | Teste que pega |
| --- | --- | --- | --- |
| E-mail de desativada segue ocupado (5) | M01: checagem de repetido ignora desativadas | **sobrevive** | nenhum (B1) |
| Limite da desativada recusado (24) | M02: sem a recusa no `PUT` | morta | `test_gestor_nao_define_limite_nem_bonus_da_desativada` |
| Bônus da desativada recusado (24) | M03: sem a recusa no `POST` | morta | o mesmo |
| Desativar de novo não muda nada (23) | M04 e M04b juntas: sem a guarda e sem o `AND deactivated_at IS NULL` | morta | `test_desativar_de_novo_devolve_o_estado_da_primeira_vez` |
| idem | M04 sozinha, M04b sozinha | sobrevivem, equivalentes: uma guarda cobre a outra | - |
| Desativada não entra com a senha certa (18) | M05 | morta | `test_desativada_nao_entra_com_a_senha_certa` |
| Marca em `people` (25) | M06: sempre `false` | morta | `test_desativada_aparece_so_no_mes_em_que_tem_turno` |
| Desativada sem turno fora de `people` (25, 27) | M07 | morta | o mesmo |
| Desativada com turno continua em `people` (22, 25) | M23: some sempre | morta | `test_desativar_nao_muda_registro_nem_custo` |
| Fora dos grupos de "Início" (26) | M08 | morta | `test_desativada_com_turno_sai_dos_grupos_de_inicio` |
| Fora de `em_dia` (26) | M27: contada em `em_dia` | morta | `test_desativada_com_turno_sai_dos_grupos_de_inicio` |
| Chat da V1 recusa (21) | M09 | morta | `test_chat_da_v1_recusa_a_desativada_sem_chamar_o_modelo` |
| Troca responde 404 (20) | M10 | morta | `test_desativada_sai_do_elenco_e_da_troca` |
| Elenco omite (20) | M18 | morta | o mesmo |
| `session_user` não devolve a desativada (19) | M11 | morta | `test_sessao_criada_depois_da_desativacao_tambem_cai` |
| Sessões apagadas (16, 19) | M12 | morta | `test_desativar_grava_zera_o_limite_apaga_as_sessoes_e_devolve` |
| Limite zerado (16, 17) | M13 | morta | o mesmo |
| `limite_devolvido` com o bônus (16) | M19 | morta | o mesmo |
| Não desativa a si mesmo, sem diferenciar maiúsculas (23) | M14 | morta | `test_administrador_nao_desativa_a_si_mesmo` |
| Só o administrador desativa (2) | M15 | morta | `test_outro_perfil_nao_desativa` |
| 403 sem evento (2) | M20 | morta | `test_outro_perfil_recebe_403_sem_evento` |
| `sem_limite` só de quem pode entrar (1) | M16 | morta | `test_desativadas_vem_depois_e_o_resumo_conta_cada_grupo` |
| Administrador sem setor (4) | M17 | morta | `test_entrada_invalida_recebe_422_e_nao_cria` |
| Nome até 80 (4) | M24: aceita 81 | morta | `test_entrada_invalida_recebe_422_e_nao_cria` |
| E-mail em minúsculas (3) | M25 | morta | `test_cria_com_nome_e_email_normalizados` |
| Senha da demo na criação (6) | M26: criada sem senha | morta | `test_criada_entra_com_a_senha_da_demo_sem_reiniciar` |
| Equipe: desativada sem conversa fora (33) | M21 | morta | `test_a_deactivated_collaborator_without_a_conversation_is_left_out` |
| Equipe: marca (33) | M22: sempre `false` | morta | `test_every_person_of_the_team_says_whether_she_is_deactivated` |

Critérios cujo teste só foi lido, sem mutação: 7 (reserva antes e depois de criar, gestor de outro setor), 8 (a O4), 9, 10, 17 (reserva, bônus de outro mês, setor sem teto) e 22. Lidos, eles afirmam o critério com os números do exemplo e não o que o código devolve: o do critério 22 compara `company`, a linha do Financeiro, os eventos e o `summary` de `GET /api/registros` dos dois perfis e o cartão de custo, antes e depois. Ressalva no critério 22: "byte a byte" é conferido em `tokens`, `cost_usd`, `cost_label` e `turns`, não na resposta inteira, o que é o que o critério pede.

Critérios de tela (11 a 15, 28 a 32 e 34) não têm teste automatizado, como o plano previa ("Out of scope"); foram usados no browser, abaixo.

## O pedido, frase por frase

| Frase do pedido | O que foi construído | Conferido como |
| --- | --- | --- |
| o administrador cria uma pessoa, com perfil e setor e sem limite definido | "Nova pessoa" em "Pessoas", `POST /api/pessoas`, limite `NULL` | browser e testes |
| ela aparece na lista | lista e resumo relidos sem recarregar | browser |
| o gestor do setor a vê para definir o limite | Elisa em "Sem limite definido" de "Início" e em "Limites" da Helena; 1.000 definidos, reserva 4.500 para 3.500 nas duas telas | browser |
| o administrador desativa uma pessoa | "Desativar" com confirmação; `POST /api/pessoas/{email}/desativar` | browser e testes |
| ela não entra mais | entrada responde "O e-mail ou a senha não conferem." | browser e testes |
| o limite dela volta para a reserva do setor | "3.500 tokens voltaram para a reserva do Financeiro"; reserva 3.500 para 7.000 em "Limites" (os dois perfis) e em "Início" | browser e testes |
| os turnos dela continuam no registro e no custo do mês | 4 registros antes e depois; Financeiro e empresa em 2.100 tokens e US$ 0,0111 antes e depois | browser e testes |
| ela aparece marcada como desativada | "Pessoas", "Uso", "Limites", lista de "Conversas da equipe"; sem marca em "Registros", no cartão de "Indicadores" e na conversa aberta | browser; ver o ponto aberto e B2 |
| a sessão aberta de quem é desativado | próximo clique leva à entrada com "Sua sessão terminou. Entre de novo." | browser, com a Ana num contexto isolado |
| a troca de pessoa | lista a Elisa, não lista a Ana | browser e testes |
| "Início", "Uso", "Limites" e "Indicadores" depois de criar e de desativar | Ana fora dos grupos de "Início"; marcada em "Uso" e "Limites"; "Indicadores" com "2 de 8" e depois "2 de 9" com o Marcos criado | browser |
| a regra das rotas, do limite, do registro e da frase de segurança não se reabre | `switch/router.py` e `switch/limits.py` fora do diff; `switch/usage.py` com 5 linhas, só no laço de `people`; esquema de `usage_events` sem mudança | `git diff d7edd87 HEAD` |
| mudança no banco é porta sem volta, com formato literal | portas 1 a 3 no plano; AD-050, AD-051 e AD-052 no `STATE.md`; o código bate com o formato literal das três | leitura |
| dado de pessoa sintético | elenco fictício, Elisa Rocha, Marcos Teles, Rita Sá | leitura dos testes |
| não toque em `data/switch.db` | ver M1 | inferido |
| usuário completo (foto, cores) | fora, em `.specs/features/perfil-completo/request.md`, pela resposta do autor | leitura |
| nomes da origem fora do que é versionado | nenhum termo no diff nem nas três mensagens de commit | `grep` |

## No browser

`switch` real (uvicorn) na porta 8064, com `SWITCH_DB_PATH` num banco descartável no scratchpad, `SWITCH_DEMO=1`, senha descartável e `LITELLM_BASE_URL` numa porta que recusa conexão. O front foi buildado do `HEAD` para uma pasta do scratchpad (`vite build --outDir`), sem regravar `web/dist`. Nenhum modelo foi chamado. Dados semeados no banco descartável: teto do Financeiro 10.000, Ana 3.000 mais bônus de 500, Bruno 2.000 (pelas rotas, com sessão), e quatro turnos sintéticos direto pelo `Store` (Ana: dois na rota forte e um na simples; Bruno: um na simples), com uma conversa da Ana. Para os estados que o dado não tem (carregando, erro do bloco, falha de rede no envio e na desativação) a resposta foi interceptada no browser.

Usado, não só capturado:

- **1440 px, claro.** Menu do administrador com "Pessoas" entre "Simulador de retorno" e "Limites". Formulário: envio vazio mostra "Informe o nome." no campo, com foco nele, e a frase some ao digitar; "Administrador" desliga o Setor e mostra "O administrador não tem setor."; `ANA@empresa.ficticia` mostra o 409 junto do e-mail, com o nome digitado no lugar; falha de rede mostra o `Alert` com o formulário aberto; Enter no campo envia. Elisa criada, lista e resumo atualizados (9, 0, 6). Helena vê a Elisa em "Início" e em "Limites", define 1.000, reserva 3.500 nas duas. A Elisa entra e vê "0 / 1000 tokens". Desativar a Ana: Enter abre a confirmação, Esc fecha; falha de rede mostra a mensagem e a linha fica como estava; confirmando, a mensagem dos 3.500 tokens, a Ana no fim da lista com "desativada, em 08/12/2026", sem botão, resumo 8, 1, 5. A Ana, noutro contexto: próximo clique leva à entrada com "Sua sessão terminou. Entre de novo."; e-mail e senha certos respondem "O e-mail ou a senha não conferem.". A troca de pessoa lista a Elisa e não a Ana. O foco pelo Tab tem contorno visível nos botões da lista e no `span` da linha de quem vê.
- **1440 px, escuro.** "Pessoas" (o cartão amarelo do resumo é o focal), "Uso", "Limites", "Registros", "Indicadores" do administrador; "Início", "Limites", "Uso", "Conversas da equipe" da Helena.
- **390 px, claro e escuro.** As mesmas nove telas, sem barra horizontal em nenhuma. No escuro: carregando (dois `Skeleton` no formato do resumo e da lista, "Nova pessoa" desligado), erro do bloco com "Não foi possível carregar." e "Tentar de novo", que recupera; formulário em tela cheia preenchido só pelo teclado (Marcos Teles, gestor do RH); a confirmação cabe na tela (13 a 339 px); o painel de conversas mostra a Ana marcada e a conversa dela abre. No claro: `#/pessoas` para o colaborador mostra "Esta tela não é do seu perfil" com "Ir para Início". O Marcos entra e "Início" abre com "Reserva do RH" (a O4).
- **Telas batendo entre si** (critério 34), depois de criar a Elisa e desativar a Ana, nos quatro tamanhos e modos: reserva do Financeiro 7.000 em "Limites" do administrador, "Limites" e "Início" da Helena; custo do Financeiro US$ 0,0111 em "Uso" dos dois perfis, igual ao de antes; 4 registros; Ana marcada em "Pessoas", "Uso", "Limites" e na lista de conversas, fora dos grupos de "Início".
- **Fora do roteiro.** Com "Limites" da Helena aberta, o Bruno foi desativado por fora e ela tentou salvar o limite dele: a frase "Esta pessoa está desativada." apareceu junto do campo, e ao recarregar a linha veio marcada e sem controles, com a reserva em 9.000. Desativar de novo respondeu 200 com `limite_devolvido` 0.

Gate do `DESIGN.md`, na tela nova: tema e `pt_BR` da casca; nenhum hex, `rgb()` nem `framer-motion` em `web/src/pages/Pessoas.tsx` e `web/src/components/Desativada.tsx` (`grep`); ícones só de `@ant-design/icons`; carregando, erro por bloco e sem permissão vistos; o vazio não se aplica (a lista nunca é vazia, como o plano diz); o único vermelho é o botão de confirmar; `motion` só pelo `Reveal` e `CountUp` que já existiam. Não conferi `prefers-reduced-motion` nem medi contraste nesta revisão: a tela não traz par de cor novo nem animação nova.

## Rodado e só lido

Rodado:

- `python -m pytest` na raiz: 525 passando (ver M1 sobre o que essa rodada abre).
- `npx tsc -b` em `web/`: sem erro. `npx vite build --outDir <scratchpad>`: passou.
- As mutações da tabela, numa cópia no scratchpad.
- O browser, como descrito, pelo MCP `playwright`.
- `git diff d7edd87 HEAD`, a procura dos termos da origem no diff e nas mensagens de commit (nada), e a procura de hex e `rgb()` nos dois arquivos novos de tela (nada).

Só lido: `switch/pessoas.py`, o diff de `switch/api.py`, `switch/store.py`, `switch/usage.py`, `switch/inicio.py`, `switch/equipe.py` e do `web/`; `tests/test_pessoas.py` inteiro e o trecho novo de `tests/test_equipe.py`; as AD-040, AD-041, AD-043, AD-050, AD-051 e AD-052 e os itens 45 a 48 do `STATE.md`; o Gate do `DESIGN.md`; as observações O2 a O6.

Não feito: leitura de `data/switch.db` (negada), Compose, porta 8000, qualquer chamada a modelo, `showcase/`.

Limpeza: o servidor da porta 8064 foi encerrado, o banco descartável apagado e a pasta `.playwright-mcp/` que o browser deixou na raiz removida. `git status` mostra `plan.md` modificado (a linha `**Review:**`, de antes) e este `review.md` novo.
