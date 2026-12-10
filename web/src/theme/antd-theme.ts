/**
 * Tema Ant Design do produto: preto, amarelo e branco, claro e escuro.
 *
 * Os valores de `palette` são os do frontmatter do DESIGN.md na raiz do
 * repositório, que é a fonte versionada; `tests/test_design_tokens.py` confere
 * o contraste deles. Mudou uma cor aqui, muda lá também.
 *
 * Regra do amarelo: é preenchimento, com texto `onAccent` por cima. Como texto,
 * só sobre fundo escuro. No claro, link, aba ativa e item selecionado usam o
 * texto do modo.
 */
import { theme, type MappingAlgorithm, type ThemeConfig } from "antd";

export type Mode = "light" | "dark";

export const palette = {
  accent: "#FFD60A",
  onAccent: "#111111",
  accent2: "#FF8A3D",
  sidebar: "#111111",
  sidebarText: "#E8E8E6",
  sidebarTextMuted: "#9A9A97",
  white: "#FFFFFF",
  // Tons de categoria (DESIGN.md: light-tone-*, dark-tone-slate).
  tone: {
    light: { amber: "#7A5700", orange: "#9A3D00", slate: "#4B5058" },
    dark: { slate: "#A3A8AF" },
  },
  // Escala do limite (DESIGN.md: *-limit-low, *-limit-mid, *-limit-high e os fundos -bg; AD-057).
  limit: {
    light: { low: "#1D5A9E", mid: "#A14600", high: "#C2261F", lowBg: "#E8F0FA", midBg: "#FDEEE3", highBg: "#FDECEA" },
    dark: { low: "#7FB2F0", mid: "#FF9A52", high: "#FF7A70", lowBg: "#1E2A3A", midBg: "#3A2A1E", highBg: "#3D2524" },
  },
  // Seleção amarelada (DESIGN.md: light-accent-bg, dark-accent-bg).
  accentBg: { light: "#FFF8D8", dark: "#494527" },
  light: {
    canvas: "#F4F4F2",
    surface: "#FFFFFF",
    text: "#141414",
    textSecondary: "#5A5A57",
    border: "#E5E5E1",
    focus: "#141414",
    success: "#1B7A36",
    error: "#C2261F",
    warning: "#8F5E00",
    successBg: "#E8F5EC",
    successBorder: "#B7DFC3",
    infoBg: "#F0F0EE",
    infoBorder: "#DADAD6",
    warningBg: "#FFF4DB",
    warningBorder: "#F2D9A0",
    errorBg: "#FDECEA",
    errorBorder: "#F5C2BE",
  },
  dark: {
    canvas: "#1C1E21",
    surface: "#26292D",
    surfaceRaised: "#30343A",
    text: "#F4F4F2",
    textSecondary: "#B3B6BA",
    border: "#3B3F45",
    focus: "#FFD60A",
    success: "#5BD98A",
    error: "#FF7A70",
    warning: "#FFB547",
    successBg: "#1E3326",
    successBorder: "#2E5A3D",
    infoBg: "#2C2F33",
    infoBorder: "#3B3F45",
    warningBg: "#3A3020",
    warningBorder: "#5C4A26",
    errorBg: "#3D2524",
    errorBorder: "#6B3532",
  },
} as const;

function tokens(mode: Mode): ThemeConfig["token"] {
  const m = palette[mode];
  const dark = mode === "dark";
  // Texto de marca: no escuro o amarelo pode ser texto; no claro, nunca.
  const brandText = dark ? palette.accent : m.text;
  return {
    colorPrimary: palette.accent,
    colorPrimaryText: brandText,
    colorPrimaryTextHover: dark ? palette.accent : m.textSecondary,
    colorPrimaryTextActive: brandText,
    colorLink: brandText,
    colorLinkHover: dark ? palette.white : m.textSecondary,
    colorLinkActive: brandText,
    // Informação sem azul: o neutro do modo.
    colorInfo: m.textSecondary,
    colorSuccess: m.success,
    colorWarning: m.warning,
    colorError: m.error,
    // Texto de estado exatamente o do DESIGN.md: o algoritmo escuro do antd o derivaria mais apagado (4,4:1).
    colorSuccessText: m.success,
    colorWarningText: m.warning,
    colorErrorText: m.error,
    colorErrorTextHover: m.error,
    colorErrorTextActive: m.error,
    // Seleção amarelada (linha marcada, botão primário filled) sem escurecer o texto por cima.
    colorPrimaryBg: palette.accentBg[mode],
    colorPrimaryBgHover: palette.accentBg[mode],
    // Placeholder legível (4,5:1): o padrão do antd fica em 1,8:1.
    colorTextPlaceholder: m.textSecondary,
    // Fundos e bordas de Alert, Result e message: tons claros no claro, escuros no escuro.
    colorSuccessBg: m.successBg,
    colorSuccessBorder: m.successBorder,
    colorInfoBg: m.infoBg,
    colorInfoBorder: m.infoBorder,
    colorWarningBg: m.warningBg,
    colorWarningBorder: m.warningBorder,
    colorErrorBg: m.errorBg,
    colorErrorBorder: m.errorBorder,

    colorBgBase: m.canvas,
    colorBgLayout: m.canvas,
    colorBgContainer: m.surface,
    colorBgElevated: dark ? palette.dark.surfaceRaised : m.surface,
    colorBgSpotlight: palette.sidebar,

    colorText: m.text,
    colorTextSecondary: m.textSecondary,
    colorTextTertiary: m.textSecondary,
    // Texto sobre preenchimento amarelo (botão primário, dia escolhido, passo atual).
    colorTextLightSolid: palette.onAccent,

    colorBorder: m.border,
    colorBorderSecondary: m.border,
    controlOutline: dark ? "rgba(255, 214, 10, 0.35)" : "rgba(20, 20, 20, 0.25)",
    // O antd desenha o contorno de foco com colorPrimaryBorder (style/index.js, genFocusOutline).
    colorPrimaryBorder: m.focus,

    fontFamily: '"Archivo", "Segoe UI", system-ui, -apple-system, sans-serif',
    fontFamilyCode: '"JetBrains Mono", ui-monospace, monospace',
    borderRadius: 8,
    borderRadiusLG: 16,
    borderRadiusSM: 8,
  };
}

