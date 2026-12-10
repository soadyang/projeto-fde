---
name: Chat corporativo com switch
description: Preto, amarelo e branco, no claro e no escuro, sobre Ant Design 6
colors:
  # Compartilhadas pelos dois modos
  accent: "#FFD60A"
  on-accent: "#111111"
  accent-2: "#FF8A3D"
  sidebar: "#111111"
  sidebar-text: "#E8E8E6"
  sidebar-text-muted: "#9A9A97"
  # Tons de categoria (tag, pastilha de ícone): texto sobre a superfície e sobre a tinta de 16% dele
  light-tone-amber: "#7A5700"
  light-tone-orange: "#9A3D00"
  light-tone-slate: "#4B5058"
  dark-tone-slate: "#A3A8AF"
  # Fundo amarelado de seleção (linha marcada, botão primário filled): tinta de 16% do accent
  light-accent-bg: "#FFF8D8"
  dark-accent-bg: "#494527"
  # Escala do limite (AD-057): baixa abaixo de 50%, média de 50% a 79%, alta a partir de 80%; texto, barra e fundo da etiqueta
  light-limit-low: "#1D5A9E"
  light-limit-mid: "#A14600"
  light-limit-high: "#C2261F"
  light-limit-low-bg: "#E8F0FA"
  light-limit-mid-bg: "#FDEEE3"
  light-limit-high-bg: "#FDECEA"
  dark-limit-low: "#7FB2F0"
  dark-limit-mid: "#FF9A52"
  dark-limit-high: "#FF7A70"
  dark-limit-low-bg: "#1E2A3A"
  dark-limit-mid-bg: "#3A2A1E"
  dark-limit-high-bg: "#3D2524"
  # Claro
  light-canvas: "#F4F4F2"
  light-surface: "#FFFFFF"
  light-text: "#141414"
  light-text-secondary: "#5A5A57"
  light-border: "#E5E5E1"
  light-focus: "#141414"
  light-success: "#1B7A36"
  light-error: "#C2261F"
  light-warning: "#8F5E00"
  light-success-bg: "#E8F5EC"
  light-success-border: "#B7DFC3"
  light-info-bg: "#F0F0EE"
  light-info-border: "#DADAD6"
  light-warning-bg: "#FFF4DB"
  light-warning-border: "#F2D9A0"
  light-error-bg: "#FDECEA"
  light-error-border: "#F5C2BE"
  # Escuro
  dark-canvas: "#1C1E21"
  dark-surface: "#26292D"
  dark-surface-raised: "#30343A"
  dark-text: "#F4F4F2"
  dark-text-secondary: "#B3B6BA"
  dark-border: "#3B3F45"
  dark-focus: "#FFD60A"
  dark-success: "#5BD98A"
  dark-error: "#FF7A70"
  dark-warning: "#FFB547"
  dark-success-bg: "#1E3326"
  dark-success-border: "#2E5A3D"
  dark-info-bg: "#2C2F33"
  dark-info-border: "#3B3F45"
  dark-warning-bg: "#3A3020"
  dark-warning-border: "#5C4A26"
  dark-error-bg: "#3D2524"
  dark-error-border: "#6B3532"
typography:
  display:
    fontFamily: "Archivo, Segoe UI, system-ui, sans-serif"
    fontSize: "1.875rem"
    fontWeight: 700
    lineHeight: 1.27
    fontFeature: "tnum"
  headline:
    fontFamily: "Archivo, Segoe UI, system-ui, sans-serif"
    fontSize: "1.5rem"
    fontWeight: 700
    lineHeight: 1.33
    fontFeature: "tnum"
  title:
    fontFamily: "Archivo, Segoe UI, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 600
    lineHeight: 1.5
  body:
    fontFamily: "Archivo, Segoe UI, system-ui, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.57
  label:
    fontFamily: "Archivo, Segoe UI, system-ui, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 400
    lineHeight: 1.57
rounded:
  sm: "8px"
  lg: "16px"
  card: "24px"
  pill: "999px"
spacing:
  xs: "8px"
  sm: "12px"
  md: "16px"
  card: "20px"
  lg: "24px"
