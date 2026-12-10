import type { Cotacao } from "@/api";

/**
 * O real em destaque, com a cotação informada; o dólar ao lado, como o valor medido (AD-058).
 * Sem cotação, só o dólar, como antes. Os dois rótulos vêm prontos da API (AD-033): nada é calculado aqui.
 */
export function moeda(usd: string, brl: string | null | undefined, cotacao: Cotacao): { principal: string; nota: string | null } {
  if (cotacao && brl) return { principal: brl, nota: `estimado, cotação de ${cotacao.label} · ${usd}` };
  return { principal: usd, nota: null };
}
