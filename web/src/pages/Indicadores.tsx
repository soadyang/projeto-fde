import {
  AimOutlined,
  CheckCircleOutlined,
  CloseCircleOutlined,
  DashboardOutlined,
  DollarOutlined,
  ExperimentOutlined,
  SafetyCertificateOutlined,
  TeamOutlined,
  UserOutlined,
} from "@ant-design/icons";
import { Alert, Card, Col, Descriptions, Flex, Progress, Row, Skeleton, Tag, Tooltip, Typography, theme } from "antd";
import { useCallback, useEffect, useLayoutEffect, useRef, useState, type ReactNode, type RefObject } from "react";
import { api, ApiError, type Cotacao, type Indicador, type Indicadores as Painel } from "@/api";
import { PessoaAvatar } from "@/components/PessoaAvatar";
import { moeda } from "@/components/Moeda";
import { Reveal } from "@/components/motion";
import { BlockError } from "@/pages/Uso";
import { tint } from "@/theme/accents";
import { useThemeState } from "@/theme/theme-context";
import { Ajuda } from "@/components/Ajuda";
import type { PainelComExemplo } from "@/api";
import { IndicadoresNoTempo } from "@/components/IndicadoresNoTempo";

type Load = { kind: "loading" } | { kind: "error"; message: string } | { kind: "ready"; data: Painel };

const ICON: Record<Indicador["id"], ReactNode> = {
  custo_conjunto: <DollarOutlined />,
  custo_turno: <DashboardOutlined />,
  custo_pessoa: <UserOutlined />,
  pessoas_ativas: <TeamOutlined />,
  rotas_certas: <ExperimentOutlined />,
  protecao: <SafetyCertificateOutlined />,
};

function monthLabel(month: string) {
  const [year, m] = month.split("-").map(Number);
  const name = new Date(year, m - 1, 1).toLocaleDateString("pt-BR", { month: "long" });
  return `${name.charAt(0).toUpperCase()}${name.slice(1)} de ${year}`;
}

// ---------------------------------------------------------------- peças do cartão
function Estado({ card, onAccent }: { card: Indicador; onAccent: boolean }) {
  const { token } = theme.useToken();
  if (card.estado === null) return null;
  const ok = card.atingida === true;
  // No cartão amarelo a pílula é tinta de on-accent com texto on-accent (DESIGN.md, KPI); o ícone diz o estado.
  const accentStyle = onAccent ? { background: tint(token.colorTextLightSolid, 0.12), color: token.colorTextLightSolid, border: "none" } : null;
  return (
    <Tag color={ok ? "success" : "error"} variant="filled" icon={ok ? <CheckCircleOutlined /> : <CloseCircleOutlined />} style={{ margin: 0, borderRadius: 999, ...accentStyle }}>
      {card.estado}
    </Tag>
  );
}

function Medido({ card, naoMedido, cotacao, onAccent }: { card: Indicador; naoMedido: string; cotacao: Cotacao; onAccent: boolean }) {
  const { token } = theme.useToken();
  const fg = onAccent ? token.colorTextLightSolid : undefined;
  if (card.medido === null) {
    return (
      <Typography.Text strong style={{ display: "block", fontSize: 20, color: fg ?? token.colorTextSecondary }} data-testid={`${card.id}-nao-medido`}>
        {naoMedido}
      </Typography.Text>
    );
  }
  const { principal, nota } = moeda(card.medido, card.medido_brl_label, cotacao);
  return (
    <div>
      <Typography.Text className="tabular" style={{ display: "block", fontSize: 30, fontWeight: 700, lineHeight: 1.27, color: fg }} data-testid={`${card.id}-medido`}>
        {principal}
      </Typography.Text>
      {nota && (
        <Typography.Text style={{ display: "block", fontSize: 12, color: onAccent ? tint(token.colorTextLightSolid, 0.75) : token.colorTextSecondary }}>
          {nota}
        </Typography.Text>
      )}
      {card.detalhe && <Typography.Text style={{ display: "block", marginTop: 4, color: onAccent ? tint(token.colorTextLightSolid, 0.8) : token.colorTextSecondary }}>{card.detalhe}</Typography.Text>}
    </div>
  );
}

