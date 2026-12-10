import { palette } from "./antd-theme";

/** Os cinco nomes de cor do avatar, na ordem da porta 5 da R3a; o `switch` decide qual vale para cada pessoa. */
export type CorAvatar = "amarelo" | "laranja" | "ambar" | "ardosia" | "preto";

/** Cada nome aponta para um token que já existe (DESIGN.md: accent, accent-2, light-tone-amber, light-tone-slate, sidebar). */
export const avatarFundo: Record<CorAvatar, string> = {
  amarelo: palette.accent,
  laranja: palette.accent2,
  ambar: palette.tone.light.amber,
  ardosia: palette.tone.light.slate,
  preto: palette.sidebar,
};

/** O rótulo lido em "Meu perfil" e pelo leitor de tela (critério 27). */
export const avatarRotulo: Record<CorAvatar, string> = {
  amarelo: "Amarelo",
  laranja: "Laranja",
  ambar: "Âmbar",
  ardosia: "Ardósia",
  preto: "Preto",
};

export const CORES_AVATAR = Object.keys(avatarFundo) as CorAvatar[];

// O rosto desenhado (DESIGN.md, Avatar): pele e cabelo são cores de ilustração, a roupa vem da paleta
// e o traço é `on-accent`. Nenhuma foto e nenhum serviço de fora.
export const avatarPeles = ["#E7DAC1", "#D6C098", "#C9AC7E", "#A6844F", "#8A6B3D", "#6B5230"] as const;
export const avatarCabelos = ["#141414", "#26262B", "#6B5230", "#7A3A1A", "#A07800", "#4B5058"] as const;
export const avatarRoupas = [palette.light.canvas, palette.white, palette.dark.surfaceRaised, palette.tone.dark.slate, palette.light.border] as const;
export const avatarTraco = palette.onAccent;
