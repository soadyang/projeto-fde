import { BarChartOutlined, FundOutlined, ReloadOutlined, SafetyCertificateOutlined, StopOutlined, TeamOutlined, WarningOutlined } from "@ant-design/icons";
import { Alert, Button, Card, Col, Empty, Flex, Progress, Row, Skeleton, Table, Tag, Typography, theme } from "antd";
import { Component, useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import { api, ApiError, isProprio, type Cotacao, type Economia, type Custo, type Faixa, type MesOpcao, type ModeloUso, type Perfil, type PessoaUso, type Rota, type SetorUso, type Turnos, type Uso as UsoData, type UsoEquipe, type UsoProprio } from "@/api";
import { PessoaAvatar } from "@/components/PessoaAvatar";
import { moeda } from "@/components/Moeda";
import { FaixaTag, useFaixaCor } from "@/components/Faixa";
import { MarcaDesativada, MarcaMudou } from "@/components/Desativada";
import { CountUp, Reveal } from "@/components/motion";
import { useThemeState } from "@/theme/theme-context";
import { tint } from "@/theme/accents";
import { Ajuda } from "@/components/Ajuda";
import { MesSelect } from "@/components/Mes";
import { ROTA } from "@/components/Turno";
import { Segmented } from "antd";
import { series, type Periodo, type PeriodoOpcao, type SerieUso } from "@/api";
import { Grafico, GraficoSkeleton } from "@/components/Grafico";
import { useChartTheme } from "@/theme/chart-theme";

const FAILED = "Não foi possível carregar.";
const EMPTY_MONTH = "nenhum uso neste mês";
const fmt = (n: number) => Math.round(n).toLocaleString("pt-BR");

export function monthLabel(month: string) {
  const [year, m] = month.split("-").map(Number);
  const name = new Date(year, m - 1, 1).toLocaleDateString("pt-BR", { month: "long" });
  return `${name.charAt(0).toUpperCase()}${name.slice(1)} de ${year}`;
}

// ---------------------------------------------------------------- estado por bloco
type Load = { kind: "loading" } | { kind: "error"; message: string } | { kind: "ready"; data: UsoData };

export function BlockError({ message, onRetry }: { message?: string; onRetry: () => void }) {
  return (
    <Alert
      type="error"
      showIcon
      title={FAILED}
      description={message}
      // Num bloco estreito o botão desce para baixo do texto, em vez de espremer o título; o texto nunca desce para baixo do ícone.
      styles={{ root: { flexWrap: "wrap", rowGap: 8 }, section: { flex: "1 1 180px", maxWidth: "calc(100% - 40px)" } }}
      action={
        <Button size="small" icon={<ReloadOutlined />} onClick={onRetry}>
          Tentar de novo
        </Button>
      }
    />
  );
}

// Um bloco que quebra ao desenhar mostra o erro só nele; o resto continua de pé.
export class BlockBoundary extends Component<{ children: ReactNode; onRetry: () => void }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <BlockError
        onRetry={() => {
          this.setState({ failed: false });
          this.props.onRetry();
        }}
      />
    );
  }
}

// O conteúdo do bloco é desenhado aqui dentro, para a falha dele parar no BlockBoundary do bloco.
function Drawn({ draw }: { draw: () => ReactNode }) {
  return <>{draw()}</>;
}

function Block({ title, icon, load, onRetry, skeleton, children, focal, index = 0 }: { title: string; icon?: ReactNode; load: Load; onRetry: () => void; skeleton: ReactNode; children: (data: UsoData) => ReactNode; focal?: boolean; index?: number }) {
  const { token } = theme.useToken();
  const { mode } = useThemeState();
  const yellow = focal && mode === "dark" && load.kind === "ready";
  return (
    <Reveal index={index}>
      <Card
        title={
          <Flex align="center" gap={8} style={{ color: yellow ? token.colorTextLightSolid : undefined }}>
            {icon}
            <span>{title}</span>
          </Flex>
        }
        style={{ height: "100%", background: yellow ? token.colorPrimary : undefined, border: yellow ? "none" : undefined }}
        styles={{ header: yellow ? { borderBottomColor: tint(token.colorTextLightSolid, 0.15) } : undefined, body: { padding: 20 } }}
      >
        {load.kind === "loading" && skeleton}
        {load.kind === "error" && <BlockError message={load.message} onRetry={onRetry} />}
        {load.kind === "ready" && (
          <BlockBoundary onRetry={onRetry}>
            <Drawn draw={() => children(load.data)} />
          </BlockBoundary>
        )}
      </Card>
    </Reveal>
  );
}

