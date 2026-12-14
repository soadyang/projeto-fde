import type { CorAvatar } from "@/theme/avatar";

export type Perfil = "admin" | "gestor" | "colaborador";

/** Porta 4 da R3a: o front desenha o rosto pela semente, com o fundo na cor. `imagem` é o endereço da imagem enviada (R3c, porta 7), ou `null`. */
export type AvatarPessoa = { semente: string; cor: CorAvatar; imagem: string | null };

export type Pessoa = {
  email: string;
  nome: string;
  perfil: Perfil;
  setor: string | null;
  setor_slug: string | null;
  /** A tela em que a pessoa abre, decidida no `switch` pelo perfil (porta 1 da tela inicial). */
  inicio: string;
  /** Texto livre do administrador, sem efeito em regra; `null` sem cargo (R3a, critério 12). */
  cargo: string | null;
  avatar: AvatarPessoa;
};

/** `entrou_como` (porta 7 da R3a): quem entrou com a senha, quando a pessoa vista é outra; `null` quando é a mesma. */
export type Sessao = { pessoa: Pessoa; entrou_como: { nome: string; email: string } | null; demo: boolean; frase_seguranca?: string };

export type Turnos = { numero: number; simples: number; forte: number };

/** Custo em dólar e, com a cotação informada no switch, em real (AD-030). */
export type Custo = {
  cost_usd: string;
  cost_label: string;
  cost_brl?: string;
  cost_brl_label?: string;
};

export type Cotacao = { usd_brl: string; label: string } | null;

/** Economia de uma linha da tabela de pessoas: só o total (P2), sem saldo (porta 2). */
export type EconomiaPessoa = {
  estimated_gross_label: string;
  estimated_gross_brl_label?: string;
};

/** Economia de um setor: as duas rotas e o total, nos nomes do total da página, sem saldo (porta 2). */
export type EconomiaSetor = EconomiaPessoa & {
  estimated_numero_label: string;
  estimated_numero_brl_label?: string;
  estimated_simples_label: string;
  estimated_simples_brl_label?: string;
};

export type PessoaUso = Custo & EconomiaPessoa & {
  name: string;
  email: string;
  cargo: string | null;
  avatar: AvatarPessoa;
  role: Perfil;
  tokens: number;
  turns: Turnos;
  monthly_limit_tokens: number | null;
  /** Soma dos bônus da pessoa no mês da resposta; 0 quando não há. */
  bonus_tokens: number;
  effective_limit_tokens: number | null;
  spent_strong_tokens: number;
  percent: number | null;
  /** A faixa de cor do limite, calculada no switch (porta 1 da versão da banca). */
  faixa: Faixa;
  state: string | null;
  percent_label: string;
  warning: string | null;
  /** A desativada só vem no mês em que tem turno no setor (critério 25 do cadastro). */
  desativada: boolean;
  /** Está na lista só pelo turno gravado neste setor no mês: sem limite e sem percentual aqui (R3c, porta 6). */
  mudou_de_setor: boolean;
};

export type SetorUso = Custo & EconomiaSetor & {
  name: string;
  slug: string;
  tokens: number;
  turns: Turnos;
  people: PessoaUso[];
  notice: string | null;
  cap_notice: string | null;
  monthly_cap_tokens: number | null;
  /** Soma dos bônus do setor no mês da resposta; 0 quando não há. */
  bonus_tokens: number;
  effective_cap_tokens: number | null;
  distributed_tokens: number;
  reserve_tokens: number | null;
};

/** O resumo do setor que `PUT` de teto e de limite devolvem. */
export type ResumoSetor = {
  monthly_cap_tokens: number | null;
  effective_cap_tokens: number | null;
  distributed_tokens: number;
  reserve_tokens: number | null;
};

export type ModeloUso = Custo & { model_id: string; tokens: number; turns: Turnos };

/** Economia estimada do alcance de quem pergunta, em rótulos prontos do switch. O gestor recebe máquina e saldo nulos (P4). */
export type Economia = EconomiaSetor & {
  estimated_empty: boolean;
  estimated_net_label: string | null;
  estimated_net_brl_label?: string;
  machine_label: string | null;
  machine_monthly_brl_label?: string;
};

