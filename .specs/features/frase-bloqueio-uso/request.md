# Pedido: a frase de 100% em "Uso"

Recebido em 08/12/2026, do autor, por escrito no chat. Nenhuma captura veio junto. O pedido traz duas rodadas; esta é a rodada 1. Texto como chegou:

---

Duas correções pequenas antes da tag, decididas por mim na lista "O que pesa na banca" da conferência de 08/12 (item 68 do .specs/STATE.md e .specs/evaluations/p0-p1-prd-inteiro-20261209T010206Z.md, seção "O que pesa na banca"). Rode no Opus 5.5, pela AD-004. Se a sessão abriu em outro modelo, avise antes de começar. O main está em e610ecf, igual ao GitHub, com a árvore limpa.

Leia antes: o .specs/STATE.md (AD-004, AD-035, AD-040, AD-047 e o item 68), o CLAUDE.md, o PRD (.prd/chat-corporativo-com-switch.md:140-141 e :153) e a skill tlc-spec-lean. Trabalhe do que está escrito, não da memória de outra sessão.

São duas rodadas separadas do tlc-spec-lean, pelo caminho curto (até três arquivos, sem porta de mão única, sem plan.md), cada uma com o seu request.md, o seu commit, um revisor num subagente novo (Agent tool) que não escreveu o código e o seu passe de correção. Faça a 1 inteira antes de começar a 2.

Rodada 1: a frase de 100% em "Uso" (.specs/features/frase-bloqueio-uso/)
- O defeito: com a pessoa acima de 100% do limite, a tela "Uso" mostra "bloqueado" e, embaixo, "Aviso: você atingiu 80% do seu limite mensal na rota forte.", enquanto o Início e o chat, para a mesma pessoa e o mesmo estado, mostram a frase de 100% (AT_LIMIT_COLAB ou AT_LIMIT_GESTOR, em switch/limits.py). A causa é switch/usage.py:260, que põe WARNING para qualquer percentual a partir de 80. Existe desde 70419b8.
- O que tem de ser verdade: em "Uso", a frase embaixo do limite é a mesma que o chat mostra para aquela pessoa naquele estado. Entre 80% e 100% fica o aviso de 80%. A partir de 100% vem a frase de 100% do perfil dela. Abaixo de 80% não há frase. Nenhuma outra tela muda de texto.
- Pelo CLAUDE.md, conserto de bug começa por um teste que reproduz o bug (falha antes, passa depois), na camada que o pytest alcança, com dado sintético.
- Antes de mudar, confira quem mais lê o campo warning de usage.report (grep em switch/ e web/src/) e diga no request.md se algum outro leitor é afetado.

Rodada 2: turnos por rota por pessoa no "Uso" do gestor (.specs/features/uso-turnos-por-pessoa/)
- O que falta: o PRD:153 pede, por pessoa e no total do setor, os turnos por rota. A tabela por pessoa (PeopleTable em web/src/pages/Uso.tsx:220-239) mostra tokens, custo, economia estimada e limite, mas não os turnos por rota. A API já devolve o campo turns em cada pessoa (PessoaUso em web/src/api.ts); a mudança é só no front.
- Decisão minha: só os turnos por rota. O custo por modelo por pessoa fica fora, porque mexe no contrato de /api/uso.
- A tabela é a mesma para o gestor e o administrador. Diga no request.md se a coluna aparece nas duas visões, com a sua recomendação, e me pergunte antes do build.
- Componente só do antd, com a prop conferida nos tipos instalados (web/node_modules/antd/es/), e o request.md com as seções Design e Sources que o CLAUDE.md pede para tela. A frase nova, se houver, passa pela humanizer.
- A tela é usada no browser antes da fatia fechar, como abaixo.

Nas duas rodadas
- Gates: python -m pytest (são 633; data/switch.db só por stat, antes e depois), npx tsc -b e npm run build em web/.
- No browser: o switch real (create_app) servindo web/dist numa porta que não seja a 8000, com SWITCH_DEMO=1, senha sintética, banco descartável no scratchpad e gateway falso de texto fixo. O SWITCH_DB_PATH aponta para o banco descartável antes do import de switch.api. Leve uma pessoa acima de 100% e confira "Uso", Início e chat batendo entre si, em 1440 e 390 px, claro e escuro. Os números de "Uso" sobem em contagem animada: leia depois de ela parar. No fim, pare o servidor e apague o que o browser deixou em .playwright-mcp/.
- Não abra data/switch.db, não suba o Compose, não toque na porta 8000 e não chame modelo.
- O revisor recebe só o request.md da rodada e o prompt fixo da skill. Os achados dele chegam a mim com recomendação, e eu decido o passe de correção.
- Commit e push pela AD-040: git status, procura dos nomes da origem no stage, mensagem em pt-BR passada pela humanizer. Registre cada rodada num item novo da "Próxima sessão" do STATE.

Ao terminar, diga os próximos passos: o que depende de mim, o que vem em seguida e em qual modelo. O esperado é: (1) o plano do "Uso de preparação" no Fable 5.2, com o pedido já escrito, junto da decisão do banco da demo (item 28, ponto c); (2) a tag v1.0 em 12/12/2026, com o meu sim para esse ato.

---

## Levantamento (08/12/2026, antes de mudar)

Lido no código e rodado onde diz.

