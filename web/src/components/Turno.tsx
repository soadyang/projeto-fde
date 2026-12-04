import { CloudServerOutlined, FilePdfOutlined, RocketOutlined, ThunderboltOutlined } from "@ant-design/icons";
import { Flex, Skeleton, Tag, Tooltip, Typography, theme } from "antd";
import { motion, useReducedMotion } from "motion/react";
import type { ReactNode } from "react";
import type { Cotacao, Rota, Turno } from "@/api";
import { Dinheiro } from "@/pages/Uso";

// Um turno se desenha de um jeito só: no chat de quem perguntou e na leitura do gestor.
const fmt = (n: number) => n.toLocaleString("pt-BR");
const ease = [0.22, 1, 0.36, 1] as const;

const ROTA: Record<Rota, { label: string; icon: ReactNode; hint: string }> = {
  numero: { label: "Rota de número", icon: <CloudServerOutlined />, hint: "Respondida na máquina, sem sair da empresa." },
  simples: { label: "Rota simples", icon: <ThunderboltOutlined />, hint: "Modelo barato, não gasta o seu limite." },
  forte: { label: "Rota forte", icon: <RocketOutlined />, hint: "Modelo forte, gasta o seu limite do mês." },
};

// Na leitura, "seu" seria o gestor: a dica fala de quem perguntou (critério 15).
const HINT_LEITURA: Record<Rota, string> = {
  numero: ROTA.numero.hint,
  simples: "Modelo barato, não gasta o limite de quem perguntou.",
  forte: "Modelo forte, gasta o limite do mês de quem perguntou.",
};

export function when(iso: string) {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "";
  return date.toLocaleString("pt-BR", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
}

export function RotaTag({ rota, motivo, leitura = false }: { rota: Rota; motivo: string; leitura?: boolean }) {
  const { token } = theme.useToken();
  const info = ROTA[rota];
  // A rota forte é a que gasta: preenchimento amarelo com texto on-accent (DESIGN.md).
  const style = rota === "forte" ? { background: token.colorPrimary, color: token.colorTextLightSolid } : undefined;
  return (
    <Flex align="center" gap={8} wrap>
      <Tooltip title={leitura ? HINT_LEITURA[rota] : info.hint} trigger={["hover", "focus"]}>
        <Tag tabIndex={0} className="rota-tag" variant="filled" icon={info.icon} style={{ margin: 0, borderRadius: 999, fontWeight: 600, ...style }}>
          {info.label}
        </Tag>
      </Tooltip>
      <Typography.Text type="secondary" style={{ fontSize: 13 }}>
        {motivo}
      </Typography.Text>
    </Flex>
  );
}

export function Pergunta({ texto, anexo }: { texto: string; anexo: string | null }) {
  const { token } = theme.useToken();
  return (
    <Flex vertical align="flex-end" gap={6}>
      {anexo && (
        <Tag icon={<FilePdfOutlined />} style={{ margin: 0, borderRadius: 999 }}>
          {anexo}
        </Tag>
      )}
      {texto && (
        <div style={{ maxWidth: "min(640px, 88%)", background: token.colorFillSecondary, borderRadius: 14, padding: "10px 14px", whiteSpace: "pre-wrap", overflowWrap: "anywhere" }}>
          {texto}
        </div>
      )}
    </Flex>
  );
}

export function Entra({ children }: { children: ReactNode }) {
  // O reducedMotion do MotionConfig não alcança o transform escrito como texto: com a preferência ligada, só a opacidade anima.
  const reduce = useReducedMotion();
  return (
    <motion.div
      initial={reduce ? { opacity: 0 } : { opacity: 0, transform: "translateY(8px)" }}
      animate={reduce ? { opacity: 1 } : { opacity: 1, transform: "translateY(0px)" }}
      transition={{ duration: 0.3, ease }}
    >
      {children}
    </motion.div>
  );
}

export function TurnoView({ turno, cotacao, leitura = false }: { turno: Turno; cotacao: Cotacao; leitura?: boolean }) {
  const { token } = theme.useToken();
  return (
    <Flex vertical gap={10}>
      <Pergunta texto={turno.pergunta} anexo={turno.anexo} />
      <Flex vertical gap={8}>
        <RotaTag rota={turno.rota} motivo={turno.motivo} leitura={leitura} />
        <Typography.Paragraph style={{ margin: 0, whiteSpace: "pre-wrap", overflowWrap: "anywhere" }}>{turno.resposta}</Typography.Paragraph>
        <Flex gap={16} wrap align="flex-start" style={{ fontSize: 12, color: token.colorTextSecondary }}>
          <Typography.Text code style={{ fontSize: 12 }}>
            {turno.modelo}
          </Typography.Text>
          <span className="tabular">
            {fmt(turno.tokens_entrada)} + {fmt(turno.tokens_saida)} = {fmt(turno.tokens_total)} tokens
          </span>
          <Dinheiro custo={turno} cotacao={cotacao} />
        </Flex>
      </Flex>
    </Flex>
  );
}

export function ConversaSkeleton() {
  return (
    <Flex vertical gap={24} style={{ padding: 20 }}>
      {[0, 1].map((i) => (
        <Flex vertical gap={10} key={i}>
          <Flex justify="flex-end">
            <Skeleton.Button active style={{ width: 220, height: 40, borderRadius: 14 }} />
          </Flex>
          <Skeleton active title={{ width: 140 }} paragraph={{ rows: 3, width: ["95%", "85%", "40%"] }} />
        </Flex>
      ))}
    </Flex>
  );
}