/** Um mês que "Uso" e "Registros" oferecem, com o nome por extenso pronto (critério 66). */
export type MesOpcao = { valor: string; label: string };
type ComMeses = { meses: MesOpcao[]; mes_titulo: string };

export type UsoEquipe = Economia & ComMeses & {
  month: string;
  safety: string;
  machine_notice: string | null;
  company?: Custo & { tokens: number; turns: Turnos };
  sectors: SetorUso[];
  models: ModeloUso[];
  cotacao: Cotacao;
};

export type UsoProprio = ComMeses & {
  month: string;
  safety: string;
  person: Custo & {
    name: string;
    email: string;
    avatar: AvatarPessoa;
    tokens: number;
    turns: Turnos;
    spent_strong_tokens: number;
    monthly_limit_tokens: number | null;
    effective_limit_tokens: number | null;
    percent: number | null;
    faixa: Faixa;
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
    /** O campo que a API recusou, quando ela diz qual (o 422 do simulador). */
    public campo: string | null = null,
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
      // Um arquivo vai cru, com o tipo dele (a imagem do avatar, R3c porta 7); o resto vai em JSON.
      headers: body === undefined ? undefined : { "Content-Type": body instanceof Blob ? body.type || "application/octet-stream" : "application/json" },
      body: body === undefined ? undefined : body instanceof Blob ? body : JSON.stringify(body),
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
    const campo = data && typeof data === "object" && "campo" in data && typeof data.campo === "string" ? data.campo : null;
    throw new ApiError(response.status, detail, campo);
  }
  return data as T;
}

