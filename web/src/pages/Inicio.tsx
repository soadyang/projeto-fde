import { BarChartOutlined, CheckCircleOutlined, MessageOutlined, NodeIndexOutlined, QuestionCircleOutlined, RocketOutlined, SlidersOutlined, StopOutlined, UserOutlined, WalletOutlined, WarningOutlined } from "@ant-design/icons";
import { Button, Card, Col, Collapse, Empty, Flex, Progress, Row, Skeleton, Tag, Typography, theme } from "antd";
import { useCallback, useEffect, useState, type ReactNode } from "react";
import { api, ApiError, type Conta, type Inicio as InicioData, type Perfil, type PessoaInicio, type SetorInicio } from "@/api";
import { FaixaTag, useFaixaCor } from "@/components/Faixa";
import { CountUp, Reveal } from "@/components/motion";
import { ComoFunciona } from "@/pages/ComoFunciona";
import { BlockBoundary, BlockError, monthLabel } from "@/pages/Uso";
import { go } from "@/routes";
import { tint } from "@/theme/accents";
import { useThemeState } from "@/theme/theme-context";
import { Ajuda } from "@/components/Ajuda";

type Load = { kind: "loading" } | { kind: "error"; message: string } | { kind: "ready"; data: InicioData };

const fmt = (n: number) => n.toLocaleString("pt-BR");
const ROTAS = [
  { key: "numero", label: "número" },
  { key: "simples", label: "simples" },
  { key: "forte", label: "forte" },
] as const;
const VAZIO = "Nenhuma pergunta neste mês. Abra o chat para fazer a primeira.";

/**
 * A tela inicial do colaborador e do gestor: o limite na rota forte e os turnos por rota (S1) e, para o
 * gestor, a reserva do setor e quem precisa dele (S2). Tudo como veio do `switch`, sem conta nem filtro.
 */
