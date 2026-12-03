# Showcase com identidade própria

**Approved**: 2026-12-02 - user: "aprovado, pode seguir com a S1"
**Settled mid-build:** S2, fonte: Archivo (SIL OFL 1.1), escolhida entre Archivo, Barlow e Atkinson Hyperlegible Next aplicadas a `#/indicators` em 1440 px - user: "Archivo, pode seguir com a S2" (2026-12-02); S3, decididas pelo construtor a partir das referências binding e da AD-021 ("o resto da paleta ... livre"): (a) no claro todos os cartões são brancos, o cartão focal amarelo é só do escuro (referência `12181e09…`); (b) os ícones da lateral ficam neutros, sem cor por grupo; (c) os acentos de categoria viram cinco tons (`brand`, `info`, `amber`, `orange`, `slate`), com `light-tone-*`, `dark-tone-slate` e a seleção amarelada `*-accent-bg` no `DESIGN.md`; `forest` e `rose` saem: onde eram estado passam ao token de sucesso ou erro, onde eram decoração passam a um tom; (d) no escuro, um passo de algoritmo devolve `colorPrimary`, `colorError`, `colorSuccess` e `colorWarning` ao valor do `DESIGN.md`, que o `darkAlgorithm` do antd trocava pelo tom 7 da paleta dele; (e) no claro, os variantes não sólidos do botão primário, o `Radio` e o item horizontal do `Menu` usam o texto do modo, por CSS no `html[data-mode]` onde o antd não tem token; S4, decididas pelo construtor dentro da AD-025: (a) o nome em tela é "CRM Showcase", provisório como o ícone, e sai junto quando o produto tiver nome; (b) o ícone provisório é `ThunderboltFilled` num círculo `accent` (`showcase/src/components/BrandMark.tsx`), e o componente procura `simbolo.svg`, depois `logo.svg`, carregando-os como imagem, porque o servidor do Vite responde 200 com o `index.html` a caminho que não existe; (c) no QR code, sem arquivo, o ícone fica por cima do código com correção de erro `H`; com arquivo, vai na prop `icon`; (d) ícones e nomes de produtos de terceiros também saem (botões de entrada do login, ícone de vídeo, canal de mensagens, canal de alerta), trocados por ícone e nome genéricos; (e) no `RELATORIO.md` sai só o nome da origem; o texto sobre cor, fonte e o comando de regerar as capturas fica para a S5; S5, decididas pelo construtor: (a) as capturas rodam local, com o Playwright já instalado na máquina, porque não há a imagem do contêiner; `capturar.cjs` ganhou `GUIA_OUT` e o `RELATORIO.md` traz o comando novo; (b) o passo da troca de marca saiu do `interacoes.cjs`, e dois seletores que o antd 6 e o cabeçalho novo quebraram foram corrigidos; (c) para o Gate do `DESIGN.md` passar, os `rgba` soltos das telas viraram `tint()` da paleta e o `index.css` usa `color-mix` sobre `--app-white`; (d) a `impeccable document` fez merge no `DESIGN.md` e acrescentou o grupo `spacing` ao frontmatter, sem mudar chave da door 1
**Review:** sent at ef19b2c
**Fix pass:** done - corrigidos os itens 1 a 8 do `review.md`: passo atual do `Steps` legível (no claro o `Steps` vai em preto; no Monitoramento, dentro da `Timeline`, `type="dot"`), tags de método dos Webhooks em `ToneTag`, `light-tone-orange` de `#A84300` para `#9A3D00` com teste do tom sobre a própria tinta, caixa marcada preta no claro, desvios do showcase registrados no `DESIGN.md` e `Delta` com ícones, `Timeline` do Monitoramento nos tokens de estado, `Brand` renomeado para `LoginMark`, e par com chave ausente reprovado no teste; varredura de novo em 92 de 92 telas e capturas refeitas. Item 9 (AD-026 e AD-005 no commit da S1) fica: o commit já está no histórico e reescrevê-lo pediria força no `main`

## Problem

O showcase, que é a referência de estrutura do front novo, ainda veste a identidade de um projeto anterior: azul-marinho, areia e aço no arquivo de tema de `showcase/src/theme/`, a fonte Figtree, a troca de marca Platform/Global no cabeçalho e o nome da origem em tela, em arquivo, em classe, em comentário e em mock. O logotipo de origem já saiu (AD-020), e as cinco telas que apontam para o arquivo do símbolo antigo mostram imagem quebrada. O `guia-visual/` tem 162 capturas da identidade antiga, e é o que se abre para ver um padrão antes de copiar.