export const api = {
  entrar: (email: string, senha: string) => call<Sessao>("POST", "/api/entrar", { email, senha }, true),
  sair: () => call<void>("POST", "/api/sair", undefined, true),
  sessao: () => call<Sessao>("GET", "/api/sessao", undefined, true),
  elenco: () => call<{ elenco: Pessoa[] }>("GET", "/api/elenco"),
  trocar: (email: string) => call<Sessao>("POST", "/api/trocar", { email }),
  /** Sem a lista de eventos do mês, que "Uso" e "Limites" não desenham (porta 2 do plano `pontos-abertos-20261214`). */
  uso: (month?: string | null) => call<Uso>("GET", `/api/uso?${new URLSearchParams(month ? { month, events: "0" } : { events: "0" })}`),
  conversas: () => call<{ conversas: Conversa[]; aviso: string | null }>("GET", "/api/conversas"),
  criarConversa: () => call<{ id: number }>("POST", "/api/conversas"),
  // O texto vai no corpo, nunca no endereço (porta 1).
  pesquisar: (texto: string) => call<Pesquisa>("POST", "/api/pesquisa", { texto }),
  conversa: (id: number) => call<ConversaAberta>("GET", `/api/conversas/${id}`),
  anexar,
  perguntar,
  conta: () => call<Conta & { cotacao: Cotacao }>("GET", "/api/conta"),
  inicio: () => call<Inicio>("GET", "/api/inicio"),
  comoFunciona: () => call<ComoFunciona>("GET", "/api/como-funciona"),
  modelos: () => call<Modelos>("GET", "/api/modelos"),
  /** `pessoa`: trecho do nome ou do e-mail; o recorte é do `switch` (critério 59). */
  equipe: (pessoa?: string) => call<Equipe>("GET", pessoa ? `/api/equipe?${new URLSearchParams({ pessoa })}` : "/api/equipe"),
  conversaEquipe: (id: number) => call<ConversaEquipe>("GET", `/api/equipe/conversas/${id}`),
  definirLimite: (email: string, tokens: number | null) =>
    call<{ email: string; monthly_limit_tokens: number | null; effective_limit_tokens: number | null; sector: ResumoSetor }>("PUT", `/api/pessoas/${encodeURIComponent(email)}/limite`, { monthly_limit_tokens: tokens }),
  /** Sem `month`: o `switch` grava no mês corrente (P4). */
  darBonus: (email: string, tokens: number) =>
    call<{ email: string; tokens: number; month: string; effective_limit_tokens: number | null; sector: ResumoSetor }>("POST", `/api/pessoas/${encodeURIComponent(email)}/bonus`, { tokens }),
  subirTetoDoMes: (slug: string, tokens: number) =>
    call<ResumoSetor & { month: string; tokens: number }>("POST", `/api/setores/${encodeURIComponent(slug)}/bonus`, { tokens }),
  definirTeto: (slug: string, tokens: number) => call<ResumoSetor>("PUT", `/api/setores/${encodeURIComponent(slug)}/teto`, { monthly_cap_tokens: tokens }),
  indicadores: () => call<Indicadores>("GET", "/api/indicadores"),
  pessoas: () => call<Cadastro>("GET", "/api/pessoas"),
  /** O `switch` confere e normaliza; a recusa vem com `campo` (porta 3 do cadastro). */
  criarPessoa: (nova: NovaPessoa) => call<PessoaCadastro>("POST", "/api/pessoas", nova),
  /** `limite_devolvido`: os tokens do limite e do bônus do mês que voltaram para a reserva do setor. */
  /** Corpo parcial (porta 6 da R3a): só os campos enviados mudam; a recusa vem com `campo`. */
  /** A cor do avatar da pessoa que a sessão vê (critério 22). */
  mudarCor: (cor: CorAvatar) => call<{ pessoa: Pessoa }>("PUT", "/api/perfil/cor", { cor }),
  /** O `switch` confere o tipo pelos bytes; o nome do arquivo não vai (R3c, critérios 36 a 38). */
  enviarImagem: (arquivo: Blob) => call<{ pessoa: Pessoa }>("PUT", "/api/perfil/imagem", arquivo),
  removerImagem: () => call<{ pessoa: Pessoa }>("DELETE", "/api/perfil/imagem"),
  removerImagemDe: (email: string) => call<PessoaCadastro>("DELETE", `/api/pessoas/${encodeURIComponent(email)}/imagem`),
  /** `limite_devolvido` e `bonus_futuro_devolvido` vêm quando o setor ou o perfil mudou (R3c, porta 8; AD-083). */
  editarPessoa: (email: string, campos: EdicaoPessoa) => call<PessoaCadastro & { limite_devolvido?: number; bonus_futuro_devolvido?: number }>("PUT", `/api/pessoas/${encodeURIComponent(email)}`, campos),
  /** Não grava nada (R3c, porta 2). */
  previaMudanca: (email: string, pedido: { perfil?: Perfil; setor?: string }) => {
    const query = new URLSearchParams();
    if (pedido.perfil) query.set("perfil", pedido.perfil);
    if (pedido.setor) query.set("setor", pedido.setor);
    return call<PreviaMudanca>("GET", `/api/pessoas/${encodeURIComponent(email)}/mudanca?${query}`);
  },
  desativarPessoa: (email: string) => call<PessoaCadastro & { limite_devolvido: number }>("POST", `/api/pessoas/${encodeURIComponent(email)}/desativar`),
  /** Os três textos vão como foram digitados; sem eles, o cenário inicial. O `switch` lê, recusa e calcula. */
  simulador: (textos?: TextosSimulador) => {
    const qs = textos ? new URLSearchParams(textos).toString() : "";
    return call<Simulador>("GET", qs ? `/api/simulador?${qs}` : "/api/simulador");
  },
  /** `page` pede uma página de 20 linhas; a resposta traz `total` e `totais` do mês (porta 1 do plano `pontos-abertos-20261214`). */
  registros: (filtro: FiltroRegistros, page: number) => {
    const query = new URLSearchParams();
    if (filtro.event_type) query.set("event_type", filtro.event_type);
    if (filtro.route) query.set("route", filtro.route);
    if (filtro.pessoa) query.set("pessoa", filtro.pessoa);
    if (filtro.modelo) query.set("modelo", filtro.modelo);
    if (filtro.month) query.set("month", filtro.month);
    query.set("page", String(page));
    return call<Registros>("GET", `/api/registros?${query}`);
  },
};

