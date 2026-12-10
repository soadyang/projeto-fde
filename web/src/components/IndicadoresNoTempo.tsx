import { LineChartOutlined } from "@ant-design/icons";
import { Card, Col, Empty, Flex, Row, Segmented, Typography } from "antd";
import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError, series, type Periodo, type PeriodoOpcao, type SerieIndicadores } from "@/api";
import { Grafico, GraficoSkeleton } from "@/components/Grafico";
import { Reveal } from "@/components/motion";
import { BlockBoundary, BlockError } from "@/pages/Uso";
import { useChartTheme } from "@/theme/chart-theme";

type Load = { kind: "loading" } | { kind: "error"; message: string } | { kind: "ready"; data: SerieIndicadores };

const ALTURA = 260;
const SEM_USO_PERIODO = "Nenhum uso neste período.";
const MEDIA = "média de quem usou";
const MAIS_CARA = "a mais cara";
const ATIVAS = "pessoas ativas";
// Os períodos de sempre (porta 9): o seletor fica na tela mesmo quando a primeira série falha.
const PERIODOS_PADRAO: PeriodoOpcao[] = [
  { valor: "dia", label: "Dia" },
  { valor: "semana", label: "Semana" },
  { valor: "mes", label: "Mês" },
  { valor: "ano", label: "Ano" },
];

/** A linha tracejada da meta, com o rótulo "meta" (critério 30). */
function meta(valor: number, cor: string) {
  return [
    {
      type: "lineY",
      data: [valor],
      style: { stroke: cor, lineDash: [4, 4], lineWidth: 1.5 },
      labels: [{ text: "meta", position: "right", textAlign: "end", dy: -6, style: { fill: cor, fontSize: 12 } }],
    },
  ];
}

/**
 * "No tempo", na aba Painel de "Indicadores" (S3, critérios 30 e 31): o custo por pessoa em duas linhas
 * e as pessoas ativas em colunas, com o mesmo seletor de período de "Uso". O bloco pede a própria série.
 */
export function IndicadoresNoTempo({ index }: { index: number }) {
  const c = useChartTheme();
  const [periodo, setPeriodo] = useState<Periodo>("mes");
  const [periodos, setPeriodos] = useState<PeriodoOpcao[]>(PERIODOS_PADRAO);
  const [load, setLoad] = useState<Load>({ kind: "loading" });
  const pedido = useRef(0);
  const buscar = useCallback(() => {
    const meu = ++pedido.current;
    setLoad({ kind: "loading" });
    series
      .indicadores(periodo)
      .then((data) => {
        if (meu !== pedido.current) return;
        setLoad({ kind: "ready", data });
        setPeriodos(data.periodos);
      })
      .catch((failure: unknown) => meu === pedido.current && setLoad({ kind: "error", message: failure instanceof ApiError ? failure.message : "" }));
  }, [periodo]);
  useEffect(buscar, [buscar]);

  const corMeta = c.token.colorTextSecondary;

  return (
    <Reveal index={index}>
      <Card
        title={
          <Flex align="center" gap={8}>
            <LineChartOutlined />
            <span>No tempo</span>
          </Flex>
        }
        styles={{ body: { padding: 20 } }}
      >
        <Flex vertical gap={16}>
          <Flex justify="space-between" align="center" wrap gap={12}>
            <Typography.Text type="secondary">{load.kind === "ready" ? load.data.janela : " "}</Typography.Text>
            {periodos.length > 0 && (
              <Segmented<Periodo> aria-label="Período" value={periodo} onChange={setPeriodo} options={periodos.map((p) => ({ value: p.valor, label: p.label }))} />
            )}
          </Flex>
          {load.kind === "loading" && (
            <Row gutter={[24, 24]}>
              <Col xs={24} lg={14}>
                <GraficoSkeleton altura={ALTURA} />
              </Col>
              <Col xs={24} lg={10}>
                <GraficoSkeleton altura={ALTURA} />
              </Col>
            </Row>
          )}
          {load.kind === "error" && <BlockError message={load.message} onRetry={buscar} />}
          {load.kind === "ready" && (
            <BlockBoundary onRetry={buscar}>
              {load.data.vazio ? (
                <Empty image={<LineChartOutlined style={{ fontSize: 32 }} />} styles={{ image: { height: "auto" } }} description={SEM_USO_PERIODO} />
              ) : (
                <Row gutter={[24, 24]}>
                  <Col xs={24} lg={14}>
                    <Flex vertical gap={8}>
                      <Typography.Text strong>Custo por pessoa</Typography.Text>
                      <Grafico
                        tipo="linha"
                        data={load.data.custo}
                        xField="rotulo"
                        yField="valor"
                        colorField="serie"
                        series={[
                          { valor: MAIS_CARA, cor: c.rotas.numero },
                          { valor: MEDIA, cor: c.rotas.simples },
                        ]}
                        altura={ALTURA}
                        resumo={load.data.resumo_custo}
                        yNome={load.data.medida_custo === "brl" ? "R$" : "US$"}
                        focaveis={load.data.custo.filter((p) => p.valor !== null)}
                        annotations={load.data.meta_custo ? (meta(load.data.meta_custo.valor, corMeta) as never) : undefined}
                        dica={{
                          titulo: (d) => String(d.rotulo),
                          item: (d) => ({ name: String(d.serie), value: String(d.valor_label), color: d.serie === MAIS_CARA ? c.rotas.numero : c.rotas.simples }),
                        }}
                      />
                      {load.data.meta_custo && (
                        <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                          Meta: até {load.data.meta_custo.label} para a mais cara
                        </Typography.Text>
                      )}
                    </Flex>
                  </Col>
                  <Col xs={24} lg={10}>
                    <Flex vertical gap={8}>
                      <Typography.Text strong>Pessoas ativas</Typography.Text>
                      <Grafico
                        tipo="coluna"
                        data={load.data.ativas.map((a) => ({ ...a, serie: ATIVAS, valor_label: `${a.ativas} de ${a.total}` }))}
                        xField="rotulo"
                        yField="ativas"
                        colorField="serie"
                        series={[{ valor: ATIVAS, cor: c.primary }]}
                        altura={ALTURA}
                        resumo={load.data.resumo_ativas}
                        yNome="pessoas"
                        yInteiro
                        focaveis={load.data.ativas.filter((a) => a.ativas > 0)}
                        annotations={load.data.meta_ativas !== null ? (meta(load.data.meta_ativas, corMeta) as never) : undefined}
                        dica={{
                          titulo: (d) => String(d.rotulo),
                          item: (d) => ({ name: "Pessoas ativas", value: String(d.valor_label), color: c.primary }),
                        }}
                      />
                      {load.data.meta_ativas !== null && (
                        <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                          Meta: {load.data.meta_ativas} pessoas no mês
                        </Typography.Text>
                      )}
                    </Flex>
                  </Col>
                </Row>
              )}
            </BlockBoundary>
          )}
        </Flex>
      </Card>
    </Reveal>
  );
}
