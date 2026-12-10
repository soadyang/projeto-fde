import { Column, Line, type ColumnConfig, type LineConfig } from "@ant-design/charts";

// Fica num módulo à parte para o `@ant-design/charts` sair do pacote inicial (porta 1): o Grafico o carrega sob demanda.
export default function GraficoG2({ tipo, config }: { tipo: "coluna" | "linha"; config: ColumnConfig | LineConfig }) {
  return tipo === "coluna" ? <Column {...(config as ColumnConfig)} /> : <Line {...(config as LineConfig)} />;
}
