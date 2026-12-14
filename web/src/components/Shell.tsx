import { LogoutOutlined, MenuFoldOutlined, MenuOutlined, MenuUnfoldOutlined, MoonOutlined, RollbackOutlined, SunOutlined, SwapOutlined, UserSwitchOutlined } from "@ant-design/icons";
import { Alert, Button, ConfigProvider, Flex, Grid, Layout, Menu, Result, Tabs, Tag, Tooltip, Typography, theme, type MenuProps } from "antd";
import { AnimatePresence, motion } from "motion/react";
import { useEffect, useRef, useState } from "react";
import { api, ApiError, PERFIL_LABEL, type Sessao } from "@/api";
import { AjudaProvider } from "@/components/Ajuda";
import { BrandMark } from "@/components/BrandMark";
import { CastDrawer } from "@/components/CastDrawer";
import { MeuPerfil } from "@/components/MeuPerfil";
import { PessoaAvatar } from "@/components/PessoaAvatar";
import { useAtualizarPessoa } from "@/components/SessaoPessoa";
import { usePageVariants } from "@/components/motion";
import { Chat } from "@/pages/Chat";
import { ComoFunciona } from "@/pages/ComoFunciona";
import { Equipe } from "@/pages/Equipe";
import { BlockBoundary, Uso } from "@/pages/Uso";
import { Limites } from "@/pages/Limites";
import { Modelos } from "@/pages/Modelos";
import { Pessoas } from "@/pages/Pessoas";
import { Indicadores } from "@/pages/Indicadores";
import { Inicio } from "@/pages/Inicio";
import { Registros } from "@/pages/Registros";
import { Ranking } from "@/pages/Ranking";
import { Simulador } from "@/pages/Simulador";
import { ApiSwitch } from "@/pages/ApiSwitch";
import { Assistentes } from "@/pages/Assistentes";
import { Canais } from "@/pages/Canais";
import { Catalogo } from "@/pages/Catalogo";
import { Gestao } from "@/pages/Gestao";
import { go, grupoDe, homeFor, menuFor, readHash, routes, type Grupo, type RouteKey } from "@/routes";
import { VitrineProvider } from "@/vitrine/estado";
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
      // Título do grupo "Para onde o produto cresce" (DESIGN.md, Navegação: caixa alta em sidebar-text-muted, 11 px).
      darkGroupTitleColor: sidebarSurface.muted,
      groupTitleFontSize: 11,
    },
  },
};

const PAGES: Partial<Record<RouteKey, (pessoa: Sessao["pessoa"]) => React.ReactNode>> = { inicio: (pessoa) => <Inicio perfil={pessoa.perfil} />, indicadores: () => <Indicadores />, simulador: () => <Simulador />, pessoas: () => <Pessoas />, modelos: () => <Modelos />, chat: () => <Chat />, equipe: () => <Equipe />, limites: () => <Limites />, uso: (pessoa) => <Uso perfil={pessoa.perfil} />, registros: (pessoa) => <Registros pessoa={pessoa} />, "como-funciona": () => <ComoFunciona />, "api-switch": () => <ApiSwitch />, assistentes: () => <Assistentes />, catalogo: (pessoa) => <Catalogo perfil={pessoa.perfil} setor={pessoa.setor} />, canais: () => <Canais />, gestao: () => <Gestao /> };
// A aba "Ranking" de "Uso" (R3b, S5).
PAGES.ranking = (pessoa) => <Ranking pessoa={pessoa} />;

// A lateral lembrada no navegador (porta 6): recolhida ou não, e a largura entre 220 e 360 px.
const RECOLHIDO = "switch.menu.recolhido";
const LARGURA = "switch.menu.largura";
const LARGURA_PADRAO = 264;
const LARGURA_MIN = 220;
const LARGURA_MAX = 360;
const PASSO = 16;
const limitar = (px: number) => Math.min(LARGURA_MAX, Math.max(LARGURA_MIN, Math.round(px)));
const larguraGuardada = () => {
  const salva = Number(localStorage.getItem(LARGURA));
  return Number.isFinite(salva) && salva > 0 ? limitar(salva) : LARGURA_PADRAO;
};

