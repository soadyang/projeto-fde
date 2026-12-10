/**
 * Tema dos gráficos (@ant-design/charts) com os valores de `palette` (DESIGN.md).
 * Amarelo é a primeira série, laranja a segunda, depois neutros. Verde e vermelho
 * não são série: ficam com sucesso, erro e deltas.
 *
 * As três rotas usam as cores que o chat já dá: a forte em amarelo, a de número e
 * a simples em neutros do modo (web/src/components/Turno.tsx).
 */
import { theme } from "antd";
import type { Rota } from "@/api";
import { palette } from "./antd-theme";
import { useThemeState } from "./theme-context";

const palettes = {
  light: {
    categorical: [palette.accent, palette.accent2, palette.light.text, palette.tone.light.slate, palette.sidebarTextMuted, palette.tone.light.amber],
    rotas: { numero: palette.light.text, simples: palette.sidebarTextMuted, forte: palette.accent } as Record<Rota, string>,
  },
  dark: {
    categorical: [palette.accent, palette.accent2, palette.dark.text, palette.tone.dark.slate, palette.sidebarTextMuted, palette.tone.light.slate],
    rotas: { numero: palette.dark.text, simples: palette.tone.dark.slate, forte: palette.accent } as Record<Rota, string>,
  },
} as const;

export function useChartTheme() {
  const { mode } = useThemeState();
  const { token } = theme.useToken();
  const p = palettes[mode];
  return {
    token,
    mode,
    palette: p.categorical as readonly string[],
    rotas: p.rotas,
    primary: palette.accent,
    accent: palette.accent2,
    // Tema G2: base classic/classicDark, paleta e fundo transparente (herda a superfície do Card).
    // Não sobrescrever `axis` nem `legend` aqui: o G2 não mescla esses blocos e os rótulos somem.
    g2Theme: {
      type: mode === "dark" ? "classicDark" : "classic",
      view: { viewFill: "transparent" },
      category10: p.categorical,
      category20: p.categorical,
    },
  };
}