/** Simulador de retorno (AD-046). Os campos `_brl` e `_brl_label` só vêm com `cotacao`. */
export type CampoSimulador = "pessoas" | "licenca_usd" | "perguntas_dia";
export type TextosSimulador = Record<CampoSimulador, string>;
export type SituacaoSimulador = "abaixo" | "acima" | "no ponto";

/** Um cenário do ponto de empate; sem custo por token no arquivo, os números vêm nulos e `aviso` diz por quê. */
export type CenarioEmpate = {
  id: "mix" | "forte" | "simples";
  rotulo: string;
  tokens_mes: number | null;
  tokens_mes_label: string | null;
  turnos_mes: number | null;
  turnos_mes_label: string | null;
  perguntas_dia: number | null;
  perguntas_dia_label: string | null;
  perguntas_dia_unidade: string | null;
  aviso: string | null;
};

export type Simulador = {
  entrada: { pessoas: number; licenca_usd: string; licenca_label: string; licenca_brl_label?: string; licenca_real?: string; perguntas_dia: number };
  premissas: {
    dias_mes: number;
    custo_turno_usd: string;
    custo_turno_label: string;
    custo_turno_brl_label?: string;
    turno_medio_tokens: number;
    origem: string;
  } | null;
  resultado: {
    turnos_pessoa_mes: number;
    uso_pessoa_usd: string;
    uso_pessoa_label: string;
    uso_pessoa_brl_label?: string;
    uso_total_usd: string;
    uso_total_label: string;
    uso_total_brl_label?: string;
    licencas_total_usd: string;
    licencas_total_label: string;
    licencas_total_brl_label?: string;
    diferenca_usd: string;
    diferenca_label: string;
    diferenca_brl_label?: string;
    percentual: number;
    percentual_label: string;
    cenario: string;
    situacao: SituacaoSimulador;
    frase: string;
    /** Só com a cotação: os mesmos textos com o real na frente e o dólar ao lado (AD-058). */
    cenario_real?: string;
    frase_real?: string;
  } | null;
  /** Nulo sem medição. Depende só da licença informada. */
  empate: { ponto: CenarioEmpate; faixa: [CenarioEmpate, CenarioEmpate] } | null;
  avisos: string[];
  nao_medido: string | null;
  cotacao: Cotacao;
};

/** Os filtros de "Registros"; `null` é "Todos". O `switch` filtra `events`, e `summary` vem de antes dos filtros. */
/** `pessoa`, `modelo` e `month` entram na S11 da versão da banca; o recorte é do `switch` (critérios 63, 64 e 66). */
export type FiltroRegistros = { event_type: TipoRegistro | null; route: Rota | null; pessoa: string | null; modelo: string | null; month: string | null };

export type Rota = "numero" | "simples" | "forte";

/** "Como funciona": o mesmo corpo para os três perfis, com as frases já escritas pelo `switch` (porta 1). */
/** A ajuda de cada tela, por chave de rota (porta 4 do plano `versao-banca`). */
export type AjudaTelas = Record<string, { titulo: string; texto: string }>;

export type ComoFunciona = {
  ajuda: AjudaTelas;
  passos: { id: "pergunta" | "rota" | "limite" | "modelo" | "registro" | "resposta"; titulo: string; texto: string; pontos: string[] }[];
  rotas: { id: Rota; nome: string; quando: string; motivos: string[]; responde: string; onde: "maquina" | "fora"; gasta_limite: boolean; limite: string }[];
  regra: { simples_max_caracteres: number; palavras_exemplo: string[]; aviso_percentual: number; bloqueio_percentual: number };
  frase_seguranca: string;
};