components:
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.on-accent}"
    rounded: "{rounded.pill}"
  nav-item-active:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.on-accent}"
    rounded: "{rounded.pill}"
  card-light:
    backgroundColor: "{colors.light-surface}"
    textColor: "{colors.light-text}"
    rounded: "{rounded.card}"
  card-dark:
    backgroundColor: "{colors.dark-surface}"
    textColor: "{colors.dark-text}"
    rounded: "{rounded.card}"
  input-light:
    backgroundColor: "{colors.light-surface}"
    textColor: "{colors.light-text}"
    rounded: "{rounded.sm}"
  tag-light:
    backgroundColor: "{colors.light-info-bg}"
    textColor: "{colors.light-text}"
    rounded: "{rounded.pill}"
  nav-item:
    backgroundColor: "{colors.sidebar}"
    textColor: "{colors.sidebar-text}"
  card-highlight-dark:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.on-accent}"
    rounded: "{rounded.card}"
  link-light:
    backgroundColor: "{colors.light-surface}"
    textColor: "{colors.light-text}"
  link-dark:
    backgroundColor: "{colors.dark-surface}"
    textColor: "{colors.accent}"
  button-danger-light:
    backgroundColor: "{colors.light-error}"
    textColor: "#FFFFFF"
  button-danger-dark:
    backgroundColor: "{colors.dark-error}"
    textColor: "{colors.on-accent}"
  alert-success-light:
    backgroundColor: "{colors.light-success-bg}"
    textColor: "{colors.light-text}"
  alert-info-light:
    backgroundColor: "{colors.light-info-bg}"
    textColor: "{colors.light-text}"
  alert-warning-light:
    backgroundColor: "{colors.light-warning-bg}"
    textColor: "{colors.light-text}"
  alert-error-light:
    backgroundColor: "{colors.light-error-bg}"
    textColor: "{colors.light-text}"
  alert-success-dark:
    backgroundColor: "{colors.dark-success-bg}"
    textColor: "{colors.dark-text}"
  alert-info-dark:
    backgroundColor: "{colors.dark-info-bg}"
    textColor: "{colors.dark-text}"
  alert-warning-dark:
    backgroundColor: "{colors.dark-warning-bg}"
    textColor: "{colors.dark-text}"
  alert-error-dark:
    backgroundColor: "{colors.dark-error-bg}"
    textColor: "{colors.dark-text}"
---

# Design System: Chat corporativo com switch

## Overview

Preto, amarelo e branco. No claro, a lateral é preta e o conteúdo é branco, com o item ativo do menu numa pílula amarela. No escuro, o fundo é grafite e o cartão em destaque de cada tela é amarelo. Os componentes vêm do Ant Design 6; este arquivo dá os valores que o `theme.token` e o `theme.components` recebem.

O contraste dos pares abaixo é conferido por `tests/test_design_tokens.py` no `python -m pytest`: texto 4,5:1 e foco 3:1 (WCAG 2.2). Uma cor nova ou um componente novo neste frontmatter passa pelo mesmo teste.

## Colors

- **Amarelo (`accent`)** é preenchimento: botão primário, item ativo do menu, cartão em destaque no escuro, primeira série de gráfico. O texto sobre ele é `on-accent`. Como texto, o amarelo só aparece sobre fundo escuro (`sidebar`, `dark-surface`); sobre superfície clara, link, aba ativa e item selecionado usam `light-text`.
- **Laranja (`accent-2`)** é a segunda série de gráfico.
- **Lateral (`sidebar`)** é preta nos dois modos, um passo abaixo do grafite do conteúdo no escuro.
- **Verde e vermelho** (`*-success`, `*-error`) ficam para erro, sucesso e aviso de sistema e para os deltas ▲▼. Não são série de gráfico, decoração nem acento.
- **Informação** usa o texto secundário do modo, não azul.
- **Escala do limite** (`*-limit-low`, `*-limit-mid`, `*-limit-high`, AD-057): barra e etiqueta do limite em azul-tinta abaixo de 50%, laranja de 50% a 79% e vermelho a partir de 80%, iguais no Início, no chat, em "Uso" e em "Limites". A faixa vem do `switch`; o bloqueio usa o vermelho da faixa alta e se distingue pelo ícone e pela palavra "bloqueado". Esse azul é do projeto e só aparece nessa escala.
- **Foco** é `light-focus` (preto) no claro e `dark-focus` (amarelo) no escuro.

