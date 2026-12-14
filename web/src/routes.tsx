import { ApiOutlined, AppstoreOutlined, BarChartOutlined, CalculatorOutlined, ClusterOutlined, ControlOutlined, DashboardOutlined, HomeOutlined, IdcardOutlined, MessageOutlined, NodeIndexOutlined, ProfileOutlined, RobotOutlined, SettingOutlined, ShareAltOutlined, SlidersOutlined, TeamOutlined, TrophyOutlined } from "@ant-design/icons";
import { useSyncExternalStore, type ReactNode } from "react";
import type { Perfil, Pessoa } from "@/api";

export type RouteKey = "inicio" | "chat" | "equipe" | "limites" | "indicadores" | "simulador" | "pessoas" | "modelos" | "uso" | "registros" | "como-funciona" | "ranking" | "api-switch" | "assistentes" | "catalogo" | "canais" | "gestao";

type Route = { label: string; icon: ReactNode; perfis: Perfil[]; pronta: boolean };

// Ordem do menu por perfil (critério 12). Cada item entra no menu na fatia que constrói a tela dele.
export const routes: Record<RouteKey, Route> = {
  inicio: { label: "Início", icon: <HomeOutlined />, perfis: ["colaborador", "gestor"], pronta: true },
  indicadores: { label: "Indicadores", icon: <DashboardOutlined />, perfis: ["admin"], pronta: true },
  simulador: { label: "Simulador de retorno", icon: <CalculatorOutlined />, perfis: ["admin"], pronta: true },
  pessoas: { label: "Usuários", icon: <IdcardOutlined />, perfis: ["admin"], pronta: true },
  modelos: { label: "Modelos", icon: <ClusterOutlined />, perfis: ["admin"], pronta: true },
  chat: { label: "Chat", icon: <MessageOutlined />, perfis: ["colaborador", "gestor"], pronta: true },
  equipe: { label: "Conversas da equipe", icon: <TeamOutlined />, perfis: ["gestor"], pronta: true },
  limites: { label: "Limites", icon: <SlidersOutlined />, perfis: ["gestor", "admin"], pronta: true },
  uso: { label: "Uso", icon: <BarChartOutlined />, perfis: ["admin", "gestor", "colaborador"], pronta: true },
  registros: { label: "Registros", icon: <ProfileOutlined />, perfis: ["admin", "gestor", "colaborador"], pronta: true },
  "como-funciona": { label: "Como funciona", icon: <NodeIndexOutlined />, perfis: ["admin", "gestor", "colaborador"], pronta: true },
  ranking: { label: "Ranking", icon: <TrophyOutlined />, perfis: ["admin", "gestor", "colaborador"], pronta: true },
  // A vitrine em camadas (AD-087, AD-092): as cinco telas, para os três perfis.
  "api-switch": { label: "API do switch", icon: <ApiOutlined />, perfis: ["admin", "gestor", "colaborador"], pronta: true },
  assistentes: { label: "Assistentes por setor", icon: <RobotOutlined />, perfis: ["admin", "gestor", "colaborador"], pronta: true },
  catalogo: { label: "Skills e MCP", icon: <AppstoreOutlined />, perfis: ["admin", "gestor", "colaborador"], pronta: true },
  canais: { label: "Canais", icon: <ShareAltOutlined />, perfis: ["admin", "gestor", "colaborador"], pronta: true },
  gestao: { label: "Gestão da plataforma", icon: <ControlOutlined />, perfis: ["admin", "gestor", "colaborador"], pronta: true },
};

export type Aba = { key: RouteKey; label: string };
/** `secao`: o título do grupo do menu em que o item aparece (o menu do antd com `type: "group"`). */
export type Grupo = { key: string; label: string; icon: ReactNode; abas: Aba[]; secao?: string };

const so = (key: RouteKey): Grupo => ({ key, label: routes[key].label, icon: routes[key].icon, abas: [{ key, label: routes[key].label }] });
const USO: Grupo = { key: "uso", label: "Uso", icon: <BarChartOutlined />, abas: [{ key: "uso", label: "Resumo" }, { key: "registros", label: "Registros" }] };
// "Para onde o produto cresce" (critério 1): as cinco vitrines, nesta ordem, cada uma um item do menu, nos três perfis.
export const VITRINE_SECAO = "Para onde o produto cresce";
const VITRINE = (): Grupo[] => (["api-switch", "assistentes", "catalogo", "canais", "gestao"] as const).map((key) => ({ ...so(key), secao: VITRINE_SECAO }));