/** A tela de modelos, só do administrador (porta 1 do plano `tela-de-modelos`). Os campos `_brl` e `_brl_label` só vêm com `cotacao`. */
export type PrecoModelo = {
  entrada_usd: string;
  entrada_label: string;
  saida_usd: string;
  saida_label: string;
  entrada_brl?: string;
  entrada_brl_label?: string;
  saida_brl?: string;
  saida_brl_label?: string;
};
export type Modelos = {
  modelos: {
    id: string;
    papel: string;
    modelo: string;
    rota: Rota;
    rota_nome: string;
    onde: "maquina" | "fora";
    responde: string;
    gasta_limite: boolean;
    limite: string;
    preco: PrecoModelo | null;
    sem_custo: string | null;
    vigencia: string | null;
  }[];
  unidade: string;
  nota: string;
  aviso_maquina: string;
  cotacao: Cotacao;
  /** Porta 8 da R3a: os controles que a tela mostra desligados, com a marca "Em breve". */
  controles: { rotulo: string; marca: string }[];
};

export type TipoRegistro = "turn" | "blocked_by_limit" | "access_denied" | "attachment_rejected" | "person_swap";

/** Um evento do registro, sem texto. Quem não é turno vem com tokens e custo zerados, e rota, motivo ou modelo vazios. */
export type Registro = Custo & {
  /** A troca de pessoa vem com o id `troca-<n>`, de outra tabela (porta 3 da R3a). */
  id: number | string;
  created_at: string;
  when: string;
  name: string;
  email: string;
  avatar: AvatarPessoa;
  sector: string;
  event_type: TipoRegistro;
  event_label: string;
  route: Rota | null;
  route_label: string;
  route_reason: string;
  /** A explicação do motivo, só em turno (porta 4 da versão da banca). */
  motivo_dica: string | null;
  model_id: string;
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
  tokens_label: string;
  /** Só na troca de pessoa: quem passou a ser visto. Na troca, setor, rota, motivo, modelo, tokens e custo vêm nulos. */
  visto?: { nome: string; email: string; avatar: AvatarPessoa };
};

/** A contagem do alcance no mês, antes dos filtros, com os quatro tipos sempre (porta 1 do registro); `person_swap` só para o administrador. */
export type ResumoRegistros = { total: number } & Record<Exclude<TipoRegistro, "person_swap">, number> & { person_swap?: number };

/** `empty`: o alcance não tem evento no mês; a tela mostra o vazio por ele, sem contar. */
export type Registros = ComMeses & {
  viewer: { email: string; name: string; role: Perfil; sector_slug: string | null };
  month: string;
  event_type: TipoRegistro | null;
  route: Rota | null;
  pessoa: string | null;
  modelo: string | null;
  /** Só as linhas da página pedida; o tamanho da lista filtrada inteira vem em `total`. */
  events: Registro[];
  summary: ResumoRegistros;
  empty: boolean;
  cotacao: Cotacao;
  page: number;
  page_size: number;
  total: number;
  /** Os turnos que `summary.turn` conta, no formato de `company` de "Uso"; a tela não desenha. */
  totais: { tokens: number; cost_usd: string; cost_label: string; turns: Record<Rota, number> };
};

/** Um cartão do painel (critérios 65 a 74). `medido` nulo: "Ainda não medido.", sem número. */
export type Indicador = {
  id: "custo_conjunto" | "custo_turno" | "custo_pessoa" | "pessoas_ativas" | "rotas_certas" | "protecao";
  titulo: string;
  baseline: string | null;
  meta: string | null;
  medido: string | null;
  medido_brl_label?: string;
  atingida: boolean | null;
  estado: string | null;
  detalhe: string | null;
  barra: { percent: number; rotulo: string } | null;
  pessoas?: (Custo & { nome: string; email: string; avatar: AvatarPessoa; destaque: boolean })[];
  casos?: { id: string; bate: boolean; falha_conhecida: boolean; esperada: string; obtida: string }[];
  periodo?: string;
  fora?: number;
  na_maquina?: number;
};

export type Indicadores = {
  month: string;
  nota_metas: string;
  nao_medido: string;
  indicadores: Indicador[];
  protecao: Indicador;
  cotacao: Cotacao;
};

/** `somente_leitura` e `aviso` (R3c, porta 5): a conversa nasceu noutro setor ou noutro perfil da dona, e só se lê. */
export type Conversa = { id: number; titulo: string; atualizada_em: string; tokens_total?: number; tokens_total_label?: string; previa?: string; somente_leitura?: boolean; aviso?: string | null };

