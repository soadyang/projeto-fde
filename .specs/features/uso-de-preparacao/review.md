# Revisão: Uso de preparação

Revisor: subagente novo do Opus 5.5, que não operou a tela no build. Revisado em 09/12/2026, sobre `15083e0` (commits depois de `a6d83b6`: `14073a5`, `3831cd0`, `f8b5052`, `aa69ace`, `15083e0`), árvore limpa.

## Veredito

**Pronto, com um ponto para o autor decidir (critério 15) e cinco achados pequenos de registro.** Os seis estados do PRD:68 estão no banco da demo e aparecem nas três visões. Cada número que o build gravou na linha **Build:** foi relido na tela e bateu, pessoa a pessoa, entre barra do chat, Início, Uso, Limites, Registros, Indicadores e "Conversas da equipe". Nenhum código mudou: o diff desde `a6d83b6` é só o `plan.md`. A suíte tem 643 testes passando.

## Como conferi

- **Rodado:** `python -m pytest` na raiz deu 643 passed (183 s). `git diff --stat a6d83b6 HEAD` mostra só `.specs/features/uso-de-preparacao/plan.md`. `docker compose ps -a` mostra `ollama-pull` em `Exited (0)` e `switch` de pé. Procurei os nomes da origem nas mensagens e no diff dos cinco commits e não achei nenhum.
- **Banco, só em cópia descartável:** copiei `WorkSpace/_backup-chat-switch/switch-preparado-2026-12-09.db` para o scratchpad, abri em `mode=ro`, contei as linhas e apaguei a cópia no fim. O resultado: 3 setores, 8 pessoas, 20 eventos (17 `turn`, 2 `blocked_by_limit`, 1 `attachment_rejected`, 0 `access_denied`), 18 conversas, 17 turnos, nenhum bônus, todos os eventos com `month_key` `2026-12`. O `data/switch.db` vivo não foi aberto. As cópias de fora do repositório só foram listadas: `switch-antes-da-preparacao-2026-12-09.db` tem 86016 bytes (o `stat` do plano) e `switch-preparado-2026-12-09.db` tem 131072 bytes.
- **Browser:** no Chromium do MCP `playwright`, só por "Trocar de pessoa", abri só as telas do menu de cada perfil. Não enviei pergunta e não salvei nada. Passei por administrador (Uso, Registros, Indicadores, Limites), Carla, Bruno, Ana e Diego (Início, Chat, Uso, Registros e `GET /api/conta`) e Helena, Igor e Lúcia (Início, Chat, Conversas da equipe, Limites, Uso, Registros). No fim, como administrador, `GET /api/registros` deu `summary` igual ao de antes: `total` 20, `turn` 17, `blocked_by_limit` 2, `access_denied` 0, `attachment_rejected` 1. A revisão não gravou nenhum evento.
- **Capturas:** a pasta `captures/` não existe, e o plano diz "None - nenhuma captura". Não há estado capturado para comparar. As telas foram usadas no tamanho em que a janela já estava. Também não conferi o modo escuro, porque nenhuma tela mudou nesta rodada.
- **Não verificável daqui (inferido):** o modelo de cada sessão do build, os "sim" do autor por etapa, que a senha foi digitada por ele, os tempos de resposta por rota, o `stat` antes de mover e o SHA-256 da cópia no momento em que ela foi feita. Para tudo isso só existe a palavra da linha **Build:**.

## O pedido, frase a frase

| Pedido | Feito? | Evidência |
| --- | --- | --- |
| Rodar no Opus 5.5 (AD-004) | inferido | `Co-Authored-By: Claude Opus 5.5` nos cinco commits |
| `main` em `a6d83b6`, igual ao GitHub, árvore limpa | sim | linha Build; `origin/main` ainda em `a6d83b6` |
| As quatro fatias, critérios 1 a 32, pelas cinco etapas, pela tela, com modelos de verdade | sim | tabela abaixo; eventos com `cheap-gemini`, `strong-gemini` e `local-qwen` e custo real |
| Nenhum código muda | sim | diff só no `plan.md` |
| Door 1: mover, não apagar, conferir tamanho, depois subir | sim (tamanho) / inferido (ordem) | cópia de 86016 bytes em `_backup-chat-switch` |
| Door 2: só o roteiro, `decide` antes, teto de US$ 1,00 por etapa | sim | 17 turnos, todos na rota do roteiro; US$ 0,151629 ao fim da etapa 3 e US$ 0,233138 ao fim da 4, lidos agora em Uso |
| Door 3: um sim por etapa | inferido | linha Build diz "com o sim do autor" em cada etapa |
| Toda linha nasce do produto | sim | cada `turn` tem a sua linha em `turns`; os bloqueios e o anexo recusado não têm turno, como o produto grava; nenhum bônus |
| Senha só pelo autor | inferido | |
| Uma conversa nova por pergunta, menos a B4 | quase | ver achado 3 (a C4 foi na conversa aberta pela C3 recusada) |
| `ollama-pull` em `Exited (0)` antes do número | sim (agora) / inferido (antes) | `docker compose ps -a` |
| Zero "entrada recusada" | sim | `access_denied` 0 na cópia e no vivo, antes e depois desta revisão |
| PDF e arquivo recusado no scratchpad, apagados no fim | em aberto | ver achado 5 |
| Saída do Playwright fora do git | sim | `.playwright-mcp/` está no `.gitignore` |
| Critério 32: parar se uma tela divergir | sim, nenhuma divergência | ver achado 1 sobre o critério 15 |
| Linha Build por fatia com os números de tela | sim | conferidos abaixo |
| Um commit por fatia, com fatia e critérios na mensagem | sim | `14073a5`, `3831cd0`, `f8b5052`, `aa69ace` |
| Settled mid-build com as palavras do autor | sim | "sim, pode fazer a etapa 1 hoje" |
| Depois da S4: `python -m pytest` (643) | rodado por mim; sem registro do build | ver achado 4 |
| Linha Review antes de enviar | sim | `15083e0` |
| Item novo na "Próxima sessão", commit e push | ainda não | depois do passe de correção, como o pedido manda |