Quem paga é o front novo: CLAUDE.md manda tirar o `src/theme/` do tema do showcase e de um `DESIGN.md`, e nenhum dos dois existe com a base preto, amarelo e branco decidida na AD-021. Enquanto isso, toda tela nova ou copia uma identidade que não é do projeto ou inventa a sua sem fonte. Evidência: `grep` em `showcase/src` acha o nome da origem ou das primitivas dela em 32 arquivos, e `DESIGN.md` não existe na raiz.

Quando isto estiver pronto, quem abrir o showcase vê preto, amarelo e branco nos dois modos, sem nenhum nome ou logotipo de terceiros. Quem for construir o front lê os tokens no `DESIGN.md` versionado, e um teste no `python -m pytest` reprova qualquer par de cor sem contraste.

## Shape

Reaproveita a estrutura que o showcase já tem (tradução de slots para `theme.token` e `theme.components`, `useChartTheme`, `accents.ts`, `ConfigProvider` no `main.tsx`) e troca só os valores, os nomes e a fonte. A regra que muda resultado é o contraste dos pares de cor, e ela roda em `tests/test_design_tokens.py`, que lê o `DESIGN.md` versionado; o showcase fica fora do git (AD-023) e é provado no browser.

1. A paleta escolhida a partir das quatro referências entra no frontmatter de `DESIGN.md` (door 1), com as chaves fixadas no Landing
2. `tests/test_design_tokens.py` (new) lê o frontmatter e reprova par de texto abaixo de 4,5:1, par não-texto abaixo de 3:1 e componente que ponha texto sobre fundo sem contraste
3. `showcase/src/theme/antd-theme.ts` (new, substitui o arquivo de tema antigo) espelha os mesmos valores em `theme.token` e `theme.components`; `theme-context.tsx` (exists) perde `brand` e fica só com `mode`, começando em `light`
4. `showcase/src/main.tsx` (exists) entrega o tema ao `ConfigProvider`; `chart-theme.ts` (exists) e `accents.ts` (exists) leem a paleta nova
5. As telas do showcase (exist) mudam de cor juntas; a fonte nova sai de `showcase/public/fonts/` (door 3) e o símbolo, de `showcase/public/logo/` (door 4), com ícone provisório enquanto o arquivo não existe
6. out: `DESIGN.md` e o teste no git; o showcase e as capturas novas do `guia-visual/` só na máquina; o design system de referência e a skill dele em `C:\Users\Yang Oliveira\WorkSpace\_arquivo-referencia\`

```mermaid
flowchart LR
    R[design-system/referencias exists] -->|1. paleta| D[DESIGN.md door 1]
    D -->|2. lê frontmatter| T[tests/test_design_tokens.py new]
    D -->|3. mesmos valores| A[showcase/src/theme/antd-theme.ts new]
    X[theme-context.tsx exists] -->|3. só mode| A
    A -->|4. ConfigProvider| M[showcase/src/main.tsx exists]
    A -->|4. paleta| C[chart-theme.ts e accents.ts exists]
    M -->|5. telas| S[showcase/src/pages exists]
    F[showcase/public/fonts door 3] -->|5| S
    L[showcase/public/logo door 4] -->|5. símbolo ou ícone| S
    S -->|6. capturas| G[showcase/guia-visual exists]
```

Data: none - nada gravado pelo `switch` é lido ou escrito; só arquivos de tema, de fonte e de documentação.

```mermaid
stateDiagram-v2
    [*] --> Claro : abre o showcase
    Claro --> Escuro : botão de modo no cabeçalho
    Escuro --> Claro : botão de modo no cabeçalho
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | `Brand` (`"platform" \| "global"`) deixa de existir; hoje `App.tsx`, `AppSidebar.tsx`, `UserPanels.tsx`, `main.tsx`, `Alerts.tsx`, `Login.tsx`, `Logs.tsx`, `UiKit.tsx`, `accents.ts` e `chart-theme.ts` leem ou trocam a marca |
| stored data | nothing to migrate - o modo não é persistido hoje e continua não sendo |
| readers | `showcase/INDEX.md`, `showcase/README.md`, `guia-visual/RELATORIO.md`, `CLAUDE.md` e `CLAUDE.local.md` citam o arquivo de tema, a troca Platform/Global ou o design system de referência e passam a citar o nome novo; o front futuro lê `DESIGN.md` |