/** De onde saiu o trecho de um resultado da pesquisa (porta 1 do plano `pesquisa`). */
export type OndePesquisa = "pergunta" | "anexo" | "resposta" | "titulo";
/** O trecho já vem partido pelo `switch`: a tela desenha `antes`, `achado` e `depois` como vieram. */
export type TrechoPesquisa = { turno_id: number | null; onde: OndePesquisa; antes: string; achado: string; depois: string };
export type ResultadoPesquisa = Conversa & { turnos_com_texto: number; trecho: TrechoPesquisa };
export type Pesquisa = { texto: string; resultados: ResultadoPesquisa[]; total: number; mais: boolean; vazio: boolean };

export type Turno = Custo & {
  id: number;
  criado_em: string;
  pergunta: string;
  anexo: string | null;
  resposta: string;
  rota: Rota;
  motivo: string;
  motivo_dica: string | null;
  modelo: string;
  tokens_entrada: number;
  tokens_saida: number;
  tokens_total: number;
  tokens_label: string;
};

export type ConversaAberta = Conversa & { turnos: Turno[]; cotacao: Cotacao; esta_conversa?: string };

/** Um colaborador do setor do gestor e as conversas dele com turno (porta 1 da leitura). */
/** A desativada só vem se tem conversa (P4 do cadastro). */
/** `situacao` (R3c, critério 17): "mudou de setor", "agora é gestor", "agora é administrador" ou "desativada"; nulo para quem é colaborador do setor. */
export type PessoaEquipe = { email: string; nome: string; cargo: string | null; avatar: AvatarPessoa; desativada: boolean; situacao: string | null; conversas: Conversa[]; conversas_label: string };

/** `vazio`: ninguém da equipe tem conversa; a tela mostra o vazio por ele, sem contar. */
export type Equipe = { pessoas: PessoaEquipe[]; vazio: boolean };

/** A conversa de um colaborador, só leitura, com quem a escreveu. */
export type ConversaEquipe = ConversaAberta & { pessoa: { email: string; nome: string } };

export type EstadoConta = "normal" | "aviso" | "bloqueio" | "sem_limite";

/** Faixa de cor do limite (AD-057): abaixo de 50%, de 50% a 79%, de 80% a 99%, 100% ou mais; nula sem limite. */
export type Faixa = "baixa" | "media" | "alta" | "bloqueio" | null;

/** A conta do mês no chat (critérios 48 a 53): rota forte contra o limite e o total em todas as rotas. */
export type Conta = {
  limite: number | null;
  gasto: number;
  percentual: number | null;
  faixa: Faixa;
  estado: EstadoConta;
  aviso: string | null;
  mensagem: string | null;
  texto: string;
  /** O que o limite conta e o que continua respondendo, junto do rótulo da barra (critério 43). */
  nota: string;
  mes: Custo & { tokens: number; prompt_tokens: number; completion_tokens: number };
};

/** "Início" do colaborador e do gestor (porta 2): a conta da AD-035 e os turnos por rota do mês. O setor entra na S2. */
export type Inicio = {
  perfil: "colaborador" | "gestor";
  mes: string;
  conta: Conta;
  turnos: Turnos & { total: number };
  vazio: boolean;
  /** Só o gestor recebe o setor (critério 17); cada pessoa vem num grupo só (critério 18). */
  setor: SetorInicio | null;
  cotacao: Cotacao;
};

export type PessoaInicio = {
  nome: string;
  email: string;
  voce: boolean;
  gasto: number;
  limite: number | null;
  percentual: number | null;
  faixa: Faixa;
  texto: string;
};

export type SetorInicio = {
  nome: string;
  /** "de Operações", "do Jurídico": a preposição com o nome, pela regra do `switch`. */
  nome_do: string;
  slug: string;
  teto: number | null;
  distribuido: number;
  reserva: number | null;
  aviso_teto: string | null;
  acima_80: PessoaInicio[];
  bloqueados: PessoaInicio[];
  sem_limite: PessoaInicio[];
  em_dia: number;
};

