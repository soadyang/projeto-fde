# Review: resposta formatada

Revisão de `403483a..5304cc9` (um commit: `web/src/components/Resposta.tsx` novo, `web/src/components/Turno.tsx` com uma linha trocada, o `request.md`) mais o que estava sem commit (só as linhas `**Review:**` deste `request.md` e do `modelo-quente/request.md`). Spec: `request.md`, itens 1 a 7. Revisor: subagente novo. Nenhum código, commit, serviço ou dado foi alterado nesta revisão.

## Verdict

**Pronta, com três achados baixos.** Os sete itens da spec passam com as respostas de verdade do banco da demo, no chat e na leitura do gestor, em 1440 e 390 px, claro e escuro. Nenhum `**` nem `#` à vista, nenhum HTML interpretado, nenhum link, a pergunta segue crua, nenhum erro de console depois de entrar. O que falha está fora dos casos que o banco tem hoje: combinações de marcação que a spec não lista uma a uma (`***x***`, negrito que atravessa a quebra de linha, `__` colado em palavra) deixam marcação à vista ou somem com um `_` de texto. Nenhuma regra da spec tem teste automático, porque o `web/` não tem executor de teste; a prova é só o uso no browser.

## Rodado

- O bundle servido em `localhost:8000` é o do commit: `vite build` do código atual para a pasta temporária dá o mesmo `index-C-Ud_3AS.js` que o Compose serve. `tsc --noEmit` passa.
- Browser (playwright-core, Chromium headless), login com o helper da sessão. Entrar grava uma linha de sessão no banco da demo; nada mais foi escrito. Nenhuma pergunta foi feita.
- Chat da Carla Nunes, conversas plano detalhado (4), análise de riscos (11), CPF (1), PDF (10) e CNPJ (13), em 1440x900 claro e escuro e 390x844 claro e escuro: 20 telas, cada uma no topo e rolada até o fim. Em todas: 0 `**`, 0 linha começando com `#`, 0 crase no texto visível; listas `ol` com o número certo de itens (5, 6, 3); na do CPF, 6 `ul` dentro de `li`.
- Leitura do gestor do Jurídico (Igor Bastos), as mesmas quatro conversas da Carla, nos mesmos quatro tamanhos: 16 telas, 0 `**`, 0 `#`.
- Console: depois do login, nenhum erro nem aviso em nenhuma das 36 telas. O único erro é o `401` de `GET /api/sessao` na tela de entrada, antes do login, que vem do boot do app e é anterior a esta feature.
- Casos sintéticos: a resposta da conversa 12 trocada no browser por `page.route` (só a resposta do `GET /api/conversas/12`, o banco não foi tocado), em 1440 px claro e escuro. Resultado por caso no próximo bloco.
- Não rodei `python -m pytest`: o diff não toca em `switch/` nem em `tests/`.