## Surface

None - nothing consumed outside. Nenhuma rota do `switch` muda.

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Chaves de cor do frontmatter do `DESIGN.md`, que o teste e o `src/theme/` do front leem | `colors:` com `accent`, `on-accent`, `accent-2`, `sidebar`, `sidebar-text`, `sidebar-text-muted`, e por modo `light-canvas`, `light-surface`, `light-text`, `light-text-secondary`, `light-border`, `light-focus`, `light-success`, `light-error`, `light-warning`, `dark-canvas`, `dark-surface`, `dark-surface-raised`, `dark-text`, `dark-text-secondary`, `dark-border`, `dark-focus`, `dark-success`, `dark-error`, `dark-warning`; valores em hex `#RRGGBB`. Componentes em `components:` com `backgroundColor` e `textColor` por referência `{colors.<chave>}`, no formato da spec que a `impeccable document` segue | Tokens só no TS do showcase: fica fora do git (AD-023) e o front não teria fonte versionada |
| 2. O teste lê o frontmatter sem dependência nova | parser do subconjunto `chave: "#hex"` e `chave: "{colors.x}"` dentro de `tests/test_design_tokens.py`, só biblioteca padrão | `pyyaml` em `[project.optional-dependencies] dev`: dependência nova para ler um bloco plano; o CI instala só `.[dev]` |
| 3. Fonte nova | arquivos `.woff2` de licença aberta (OFL ou equivalente) em `showcase/public/fonts/`, com o arquivo de licença ao lado, e `fontFamily` no `DESIGN.md`; sem CDN | Carregar de um serviço de fontes: chamada externa a cada abertura, fora do ambiente local |
| 4. Pasta do logotipo | `showcase/public/logo/logo.svg` (nome e símbolo) e `showcase/public/logo/simbolo.svg` (só o símbolo), mais `showcase/public/logo/LEIA-ME.md` com esses dois nomes; sem arquivo, aparece o ícone provisório | Um nome por tela (`logo-sidebar.svg`, `logo-loader.svg`…): o usuário teria de saber onde cada tela olha |

- Nothing else in this change is hard to reverse. O design system de referência é movido, não apagado, e volta com o mesmo `mv`.

## Criteria

Larguras de uso no browser: 1440 px e 390 px, claro e escuro (`.specs/STATE.md`, item 4). Contraste conforme WCAG 2.2: texto 4,5:1, texto grande e elemento não-texto 3:1.

### S1: Paleta preto, amarelo e branco nos dois modos, com teste de contraste (P1)

Abrir o showcase em `#/indicators` e ver a base nova no claro e no escuro, e o `python -m pytest` provando os pares.

**Acceptance Criteria**

1. The `DESIGN.md` SHALL existir na raiz com frontmatter `colors:` contendo todas as chaves da door 1, cada uma com hex `#RRGGBB`
2. IF um par de texto listado no teste tiver contraste abaixo de 4,5:1 THEN `python -m pytest` SHALL falhar nomeando o par e a razão medida
   - pares: `light-text`, `light-text-secondary`, `light-success`, `light-error` sobre `light-surface`; `light-text` sobre `light-canvas`; `on-accent` sobre `accent`; `sidebar-text` e `accent` sobre `sidebar`; `dark-text`, `dark-text-secondary`, `accent`, `dark-success`, `dark-error` sobre `dark-surface`; `on-accent` sobre `accent` no escuro
   - `#767676` sobre `#FFFFFF` (4,54:1) → passa; `#777777` sobre `#FFFFFF` (4,48:1) → falha
3. IF `light-focus` sobre `light-surface` ou `dark-focus` sobre `dark-surface` tiver contraste abaixo de 3:1 THEN `python -m pytest` SHALL falhar nomeando o par
4. IF um componente em `components:` tiver `textColor` e `backgroundColor` com contraste abaixo de 4,5:1 THEN `python -m pytest` SHALL falhar nomeando o componente
   - `link-light` com `textColor: "{colors.accent}"` e `backgroundColor: "{colors.light-surface}"` → falha; com `{colors.light-text}` → passa
