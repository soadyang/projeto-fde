import { RocketOutlined, WarningOutlined } from "@ant-design/icons";
import { Flex, Progress, Skeleton, Typography, theme } from "antd";
import type { CSSProperties } from "react";
import type { Conta, Cotacao } from "@/api";
import { BlockError, Dinheiro } from "@/pages/Uso";
import { FaixaTag, useFaixaCor } from "./Faixa";

const fmt = (n: number) => n.toLocaleString("pt-BR");

export type ContaLoad = { kind: "loading" } | { kind: "error"; message: string } | { kind: "ready"; conta: Conta; cotacao: Cotacao };

/** A barra de uso do chat (critérios 48, 49, 51 e 53): rota forte contra o limite e o total do mês. */
export function BarraUso({ load, onRetry, compact }: { load: ContaLoad; onRetry: () => void; compact: boolean }) {
  const { token } = theme.useToken();
  const strip = { padding: "10px 16px", borderBottom: `1px solid ${token.colorBorderSecondary}` };

  if (load.kind === "loading") {
    return (
      <div style={strip} aria-busy="true">
        <Skeleton active title={false} paragraph={{ rows: 2, width: ["70%", "40%"] }} />
      </div>
    );
  }
  if (load.kind === "error") {
    return (
      <div style={strip}>
        <BlockError message={load.message} onRetry={onRetry} />
      </div>
    );
  }

  return <BarraPronta conta={load.conta} cotacao={load.cotacao} compact={compact} strip={strip} />;
}

function BarraPronta({ conta, cotacao, compact, strip }: { conta: Conta; cotacao: Cotacao; compact: boolean; strip: CSSProperties }) {
  const { token } = theme.useToken();
  const tons = useFaixaCor(conta.faixa);
  const comBarra = conta.estado !== "sem_limite" && conta.percentual !== null;

  const forte = (
    <Flex vertical gap={4} style={{ flex: 1, minWidth: 0 }}>
      <Flex align="center" gap={8} wrap>
        <RocketOutlined style={{ color: token.colorTextSecondary }} aria-hidden />
        <Typography.Text type="secondary" style={{ fontSize: 12 }}>
          Rota forte no mês
        </Typography.Text>
        <Typography.Text strong className="tabular" id="conta-texto" data-estado={conta.estado} data-faixa={conta.faixa ?? undefined} style={tons ? { color: tons.cor } : undefined}>
          {conta.texto}
        </Typography.Text>
        <FaixaTag faixa={conta.faixa} />
      </Flex>
      <Typography.Text type="secondary" style={{ fontSize: 12 }} id="conta-nota">
        {conta.nota}
      </Typography.Text>
      {comBarra && (
        <Progress
          percent={Math.min(conta.percentual ?? 0, 100)}
          showInfo={false}
          status={conta.estado === "bloqueio" ? "exception" : "normal"}
          strokeColor={tons?.cor}
          size="small"
          aria-label={`${conta.percentual}% do limite mensal na rota forte`}
        />
      )}
      {conta.estado === "aviso" && conta.aviso && (
        <Typography.Text style={{ fontSize: 13, color: tons?.cor }} role="status">
          <WarningOutlined /> {conta.aviso}
        </Typography.Text>
      )}
      {conta.estado === "bloqueio" && conta.mensagem && (
        <Typography.Text style={{ fontSize: 13, color: tons?.cor }} role="status">
          <WarningOutlined /> {conta.mensagem}
        </Typography.Text>
      )}
    </Flex>
  );

  const mes = compact ? (
    <Flex gap={6} wrap align="baseline" style={{ fontSize: 12 }} id="conta-mes">
      <Typography.Text type="secondary" style={{ fontSize: 12 }}>
        Seu mês:
      </Typography.Text>
      <Typography.Text className="tabular" style={{ fontSize: 12 }}>
        entrada {fmt(conta.mes.prompt_tokens)} · saída {fmt(conta.mes.completion_tokens)} tokens ·
      </Typography.Text>
      <Typography.Text style={{ fontSize: 12 }}>
        <Dinheiro custo={conta.mes} cotacao={cotacao} />
      </Typography.Text>
    </Flex>
  ) : (
    <Flex vertical gap={2} align="flex-end" style={{ fontSize: 12, flexShrink: 0 }} id="conta-mes">
      <Typography.Text type="secondary" style={{ fontSize: 12 }}>
        Seu mês, todas as rotas
      </Typography.Text>
      <Typography.Text className="tabular" style={{ fontSize: 13 }}>
        entrada {fmt(conta.mes.prompt_tokens)} · saída {fmt(conta.mes.completion_tokens)} tokens
      </Typography.Text>
      <Typography.Text style={{ fontSize: 13, textAlign: "right" }}>
        <Dinheiro custo={conta.mes} cotacao={cotacao} />
      </Typography.Text>
    </Flex>
  );

  return (
    <div style={strip} aria-label="Uso do mês">
      <Flex gap={compact ? 8 : 24} vertical={compact} align={compact ? "stretch" : "center"}>
        {forte}
        {mes}
      </Flex>
    </div>
  );
}
