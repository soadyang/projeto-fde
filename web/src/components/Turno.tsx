import { CloudServerOutlined, FilePdfOutlined, RocketOutlined, ThunderboltOutlined } from "@ant-design/icons";
import { Flex, Skeleton, Tag, Tooltip, Typography, theme } from "antd";
import { motion, useAnimate, useReducedMotion } from "motion/react";
import { useEffect, type ReactNode } from "react";
import type { Cotacao, Rota, Turno } from "@/api";
import { Dinheiro } from "@/pages/Uso";
import { Resposta } from "./Resposta";

// Um turno se desenha de um jeito só: no chat de quem perguntou e na leitura do gestor.
const ease = [0.22, 1, 0.36, 1] as const;

export const ROTA: Record<Rota, { label: string; icon: ReactNode; hint: string }> = {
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

/** O motivo gravado, com a dica do switch ao passar o mouse ou focar (critério 42). Sem dica, só o texto. */
export function Motivo({ texto, dica, fontSize = 13 }: { texto: string; dica: string | null | undefined; fontSize?: number }) {
  const { token } = theme.useToken();
  const base = (
    <Typography.Text type="secondary" style={{ fontSize }}>
      {texto}
    </Typography.Text>
  );
  if (!dica) return base;
  return (
    <Tooltip title={dica} trigger={["hover", "focus"]}>
      <span tabIndex={0} className="motivo-dica" aria-label={`${texto}. ${dica}`} style={{ cursor: "help", textDecoration: "underline dotted", textUnderlineOffset: 3, textDecorationColor: token.colorTextTertiary }}>
        {base}
      </span>
    </Tooltip>
  );
}

export function RotaTag({ rota, motivo, dica, leitura = false }: { rota: Rota; motivo: string; dica?: string | null; leitura?: boolean }) {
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
      {motivo && <Motivo texto={motivo} dica={dica} />}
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

const DESTAQUE_S = 1.6;

// `ancora` é o ponto de rolagem do turno (`data-turno`); cada valor novo de `destaque` acende o fundo e o apaga.
// Sem `ancora`, como na leitura do gestor, o bloco fica como sempre foi.
export function Entra({ children, ancora, destaque = 0 }: { children: ReactNode; ancora?: number; destaque?: number }) {
  const { token } = theme.useToken();
  // O reducedMotion do MotionConfig não alcança o transform escrito como texto: com a preferência ligada, só a opacidade anima.
  const reduce = useReducedMotion();
  const [fundo, animate] = useAnimate<HTMLDivElement>();
  useEffect(() => {
    const el = fundo.current;
    if (!destaque || !el) return;
    if (reduce) {
      // Com movimento reduzido o destaque aparece e some sem transição.
      el.style.opacity = "1";
      const timer = setTimeout(() => (el.style.opacity = "0"), DESTAQUE_S * 1000);
      return () => {
        clearTimeout(timer);
        el.style.opacity = "0";
      };
    }
    const controls = animate(el, { opacity: [1, 1, 0] }, { duration: DESTAQUE_S, times: [0, 0.35, 1], ease: "easeOut" });
    return () => {
      controls.stop();
      el.style.opacity = "0";
    };
  }, [destaque, reduce, animate, fundo]);
  return (
    <motion.div
      data-turno={ancora}
      initial={reduce ? { opacity: 0 } : { opacity: 0, transform: "translateY(8px)" }}
      animate={reduce ? { opacity: 1 } : { opacity: 1, transform: "translateY(0px)" }}
      transition={{ duration: 0.3, ease }}
      style={ancora === undefined ? undefined : { position: "relative", isolation: "isolate" }}
    >
      {ancora !== undefined && (
        <div
          ref={fundo}
          aria-hidden
          style={{ position: "absolute", inset: "-8px -12px", zIndex: -1, borderRadius: token.borderRadiusLG, background: token.colorPrimaryBg, opacity: 0, pointerEvents: "none" }}
        />
      )}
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
        <RotaTag rota={turno.rota} motivo={turno.motivo} dica={turno.motivo_dica} leitura={leitura} />
        <Resposta texto={turno.resposta} />
        <Flex gap={16} wrap align="flex-start" style={{ fontSize: 12, color: token.colorTextSecondary }}>
          <Typography.Text code style={{ fontSize: 12 }}>
            {turno.modelo}
          </Typography.Text>
          <span className="tabular">{turno.tokens_label}</span>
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
