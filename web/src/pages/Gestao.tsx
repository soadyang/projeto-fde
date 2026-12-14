import {
  AlertOutlined,
  ClockCircleOutlined,
  DashboardOutlined,
  DollarOutlined,
  DownloadOutlined,
  FileTextOutlined,
  HeartOutlined,
  PieChartOutlined,
  TeamOutlined,
  WarningOutlined,
} from "@ant-design/icons";
import { App, Button, Card, Col, Flex, Grid, Row, Table, Tabs, Tag, Typography } from "antd";
import { useState } from "react";
import { Reveal } from "@/components/motion";
import { CAMADAS, COBRANCA, GUARDA_DO_REGISTRO, SAUDE } from "@/vitrine/dados";
import { cobranca, decimal, inteiro, usd, type LinhaDeCobranca } from "@/vitrine/numeros";
import { BarraLimite, CabecalhoVitrine, Numero, Pastilha } from "@/vitrine/ui";

/**
 * "Gestão da plataforma" (critérios 39 a 44): o que o time de tecnologia acompanharia, em cinco abas, só leitura.
 * As contas da cobrança e do orçamento estão em `numeros.ts`, testadas. "Exportar o mês" não gera arquivo.
 */
export function Gestao() {
  const [aba, setAba] = useState("geral");
  const linhas = cobranca(COBRANCA);
  return (
    <>
      <CabecalhoVitrine chave="gestao" titulo="Gestão da plataforma" sub="O que o time de tecnologia acompanharia: orçamento, cobrança por setor, saúde das respostas e guarda do registro." />
      <Card styles={{ body: { padding: "4px 20px 20px" } }}>
        <Tabs
          activeKey={aba}
          onChange={setAba}
          items={[
            { key: "geral", label: "Visão geral", icon: <DashboardOutlined />, children: <VisaoGeral linhas={linhas} onVerTudo={() => setAba("cobranca")} /> },
            { key: "orcamento", label: "Orçamento", icon: <PieChartOutlined />, children: <Orcamento /> },
            { key: "cobranca", label: "Cobrança por setor", icon: <TeamOutlined />, children: <Cobranca linhas={linhas} /> },
            { key: "saude", label: "Saúde por rota", icon: <HeartOutlined />, children: <Saude /> },
            { key: "registro", label: "Registro", icon: <FileTextOutlined />, children: <Registro /> },
          ]}
        />
      </Card>
    </>
  );
}

function VisaoGeral({ linhas, onVerTudo }: { linhas: ReturnType<typeof cobranca>; onVerTudo: () => void }) {
  const { resumo } = linhas;
  const cartoes = [
    { rotulo: "Custo do roteamento", valor: usd(0), nota: "por regra, é zero", icone: <DollarOutlined />, focal: true },
    { rotulo: "Custo do mês", valor: usd(resumo.custo), nota: `de ${usd(resumo.orcamento)} em orçamento`, icone: <DollarOutlined /> },
    { rotulo: "Setores em alerta", valor: inteiro(resumo.emAlerta), nota: "passou de 80%", icone: <AlertOutlined /> },
    { rotulo: "Guarda do registro", valor: GUARDA_DO_REGISTRO, nota: "depois disso, é apagado", icone: <ClockCircleOutlined /> },
  ];
  return (
    <Flex vertical gap={20}>
      <Row gutter={[16, 16]}>
        {cartoes.map((c, i) => (
          <Col xs={24} sm={12} xl={6} key={c.rotulo}>
            <Reveal index={i}>
              <Numero {...c} />
            </Reveal>
          </Col>
        ))}
      </Row>
      <Card
        title="Cobrança por setor"
        extra={
          <Button type="link" onClick={onVerTudo} style={{ paddingInline: 0 }}>
            Ver tudo
          </Button>
        }
        styles={{ body: { padding: 0 } }}
      >
        <TabelaCobranca linhas={linhas} />
      </Card>
    </Flex>
  );
}

function Alerta() {
  return (
    <Tag color="error" icon={<WarningOutlined />} style={{ margin: 0 }}>
      Alerta: passou de 80%
    </Tag>
  );
}

function TabelaCobranca({ linhas }: { linhas: LinhaDeCobranca[] }) {
  return (
    <Table
      size="small"
      pagination={false}
      scroll={{ x: 560 }}
      rowKey="setor"
      dataSource={linhas}
      columns={[
        {
          title: "Setor",
          dataIndex: "setor",
          render: (setor: string, linha: LinhaDeCobranca) => (
            <Flex gap={8} align="center" wrap>
              <Typography.Text strong>{setor}</Typography.Text>
              {linha.alerta && <Alerta />}
            </Flex>
          ),
        },
        { title: "Custo do mês", dataIndex: "custo", align: "right", render: (v: number) => <span className="tabular" style={{ whiteSpace: "nowrap" }}>{usd(v)}</span> },
        { title: "Orçamento", dataIndex: "orcamento", align: "right", render: (v: number) => <span className="tabular" style={{ whiteSpace: "nowrap" }}>{usd(v)}</span> },
        {
          title: "Uso do orçamento",
          key: "uso",
          width: 220,
          render: (_: unknown, linha: LinhaDeCobranca) => <BarraLimite uso={linha.custo} limite={linha.orcamento} texto="do orçamento" rotulo={linha.setor} />,
        },
      ]}
    />
  );
}