5. IF uma chave da door 1 faltar ou não for hex `#RRGGBB` THEN `python -m pytest` SHALL falhar nomeando a chave
6. WHEN a pessoa abre o showcase THEN ele SHALL abrir no modo claro, com menu lateral preto, conteúdo branco e o item de menu ativo em pílula amarela com texto preto, na composição de `design-system/referencias/12181e09e4a9a091bfb6d3776d55004f.webp`
7. WHEN a pessoa usa o botão de modo no cabeçalho THEN o showcase SHALL trocar antd e gráficos para o escuro grafite juntos, na composição de `design-system/referencias/original-e2e8e565bf4e1392cfea7e3537b28447.webp`, e o mesmo botão SHALL voltar ao claro
8. The cabeçalho SHALL ter só o controle claro/escuro; o Segmented Platform/Global e o passo dele no Tour SHALL sair, e `Brand` SHALL não existir mais em `showcase/src`
9. The showcase SHALL não mostrar texto amarelo sobre superfície clara: no claro, link, aba ativa, botão `link`/`text` e item selecionado usam `light-text` e o amarelo aparece só como preenchimento com texto `on-accent`
10. WHEN a pessoa navega com Tab no claro e no escuro THEN o foco SHALL aparecer com a cor `light-focus` ou `dark-focus` em botão, campo, item de menu e aba
11. The tema SHALL não usar o azul padrão do antd: `colorInfo` e `colorLink` SHALL vir da door 1, e nenhum valor `#1677FF` ou `#1890FF` SHALL aparecer em `showcase/src/theme/`
12. The `npm run build` em `showcase/` SHALL terminar sem erro de tipo

### S2: Fonte escolhida pelo usuário, servida localmente (P1)

Ver as três opções da `impeccable typeset` no showcase, escolher uma e ver o showcase inteiro nela.

**Acceptance Criteria**

13. WHEN a fatia começa THEN o construtor SHALL mostrar 3 fontes de licença aberta propostas pela `impeccable typeset`, cada uma aplicada a `#/indicators` em captura de 1440 px, e SHALL parar até o usuário escolher uma
14. WHEN o usuário escolhe a fonte THEN o showcase SHALL carregá-la de `showcase/public/fonts/` em `.woff2`, só nos pesos usados, com a licença ao lado, e a escolha SHALL ir para `.specs/STATE.md` e para o `**Settled mid-build:**` deste plano com as palavras do usuário
15. The `DESIGN.md` SHALL ter `typography:` com `display`, `headline`, `title`, `body` e `label` na fonte escolhida
16. The showcase SHALL não carregar Figtree nem buscar fonte fora de `localhost`, conferido na aba de rede do browser em `#/indicators`

### S3: Formas, gráficos e destaque amarelo em todas as telas (P2)

Percorrer as 22 rotas e ver gráficos, cartões e avatares na paleta nova.

**Acceptance Criteria**

17. The tema dos gráficos SHALL usar `accent` como primeira série e `accent-2` (laranja) como segunda; verde e vermelho SHALL não ser série categórica, rampa sequencial nem acento de menu
18. The verde e o vermelho SHALL continuar em erro, sucesso e aviso de sistema (validação de Form, Alert, Result, Badge de status) e nos deltas ▲▼ do `Delta` e do `StatCard`
19. WHILE no modo escuro the cartão focal de cada tela que tem um (o primeiro `StatCard` em destaque, o cartão de KPI principal) SHALL ser amarelo com texto `on-accent`, e os demais SHALL ser `dark-surface`
20. The `accents.ts`, `PersonAvatar.tsx`, `index.css` e as telas que hoje usam as primitivas de cor da identidade antiga SHALL tirar as cores só de `antd-theme.ts`, `accents.ts` ou do token ativo, sem hex solto no componente
21. The `DESIGN.md` SHALL ter `rounded:` e `components:` com os raios de cartão, botão, campo e tag que o showcase usa
22. WHEN a pessoa abre cada uma das 22 rotas em 1440 px e 390 px, claro e escuro THEN nenhuma SHALL mostrar erro no console nem texto sem contraste visível a olho no browser; o que falhar vira correção na mesma fatia

### S4: Sem nome nem logotipo de terceiros, com pasta para o logotipo (P2)

Abrir o showcase e não achar a origem em lugar nenhum; ver o ícone provisório onde havia imagem quebrada.

**Acceptance Criteria**