## Critérios, conferidos na tela

- **1, 2, 31:** as duas cópias existem com os tamanhos ditos. O estado zerado da S1 (critério 2) não pode mais ser visto e fica inferido da linha Build. O banco vivo mudou depois da cópia (mtime 11:04 contra 11:00). Pelas telas, nada que elas leem mudou: 20 eventos, mesmos totais. A diferença deve ser só `sessions`, o que bate com a suposição do plano.
- **3:** cada troca abriu o Início do perfil (`#/inicio`), e o administrador abriu em Indicadores.
- **4 a 7:** Limites do administrador mostra Financeiro 40.000, Jurídico 12.000, RH 10.000, empresa 62.000. Distribuído agora: Financeiro 34.200 com reserva 5.800 (depois do ajuste do Bruno), Jurídico 7.500 com 4.500, RH 0 com 10.000. O campo do Diego e o da Lúcia em Limites mostram o placeholder "sem limite". O Início da Lúcia a lista em "Sem limite definido".
- **9 a 11, 13 a 21:** rota, motivo, modelo, tokens e custo de cada turno conferem com Registros e com a cópia do banco. A Carla tem a C1 em "havia CNPJ no anexo", `local-qwen`, US$ 0,00. A C3 e a D3 são `blocked_by_limit` sem turno. A D4 é `attachment_rejected` sem turno. "Conversas da equipe" do Igor lista a Carla com 4 conversas e o Diego com 2, e nenhuma do Financeiro.
- **22 a 25:** Bruno em 5405 / 6200 (87%), "acima de 80%", `estado` "aviso", `mensagem` nula. A rota forte segue aberta porque `forte_block` só recusa com `spent >= limit` (`switch/limits.py:100`); isso é inferido do código e do estado, sem pergunta. O Início da Helena mostra o Bruno em "Passaram de 80%", "Ninguém está bloqueado." e nenhum grupo "Sem limite definido". O Início do Igor mostra a Carla em "Bloqueados" (154%) e o Diego em "Sem limite definido".
- **26, 27, 29, 30:** empresa com 19.390 tokens, US$ 0,233138, número 4, simples 6, forte 7. Os setores somam as pessoas: 3.401 + 7.007 + 1.927 = 12.335; 3.230 + 2.448 + 1.377 = 7.055. Os custos também: 0,038201 + 0,089742 + 0,023686 = 0,151629; 0,045555 + 0,034691 + 0,001263 = 0,081509. Os modelos somam a empresa: 0,00671 + 0 + 0,226428 = 0,233138. O RH fica com 0 e "nenhum uso neste mês". Indicadores mostra "6 de 7", meta atingida; custo por pessoa US$ 0,089742 (Bruno); Proteção "0 de 4 respondidos fora". Registros: Turnos 17, Bloqueados por limite 2, Entradas recusadas 0, Anexos recusados 1.
- **28:** cada uma das seis pessoas com uso tem os mesmos números como ela mesma (barra do chat, `/api/conta`, Início, Uso, Registros), como o gestor (Início, Limites, Uso, Registros do setor) e como o administrador (Uso, Registros). Os valores são os da linha Build (28).

## As regras e os testes

