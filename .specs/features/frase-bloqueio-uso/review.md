# Revisão: frase de 100% em "Uso"

**Revisado:** os commits depois de `e610ecf`: `3524cc9` (a mudança e o teste) e `7906a1b` (a linha **Review:**). Nada sem commit.
**Revisor:** subagente novo do Opus 5.5, que não escreveu o código (AD-004). Lidos: `request.md` (a única especificação, sem `plan.md`), o diff inteiro, `switch/limits.py` (`forte_block`, `percent`), `switch/conversa.py` (`account_view`), `switch/usage.py` (`report`, `_colaborador`), `switch/page.py:250-262`, `web/src/components/BarraUso.tsx`, `web/src/pages/Inicio.tsx:180-225` e `web/src/pages/Uso.tsx:445-492`.
**Veredito:** aprovado, sem bloqueador. Os quatro pontos de "O que tem de ser verdade" passam. Quatro observações, nenhuma pede mudança de código antes da tag.

## O que foi rodado

- `python -m pytest`: 641 passando. `data/switch.db` só por `stat`, igual antes e depois (86016 bytes, mtime 1796688913). O arquivo não foi aberto.
- O teste novo contra o código antigo: cópia descartável de `switch/` e `tests/` (por `git archive`) no scratchpad, com o `switch/usage.py` de `e610ecf`. Resultado: 4 de 8 falham, exatamente os de 100% e 120% (Ana e Helena). Com o código novo, 8 de 8 passam.
- Mutação na mesma cópia, uma de cada vez, para ver se o teste pega a regra errada:
  - `pct >= 100` trocado por `pct > 100`: 2 falhas (os casos de 100% exatos).
  - a frase do gestor trocada pela do colaborador: 2 falhas (Helena a 100% e 120%).
  - o limiar de 80 trocado por 81: 2 falhas (Ana e Helena a 80%).
  - o aviso para qualquer percentual: 1 falha (Ana a 79%).
- Caso de borda na mesma cópia: tirar o teto do setor com a pessoa acima do limite (`PUT /api/setores/financeiro/teto` com `null`) volta 422, então o estado "limite sem teto" não se alcança por essa rota (ver O4). Limite 0: "Uso" e chat dão a mesma frase de 100%.
- `npx tsc -b` e `npm run build` em `web/`: saída 0. `git diff --name-only e610ecf..HEAD -- web data`: vazio.
- Procura dos nomes da origem no diff `e610ecf..HEAD`: nada. Autor dos dois commits: o e-mail pessoal; mensagem em pt-BR.
- Browser pelo MCP `playwright`, no servidor descartável que já estava de pé na porta 8099 (`create_app` real servindo `web/dist`, `SWITCH_DEMO=1`, senha sintética, banco descartável no scratchpad, gateway falso de texto fixo; semeado por `serve.py` com Ana a 120%, Helena a 104% e Bruno a 84%). Sem stub de resposta. Mudou só o banco descartável: uma pergunta enviada pelo chat como Ana. A porta 8000, o Compose e `data/switch.db` não foram tocados; nenhum modelo foi chamado. Este revisor não subiu servidor próprio, então não parou nenhum; o da 8099 é de quem chamou. O browser foi fechado e `.playwright-mcp/` apagada no fim.

## Capturas

Não há: o pedido veio sem captura (`request.md:3`). A tela foi conferida contra o texto do pedido e contra o Início e a barra do chat da mesma pessoa.

## O pedido, frase a frase

