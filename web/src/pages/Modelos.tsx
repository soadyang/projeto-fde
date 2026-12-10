import { IdcardOutlined, InfoCircleOutlined, SwapOutlined } from "@ant-design/icons";
import { Alert, Button, Card, Col, Flex, Row, Skeleton, Tag, Typography, theme } from "antd";
import { useCallback, useEffect, useState } from "react";
import { api, ApiError, type Cotacao, type Modelos as ModelosData } from "@/api";
import { moeda } from "@/components/Moeda";
import { Reveal } from "@/components/motion";
import { ROTA } from "@/components/Turno";
import { BlockError } from "@/pages/Uso";
import { tint } from "@/theme/accents";
import { useThemeState } from "@/theme/theme-context";
import { Ajuda } from "@/components/Ajuda";

type Load = { kind: "loading" } | { kind: "error"; message: string } | { kind: "ready"; data: ModelosData };
type Modelo = ModelosData["modelos"][number];

/**
 * Os três modelos, só leitura e só do administrador. Nome, rota, preço e frases vêm prontos do `switch`
 * (porta 1): a tela não calcula, não formata número, não ordena e não escreve nome de modelo.
 */
export function Modelos() {
  const [load, setLoad] = useState<Load>({ kind: "loading" });
  const fetchModelos = useCallback(() => {
    setLoad({ kind: "loading" });
    api
      .modelos()
      .then((data) => setLoad({ kind: "ready", data }))
      .catch((failure: unknown) => setLoad({ kind: "error", message: failure instanceof ApiError ? failure.message : "" }));
  }, []);
  useEffect(fetchModelos, [fetchModelos]);

  return (
    <>
      <Flex align="center" gap={6} style={{ margin: "4px 0 20px" }}>
        <Typography.Title level={2} style={{ margin: 0, fontWeight: 700 }}>
          Modelos
        </Typography.Title>
        <Ajuda chave="modelos" />
      </Flex>
      {load.kind === "loading" && <ModelosSkeleton />}
      {load.kind === "error" && <BlockError message={load.message} onRetry={fetchModelos} />}
      {load.kind === "ready" && <ModelosView data={load.data} />}
    </>
  );
}

function ModelosView({ data }: { data: ModelosData }) {
  return (
    <Flex vertical gap={24}>
      <Row gutter={[16, 16]}>
        {data.modelos.map((modelo, i) => (
          <Col xs={24} lg={8} key={modelo.id}>
            <Reveal index={i}>
              <ModeloCard modelo={modelo} data={data} />
            </Reveal>
          </Col>
        ))}
      </Row>
      <Reveal index={data.modelos.length} style={{ height: "auto" }}>
        <Controles controles={data.controles} />
      </Reveal>
      <Reveal index={data.modelos.length + 1} style={{ height: "auto" }}>
        <Alert type="info" showIcon role="note" icon={<InfoCircleOutlined />} description={data.nota} />
      </Reveal>
    </Flex>
  );
}

const CONTROLE_ICONE = [<SwapOutlined key="trocar" />, <IdcardOutlined key="pessoa" />];

// Os controles "Em breve" (critério 8): os rótulos vêm do `switch` (porta 8), desligados e sem ação, abaixo dos cartões.
function Controles({ controles }: { controles: ModelosData["controles"] }) {
  const { token } = theme.useToken();
  return (
    <Flex wrap gap={12} align="center">
      {controles.map((controle, i) => (
        <Flex key={controle.rotulo} align="center" gap={8}>
          <Button disabled icon={CONTROLE_ICONE[i]}>
            {controle.rotulo}
          </Button>
          <Tag variant="filled" style={{ margin: 0, borderRadius: 999, fontWeight: 600, background: token.colorPrimary, color: token.colorTextLightSolid }}>
            {controle.marca}
          </Tag>
        </Flex>
      ))}
    </Flex>
  );
}