// ---------------------------------------------------------------- peças
export function Dinheiro({ custo, cotacao, onAccent }: { custo: Custo; cotacao: Cotacao; onAccent?: boolean }) {
  const { token } = theme.useToken();
  const { principal, nota } = moeda(custo.cost_label, custo.cost_brl_label, cotacao);
  return (
    <span className="tabular" style={onAccent ? { color: token.colorTextLightSolid } : undefined}>
      {principal}
      {nota && (
        <Typography.Text style={{ display: "block", fontSize: 12, color: onAccent ? tint(token.colorTextLightSolid, 0.75) : token.colorTextSecondary }}>
          {nota}
        </Typography.Text>
      )}
    </span>
  );
}

const NOME_ROTA: Record<Rota, string> = { numero: "número", simples: "simples", forte: "forte" };

// Os turnos por rota com o ícone e a cor de cada rota, os mesmos do chat (critério 72): a forte em amarelo.
function Rotas({ turns, onAccent }: { turns: Turnos; onAccent?: boolean }) {
  const { token } = theme.useToken();
  const base = { margin: 0, borderRadius: 999, fontWeight: 600 };
  // No cartão amarelo a pílula é tinta de on-accent com texto on-accent (DESIGN.md, KPI); a forte inverte,
  // amarelo sobre preto, porque amarelo sobre amarelo some.
  const estilo = (rota: Rota) =>
    rota === "forte"
      ? { ...base, ...(onAccent ? { background: token.colorTextLightSolid, color: token.colorPrimary } : { background: token.colorPrimary, color: token.colorTextLightSolid }) }
      : { ...base, ...(onAccent ? { background: tint(token.colorTextLightSolid, 0.12), color: token.colorTextLightSolid } : null) };
  return (
    <Flex gap={8} wrap>
      {(["numero", "simples", "forte"] as const).map((rota) => (
        <Tag key={rota} variant="filled" className="tabular" icon={ROTA[rota].icon} style={estilo(rota)}>
          {NOME_ROTA[rota]} {turns[rota]}
        </Tag>
      ))}
    </Flex>
  );
}

function BigNumber({ value, suffix, onAccent }: { value: number; suffix: string; onAccent?: boolean }) {
  const { token } = theme.useToken();
  return (
    <Typography.Text style={{ display: "block", fontSize: 30, fontWeight: 700, lineHeight: 1.27, color: onAccent ? token.colorTextLightSolid : undefined }}>
      <CountUp value={value} format={fmt} /> <span style={{ fontSize: 16, fontWeight: 500 }}>{suffix}</span>
    </Typography.Text>
  );
}

// Um rótulo pronto do switch e, com a cotação, o real embaixo (AD-033). Nada é formatado aqui.
function Valor({ label, brl, cotacao }: { label: string; brl?: string; cotacao: Cotacao }) {
  const { token } = theme.useToken();
  const { principal, nota } = moeda(label, brl, cotacao);
  return (
    <span className="tabular">
      {principal}
      {nota && (
        <Typography.Text style={{ display: "block", fontSize: 12, fontWeight: 400, color: token.colorTextSecondary }}>
          {nota}
        </Typography.Text>
      )}
    </span>
  );
}

function Linha({ nome, children }: { nome: string; children: ReactNode }) {
  return (
    <Flex justify="space-between" align="flex-start" gap={12}>
      <Typography.Text type="secondary" style={{ whiteSpace: "nowrap" }}>{nome}:</Typography.Text>
      <span style={{ textAlign: "right" }}>{children}</span>
    </Flex>
  );
}

const ECONOMIA_VAZIA = "Nenhum turno nas rotas de número e simples neste mês. A economia aparece depois da primeira resposta nessas rotas.";

