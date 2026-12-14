// A regra do catálogo "Skills e MCP" (door 1, AD-091): buscar, filtrar, contar, separar em seções, salvar,
// ativar e liberar ferramenta. Função pura, sem nenhum import: o `python -m pytest` a executa pelo `node --test`
// (`tests/web/catalogo.test.mjs`). Nada aqui grava, chama a rede ou lê o navegador.

export type Perfil = "admin" | "gestor" | "colaborador";
export type Tipo = "skill" | "servidor";
export type Autenticacao = "Sem autenticação" | "Token" | "Cabeçalho próprio";

export type Ferramenta = { nome: string; descricao: string; liberada: boolean; grava: boolean };

export type Item = {
  id: string;
  tipo: Tipo;
  nome: string;
  descricao: string;
  setor: string;
  /** Pessoas que usariam o item no mês de exemplo. */
  pessoas: number;
  ativo: boolean;
  // skill
  quando?: string;
  parametros?: string[];
  entrega?: string;
  // servidor
  prefixo?: string;
  endereco?: string;
  tempoLimite?: number;
  autenticacao?: Autenticacao;
  nomeDoSegredo?: string;
  ferramentas?: Ferramenta[];
};

export type FiltroTipo = "todos" | "servidor" | "skill";
export type FiltroSituacao = "todas" | "ativos" | "inativos";
export type Consulta = { busca: string; tipo: FiltroTipo; situacao: FiltroSituacao; tudo: boolean };

export type Secao = { titulo: "Do seu setor" | "Da empresa" | "Mais usados"; itens: Item[] };
export type Vista = { modo: "secoes"; secoes: Secao[] } | { modo: "lista"; itens: Item[]; contagem: string };

export const TODOS_OS_SETORES = "Todos os setores";
export const CONSULTA_INICIAL: Consulta = { busca: "", tipo: "todos", situacao: "todas", tudo: false };

/** Minúsculas e sem acento, para a busca não diferenciar "Férias" de "ferias". */
export function normalizar(texto: string): string {
  return texto.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
}

export function contagem(n: number): string {
  return n === 1 ? "1 encontrado" : `${n.toLocaleString("pt-BR")} encontrados`;
}

function atende(item: Item, consulta: Consulta): boolean {
  const texto = normalizar(consulta.busca.trim());
  if (texto && !normalizar(`${item.nome} ${item.descricao}`).includes(texto)) return false;
  if (consulta.tipo !== "todos" && item.tipo !== consulta.tipo) return false;
  if (consulta.situacao === "ativos" && !item.ativo) return false;
  if (consulta.situacao === "inativos" && item.ativo) return false;
  return true;
}

/** Sem busca, sem filtro e sem "Mostrar tudo", o catálogo se mostra em seções (critério 7). */
export function emSecoes(consulta: Consulta): boolean {
  return !consulta.busca.trim() && consulta.tipo === "todos" && consulta.situacao === "todas" && !consulta.tudo;
}

/**
 * O que a pessoa vê. Em seções: "Do seu setor" (os itens do setor dela; o administrador não tem setor e não a vê),
 * "Da empresa" (os outros, até seis, na ordem do catálogo) e "Mais usados" (os quatro com mais pessoas, empate pela
 * ordem do catálogo). Seção sem item não aparece. Com busca, filtro ou "Mostrar tudo": uma lista só, com a contagem.
 */
export function ver(itens: Item[], consulta: Consulta, perfil: Perfil, setor: string | null): Vista {
  if (!emSecoes(consulta)) {
    const achados = itens.filter((item) => atende(item, consulta));
    return { modo: "lista", itens: achados, contagem: contagem(achados.length) };
  }
  const doSetor = perfil !== "admin" && setor ? itens.filter((item) => item.setor === setor) : [];
  const daEmpresa = itens.filter((item) => !doSetor.includes(item)).slice(0, 6);
  const maisUsados = itens
    .map((item, ordem) => ({ item, ordem }))
    .sort((a, b) => b.item.pessoas - a.item.pessoas || a.ordem - b.ordem)
    .slice(0, 4)
    .map(({ item }) => item);
  const secoes: Secao[] = [
    { titulo: "Do seu setor", itens: doSetor },
    { titulo: "Da empresa", itens: daEmpresa },
    { titulo: "Mais usados", itens: maisUsados },
  ];
  return { modo: "secoes", secoes: secoes.filter((secao) => secao.itens.length > 0) };
}

