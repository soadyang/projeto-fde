# Revisão: turnos por rota por pessoa em "Uso"

**Revisado:** os commits depois de `f08b163`: `a2b963f` (a coluna) e `134117c` (a linha **Review:**). Nada sem commit.
**Revisor:** subagente novo do Opus 5.5, que não escreveu o código (AD-004). Lidos: `request.md` (a única especificação, sem `plan.md`), o diff inteiro, `web/src/pages/Uso.tsx:107-118` e `:220-277`, `switch/usage.py:206-290`, `.prd/chat-corporativo-com-switch.md:140-156`, os testes que tocam `turns` por pessoa e os tipos instalados citados em Sources.
**Veredito:** aprovado, sem bloqueador. Os cinco pontos de "O que tem de ser verdade" passam. Três observações, nenhuma pede mudança de código antes da tag.

## O que foi rodado

- `python -m pytest`: 642 passando. `data/switch.db` só por `stat`, igual antes e depois (86016 bytes, mtime 1796688913). O arquivo não foi aberto.
- `npx tsc -b` e `npm run build` em `web/`: saída 0. `git status` limpo depois.
- `git diff --stat f08b163..HEAD -- switch tests data`: vazio. Código mudado só em `web/src/pages/Uso.tsx` (+2 −1).
- Sources: as linhas citadas em `web/node_modules/antd/es/` (antd 6.7.0 instalado) e em `@rc-component/table/lib/interface.d.ts` conferidas uma a uma; todas trazem a prop dita (`columns`, `pagination`, `size`, `scroll`, `title`, `align`, `key`, `render`, `Tag variant`, `Flex gap`/`wrap`).
- Procura dos nomes da origem no diff `f08b163..HEAD`: nada. Autor dos dois commits: o e-mail pessoal; mensagens em pt-BR.
- Browser pelo MCP `playwright`, no servidor descartável que já estava de pé na porta 8099 (`create_app` real servindo `web/dist`, `SWITCH_DEMO=1`, senha sintética, banco descartável no scratchpad, gateway falso; semeado por `serve.py`). Nenhuma pergunta enviada, nada escrito no banco. Um único stub, só no browser: `window.fetch` trocado para acrescentar ao Financeiro uma pessoa sintética desativada com turnos 2/0/5, para ver o estado "desativada" que o banco não tem. Números lidos depois de a contagem animada parar. A porta 8000, o Compose e `data/switch.db` não foram tocados; nenhum modelo foi chamado. Este revisor não subiu servidor próprio. O browser foi fechado e `.playwright-mcp/` apagada no fim.

## Capturas

Não há: o pedido veio sem captura (`request.md:3`). A tela foi conferida contra o texto do pedido, contra `GET /api/uso`, `GET /api/registros` e o Início da mesma pessoa.

## O pedido, frase a frase

| Pedido | Como está |
| --- | --- |
| "o PRD:153 pede, por pessoa e no total do setor, os turnos por rota" | Atendido para os turnos. O total do setor já mostrava (`Rotas` no `SectorCard`); a pessoa agora mostra na coluna "Turnos por rota". |
| "A API já devolve o campo turns em cada pessoa ... a mudança é só no front" | Atendido. `switch/`, `tests/` e `data/` fora do diff. |
| "só os turnos por rota. O custo por modelo por pessoa fica fora" | Atendido. Nenhuma coluna de custo por modelo. |
| "Diga no request.md se a coluna aparece nas duas visões, com a sua recomendação, e me pergunte antes do build" | Atendido: "Decisões do autor", item 1, com a resposta "Nas duas (Recommended)". A ordem (pergunta antes do build) está só no texto do `request.md`; não há como conferir por commit, já que o `request.md` entrou junto com o código em `a2b963f`. |
| "Componente só do antd, com a prop conferida nos tipos instalados" | Atendido. `Table`, `Tag`, `Flex`; nenhum componente novo, a coluna reaproveita `Rotas`. Linhas de Sources conferidas. |
| "o request.md com as seções Design e Sources" | Atendido. |
| "A frase nova, se houver, passa pela humanizer" | Atendido no registro: só o título "Turnos por rota", palavras do PRD:153. |
| "A tela é usada no browser antes da fatia fechar" | Atendido no `request.md` e reproduzido nesta revisão (abaixo). |
| Gates "python -m pytest ..., npx tsc -b e npm run build" | Atendido: 642, tsc e build com saída 0. |
| "Registre cada rodada num item novo da 'Próxima sessão' do STATE" | Atendido: item 70. |
| "Commit e push pela AD-040" | Commit feito; push não: `main...origin/main [ahead 2]` (ver O3). |