// Economia estimada do alcance: o total bruto em destaque, as duas rotas, e a máquina com o saldo ou a frase de que ela não entrou.
function EconomiaBloco({ data, cotacao, notice }: { data: Economia; cotacao: Cotacao; notice: string | null }) {
  const { token } = theme.useToken();
  return (
    <Flex vertical gap={12}>
      {data.estimated_empty ? (
        <Empty image={<FundOutlined style={{ fontSize: 32 }} />} description={ECONOMIA_VAZIA} />
      ) : (
        <>
          <div id="estimated-gross">
            <Typography.Text type="secondary" style={{ display: "block", fontWeight: 500 }}>
              Total bruto
            </Typography.Text>
            <Typography.Text style={{ display: "block", fontSize: 30, fontWeight: 700, lineHeight: 1.27, overflowWrap: "anywhere" }}>
              <Valor label={data.estimated_gross_label} brl={data.estimated_gross_brl_label} cotacao={cotacao} />
            </Typography.Text>
          </div>
          <Flex vertical gap={8}>
            <Linha nome="Rota de número">
              <Valor label={data.estimated_numero_label} brl={data.estimated_numero_brl_label} cotacao={cotacao} />
            </Linha>
            <Linha nome="Rota simples">
              <Valor label={data.estimated_simples_label} brl={data.estimated_simples_brl_label} cotacao={cotacao} />
            </Linha>
          </Flex>
        </>
      )}
      <Flex vertical gap={8} style={{ paddingTop: 12, borderTop: `1px solid ${token.colorBorderSecondary}` }}>
        {notice ? (
          <Typography.Text type="secondary" id="machine-notice">
            {notice}
          </Typography.Text>
        ) : (
          <>
            {data.machine_label && (
              <Linha nome="Máquina no mês">
                <Valor label={data.machine_label} brl={data.machine_monthly_brl_label} cotacao={cotacao} />
              </Linha>
            )}
            {data.estimated_net_label && (
              <Linha nome="Saldo estimado">
                <Valor label={data.estimated_net_label} brl={data.estimated_net_brl_label} cotacao={cotacao} />
              </Linha>
            )}
          </>
        )}
      </Flex>
    </Flex>
  );
}

function EconomiaSkeleton() {
  return <Skeleton active title={false} paragraph={{ rows: 3, width: ["50%", "80%", "80%"] }} />;
}

function FocalSkeleton() {
  return <Skeleton active title={{ width: "40%" }} paragraph={{ rows: 2, width: ["60%", "30%"] }} />;
}

function TableSkeleton() {
  return <Skeleton active title={false} paragraph={{ rows: 5 }} />;
}

// ---------------------------------------------------------------- equipe (administrador e gestor)
function PeopleTable({ people, cotacao }: { people: PessoaUso[]; cotacao: Cotacao }) {
  if (people.length === 0) {
    return <Empty image={Empty.PRESENTED_IMAGE_SIMPLE} description="Nenhuma pessoa neste setor." />;
  }
  return (
    <Table<PessoaUso>
      size="small"
      rowKey="email"
      pagination={false}
      dataSource={people}
      scroll={{ x: 900 }}
      columns={[
        { title: "Pessoa", dataIndex: "name", render: (name: string, row) => <Flex align="center" gap={10}><PessoaAvatar avatar={row.avatar} size={32} /><Flex vertical style={{ minWidth: 0 }}><Flex gap={8} align="center" wrap><span>{name}</span>{row.desativada && <MarcaDesativada />}{row.mudou_de_setor && <MarcaMudou />}</Flex><Typography.Text type="secondary" style={{ fontSize: 12 }}>{row.email}</Typography.Text></Flex></Flex> },
        { title: "Tokens", dataIndex: "tokens", align: "right", render: (n: number) => <span className="tabular">{fmt(n)}</span> },
        { title: "Turnos por rota", key: "turnos", render: (_: unknown, row) => <Rotas turns={row.turns} /> },
        { title: "Custo", key: "custo", align: "right", render: (_: unknown, row) => <Dinheiro custo={row} cotacao={cotacao} /> },
        { title: "Economia estimada", key: "economia", align: "right", render: (_: unknown, row) => <Valor label={row.estimated_gross_label} brl={row.estimated_gross_brl_label} cotacao={cotacao} /> },
        { title: "Limite (rota forte)", dataIndex: "percent_label", align: "right", render: (label: string, row) => (row.mudou_de_setor ? <Typography.Text type="secondary">sem limite neste setor</Typography.Text> : <LimiteRotulo label={label} faixa={row.faixa} />) },
      ]}
    />
  );
}

