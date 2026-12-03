# Review: showcase-visual-proprio

Revisor: subagente novo, que não escreveu o código. Base `b213a91`, HEAD `ef19b2c`, mais o `plan.md` não commitado (só a linha `**Review:**`). Data: 2026-12-03.

## Veredito

**Precisa do passe de correção.** O pedido foi atendido no essencial: o showcase está em preto, amarelo e branco nos dois modos, na composição das duas referências binding, sem nome da origem, com a Archivo servida localmente, o `DESIGN.md` versionado e o teste de contraste no `pytest`. Três telas ainda reprovam o critério 22 (contraste e cor de antd), e uma delas mostra o azul padrão do antd. O `DESIGN.md` e o `STATE.md` afirmam coisas que o showcase não faz.

## Como foi conferido

- **Rodado:** `python -m pytest` (92 passed). `npx tsc -b --noEmit` em `showcase/` (saída 0; o `vite build` não foi rodado para não sobrescrever o `dist/` que o preview em 4173 serve; nenhum arquivo de `src/` é mais novo que `dist/index.html`). Efeito colateral: o `tsc` reescreveu `showcase/tsconfig.tsbuildinfo` (cache, fora do git).
- **Browser (Playwright, dev em 5173 e build em 4173):** `#/indicators` em 1440 e 390 px, claro e escuro, comparado com `12181e09…` e `original-e2e8e565…`. Varredura de contraste de texto e de cor azul nas 23 rotas, 1440 e 390 px, claro e escuro (script em `.playwright-mcp/rev-sweep.js`, fora do git). Foco por teclado em botão, campo, item de menu e aba nos dois modos. Rede da página para a fonte. Abas ocultas abertas à mão em Integrações e Monitoramento.
- **Estado que os dados não têm:** `simbolo.svg` e `logo.svg` foram simulados com `page.route` no browser (SVG de teste servido pelo stub). Nenhum arquivo foi criado em `showcase/public/logo/`.
- **Só lido, sem verificação possível:** o diff do `RELATORIO.md` (critério 29; fora do git, não há versão anterior para comparar); as três propostas de fonte mostradas ao usuário (critério 13; estão no chat, o registro está no plano e no STATE).
- Capturas da revisão em `.playwright-mcp/rev-*.png` (fora do git).

## Pedido, frase por frase

1. "showcase foi finalizado, esta atualizado com as cores da referencia?": agora sim, na base. Claro: lateral preta, conteúdo branco, pílula amarela com texto preto no item ativo (`rev-ind-light-1440.png` contra `12181e09…`). Escuro: grafite, cartão focal "Consolidado" amarelo com texto escuro, lateral um passo mais escura (`rev-ind-dark-1440.png` contra `original-e2e8e565…`). Os valores de `palette` em `showcase/src/theme/antd-theme.ts` contêm todos os hex do frontmatter do `DESIGN.md` (conferido por script). As exceções estão nos achados 1 a 4.
2. "pode escrever o plan.md do novo visual": feito e aprovado (`plan.md`, linha `**Approved**`), construído em cinco fatias commitadas.

## Achados

### 1. Passo atual do `Steps` ilegível no escuro (critério 22) — alta

Em `#/monitoring`, modo escuro, o número do passo em andamento ("3", "Monitorando") é `#111111` sobre `#494527` (`dark-accent-bg`): **1,95:1**. Vale para todo `Steps` em estado `process` no escuro. Causa provável: `colorPrimaryBg` virou `palette.accentBg[mode]` em `antd-theme.ts` e o texto do ícone segue `colorTextLightSolid` (`onAccent`). No claro o mesmo par é `#111111` sobre `#FFF8D8` e passa.
Evidência: `.playwright-mcp/rev-mon-dark-steps.png`; varredura `1440 dark monitoring` e `390 dark monitoring`.

### 2. Azul padrão do antd e tags sem contraste em Integrações > Webhooks (critérios 11 e 22, Gate "Tema" e "Cor") — alta

`showcase/src/pages/Integrations.tsx:640` usa as cores prontas do antd: `color={h.method === "POST" ? "blue" : h.method === "PUT" ? "gold" : "green"}`. No browser (claro):

| Tag | Texto | Fundo | Contraste |
| --- | --- | --- | --- |
| POST (`ant-tag-blue`) | `#0958D9` | `#E6F4FF` | azul do antd, que o `CLAUDE.md` proíbe |
| PUT (`ant-tag-gold`) | `#D48806` | `#FFFBE6` | ~2,8:1 |
| GET (`ant-tag-green`) | `#389E0D` | `#F6FFED` | ~3,4:1 |

O critério 11 só olha `showcase/src/theme/`, por isso passa no texto, mas o Gate do `DESIGN.md` ("Nenhum azul padrão do antd aparece, em nenhum estado") e o critério 22 reprovam. A varredura que o STATE cita (92 de 92) não pegou porque a aba Webhooks não abre sozinha.
Evidência: `.playwright-mcp/rev-integrations-post-tag.png`.

