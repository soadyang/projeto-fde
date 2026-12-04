import { FileSearchOutlined, LockOutlined, MessageOutlined, PaperClipOutlined, ProfileOutlined, ReloadOutlined, StopOutlined } from "@ant-design/icons";
import { Button, Card, Col, Empty, Flex, Grid, Row, Skeleton, Table, Tag, Typography, theme, type TableColumnsType } from "antd";
import { useCallback, useEffect, useState, type ReactNode } from "react";
import { api, ApiError, type Cotacao, type Registro, type Registros as RegistrosData, type Sessao, type TipoRegistro } from "@/api";
import { CountUp, Reveal } from "@/components/motion";
import { RotaTag, when } from "@/components/Turno";
import { go } from "@/routes";
import { tint } from "@/theme/accents";
import { palette } from "@/theme/antd-theme";
import { useThemeState } from "@/theme/theme-context";
import { BlockBoundary, BlockError, Dinheiro, monthLabel } from "@/pages/Uso";

// Frases do plano (critérios 8, 9 e 13, A3): a banca lê estas.
const SEM_TEXTO = "O texto das conversas não entra no registro.";
const VAZIO = "Nenhum registro neste mês.";
const VAZIO_PASSO_CHAT = "Os registros aparecem aqui depois da primeira pergunta no chat.";
const VAZIO_PASSO_ADMIN = "Os registros aparecem aqui quando alguém usar o chat.";
const NADA = "—";
const POR_PAGINA = 20;
const fmt = (n: number) => Math.round(n).toLocaleString("pt-BR");

type Pessoa = Sessao["pessoa"];
type Load = { kind: "loading" } | { kind: "error"; message: string } | { kind: "ready"; data: RegistrosData };
type Tom = "amber" | "orange" | "slate";

// O tipo é um Tag com ícone em tom de categoria; o turno fica neutro (DESIGN.md, tons de categoria).
const TIPO: Record<TipoRegistro, { contagem: string; icon: ReactNode; tom: Tom | null }> = {
  turn: { contagem: "Turnos", icon: <MessageOutlined />, tom: null },
  blocked_by_limit: { contagem: "Bloqueados por limite", icon: <LockOutlined />, tom: "amber" },
  access_denied: { contagem: "Entradas recusadas", icon: <StopOutlined />, tom: "orange" },
  attachment_rejected: { contagem: "Anexos recusados", icon: <PaperClipOutlined />, tom: "slate" },
};
const ORDEM: TipoRegistro[] = ["turn", "blocked_by_limit", "access_denied", "attachment_rejected"];

function useTom(tom: Tom | null) {
  const { mode } = useThemeState();
  if (tom === null) return undefined;
  const color = mode === "dark" ? { amber: palette.accent, orange: palette.accent2, slate: palette.tone.dark.slate }[tom] : palette.tone.light[tom];
  return { color, background: tint(color, 0.16) };
}

function alcance(pessoa: Pessoa) {
  if (pessoa.perfil === "admin") return "Registros da empresa";
  if (pessoa.perfil === "gestor") return `Registros do setor ${pessoa.setor ?? ""}`.trim();
  return "Seus registros";
}

// ---------------------------------------------------------------- contagens (elemento focal)
function Contagem({ tipo, value, focal, index }: { tipo: TipoRegistro; value: number; focal: boolean; index: number }) {
  const { token } = theme.useToken();
  const { mode } = useThemeState();
  const tom = useTom(TIPO[tipo].tom);
  // No escuro, "Turnos" é o cartão amarelo com texto on-accent; no claro, é o maior número da tela.
  const yellow = focal && mode === "dark";
  const fg = yellow ? token.colorTextLightSolid : undefined;
  return (
    <Reveal index={index}>
      <Card style={{ height: "100%", background: yellow ? token.colorPrimary : undefined, border: yellow ? "none" : undefined }} styles={{ body: { padding: 20 } }}>
        <Flex vertical gap={8}>
          <Flex align="center" gap={8}>
            <span
              aria-hidden
              style={{
                display: "inline-flex",
                alignItems: "center",
                justifyContent: "center",
                width: 28,
                height: 28,
                flexShrink: 0,
                borderRadius: token.borderRadiusSM,
                ...(yellow ? { background: tint(token.colorTextLightSolid, 0.12), color: token.colorTextLightSolid } : (tom ?? { background: token.colorFillSecondary, color: token.colorText })),
              }}
            >
              {TIPO[tipo].icon}
            </span>
            <Typography.Text style={{ fontWeight: 500, color: fg ?? token.colorTextSecondary }}>{TIPO[tipo].contagem}</Typography.Text>
          </Flex>
          <Typography.Text style={{ display: "block", fontSize: focal ? 30 : 24, fontWeight: 700, lineHeight: 1.27, color: fg }}>
            <CountUp value={value} format={fmt} />
          </Typography.Text>
        </Flex>
      </Card>
    </Reveal>
  );
}