function SectorCard({ sector, cotacao, index }: { sector: SetorUso; cotacao: Cotacao; index: number }) {
  return (
    <Reveal index={index}>
      <Card
        title={
          <Flex align="center" gap={8}>
            <TeamOutlined />
            <span>{sector.name}</span>
          </Flex>
        }
        extra={<Dinheiro custo={sector} cotacao={cotacao} />}
        styles={{ body: { padding: 20 } }}
      >
        <Flex vertical gap={12}>
          <Flex align="baseline" gap={12} wrap>
            <Typography.Text strong className="tabular" style={{ fontSize: 20 }}>
              {fmt(sector.tokens)} tokens
            </Typography.Text>
            <Rotas turns={sector.turns} />
          </Flex>
          <Flex vertical gap={8} style={{ maxWidth: 440 }}>
            <Linha nome="Rota de número">
              <Valor label={sector.estimated_numero_label} brl={sector.estimated_numero_brl_label} cotacao={cotacao} />
            </Linha>
            <Linha nome="Rota simples">
              <Valor label={sector.estimated_simples_label} brl={sector.estimated_simples_brl_label} cotacao={cotacao} />
            </Linha>
            <Linha nome="Economia estimada">
              <Valor label={sector.estimated_gross_label} brl={sector.estimated_gross_brl_label} cotacao={cotacao} />
            </Linha>
          </Flex>
          {sector.notice && <Typography.Text type="secondary">{sector.notice}</Typography.Text>}
          {sector.cap_notice && <Typography.Text type="secondary">{sector.cap_notice}</Typography.Text>}
          <PeopleTable people={sector.people} cotacao={cotacao} />
        </Flex>
      </Card>
    </Reveal>
  );
}

function ModelsTable({ models, cotacao }: { models: ModeloUso[]; cotacao: Cotacao }) {
  if (models.length === 0) {
    return <Empty image={<BarChartOutlined style={{ fontSize: 32 }} />} description={`${EMPTY_MONTH}. O custo por modelo aparece depois do primeiro turno no chat.`} />;
  }
  return (
    <Table<ModeloUso>
      size="small"
      rowKey="model_id"
      pagination={false}
      dataSource={models}
      columns={[
        { title: "Modelo", dataIndex: "model_id", render: (id: string) => <Typography.Text code>{id}</Typography.Text> },
        { title: "Tokens", dataIndex: "tokens", align: "right", render: (n: number) => <span className="tabular">{fmt(n)}</span> },
        { title: "Custo", key: "custo", align: "right", render: (_: unknown, row) => <Dinheiro custo={row} cotacao={cotacao} /> },
      ]}
    />
  );
}

// ---------------------------------------------------------------- página
export function Uso({ perfil }: { perfil: Perfil }) {
  const [load, setLoad] = useState<Load>({ kind: "loading" });
  // O mês escolhido (critério 66); nulo é o corrente. A lista de meses fica da última resposta, para o seletor não sumir num erro.
  const [mes, setMes] = useState<string | null>(null);
  const [meses, setMeses] = useState<MesOpcao[]>([]);
  const pedido = useRef(0);
  const fetchUso = useCallback(() => {
    const meu = ++pedido.current;
    setLoad({ kind: "loading" });
    api
      .uso(mes)
      .then((data) => {
        if (meu !== pedido.current) return;
        setLoad({ kind: "ready", data });
        setMeses(data.meses ?? []);
      })
      .catch((failure: unknown) => meu === pedido.current && setLoad({ kind: "error", message: failure instanceof ApiError ? failure.message : "" }));
  }, [mes]);
  useEffect(fetchUso, [fetchUso]);

  const titulo = load.kind === "ready" ? load.data.mes_titulo : null;

  return (
    <>
      <Flex justify="space-between" align="flex-end" wrap gap={12} style={{ margin: "4px 0 20px" }}>
        <div>
          <Flex align="center" gap={6}>
            <Typography.Title level={2} style={{ margin: 0, fontWeight: 700 }}>
              Uso
            </Typography.Title>
            <Ajuda chave="uso" />
          </Flex>
          <Typography.Text type="secondary">{titulo ?? meses.find((opcao) => opcao.valor === mes)?.label ?? "Mês corrente"}</Typography.Text>
        </div>
        <MesSelect meses={meses} valor={mes ?? meses[0]?.valor ?? null} onChange={setMes} disabled={load.kind === "loading"} />
      </Flex>

      {load.kind === "ready" && isProprio(load.data) ? (
        <BlockBoundary onRetry={fetchUso}>
          <Proprio load={load} data={load.data} onRetry={fetchUso} />
        </BlockBoundary>
      ) : load.kind === "ready" ? (
        // Resposta num formato que os blocos não desenham: o erro fica aqui, e o app continua de pé.
        <BlockBoundary onRetry={fetchUso}>
          <Equipe load={load} data={load.data as UsoEquipe} onRetry={fetchUso} />
        </BlockBoundary>
      ) : perfil !== "colaborador" ? (
        <Row gutter={[16, 16]}>
          <Col xs={24} lg={12}>
            <Block title="Total do mês" load={load} onRetry={fetchUso} skeleton={<FocalSkeleton />} focal>
              {() => null}
            </Block>
          </Col>
          <Col xs={24} lg={12}>
            <Block title="Economia estimada" icon={<FundOutlined />} load={load} onRetry={fetchUso} skeleton={<EconomiaSkeleton />} index={1}>
              {() => null}
            </Block>
          </Col>
          <Col xs={24}>
            <Block title="Custo por modelo" icon={<BarChartOutlined />} load={load} onRetry={fetchUso} skeleton={<TableSkeleton />} index={2}>
              {() => null}
            </Block>
          </Col>
          <Col xs={24}>
            <Block title="Por setor" load={load} onRetry={fetchUso} skeleton={<TableSkeleton />} index={3}>
              {() => null}
            </Block>
          </Col>
        </Row>
      ) : (
        <Row gutter={[16, 16]}>
          <Col xs={24} lg={12}>
            <Block title="Total do mês" load={load} onRetry={fetchUso} skeleton={<FocalSkeleton />} focal>
              {() => null}
            </Block>
          </Col>
          <Col xs={24} lg={12}>
            <Block title="Detalhe" load={load} onRetry={fetchUso} skeleton={<TableSkeleton />} index={1}>
              {() => null}
            </Block>
          </Col>
          <Col xs={24}>
            <Block title="Por pessoa" load={load} onRetry={fetchUso} skeleton={<TableSkeleton />} index={2}>
              {() => null}
            </Block>
          </Col>
        </Row>
      )}

      <Footer load={load} />
    </>
  );
}