### 3. Contador do Pipeline abaixo de 4,5:1, e o teste não cobre o par (critério 22) — média

Em `#/pipeline`, claro, 1440 e 390 px, o contador da coluna "Negociação" é `light-tone-orange` (`#A84300`) sobre a tinta de 16% dele, por cima do cartão da coluna no `light-canvas`: fundo efetivo `rgb(228,212,199)`, **4,18:1**.
O `DESIGN.md` diz que os tons são "texto sobre a superfície e sobre a tinta de 16% dele", mas `tests/test_design_tokens.py` só testa os tons sobre `light-surface`/`dark-surface`. Sobre branco puro o par passa (~4,75:1); sobre o canvas, não.
Evidência: `.playwright-mcp/rev-pipe-light-badge.png`.

### 4. Caixa de seleção marcada fica amarela no claro, contra o `DESIGN.md` — média

`DESIGN.md`, Shapes: "O amarelo não vira contorno fino no claro: rádio e caixa marcados ficam em preto." Em `#/employees`, claro, a caixa marcada da linha da tabela tem fundo e borda `#FFD60A` sobre a superfície branca (~1,4:1 para o contorno; a marca preta por dentro fica visível). O `Radio` ganhou `colorPrimary` do texto no claro; o `Checkbox` só ganhou `colorWhite`. Ou o tema muda, ou a regra do `DESIGN.md` muda. Não é texto, então o critério 9 passa na letra.
Evidência: `.playwright-mcp/rev-checkbox-light.png`.

### 5. O STATE diz que os desvios estão no `DESIGN.md`, e não estão; o Gate não passa na letra (critérios 30 e 32) — média

O item 4 do `STATE.md` diz: "registrado no `DESIGN.md` como desvio e não como regra: o sobretítulo em caixa alta do `SectionTitle`, a seta ▲▼ em texto no `Delta`, o número de 32 px do `StatCard`". O `DESIGN.md` não tem seção nem frase de desvio (procurado por "desvio", "SectionTitle", "32 px"). E ele afirma o contrário do que o showcase faz:

- Don't: "abrir seção com rótulo pequeno em caixa alta acima do título". Em `#/indicators` aparece "FINANCEIRO" acima de "Receita × despesa operacional".
- Components > Cartões > KPI: "pílula de variação com seta de `@ant-design/icons`". O `Delta` desenha ▲▼ em texto (visível nos cartões de canal).