export function porId(itens: Item[], id: string | null): Item | undefined {
  return id === null ? undefined : itens.find((item) => item.id === id);
}

/** O prefixo que o nome de um servidor gera: a última palavra, sem acento, só letras e números, com "_". */
export function prefixoDe(nome: string): string {
  const palavras = normalizar(nome.trim()).split(/\s+/).map((p) => p.replace(/[^a-z0-9]/g, "")).filter(Boolean);
  return palavras.length ? `${palavras[palavras.length - 1]}_` : "";
}

/** As três ferramentas que "Testar e descobrir ferramentas" mostra, sempre as mesmas (critério 18). */
export function ferramentasDeExemplo(nome: string): Ferramenta[] {
  const prefixo = prefixoDe(nome) || "sistema_";
  return [
    { nome: `${prefixo}buscar`, descricao: "Busca um registro pelo número", liberada: true, grava: false },
    { nome: `${prefixo}listar`, descricao: "Lista os registros do mês", liberada: true, grava: false },
    { nome: `${prefixo}criar`, descricao: "Cria um registro", liberada: false, grava: true },
  ];
}

export type Rascunho =
  | { tipo: "skill"; nome: string; quando: string; parametros: string; entrega: "Texto" | "Arquivo" }
  | { tipo: "servidor"; nome: string; endereco: string; tempoLimite: number; autenticacao: Autenticacao; nomeDoSegredo: string; ferramentas: Ferramenta[] };

export const SEM_NOME = "Informe o nome.";

/**
 * "Salvar" (critérios 19 e 20): sem nome, nada muda e volta o pedido do nome; com nome, o item entra no começo da
 * lista, ativo, em "Todos os setores". A lista nova vale só na memória da página.
 */
export function salvar(itens: Item[], rascunho: Rascunho): { ok: true; itens: Item[]; item: Item } | { ok: false; erro: string } {
  const nome = rascunho.nome.trim();
  if (!nome) return { ok: false, erro: SEM_NOME };
  const base = { id: `novo-${itens.length + 1}`, nome, setor: TODOS_OS_SETORES, pessoas: 0, ativo: true };
  const item: Item =
    rascunho.tipo === "skill"
      ? {
          ...base,
          tipo: "skill",
          descricao: rascunho.quando.trim() || "Skill cadastrada nesta visita.",
          quando: rascunho.quando.trim(),
          parametros: rascunho.parametros.split("\n").map((p) => p.trim()).filter(Boolean),
          entrega: rascunho.entrega === "Arquivo" ? "Um arquivo" : "Texto",
        }
      : {
          ...base,
          tipo: "servidor",
          descricao: "Servidor cadastrado nesta visita.",
          prefixo: prefixoDe(nome),
          endereco: rascunho.endereco.trim(),
          tempoLimite: rascunho.tempoLimite,
          autenticacao: rascunho.autenticacao,
          nomeDoSegredo: rascunho.autenticacao === "Sem autenticação" ? undefined : rascunho.nomeDoSegredo,
          ferramentas: rascunho.ferramentas.map((f) => ({ ...f })),
        };
  return { ok: true, itens: [item, ...itens], item };
}

/** "Ativar" e "Desativar" (critério 21): devolve uma lista nova, com a situação trocada só no item pedido. */
export function alternarAtivo(itens: Item[], id: string): Item[] {
  return itens.map((item) => (item.id === id ? { ...item, ativo: !item.ativo } : item));
}

/** Liberar ou não uma ferramenta de um servidor (critério 21). */
export function liberarFerramenta(itens: Item[], id: string, ferramenta: string, liberada: boolean): Item[] {
  return itens.map((item) =>
    item.id === id && item.ferramentas ? { ...item, ferramentas: item.ferramentas.map((f) => (f.nome === ferramenta ? { ...f, liberada } : f)) } : item,
  );
}