## Typography

**Família:** Archivo (SIL OFL 1.1), com Segoe UI e a sans do sistema como reserva. Uma família só faz todos os papéis: título, número, rótulo e texto. Código, SKU e trace id ficam no `fontFamilyCode` do antd.

- **Servida do próprio app.** Um `.woff2` por peso usado (400, 500, 600 e 700), só o subconjunto latin, que cobre os acentos do pt-BR, com `font-display: swap` e a licença ao lado do arquivo. Nada vem de serviço de fontes.
- **Papéis.** `display` é o título da página e o número principal de um cartão; `headline`, o número de um `Statistic`; `title`, o título de cartão e de seção; `body`, o texto; `label`, a legenda e o metadado. Os valores no frontmatter foram medidos no browser, no `#/indicators`.
- **Números** em KPI, tabela e delta usam algarismos tabulares (`tnum`), para a coluna não dançar quando o valor muda.
- **Corpo em 14 px.** É o padrão do antd numa tela densa de trabalho.
- **Título da página** é o `Typography.Title` nível 2 em 700 (`display`); título de seção, nível 4.

**A Regra da Família Única.** Archivo em tudo. Fonte do sistema só aparece como reserva enquanto o `.woff2` carrega.

## Layout

Tela de trabalho densa: lateral fixa à esquerda, cabeçalho fixo no topo, conteúdo em grade de 24 colunas do antd (`Row`/`Col`).

- **Lateral.** `Layout.Sider` de 264 px aberta, 84 px recolhida e 0 no celular. Aberta, a borda direita é uma alça (`role="separator"`) que muda a largura entre 224 e 343 px (o padrão mais 30%), pelo arraste ou pelas setas; duplo clique ou Enter volta a 264, e a largura fica guardada no navegador. Recolhe sozinha abaixo do breakpoint `lg` (992 px); abaixo de `md` (768 px) some e volta pelo botão do cabeçalho. Fica `sticky` com a altura da janela, rola por dentro e leva, de cima para baixo: a marca (68 px de altura), a linha-assinatura amarelo → laranja (3 px), o menu, o botão de recolher e o cartão de perfil.
- **Itens do menu.** 44 px de altura, 12 px de margem lateral, ícone numa pastilha de 30 px, 14 px antes do texto. No hover só o rótulo anda; o selo fica no lugar. Recolhida, a pastilha fica no centro do item. O título de grupo vai em 11 px.
- **Cabeçalho.** `Layout.Header` `sticky` na superfície do modo, com 1 px de `colorBorderSecondary` embaixo, 16 px de respiro lateral e 16 px entre os controles. Leva o botão de recolher, a busca de telas (até 340 px, some no celular), o seletor de perfil, o claro/escuro, os alertas e o avatar.
- **Conteúdo.** Largura máxima de 1440 px, centralizado. Respiro de 16 px em cima, 24 px nos lados e 48 px embaixo; no celular, 12 / 16 / 40 px.
- **Cabeçalho da página.** Breadcrumb (grupo e tela) com 4 px abaixo; depois o título à esquerda e as ações à direita, alinhados pela base, com quebra e 12 px de vão, e 20 px até o primeiro bloco. Seção nova abre com 32 px acima e 14 px abaixo do título.
- **Grade.** O vão padrão é 16 px nos dois eixos (`gutter={[16, 16]}`). Grupos compactos (filtros, pastilhas) usam 12 ou 8 px; grade de pouca coisa e respiro largo, 24 px.
- **Ritmo.** Os passos usados são os do frontmatter `spacing`: 8, 12, 16, 20 e 24 px. Cartão de KPI tem 20 px de miolo; tabela e lista dentro de cartão vão sem miolo (`padding: 0`) e o próprio componente dá o respiro.
- **1440 px.** Lateral aberta, busca no cabeçalho, KPIs em linha (quatro por fileira), gráfico e tabela lado a lado quando a grade pede.
- **390 px.** Lateral em 0, sem busca no cabeçalho (o Ctrl K e o botão flutuante continuam), seletor de perfil só com o ícone, colunas empilhadas em largura cheia. Breakpoints vêm do `Grid.useBreakpoint` do antd, nunca de media query solta.