| Pedido | Como está |
| --- | --- |
| "com a pessoa acima de 100% do limite, a tela 'Uso' mostra 'bloqueado' e, embaixo, 'Aviso: você atingiu 80%...'" (o defeito) | Corrigido. Ana a 120%: "Uso" mostra "120%", "bloqueado", "3.000 / 2.500 tokens" e "Você atingiu 100% do seu limite mensal na rota forte. Peça aumento ao gestor do seu setor." Lido depois de a contagem parar. |
| "A causa é `switch/usage.py:260`" | É ali a mudança: `switch/usage.py:262-266`. |
| "em 'Uso', a frase embaixo do limite é a mesma que o chat mostra para aquela pessoa naquele estado" | Atendido. Ana: "Uso", Início e a barra do chat com a mesma frase de 100%, em 1440 px escuro, 390 px escuro e 390 px claro (o 1440 claro foi lido pelo texto de `main`), antes e depois de uma pergunta enviada pelo chat ("Bom dia de novo", rota simples). |
| "Entre 80% e 100% fica o aviso de 80%" | Atendido. Bruno a 84%: as três telas mostram "Aviso: você atingiu 80% do seu limite mensal na rota forte." e "acima de 80%". |
| "A partir de 100% vem a frase de 100% do perfil dela" | Atendido. `GET /api/uso` como Helena: Ana com `AT_LIMIT_COLAB`, Helena (104%) com `AT_LIMIT_GESTOR`; o Início e o chat da Helena mostram a frase do gestor. A Helena vê `Equipe` em "Uso", que não mostra esta frase; a frase dela em "Uso" só se vê pela API e pelo teste. |
| "Abaixo de 80% não há frase" | Atendido no teste (Ana a 79%). Não visto no browser (ver O1). |
| "Nenhuma outra tela muda de texto" | Atendido, com a exceção aceita pelo autor (decisão 1, a V1). Leitores do campo conferidos por grep: só `Uso.tsx:491` e `switch/page.py:261`. A `PeopleTable` não lê `warning`. A V1 em `/uso`, como Ana, agora mostra a frase de 100% em `#limit-warning`; como Bruno, o aviso de 80%. |
| "conserto de bug começa por um teste que reproduz o bug (falha antes, passa depois) ... com dado sintético" | Atendido e reproduzido nesta revisão (4 falhas no código antigo, 0 no novo). E-mails e números sintéticos. |
| "confira quem mais lê o campo warning ... e diga no request.md se algum outro leitor é afetado" | Atendido. O levantamento do `request.md` bate com o grep desta revisão e nomeia a V1 como afetada. |
| "Gates: python -m pytest (são 633 ...), npx tsc -b e npm run build" | Atendido: 641 (633 + 8 novos), tsc e build com saída 0. |
| "Commit e push pela AD-040 ... Registre cada rodada num item novo da 'Próxima sessão' do STATE" | Commit e item 69 do `STATE.md` feitos. O push não foi feito: `main` está 2 à frente de `origin/main` (ver O3). |

## Testes contra as regras

- **Frase de 80% a 99%, de 100% por perfil, nada abaixo de 80%** (`test_uso_shows_the_same_limit_sentence_as_the_chat`, `tests/test_inicio.py:225-245`). Falharia se a regra estivesse errada: as quatro mutações acima foram pegas. O teste também compara com `GET /api/conta`, então pega uma mudança do chat que não viesse junto em "Uso".

## Observações

**O1 (baixa): "abaixo de 80% não há frase" não foi visto no browser.** O seed da 8099 não tem pessoa com limite abaixo de 80%, e nem o build nem esta revisão olharam esse estado na tela. O teste cobre a API (Ana a 79% dá `None`), e o front só mostra a frase quando o campo vem preenchido (`Uso.tsx:491`). Recomendação: deixar.

**O2 (baixa): o teste não tem o gestor abaixo de 80%.** Uma regra errada só para o gestor abaixo de 80% passaria. O caso da Ana a 79% pega o erro geral. Recomendação: deixar, ou acrescentar `(HELENA, 1999, None)` no passe de correção, uma linha.

**O3 (informação): os dois commits não foram para o GitHub.** O pedido diz "Commit e push pela AD-040"; `git status -sb` mostra `main...origin/main [ahead 2]`. Pode ser de propósito, esperando o passe de correção. Recomendação: o push depois do passe de correção, com o commit dele.

**O4 (informação): "Uso" calcula o percentual só pelo limite, e o chat também olha o teto.** Com o setor sem teto e a pessoa com limite acima de 100%, o chat fica em `sem_limite` e mostra a frase do teto (`NO_CAP`), e "Uso" mostraria "bloqueado" e a frase de 100%. Antes da mudança mostraria o aviso de 80%, então a diferença já existia. Pela API o estado não se alcança: tirar o teto volta 422. Não foi conferido se um setor que nunca teve teto pode ter pessoa com limite. Recomendação: deixar; fica fora do pedido.

## Sem verificar nesta revisão

- O estado abaixo de 80% na tela (O1).
- A frase do gestor na tela "Uso": o gestor vê `Equipe`, que não a mostra. Só pela API.
- O 1440 px claro por captura: lido só pelo texto de `main`.
- Leitor de tela, Firefox e WebKit.