## "O que tem de ser verdade"

1. **Coluna nas duas visões, depois de "Tokens".** Visto. Administrador: Financeiro, Jurídico e RH com cabeçalho `Pessoa | Tokens | Turnos por rota | Custo | Economia estimada | Limite (rota forte)`. Helena (gestora): só o cartão do Financeiro, mesma ordem. Ana "número 1, simples 3, forte 1"; Helena "0, 0, 1"; Bruno "0, 1, 1"; Jurídico e RH com zeros.
2. **Soma por pessoa = total do setor, e bate com Registros e com o "Uso"/Início da pessoa.** Visto. Soma 1/4/3, igual às pílulas do cartão ("número 1, simples 4, forte 3") e a `sectors[0].turns`. `GET /api/registros` como administrador, contando turnos por e-mail e rota: Ana 1/3/1, Helena 0/0/1, Bruno 0/1/1. Início da Helena 0/0/1 (total 1); Início da Ana 1/3/1 (total 5) e o "Uso" dela "número 1, simples 3, forte 1". Desativada (por stub): a linha aparece com a marca "desativada" e as pílulas 2/0/5; a soma no cartão vem do `switch`, que não mudou.
3. **Nada mais muda; o "Uso" do colaborador não muda.** Pelo diff, só a coluna e `scroll.x`. Ana vê o "Uso" próprio sem tabela por pessoa, com o limite, a frase de 100% e as pílulas dela.
4. **1440 e 390 px, claro e escuro.** Vistos: administrador 1440 claro e 390 escuro; Helena 1440 escuro e 390 claro. Em 1440 as pílulas cabem numa linha. Em 390 a tabela rola dentro do cartão (900 px de rolagem em 302 visíveis), a página fica em 375 px de largura e as pílulas quebram em duas linhas na coluna. Contraste legível nos dois temas.
5. **Diff só em `Uso.tsx`.** Conferido.

## Testes contra as regras

- **Turnos por pessoa saem só dos eventos dela** (camada `switch`, sem mudança nesta rodada): `test_turnos_match_uso_for_colaborador_and_gestor` (`tests/test_inicio.py:304-316`) compara a linha da Helena em `sectors[].people` com o Início dela, com turnos da Ana no mesmo setor. Falharia se a pessoa somasse eventos do setor ou de outra pessoa. `tests/test_cotacao.py:99` faz o mesmo para o colaborador.
- **Soma dos turnos por pessoa = turnos do setor:** sem teste. Há para tokens (`tests/test_usage.py:182`) e para custo com desativada (`tests/test_pessoas.py:707`), não para `turns`. Ver O1.
- **A coluna na tela (critérios 1, 3 e 4):** sem teste. O `web/` não tem executor; tirar a coluna, trocá-la de lugar ou desenhar `sector.turns` em vez de `row.turns` passaria por pytest, tsc e build. Provado só no browser, como o `request.md` diz. É a lacuna conhecida do item 68, ponto 5.

## Observações

**O1 (baixa): nenhum teste afirma que os turnos por pessoa somam o total do setor.** O critério 2 é verdade hoje porque pessoa e setor usam o mesmo `_add` sobre os mesmos eventos, e porque ninguém troca de setor nem o administrador tem turno em setor. Uma mudança que filtrasse eventos só de um lado passaria. Recomendação: deixar antes da tag (o `switch` não mudou nesta rodada); se quiser fechar, uma linha em `test_admin_sees_ana_turns_and_rh_stays_empty`, ao lado da soma de tokens.

**O2 (baixa): em 390 px, ao rolar a tabela, o nome some.** A coluna "Pessoa" não é fixa; com a rolagem indo de 680 para 900 px, quem rola até "Turnos por rota" vê as pílulas sem saber de quem são (captura do gestor em 390 claro). Já era assim para Custo e Limite antes desta rodada. Recomendação: deixar; a demonstração é em tela larga (item 68, ponto 3). Se mexer, `fixed: "left"` na coluna "Pessoa", conferido nos tipos instalados.

**O3 (informação): os dois commits não foram para o GitHub.** `git status -sb`: `main...origin/main [ahead 2]`. Deve ser de propósito, esperando o passe de correção. Recomendação: push depois do passe de correção, com o commit dele.

## Sem verificar nesta revisão

- Um setor com uma pessoa desativada de verdade no banco (só por stub no browser).
- Os estados de carregando e erro do bloco com a coluna nova (não mudaram no diff; não forçados).
- Leitor de tela, Firefox e WebKit.
