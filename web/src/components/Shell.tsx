import { LogoutOutlined, MenuOutlined, MoonOutlined, SunOutlined, SwapOutlined } from "@ant-design/icons";
import { Button, ConfigProvider, Flex, Grid, Layout, Menu, Result, Tag, Tooltip, Typography, theme, type MenuProps } from "antd";
import { AnimatePresence, motion } from "motion/react";
import { useEffect, useState } from "react";
import { api, PERFIL_LABEL, type Sessao } from "@/api";
import { BrandMark } from "@/components/BrandMark";
import { CastDrawer } from "@/components/CastDrawer";
import { usePageVariants } from "@/components/motion";
import { Chat } from "@/pages/Chat";
import { ComoFunciona } from "@/pages/ComoFunciona";
import { Equipe } from "@/pages/Equipe";
import { BlockBoundary, Uso } from "@/pages/Uso";
import { Limites } from "@/pages/Limites";
import { Mcp } from "@/pages/Mcp";
import { Modelos } from "@/pages/Modelos";
import { Pessoas } from "@/pages/Pessoas";
import { Indicadores } from "@/pages/Indicadores";
import { Inicio } from "@/pages/Inicio";
import { Registros } from "@/pages/Registros";
import { Simulador } from "@/pages/Simulador";
import { Skills } from "@/pages/Skills";
import { go, homeFor, menuFor, readHash, routes, type RouteKey } from "@/routes";
import { signatureGradient, sidebarSurface, tint } from "@/theme/accents";
import { palette } from "@/theme/antd-theme";
import { useThemeState } from "@/theme/theme-context";

const { Header, Content, Sider } = Layout;

const menuTheme = {
  token: { colorPrimaryBorder: sidebarSurface.indicator },
  components: {
    Menu: {
      darkItemBg: "transparent",
      darkItemColor: sidebarSurface.text,
      darkItemHoverColor: sidebarSurface.textStrong,
      darkItemSelectedColor: sidebarSurface.onAccent,
      darkItemHoverBg: tint(palette.white, 0.06),
      darkItemSelectedBg: "transparent", // a pílula amarela é o .nav-indicator, que desliza
      itemHeight: 44,
      itemBorderRadius: 999,
      itemMarginInline: 12,
      iconMarginInlineEnd: 14,
    },
  },
};

const PAGES: Partial<Record<RouteKey, (pessoa: Sessao["pessoa"]) => React.ReactNode>> = { inicio: (pessoa) => <Inicio perfil={pessoa.perfil} />, indicadores: () => <Indicadores />, simulador: () => <Simulador />, pessoas: () => <Pessoas />, modelos: () => <Modelos />, chat: () => <Chat />, equipe: () => <Equipe />, limites: () => <Limites />, uso: (pessoa) => <Uso perfil={pessoa.perfil} />, registros: (pessoa) => <Registros pessoa={pessoa} />, "como-funciona": () => <ComoFunciona />, skills: () => <Skills />, mcp: () => <Mcp /> };

type Props = { sessao: Sessao; onSwap: (sessao: Sessao) => void; onLeft: () => void };

