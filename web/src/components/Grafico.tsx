import type { ColumnConfig, LineConfig } from "@ant-design/charts";
import { Grid, Skeleton } from "antd";
import { useInView, useReducedMotion } from "motion/react";
import { lazy, Suspense, useRef, type KeyboardEvent } from "react";
import { useChartTheme } from "@/theme/chart-theme";

const GraficoG2 = lazy(() => import("./GraficoG2"));

type Ponto = Record<string, unknown>;
type G2 = { emit: (event: string, payload?: unknown) => void };
// O `onReady` do @ant-design/plots entrega o invólucro; o gráfico G2, que abre a dica, é o `chart` dele.
type Chart = { chart?: G2 };

/** A dica de cada barra ou ponto: o título e o item vêm prontos dos rótulos do `switch` (critério 11). */
export type Dica = { titulo: (d: Ponto) => string; item: (d: Ponto) => { name: string; value: string; color?: string } };

type Props = {
  tipo: "coluna" | "linha";
  data: Ponto[];
  xField: string;
  yField: string;
  colorField: string;
  /** As séries, na ordem da legenda, com a cor de cada uma. */
  series: { valor: string; cor: string }[];
  altura: number;
  /** A frase para leitor de tela, com o total da janela (critério 9). */
  resumo: string;
  dica: Dica;
  stack?: boolean;
  annotations?: LineConfig["annotations"];
  /** Os pontos cujo período o teclado percorre, em ordem; por padrão, todos os de `data`. */
  focaveis?: Ponto[];
  /** O eixo y precisa de um rótulo de unidade quando a série não diz (custo, pessoas). */
  yNome?: string;
  /** Contagem (eventos, pessoas): o eixo y só marca números inteiros. */
  yInteiro?: boolean;
};

/**
 * Um gráfico do `@ant-design/charts`, montado só perto da janela (padrão do LazyMount) e carregado sob demanda.
 * Pelo teclado: Tab foca o gráfico e abre a dica do primeiro ponto; as setas andam entre os pontos; Esc fecha.
 */
export function Grafico({ tipo, data, xField, yField, colorField, series, altura, resumo, dica, stack, annotations, focaveis, yNome, yInteiro }: Props) {
  const c = useChartTheme();
  const reduzido = useReducedMotion();
  const estreita = !Grid.useBreakpoint().sm;
  const ref = useRef<HTMLDivElement>(null);
  const perto = useInView(ref, { once: true, margin: "200px" });
  const chart = useRef<Chart | null>(null);
  const foco = useRef(-1);
  // A dica é por período (todas as séries do x juntas): o teclado anda pelos valores de x, sem repetir.
  const lista = [...new Set((focaveis ?? data).map((d) => d[xField]))];

  const mostrar = (i: number) => {
    if (!chart.current || lista.length === 0) return;
    foco.current = (i + lista.length) % lista.length;
    // A dica de coluna acha a barra pelos campos do dado; a de linha (por série) lê a chave literal `x`.
    const alvo = tipo === "linha" ? { x: lista[foco.current] } : { [xField]: lista[foco.current] };
    chart.current.chart?.emit("tooltip:show", { data: { data: alvo } });
  };
  const esconder = () => {
    foco.current = -1;
    chart.current?.chart?.emit("tooltip:hide");
  };
  const onKeyDown = (e: KeyboardEvent<HTMLDivElement>) => {
    if (e.key === "ArrowRight" || e.key === "ArrowDown") {
      e.preventDefault();
      mostrar(foco.current + 1);
    } else if (e.key === "ArrowLeft" || e.key === "ArrowUp") {
      e.preventDefault();
      mostrar(foco.current - 1);
    } else if (e.key === "Escape") {
      esconder();
    }
  };

  const comum = {
    data,
    xField,
    yField,
    colorField,
    height: altura,
    autoFit: true,
    theme: c.g2Theme as never,
    animate: reduzido ? false : undefined,
    scale: { color: { domain: series.map((s) => s.valor), range: series.map((s) => s.cor) } },
    // Em tela estreita, com mais de três séries, a legenda vira grade de duas colunas em vez de paginar.
    legend: { color: { position: "top" as const, ...(estreita && series.length > 3 ? { cols: 2, gridRow: 2, size: 44 } : {}) } },
    axis: yNome ? { y: { title: yNome, ...(yInteiro ? { tickFilter: (v: number) => Number.isInteger(v) } : {}) } } : undefined,
    tooltip: { title: dica.titulo, items: [dica.item] },
    annotations,
    onReady: (instance: unknown) => {
      chart.current = instance as Chart;
    },
  };
  const config = tipo === "coluna" ? ({ ...comum, stack } as ColumnConfig) : ({ ...comum, point: { shapeField: "circle", sizeField: 3 } } as LineConfig);

  return (
    <div
      ref={ref}
      tabIndex={0}
      role="img"
      aria-label={resumo}
      className="dica-foco"
      onFocus={() => mostrar(0)}
      onBlur={esconder}
      onKeyDown={onKeyDown}
      style={{ minHeight: altura, borderRadius: c.token.borderRadius, outlineOffset: 4 }}
    >
      {perto && (
        <Suspense fallback={<Skeleton.Node active style={{ width: "100%", height: altura }} />}>
          <GraficoG2 tipo={tipo} config={config} />
        </Suspense>
      )}
    </div>
  );
}

/** O carregando de um bloco de gráfico: um retângulo na altura do gráfico (critério 10). */
export function GraficoSkeleton({ altura }: { altura: number }) {
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
      <Skeleton.Input active size="small" style={{ width: 220 }} />
      <Skeleton.Node active style={{ width: "100%", height: altura }} />
    </div>
  );
}