23. The pasta `showcase/public/logo/` SHALL existir com `LEIA-ME.md` dizendo os nomes `logo.svg` e `simbolo.svg` e onde cada um aparece
24. IF `showcase/public/logo/simbolo.svg` não existir THEN o menu lateral, o loader, o QR code e as vitrines de Display e DataEntry SHALL mostrar um ícone de `@ant-design/icons` num círculo `accent` com cor `on-accent`, sem imagem quebrada
25. WHEN o usuário coloca `simbolo.svg` ou `logo.svg` na pasta e recarrega THEN o arquivo SHALL aparecer no lugar do ícone sem mudança de código
26. The vitrine de logotipos em `feedback-parts/Modals.tsx` SHALL mostrar os arquivos de `showcase/public/logo/` quando existirem, e um `Empty` com o caminho da pasta quando não existirem
27. The busca, sem diferenciar maiúsculas, pelos termos da origem listados em `CLAUDE.local.md` (fora do git, AD-023), em `showcase/` fora de `node_modules/` e `guia-visual/shots/`, SHALL não achar nada: tela, arquivo, função, classe CSS, comentário e mock
28. The arquivo de tema SHALL chamar `antd-theme.ts` e exportar `antdTheme(mode)`; `showcase/INDEX.md`, `showcase/README.md` e `CLAUDE.local.md` SHALL apontar para o nome novo

### S5: Guia visual refeito, DESIGN.md completo e design system de referência arquivado (P2)

Abrir o `guia-visual/RELATORIO.md` e ver o tema novo; abrir o projeto e não achar mais o design system de referência nem a skill dele.

**Acceptance Criteria**

29. The `guia-visual/shots/` SHALL ter as capturas refeitas com `capturar.cjs` e `interacoes.cjs` no tema novo, substituindo as 162 antigas, e o `RELATORIO.md` SHALL mudar só onde fala de cor, fonte, marca ou da troca Platform/Global
30. The `DESIGN.md` SHALL ser completado pela `impeccable document` em modo scan sobre o showcase, mantendo as chaves da door 1, com as seções `Overview`, `Colors`, `Typography`, `Layout`, `Elevation & Depth`, `Shapes`, `Components` e `Do's and Don'ts`, e uma seção `Gate` com a lista que decide se uma tela está pronta
31. The `DESIGN.md` SHALL não citar empresa, marca nem o design system de referência
32. WHEN o Gate do `DESIGN.md` passa no showcase THEN as duas pastas do design system de referência em `design-system/` e a skill dele em `.claude/skills/`, listadas em `CLAUDE.local.md`, SHALL ser movidas para `C:\Users\Yang Oliveira\WorkSpace\_arquivo-referencia\`, e `design-system/referencias/` SHALL ficar
33. The `CLAUDE.md` SHALL trocar as menções à skill do design system de referência e ao Gate dela pelo `DESIGN.md`, sem mudar outra regra; o `CLAUDE.local.md` SHALL deixar de listar o que foi arquivado
34. The `.specs/STATE.md` SHALL marcar o item 3 e o item 4 de `## Próxima sessão` como feitos

## Out of scope

