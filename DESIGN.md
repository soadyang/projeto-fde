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
  light-tone-orange: "#A84300"
  light-tone-slate: "#4B5058"
  dark-tone-slate: "#A3A8AF"
  # Fundo amarelado de seleção (linha marcada, botão primário filled): tinta de 16% do accent
  light-accent-bg: "#FFF8D8"
  dark-accent-bg: "#494527"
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
- **Foco** é `light-focus` (preto) no claro e `dark-focus` (amarelo) no escuro.

## Typography

**Família:** Archivo (SIL OFL 1.1), com Segoe UI e a sans do sistema como reserva. Uma família só faz todos os papéis: título, número, rótulo e texto. Código, SKU e trace id ficam no `fontFamilyCode` do antd.

- **Servida do próprio app.** Um `.woff2` por peso usado (400, 500, 600 e 700), só o subconjunto latin, que cobre os acentos do pt-BR, com `font-display: swap` e a licença ao lado do arquivo. Nada vem de serviço de fontes.
- **Papéis.** `display` é o título da página e o número principal de um cartão; `headline`, o número de um `Statistic`; `title`, o título de cartão e de seção; `body`, o texto; `label`, a legenda e o metadado. Os valores no frontmatter foram medidos no browser, no `#/indicators`.
- **Números** em KPI, tabela e delta usam algarismos tabulares (`tnum`), para a coluna não dançar quando o valor muda.
- **Corpo em 14 px.** É o padrão do antd numa tela densa de trabalho.

## Shapes

- **Pílula (`pill`)** em botão, tag e item ativo do menu.
- **Cartão (`card`)** com 24 px; popover, modal e painel usam `lg` (16 px); campo e controle pequeno usam `sm` (8 px).

## Components

- **Cartão focal.** No escuro, o KPI principal de cada tela é um cartão amarelo (`card-highlight-dark`) com texto `on-accent`; os outros ficam em `dark-surface`. No claro, todos os cartões são brancos.
- **Tons de categoria.** Tag e pastilha de ícone usam um tom (`brand`, `info`, `amber`, `orange`, `slate`) como texto sobre a tinta de 16% dele. No claro os tons são os `light-tone-*`, a tinta e o grafite; no escuro, o amarelo, o laranja, o cinza e o `dark-tone-slate`.
- **Gráficos.** Amarelo é a primeira série e laranja a segunda; depois vêm os neutros. A rampa sequencial vai do amarelo claro ao âmbar. Verde e vermelho só aparecem como estado e delta.
- **Lateral.** Ícones neutros em `sidebar-text`; o item ativo é a pílula amarela.
