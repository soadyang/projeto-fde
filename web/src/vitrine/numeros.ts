// Os números das vitrines (critérios 24, 30, 42 e 49), sem nenhum import, como a regra do catálogo (AD-091):
// o `python -m pytest` os executa pelo `node --test` (`tests/web/numeros.test.mjs`).

export type FaixaLimite = "baixa" | "media" | "alta";

/** Percentual do limite, inteiro, arredondado. */
export function percentual(uso: number, limite: number): number {
  return limite > 0 ? Math.round((uso / limite) * 100) : 0;
}

/** A escala do limite da AD-057: abaixo de 50%, de 50% a 79%, e de 80% em diante. */
export function faixa(p: number): FaixaLimite {
  if (p >= 80) return "alta";
  if (p >= 50) return "media";
  return "baixa";
}

/** "Alerta: passou de 80%" (critério 42). */
export function emAlerta(p: number): boolean {
  return p >= 80;
}

/** Dinheiro só em dólar, no formato "US$ 0,00" (critério 49). */
export function usd(valor: number): string {
  return `US$ ${valor.toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
}

/** Número inteiro com o separador do pt-BR. */
export function inteiro(n: number): string {
  return n.toLocaleString("pt-BR", { maximumFractionDigits: 0 });
}

/** Número com uma casa decimal e vírgula: a nota de avaliação, o percentual respondido. */
export function decimal(n: number): string {
  return n.toLocaleString("pt-BR", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
}

/** Os três cartões de "API do switch" (critério 29), contados da lista de sistemas. */
export function contarChaves(sistemas: { chaveAtiva: boolean }[]): { sistemas: number; ativas: number; revogadas: number } {
  const ativas = sistemas.filter((s) => s.chaveAtiva).length;
  return { sistemas: sistemas.length, ativas, revogadas: sistemas.length - ativas };
}

export type LinhaDeCobranca = { setor: string; custo: number; orcamento: number; percentual: number; alerta: boolean };

/**
 * "Cobrança por setor" (critérios 40 e 42): o percentual de cada setor na escala do limite, o alerta de 80% e o
 * resumo do mês que a "Visão geral" mostra.
 */
export function cobranca(setores: { setor: string; custo: number; orcamento: number }[]): LinhaDeCobranca[] & {
  resumo: { custo: number; orcamento: number; emAlerta: number };
} {
  const linhas = setores.map((s) => {
    const p = percentual(s.custo, s.orcamento);
    return { ...s, percentual: p, alerta: emAlerta(p) };
  });
  const custo = Math.round(setores.reduce((soma, s) => soma + s.custo, 0) * 100) / 100;
  const orcamento = Math.round(setores.reduce((soma, s) => soma + s.orcamento, 0) * 100) / 100;
  return Object.assign(linhas, { resumo: { custo, orcamento, emAlerta: linhas.filter((l) => l.alerta).length } });
}

/** "Orçamento" (critério 41): da camada de fora para a de dentro, nenhuma passa da anterior. */
export function camadasEncaixadas(camadas: { valor: number }[]): boolean {
  return camadas.every((c, i) => i === 0 || c.valor <= camadas[i - 1].valor);
}
