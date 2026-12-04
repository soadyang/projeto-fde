import { palette } from "./antd-theme";

// A lateral é preta nos dois modos (DESIGN.md: sidebar, sidebar-text, accent, on-accent).
export const sidebarSurface = {
  background: palette.sidebar,
  text: palette.sidebarText,
  textStrong: palette.white,
  muted: palette.sidebarTextMuted,
  indicator: palette.accent,
  onAccent: palette.onAccent,
} as const;

// Linha-assinatura: amarelo → laranja.
export const signatureGradient = `linear-gradient(90deg, ${palette.accent} 0%, ${palette.accent2} 100%)`;

/** hex "#RRGGBB" + alpha 0–1 → rgba(), para tintas a partir de uma cor da paleta. */
export function tint(hex: string, alpha: number) {
  const n = parseInt(hex.slice(1), 16);
  return `rgba(${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}, ${alpha})`;
}