| Excluded | Why |
| --- | --- |
| O `src/theme/` e as telas do front novo | Rodada própria (STATE, item 6); esta só entrega a fonte deles |
| Versionar o showcase | Usuário escolheu manter o showcase só na máquina; vai para o git o `DESIGN.md` |
| Desenhar o logotipo | O usuário adiciona os arquivos depois na pasta da door 4 |
| Persistir o modo entre aberturas | Hoje não persiste e nada pediu |
| Mudar `switch/page.py` ou qualquer rota do `switch` | Front da V1 sai só quando as telas novas cobrirem o que ele mostra (CLAUDE.md) |
| `PRODUCT.md` da `impeccable` | Só entra se a skill exigir; se entrar, não contradiz o PRD (CLAUDE.md) |
| Corrigir a AD-023 e o item 0 de `## Próxima sessão` | Pendência anotada à parte no STATE |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Onde fica o resultado versionado | O showcase continua só na máquina; vão para o git o `DESIGN.md`, `tests/test_design_tokens.py`, a linha do `CLAUDE.md` e os arquivos da rodada em `.specs/` | Usuário escolheu "DESIGN.md no git (Recomendado)" em 02/12/2026 | y |
| Fonte | `impeccable typeset` propõe 3 fontes de licença aberta, com amostra no showcase; o usuário escolhe uma; arquivo servido localmente | Usuário escolheu "impeccable propõe 3 (Recomendado)" em 02/12/2026 | y |
| Verde e vermelho | Erro, sucesso e aviso de sistema mantêm a cor; verde e vermelho não são série de gráfico, decoração nem acento | Usuário escolheu "Estados mantêm cor (Recomendado)" em 02/12/2026 | y |
| Modo inicial | Abre no claro | Usuário escolheu "Abre no claro" em 02/12/2026 | y |
| Logotipo | Pasta `showcase/public/logo/`; até o arquivo chegar, ícone de `@ant-design/icons` provisório | Usuário: "crie uma pasta para eu adicionar o logos em outro momento."; escolheu "showcase/public/logo/ (Recomendado)" e "Ícone antd provisório" em 02/12/2026 | y |
| Alcance da limpeza de nomes | Tela, arquivo, função, classe, comentário e mock | Usuário escolheu "Tudo, inclusive comentários" em 02/12/2026 | y |
| Guia visual | Refazer as capturas e ajustar no relatório só cor, fonte, marca e Platform/Global | Usuário escolheu "Refazer as capturas (Recomendado)" em 02/12/2026 | y |
| Saída do design system de referência | Mover para `C:\Users\Yang Oliveira\WorkSpace\_arquivo-referencia\` na última fatia, depois do Gate | Usuário escolheu "Arquivar fora do projeto (Recomendado)" e "WorkSpace/_arquivo-referencia (Recomendado)" em 02/12/2026 | y |
| Barras amarelas sobre branco no gráfico do claro | Seguem a referência `12181e09…`; o valor também aparece no tooltip e no eixo, então o 3:1 não-texto não é exigido da barra | A referência desenha assim; WCAG 1.4.11 aceita a informação disponível por outro meio | n |
| Cor de `info` | Grafite, não azul: Alert e Badge de info ficam neutros | CLAUDE.md proíbe o azul padrão do antd e a AD-021 não dá outra cor | n |
| Menu lateral no escuro | Preto um passo mais fundo que o grafite do conteúdo, mantendo a pílula amarela no item ativo | A referência escura (`e2e8e565…`) mostra a lateral mais escura que o conteúdo | n |
| As capturas de referência ficam fora de `captures/` | As quatro imagens ficam em `design-system/referencias/`, fora do git | São imagens de terceiros e o repositório é público (AD-023) | n |

**Open questions:** none - all resolved or logged above.

## Differences from the source

| Source shows | Product shows | Confirmed |
| --- | --- | --- |
| Logotipo e nome do produto de cada referência | Ícone provisório de `@ant-design/icons` ou o arquivo de `showcase/public/logo/` | y - AD-025 |
| Fotos de pessoas nos avatares | `PersonAvatar` ilustrado, sem foto | y - AD-025 |
| Logotipos de serviços de terceiros na lista de transações (`original-63f2cd3f…`) | Nada; o showcase não mostra marca de terceiros | y - AD-025 |
| Layout de cada tela das referências | As 22 rotas do showcase mantêm o próprio layout; das referências vêm a paleta e a composição do shell (lateral, conteúdo, item ativo, cartão em destaque) | y - AD-021 |

## Sources

- ![claro](../../../design-system/referencias/12181e09e4a9a091bfb6d3776d55004f.webp) - binding - paleta e shell do modo claro: lateral preta, conteúdo branco, item ativo em pílula amarela, barras amarelas, deltas verde e vermelho (AD-021). Só na máquina
- ![escuro](../../../design-system/referencias/original-e2e8e565bf4e1392cfea7e3537b28447.webp) - binding - paleta e shell do modo escuro: grafite, cartões amarelos em destaque com texto escuro (AD-021). Só na máquina
- ![escuro, segunda série](../../../design-system/referencias/original-63a89b0e9c4f6227d7833243b38fd524.webp) - binding - amarelo e laranja como séries de gráfico, preto como base (AD-021). Só na máquina
- ![escuro, cartão](../../../design-system/referencias/original-63f2cd3fe626f49a10ee23ade3a10c1c.webp) - binding - grafite com cartão amarelo e botão amarelo de texto preto (AD-021). Só na máquina
- O resto da paleta, a fonte e as formas - non-binding - AD-021: "O resto da paleta, a fonte e as formas são livres dentro do antd e do motion"
- `.specs/STATE.md` AD-020, AD-021, AD-023, AD-025 e `## Próxima sessão` itens 3 e 4
- `CLAUDE.md` seções Front-end, impeccable e Showcase e design system
- `.claude/skills/impeccable/reference/document.md` - formato do frontmatter do `DESIGN.md`