function Barra({ card, onAccent }: { card: Indicador; onAccent: boolean }) {
  const { token } = theme.useToken();
  if (!card.barra) return null;
  return (
    <div>
      <Progress
        percent={Math.min(card.barra.percent, 100)}
        showInfo={false}
        strokeColor={onAccent ? token.colorTextLightSolid : card.atingida === false ? token.colorError : token.colorSuccess}
        railColor={onAccent ? tint(token.colorTextLightSolid, 0.15) : undefined}
        aria-label={card.barra.rotulo}
      />
      <Typography.Text style={{ fontSize: 12, color: onAccent ? tint(token.colorTextLightSolid, 0.75) : token.colorTextSecondary }}>{card.barra.rotulo}</Typography.Text>
    </div>
  );
}

function Metas({ card, onAccent }: { card: Indicador; onAccent: boolean }) {
  const { token } = theme.useToken();
  const items = [
    card.baseline !== null && { key: "baseline", label: "Baseline", children: card.baseline },
    card.meta !== null && { key: "meta", label: "Meta", children: card.meta },
    card.periodo && { key: "periodo", label: "Período", children: card.periodo },
  ].filter(Boolean) as { key: string; label: string; children: string }[];
  if (items.length === 0) return null;
  const color = onAccent ? token.colorTextLightSolid : undefined;
  return (
    <Descriptions
      size="small"
      column={1}
      items={items}
      styles={{ label: { color: onAccent ? tint(token.colorTextLightSolid, 0.7) : undefined, width: 84 }, content: { color } }}
    />
  );
}

// Todas as linhas seguem o mesmo arranjo: se uma não cabe com nome e valor lado a lado, o valor desce em todas.
function useEmpilhar(deps: unknown[]) {
  const lista = useRef<HTMLElement>(null);
  const [empilhar, setEmpilhar] = useState(false);
  useLayoutEffect(() => {
    const el = lista.current;
    if (!el) return;
    const linhas = [...el.querySelectorAll<HTMLElement>("[role=listitem]")];
    const medir = () => {
      const precisa = Math.max(
        0,
        ...linhas.map((linha) => {
          const [nome, valor] = [linha.children[0], linha.children[1]];
          const larguraValor = Math.max(0, ...[...valor.children].map((c) => c.getBoundingClientRect().width));
          const estilo = getComputedStyle(linha);
          return nome.getBoundingClientRect().width + (parseFloat(estilo.columnGap) || 0) + larguraValor + parseFloat(estilo.paddingLeft) + parseFloat(estilo.paddingRight);
        }),
      );
      setEmpilhar(precisa > el.clientWidth);
    };
    medir();
    const observador = new ResizeObserver(medir);
    observador.observe(el);
    for (const linha of linhas) {
      observador.observe(linha.children[0]);
      for (const c of linha.children[1].children) observador.observe(c);
    }
    return () => observador.disconnect();
  }, deps);
  return { lista, empilhar };
}

// Com mais de dez pessoas, o cartão mostra dez linhas e rola as outras por dentro (critério 26 da validação externa).
const LINHAS_VISIVEIS = 10;

function useAlturaDeDez(lista: RefObject<HTMLElement | null>, deps: unknown[]) {
  const [altura, setAltura] = useState<number | undefined>(undefined);
  useLayoutEffect(() => {
    const el = lista.current;
    const linhas = el ? [...el.querySelectorAll<HTMLElement>("[role=listitem]")] : [];
    if (!el || linhas.length <= LINHAS_VISIVEIS) {
      setAltura(undefined);
      return;
    }
    const decima = linhas[LINHAS_VISIVEIS - 1].getBoundingClientRect();
    setAltura(Math.ceil(decima.bottom - el.getBoundingClientRect().top + el.scrollTop));
  }, deps);
  return altura;
}

