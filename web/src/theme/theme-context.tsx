import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { palette, type Mode } from "./antd-theme";

export type { Mode };

const KEY = "chat.modo";

type ThemeState = { mode: Mode; setMode: (m: Mode) => void };

const ThemeCtx = createContext<ThemeState | null>(null);

function saved(): Mode {
  try {
    return localStorage.getItem(KEY) === "dark" ? "dark" : "light";
  } catch {
    return "light";
  }
}

// Abre no claro (AD-025) e guarda a escolha no navegador.
export function ThemeStateProvider({ children }: { children: ReactNode }) {
  const [mode, setMode] = useState<Mode>(saved);
  const value = useMemo(() => ({ mode, setMode }), [mode]);
  useEffect(() => {
    try {
      localStorage.setItem(KEY, mode);
    } catch {
      // Sem armazenamento, o modo vale só nesta aba.
    }
    const root = document.documentElement;
    root.dataset.mode = mode;
    root.style.setProperty("--app-text", palette[mode].text);
    root.style.setProperty("--app-text-secondary", palette[mode].textSecondary);
    root.style.setProperty("--app-white", palette.white);
    root.style.setProperty("--app-canvas", palette[mode].canvas);
    root.style.setProperty("--app-surface", palette[mode].surface);
  }, [mode]);
  return <ThemeCtx.Provider value={value}>{children}</ThemeCtx.Provider>;
}

export function useThemeState() {
  const ctx = useContext(ThemeCtx);
  if (!ctx) throw new Error("useThemeState fora de ThemeStateProvider");
  return ctx;
}
