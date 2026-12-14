import { ExperimentOutlined, InfoCircleOutlined } from "@ant-design/icons";
import { Alert, Card, Flex, Tag, Typography, theme } from "antd";
import type { CSSProperties, ReactNode } from "react";
import { Ajuda } from "@/components/Ajuda";
import type { RouteKey } from "@/routes";
import { AVISO_VITRINE } from "./dados";

/** A etiqueta das cinco vitrines (critério 2): amarelo de preenchimento, texto `on-accent`. */
export function EtiquetaExemplo() {
  const { token } = theme.useToken();
  return (
    <Tag variant="filled" icon={<ExperimentOutlined />} style={{ margin: 0, borderRadius: 999, fontWeight: 600, background: token.colorPrimary, color: token.colorTextLightSolid }}>
      Dados de exemplo
    </Tag>
  );
}

/** Pastilha de ícone dentro do conteúdo: o ícone sobre a tinta amarela (DESIGN.md, tons de categoria). */
export function Pastilha({ children, size = 40 }: { children: ReactNode; size?: number }) {
  const { token } = theme.useToken();
  return (
    <span
      aria-hidden
      style={{ display: "inline-flex", alignItems: "center", justifyContent: "center", flex: "none", width: size, height: size, borderRadius: token.borderRadiusSM + 4, fontSize: size * 0.45, background: token.colorPrimaryBg, color: token.colorText }}
    >
      {children}
    </span>
  );
}

/**
 * Cartão que abre algo: alcançado pelo Tab, aberto pelo Enter ou pelo espaço, com o foco visível (critério 48).
 * `rotulo` é o nome que o leitor de tela anuncia.
 */
export function CartaoClicavel({ rotulo, onAbrir, children, style, bodyStyle }: { rotulo: string; onAbrir: () => void; children: ReactNode; style?: CSSProperties; bodyStyle?: CSSProperties }) {
  return (
    <Card
      hoverable
      role="button"
      tabIndex={0}
      aria-label={rotulo}
      className="vitrine-cartao"
      onClick={onAbrir}
      onKeyDown={(event) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          onAbrir();
        }
      }}
      style={{ height: "100%", ...style }}
      styles={{ body: { padding: 20, ...bodyStyle } }}
    >
      {children}
    </Card>
  );
}

/**
 * O cabeçalho comum das vitrines (critério 2): título, ajuda, a etiqueta "Dados de exemplo", uma linha de explicação
 * e a frase de que o chat não usa nada dali. `extra` fica à direita do título (a situação no detalhe).
 */
export function CabecalhoVitrine({ chave, titulo, sub, extra, aviso = true }: { chave: RouteKey; titulo: string; sub: string; extra?: ReactNode; aviso?: boolean }) {
  return (
    <Flex vertical gap={12} style={{ margin: "4px 0 20px" }}>
      <Flex wrap align="center" gap={10} justify="space-between">
        <Flex wrap align="center" gap={10} style={{ minWidth: 0 }}>
          <Typography.Title level={2} style={{ margin: 0, fontWeight: 700 }}>
            {titulo}
          </Typography.Title>
          <Ajuda chave={chave} />
          <EtiquetaExemplo />
        </Flex>
        {extra}
      </Flex>
      <Typography.Paragraph type="secondary" style={{ margin: 0, fontSize: 15, maxWidth: 760 }}>
        {sub}
      </Typography.Paragraph>
      {aviso && <Alert type="info" showIcon icon={<InfoCircleOutlined />} title={AVISO_VITRINE} role="note" />}
    </Flex>
  );
}
