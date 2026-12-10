import { MessageOutlined, ReloadOutlined, TrophyOutlined } from "@ant-design/icons";
import { Avatar, Badge, Button, Card, Empty, Flex, Grid, Skeleton, Table, Tag, Typography, theme, type TableColumnsType } from "antd";
import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError, ranking, type LinhaRanking, type Ranking as RankingData, type Rota, type Sessao } from "@/api";
import { Ajuda } from "@/components/Ajuda";
import { MesSelect } from "@/components/Mes";
import { Reveal } from "@/components/motion";
import { ROTA } from "@/components/Turno";
import { BlockBoundary, BlockError } from "@/pages/Uso";
import { useChartTheme } from "@/theme/chart-theme";

// Frases do plano (critério 43).
const VAZIO = "Nenhum turno neste mês.";
const ROTAS: Rota[] = ["numero", "simples", "forte"];
// Acima de dez linhas a lista rola dentro do bloco (critério 45).
const LINHAS_VISIVEIS = 10;
const ALTURA_LINHA = 64;

type Pessoa = Sessao["pessoa"];
type Load = { kind: "loading" } | { kind: "error"; message: string } | { kind: "ready"; data: RankingData };

function iniciais(nome: string) {
  const partes = nome.trim().split(/\s+/);
  return ((partes[0]?.[0] ?? "") + (partes.length > 1 ? partes[partes.length - 1][0] : "")).toUpperCase();
}

function alcance(pessoa: Pessoa) {
  if (pessoa.perfil === "admin") return "Turnos da empresa";
  if (pessoa.perfil === "gestor") return `Turnos do setor ${pessoa.setor ?? ""}`.trim();
  return "Seus turnos";
}

/** Os turnos por rota, com o ícone e a cor que a rota tem no chat (critério 42). */
function Rotas({ rotas }: { rotas: LinhaRanking["rotas"] }) {
  const c = useChartTheme();
  const { token } = theme.useToken();
  return (
    <Flex gap={6} wrap>
      {ROTAS.map((rota) => (
        <Tag
          key={rota}
          variant="filled"
          icon={ROTA[rota].icon}
          aria-label={`${ROTA[rota].label}: ${rotas[rota]}`}
          style={{
            margin: 0,
            borderRadius: 999,
            fontWeight: 600,
            ...(rota === "forte" ? { background: c.rotas.forte, color: token.colorTextLightSolid } : {}),
          }}
        >
          <span className="tabular">{rotas[rota]}</span>
        </Tag>
      ))}
    </Flex>
  );
}

function Motivos({ linha }: { linha: LinhaRanking }) {
  return (
    <Flex vertical gap={6} style={{ padding: "4px 0" }}>
      <Typography.Text type="secondary" style={{ fontSize: 12 }}>
        Motivos da escolha da rota
      </Typography.Text>
      {linha.motivos.map((m) => (
        <Flex key={`${m.rota}-${m.motivo}`} justify="space-between" align="center" gap={12}>
          <Flex align="center" gap={8} style={{ minWidth: 0 }}>
            <span aria-hidden>{ROTA[m.rota].icon}</span>
            <Typography.Text>{m.motivo || "sem motivo gravado"}</Typography.Text>
            <Typography.Text type="secondary" style={{ fontSize: 12 }}>
              rota {m.rota_nome}
            </Typography.Text>
          </Flex>
          <Typography.Text strong className="tabular">
            {m.total}
          </Typography.Text>
        </Flex>
      ))}
    </Flex>
  );
}

function Lista({ data }: { data: RankingData }) {
  const { token } = theme.useToken();
  // No celular a página já rola: a lista não abre uma segunda rolagem dentro dela.
  const largo = Grid.useBreakpoint().md;
  const columns: TableColumnsType<LinhaRanking> = [
    {
      key: "posicao",
      title: "#",
      width: 56,
      render: (_, l) =>
        l.posicao === null ? null : (
          <Badge
            count={l.posicao}
            showZero
            color={l.posicao <= 3 ? token.colorPrimary : token.colorFillSecondary}
            style={{ color: l.posicao <= 3 ? token.colorTextLightSolid : token.colorText, boxShadow: "none", fontWeight: 700 }}
          />
        ),
    },
    {
      key: "pessoa",
      title: "Pessoa",
      render: (_, l) => (
        <Flex align="center" gap={10} style={{ minWidth: 0 }}>
          <Avatar style={{ flexShrink: 0, background: token.colorFillSecondary, color: token.colorText, fontWeight: 600 }}>{iniciais(l.pessoa.nome)}</Avatar>
          <Flex vertical style={{ minWidth: 0 }}>
            <Typography.Text strong ellipsis={largo ? true : undefined}>
              {l.pessoa.nome}
            </Typography.Text>
            <Typography.Text type="secondary" style={{ fontSize: 12 }} ellipsis>
              {l.setor ?? l.pessoa.email}
            </Typography.Text>
          </Flex>
        </Flex>
      ),
    },
    {
      key: "total",
      title: "Turnos",
      align: "right",
      width: 90,
      render: (_, l) => (
        <Typography.Text strong className="tabular" style={{ fontSize: 16 }}>
          {l.total}
        </Typography.Text>
      ),
    },
    { key: "rotas", title: "Por rota", width: 220, responsive: ["md"], render: (_, l) => <Rotas rotas={l.rotas} /> },
  ];
  return (
    <Table<LinhaRanking>
      rowKey={(l) => l.pessoa.email}
      // O colaborador recebe só a linha dele, sem posição: a coluna "#" sai.
      columns={data.linhas.some((l) => l.posicao !== null) ? columns : columns.filter((col) => col.key !== "posicao")}
      dataSource={data.linhas}
      pagination={false}
      size="middle"
      scroll={largo && data.linhas.length > LINHAS_VISIVEIS ? { y: LINHAS_VISIVEIS * ALTURA_LINHA } : undefined}
      expandable={{
        expandedRowRender: (l) => (
          <Flex vertical gap={12}>
            <Flex className="so-celular">
              <Rotas rotas={l.rotas} />
            </Flex>
            <Motivos linha={l} />
          </Flex>
        ),
        expandRowByClick: true,
      }}
    />
  );
}