function Pessoas({ card, cotacao }: { card: Indicador; cotacao: Cotacao }) {
  const { token } = theme.useToken();
  const { lista, empilhar } = useEmpilhar([card.pessoas, cotacao]);
  const altura = useAlturaDeDez(lista, [card.pessoas, cotacao, empilhar]);
  if (!card.pessoas || card.pessoas.length === 0) return null;
  return (
    <Flex
      ref={lista}
      vertical
      gap={2}
      role="list"
      aria-label="Custo de cada pessoa no mês"
      tabIndex={altura === undefined ? undefined : 0}
      className={altura === undefined ? undefined : "dica-foco"}
      style={altura === undefined ? undefined : { maxHeight: altura, overflowY: "auto", borderRadius: 8 }}
    >
      {card.pessoas.map((p) => (
        <Flex
          key={p.email}
          role="listitem"
          justify="space-between"
          align="center"
          gap={8}
          wrap
          style={{ padding: "6px 10px", borderRadius: 8, background: p.destaque ? tint(token.colorPrimary, 0.18) : undefined }}
        >
          <Flex align="center" gap={8} style={{ minWidth: 0 }}>
            <PessoaAvatar avatar={p.avatar} size={28} />
            <Typography.Text strong={p.destaque} ellipsis>
              {p.nome}
            </Typography.Text>
            {p.destaque && (
              <Tag variant="filled" style={{ margin: 0, borderRadius: 999, background: token.colorPrimary, color: token.colorTextLightSolid }}>
                mais cara
              </Tag>
            )}
          </Flex>
          <Flex vertical align="flex-end" style={{ marginLeft: "auto", textAlign: "right", flexBasis: empilhar ? "100%" : undefined }}>
            <ValorPessoa usd={p.cost_label} brl={p.cost_brl_label} cotacao={cotacao} />
          </Flex>
        </Flex>
      ))}
    </Flex>
  );
}

function Casos({ card }: { card: Indicador }) {
  if (!card.casos || card.casos.length === 0) return null;
  return (
    <Flex gap={6} wrap role="list" aria-label="Casos de avaliação">
      {card.casos.map((c) => (
        <Tooltip key={c.id} title={`${c.id}: esperada ${c.esperada}, obtida ${c.obtida}${c.falha_conhecida ? ". Falha conhecida" : ""}`} placement="top">
          <Tag
            role="listitem"
            tabIndex={0}
            color={c.bate ? "success" : "error"}
            variant="filled"
            icon={c.bate ? <CheckCircleOutlined /> : <CloseCircleOutlined />}
            className="tabular"
            style={{ margin: 0 }}
            aria-label={`${c.id}: esperada ${c.esperada}, obtida ${c.obtida}`}
          >
            {c.id}
          </Tag>
        </Tooltip>
      ))}
    </Flex>
  );
}

function Protecao({ card }: { card: Indicador }) {
  const { token } = theme.useToken();
  if (card.fora === undefined || card.na_maquina === undefined) return null;
  return (
    <Flex gap={12} wrap>
      <Flex vertical style={{ padding: "8px 12px", borderRadius: 8, background: token.colorFillTertiary, minWidth: 120 }}>
        <Typography.Text className="tabular" strong style={{ fontSize: 20 }}>
          {card.na_maquina}
        </Typography.Text>
        <Typography.Text type="secondary" style={{ fontSize: 12 }}>
          ficaram na máquina
        </Typography.Text>
      </Flex>
      <Flex vertical style={{ padding: "8px 12px", borderRadius: 8, background: card.fora > 0 ? token.colorErrorBg : token.colorFillTertiary, minWidth: 120 }}>
        <Typography.Text className="tabular" strong style={{ fontSize: 20 }}>
          {card.fora}
        </Typography.Text>
        <Typography.Text type="secondary" style={{ fontSize: 12 }}>
          respondidos fora
        </Typography.Text>
      </Flex>
    </Flex>
  );
}

function IndicatorCard({ card, painel, index, focal = false }: { card: Indicador; painel: Painel; index: number; focal?: boolean }) {
  const { token } = theme.useToken();
  const { mode } = useThemeState();
  const onAccent = focal && mode === "dark";
  return (
    <Reveal index={index}>
      <Card
        data-testid={`card-${card.id}`}
        title={
          <Flex align="center" gap={8} style={{ color: onAccent ? token.colorTextLightSolid : undefined }}>
            {ICON[card.id]}
            <span style={{ whiteSpace: "normal" }}>{card.titulo}</span>
          </Flex>
        }
        extra={<Estado card={card} onAccent={onAccent} />}
        style={{ height: "100%", background: onAccent ? token.colorPrimary : undefined, border: onAccent ? "none" : undefined }}
        styles={{ header: onAccent ? { borderBottomColor: tint(token.colorTextLightSolid, 0.15) } : undefined, body: { padding: 20 } }}
      >
        <Flex vertical gap={14}>
          <Medido card={card} naoMedido={painel.nao_medido} cotacao={painel.cotacao} onAccent={onAccent} />
          {card.medido !== null && <Barra card={card} onAccent={onAccent} />}
          {card.medido !== null && card.id === "protecao" && <Protecao card={card} />}
          {card.medido !== null && <Pessoas card={card} cotacao={painel.cotacao} />}
          {card.medido !== null && <Casos card={card} />}
          <Metas card={card} onAccent={onAccent} />
        </Flex>
      </Card>
    </Reveal>
  );
}