function Footer({ load }: { load: Load }) {
  const { token } = theme.useToken();
  if (load.kind !== "ready") return null;
  return (
    <Flex vertical gap={8} style={{ marginTop: 24, paddingTop: 16, borderTop: `1px solid ${token.colorBorderSecondary}` }}>
      <Flex gap={8} align="flex-start">
        <SafetyCertificateOutlined style={{ marginTop: 4, color: token.colorTextSecondary }} aria-hidden />
        <Typography.Paragraph type="secondary" style={{ margin: 0 }} id="safety">
          {load.data.safety}
        </Typography.Paragraph>
      </Flex>
    </Flex>
  );
}

function Equipe({ load, data, onRetry }: { load: Load; data: UsoEquipe; onRetry: () => void }) {
  const { mode } = useThemeState();
  const company = data.company;
  const focalSector = company ? null : data.sectors[0];
  const onAccent = mode === "dark";
  return (
    <Row gutter={[16, 16]}>
      <Col xs={24} lg={12}>
        <Block title={company ? "Empresa no mês" : `${focalSector?.name ?? "Setor"} no mês`} load={load} onRetry={onRetry} skeleton={<FocalSkeleton />} focal>
          {() => {
            const total = company ?? focalSector;
            // Setor que veio sem dados não é "nenhum setor": o erro fica neste bloco.
            if (!total && data.sectors.length > 0) throw new Error("setor sem dados");
            if (!total) return <Empty description="Nenhum setor para mostrar." />;
            return (
              <Flex vertical gap={10}>
                <BigNumber value={total.tokens} suffix="tokens" onAccent={onAccent} />
                <Typography.Text style={{ fontSize: 18, fontWeight: 600 }}>
                  <Dinheiro custo={total} cotacao={data.cotacao} onAccent={onAccent} />
                </Typography.Text>
                <Rotas turns={total.turns} onAccent={onAccent} />
              </Flex>
            );
          }}
        </Block>
      </Col>
      <Col xs={24} lg={12}>
        <Block title="Economia estimada" icon={<FundOutlined />} load={load} onRetry={onRetry} skeleton={<EconomiaSkeleton />} index={1}>
          {() => <EconomiaBloco data={data} cotacao={data.cotacao} notice={data.machine_notice} />}
        </Block>
      </Col>
      <Col xs={24}>
        <UsoNoTempo mes={data.month} index={2} />
      </Col>
      <Col xs={24}>
        <Block title="Custo por modelo" icon={<BarChartOutlined />} load={load} onRetry={onRetry} skeleton={<TableSkeleton />} index={2}>
          {() => <ModelsTable models={data.models} cotacao={data.cotacao} />}
        </Block>
      </Col>
      {data.sectors.map((sector, index) => (
        // Um item que não dá para desenhar quebra dentro do bloco dele, não aqui fora.
        <Col xs={24} key={sector?.slug ?? index}>
          <BlockBoundary onRetry={onRetry}>
            <SectorCard sector={sector} cotacao={data.cotacao} index={index + 3} />
          </BlockBoundary>
        </Col>
      ))}
    </Row>
  );
}