Capturas e JSON em `C:\Users\YANGOL~1\AppData\Local\Temp\claude\s\210178801732\scratchpad\e2e\out\` (`rf-*.png`, `rf-carla.json`, `rf-stub.json`), fora do repositório.

## Spec, item por item

1. **Formatação.** Passa. Stub: `**a**`, `__a__` viram `<strong>`; `*a*`, `_a_` viram `<i>`; `` `a` `` vira `<code>` do Typography; `#` a `######` com espaço viram `h5`; `-`, `*`, `+` viram `ul`; `3.` abre `<ol start="3">`; recuo de 2 e 3 espaços aninha `ul` e `ol` dentro do `li`; o bloco entre crases triplas vira `pre` com `**nao** # x <b>y</b>` intacto; `---` vira `Divider`; linha em branco separa `Paragraph`, quebra simples vira `<br>`.
2. **Nenhuma marcação à vista; texto comum como está.** Passa nos dados reais e nos casos que o item cita (`um * sozinho`, `snake_case`, `2 * 3`, `a*b*c`, `5*3*2`, `x_y_z`, `**` solto aparecem como vieram). Falha em combinações: ver B1, B2.
3. **HTML e link como texto.** Passa. `<b>x</b>`, `<script>…</script>` e `<img onerror=…>` aparecem como texto, o script não roda (a variável global que ele setaria ficou `null`), 0 elemento `<a>`, `[texto](url)` aparece como está. O componente só cria elementos React; não há `dangerouslySetInnerHTML`. Um detalhe no mesmo caso entra em B3.
4. **Pergunta sem formatação.** Passa. Com a pergunta trocada por `**nao formatar** # nada <b>x</b> \`y\`` e `- item` na linha de baixo, ela aparece crua, com a quebra. `Pergunta` não mudou no diff.
5. **Tokens.** Passa. `Resposta.tsx` não tem cor; o único estilo solto é margem e o `gap`. O título da resposta é `h5` de 16 px; o título da conversa é `h4` de 20 px, no chat e na leitura. O `pre` dentro do `<Typography>` recebe o estilo de código do antd (fundo `rgba(150,150,150,.1)`, fonte de código do tema), conferido em `web/node_modules/antd/es/typography/style/mixins.js:127-145` e no estilo computado; o código em linha é `Typography.Text code`.
6. **Prova no browser.** Passa, ver "Rodado". As capturas mostram listas, negrito e o código `Ano > Mês > Colaborador` legíveis em claro e escuro; em 390 px nada sai da coluna.
7. **Regra intocada.** Passa. `git diff --stat 403483a` lista só `web/src/components/` e os dois `request.md`.

## Testes das regras

Não há. `web/package.json` não tem executor de teste, e nenhum teste cobre `Resposta.tsx`. Se o parser deixasse de tirar os `**` ou passasse a interpretar HTML, nada falharia; só o uso no browser pegaria. O `CLAUDE.md` pede que a regra que muda resultado more numa camada que o teste alcança. Aqui a regra é de apresentação e a spec só pediu prova no browser (item 6), e o autor escolheu não trazer dependência nova; registro como lacuna para o autor decidir (um executor como o Vitest seria dependência nova de desenvolvimento), não como falha da rodada.

## Findings

### Baixo

**B1. `***x***` deixa dois asteriscos à vista.**
`web/src/components/Resposta.tsx:108`. O negrito casa `***ambos**` primeiro e o resto não fecha itálico. Stub: `***ambos***` sai como `<strong>*ambos</strong>*`, texto visível `*ambos*`. Negrito com itálico dentro (`**a *b* c**`) funciona. Os modelos da demo não usaram `***` nas respostas do banco; o Gemini costuma usar em ênfase forte.

**B2. Negrito ou itálico que atravessa uma quebra de linha fica cru.**
`web/src/components/Resposta.tsx:183-188`: o `inline` roda linha a linha. Stub: `**negrito que` / `continua** na outra linha` aparece com os dois `**`. Nenhuma resposta do banco tem isso hoje.

**B3. `__` colado em palavra vira negrito e come os sublinhados.**
`web/src/components/Resposta.tsx:108`: o `_` simples tem a guarda `(?<![\w_])…(?![\w_])`, o `__` não tem. Stub: no texto `window.__xss=1 … window.__xss=2` o trecho entre os dois `__` saiu em negrito e os quatro `_` sumiram. O mesmo vale para `a__b … c__d`. O item 2 pede que texto que não é marcação apareça como está; nomes com `__` fora de crase são raros em resposta de negócio, por isso baixo.

### Notas, sem pedido de correção

- Tabela em Markdown (`| a | b |`) aparece como texto com as barras. A spec não pede tabela; se um modelo responder em tabela, as barras ficam à vista.
- `#` sozinho na linha aparece como `#`, e `- ` sem texto vira um marcador vazio. Fora dos casos da spec.
- `-`, `*` e `+` separados por linha em branco viram uma lista só. Visualmente é igual.
- O `401` de `/api/sessao` na tela de entrada é o boot do app checando a sessão; é anterior a esta feature e não aparece depois do login.
- O `.specs/STATE.md` ainda descreve o achado (a) do item 28 como aberto; a rodada não registrou lá que ele foi resolvido em `5304cc9`.