function components(mode: Mode): ThemeConfig["components"] {
  const m = palette[mode];
  const dark = mode === "dark";
  // Texto sobre vermelho de erro: branco no claro, preto no escuro (o vermelho do escuro é claro).
  const onError = dark ? palette.onAccent : palette.white;
  return {
    Button: {
      primaryColor: palette.onAccent,
      dangerColor: onError,
      defaultHoverColor: dark ? palette.accent : m.text,
      defaultHoverBorderColor: dark ? palette.accent : m.text,
      defaultActiveColor: dark ? palette.accent : m.text,
      defaultActiveBorderColor: dark ? palette.accent : m.text,
      borderRadius: 999,
      borderRadiusLG: 999,
      borderRadiusSM: 999,
    },
    Card: { borderRadiusLG: 24 },
    Tag: { borderRadiusSM: 999 },
    Input: { activeBorderColor: m.focus, hoverBorderColor: m.textSecondary, borderRadiusLG: 8 },
    InputNumber: { activeBorderColor: m.focus, hoverBorderColor: m.textSecondary },
    Select: { activeBorderColor: m.focus, hoverBorderColor: m.textSecondary },
    DatePicker: { activeBorderColor: m.focus, hoverBorderColor: m.textSecondary },
    Tabs: {
      itemSelectedColor: dark ? palette.accent : m.text,
      itemHoverColor: dark ? palette.accent : m.textSecondary,
      itemActiveColor: dark ? palette.accent : m.text,
      inkBarColor: dark ? palette.accent : m.text,
    },
    Menu: { itemSelectedBg: palette.accent, itemSelectedColor: palette.onAccent, horizontalItemSelectedColor: dark ? palette.accent : m.text },
    // Sob o ponteiro o número da página ativa continua preto sobre o amarelo (claro e escuro).
    Pagination: { itemActiveBg: palette.accent, itemActiveColor: palette.onAccent, itemActiveColorHover: palette.onAccent },
    // No claro o amarelo não é texto nem traço fino: rádio e botão de rádio marcados ficam em preto;
    // o botão de rádio "solid" marcado continua amarelo com texto preto.
    Radio: {
      colorPrimary: dark ? palette.accent : m.text,
      buttonSolidCheckedColor: palette.onAccent,
      buttonSolidCheckedBg: palette.accent,
      buttonSolidCheckedHoverBg: palette.accent,
      buttonSolidCheckedActiveBg: palette.accent,
    },
    // Letras do Avatar sem imagem: neutro do modo, não o placeholder.
    Avatar: { colorTextPlaceholder: m.border, colorTextLightSolid: m.text },
    // Caixa marcada: amarela com marca preta no escuro; preta com marca branca no claro.
    Checkbox: dark
      ? { colorWhite: palette.onAccent }
      : { colorPrimary: m.text, colorPrimaryHover: m.textSecondary, colorWhite: palette.white },
    // Passos no claro: ícone e passo atual em preto, número branco; no escuro, o amarelo do tema.
    Steps: dark ? {} : { colorPrimary: m.text, colorTextLightSolid: palette.white },
    // Componentes que pintam texto claro sobre fundo escuro ou sobre vermelho.
    Tooltip: { colorTextLightSolid: palette.white },
    Image: { colorTextLightSolid: palette.white },
    Spin: { colorTextLightSolid: palette.white },
    Badge: { colorTextLightSolid: onError },
    Dropdown: { colorTextLightSolid: onError },
    Layout: { headerBg: m.surface, bodyBg: m.canvas, siderBg: palette.sidebar },
  };
}

// O algoritmo escuro troca colorPrimary, colorError, colorSuccess e colorWarning
// pelo tom 7 da paleta que ele gera (theme/shared/genColorMapToken): o amarelo
// fica fechado e o vermelho cai a 4,4:1. Este passo devolve o valor do DESIGN.md.
const keepSeedColors: MappingAlgorithm = (seed, map) => ({
  ...(map ?? theme.defaultAlgorithm(seed)),
  colorPrimary: seed.colorPrimary,
  colorError: seed.colorError,
  colorSuccess: seed.colorSuccess,
  colorWarning: seed.colorWarning,
});

/** Tema pronto para `<ConfigProvider theme={antdTheme(mode)}>`. */
export function antdTheme(mode: Mode = "light"): ThemeConfig {
  return {
    algorithm: mode === "dark" ? [theme.darkAlgorithm, keepSeedColors] : theme.defaultAlgorithm,
    token: tokens(mode),
    components: components(mode),
  };
}