function Contagens({ load, onRetry }: { load: Load; onRetry: () => void }) {
  if (load.kind === "error") {
    return (
      <Card styles={{ body: { padding: 20 } }}>
        <BlockError message={load.message} onRetry={onRetry} />
      </Card>
    );
  }
  return (
    <Row gutter={[16, 16]}>
      {ORDEM.map((tipo, index) => (
        <Col xs={12} lg={6} key={tipo}>
          {load.kind === "loading" ? (
            <Card style={{ height: "100%" }} styles={{ body: { padding: 20 } }}>
              <Skeleton active title={{ width: "70%" }} paragraph={{ rows: 1, width: "35%" }} />
            </Card>
          ) : (
            <Contagem tipo={tipo} value={load.data.summary[tipo]} focal={tipo === "turn"} index={index} />
          )}
        </Col>
      ))}
    </Row>
  );
}

// ---------------------------------------------------------------- lista
function TipoTag({ registro }: { registro: Registro }) {
  const tom = useTom(TIPO[registro.event_type]?.tom ?? null);
  return (
    <Tag variant="filled" icon={TIPO[registro.event_type]?.icon} style={{ margin: 0, borderRadius: 999, fontWeight: 500, ...tom }}>
      {registro.event_label}
    </Tag>
  );
}

const turno = (r: Registro) => r.event_type === "turn";

// Cada campo de um registro, desenhado de um jeito só para a tabela e para a linha aberta em 390 px.
const CAMPO: Record<string, { titulo: string; draw: (r: Registro, cotacao: Cotacao) => ReactNode }> = {
  quem: {
    titulo: "Quem",
    draw: (r) => (
      <Flex vertical style={{ minWidth: 0 }}>
        <span>{r.name}</span>
        <Typography.Text type="secondary" style={{ fontSize: 12, overflowWrap: "anywhere" }}>
          {r.email}
        </Typography.Text>
      </Flex>
    ),
  },
  setor: { titulo: "Setor", draw: (r) => r.sector },
  rota: { titulo: "Rota", draw: (r) => (r.route ? <RotaTag rota={r.route} motivo="" leitura /> : NADA) },
  motivo: { titulo: "Motivo", draw: (r) => r.route_reason || NADA },
  modelo: { titulo: "Modelo", draw: (r) => (r.model_id ? <Typography.Text code>{r.model_id}</Typography.Text> : NADA) },
  tokens: { titulo: "Tokens", draw: (r) => (turno(r) ? <span className="tabular">{r.tokens_label}</span> : NADA) },
};

function Lista({ data, pessoa }: { data: RegistrosData; pessoa: Pessoa }) {
  const screens = Grid.useBreakpoint();
  const mobile = !screens.md;
  const [page, setPage] = useState(1);
  const cotacao = data.cotacao;

  // P4: o colaborador não vê "Quem" nem "Setor"; o gestor não vê "Setor".
  const campos = ["quem", "setor", "rota", "motivo", "modelo", "tokens"].filter(
    (key) => !(key === "quem" && pessoa.perfil === "colaborador") && !(key === "setor" && pessoa.perfil !== "admin"),
  );

  const quando = { title: "Quando", key: "quando", render: (_: unknown, r: Registro) => <span className="tabular" style={{ whiteSpace: "nowrap" }}>{when(r.created_at)}</span> };
  const tipo = { title: "Tipo", key: "tipo", render: (_: unknown, r: Registro) => <TipoTag registro={r} /> };
  const custo = {
    title: "Custo",
    key: "custo",
    align: "right" as const,
    // Em tela larga o custo fica preso à direita: a tabela rola por dentro do cartão sem esconder o valor.
    ...(mobile ? {} : { width: 200, fixed: "right" as const }),
    render: (_: unknown, r: Registro) => (turno(r) ? <Dinheiro custo={r} cotacao={cotacao} /> : NADA),
  };
  const meio = campos.map((key) => ({ title: CAMPO[key].titulo, key, render: (_: unknown, r: Registro) => CAMPO[key].draw(r, cotacao) }));
  // Em 390 px ficam quando, tipo e custo; o resto abre na linha, pelo botão de expandir, que o toque e o Tab alcançam.
  const columns: TableColumnsType<Registro> = mobile ? [quando, tipo, custo] : [quando, ...meio.slice(0, campos.indexOf("rota")), tipo, ...meio.slice(campos.indexOf("rota")), custo];

  return (
    <Table<Registro>
      size="small"
      rowKey="id"
      dataSource={data.events}
      columns={columns}
      scroll={mobile ? undefined : { x: pessoa.perfil === "admin" ? 1100 : 960 }}
      expandable={
        mobile
          ? {
              expandedRowRender: (r) => (
                <Flex vertical gap={8}>
                  {campos.map((key) => (
                    <Flex key={key} justify="space-between" align="flex-start" gap={12}>
                      <Typography.Text type="secondary" style={{ whiteSpace: "nowrap" }}>
                        {CAMPO[key].titulo}:
                      </Typography.Text>
                      <span style={{ textAlign: "right", minWidth: 0 }}>{CAMPO[key].draw(r, cotacao)}</span>
                    </Flex>
                  ))}
                </Flex>
              ),
            }
          : undefined
      }
      pagination={{
        current: page,
        pageSize: POR_PAGINA,
        showSizeChanger: false,
        onChange: setPage,
        showTotal: (total) => `${total} ${total === 1 ? "registro" : "registros"}`,
      }}
    />
  );
}

