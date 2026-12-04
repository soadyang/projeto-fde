import { ThunderboltFilled } from "@ant-design/icons";
import { palette } from "@/theme/antd-theme";

// Símbolo provisório do produto: ícone do antd num círculo amarelo (AD-025, item 4), até existir um logotipo.
export function BrandMark({ size = 32, label }: { size?: number; label?: string }) {
  return (
    <span
      role={label ? "img" : undefined}
      aria-label={label}
      aria-hidden={label ? undefined : true}
      style={{
        width: size,
        height: size,
        borderRadius: 999,
        background: palette.accent,
        color: palette.onAccent,
        display: "inline-flex",
        alignItems: "center",
        justifyContent: "center",
        fontSize: Math.round(size * 0.5),
        flexShrink: 0,
      }}
    >
      <ThunderboltFilled />
    </span>
  );
}