export type LinhaRota = { tipo: "rota"; rota: Rota; motivo: string; modelo: string };

export type Respondido = { turno: Turno; conversa: Conversa; conta: Conta; cotacao: Cotacao; esta_conversa: string };

/** O modelo falhou depois da linha da rota (critério 41): nada foi gravado. */
export class ModelError extends Error {}

async function failure(response: Response): Promise<ApiError> {
  let detail = "Não foi possível concluir agora.";
  try {
    const data = await response.json();
    if (data && typeof data.detail === "string") detail = data.detail;
  } catch {
    // corpo sem JSON: fica a frase padrão
  }
  if (response.status === 401) onExpired();
  return new ApiError(response.status, detail);
}

async function send(path: string, init: RequestInit): Promise<Response> {
  try {
    return await fetch(path, { credentials: "same-origin", ...init });
  } catch {
    throw new ApiError(0, "Não foi possível falar com o servidor. Confira a conexão e tente de novo.");
  }
}

async function anexar(id: number, file: File): Promise<{ anexo_id: number; nome: string }> {
  const response = await send(`/api/conversas/${id}/anexo`, {
    method: "PUT",
    headers: { "Content-Type": file.type || "application/octet-stream", "X-Filename": encodeURIComponent(file.name) },
    body: file,
  });
  if (!response.ok) throw await failure(response);
  return response.json();
}

/** Resposta em duas linhas (door 7): `onRota` recebe a primeira antes de o modelo responder. */
async function perguntar(id: number, mensagem: string, anexoId: number | null, onRota: (linha: LinhaRota) => void): Promise<Respondido> {
  const response = await send(`/api/conversas/${id}/turnos`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(anexoId === null ? { mensagem } : { mensagem, anexo_id: anexoId }),
  });
  if (!response.ok || !response.body) throw await failure(response);
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";
  for (;;) {
    let chunk: ReadableStreamReadResult<string>;
    try {
      chunk = await reader.read();
    } catch {
      throw new ModelError("Não foi possível obter resposta do modelo agora. Tente novamente.");
    }
    if (chunk.value) buffer += chunk.value;
    let cut: number;
    while ((cut = buffer.indexOf("\n")) >= 0) {
      const line = buffer.slice(0, cut).trim();
      buffer = buffer.slice(cut + 1);
      if (!line) continue;
      const data = JSON.parse(line);
      if (data.tipo === "rota") onRota(data as LinhaRota);
      else if (data.tipo === "erro") throw new ModelError(data.detalhe);
      else if (data.tipo === "resposta") return data as Respondido;
    }
    if (chunk.done) break;
  }
  throw new ModelError("Não foi possível obter resposta do modelo agora. Tente novamente.");
}

/** Uma pessoa no cadastro do administrador (porta 3 do cadastro de pessoas). */
export type PessoaCadastro = {
  email: string;
  nome: string;
  perfil: Perfil;
  setor: string | null;
  setor_slug: string | null;
  /** A preposição com o nome do setor, pela regra do `switch` ("de Operações", "do Jurídico"); nula sem setor. */
  setor_do: string | null;
  setor_no: string | null;
  limite: number | null;
  desativada: boolean;
  desativada_em: string | null;
  voce: boolean;
  cargo: string | null;
  avatar: AvatarPessoa;
  /** Ativa, nunca entrou com senha, sem evento no registro e sem sessão aberta por senha (critério 14). */
  primeiro_acesso_pendente: boolean;
};

export type Cadastro = {
  pessoas: PessoaCadastro[];
  setores: { slug: string; nome: string }[];
  resumo: { podem_entrar: number; desativadas: number; sem_limite: number };
  /** O setor sem gestor ativo (R3c, critério 25). */
  setores_sem_gestor: { slug: string; nome: string }[];
};

export type NovaPessoa = { nome: string; email: string; perfil: Perfil | null; setor: string | null; cargo?: string | null };
/** `perfil` e `setor` entram com a R3c (porta 8): a mudança vai na mesma transação do nome e do cargo. */
export type EdicaoPessoa = { nome?: string; cargo?: string | null; perfil?: Perfil; setor?: string };