**A Regra da Grade do antd.** Distância entre blocos sai do `gutter` e do `Flex gap`. Margem avulsa entre cartões é exceção.

## Elevation & Depth

Plano por padrão. A profundidade vem do tom da superfície e da borda de 1 px, não de sombra. No claro, o conteúdo branco (`light-surface`) assenta sobre o `light-canvas`; no escuro, `dark-surface` sobre `dark-canvas`, e o que flutua (popover, dropdown, modal) sobe para `dark-surface-raised` (`colorBgElevated`). Cartão em repouso não tem sombra; ganha altura só no hover, pelo deslocamento do `motion` (ver Components).

### Shadow Vocabulary

- **Flutuante** (`token.boxShadowSecondary`): barra de seleção, barra de "alterações não salvas", cartão sobre tela de login e balão sobre canvas. Só o que flutua acima do conteúdo.
- **Sobre mídia** (`token.boxShadowTertiary`): controle e visualizador sobre imagem ou canvas.
- **Anel de estado** (`box-shadow: 0 0 0 4px` com a tinta de 18 a 25% do amarelo): nó em execução, ponto em movimento num fluxo.
- **Marca de linha** (`box-shadow: inset 3px 0 0` com o acento da tela): linha de tabela em hover ou em alerta. Fica na primeira célula.

**A Regra do Vidro no Preto.** Vidro (fundo branco de 6 a 7%, borda branca de 10 a 14%, `backdrop-filter: blur(12–14px)`) só existe sobre fundo preto: o cartão de perfil da lateral e os cartões da tela de login. Sobre superfície clara ou grafite, não.

**A Regra da Sombra Herdada.** Sombra sai dos tokens do antd (`boxShadowSecondary`, `boxShadowTertiary`). Valor de sombra escrito à mão fica para os três papéis acima.

## Shapes

- **Pílula (`pill`)** em botão, tag e item ativo do menu.
- **Cartão (`card`)** com 24 px; popover, modal e painel usam `lg` (16 px); campo e controle pequeno usam `sm` (8 px).
- **Redondo** no botão de ícone do cabeçalho, no avatar e no botão ↗ do KPI (32 px).
- **Pastilha de ícone** na lateral com cantos de 9 px, a única exceção à escala; dentro do conteúdo, a pastilha segue `sm`.
- **Borda** de 1 px em `*-border`, sem traço grosso. O amarelo não vira contorno fino no claro: rádio e caixa marcados ficam em preto.

## Components

- **Cartão focal.** No escuro, o KPI principal de cada tela é um cartão amarelo (`card-highlight-dark`) com texto `on-accent`; os outros ficam em `dark-surface`. No claro, todos os cartões são brancos.
- **Tons de categoria.** Tag e pastilha de ícone usam um tom (`brand`, `info`, `amber`, `orange`, `slate`) como texto sobre a tinta de 16% dele. No claro os tons são os `light-tone-*`, a tinta e o grafite; no escuro, o amarelo, o laranja, o cinza e o `dark-tone-slate`.
- **Gráficos.** Amarelo é a primeira série e laranja a segunda; depois vêm os neutros. A rampa sequencial vai do amarelo claro ao âmbar. Verde e vermelho só aparecem como estado e delta.
- **Lateral.** Ícones neutros em `sidebar-text`; o item ativo é a pílula amarela.

### Avatar

