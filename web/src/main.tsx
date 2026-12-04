import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { App as AntApp, ConfigProvider } from "antd";
// build ESM do locale: o CJS perde o locale da Pagination no Vite.
import ptBR from "antd/es/locale/pt_BR";
import { MotionConfig } from "motion/react";
import { antdTheme } from "@/theme/antd-theme";
import { ThemeStateProvider, useThemeState } from "@/theme/theme-context";
import App from "./App";
import "./index.css";

function ThemedRoot() {
  const { mode } = useThemeState();
  return (
    <ConfigProvider theme={antdTheme(mode)} locale={ptBR}>
      <AntApp>
        {/* reducedMotion="user": respeita prefers-reduced-motion do sistema */}
        <MotionConfig reducedMotion="user">
          <App />
        </MotionConfig>
      </AntApp>
    </ConfigProvider>
  );
}

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <ThemeStateProvider>
      <ThemedRoot />
    </ThemeStateProvider>
  </StrictMode>,
);