// Menu em grupos com abas (critérios 47 e 48, porta 5). As chaves de rota continuam as de antes: cada uma abre o grupo na aba dela.
const MENU: Record<Perfil, Grupo[]> = {
  admin: [
    { key: "indicadores", label: "Indicadores", icon: <DashboardOutlined />, abas: [{ key: "indicadores", label: "Painel" }, { key: "simulador", label: "Simulador" }] },
    USO,
    { key: "configuracoes", label: "Configurações", icon: <SettingOutlined />, abas: [{ key: "pessoas", label: "Usuários" }, { key: "limites", label: "Limites" }, { key: "modelos", label: "Modelos" }] },
    so("como-funciona"),
    ...VITRINE(),
  ],
  gestor: [so("inicio"), so("chat"), { key: "equipe", label: "Equipe", icon: <TeamOutlined />, abas: [{ key: "equipe", label: "Conversas" }, { key: "limites", label: "Limites" }] }, USO, ...VITRINE()],
  colaborador: [so("inicio"), so("chat"), USO, ...VITRINE()],
};

export function menuFor(perfil: Perfil): Grupo[] {
  return MENU[perfil];
}

/** O grupo do menu que mostra esta rota para o perfil; `undefined` quando a rota não está no menu dele (o "Como funciona" do gestor e do colaborador). */
export function grupoDe(perfil: Perfil, key: RouteKey): Grupo | undefined {
  return MENU[perfil].find((grupo) => grupo.abas.some((aba) => aba.key === key));
}

export function firstFor(perfil: Perfil): RouteKey {
  return MENU[perfil][0].abas[0].key;
}

/** A tela de abertura vem do `switch` em `pessoa.inicio`; valor que não é tela do menu da pessoa cai no primeiro item dele. */
export function homeFor(pessoa: Pessoa): RouteKey {
  return grupoDe(pessoa.perfil, pessoa.inicio as RouteKey) ? (pessoa.inicio as RouteKey) : firstFor(pessoa.perfil);
}

/** A rota que o endereço pede; `null` quando não é nenhuma conhecida. */
export function readHash(): RouteKey | null {
  const key = window.location.hash.replace(/^#\/?/, "").split("?")[0];
  return key in routes ? (key as RouteKey) : null;
}

export function go(key: RouteKey) {
  window.location.hash = `/${key}`;
}

// ---------------------------------------------------------------- item aberto pelo endereço (door 3, AD-092)

/** O item que o endereço pede em `#/<chave>?item=<id>`; `null` sem ele. É o único leitor do `?` do endereço. */
export function readItem(): string | null {
  const consulta = window.location.hash.split("?")[1];
  return consulta ? new URLSearchParams(consulta).get("item") || null : null;
}

/** Abre o item de uma tela no endereço, para o voltar do navegador voltar à lista. */
export function goItem(key: RouteKey, id: string) {
  window.location.hash = `/${key}?item=${encodeURIComponent(id)}`;
}

const ouvirEndereco = (mudou: () => void) => {
  window.addEventListener("hashchange", mudou);
  return () => window.removeEventListener("hashchange", mudou);
};

/** O item do endereço, atualizado a cada mudança do hash. */
export function useItemDoEndereco(): string | null {
  return useSyncExternalStore(ouvirEndereco, readItem);
}

// ---------------------------------------------------------------- produto com dados de exemplo (R3b)

/** No exemplo o "Simulador" sai do menu e do endereço (critério 21): ele lê a medição, que não é do banco de exemplo. */
export function semSimulador() {
  routes.simulador = { ...routes.simulador, perfis: [] };
  for (const grupos of Object.values(MENU)) {
    for (const grupo of grupos) grupo.abas = grupo.abas.filter((aba) => aba.key !== "simulador");
  }
}

// ---------------------------------------------------------------- ranking (R3b, S5)

// "Ranking" é a terceira aba de "Uso" nos três perfis (critério 44); `#/ranking` abre "Uso" nela.
USO.abas.push({ key: "ranking", label: "Ranking" });