| Regra | Teste | Quebra se a regra estiver errada? |
| --- | --- | --- |
| CPF/CNPJ formatado na mensagem, no anexo ou na conversa anterior → número, com o motivo exato | `tests/test_router.py:6`, `:13`, `:20`, `:27`, `:35` | sim: o motivo e o modelo são comparados por igualdade, e dígitos sem formato ficam fora |
| Curto e sem palavra-chave → simples; palavra-chave, mais de 200 caracteres ou anexo → forte | `tests/test_router.py:52`, `:60`, `:80`, `:92` | sim: o limite de 200 é testado nos dois lados, e "compareço" contra "compare" também |
| Só a rota forte gasta o limite; aviso a partir de 80% | `tests/test_limits.py:331`; `tests/test_conta.py:98-118` (799/800/999/1000/1300) | sim: as bordas 79/80 e 99/100 são afirmadas |
| Forte recusada sem limite (colaborador) e a 100%; `blocked_by_limit` sem texto | `tests/test_limits.py:279`, `:509`, `:565` | sim: o status 429, a frase exata, nenhuma chamada ao gateway e o texto ausente do evento |
| Grupos do Início do gestor (acima de 80%, bloqueados, sem limite) | `tests/test_inicio.py:440-457`, `:481` | sim: 1999/2000/2499/2500/3000 contra 2500 |
| "Pessoas ativas" 6 de 7, sem contar bloqueio nem administrador | `tests/test_indicadores.py:196`, `:205`, `:212` | sim |
| Proteção "0 de N" | `tests/test_indicadores.py:285`, `:295` | sim |
| `summary.turn` de Registros igual aos turnos de Uso | `tests/test_registros_resumo.py:181` | sim |
| Pessoas somam o setor | `tests/test_usage.py:157`, `:178` | sim, para turnos e tokens |
| Soma do custo por modelo igual ao custo da empresa, e empresa igual à soma de setores com mais de um setor usado (critério 29) | nenhum teste afirma isso; `tests/test_usage.py:208` só confere o conjunto de modelos, com um setor só em uso | **não**: um erro na soma por modelo passaria. Conferido só na tela, onde bateu. Ver achado 6 |
| "Conversas da equipe" só com conversa que tem turno | `tests/test_equipe.py:136` | sim |

## Achados

1. **Médio, decisão do autor: o critério 15 não fecha como está escrito.** O critério pede que a barra do chat da Carla mostre o estado "bloqueado". A barra mostra "2312 / 1500 tokens (154%)" e a frase de 100%, e `GET /api/conta` devolve `estado` "bloqueio". A palavra "bloqueado" não aparece no chat. Ela aparece no Início dela ("154%", "bloqueado"), em Uso ("2312 / 1500 (154%) bloqueado") e em Limites. O build anotou isso como "para o autor decidir", mas o critério 32 manda parar e registrar no STATE quando um critério não fecha, e o STATE não foi mudado. O PRD:68 ("uma bloqueada") está atendido em três telas. Cabe ao autor escolher entre aceitar a cor e a frase como o estado na barra, e reescrever o critério 15 na linha **Settled mid-build:**, ou abrir uma rodada própria para a barra. Mudar código no passe de correção iria contra "nenhum código muda".
2. **Pequeno: a linha Build tem um número trocado.** Em (15), a C2 reserva aparece como "50 + 1.265 = 1.265". Registros e o banco dizem `50 + 1215 = 1265`. O total está certo; só a parcela de saída está errada.
3. **Pequeno: a linha Build descreve errado as conversas criadas nas recusas.** A (16) diz "nenhuma conversa nova criada (ids seguidos 11 a 14)", e a (19) diz "nenhuma conversa nova". No banco, a conversa 14 nasceu às 13:50:55, no instante da recusa da C3, e a C4 foi enviada nela; o console registra `429` em `/api/conversas/14/turnos`. O D3 e o D4 deixaram as conversas 17 e 18 ("Nova conversa", sem turno; `429` em `/api/conversas/17/turnos` e `422` em `/api/conversas/18/anexo`). Nenhuma tela mostra conversa sem turno (`switch/store.py:661` e `:711`), então o que a linha diz da tela está certo, mas não o que diz do banco. E a C4 não abriu conversa própria, contra "cada pergunta abre uma conversa nova". Sem efeito no número: a conversa 14 não tinha turno antes, e a C4 saiu simples, "pedido curto e direto".
4. **Pequeno: o `pytest` depois da S4 não está registrado.** O pedido manda rodar `python -m pytest` (643) depois da S4. A linha Build e os commits não dizem que isso foi rodado. Eu rodei e deu 643 passed. O passe de correção pode registrar isso.
5. **Pequeno, em aberto: os arquivos sintéticos e a saída do Playwright continuam na máquina.** `contrato-sintetico.pdf` e `nota.txt` estão em `.playwright-mcp/`, dentro do repositório e fora do git, junto com mais de cem `page-*.yml` e um `console-*.log` do build. O pedido manda apagar no fim, e a linha Build promete isso. Fica para o passe de correção. A cópia do scratchpad da sessão do build não foi conferida daqui.
6. **Pequeno, fora do escopo desta rodada: falta teste para uma parte do critério 29.** Nenhum teste afirma que a soma do custo por modelo é igual ao custo da empresa, nem que a empresa soma mais de um setor com uso. Na tela os dois bateram. Fica como nota para uma rodada de código, não para este passe.
7. **Nota: o STATE ainda não reflete a rodada.** A AD-056 diz "em 10 ou 11/12/2026", e a preparação rodou em 09/12 (Settled mid-build). Ainda não há item novo na "Próxima sessão", e o push não foi feito. O pedido deixa as três coisas para depois do passe de correção.

Visto e sem defeito: os cartões de Registros e Limites animam o número ao abrir. Lido no meio da animação, Registros mostrou "Turnos 16"; parado, mostra 17, igual a `summary.turn`. O build já tinha anotado o mesmo em Limites.