- **Desenho.** Cada pessoa tem um rosto desenhado em SVG no próprio front, a partir da semente que o `switch` devolve (o e-mail). A mesma semente dá o mesmo rosto em toda tela. Sem foto e sem serviço de fora. O componente é `PessoaAvatar`, sobre o `Avatar` do antd, redondo.
- **Fundo.** A pessoa escolhe a cor do fundo em "Meu perfil", entre cinco nomes que apontam para tokens que já existem: `amarelo` (`accent`), `laranja` (`accent-2`), `ambar` (`light-tone-amber`), `ardosia` (`light-tone-slate`) e `preto` (`sidebar`). Quem não escolheu recebe uma das cinco calculada do e-mail, no `switch`. O banco guarda o nome, nunca o hex.
- **Rosto.** Pele e cabelo são cores de ilustração, a roupa sai da paleta e o traço (olhos, boca, óculos) é `on-accent`, que também vale sobre o fundo amarelo. Todas ficam em `web/src/theme/avatar.ts`; nenhuma cor do desenho fica no componente.
- **Tamanhos.** 28 a 36 px nas listas, 36 px no cartão do menu e no cabeçalho, 88 px em "Meu perfil", com borda de 4 px na cor da superfície para descolar da faixa preta.
- **Leitura.** O nome da pessoa está sempre ao lado, então o desenho é decorativo (`alt` vazio). Em "Meu perfil" as cinco cores são rádios com o nome escrito ("Amarelo", "Laranja", "Âmbar", "Ardósia", "Preto").

### Botões

- **Forma:** pílula (`pill`) em todos os tamanhos.
- **Primário:** amarelo com texto `on-accent` (`button-primary`). Um por bloco.
- **Padrão:** borda `*-border`; no hover, borda e texto vão para `light-text` no claro e para o amarelo no escuro.
- **Variantes não sólidas do primário** (contorno, tracejado, preenchido, texto, link): no claro usam o texto do modo, nunca o amarelo.
- **Perigo:** `button-danger-light` (branco sobre vermelho) e `button-danger-dark` (preto sobre o vermelho claro do escuro).

### Cartões

- **Canto:** `card` (24 px). **Fundo:** `card-light` ou `card-dark`; o focal do escuro é `card-highlight-dark`.
- **Borda:** 1 px `*-border`; o cartão amarelo vai sem borda.
- **Miolo:** 20 px no KPI; 0 quando o conteúdo é tabela ou lista.
- **KPI:** rótulo em `body` 500 no texto secundário, botão redondo ↗ que gira 45° no hover, número em 700 com algarismos tabulares que conta até o valor ao entrar na tela, e a pílula de variação com seta de `@ant-design/icons` (verde ou vermelho; no cartão amarelo, tinta de `on-accent`).

### Campos

- **Forma:** `sm` (8 px), fundo da superfície (`input-light`).
- **Hover:** borda no texto secundário. **Foco:** borda e contorno no `*-focus` (preto no claro, amarelo no escuro).
- **Placeholder:** texto secundário do modo, que passa de 4,5:1.

### Navegação

- **Lateral:** preta nos dois modos, com o `Menu` em `theme="dark"`. Item em `sidebar-text`, com a pastilha do ícone no tom do grupo (texto sobre a tinta de 16% dele, sem verde nem vermelho) e o selo "novo" no degradê amarelo → laranja; hover em branco com fundo branco de 6%, título de grupo em caixa alta em `sidebar-text-muted`. O item ativo ganha a pílula amarela, que desliza entre os itens (`layoutId` do `motion`, mola sem quique), texto `on-accent` em 600. Sobre a pílula, a pastilha do ícone e o selo "novo" ficam em `on-accent` com o desenho em amarelo: o item ativo tem um amarelo só. O foco na lateral é amarelo.
- **Abas:** no claro, aba ativa e barra em `light-text`; no escuro, em amarelo.
- **Paginação:** página ativa em amarelo com texto `on-accent`.

### Estados de bloco

- **Carregando:** `Skeleton` com o desenho do bloco.
- **Vazio:** `Empty` com a frase do que falta e, quando há, o botão do próximo passo.
- **Erro:** `Alert` ou `Result` dentro do bloco que falhou; o resto da tela segue de pé.
- **Sem permissão:** `Result` 403 com o motivo e duas saídas (ir para uma tela permitida ou trocar o perfil).

### Movimento

