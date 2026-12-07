import { BarChartOutlined, MessageOutlined, RocketOutlined, StopOutlined, WarningOutlined } from "@ant-design/icons";
import { Button, Card, Col, Empty, Flex, Progress, Row, Skeleton, Tag, Typography, theme } from "antd";
import { useCallback, useEffect, useState, type ReactNode } from "react";
import { api, ApiError, type Conta, type Inicio as InicioData } from "@/api";
import { CountUp, Reveal } from "@/components/motion";
import { BlockBoundary, BlockError, monthLabel } from "@/pages/Uso";
import { go } from "@/routes";
import { tint } from "@/theme/accents";
import { useThemeState } from "@/theme/theme-context";

type Load = { kind: "loading" } | { kind: "error"; message: string } | { kind: "ready"; data: InicioData };

const fmt = (n: number) => n.toLocaleString("pt-BR");
const ROTAS = [
  { key: "numero", label: "número" },
  { key: "simples", label: "simples" },
  { key: "forte", label: "forte" },
] as const;
const VAZIO = "Nenhuma pergunta neste mês. Abra o chat para fazer a primeira.";

/** A tela inicial do colaborador e do gestor (S1): o limite na rota forte e os turnos por rota, como vieram do `switch`. */
export function Inicio() {
  const [load, setLoad] = useState<Load>({ kind: "loading" });
  const fetchInicio = useCallback(() => {
    setLoad({ kind: "loading" });
    api
      .inicio()
      .then((data) => setLoad({ kind: "ready", data }))
      .catch((failure: unknown) => setLoad({ kind: "error", message: failure instanceof ApiError ? failure.message : "" }));
  }, []);
  useEffect(fetchInicio, [fetchInicio]);

  const month = load.kind === "ready" ? monthLabel(load.data.mes) : null;

  return (
    <>
      <Flex justify="space-between" align="flex-end" wrap gap={12} style={{ margin: "4px 0 20px" }}>
        <div>
          <Typography.Title level={2} style={{ margin: 0, fontWeight: 700 }}>
            Início
          </Typography.Title>
          <Typography.Text type="secondary">{month ? `${month}, mês corrente` : "Mês corrente"}</Typography.Text>
        </div>
        <Button type="primary" icon={<MessageOutlined />} onClick={() => go("chat")}>
          Abrir o chat
        </Button>
      </Flex>

      {load.kind === "error" ? (
        <BlockError message={load.message} onRetry={fetchInicio} />
      ) : (
        <Row gutter={[16, 16]}>
          <Col xs={24} lg={12}>
            <Bloco title="Seu limite na rota forte" icon={<RocketOutlined />} focal ready={load.kind === "ready"}>
              {load.kind === "loading" ? (
                <Skeleton active title={{ width: "40%" }} paragraph={{ rows: 2, width: ["100%", "60%"] }} />
              ) : (
                <BlockBoundary onRetry={fetchInicio}>
                  <Limite conta={load.data.conta} />
                </BlockBoundary>
              )}
            </Bloco>
          </Col>
          <Col xs={24} lg={12}>
            <Bloco title="Suas perguntas no mês, por rota" icon={<BarChartOutlined />} index={1} ready={load.kind === "ready"}>
              {load.kind === "loading" ? (
                <Skeleton active title={false} paragraph={{ rows: 3, width: ["80%", "80%", "40%"] }} />
              ) : (
                <BlockBoundary onRetry={fetchInicio}>
                  <TurnosBloco data={load.data} />
                </BlockBoundary>
              )}
            </Bloco>
          </Col>
        </Row>
      )}
    </>
  );
}

// O cartão focal é amarelo no escuro, como em "Uso"; o texto nele é on-accent.
function Bloco({ title, icon, focal, index = 0, ready, children }: { title: string; icon: ReactNode; focal?: boolean; index?: number; ready: boolean; children: ReactNode }) {
  const { token } = theme.useToken();
  const { mode } = useThemeState();
  const yellow = focal && mode === "dark" && ready;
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
        {children}
      </Card>
    </Reveal>
  );
}