function Orcamento() {
  const screens = Grid.useBreakpoint();
  return (
    <Flex vertical gap={16}>
      <Typography.Paragraph type="secondary" style={{ margin: 0 }}>
        O orçamento teria três camadas. A de dentro nunca passa da de fora.
      </Typography.Paragraph>
      {CAMADAS.map((camada, i) => (
        <Reveal index={i} key={camada.nome} style={{ height: "auto" }}>
          <Card style={{ marginLeft: screens.md ? i * 32 : 0 }} styles={{ body: { padding: 16 } }}>
            <Flex gap={14} align="center" wrap>
              <span className="vitrine-passo" aria-hidden>
                {i + 1}
              </span>
              <Flex vertical gap={2} style={{ flex: "1 1 200px", minWidth: 0 }}>
                <Typography.Text strong style={{ fontSize: 16 }}>
                  {camada.nome}
                </Typography.Text>
                <Typography.Text type="secondary">{camada.quem}</Typography.Text>
              </Flex>
              <Tag style={{ margin: 0, fontSize: 13, paddingBlock: 2 }} className="tabular">{`${camada.exemplo}: ${usd(camada.valor)}`}</Tag>
            </Flex>
          </Card>
        </Reveal>
      ))}
    </Flex>
  );
}

function Cobranca({ linhas }: { linhas: ReturnType<typeof cobranca> }) {
  return (
    <Flex vertical gap={12}>
      <Card title="Custo de cada setor no mês" extra={<Typography.Text type="secondary">{`${linhas.length} setores`}</Typography.Text>} styles={{ body: { padding: 0 } }}>
        <TabelaCobranca linhas={linhas} />
      </Card>
      <Typography.Text type="secondary">O alerta sairia para o gestor ao passar de 80%, antes de estourar.</Typography.Text>
    </Flex>
  );
}

function Saude() {
  return (
    <Card title="Respostas por rota" styles={{ body: { padding: 0 } }}>
      <Table
        size="small"
        pagination={false}
        scroll={{ x: 420 }}
        rowKey="rota"
        dataSource={SAUDE}
        columns={[
          { title: "Rota", dataIndex: "rota", render: (v: string) => <Typography.Text strong>{v}</Typography.Text> },
          { title: "Turnos", dataIndex: "turnos", align: "right", render: (v: number) => <span className="tabular">{inteiro(v)}</span> },
          { title: "Respondidos", dataIndex: "respondido", align: "right", render: (v: number) => <span className="tabular">{`${decimal(v)}%`}</span> },
          { title: "Tempo médio", dataIndex: "tempo", align: "right", render: (v: string) => <span className="tabular">{v}</span> },
        ]}
      />
    </Card>
  );
}

function Registro() {
  const { message } = App.useApp();
  return (
    <Row gutter={[16, 16]}>
      <Col xs={24} md={12}>
        <Card style={{ height: "100%" }} styles={{ body: { padding: 20 } }}>
          <Flex gap={14} align="flex-start">
            <Pastilha>
              <ClockCircleOutlined />
            </Pastilha>
            <Flex vertical gap={4}>
              <Typography.Text type="secondary">Prazo de guarda</Typography.Text>
              <Typography.Text strong className="tabular" style={{ fontSize: 24 }}>
                {GUARDA_DO_REGISTRO}
              </Typography.Text>
              <Typography.Text type="secondary">De exemplo. Depois disso o registro é apagado.</Typography.Text>
            </Flex>
          </Flex>
        </Card>
      </Col>
      <Col xs={24} md={12}>
        <Card style={{ height: "100%" }} styles={{ body: { padding: 20 } }}>
          <Flex gap={14} align="flex-start">
            <Pastilha>
              <FileTextOutlined />
            </Pastilha>
            <Flex vertical gap={12} align="flex-start">
              <Flex vertical gap={4}>
                <Typography.Text type="secondary">Exportação</Typography.Text>
                <Typography.Text>Uma planilha por mês, sem o texto das conversas.</Typography.Text>
              </Flex>
              <Button icon={<DownloadOutlined />} onClick={() => message.info("Exemplo. Nenhum arquivo foi gerado.")}>
                Exportar o mês
              </Button>
            </Flex>
          </Flex>
        </Card>
      </Col>
    </Row>
  );
}