function Proprio({ load, data, onRetry }: { load: Load; data: UsoProprio; onRetry: () => void }) {
  const { token } = theme.useToken();
  const { mode } = useThemeState();
  const person = data.person;
  const onAccent = mode === "dark";
  const fg = onAccent ? token.colorTextLightSolid : undefined;
  const pct = person.percent;
  const tons = useFaixaCor(person.faixa, onAccent);
  const status = pct !== null && pct >= 100 ? "exception" : "normal";
  return (
    <Row gutter={[16, 16]}>
      <Col xs={24} lg={12}>
        <Block title="Seu limite na rota forte" load={load} onRetry={onRetry} skeleton={<FocalSkeleton />} focal>
          {() =>
            pct === null || person.effective_limit_tokens === null ? (
              <Flex vertical gap={8}>
                <Typography.Text strong style={{ fontSize: 18, color: fg }}>
                  {person.notice ?? "Sem limite definido."}
                </Typography.Text>
                <Typography.Text style={{ color: fg }} className="tabular">
                  {fmt(person.spent_strong_tokens)} tokens gastos na rota forte
                </Typography.Text>
              </Flex>
            ) : (
              <Flex vertical gap={10}>
                <Flex align="center" gap={12} wrap>
                  <Typography.Text style={{ fontSize: 30, fontWeight: 700, lineHeight: 1.27, color: fg }}>
                    <CountUp value={pct} format={(n) => `${Math.round(n)}%`} />
                  </Typography.Text>
                  <FaixaTag faixa={person.faixa} sobreAmarelo={onAccent} />
                </Flex>
                <Progress
                  percent={Math.min(pct, 100)}
                  showInfo={false}
                  status={status}
                  strokeColor={tons?.cor}
                  railColor={onAccent ? tint(token.colorTextLightSolid, 0.15) : undefined}
                  aria-label={`${pct}% do limite`}
                />
                <Typography.Text className="tabular" style={{ color: fg }}>
                  {fmt(person.spent_strong_tokens)} / {fmt(person.effective_limit_tokens)} tokens
                </Typography.Text>
                {person.warning && (
                  // A frase do aviso na cor e com o ícone da faixa, como no Início e no chat (critério 37).
                  <Typography.Text strong style={{ color: fg ?? tons?.cor }} role="status">
                    {pct >= 100 ? <StopOutlined /> : <WarningOutlined />} {person.warning}
                  </Typography.Text>
                )}
              </Flex>
            )
          }
        </Block>
      </Col>
      <Col xs={24} lg={12}>
        <Block title="Seu uso no mês" icon={<BarChartOutlined />} load={load} onRetry={onRetry} skeleton={<FocalSkeleton />} index={1}>
          {() => (
            <Flex vertical gap={12}>
              <Typography.Text strong className="tabular" style={{ fontSize: 20 }}>
                {fmt(person.tokens)} tokens
              </Typography.Text>
              <Typography.Text style={{ fontSize: 16 }}>
                <Dinheiro custo={person} cotacao={data.cotacao} />
              </Typography.Text>
              <Rotas turns={person.turns} />
              {person.tokens === 0 && <Typography.Text type="secondary">{EMPTY_MONTH}</Typography.Text>}
            </Flex>
          )}
        </Block>
      </Col>
      <Col xs={24}>
        <UsoNoTempo mes={data.month} index={2} />
      </Col>
    </Row>
  );
}

// ---------------------------------------------------------------- uso no tempo (R3b, S1)
type SerieLoad = { kind: "loading" } | { kind: "error"; message: string } | { kind: "ready"; data: SerieUso };
type Medida = "tokens" | "custo";
const ALTURA_SERIE = 280;
const SEM_USO_PERIODO = "Nenhum uso neste período.";
// Os períodos de sempre (porta 9): o seletor fica na tela mesmo quando a primeira série falha.
const PERIODOS_PADRAO: PeriodoOpcao[] = [
  { valor: "dia", label: "Dia" },
  { valor: "semana", label: "Semana" },
  { valor: "mes", label: "Mês" },
  { valor: "ano", label: "Ano" },
];