function Vazio({ pessoa }: { pessoa: Pessoa }) {
  const admin = pessoa.perfil === "admin";
  return (
    <Empty image={<FileSearchOutlined style={{ fontSize: 32 }} />} description={
      <Flex vertical gap={4}>
        <Typography.Text strong>{VAZIO}</Typography.Text>
        <Typography.Text type="secondary">{admin ? VAZIO_PASSO_ADMIN : VAZIO_PASSO_CHAT}</Typography.Text>
      </Flex>
    }>
      {!admin && (
        <Button type="primary" icon={<MessageOutlined />} onClick={() => go("chat")}>
          Ir para o chat
        </Button>
      )}
    </Empty>
  );
}

function ListaSkeleton() {
  return (
    <Flex vertical gap={14} aria-busy="true" style={{ padding: 20 }}>
      <Skeleton.Input active block size="small" />
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <Skeleton key={i} active title={false} paragraph={{ rows: 1, width: "100%" }} />
      ))}
    </Flex>
  );
}

function ListaBloco({ load, pessoa, onRetry }: { load: Load; pessoa: Pessoa; onRetry: () => void }) {
  return (
    <Reveal index={4}>
      <Card
        title={
          <Flex align="center" gap={8}>
            <ProfileOutlined />
            <span>Registros do mês</span>
          </Flex>
        }
        styles={{ body: { padding: load.kind === "ready" && !load.data.empty ? 0 : 20 } }}
      >
        {load.kind === "loading" && <ListaSkeleton />}
        {load.kind === "error" && <BlockError message={load.message} onRetry={onRetry} />}
        {load.kind === "ready" && (
          <BlockBoundary onRetry={onRetry}>{load.data.empty ? <Vazio pessoa={pessoa} /> : <Lista data={load.data} pessoa={pessoa} />}</BlockBoundary>
        )}
      </Card>
    </Reveal>
  );
}

// ---------------------------------------------------------------- página
export function Registros({ pessoa }: { pessoa: Pessoa }) {
  const [load, setLoad] = useState<Load>({ kind: "loading" });
  const fetchRegistros = useCallback(() => {
    setLoad({ kind: "loading" });
    api
      .registros()
      .then((data) => setLoad({ kind: "ready", data }))
      .catch((failure: unknown) => setLoad({ kind: "error", message: failure instanceof ApiError ? failure.message : "" }));
  }, []);
  useEffect(fetchRegistros, [fetchRegistros]);

  const month = load.kind === "ready" ? monthLabel(load.data.month) : null;

  return (
    <>
      <Flex justify="space-between" align="flex-end" wrap gap={12} style={{ margin: "4px 0 20px" }}>
        <Flex vertical gap={2}>
          <Typography.Title level={2} style={{ margin: 0, fontWeight: 700 }}>
            Registros
          </Typography.Title>
          <Typography.Text type="secondary">
            {month ? `${month}, mês corrente` : "Mês corrente"} · {alcance(pessoa)}
          </Typography.Text>
          <Typography.Text type="secondary">{SEM_TEXTO}</Typography.Text>
        </Flex>
        <Button icon={<ReloadOutlined />} onClick={fetchRegistros} loading={load.kind === "loading"}>
          Atualizar
        </Button>
      </Flex>

      <Flex vertical gap={16}>
        <BlockBoundary onRetry={fetchRegistros}>
          <Contagens load={load} onRetry={fetchRegistros} />
        </BlockBoundary>
        <ListaBloco load={load} pessoa={pessoa} onRetry={fetchRegistros} />
      </Flex>
    </>
  );
}
