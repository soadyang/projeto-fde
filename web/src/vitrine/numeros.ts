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
