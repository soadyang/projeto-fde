# Review - versao-banca-r3c

Revisão de 10/12/2026, por subagente novo do Opus 5.5, sobre os commits `f23c98b` a `016fad4` (tudo depois de `e6c6560`) e o `plan.md` modificado e não commitado (só a linha `**Review:** sent at 016fad4`). Lidos: `request.md`, `plan.md`, os diffs de `switch/`, `web/src/`, `tests/`, `docs/`, `README.md`, `CHANGELOG.md` e `.specs/STATE.md`.

## Verdict

**Falta um passe de correção.** As cinco fatias e o conserto dos 40 px estão construídos e funcionam no browser. As regras do plano têm testes, e esses testes quebrariam se a regra estivesse errada. Um ponto do pedido não fecha: para a pessoa que mudou de setor, a tela "Uso" dela não bate com "Registros", "Ranking" e o "Seu mês" do chat (P1). O resto é de severidade baixa.

## O que foi rodado

- `python -m pytest` na raiz: **1035 passed**, 2 avisos, 7 min 05 s.
- `npm run typecheck` e `npm run build` em `web/`: passaram. O build regravou `web/dist`, que está no `.gitignore`.
- Browser: Chromium 1228 pelo Playwright para Python, em duas cópias descartáveis subidas com `servir.py`: a 8040 (produto medido, banco novo numa pasta temporária fora do repositório) e a 8041 (produto de exemplo, gerado numa pasta temporária). As portas 8000 e 8001 não foram tocadas, e o `data/switch.db` e o `.env` não foram abertos. Tudo foi feito clicando, digitando e enviando no app rodando, com estado criado pela API das cópias. Estados que os dados não tinham vieram de stub no browser: a imagem que não carrega (`/api/avatares/**` respondendo 404) e a prévia com erro (`/mudanca?…` respondendo 500). Capturas e scripts ficaram fora do repositório, em `C:\Users\Yang Oliveira\AppData\Local\Temp\claude\s\542902127722\scratchpad\rev\`.
- Busca dos termos de origem no diff inteiro de `e6c6560..HEAD`: nada. Autor `contato.yang@gmail.com`, com `Co-Authored-By` nos seis commits. O `main` está igual ao `origin/main`.

Não há pasta `captures/`. O pedido diz "Não veio captura nem imagem com o pedido", e o plano diz o mesmo em "Differences from the source". Por isso a comparação com captura não se aplica. A tela foi conferida contra os critérios e a seção Design.

## O conserto dos 40 px (`f23c98b`)

Funciona. Com a troca de pessoa ativa, a página do chat medida no browser:

| Produto | 1440 claro | 1440 escuro | 390 claro | 390 escuro |
| --- | --- | --- | --- | --- |
| medido (8040), como Ana | 900 = 900 | 900 = 900 | 844 = 844 | 844 = 844 |
| exemplo (8041), como um colaborador | 900 = 900 | 900 = 900 | 844 = 844 | 844 = 844 |

O valor é o `scrollHeight` do documento comparado com a altura da janela. `--faixa-troca` mede 40 px em 1440 e 104 px em 390, porque em 390 a faixa quebra em três linhas. Com a variável forçada a `0px`, a página volta a passar da janela: 940 em 1440 e 948 em 390. Isso prova que o conserto vem dela. Fora da troca, a variável é removida no desmonte.

## Problemas

### P1 (média): para quem mudou de setor, "Uso" não bate com "Registros", "Ranking" e o chat

O pedido diz: "Uso, Registros, Pessoas e Ranking têm de bater entre si depois de uma mudança de setor." Para o administrador e para os dois gestores, as telas batem. Na 8040, a Ana tem 2 turnos no Financeiro, depois muda para o Jurídico e faz 2 turnos lá. O "Uso" do administrador mostra 2 + 2 (104 + 104 tokens), e a soma das pessoas de cada setor é igual ao total do setor. O "Registros" do administrador mostra 4 turnos, 2 em cada setor. "Pessoas" mostra Jurídico com 4.000 tokens. Os "Indicadores" contam 1 pessoa ativa.

Na sessão da própria Ana as telas não batem:

- "Uso", aba Resumo, "Seu uso no mês": **104 tokens, simples 1, forte 1**. Conta só o setor atual.
- "Uso", aba Registros: **Turnos 4**, dois no Financeiro e dois no Jurídico.
- "Uso", aba Ranking: **Ana Lima, Jurídico, 4**.
- Chat, "Seu mês, todas as rotas": entrada 160, saída 48, ou seja 208 tokens.

A causa está em `switch/usage.py`. `scope_snapshot` corta `snap["sectors"]` para o setor atual da colaboradora, e `_colaborador` procura a linha dela só nesse setor. A linha do setor antigo (`mudou_de_setor`) nunca chega a ela. Nenhum teste cobre o alcance da colaboradora depois de uma mudança: `tests/test_mudanca_setor.py:213` olha só o administrador e os gestores.

Há um efeito menor do mesmo tipo. O Ranking do administrador põe os 4 turnos da Ana na linha "Jurídico", e 2 deles foram feitos no Financeiro.

Evidência: `s9-ana-uso.png`, `s9-ana-registros.png`, `s9-ana-ranking.png`, `s2-chat-nova-1440-light.png`, e a saída de `s8.py` (os JSONs de `/api/uso`, `/api/registros` e `/api/uso/ranking` por sessão).

### P2 (baixa): nenhum teste prova que o corpo da imagem é lido só até o teto

A porta 7 diz "com o corpo lido até esse teto e não além". `switch/imagem.py:ler_corpo` faz isso. Mas `tests/test_imagem.py:103` manda 1.048.577 bytes e só confere o 413. Se `ler_corpo` fosse trocado por `await request.body()` seguido de `len()`, todos os testes continuariam passando. A regra existe no código e está desprotegida no teste. No browser, um PNG de 2,5 MB recebe "A imagem passa de 1 MB." no painel, sem erro de conexão (`s5-perfil-recusa-grande-1440-light.png`).

### P3 (baixa): voltar do perfil Administrador apaga o setor no formulário

Em "Editar pessoa" do Bruno (Colaborador, Financeiro), escolher "Administrador" e depois "Colaborador" de novo deixa o campo Setor vazio ("Escolha o setor"), com "Salvar" ligado e sem prévia. Salvar não muda nada, porque nem `perfil` nem `setor` vão no corpo. Mesmo assim, o painel mostra a pessoa sem setor. A causa é `limpar` em `web/src/pages/Pessoas.tsx`: ele zera `setor` ao escolher admin e não restaura o setor de antes. Evidência: `s10-bruno-volta-390-light.png`.

### P4 (baixa): uma frase da prévia contradiz a frase anterior

Na prévia de Helena, de gestora para colaboradora no próprio setor, aparecem as frases "O Financeiro fica sem gestor até outro ser nomeado." e, logo depois, "As conversas novas vão para o gestor do Financeiro." (`switch/mudanca.py`, `_frases`). Quando o setor de destino fica sem gestor, a segunda frase promete um leitor que não existe. Evidência: a saída de `s4.py` e `s4-perfil-helena-previa-1440-dark.png`.

### Observação, anterior a esta rodada: "Equipe" passa da altura da janela no exemplo

Isto não é defeito da R3c: o pedido limitou o conserto ao chat. Ainda assim, é a mesma classe de erro, e a AD-074, escrita neste build, diz que "Tela que fixa a altura pela janela desconta as duas variáveis". "Equipe" (`web/src/pages/Equipe.tsx:188`) não desconta nenhuma. Medido sem troca, no exemplo, como gestora: 938 contra 900 em 1440, e 904 contra 844 em 390. Com troca, também no exemplo: 978 contra 900 e 1008 contra 844. No produto medido, "Equipe" cabe com e sem troca. Vale registrar no STATE como pendência ou corrigir junto do P1.

## Notas que não pedem mudança

- A recusa "O setor Jurídico já tem gestor: Igor Bastos." aparece sob **Perfil**, mesmo quando o administrador mexeu só no Setor (`s1-recusa-390-dark-previa.png`). É o que a porta 4 manda (`campo: "perfil"`). Fica anotado só como ponto de UX.
- O estado "prévia carregando" foi lido no código (`Consequencias`, `Skeleton` com `aria-busy`, "Salvar" desligado enquanto `previa.kind !== "ready"`). Não foi visto no browser, porque o atraso posto no stub travou o próprio script.
- Os três atos que pedem o sim do autor (reconstruir a imagem do Compose, reiniciar a porta 8000, subir o `switch-exemplo`) não foram verificados neste ambiente. Nada no repositório indica que tenham acontecido.
- Ainda falta o fechamento que o pedido lista em "Ao fechar": a linha Fix pass, o item novo do STATE com as pendências do item 99 e os dois atos à espera do sim. Isso é o passo seguinte, não defeito.

## Critério por critério

Legenda: **B** = usado no browser; **T** = teste lido, e ele quebraria com a regra errada; **L** = só lido.

| Critério | Estado | Evidência |
| --- | --- | --- |
| 1 limite + bônus voltam, porta 3 | ok, B T | 21.000 voltaram ao Financeiro, reserva de 29.000 para 50.000; `test_moving_returns_limit_plus_month_bonus…` confere a reserva e as linhas de bônus |
| 2 sem o bônus antigo, volta no mês | ok, T | `test_the_new_limit_comes_without_the_old_bonus…`: 3.000, e não 4.000 |
| 3 barra conta todos os setores | ok, T, B | `test_the_month_strong_spend_follows_the_person` (1.906/5.000, 38%, depois bloqueio); Limites do Igor mostra o gasto |
| 4 o setor antigo fica intacto | ok, T, B | uso e registros de Helena iguais antes e depois |
| 5 união em "Uso", a soma fecha | ok para administrador e gestor, B T; **falha no alcance da colaboradora (P1)** | `test_uso_lists_who_moved…`; capturas `s3-*-uso` |
| 6 Indicadores contam uma vez | ok, T, B | ativas = 1; custo somado |
| 7 gestor para setor com gestor | ok, T | frase da porta 4; os limites antigos continuam |
| 8 desativada não muda | ok, T | 422 com a frase; nome e cargo editáveis |
| 9 prévia sem gravar | ok, T, B | `users` igual antes e depois; as frases aparecem no painel |
| 10 consequências antes de Salvar | ok, B | `s1-ana-1440-light-previa.png`; recusada com "Salvar" desligado (`s1-recusa-390-dark-previa.png`); erro com "Tentar de novo" (`s10-previa-erro-390-light.png`) |
| 11 lista e mensagem | ok, B | "Ana Lima agora está no Jurídico, sem limite definido. 21.000 tokens voltaram para a reserva do Financeiro." |
| 12 Limites dos dois gestores | ok, B | Igor tem Ana; Helena não; a reserva subiu |
| 13 "mudou de setor" em Uso | ok, B | etiqueta e "sem limite neste setor", 1440 e 390, claro e escuro |
| 14 setor e perfil gravados | ok, T | `test_a_conversation_records_the_sector_and_role…` |
| 15 preenchimento uma vez | ok, T | banco antigo: papéis certos, `updated_at`, `turns` e `usage_events` iguais; a 2ª subida não desfaz o valor mudado à mão (quebraria sem `WHERE author_role IS NULL`) |
| 16 os quatro exemplos de leitura | ok, T, B | quatro testes em `test_conversas_origem.py` e os quatro de `test_equipe.py` mudados conforme a tabela; Helena lê as antigas da Ana, Igor só a nova |
| 17 `situacao` | ok, T | "mudou de setor" e "agora é gestor" testados; "agora é administrador" e "desativada" só lidos |
| 18 só leitura e 409 | ok, T, B | 409 sem modelo, sem turno, sem evento, conta igual; a volta reabre; caso por perfil (Helena) visto no browser |
| 19 conversa nova no setor novo | ok, T, B | turno no Jurídico |
| 20 a pesquisa acha | ok, T, B | "balancete" acha e abre |
| 21 aviso, campo desligado, Nova conversa | ok, B | `s2-chat-soleitura-1440-light.png`, `-390-dark.png`, `s4-helena-chat-perfil-1440-light.png` |
| 22 marca "só leitura" | ok, B | ao lado da data |
| 23 Equipe com a situação | ok, B | `s3-helena-equipe-1440-light.png`; em 390, a lista atrás de "Ver as conversas" (`s4-helena-equipe-390-dark-lista.png`) |
| 24 gestor vira colaborador | ok, T, B | 403 em Equipe e Limites; menu sem Equipe |
| 25 `setores_sem_gestor`, nada de limite | ok, T | administrador e ex-gestora recebem 403 em limite e bônus |
| 26 um gestor, inclusive concorrente | ok, T, B | 422 ao criar e ao promover; dois fios com `Barrier` e `BEGIN IMMEDIATE`; com transação adiada, o teste falharia na maior parte das intercalações (não é determinístico) |
| 27 vira administrador | ok, T | sem setor, `limite_devolvido` 2.500, eventos iguais, Helena continua lendo, mesma recusa do chat |
| 28 sai de administrador, último administrador | ok, T, B | o setor é exigido; "É o último administrador ativo." no campo Perfil (`s10-ultimo-admin-390-light.png`) |
| 29 tudo ou nada | ok, T | `test_profile_and_sector_together_are_all_or_nothing`, e o nome não gravado em `test_a_refused_move_writes_nothing_else…` |
| 30 as sessões seguem o perfil | ok, T | mais o atalho de troca |
| 31 prévia de perfil | ok, T, B | "perde Equipe e Limites", "fica sem gestor"; ver P4 |
| 32 painel de perfil | ok, B; ver P3 | pede o setor ao sair de administrador; recusa no campo |
| 33 aviso de setor sem gestor | ok, B | `s4-usuarios-sem-gestor-390-light.png`, `-1440-dark.png` |
| 34 recarregar, 403 com saída | ok, B | "Esta tela não é do seu perfil … Ir para Início" |
| 35 Nova pessoa gestor no RH | ok, B | recusa no campo Perfil (`s5-nova-gestor-rh-1440-light.png`) |
| 36 PNG de 1 MB, troca de arquivo | ok, T, B | exatamente 1.048.576 bytes aceito, 1.048.577 recusado; uma extensão só fica |
| 37 tipo pelo conteúdo | ok, T, B | SVG, GIF, PDF como PNG e vazio dão 422 sem arquivo e sem evento; PNG como text/plain é aceito; GIF no browser mostra a frase |
| 38 nome do arquivo | ok, T | `Content-Disposition` malicioso é ignorado |
| 39 sessão do atalho | ok, T, B | 403 e a frase; botão desligado com a frase (`s5-atalho-1440-light.png`) |
| 40 remover | ok, T, B | própria e pelo administrador; 403 para o gestor |
| 41 servir | ok, T | tipo, `nosniff`, `private`; 401 sem sessão; 404 sem imagem |
| 42 a 45 Meu perfil | ok, B | enviando, com imagem no painel e no menu, depois de recarregar, recusada, removida volta o desenho na cor, imagem que não carrega volta o desenho |
| 46 Remover no Editar pessoa | ok, B | com confirmação, sem envio (`s5-admin-confirmar-1440-dark.png`) |
| Exemplo só leitura | ok, T, B | PUT de setor e de perfil, PUT e DELETE da própria imagem e DELETE da imagem pelo administrador dão 403 com "Dados de exemplo: só leitura." (este último sem teste próprio, coberto pelo middleware); Perfil e Setor desligados, "Enviar imagem" desligado, frase à vista em 1440 escuro e 390 claro |
| 47 a 49 documentos | ok, L | `docs/01`, `02`, `03`, `glossario`, README e as ajudas de Usuários e Equipe dizem a regra nova; o aviso fixo do chat mudou com a decisão do autor |
| 50 CHANGELOG, `06-case` | ok, L | entrada de 10/12; `docs/06-case.md` não mudou |
| 51 termos de origem | ok | busca vazia no diff |

## Testes que mudaram

Batem com a tabela "Testes" do plano: os quatro de `tests/test_equipe.py` (`:136`, `:153`, `:211`, `:318`), os dois que fixam as chaves da pessoa em `GET /api/equipe` (com `situacao`), um em `tests/test_pessoas.py`, a soma em `tests/test_usage.py`, e `NOTICE` em `test_equipe.py`, este pela decisão do autor da S5. `tests/test_cargo.py` também mudou, pela decisão do autor da S2, registrada em "Settled mid-build". Nenhum outro teste existente mudou.