- **Base.** `python -m pytest` em `e610ecf`: 633 passando; `data/switch.db` por `stat` igual antes e depois (86016 bytes, mesmo mtime).
- **Quem decide a frase do chat.** `switch.conversa.account_view` (AD-035): `estado` é `bloqueio` a partir de 100%, `aviso` de 80% a 99%; a barra do chat (`web/src/components/BarraUso.tsx:55-64`) e o Início (`web/src/pages/Inicio.tsx:192`) mostram `aviso` (a frase de 80%) no estado `aviso` e `mensagem` (de `forte_block`: `AT_LIMIT_COLAB` ou `AT_LIMIT_GESTOR`) no estado `bloqueio`. O percentual é a divisão inteira de `switch.limits.percent`.
- **Quem lê o campo `warning` de `usage.report`** (grep em `switch/` e `web/src/`):
  - `switch/usage.py:525`, `_colaborador`: copia o campo da linha da pessoa para `person.warning` em `GET /api/uso` do colaborador.
  - `web/src/pages/Uso.tsx:491`, `Proprio`: mostra `person.warning` embaixo do limite. É a tela do defeito. Só o colaborador vê `Proprio`; o gestor e o administrador veem `Equipe`, e a `PeopleTable` não lê `warning`.
  - `web/src/api.ts:55` e `:119`: só o tipo.
  - `switch/page.py:261`, `render_colaborador`: o HTML da V1 mostra o mesmo campo, em `#limit-warning`. **Este leitor é afetado**: para o colaborador acima de 100%, a página da V1 passaria a mostrar a frase de 100% no lugar da de 80%.
  - Os outros `warning` do grep não leem este campo: `switch/limits.py:122` e `switch/api.py:625-877` são o rodapé do turno da V1 (`usage_counter`), que não passa por `usage.report`; o resto é `message.warning` e token de cor.
- **Arquivos.** `switch/usage.py` (a regra) e um teste em `tests/test_inicio.py`, que já tem o colaborador e o gestor com limite e consumo sintéticos e compara com `GET /api/conta`. Sem porta de mão única: sem contrato novo, sem banco, o campo continua com o mesmo nome e o mesmo tipo.

## Decisões do autor

1. **O HTML da V1** (08/12/2026). Pergunta: corrigir `switch/usage.py:260` faz a V1 (`switch/page.py:261`) mostrar a frase de 100% no lugar da de 80% para o colaborador acima do limite, o que contraria ao pé da letra "nenhuma outra tela muda de texto". Recomendação: a V1 acompanha, um só ponto de verdade, sem arquivo a mais. Resposta do autor: "V1 acompanha (Recommended)". A V1 é a exceção aceita à frase "nenhuma outra tela muda de texto"; nenhuma tela da interface nova além de "Uso" muda.

## O que tem de ser verdade

1. Em `GET /api/uso`, a frase da pessoa (`warning`) é: nenhuma abaixo de 80%; `WARNING` de 80% a 99%; `AT_LIMIT_COLAB` para o colaborador e `AT_LIMIT_GESTOR` para o gestor a partir de 100%. É a mesma frase que o chat mostra (`GET /api/conta`: `aviso` no estado `aviso`, `mensagem` no estado `bloqueio`).
2. A tela "Uso" do colaborador acima de 100% mostra "bloqueado" e, embaixo, a frase de 100%, igual ao Início e à barra do chat.
3. Um teste em `tests/test_inicio.py` falha antes da mudança e passa depois.
4. O diff de código é `switch/usage.py` e `tests/test_inicio.py`. `web/`, `data/` e o resto de `switch/` ficam fora.

## Build (08/12/2026, Opus 5.5)

- **Teste primeiro.** `test_uso_shows_the_same_limit_sentence_as_the_chat` em `tests/test_inicio.py`, oito casos (Ana colaboradora a 79%, 80%, 99%, 100% e 120%; Helena gestora a 80%, 100% e 120%), compara a frase de `GET /api/uso` com a de `GET /api/conta` e com a constante esperada. Rodado antes da mudança: 4 falharam, os de 100% e 120%, na linha de "Uso" ("Aviso: você atingiu 80%..." no lugar da frase de 100%); a frase do chat já estava certa.
- **Mudança.** `switch/usage.py`, na linha da pessoa de `report`: a partir de 100%, `AT_LIMIT_GESTOR` para o gestor e `AT_LIMIT_COLAB` para os outros; de 80% a 99%, `WARNING`; abaixo, nada. O percentual é o mesmo `percent` (divisão inteira) que o chat usa.
- **Gates.** `python -m pytest`: 641 passando (633 + 8 novos); `data/switch.db` por `stat` igual antes e depois. `npx tsc -b` e `npm run build` em `web/`: saída 0 (o front não mudou).
- **Browser.** `create_app` real na porta 8099 servindo `web/dist`, `SWITCH_DEMO=1`, senha sintética, banco descartável no scratchpad, gateway falso de texto fixo; teto do Financeiro 10.000, limite de 2.500 para Ana, Bruno e Helena; turnos sintéticos com Ana a 120% e Bruno a 84%. Ana: "Uso", Início e a barra do chat mostram "bloqueado" e "Você atingiu 100% do seu limite mensal na rota forte. Peça aumento ao gestor do seu setor.", em 1440 e 390 px, claro e escuro, lidos depois da contagem parar; uma pergunta enviada pelo chat ("Bom dia", rota simples) e a barra seguiu igual. Bruno: as três telas mostram o aviso de 80%. O console só tem o 404 do favicon e o 401 de `/api/sessao` antes de entrar. Helena (gestora) vê `Equipe`, que não mostra esta frase; a dela está coberta pelo teste.

**Review:** sent at 3524cc9

**Fix pass:** done - só a O2, por decisão do autor ("Só a O2 (Recommended)"): `tests/test_inicio.py` ganhou o caso `(HELENA, 1999, None)`, o gestor abaixo de 80% sem frase. O1 e O4 ficam: O1 é só a faixa abaixo de 80% não vista no browser, coberta pelo teste; O4 já existia antes e a API não deixa chegar no setor sem teto (422). `python -m pytest`: 642 passando, `data/switch.db` igual por `stat`.
