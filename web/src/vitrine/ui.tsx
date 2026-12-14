import { ExperimentOutlined, InfoCircleOutlined } from "@ant-design/icons";
import { Alert, Breadcrumb, Card, Flex, Progress, Tag, Typography, theme } from "antd";
import { useEffect, type CSSProperties, type ReactNode } from "react";
import { Ajuda } from "@/components/Ajuda";
import { useFaixaCor } from "@/components/Faixa";
import type { RouteKey } from "@/routes";
import { tint } from "@/theme/accents";
import { palette } from "@/theme/antd-theme";
import { useThemeState } from "@/theme/theme-context";
import { AVISO_VITRINE } from "./dados";
import { faixa, percentual } from "./numeros";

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

/**
 * Uso contra o limite, com a barra na escala do limite (AD-057): azul abaixo de 50%, laranja de 50% a 79%, vermelho de
 * 80% em diante. `texto` é o "X de Y" já formatado; o percentual sai de `numeros.ts`.
 */
export function BarraLimite({ uso, limite, texto, rotulo }: { uso: number; limite: number; texto: string; rotulo: string }) {
  const p = percentual(uso, limite);
  const tons = useFaixaCor(faixa(p));
  return (
    <Flex vertical gap={4}>
      <Flex justify="space-between" align="baseline" gap={8} wrap>
        <Typography.Text type="secondary" className="tabular">
          {texto}
        </Typography.Text>
        <Typography.Text strong className="tabular" style={{ color: tons?.cor }}>
          {`${p}%`}
        </Typography.Text>
      </Flex>
      <Progress percent={Math.min(p, 100)} showInfo={false} strokeColor={tons?.cor} size="small" aria-label={`${rotulo}: ${p}% do limite`} />
    </Flex>
  );
}

/** A trilha do detalhe em página própria (critérios 25, 32 e 37): o primeiro elo volta para a lista. */
export function Trilha({ chave, lista, nome }: { chave: RouteKey; lista: string; nome: string }) {
  return <Breadcrumb style={{ marginBottom: 8 }} items={[{ title: lista, href: `#/${chave}` }, { title: nome }]} />;
}

/** Ao abrir ou fechar o detalhe em página própria, a tela começa do topo, como uma página nova. */
export function useTopoAoTrocar(id: string | null) {
  useEffect(() => {
    window.scrollTo({ top: 0 });
  }, [id]);
}

/**
 * Cartão de número com pastilha de ícone. O focal da tela (DESIGN.md) é amarelo no escuro, com texto `on-accent`;
 * no claro, é o maior número da tela.
 */
export function Numero({ rotulo, valor, nota, icone, focal = false }: { rotulo: string; valor: string; nota: string; icone: ReactNode; focal?: boolean }) {
  const { token } = theme.useToken();
  const { mode } = useThemeState();
  const amarelo = focal && mode === "dark";
  const cor = amarelo ? token.colorTextLightSolid : undefined;
  return (
    <Card style={{ height: "100%", background: amarelo ? token.colorPrimary : undefined, border: amarelo ? "none" : undefined }} styles={{ body: { padding: 20 } }}>
      <Flex justify="space-between" align="flex-start" gap={12}>
        <Flex vertical gap={4} style={{ minWidth: 0 }}>
          <Typography.Text style={{ fontWeight: 500, color: amarelo ? cor : token.colorTextSecondary }}>{rotulo}</Typography.Text>
          <Typography.Text className="tabular" style={{ fontSize: focal ? 36 : 28, fontWeight: 700, lineHeight: 1.2, color: cor }}>
            {valor}
          </Typography.Text>
          <Typography.Text style={{ fontSize: 13, color: amarelo ? cor : token.colorTextSecondary }}>{nota}</Typography.Text>
        </Flex>
        {amarelo ? (
          <span aria-hidden style={{ display: "inline-flex", alignItems: "center", justifyContent: "center", flex: "none", width: 40, height: 40, borderRadius: 12, fontSize: 18, background: tint(palette.onAccent, 0.12), color: token.colorTextLightSolid }}>
            {icone}
          </span>
        ) : (
          <Pastilha>{icone}</Pastilha>
        )}
      </Flex>
    </Card>
  );
}

/** Seção numerada do detalhe em página própria (critérios 32 e 37). */
export function SecaoNumerada({ numero, titulo, children }: { numero: number; titulo: string; children: ReactNode }) {
  return (
    <Card
      title={
        <Flex align="center" gap={12}>
          <span className="vitrine-passo" aria-hidden>
            {numero}
          </span>
          <span>{titulo}</span>
        </Flex>
      }
      styles={{ body: { padding: 20 } }}
    >
      {children}
    </Card>
  );
}