function Limite({ conta }: { conta: Conta }) {
  const { token } = theme.useToken();
  const { mode } = useThemeState();
  const onAccent = mode === "dark";
  const fg = onAccent ? token.colorTextLightSolid : undefined;

  if (conta.estado === "sem_limite" || conta.percentual === null) {
    return (
      <Flex vertical gap={8} id="inicio-limite" data-estado={conta.estado}>
        <Typography.Text strong style={{ fontSize: 18, color: fg }}>
          {conta.mensagem}
        </Typography.Text>
      </Flex>
    );
  }

  const bloqueio = conta.estado === "bloqueio";
  const aviso = conta.estado === "aviso";
  const tagStyle = { margin: 0, borderRadius: 999, ...(onAccent ? { background: tint(token.colorTextLightSolid, 0.12), color: token.colorTextLightSolid } : null) };
  const frase = bloqueio ? conta.mensagem : aviso ? conta.aviso : null;
  return (
    <Flex vertical gap={10} id="inicio-limite" data-estado={conta.estado}>
      <Flex align="center" gap={12} wrap>
        <Typography.Text style={{ fontSize: 30, fontWeight: 700, lineHeight: 1.27, color: fg }}>
          <CountUp value={conta.percentual} format={(n) => `${Math.round(n)}%`} />
        </Typography.Text>
        {bloqueio && (
          <Tag variant="filled" color={onAccent ? undefined : "error"} icon={<StopOutlined />} style={tagStyle}>
            bloqueado
          </Tag>
        )}
        {aviso && (
          <Tag variant="filled" color={onAccent ? undefined : "warning"} icon={<WarningOutlined />} style={tagStyle}>
            acima de 80%
          </Tag>
        )}
      </Flex>
      <Progress
        percent={Math.min(conta.percentual, 100)}
        showInfo={false}
        status={bloqueio ? "exception" : "normal"}
        strokeColor={onAccent ? token.colorTextLightSolid : aviso ? token.colorWarning : bloqueio ? undefined : token.colorPrimary}
        railColor={onAccent ? tint(token.colorTextLightSolid, 0.15) : undefined}
        aria-label={`${conta.percentual}% do limite mensal na rota forte`}
      />
      <Typography.Text className="tabular" style={{ color: fg }} id="inicio-conta-texto">
        {conta.texto}
      </Typography.Text>
      {frase && (
        <Typography.Text strong type={onAccent ? undefined : bloqueio ? "danger" : "warning"} style={{ color: fg }} role="status">
          {bloqueio ? <StopOutlined /> : <WarningOutlined />} {frase}
        </Typography.Text>
      )}
    </Flex>
  );
}

function TurnosBloco({ data }: { data: InicioData }) {
  const { token } = theme.useToken();
  if (data.vazio) {
    return <Empty image={<MessageOutlined style={{ fontSize: 40, color: token.colorTextTertiary }} />} styles={{ image: { height: "auto" } }} description={VAZIO} />;
  }
  return (
    <Flex vertical gap={16} id="inicio-turnos">
      <Row gutter={[12, 12]}>
        {ROTAS.map(({ key, label }) => (
          <Col span={8} key={key}>
            <Flex vertical gap={2} style={{ padding: "12px 14px", borderRadius: 12, background: token.colorFillTertiary }} data-rota={key}>
              <Typography.Text style={{ fontSize: 26, fontWeight: 700, lineHeight: 1.2 }}>
                <CountUp value={data.turnos[key]} format={(n) => fmt(Math.round(n))} />
              </Typography.Text>
              <Typography.Text type="secondary">{label}</Typography.Text>
            </Flex>
          </Col>
        ))}
      </Row>
      <Typography.Text className="tabular" id="inicio-total">
        Total: <strong>{fmt(data.turnos.total)}</strong> {data.turnos.total === 1 ? "pergunta respondida" : "perguntas respondidas"}
      </Typography.Text>
    </Flex>
  );
}
