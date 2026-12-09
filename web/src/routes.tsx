import { ApiOutlined, BarChartOutlined, CalculatorOutlined, ClusterOutlined, DashboardOutlined, HomeOutlined, IdcardOutlined, MessageOutlined, NodeIndexOutlined, ProfileOutlined, SlidersOutlined, TeamOutlined, ToolOutlined } from "@ant-design/icons";
import type { ReactNode } from "react";
import type { Perfil, Pessoa } from "@/api";

export type RouteKey = "inicio" | "chat" | "equipe" | "limites" | "indicadores" | "simulador" | "pessoas" | "modelos" | "uso" | "registros" | "como-funciona" | "skills" | "mcp";

type Route = { label: string; icon: ReactNode; perfis: Perfil[]; pronta: boolean };

// Ordem do menu por perfil (critério 12). Cada item entra no menu na fatia que constrói a tela dele.
export const routes: Record<RouteKey, Route> = {
  inicio: { label: "Início", icon: <HomeOutlined />, perfis: ["colaborador", "gestor"], pronta: true },
  indicadores: { label: "Indicadores", icon: <DashboardOutlined />, perfis: ["admin"], pronta: true },
  simulador: { label: "Simulador de retorno", icon: <CalculatorOutlined />, perfis: ["admin"], pronta: true },
  pessoas: { label: "Pessoas", icon: <IdcardOutlined />, perfis: ["admin"], pronta: true },
  modelos: { label: "Modelos", icon: <ClusterOutlined />, perfis: ["admin"], pronta: true },
  chat: { label: "Chat", icon: <MessageOutlined />, perfis: ["colaborador", "gestor"], pronta: true },
  equipe: { label: "Conversas da equipe", icon: <TeamOutlined />, perfis: ["gestor"], pronta: true },
  limites: { label: "Limites", icon: <SlidersOutlined />, perfis: ["gestor", "admin"], pronta: true },
  uso: { label: "Uso", icon: <BarChartOutlined />, perfis: ["admin", "gestor", "colaborador"], pronta: true },
  registros: { label: "Registros", icon: <ProfileOutlined />, perfis: ["admin", "gestor", "colaborador"], pronta: true },
  "como-funciona": { label: "Como funciona", icon: <NodeIndexOutlined />, perfis: ["admin", "gestor", "colaborador"], pronta: true },
  skills: { label: "Skills corporativas", icon: <ToolOutlined />, perfis: ["admin", "gestor", "colaborador"], pronta: true },
  mcp: { label: "MCP corporativo", icon: <ApiOutlined />, perfis: ["admin", "gestor", "colaborador"], pronta: true },
};

const ORDER: RouteKey[] = ["indicadores", "simulador", "pessoas", "modelos", "inicio", "chat", "equipe", "limites", "uso", "registros", "como-funciona", "skills", "mcp"];

export function menuFor(perfil: Perfil): RouteKey[] {
  return ORDER.filter((key) => routes[key].perfis.includes(perfil) && routes[key].pronta);
}

export function firstFor(perfil: Perfil): RouteKey {
  return menuFor(perfil)[0];
}

/** A tela de abertura vem do `switch` em `pessoa.inicio`; valor que não é tela do menu da pessoa cai no primeiro item dele. */
export function homeFor(pessoa: Pessoa): RouteKey {
  return (menuFor(pessoa.perfil) as string[]).includes(pessoa.inicio) ? (pessoa.inicio as RouteKey) : firstFor(pessoa.perfil);
}

/** A rota que o endereço pede; `null` quando não é nenhuma conhecida. */
export function readHash(): RouteKey | null {
  const key = window.location.hash.replace(/^#\/?/, "").split("?")[0];
  return key in routes ? (key as RouteKey) : null;
}

export function go(key: RouteKey) {
  window.location.hash = `/${key}`;
}