function ListaSkeleton() {
  return (
    <Flex vertical gap={14} aria-busy="true" style={{ padding: 20 }}>
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <Flex key={i} align="center" gap={12}>
          <Skeleton.Avatar active size="small" />
          <Skeleton.Avatar active />
          <Skeleton active title={false} paragraph={{ rows: 1, width: "100%" }} style={{ flex: 1 }} />
        </Flex>
      ))}
    </Flex>
  );
}

/** "Uso", aba "Ranking" (S5, critérios 42 a 45): quem fez mais turnos no mês, por rota e por motivo. */
export function Ranking({ pessoa }: { pessoa: Pessoa }) {
  const [load, setLoad] = useState<Load>({ kind: "loading" });
  const [mes, setMes] = useState<string | null>(null);
  const [meses, setMeses] = useState<RankingData["meses"]>([]);
  const pedido = useRef(0);
  const buscar = useCallback(() => {
    const meu = ++pedido.current;
    setLoad({ kind: "loading" });
    ranking(mes)
      .then((data) => {
        if (meu !== pedido.current) return;
        setLoad({ kind: "ready", data });
        setMeses(data.meses);
      })
      .catch((failure: unknown) => meu === pedido.current && setLoad({ kind: "error", message: failure instanceof ApiError ? failure.message : "" }));
  }, [mes]);
  useEffect(buscar, [buscar]);

  const titulo = load.kind === "ready" ? load.data.mes_titulo : (meses.find((m) => m.valor === mes)?.label ?? "Mês corrente");

  return (
    <>
      <Flex justify="space-between" align="flex-end" wrap gap={12} style={{ margin: "4px 0 20px" }}>
        <Flex vertical gap={2}>
          <Flex align="center" gap={6}>
            <Typography.Title level={2} style={{ margin: 0, fontWeight: 700 }}>
              Ranking
            </Typography.Title>
            <Ajuda chave="ranking" />
          </Flex>
          <Typography.Text type="secondary">
            {titulo} · {alcance(pessoa)}
          </Typography.Text>
          <Typography.Text type="secondary">O motivo é o que o registro grava; o texto das conversas não entra.</Typography.Text>
        </Flex>
        <Flex gap={12} align="center" wrap>
          <MesSelect meses={meses} valor={mes ?? meses[0]?.valor ?? null} onChange={setMes} disabled={load.kind === "loading"} />
          <Button icon={<ReloadOutlined />} onClick={buscar} loading={load.kind === "loading"}>
            Atualizar
          </Button>
        </Flex>
      </Flex>

      <Reveal index={0}>
        <Card
          title={
            <Flex align="center" gap={8}>
              <TrophyOutlined />
              <span>Quem mais usou no mês</span>
            </Flex>
          }
          styles={{ body: { padding: 0 } }}
        >
          {load.kind === "loading" && <ListaSkeleton />}
          {load.kind === "error" && (
            <div style={{ padding: 20 }}>
              <BlockError message={load.message} onRetry={buscar} />
            </div>
          )}
          {load.kind === "ready" && (
            <BlockBoundary onRetry={buscar}>
              {load.data.vazio ? (
                <div style={{ padding: 20 }}>
                  <Empty image={<MessageOutlined style={{ fontSize: 32 }} />} styles={{ image: { height: "auto" } }} description={<Typography.Text strong>{VAZIO}</Typography.Text>} />
                </div>
              ) : (
                <Lista data={load.data} />
              )}
            </BlockBoundary>
          )}
        </Card>
      </Reveal>
    </>
  );
}