export function Inicio({ perfil }: { perfil: Perfil }) {
  const { mode } = useThemeState();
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
  const gestor = perfil === "gestor";
  const setor = load.kind === "ready" ? load.data.setor : null;

  return (
    <>
      <Flex justify="space-between" align="flex-end" wrap gap={12} style={{ margin: "4px 0 20px" }}>
        <div>
          <Flex align="center" gap={6}>
            <Typography.Title level={2} style={{ margin: 0, fontWeight: 700 }}>
              Início
            </Typography.Title>
            <Ajuda chave="inicio" />
          </Flex>
          <Typography.Text type="secondary">{month ? `${month}, mês corrente` : "Mês corrente"}</Typography.Text>
        </div>
        <Flex gap={8} wrap>
          {gestor && (
            <Button icon={<SlidersOutlined />} onClick={() => go("limites")}>
              Ir para Limites
            </Button>
          )}
          <Button type="primary" icon={<MessageOutlined />} onClick={() => go("chat")}>
            Abrir o chat
          </Button>
        </Flex>
      </Flex>

      {load.kind === "error" ? (
        <BlockError message={load.message} onRetry={fetchInicio} />
      ) : (
        <Row gutter={[16, 16]}>
          {gestor && (
            <Col xs={24} lg={12}>
              <Bloco title={setor ? `Reserva do ${setor.nome}` : "Reserva do setor"} icon={<WalletOutlined />} focal ready={load.kind === "ready"} id="inicio-reserva">
                {load.kind === "loading" || !setor ? (
                  <Skeleton active title={{ width: "40%" }} paragraph={{ rows: 1, width: ["70%"] }} />
                ) : (
                  <BlockBoundary onRetry={fetchInicio}>
                    <Reserva setor={setor} />
                  </BlockBoundary>
                )}
              </Bloco>
            </Col>
          )}
          <Col xs={24} lg={12}>
            <Bloco title="Seu limite na rota forte" icon={<RocketOutlined />} focal={!gestor} index={gestor ? 1 : 0} ready={load.kind === "ready"}>
              {load.kind === "loading" ? (
                <Skeleton active title={{ width: "40%" }} paragraph={{ rows: 2, width: ["100%", "60%"] }} />
              ) : (
                <BlockBoundary onRetry={fetchInicio}>
                  <Limite conta={load.data.conta} onAccent={!gestor && mode === "dark"} semTeto={gestor && !!setor?.aviso_teto} />
                </BlockBoundary>
              )}
            </Bloco>
          </Col>
          {gestor && (
            <>
              <Col xs={24} lg={12}>
                <Lista
                  title="Passaram de 80%"
                  icon={<WarningOutlined />}
                  index={2}
                  id="inicio-acima-80"
                  pessoas={load.kind === "ready" && setor ? setor.acima_80 : null}
                  estado="aviso"
                  vazio="Ninguém passou de 80% neste mês."
                  onRetry={fetchInicio}
                />
              </Col>
              <Col xs={24} lg={12}>
                <Lista
                  title="Bloqueados"
                  icon={<StopOutlined />}
                  index={3}
                  id="inicio-bloqueados"
                  pessoas={load.kind === "ready" && setor ? setor.bloqueados : null}
                  estado="bloqueio"
                  vazio="Ninguém está bloqueado."
                  onRetry={fetchInicio}
                />
              </Col>
              {setor && setor.sem_limite.length > 0 && (
                <Col xs={24} lg={12}>
                  <Lista
                    title="Sem limite definido"
                    icon={<QuestionCircleOutlined />}
                    index={4}
                    id="inicio-sem-limite"
                    pessoas={setor.sem_limite}
                    estado="sem_limite"
                    vazio=""
                    onRetry={fetchInicio}
                  />
                </Col>
              )}
            </>
          )}
          <Col xs={24} lg={gestor && !(setor && setor.sem_limite.length > 0) ? 24 : 12}>
            <Bloco title="Suas perguntas no mês, por rota" icon={<BarChartOutlined />} index={gestor ? 5 : 1} ready={load.kind === "ready"}>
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
      {/* "Como funciona" sai do menu do gestor e do colaborador e fica aqui, recolhido, com o mesmo conteúdo da página (critério 49). */}
      <Collapse
        style={{ marginTop: 24 }}
        items={[{ key: "como-funciona", label: <Flex gap={8} align="center"><NodeIndexOutlined /> Como funciona</Flex>, children: <ComoFunciona embutido /> }]}
      />
    </>
  );
}

// O cartão focal é amarelo no escuro, como em "Uso"; o texto nele é on-accent.
function Bloco({ title, icon, focal, index = 0, ready, id, children }: { title: string; icon: ReactNode; focal?: boolean; index?: number; ready: boolean; id?: string; children: ReactNode }) {
  const { token } = theme.useToken();
  const { mode } = useThemeState();
  const yellow = focal && mode === "dark" && ready;
  return (
    <Reveal index={index}>
      <Card
        id={id}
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

// Gestor de setor sem teto: a reserva já mostra a frase do teto, então o limite não a repete.
function Limite({ conta, onAccent, semTeto }: { conta: Conta; onAccent: boolean; semTeto: boolean }) {
  const { token } = theme.useToken();
  const tons = useFaixaCor(conta.faixa, onAccent);
  const fg = onAccent ? token.colorTextLightSolid : undefined;

  if (conta.estado === "sem_limite" || conta.percentual === null) {
    return (
      <Flex vertical gap={8} id="inicio-limite" data-estado={conta.estado}>
        <Typography.Text strong style={{ fontSize: 18, color: fg }}>
          {semTeto ? "Seu limite depende do teto do setor." : conta.mensagem}
        </Typography.Text>
      </Flex>
    );
  }

  const bloqueio = conta.estado === "bloqueio";
  const aviso = conta.estado === "aviso";
  const frase = bloqueio ? conta.mensagem : aviso ? conta.aviso : null;
  return (
    <Flex vertical gap={10} id="inicio-limite" data-estado={conta.estado}>
      <Flex align="center" gap={12} wrap>
        <Typography.Text style={{ fontSize: 30, fontWeight: 700, lineHeight: 1.27, color: fg }}>
          <CountUp value={conta.percentual} format={(n) => `${Math.round(n)}%`} />
        </Typography.Text>
        <FaixaTag faixa={conta.faixa} sobreAmarelo={onAccent} />
      </Flex>
      <Progress
        percent={Math.min(conta.percentual, 100)}
        showInfo={false}
        status={bloqueio ? "exception" : "normal"}
        strokeColor={tons?.cor}
        railColor={onAccent ? tint(token.colorTextLightSolid, 0.15) : undefined}
        aria-label={`${conta.percentual}% do limite mensal na rota forte`}
      />
      <Typography.Text className="tabular" style={{ color: fg }} id="inicio-conta-texto">
        {conta.texto}
      </Typography.Text>
      {frase && (
        <Typography.Text strong style={{ color: fg ?? tons?.cor }} role="status">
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

function Numero({ label, value, onAccent, focal }: { label: string; value: number | null; onAccent: boolean; focal?: boolean }) {
  const { token } = theme.useToken();
  return (
    <Flex vertical gap={2}>
      <Typography.Text style={{ fontSize: 13, color: onAccent ? tint(token.colorTextLightSolid, 0.75) : token.colorTextSecondary }}>{label}</Typography.Text>
      <Typography.Text style={{ fontSize: focal ? 30 : 20, fontWeight: focal ? 700 : 600, lineHeight: 1.27, color: onAccent ? token.colorTextLightSolid : undefined }}>
        {value === null ? "—" : <CountUp value={value} format={(n) => fmt(Math.round(n))} />}
        <span style={{ fontSize: focal ? 16 : 14, fontWeight: 500 }}> tokens</span>
      </Typography.Text>
    </Flex>
  );
}

// A reserva é o focal do gestor: o cartão amarelo no escuro. Sem teto, a frase do `switch` fica no lugar do número (critério 23).
function Reserva({ setor }: { setor: SetorInicio }) {
  const { token } = theme.useToken();
  const { mode } = useThemeState();
  const onAccent = mode === "dark";
  if (setor.aviso_teto) {
    return (
      <Typography.Text strong style={{ display: "block", fontSize: 18, color: onAccent ? token.colorTextLightSolid : undefined }} id="inicio-aviso-teto">
        {setor.aviso_teto}
      </Typography.Text>
    );
  }
  return (
    <Flex gap={32} wrap align="flex-end" className="tabular">
      <Numero label="Reserva" value={setor.reserva} onAccent={onAccent} focal />
      <Numero label="Teto do mês" value={setor.teto} onAccent={onAccent} />
      <Numero label="Distribuído" value={setor.distribuido} onAccent={onAccent} />
    </Flex>
  );
}

type EstadoLista = "aviso" | "bloqueio" | "sem_limite";

function Lista({
  title,
  icon,
  index,
  id,
  pessoas,
  estado,
  vazio,
  onRetry,
}: {
  title: string;
  icon: ReactNode;
  index: number;
  id: string;
  pessoas: PessoaInicio[] | null;
  estado: EstadoLista;
  vazio: string;
  onRetry: () => void;
}) {
  const { token } = theme.useToken();
  return (
    <Bloco title={title} icon={icon} index={index} ready={pessoas !== null} id={id}>
      {pessoas === null ? (
        <Skeleton active title={false} paragraph={{ rows: 2, width: ["90%", "70%"] }} />
      ) : (
        <BlockBoundary onRetry={onRetry}>
          {pessoas.length === 0 ? (
            <Empty image={<CheckCircleOutlined style={{ fontSize: 40, color: token.colorTextTertiary }} />} styles={{ image: { height: "auto" } }} description={vazio} />
          ) : (
            <Flex vertical gap={8} role="list">
              {pessoas.map((pessoa) => (
                <Linha key={pessoa.email} pessoa={pessoa} estado={estado} />
              ))}
            </Flex>
          )}
        </BlockBoundary>
      )}
    </Bloco>
  );
}

const TAG: Record<EstadoLista, { color: string; icon: ReactNode; label: string }> = {
  aviso: { color: "warning", icon: <WarningOutlined />, label: "acima de 80%" },
  bloqueio: { color: "error", icon: <StopOutlined />, label: "bloqueado" },
  sem_limite: { color: "default", icon: <QuestionCircleOutlined />, label: "sem limite" },
};

function Linha({ pessoa, estado }: { pessoa: PessoaInicio; estado: EstadoLista }) {
  const { token } = theme.useToken();
  const tag = TAG[estado];
  return (
    <Flex
      role="listitem"
      align="center"
      justify="space-between"
      gap={12}
      wrap
      data-email={pessoa.email}
      style={{ padding: "10px 14px", borderRadius: 12, background: token.colorFillTertiary }}
    >
      <Flex align="center" gap={8} style={{ minWidth: 0 }}>
        <UserOutlined style={{ color: token.colorTextTertiary }} />
        <Typography.Text strong>{pessoa.nome}</Typography.Text>
        {pessoa.voce && (
          <Tag variant="outlined" style={{ margin: 0, borderRadius: 999 }}>
            você
          </Tag>
        )}
      </Flex>
      <Flex align="center" gap={8} wrap>
        <Typography.Text className="tabular" type="secondary">
          {pessoa.texto}
        </Typography.Text>
        {estado === "sem_limite" ? (
          <Tag variant="filled" color={tag.color} icon={tag.icon} style={{ margin: 0, borderRadius: 999 }}>
            {tag.label}
          </Tag>
        ) : (
          <FaixaTag faixa={pessoa.faixa} />
        )}
      </Flex>
    </Flex>
  );
}