- **Entrada de rota:** sobe 8 px e aparece em 0,3 s; sai em 0,16 s.
- **Entrada ao rolar:** blocos sobem 16 px em 0,45 s, com 60 ms de atraso por índice, uma vez só.
- **Hover:** cartão sobe 3 a 4 px numa mola sem quique (`bounce: 0`, 0,25 s).
- **Curva:** `cubic-bezier(0.22, 1, 0.36, 1)` em tudo que não é mola.
- Com `prefers-reduced-motion`, a entrada de rota, a entrada ao rolar e a entrada do turno animam só a opacidade, a contagem vai direto ao valor e os deslocamentos do hover da lateral somem. Modal, Drawer, Dropdown, Collapse e message ficam com a animação do antd.

## Do's and Don'ts

### Do:

- **Do** tirar toda cor de `palette` (`antd-theme.ts`), de `useAccents()` ou do `token` do antd, que espelham este frontmatter.
- **Do** usar o amarelo como preenchimento com `on-accent` por cima; como texto, só sobre `sidebar` ou `dark-surface`.
- **Do** dar a cada tela um elemento focal: no escuro, o cartão amarelo; no claro, o maior número da tela.
- **Do** separar blocos com o `gutter` de 16 px e abrir a página pelo cabeçalho de título + ações.
- **Do** usar algarismos tabulares em todo número que muda.

### Don't:

- **Don't** usar o azul padrão do antd, nem como informação: informação é o texto secundário. O único azul é o `*-limit-low` da escala do limite.
- **Don't** pôr amarelo como texto, link, aba ativa ou contorno fino sobre superfície clara.
- **Don't** usar verde ou vermelho como série de gráfico, acento ou decoração.
- **Don't** pôr vidro ou blur fora do fundo preto.
- **Don't** dar sombra a cartão em repouso.
- **Don't** abrir seção com rótulo pequeno em caixa alta acima do título. O título basta.
- **Don't** usar emoji, ícone fora de `@ant-design/icons` ou marca de terceiros.

### Desvios do showcase

O showcase ainda carrega dois pontos que este arquivo não adota. Ao copiar um padrão de lá, siga a regra daqui:

- **Sobretítulo em caixa alta.** O `SectionTitle` de `showcase/src/components/PageHeader.tsx` põe um rótulo pequeno em maiúsculas acima do título de seção ("FINANCEIRO", "TOPOLOGIA"). A regra é o Don't acima: o título basta.
- **Número do KPI.** O `StatCard` desenha o número em 32 px; o papel `display` é 30 px.

## Gate

Uma tela está pronta quando todos os itens abaixo passam.

- [ ] **Tema.** A tela roda dentro do `ConfigProvider` com o tema deste arquivo (`antdTheme(mode)`), em `pt_BR`. Nenhum azul padrão do antd aparece, em nenhum estado.
- [ ] **Fonte.** Archivo carregada do próprio app (`.woff2` local); nada de serviço de fontes.
- [ ] **Cor.** Nenhum hex, `rgb()` ou nome de cor solto no código da tela. Cor vem do `token`, da `palette` ou de `useAccents()`.
- [ ] **Carregando.** `Skeleton` no formato da tela ou do bloco.
- [ ] **Vazio.** Ícone e o próximo passo.
- [ ] **Erro.** Por bloco, não por página.
- [ ] **Sem permissão.** Onde a rota ou a ação depende de perfil, a explicação e uma saída.
- [ ] **Interação.** Hover e foco visíveis em todo controle; a tela inteira se usa pelo teclado (Tab, Enter, Esc).
- [ ] **Modos.** Claro e escuro conferidos os dois, com o elemento focal em cada um.
- [ ] **Contraste.** Texto 4,5:1 e não-texto (foco, borda de controle, ícone) 3:1. Par de cor novo entra no frontmatter e passa por `tests/test_design_tokens.py`.
- [ ] **Texto.** pt-BR, sem emoji.
- [ ] **Ícones.** Só de `@ant-design/icons`.
- [ ] **Movimento.** Só com `motion`, só onde o antd não anima, e respeitando `prefers-reduced-motion`.
- [ ] **No browser.** O fluxo foi usado com Playwright no app rodando (clicar, digitar, enviar, navegar) em 1440 px e em 390 px. Captura do primeiro paint não conta.