// ---------------------------------------------------------------- carregando e erro
function CardSkeleton({ rows = 3 }: { rows?: number }) {
  return (
    <Card styles={{ body: { padding: 20 } }} style={{ height: "100%" }}>
      <Skeleton active title={{ width: "50%" }} paragraph={{ rows, width: ["35%", "90%", "70%", "60%"] }} />
    </Card>
  );
}

function Loading() {
  return (
    <Row gutter={[16, 16]} aria-busy="true">
      <Col xs={24} lg={12}>
        <CardSkeleton rows={4} />
      </Col>
      <Col xs={24} lg={12}>
        <CardSkeleton rows={4} />
      </Col>
      <Col xs={24} lg={12}>
        <CardSkeleton rows={6} />
      </Col>
      <Col xs={24} lg={12}>
        <CardSkeleton rows={4} />
      </Col>
      <Col xs={24} lg={14}>
        <CardSkeleton rows={4} />
      </Col>
      <Col xs={24} lg={10}>
        <CardSkeleton rows={4} />
      </Col>
    </Row>
  );
}

// ---------------------------------------------------------------- página
export function Indicadores() {
  const [load, setLoad] = useState<Load>({ kind: "loading" });
  const fetchPainel = useCallback(() => {
    setLoad({ kind: "loading" });
    api
      .indicadores()
      .then((data) => setLoad({ kind: "ready", data }))
      .catch((failure: unknown) => setLoad({ kind: "error", message: failure instanceof ApiError ? failure.message : "" }));
  }, []);
  useEffect(fetchPainel, [fetchPainel]);

  const painel = load.kind === "ready" ? load.data : null;
  // No exemplo o painel vem sem a nota das metas e com a da medição (critério 32).
  const notas = painel as PainelComExemplo | null;
  const card = (id: Indicador["id"]) => painel?.indicadores.find((c) => c.id === id);

  return (
    <>
      <Flex vertical gap={4} style={{ margin: "4px 0 20px" }}>
        <Flex align="center" gap={6}>
          <Typography.Title level={2} style={{ margin: 0, fontWeight: 700 }}>
            Indicadores
          </Typography.Title>
          <Ajuda chave="indicadores" />
        </Flex>
        <Typography.Text type="secondary">{painel ? `${monthLabel(painel.month)}, mês corrente` : "Mês corrente"}</Typography.Text>
        {notas?.nota_metas && (
          <Flex align="center" gap={6}>
            <AimOutlined aria-hidden />
            <Typography.Text id="nota-metas">{notas.nota_metas}</Typography.Text>
          </Flex>
        )}
      </Flex>

      {load.kind === "loading" && <Loading />}
      {load.kind === "error" && (
        <Card styles={{ body: { padding: 20 } }}>
          <BlockError message={load.message} onRetry={fetchPainel} />
        </Card>
      )}
      {painel && (
        <Row gutter={[16, 16]}>
          {notas?.nota_medicao && (
            <Col xs={24}>
              <Alert type="info" showIcon icon={<ExperimentOutlined />} title={notas.nota_medicao} />
            </Col>
          )}
          {[
            { c: card("custo_conjunto"), lg: 12, focal: true },
            { c: card("custo_turno"), lg: 12 },
            { c: card("custo_pessoa"), lg: 12 },
            { c: card("pessoas_ativas"), lg: 12 },
            { c: card("rotas_certas"), lg: 14 },
            // Sem o cartão das rotas (exemplo), a proteção ocupa a linha inteira.
            { c: painel.protecao, lg: card("rotas_certas") ? 10 : 24 },
          ].map(({ c, lg, focal }, index) =>
            c ? (
              <Col xs={24} lg={lg} key={c.id}>
                <IndicatorCard card={c} painel={painel} index={index} focal={focal} />
              </Col>
            ) : null,
          )}
          <Col xs={24}>
            <IndicadoresNoTempo index={6} />
          </Col>
        </Row>
      )}
    </>
  );
}

function ValorPessoa({ usd, brl, cotacao }: { usd: string; brl?: string; cotacao: Cotacao }) {
  const { principal, nota } = moeda(usd, brl, cotacao);
  return (
    <>
      <span className="tabular">{principal}</span>
      {nota && (
        <Typography.Text type="secondary" style={{ fontSize: 12 }} className="tabular">
          {nota}
        </Typography.Text>
      )}
    </>
  );
}