/** "Uso no tempo" (critérios 6 a 11): pede a própria série e falha só no próprio bloco. A janela e a soma vêm do `switch`. */
function UsoNoTempo({ mes, index }: { mes: string; index: number }) {
  const c = useChartTheme();
  const [periodo, setPeriodo] = useState<Periodo>("dia");
  const [medida, setMedida] = useState<Medida>("tokens");
  const [load, setLoad] = useState<SerieLoad>({ kind: "loading" });
  const [periodos, setPeriodos] = useState<PeriodoOpcao[]>(PERIODOS_PADRAO);
  const pedido = useRef(0);
  const buscar = useCallback(() => {
    const meu = ++pedido.current;
    setLoad({ kind: "loading" });
    series
      .uso(periodo, mes)
      .then((data) => {
        if (meu !== pedido.current) return;
        setLoad({ kind: "ready", data });
        setPeriodos(data.periodos);
      })
      .catch((failure: unknown) => meu === pedido.current && setLoad({ kind: "error", message: failure instanceof ApiError ? failure.message : "" }));
  }, [periodo, mes]);
  useEffect(buscar, [buscar]);

  return (
    <Reveal index={index}>
      <Card
        title={
          <Flex align="center" gap={8}>
            <BarChartOutlined />
            <span>Uso no tempo</span>
          </Flex>
        }
        styles={{ body: { padding: 20 } }}
      >
        <Flex vertical gap={16}>
          <Flex justify="space-between" align="center" wrap gap={12}>
            <Typography.Text type="secondary">{load.kind === "ready" ? load.data.janela : " "}</Typography.Text>
            <Flex gap={8} wrap>
              {periodos.length > 0 && (
                <Segmented<Periodo> aria-label="Período" value={periodo} onChange={setPeriodo} options={periodos.map((p) => ({ value: p.valor, label: p.label }))} />
              )}
              <Segmented<Medida> aria-label="Medida" value={medida} onChange={setMedida} options={[{ value: "tokens", label: "Tokens" }, { value: "custo", label: "Custo" }]} />
            </Flex>
          </Flex>
          {load.kind === "loading" && <GraficoSkeleton altura={ALTURA_SERIE} />}
          {load.kind === "error" && <BlockError message={load.message} onRetry={buscar} />}
          {load.kind === "ready" && (
            <BlockBoundary onRetry={buscar}>
              {load.data.vazio ? (
                <Empty image={<BarChartOutlined style={{ fontSize: 32 }} />} styles={{ image: { height: "auto" } }} description={SEM_USO_PERIODO} />
              ) : (
                <Grafico
                  tipo="coluna"
                  stack
                  data={load.data.pontos}
                  xField="rotulo"
                  yField={medida}
                  colorField="rota_nome"
                  series={(["numero", "simples", "forte"] as const).map((rota) => ({ valor: load.data.pontos.find((p) => p.rota === rota)?.rota_nome ?? rota, cor: c.rotas[rota] }))}
                  altura={ALTURA_SERIE}
                  resumo={medida === "tokens" ? load.data.resumo_tokens : load.data.resumo_custo}
                  yNome={medida === "custo" ? (load.data.medida_custo === "brl" ? "R$" : "US$") : undefined}
                  focaveis={load.data.pontos.filter((p) => p.turnos > 0)}
                  dica={{
                    titulo: (d) => String(d.rotulo),
                    item: (d) => ({ name: `Rota ${String(d.rota_nome)}`, value: String(medida === "tokens" ? d.tokens_label : d.custo_label), color: c.rotas[d.rota as Rota] }),
                  }}
                />
              )}
            </BlockBoundary>
          )}
        </Flex>
      </Card>
    </Reveal>
  );
}

/** O percentual do limite na tabela do setor, na cor da faixa (critério 37). */
function LimiteRotulo({ label, faixa }: { label: string; faixa: Faixa }) {
  const tons = useFaixaCor(faixa);
  return (
    <span className="tabular" data-faixa={faixa ?? undefined} style={tons ? { color: tons.cor, fontWeight: 600 } : undefined}>
      {label}
    </span>
  );
}