O critério 32 (arquivar o design system de referência) dependia de o Gate passar. O arquivamento foi feito (as duas pastas e a skill estão em `C:\Users\Yang Oliveira\WorkSpace\_arquivo-referencia\`, só `design-system/referencias/` ficou), mas com estes três pontos em aberto. Os achados 1 a 3 também reprovam os itens "Contraste" e "Tema" do Gate.

### 6. Cor nomeada solta na Timeline do Monitoramento (Gate "Cor") — baixa

`showcase/src/pages/Monitoring.tsx:278` e `:317` passam `"orange"` à `Timeline`. O antd 6 só traduz `blue`, `red`, `green` e `gray`; o resto vira CSS. No browser o ponto sai com `--ant-cmp-steps-item-icon-dot-color: orange` = `rgb(255,165,0)`, fora da paleta. O Gate proíbe "nome de cor solto no código da tela". `blue`, `green` e `red` na Timeline viram tokens do tema e estão certos.

### 7. `Brand` ainda existe em `showcase/src` (critério 8, na letra) — baixa

`showcase/src/pages/Login.tsx:574` tem `function Brand(...)`, a peça de nome e símbolo do login. O tipo `Brand` (`"platform" | "global"`) e a troca saíram; não há "Platform" nem `setBrand` em `src`. O critério diz que `Brand` "SHALL não existir mais em `showcase/src`". Renomear resolve, ou o critério aceita a diferença.

### 8. O teste deixa passar chave que falta fora da door 1 — baixa

`pair_failures` pula o par quando uma das chaves não existe ("key_failures já nomeia a chave que falta"), mas `key_failures` só confere `REQUIRED_KEYS`, a door 1. Tirar `light-tone-orange`, `light-error-bg` ou `dark-accent-bg` do frontmatter não derruba nenhum teste: os pares deles somem em silêncio.

### 9. Mudança alheia à feature dentro da S1 — baixa

O commit `1f78e8a` (S1) traz também a AD-026 e marca a AD-005 como "superseded by AD-026" (Open WebUI fora do projeto), que não tem relação com o visual. Os commits `5f418e8` e `7ee26e5` (documentos da banca e PRD) também estão no intervalo, mas são tarefas separadas e não foram julgados aqui.

### Observações, sem achado

- **Critério 22, console:** em dev, `#/integrations` loga `[G6 v5.1.1] The graph instance has been destroyed` e `Cannot read properties of undefined (reading 'draw')`. No build (4173) `#/people`, `#/integrations`, `#/workflows` e `#/monitoring` ficam sem erro. Já anotado no STATE e no `showcase/README.md`.
- **Critério 17:** nos cartões de unidade de `#/indicators`, o valor e a área do sparkline saem verdes, âmbar ou vermelhos pelo atingimento da meta. Leio como estado e não como série categórica, então passa.
- O plano fala em 22 rotas e o showcase tem 23 (`login` incluída). O STATE já diz 23.
- `showcase/README.md:3` ainda aponta para `../AGENTS.md`, que virou `CLAUDE.md` (AD-019). Já era assim antes desta rodada.

## Critérios

| # | Resultado | Evidência |
| --- | --- | --- |
| 1 | passa | `DESIGN.md` linhas 4–56; `test_design_md_has_every_color_key_as_hex` |
| 2 | passa | `TEXT_PAIRS` cobre os pares listados; `#767676` passa e `#777777` falha com "4.48:1" (`test_text_pair_at_4_48_fails_naming_pair_and_ratio`). Quebraria se o limite ou a fórmula de luminância estivessem errados |
| 3 | passa | `FOCUS_PAIRS`; `test_focus_below_3_fails_naming_pair` |
| 4 | passa | `test_yellow_link_on_light_surface_fails_and_dark_text_passes` faz os dois lados do exemplo |
| 5 | passa, com o furo do achado 8 fora da door 1 | `test_missing_key_and_bad_hex_are_named` |
| 6 | passa | abre em `light`; `rev-ind-light-1440.png` |
| 7 | passa | o switch alterna antd e gráficos juntos e volta ao claro (1440 e 390) |
| 8 | parcial | achado 7 |
| 9 | passa no texto | a varredura não achou texto amarelo sobre fundo claro; ver achado 4 para a caixa de seleção |
| 10 | passa | foco: botão e switch com contorno `#141414` no claro e `#FFD60A` no escuro; campo com borda no foco; aba com contorno no `ant-tabs-tab`; item de menu com contorno amarelo sobre a lateral preta |
| 11 | passa na letra | nenhum `#1677FF`/`#1890FF` em `theme/`; `colorInfo` e `colorLink` vêm da paleta. O azul aparece na tela: achado 2 |
| 12 | passa (tipos) | `tsc -b --noEmit` sai 0; `vite build` não rodado |
| 13 | não verificável | registro no plano e no STATE |
| 14 | passa | `public/fonts/Archivo-{400,500,600,700}.woff2` + `Archivo-OFL.txt`; escolha no STATE (AD-025) e no plano |
| 15 | passa | `typography:` e `test_design_md_has_every_typography_role` |
| 16 | passa | rede de `#/indicators`: só `localhost:5173/fonts/Archivo-*.woff2`, nenhuma requisição externa |
| 17 | passa | `chart-theme.ts`: `accent`, depois `accent2`, depois neutros; rampa sem verde nem vermelho |
| 18 | passa | deltas ▲▼ verde e vermelho; Alert e Result nos tokens de estado |
| 19 | passa em `#/indicators` | cartão "Consolidado" amarelo no escuro, demais em `dark-surface` |
| 20 | passa | nenhum hex nem `rgba()` solto em `showcase/src` fora de `theme/` e `mocks/` |
| 21 | passa | `rounded:` e `components:`; `test_design_md_component_radii_resolve` |
| 22 | **falha** | achados 1, 2 e 3 |
| 23 | passa | `showcase/public/logo/LEIA-ME.md` |
| 24 | passa | sem arquivo: o ícone aparece na lateral, no login, na galeria (4), no feedback e em integrações; nenhuma imagem quebrada |
| 25 | passa (stub) | com `simbolo.svg` simulado, as mesmas telas trocam o ícone pela imagem sem recarregar código |
| 26 | passa (stub) | sem arquivo: `Empty` "Nenhum logotipo ainda. Coloque logo.svg ou simbolo.svg em showcase/public/logo/"; com `logo.svg` simulado, a imagem e a legenda |
| 27 | passa | o grep do `CLAUDE.local.md` não acha nada |
| 28 | passa | `antd-theme.ts` exporta `antdTheme(mode)`; `INDEX.md`, `README.md` e `CLAUDE.local.md` apontam para ele |
| 29 | parcial | 156 capturas, todas de 2026-12-03, no tema novo (`01-indicators-1440-light.png` conferida); o diff do `RELATORIO.md` não pode ser verificado |
| 30 | parcial | seções presentes; os desvios que o STATE cita não estão lá (achado 5) |
| 31 | passa | nenhum termo da origem nem marca no `DESIGN.md` |
| 32 | feito, com o Gate em aberto | achado 5 |
| 33 | passa | `CLAUDE.md` troca a skill e o Gate pelo `DESIGN.md`; o `CLAUDE.local.md` fala do arquivado só na seção "Arquivado" |
| 34 | passa | itens 3 e 4 marcados como feitos, com a revisão pendente |