// O modelo cuja rota gasta o limite é o elemento focal: no escuro o cartão é amarelo, no claro a etiqueta (DESIGN.md, card-highlight-dark),
// como o cartão da rota forte de "Como funciona".
function ModeloCard({ modelo, data }: { modelo: Modelo; data: ModelosData }) {
  const { token } = theme.useToken();
  const { mode } = useThemeState();
  const focal = modelo.gasta_limite;
  const yellow = focal && mode === "dark";
  const ink = yellow ? token.colorTextLightSolid : undefined;
  const muted = yellow ? token.colorTextLightSolid : token.colorTextSecondary;
  const tagStyle = focal && !yellow ? { background: token.colorPrimary, color: token.colorTextLightSolid } : yellow ? { background: tint(token.colorTextLightSolid, 0.12), color: token.colorTextLightSolid } : undefined;
  return (
    <Card
      data-modelo={modelo.rota}
      style={{ height: "100%", background: yellow ? token.colorPrimary : undefined, borderColor: yellow ? token.colorPrimary : undefined }}
      styles={{ body: { padding: 20, height: "100%" } }}
    >
      <Flex vertical gap={16} style={{ color: ink, height: "100%" }}>
        <Tag variant="filled" icon={ROTA[modelo.rota].icon} style={{ margin: 0, borderRadius: 999, fontWeight: 600, alignSelf: "flex-start", ...tagStyle }}>
          {modelo.rota_nome}
        </Tag>
        <Flex vertical gap={6}>
          <Typography.Title level={3} style={{ margin: 0, fontSize: 20, color: ink }}>
            {modelo.papel}
          </Typography.Title>
          <Flex wrap align="center" gap={8}>
            <Typography.Text code style={yellow ? { color: ink, background: tint(token.colorTextLightSolid, 0.08), borderColor: tint(token.colorTextLightSolid, 0.2) } : undefined}>
              {modelo.id}
            </Typography.Text>
            <Typography.Text style={{ color: muted }}>{modelo.modelo}</Typography.Text>
          </Flex>
        </Flex>

        <Preco modelo={modelo} data={data} ink={ink} muted={muted} />

        <Flex vertical gap={4} style={{ marginTop: "auto" }}>
          <Typography.Text style={{ color: ink }}>{modelo.responde}</Typography.Text>
          <Typography.Text strong style={{ color: ink }}>
            {modelo.limite}
          </Typography.Text>
        </Flex>
      </Flex>
    </Card>
  );
}

function Preco({ modelo, data, ink, muted }: { modelo: Modelo; data: ModelosData; ink?: string; muted: string }) {
  if (modelo.preco === null) {
    return (
      <Flex vertical gap={2}>
        <Typography.Text strong style={{ fontSize: 24, lineHeight: 1.25, color: ink }}>
          {modelo.sem_custo}
        </Typography.Text>
        <Typography.Text style={{ color: muted }}>{data.aviso_maquina}</Typography.Text>
      </Flex>
    );
  }
  const preco = modelo.preco;
  return (
    <Flex vertical gap={8}>
      <Row gutter={16}>
        <Col span={12}>
          <Valor rotulo="Entrada" usd={preco.entrada_label} brl={preco.entrada_brl_label} cotacao={data.cotacao} ink={ink} muted={muted} />
        </Col>
        <Col span={12}>
          <Valor rotulo="Saída" usd={preco.saida_label} brl={preco.saida_brl_label} cotacao={data.cotacao} ink={ink} muted={muted} />
        </Col>
      </Row>
      <Typography.Text style={{ color: muted, fontSize: 12 }}>
        {data.unidade}
        {modelo.vigencia && ` · preço desde ${modelo.vigencia}`}
      </Typography.Text>
    </Flex>
  );
}

function Valor({ rotulo, usd, brl, cotacao, ink, muted }: { rotulo: string; usd: string; brl?: string; cotacao: Cotacao; ink?: string; muted: string }) {
  const { principal, nota } = moeda(usd, brl, cotacao);
  return (
    <Flex vertical gap={2}>
      <Typography.Text style={{ color: muted, fontSize: 12 }}>{rotulo}</Typography.Text>
      <Typography.Text strong className="tabular" style={{ fontSize: 28, lineHeight: 1.2, color: ink }}>
        {principal}
      </Typography.Text>
      {nota && (
        <Typography.Text className="tabular" style={{ color: muted, fontSize: 12 }}>
          {nota}
        </Typography.Text>
      )}
    </Flex>
  );
}

function ModelosSkeleton() {
  return (
    <Flex vertical gap={24} aria-busy="true" aria-label="Carregando">
      <Row gutter={[16, 16]}>
        {Array.from({ length: 3 }, (_, i) => (
          <Col xs={24} lg={8} key={i}>
            <Card styles={{ body: { padding: 20 } }}>
              <Flex vertical gap={16}>
                <Skeleton.Button active size="small" style={{ width: 120, borderRadius: 999 }} />
                <Skeleton active title={{ width: "50%" }} paragraph={{ rows: 1, width: ["70%"] }} />
                <Skeleton.Input active style={{ width: 160, height: 36 }} />
                <Skeleton active title={false} paragraph={{ rows: 2, width: ["90%", "60%"] }} />
              </Flex>
            </Card>
          </Col>
        ))}
      </Row>
      <Skeleton active title={false} paragraph={{ rows: 2, width: ["100%", "60%"] }} />
    </Flex>
  );
}
