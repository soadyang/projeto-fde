# Pedido: turnos por rota por pessoa no "Uso" do gestor

Recebido em 08/12/2026, do autor, por escrito no chat. Nenhuma captura veio junto. O pedido traz duas rodadas; esta é a rodada 2, começada depois de a rodada 1 fechar (`.specs/features/frase-bloqueio-uso/`, enviada ao GitHub). Texto como chegou:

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

## Levantamento (08/12/2026, antes das perguntas)

Lido no código, não rodado.

- **Onde.** `PeopleTable` (`web/src/pages/Uso.tsx:220-239`) é a tabela por pessoa dentro de cada `SectorCard` (`:241-277`). O gestor vê só o cartão do setor dele; o administrador vê um cartão por setor (`Equipe`, `:398-443`). É a mesma tabela nas duas visões, sem prop de perfil.
- **Dado.** Cada `PessoaUso` já traz `turns: Turnos` (`web/src/api.ts:40-58`; `{ numero, simples, forte }`), montado no `switch/usage.py` com o mesmo `_add` que soma o setor. Nada muda no `switch`, nos testes do pytest nem no contrato de `/api/uso`.
- **Padrão que já existe.** O total do setor e o da empresa mostram os turnos por rota com o componente `Rotas` (`Uso.tsx:107-118`): três `Tag` em pílula, "número N", "simples N", "forte N". A coluna nova reaproveita esse componente, para a pessoa e o setor se lerem do mesmo jeito.
- **Arquivos.** Só `web/src/pages/Uso.tsx`. Sem porta de mão única: uma coluna a mais, que sai com um revert.
- **Teste.** O `web/` não tem executor de teste; a regra (contar turnos por rota) já mora no `switch` e tem teste (`tests/test_usage.py`). A tela é provada no browser.
- **Leitores afetados.** Nenhum: a tabela só é desenhada no `Equipe`; o colaborador vê `Proprio`, que já mostra os turnos dele com `Rotas`.

## Decisões do autor

Cada uma foi perguntada com recomendação, em 08/12/2026; a resposta está nas palavras da opção escolhida.

1. **Visões.** "Nas duas (Recommended)": a coluna aparece no "Uso" do gestor e no do administrador. Motivo da recomendação: o PRD:154 dá ao administrador "os mesmos números", ele já vê as outras colunas por pessoa, e a tabela fica sem condição por perfil.
2. **Coluna.** "Pílulas, depois de Tokens (Recommended)": uma coluna "Turnos por rota", logo depois de "Tokens", com as três pílulas do componente `Rotas` que o total do setor já usa. A rolagem horizontal da tabela passa de 680 para cerca de 900 px.

## Frase da tela

Só o título da coluna: "Turnos por rota", as palavras do PRD:153. Passou pela `humanizer` sem mudança (três palavras, nenhuma marca). As pílulas repetem os rótulos que já existem ("número", "simples", "forte").

## Design

- **Elemento focal.** Não muda: o cartão amarelo do setor ou da empresa no topo de "Uso". A coluna nova é leitura de apoio: em dois segundos, numa linha, quantas perguntas daquela pessoa foram para cada rota.
- **Padrões compostos.** `Rotas` (`web/src/pages/Uso.tsx:107-118`), as pílulas `Tag variant="filled"` com `borderRadius: 999` e `className="tabular"`; a coluna segue o formato das vizinhas em `PeopleTable` (`Uso.tsx:231-237`).
- **Motion.** Nenhum novo. A entrada do cartão já é `Reveal`; a tabela não anima.
- **Estados.** Carregando, erro e vazio já existem no bloco e na tabela (`TableSkeleton`, `BlockError`, "Nenhuma pessoa neste setor.") e não mudam. Pessoa sem turno no mês mostra "número 0", "simples 0", "forte 0", como o total do setor.
- **Claro e escuro.** As pílulas usam o token do tema (`variant="filled"`), sem cor própria; a tabela fica fora do cartão amarelo, então `onAccent` não entra.

## Sources