export function Shell({ sessao, onSwap, onLeft }: Props) {
  const { pessoa, demo } = sessao;
  const [asked, setAsked] = useState<RouteKey | null>(readHash);
  const [menuOpen, setMenuOpen] = useState(false);
  const [castOpen, setCastOpen] = useState(false);
  const [leaving, setLeaving] = useState(false);
  const { mode, setMode } = useThemeState();
  const { token } = theme.useToken();
  const pageVariants = usePageVariants();
  const screens = Grid.useBreakpoint();
  const mobile = !screens.md;
  const first = homeFor(pessoa);
  const items = menuFor(pessoa.perfil);

  useEffect(() => {
    const onHash = () => {
      setAsked(readHash());
      setMenuOpen(false);
    };
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  // Endereço desconhecido, ou tela do perfil que ainda não existe: vai para a tela de abertura da pessoa.
  const forbidden = asked !== null && !routes[asked].perfis.includes(pessoa.perfil);
  const page: RouteKey = asked !== null && !forbidden && routes[asked].pronta ? asked : first;
  useEffect(() => {
    if (!forbidden && asked !== page) go(page);
  }, [forbidden, asked, page]);

  const leave = async () => {
    setLeaving(true);
    try {
      await api.sair();
    } finally {
      setLeaving(false);
      onLeft();
    }
  };

  const menuItems: MenuProps["items"] = items.map((key) => ({
    key,
    icon: (
      <span className="nav-icon">
        {key === page && !forbidden && <motion.span layoutId="nav-indicator" className="nav-indicator" transition={{ type: "spring", bounce: 0, visualDuration: 0.35 }} />}
        <span
          className="nav-chip"
          style={key === page && !forbidden ? { background: sidebarSurface.onAccent, color: sidebarSurface.indicator } : { background: tint(palette.accent, 0.16), color: palette.accent }}
        >
          {routes[key].icon}
        </span>
      </span>
    ),
    label: routes[key].label,
  }));

  const showSider = !mobile || menuOpen;

  return (
    <Layout style={{ minHeight: "100vh" }}>
      {showSider && (
        <Sider
          width={264}
          trigger={null}
          style={{
            background: sidebarSurface.background,
            position: mobile ? "fixed" : "sticky",
            top: 0,
            left: 0,
            height: "100vh",
            zIndex: 30,
            "--nav-accent": sidebarSurface.indicator,
          } as React.CSSProperties}
        >
          <ConfigProvider theme={menuTheme}>
            <Flex vertical style={{ height: "100%" }}>
              <Flex align="center" gap={12} style={{ height: 68, padding: "0 22px", flexShrink: 0 }}>
                <BrandMark size={32} />
                <Typography.Text strong style={{ fontSize: 15, color: sidebarSurface.textStrong, lineHeight: 1.2 }}>
                  Chat corporativo
                  <br />
                  <span style={{ fontWeight: 400, fontSize: 12, color: sidebarSurface.muted }}>com switch</span>
                </Typography.Text>
              </Flex>
              <div aria-hidden style={{ height: 3, background: signatureGradient, flexShrink: 0 }} />
              <nav className="side-nav" aria-label="Menu" style={{ flex: 1, overflowY: "auto", padding: "10px 0" }}>
                <Menu theme="dark" mode="inline" selectedKeys={forbidden ? [] : [page]} onClick={({ key }) => go(key as RouteKey)} style={{ borderInlineEnd: 0 }} items={menuItems} />
              </nav>
              <div style={{ padding: "12px 22px 20px", color: sidebarSurface.text, fontSize: 12 }}>
                <Typography.Text style={{ color: sidebarSurface.textStrong, display: "block" }} strong ellipsis>
                  {pessoa.nome}
                </Typography.Text>
                <Typography.Text style={{ color: sidebarSurface.muted, fontSize: 12 }}>
                  {PERFIL_LABEL[pessoa.perfil]}
                  {pessoa.setor ? ` · ${pessoa.setor}` : ""}
                </Typography.Text>
              </div>
            </Flex>
          </ConfigProvider>
        </Sider>
      )}
      {mobile && menuOpen && (
        <div
          aria-hidden
          onClick={() => setMenuOpen(false)}
          style={{ position: "fixed", inset: 0, background: tint(palette.sidebar, 0.45), zIndex: 25 }}
        />
      )}

      <Layout style={{ minWidth: 0 }}>
        <Header
          style={{
            position: "sticky",
            top: 0,
            zIndex: 10,
            display: "flex",
            alignItems: "center",
            gap: 16,
            paddingInline: 16,
            background: token.colorBgContainer,
            borderBottom: `1px solid ${token.colorBorderSecondary}`,
          }}
        >
          {mobile && <Button type="text" aria-label={menuOpen ? "Fechar menu" : "Abrir menu"} icon={<MenuOutlined />} onClick={() => setMenuOpen(!menuOpen)} />}
          <Flex vertical style={{ minWidth: 0, lineHeight: 1.25 }}>
            <Typography.Text strong ellipsis>
              {pessoa.nome}
            </Typography.Text>
            {!mobile && (
              <Typography.Text type="secondary" style={{ fontSize: 12 }} ellipsis>
                {pessoa.email}
              </Typography.Text>
            )}
          </Flex>
          <Tag variant="filled" style={{ margin: 0, borderRadius: 999 }}>
            {PERFIL_LABEL[pessoa.perfil]}
            {pessoa.setor && !mobile ? ` · ${pessoa.setor}` : ""}
          </Tag>
          <div style={{ flex: 1 }} />
          <Flex gap={mobile ? 4 : 12} align="center">
            {demo && (
              <Tooltip title={mobile ? "Trocar de pessoa" : undefined}>
                <Button shape="round" icon={<SwapOutlined />} onClick={() => setCastOpen(true)} aria-label="Trocar de pessoa">
                  {!mobile && "Trocar de pessoa"}
                </Button>
              </Tooltip>
            )}
            <Tooltip title={mode === "dark" ? "Usar o modo claro" : "Usar o modo escuro"}>
              <Button
                shape="circle"
                type="text"
                aria-label={mode === "dark" ? "Usar o modo claro" : "Usar o modo escuro"}
                icon={mode === "dark" ? <SunOutlined /> : <MoonOutlined />}
                onClick={() => setMode(mode === "dark" ? "light" : "dark")}
              />
            </Tooltip>
            <Tooltip title={mobile ? "Sair" : undefined}>
              <Button type="text" icon={<LogoutOutlined />} onClick={leave} loading={leaving} aria-label="Sair">
                {!mobile && "Sair"}
              </Button>
            </Tooltip>
          </Flex>
        </Header>

        <Content style={{ padding: mobile ? "12px 16px 40px" : "16px 24px 48px", maxWidth: 1440, width: "100%", margin: "0 auto" }}>
          <AnimatePresence mode="wait">
            <motion.div key={forbidden ? `403-${asked}` : page} variants={pageVariants} initial="initial" animate="enter" exit="exit">
              {forbidden && asked ? (
                // Rota fora do perfil (critério 13): explica e oferece a saída.
                <Result
                  status="403"
                  title="Esta tela não é do seu perfil"
                  subTitle={`"${routes[asked].label}" é de ${routes[asked].perfis.map((perfil) => PERFIL_LABEL[perfil].toLowerCase()).join(" e ")}. Você entrou como ${PERFIL_LABEL[pessoa.perfil].toLowerCase()}.`}
                  extra={
                    <Button type="primary" onClick={() => go(first)}>
                      Ir para {routes[first].label}
                    </Button>
                  }
                />
              ) : (
                // Tela que quebra ao desenhar: o erro fica no lugar dela, e o menu e o cabeçalho continuam de pé.
                <BlockBoundary onRetry={() => undefined}>{PAGES[page]?.(pessoa)}</BlockBoundary>
              )}
            </motion.div>
          </AnimatePresence>
        </Content>
      </Layout>

      {demo && <CastDrawer open={castOpen} current={pessoa.email} onClose={() => setCastOpen(false)} onSwap={onSwap} />}
    </Layout>
  );
}
