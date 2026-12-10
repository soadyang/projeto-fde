import { StopOutlined, WarningOutlined } from "@ant-design/icons";
import { Tag } from "antd";
import type { Faixa } from "@/api";
import { palette } from "@/theme/antd-theme";
import { useThemeState } from "@/theme/theme-context";

// A faixa vem pronta do switch (porta 1); aqui só se escolhe o token da cor (porta 7, AD-057).
// Sobre o cartão amarelo do escuro, a escala usa os tons do claro, que passam de 4:1 sobre o amarelo.
export function useFaixaCor(faixa: Faixa, sobreAmarelo = false): { cor: string; fundo: string } | null {
  const { mode } = useThemeState();
  if (!faixa) return null;
  const tons = palette.limit[sobreAmarelo ? "light" : mode];
  if (faixa === "baixa") return { cor: tons.low, fundo: tons.lowBg };
  if (faixa === "media") return { cor: tons.mid, fundo: tons.midBg };
  return { cor: tons.high, fundo: tons.highBg };
}

const ETIQUETA = {
  alta: { icon: <WarningOutlined />, texto: "acima de 80%" },
  bloqueio: { icon: <StopOutlined />, texto: "bloqueado" },
} as const;

/** A etiqueta do limite: só nas faixas alta e bloqueio, com o ícone e a palavra que as distinguem (critério 38). */
export function FaixaTag({ faixa, sobreAmarelo = false }: { faixa: Faixa; sobreAmarelo?: boolean }) {
  const tons = useFaixaCor(faixa, sobreAmarelo);
  if (!tons || (faixa !== "alta" && faixa !== "bloqueio")) return null;
  const { icon, texto } = ETIQUETA[faixa];
  return (
    <Tag variant="filled" icon={icon} data-faixa={faixa} style={{ margin: 0, borderRadius: 999, background: tons.fundo, color: tons.cor, fontWeight: 600 }}>
      {texto}
    </Tag>
  );
}