/** A prévia da mudança de setor ou de perfil (R3c, porta 2): as frases vêm do `switch`. */
export type PreviaMudanca = { permitida: boolean; recusa: { detail: string; campo: string } | null; consequencias: string[] };

export function isProprio(uso: Uso): uso is UsoProprio {
  return "person" in uso;
}

export const PERFIL_LABEL: Record<Perfil, string> = {
  admin: "Administrador",
  gestor: "Gestor",
  colaborador: "Colaborador",
};

// ---------------------------------------------------------------- séries no tempo (R3b)

export type Periodo = "dia" | "semana" | "mes" | "ano";
export type PeriodoOpcao = { valor: Periodo; label: string };

/** Um ponto da série de "Uso" (porta 5): um por período da janela e por rota, com os rótulos prontos do `switch`. */
export type PontoUso = {
  chave: string;
  rotulo: string;
  rota: Rota;
  rota_nome: string;
  tokens: number;
  tokens_label: string;
  turnos: number;
  custo: number;
  custo_label: string;
};

export type SerieUso = {
  periodo: Periodo;
  periodos: PeriodoOpcao[];
  janela: string;
  vazio: boolean;
  medida_custo: "brl" | "usd";
  pontos: PontoUso[];
  resumo_tokens: string;
  resumo_custo: string;
};

function serieQuery(periodo: Periodo, month?: string | null) {
  const query = new URLSearchParams({ periodo });
  if (month && periodo === "dia") query.set("month", month);
  return query.toString();
}

/** A série de "Indicadores" (porta 6). As metas só vêm em `mes` e no produto medido. */
export type PontoCusto = { chave: string; rotulo: string; serie: string; valor: number | null; valor_label: string };
export type PontoAtivas = { chave: string; rotulo: string; ativas: number; total: number };

export type SerieIndicadores = {
  periodo: Periodo;
  periodos: PeriodoOpcao[];
  janela: string;
  vazio: boolean;
  medida_custo: "brl" | "usd";
  custo: PontoCusto[];
  ativas: PontoAtivas[];
  meta_custo: { valor: number; label: string } | null;
  meta_ativas: number | null;
  resumo_custo: string;
  resumo_ativas: string;
};

/** Os eventos por dia do registro (porta 7), do mesmo recorte da tabela. */
export type PorDia = { dia: string; rotulo: string; tipo: TipoRegistro; tipo_nome: string; total: number };
export type RegistrosComDia = Registros & { por_dia?: PorDia[] };

/** O ranking por rota e motivo (porta 8). O colaborador recebe só a linha dele, com `posicao` nula. */
export type LinhaRanking = {
  posicao: number | null;
  pessoa: { nome: string; email: string; avatar: AvatarPessoa };
  setor: string | null;
  total: number;
  rotas: Record<Rota, number>;
  motivos: { motivo: string; rota: Rota; rota_nome: string; total: number }[];
};
export type Ranking = ComMeses & { vazio: boolean; linhas: LinhaRanking[] };

export const ranking = (month?: string | null) => call<Ranking>("GET", `/api/uso/ranking${month ? `?month=${encodeURIComponent(month)}` : ""}`);

export const series = {
  uso: (periodo: Periodo, month?: string | null) => call<SerieUso>("GET", `/api/uso/serie?${serieQuery(periodo, month)}`),
  indicadores: (periodo: Periodo, month?: string | null) =>
    call<SerieIndicadores>("GET", `/api/indicadores/serie?${serieQuery(periodo, month)}`),
};

// ---------------------------------------------------------------- produto com dados de exemplo (R3b)

/** `GET /api/ambiente` (porta 4): `marca` é "dados de exemplo" no exemplo e nula no medido. */
export type Ambiente = { exemplo: boolean; marca: string | null };

export const ambiente = () => call<Ambiente>("GET", "/api/ambiente", undefined, true);

/** O painel visto também no exemplo (critério 32): sem a nota das metas, com a nota da medição. */
export type PainelComExemplo = Omit<Indicadores, "nota_metas"> & { nota_metas: string | null; nota_medicao?: string | null };
