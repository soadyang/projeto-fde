export type Perfil = "admin" | "gestor" | "colaborador";

export type Pessoa = {
  email: string;
  nome: string;
  perfil: Perfil;
  setor: string | null;
  setor_slug: string | null;
};

export type Sessao = { pessoa: Pessoa; demo: boolean; frase_seguranca?: string };

export type Turnos = { numero: number; simples: number; forte: number };

/** Custo em dólar e, com a cotação informada no switch, em real (AD-030). */
export type Custo = {
  cost_usd: string;
  cost_label: string;
  cost_brl?: string;
  cost_brl_label?: string;
};

export type Cotacao = { usd_brl: string; label: string } | null;

export type PessoaUso = Custo & {
  name: string;
  email: string;
  tokens: number;
  turns: Turnos;
  monthly_limit_tokens: number | null;
  effective_limit_tokens: number | null;
  spent_strong_tokens: number;
  percent: number | null;
  state: string | null;
  percent_label: string;
  warning: string | null;
};

export type SetorUso = Custo & {
  name: string;
  slug: string;
  tokens: number;
  turns: Turnos;
  people: PessoaUso[];
  notice: string | null;
  cap_notice: string | null;
};

export type ModeloUso = Custo & { model_id: string; tokens: number; turns: Turnos };

export type UsoEquipe = {
  month: string;
  safety: string;
  machine_notice: string | null;
  company?: Custo & { tokens: number; turns: Turnos };
  sectors: SetorUso[];
  models: ModeloUso[];
  cotacao: Cotacao;
};

export type UsoProprio = {
  month: string;
  safety: string;
  person: Custo & {
    name: string;
    email: string;
    tokens: number;
    turns: Turnos;
    spent_strong_tokens: number;
    monthly_limit_tokens: number | null;
    effective_limit_tokens: number | null;
    percent: number | null;
    state: string | null;
    notice: string | null;
    warning: string | null;
  };
  cotacao: Cotacao;
};

export type Uso = UsoEquipe | UsoProprio;

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

let onExpired: () => void = () => {};

/** A casca registra aqui o que fazer quando uma chamada recebe 401 (critério 9). */
export function whenExpired(handler: () => void) {
  onExpired = handler;
}

async function call<T>(method: string, path: string, body?: unknown, quiet401 = false): Promise<T> {
  let response: Response;
  try {
    response = await fetch(path, {
      method,
      credentials: "same-origin",
      headers: body === undefined ? undefined : { "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    throw new ApiError(0, "Não foi possível falar com o servidor. Confira a conexão e tente de novo.");
  }
  if (response.status === 204) return undefined as T;
  let data: unknown = null;
  try {
    data = await response.json();
  } catch {
    data = null;
  }
  if (!response.ok) {
    const detail = data && typeof data === "object" && "detail" in data && typeof data.detail === "string" ? data.detail : "Não foi possível concluir agora.";
    if (response.status === 401 && !quiet401) onExpired();
    throw new ApiError(response.status, detail);
  }
  return data as T;
}

export const api = {
  entrar: (email: string, senha: string) => call<Sessao>("POST", "/api/entrar", { email, senha }, true),
  sair: () => call<void>("POST", "/api/sair", undefined, true),
  sessao: () => call<Sessao>("GET", "/api/sessao", undefined, true),
  elenco: () => call<{ elenco: Pessoa[] }>("GET", "/api/elenco"),
  trocar: (email: string) => call<Sessao>("POST", "/api/trocar", { email }),
  uso: () => call<Uso>("GET", "/api/uso"),
};

export function isProprio(uso: Uso): uso is UsoProprio {
  return "person" in uso;
}

export const PERFIL_LABEL: Record<Perfil, string> = {
  admin: "Administrador",
  gestor: "Gestor",
  colaborador: "Colaborador",
};