| Componente e prop | Onde foi confirmado |
| --- | --- |
| `Table` `columns`, `pagination`, `size` | `web/node_modules/antd/es/table/InternalTable.d.ts:49-52` (antd 6.7.0 instalado) |
| `Table` `scroll` | `web/node_modules/antd/es/table/InternalTable.d.ts:59` |
| coluna `title`, `align` | `web/node_modules/antd/es/table/interface.d.ts:113` e `:188` |
| coluna `key`, `render` | `web/node_modules/@rc-component/table/lib/interface.d.ts:30` e `:94` |
| `Tag` `variant` | `web/node_modules/antd/es/tag/index.d.ts:30` |
| `Flex` `gap`, `wrap` | `web/node_modules/antd/es/flex/interface.d.ts:10` e `:14` |

## O que tem de ser verdade

1. No "Uso" do gestor e no do administrador, a tabela por pessoa de cada setor tem a coluna "Turnos por rota", logo depois de "Tokens", com "número N", "simples N" e "forte N" daquela pessoa no mês.
2. Os números de cada pessoa somam o que o total do setor mostra no cartão (a desativada, quando aparece, entra na soma como já entra hoje) e batem com os turnos dela em "Registros" e no "Uso" dela, quando colaboradora.
3. Nenhuma outra coluna, bloco ou frase de "Uso" muda; o "Uso" do colaborador não muda.
4. Em 1440 e 390 px, claro e escuro, a tabela continua legível: em 390 px rola na horizontal dentro do cartão, sem estourar a página.
5. O diff de código é só `web/src/pages/Uso.tsx`. `switch/`, `tests/` e `data/` ficam fora.

## Build (08/12/2026, Opus 5.5)

- **Mudança.** `web/src/pages/Uso.tsx`, em `PeopleTable`: a coluna "Turnos por rota" (`key: "turnos"`), depois de "Tokens", desenha `<Rotas turns={row.turns} />`; a rolagem horizontal da tabela foi de 680 para 900 px.
- **Gates.** `npx tsc -b` e `npm run build` em `web/`: saída 0. `python -m pytest`: 642 passando, sem mudança no `switch` nem nos testes; `data/switch.db` por `stat` igual antes e depois.
- **Browser.** O mesmo `create_app` descartável da rodada 1 na porta 8099 (banco no scratchpad, gateway falso), com o `web/dist` novo. Helena (gestora): só o cartão do Financeiro, coluna depois de "Tokens", Ana "número 1, simples 3, forte 1", Helena "0, 0, 1", Bruno "0, 1, 1"; a soma dá o total do setor no cartão ("número 1, simples 4, forte 3"). Administrador: a mesma coluna nos três setores; Jurídico e RH com zeros e "nenhum uso neste mês". Os turnos batem com `GET /api/registros`, o que a tela "Registros" lê (Ana 1/3/1, Helena 0/0/1, Bruno 0/1/1). Vistos Helena em 1440 claro e 390 escuro, o administrador em 1440 escuro e 390 claro. Em 390 px a tabela rola dentro do cartão (900 px de rolagem em 302 px visíveis) e a página não estoura (375 px de largura); as três pílulas quebram em duas linhas dentro da coluna. O console só tem o 404 do favicon. `.playwright-mcp/` apagado.

**Review:** sent at a2b963f

**Fix pass:** done - só a O1, por decisão do autor ("Só a O1 (Recommended)"): `tests/test_usage.py` ganhou `test_each_person_turns_by_route_add_up_to_the_sector`, com três pessoas do Financeiro em rotas diferentes, que afirma os turnos por rota de cada uma e que a soma dá o total do setor. O revisor sugeria uma linha no teste do administrador, mas lá só a Ana tem turno, e a soma passaria mesmo com a regra errada; por isso um teste próprio. Com ele, `tests/` entra no diff desta rodada, contra o ponto 5 de "O que tem de ser verdade", pela decisão do autor no passe. O2 (a coluna "Pessoa" não fixa em 390 px) fica: a demonstração é em tela larga e o defeito já existia com Custo e Limite. `python -m pytest`: 643 passando, `data/switch.db` igual por `stat`. O servidor descartável da 8099 foi parado, o banco descartável e `.playwright-mcp/` apagados.