type Props = { sessao: Sessao; onSwap: (sessao: Sessao) => void; onLeft: () => void };

// Critérios 41 e 42: enquanto o administrador vê outra pessoa, a faixa diz quem entrou e devolve a sessão a ele.
// A altura dela vai para `--faixa-troca`, que o chat e a "Equipe" descontam da altura deles, como fazem com a do exemplo.
function FaixaQuemEntrou({ entrou, vendo, onSwap }: { entrou: { nome: string; email: string }; vendo: string; onSwap: (sessao: Sessao) => void }) {
  const [voltando, setVoltando] = useState(false);
  const [erro, setErro] = useState<string | null>(null);
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const raiz = document.documentElement;
    const medir = () => raiz.style.setProperty("--faixa-troca", `${ref.current?.offsetHeight ?? 0}px`);
    medir();
    const observador = new ResizeObserver(medir);
    if (ref.current) observador.observe(ref.current);
    return () => {
      observador.disconnect();
      raiz.style.removeProperty("--faixa-troca");
    };
  }, []);
  const voltar = async () => {
    setVoltando(true);
    setErro(null);
    try {
      onSwap(await api.trocar(entrou.email));
    } catch (failure) {
      setErro(failure instanceof ApiError ? failure.message : "Não foi possível voltar agora.");
      setVoltando(false);
    }
  };
  return (
    <div ref={ref}>
    <Alert
      banner
      type="info"
      showIcon
      icon={<UserSwitchOutlined />}
      title={`Você entrou como ${entrou.nome} e está vendo como ${vendo}.`}
      description={erro ?? undefined}
      action={
        <Button size="small" icon={<RollbackOutlined />} onClick={voltar} loading={voltando}>
          Voltar para {entrou.nome}
        </Button>
      }
    />
    </div>
  );
}

