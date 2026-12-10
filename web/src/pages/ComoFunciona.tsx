import { SafetyCertificateOutlined } from "@ant-design/icons";
import { Alert, Card, Col, ConfigProvider, Flex, Row, Skeleton, Tag, Timeline, Typography, theme } from "antd";
import { useCallback, useEffect, useState, type CSSProperties } from "react";
import { api, ApiError, type ComoFunciona as Jornada } from "@/api";
import { Reveal } from "@/components/motion";
import { ROTA } from "@/components/Turno";
import { BlockError } from "@/pages/Uso";
import { tint } from "@/theme/accents";
import { useThemeState } from "@/theme/theme-context";
import { Ajuda } from "@/components/Ajuda";

type Load = { kind: "loading" } | { kind: "error"; message: string } | { kind: "ready"; data: Jornada };
type RotaInfo = Jornada["rotas"][number];

/**
 * A jornada de uma mensagem, igual para os três perfis. Os passos, as rotas e a frase vêm prontos do
 * `switch` (porta 1): a tela não escreve frase de regra, não ordena e não escolhe o que mostrar.
 */
export function ComoFunciona({ embutido = false }: { embutido?: boolean }) {
  const [load, setLoad] = useState<Load>({ kind: "loading" });
  const fetchJornada = useCallback(() => {
    setLoad({ kind: "loading" });
    api
      .comoFunciona()
      .then((data) => setLoad({ kind: "ready", data }))
      .catch((failure: unknown) => setLoad({ kind: "error", message: failure instanceof ApiError ? failure.message : "" }));
  }, []);
  useEffect(fetchJornada, [fetchJornada]);

  return (
    <>
      {!embutido && (
        <Flex align="center" gap={6} style={{ margin: "4px 0 20px" }}>
          <Typography.Title level={2} style={{ margin: 0, fontWeight: 700 }}>
            Como funciona
          </Typography.Title>
          <Ajuda chave="como-funciona" />
        </Flex>
      )}
      {load.kind === "loading" && <JornadaSkeleton />}
      {load.kind === "error" && <BlockError message={load.message} onRetry={fetchJornada} />}
      {load.kind === "ready" && <JornadaView data={load.data} />}
    </>
  );
}

function Numero({ n }: { n: number }) {
  const { token } = theme.useToken();
  return (
    <span aria-hidden className="tabular" style={{ display: "inline-flex", alignItems: "center", justifyContent: "center", width: 28, height: 28, borderRadius: 999, background: token.colorFillSecondary, color: token.colorText, fontWeight: 700, fontSize: 13 }}>
      {n}
    </span>
  );
}

function JornadaView({ data }: { data: Jornada }) {
  const { token } = theme.useToken();
  return (
    <Flex vertical gap={24}>
      <ConfigProvider theme={{ components: { Timeline: { dotSize: 28 } } }}>
      <Timeline
        className="jornada"
        // O Timeline marca o último item como atual, e o Steps de baixo dá a ele o ícone de 10 px; aqui os seis ficam com o dotSize.
        styles={{ itemIcon: { "--ant-cmp-steps-icon-size": "28px" } as CSSProperties }}
        items={data.passos.map((passo, i) => ({
          key: passo.id,
          icon: <Numero n={i + 1} />,
          // O título vai no conteúdo: com `title` o Timeline põe o título numa coluna à parte, na metade da largura.
          content: (
            <Reveal index={i} style={{ height: "auto" }}>
              <Flex vertical gap={8} style={{ paddingBottom: 8 }}>
                <Typography.Title level={3} style={{ margin: 0, fontSize: 18 }}>
                  {passo.titulo}
                </Typography.Title>
                <Typography.Text>{passo.texto}</Typography.Text>
                {passo.pontos.length > 0 && (
                  <ul style={{ margin: 0, paddingInlineStart: 20, color: token.colorTextSecondary }}>
                    {passo.pontos.map((ponto) => (
                      <li key={ponto}>{ponto}</li>
                    ))}
                  </ul>
                )}
                {passo.id === "rota" && <Rotas rotas={data.rotas} />}
              </Flex>
            </Reveal>
          ),
        }))}
      />
      </ConfigProvider>
      <Reveal style={{ height: "auto" }}>
        <Alert id="como-safety" type="info" showIcon role="note" icon={<SafetyCertificateOutlined />} title="Segurança" description={data.frase_seguranca} />
      </Reveal>
    </Flex>
  );
}

function Rotas({ rotas }: { rotas: RotaInfo[] }) {
  return (
    <Row gutter={[16, 16]} style={{ marginTop: 8 }}>
      {rotas.map((rota) => (
        <Col xs={24} lg={8} key={rota.id}>
          <RotaCard rota={rota} />
        </Col>
      ))}
    </Row>
  );
}

// A rota que gasta o limite é o elemento focal: no escuro o cartão é amarelo, no claro a etiqueta (DESIGN.md, card-highlight-dark).
function RotaCard({ rota }: { rota: RotaInfo }) {
  const { token } = theme.useToken();
  const { mode } = useThemeState();
  const focal = rota.gasta_limite;
  const yellow = focal && mode === "dark";
  const ink = yellow ? token.colorTextLightSolid : undefined;
  const muted = yellow ? token.colorTextLightSolid : token.colorTextSecondary;
  const tagStyle = focal && !yellow ? { background: token.colorPrimary, color: token.colorTextLightSolid } : yellow ? { background: tint(token.colorTextLightSolid, 0.12), color: token.colorTextLightSolid } : undefined;
  return (
    <Card
      data-rota={rota.id}
      style={{ height: "100%", background: yellow ? token.colorPrimary : undefined, border: yellow ? "none" : undefined }}
      styles={{ body: { padding: 20 } }}
    >
      <Flex vertical gap={12} style={{ color: ink }}>
        <Tag variant="filled" icon={ROTA[rota.id].icon} style={{ margin: 0, borderRadius: 999, fontWeight: 600, alignSelf: "flex-start", ...tagStyle }}>
          {rota.nome}
        </Tag>
        <Typography.Text style={{ color: ink }}>{rota.quando}</Typography.Text>
        <Flex vertical gap={4}>
          <Typography.Text strong style={{ color: ink, fontSize: 12 }}>
            Motivo no registro
          </Typography.Text>
          <ul style={{ margin: 0, paddingInlineStart: 18, color: muted }}>
            {rota.motivos.map((motivo) => (
              <li key={motivo}>{motivo}</li>
            ))}
          </ul>
        </Flex>
        <Typography.Text style={{ color: ink }}>{rota.responde}</Typography.Text>
        <Typography.Text strong style={{ color: ink }}>
          {rota.limite}
        </Typography.Text>
      </Flex>
    </Card>
  );
}

function JornadaSkeleton() {
  return (
    <Flex vertical gap={24} aria-busy="true" aria-label="Carregando">
      {Array.from({ length: 6 }, (_, i) => (
        <Flex key={i} gap={16} align="flex-start">
          <Skeleton.Avatar active size={28} />
          <Skeleton active title={{ width: "30%" }} paragraph={{ rows: i === 1 ? 3 : 1, width: i === 1 ? ["90%", "90%", "60%"] : ["70%"] }} style={{ flex: 1 }} />
        </Flex>
      ))}
      <Skeleton active title={false} paragraph={{ rows: 2, width: ["100%", "60%"] }} />
    </Flex>
  );
}