export function Shell({ sessao, onSwap, onLeft }: Props) {
  const { pessoa, demo } = sessao;
  const [asked, setAsked] = useState<RouteKey | null>(readHash);
  const [menuOpen, setMenuOpen] = useState(false);
  const [castOpen, setCastOpen] = useState(false);
  const [perfilOpen, setPerfilOpen] = useState(false);
  const atualizarPessoa = useAtualizarPessoa();
  const [leaving, setLeaving] = useState(false);
  const { mode, setMode } = useThemeState();
  const { token } = theme.useToken();
  const pageVariants = usePageVariants();
  const screens = Grid.useBreakpoint();
  const mobile = !screens.md;
  const first = homeFor(pessoa);
  const grupos = menuFor(pessoa.perfil);
  const [recolhido, setRecolhido] = useState(() => localStorage.getItem(RECOLHIDO) === "1");
  const [largura, setLargura] = useState(larguraGuardada);
  const [arrastando, setArrastando] = useState(false);
  const arrasto = useRef<{ x: number; w: number } | null>(null);
  const collapsed = !mobile && recolhido;

  useEffect(() => {
    if (recolhido) localStorage.setItem(RECOLHIDO, "1");
    else localStorage.removeItem(RECOLHIDO);
  }, [recolhido]);
  useEffect(() => {
    localStorage.setItem(LARGURA, String(largura));
  }, [largura]);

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

  const grupo = forbidden ? undefined : grupoDe(pessoa.perfil, page);

  const menuItem = (item: Grupo) => ({
    key: item.key,
    icon: (
      <span className="nav-icon">
        {item === grupo && <motion.span layoutId="nav-indicator" className="nav-indicator" transition={{ type: "spring", bounce: 0, visualDuration: 0.35 }} />}
        <span
          className="nav-chip"
          style={item === grupo ? { background: sidebarSurface.onAccent, color: sidebarSurface.indicator } : { background: tint(palette.accent, 0.16), color: palette.accent }}
        >
          {item.icon}
        </span>
      </span>
    ),
    // Texto simples: com a lateral recolhida, o antd mostra o nome em dica (critério 52).
    label: item.label,
  });
  // Os itens com `secao` entram num grupo do menu com título (critério 1); recolhida, a lateral esconde o título.
  const menuItems: MenuProps["items"] = [];
  for (const item of grupos) {
    const anterior = menuItems[menuItems.length - 1];
    if (!item.secao) menuItems.push(menuItem(item));
    else if (anterior && anterior.type === "group" && anterior.key === item.secao) anterior.children?.push(menuItem(item));
    else menuItems.push({ type: "group", key: item.secao, label: collapsed ? null : item.secao, children: [menuItem(item)] });
  }
  const abrirGrupo = (key: string) => {
    const escolhido = grupos.find((item) => item.key === key);
    if (escolhido) go(escolhido.abas[0].key);
  };

  const showSider = !mobile || menuOpen;

  return (
    <AjudaProvider>
    <VitrineProvider>
    <Layout style={{ minHeight: "100vh" }}>
      {showSider && (
        <Sider
          width={mobile ? LARGURA_PADRAO : largura}
          collapsible
          collapsed={collapsed}
          collapsedWidth={80}
          trigger={null}
          className="app-sider"
          style={{
            ...(arrastando ? { transition: "none" } : null),
            background: sidebarSurface.background,
            position: mobile ? "fixed" : "sticky",
            top: 0,
            left: 0,
            height: "100vh",
            zIndex: 30,
            "--nav-accent": sidebarSurface.indicator,
          } as React.CSSProperties}
        >
          {!mobile && !collapsed && (
            // Alça de largura (critério 53): arrastar, ou setas com a alça em foco. Some no celular e com a lateral recolhida.
            <div
              className="nav-resize"
              role="separator"
              aria-orientation="vertical"
              aria-label="Largura do menu"
              aria-valuemin={LARGURA_MIN}
              aria-valuemax={LARGURA_MAX}
              aria-valuenow={largura}
              tabIndex={0}
              title="Arraste ou use as setas para ajustar a largura"
              data-dragging={arrastando}
              onPointerDown={(event) => {
                event.currentTarget.setPointerCapture(event.pointerId);
                arrasto.current = { x: event.clientX, w: largura };
                setArrastando(true);
              }}
              onPointerMove={(event) => arrasto.current && setLargura(limitar(arrasto.current.w + event.clientX - arrasto.current.x))}
              onPointerUp={() => {
                arrasto.current = null;
                setArrastando(false);
              }}
              onPointerCancel={() => {
                arrasto.current = null;
                setArrastando(false);
              }}
              onKeyDown={(event) => {
                const passo: Record<string, (atual: number) => number> = { ArrowRight: (atual) => atual + PASSO, ArrowLeft: (atual) => atual - PASSO, Home: () => LARGURA_MIN, End: () => LARGURA_MAX };
                const next = passo[event.key];
                if (!next) return;
                event.preventDefault();
                setLargura((atual) => limitar(next(atual)));
              }}
            />
          )}
          <ConfigProvider theme={menuTheme}>
            <Flex vertical style={{ height: "100%" }}>
              <Flex align="center" gap={12} style={{ height: 68, padding: collapsed ? "0 24px" : "0 22px", flexShrink: 0 }}>
                <BrandMark size={32} />
                {!collapsed && (
                  <Typography.Text strong style={{ fontSize: 15, color: sidebarSurface.textStrong, lineHeight: 1.2 }}>
                    Chat corporativo
                    <br />
                    <span style={{ fontWeight: 400, fontSize: 12, color: sidebarSurface.muted }}>com switch</span>
                  </Typography.Text>
                )}
              </Flex>
              <div aria-hidden style={{ height: 3, background: signatureGradient, flexShrink: 0 }} />
              <nav className="side-nav" aria-label="Menu" style={{ flex: 1, overflowY: "auto", overflowX: "hidden", padding: "10px 0" }}>
                <Menu theme="dark" mode="inline" selectedKeys={grupo ? [grupo.key] : []} onClick={({ key }) => abrirGrupo(key)} style={{ borderInlineEnd: 0 }} items={menuItems} />
              </nav>
              {!mobile && (
                <div style={{ padding: collapsed ? "4px 16px 0" : "4px 14px 0", flexShrink: 0 }}>
                  <Tooltip title={collapsed ? "Expandir menu" : undefined} placement="right">
                    <Button
                      type="text"
                      block
                      onClick={() => setRecolhido(!recolhido)}
                      aria-label={collapsed ? "Expandir menu" : "Recolher menu"}
                      icon={collapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
                      style={{ color: sidebarSurface.text, justifyContent: collapsed ? "center" : "flex-start", height: 38 }}
                    >
                      {!collapsed && "Recolher menu"}
                    </Button>
                  </Tooltip>
                </div>
              )}
              {/* O cartão da pessoa abre "Meu perfil" (critério 25); recolhida, fica só o avatar. */}
              <div style={{ padding: collapsed ? "12px 16px 20px" : "12px 14px 20px" }}>
                <Button
                  type="text"
                  block
                  onClick={() => setPerfilOpen(true)}
                  aria-label={`Meu perfil: ${pessoa.nome}`}
                  style={{ height: "auto", padding: collapsed ? 6 : "8px 8px", justifyContent: collapsed ? "center" : "flex-start", textAlign: "left", color: sidebarSurface.text, borderRadius: 16 }}
                >
                  <Flex align="center" gap={10} style={{ minWidth: 0, width: "100%", justifyContent: collapsed ? "center" : "flex-start" }}>
                    <PessoaAvatar avatar={pessoa.avatar} size={36} />
                    {!collapsed && (
                      <Flex vertical style={{ minWidth: 0, lineHeight: 1.3 }}>
                        <Typography.Text style={{ color: sidebarSurface.textStrong }} strong ellipsis>
                          {pessoa.nome}
                        </Typography.Text>
                        <Typography.Text style={{ color: sidebarSurface.muted, fontSize: 12 }} ellipsis>
                          {PERFIL_LABEL[pessoa.perfil]}
                          {pessoa.setor ? ` · ${pessoa.setor}` : ""}
                        </Typography.Text>
                      </Flex>
                    )}
                  </Flex>
                </Button>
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
          <Button type="text" shape="circle" aria-label={`Meu perfil: ${pessoa.nome}`} onClick={() => setPerfilOpen(true)} style={{ width: 40, height: 40, padding: 0, flexShrink: 0 }}>
            <PessoaAvatar avatar={pessoa.avatar} size={36} />
          </Button>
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
          {/* Em 390 px o avatar ocupa o lugar da etiqueta: o nome fica legível, e o perfil está em "Meu perfil" e no cartão do menu. */}
          {!mobile && (
            <Tag variant="filled" style={{ margin: 0, borderRadius: 999 }}>
              {PERFIL_LABEL[pessoa.perfil]}
              {pessoa.setor ? ` · ${pessoa.setor}` : ""}
            </Tag>
          )}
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
        {sessao.entrou_como && <FaixaQuemEntrou entrou={sessao.entrou_como} vendo={pessoa.nome} onSwap={onSwap} />}

        <Content style={{ padding: mobile ? "12px 16px 40px" : "16px 24px 48px", maxWidth: 1440, width: "100%", margin: "0 auto" }}>
          {grupo && grupo.abas.length > 1 && (
            // Abas do grupo (critério 51): cada uma é um endereço, então "voltar" do navegador volta à aba anterior.
            <Tabs activeKey={page} onChange={(key) => go(key as RouteKey)} items={grupo.abas.map((aba) => ({ key: aba.key, label: aba.label }))} style={{ marginBottom: 4 }} />
          )}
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

      <MeuPerfil open={perfilOpen} pessoa={pessoa} trocada={sessao.entrou_como !== null} onClose={() => setPerfilOpen(false)} onPessoa={atualizarPessoa} />
      {demo && <CastDrawer open={castOpen} current={pessoa.email} onClose={() => setCastOpen(false)} onSwap={onSwap} />}
    </Layout>
    </VitrineProvider>
    </AjudaProvider>
  );
}
