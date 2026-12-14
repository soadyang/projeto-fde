import { ApiOutlined, AppstoreOutlined, CheckCircleOutlined, DollarOutlined, FileTextOutlined, InfoCircleOutlined, MinusCircleOutlined, RobotOutlined, RollbackOutlined, SafetyCertificateOutlined, ToolOutlined } from "@ant-design/icons";
import { Alert, Button, Card, Col, Descriptions, Flex, Grid, Rate, Row, Steps, Tabs, Tag, Typography } from "antd";
import { useState } from "react";
import { Reveal } from "@/components/motion";
import { go, goItem, useItemDoEndereco } from "@/routes";
import { porId } from "@/vitrine/catalogo";
import { ASSISTENTES, type Assistente } from "@/vitrine/dados";
import { useCatalogo } from "@/vitrine/estado";
import { decimal, percentual, usd } from "@/vitrine/numeros";
import { BarraLimite, CabecalhoVitrine, CartaoClicavel, Pastilha, Trilha, useTopoAoTrocar } from "@/vitrine/ui";

const PASSOS = [
  { title: "A regra fixa do switch decide antes", content: "Com CPF ou CNPJ formatado, a resposta é dada na máquina e nenhum assistente entra." },
  { title: "O assistente do setor é escolhido", content: "Pelo setor da pessoa e pelo assunto da pergunta." },
  { title: "A resposta mostra quem respondeu", content: "O nome do assistente aparece ao lado da rota." },
];

const plural = (n: number, um: string, muitos: string) => `${n} ${n === 1 ? um : muitos}`;

function Situacao({ ativo }: { ativo: boolean }) {
  return ativo ? (
    <Tag color="success" icon={<CheckCircleOutlined />} style={{ margin: 0 }}>
      Ativo
    </Tag>
  ) : (
    <Tag icon={<MinusCircleOutlined />} style={{ margin: 0 }}>
      Inativo
    </Tag>
  );
}

/**
 * "Assistentes por setor" (critérios 23 a 28): só leitura, sem formulário. O detalhe é página própria em
 * `#/assistentes?item=<id>`; id que não existe mostra a lista.
 */
export function Assistentes() {
  const id = useItemDoEndereco();
  useTopoAoTrocar(id);
  const aberto = ASSISTENTES.find((a) => a.id === id);
  return aberto ? <Detalhe assistente={aberto} /> : <Lista />;
}

function Lista() {
  const screens = Grid.useBreakpoint();
  return (
    <>
      <CabecalhoVitrine chave="assistentes" titulo="Assistentes por setor" sub="Cada setor teria um assistente com instruções, limite de gasto e ferramentas próprias." />
      <Flex vertical gap={24}>
        <Reveal style={{ height: "auto" }}>
          <Card title="O caminho de uma pergunta" styles={{ body: { padding: 20 } }}>
            <Flex vertical gap={20}>
              <Steps orientation={screens.md ? "horizontal" : "vertical"} titlePlacement={screens.md ? "vertical" : "horizontal"} current={PASSOS.length} items={PASSOS.map((passo, i) => ({ ...passo, icon: <span className="vitrine-passo">{i + 1}</span> }))} />
              <Alert
                type="info"
                showIcon
                icon={<SafetyCertificateOutlined />}
                role="note"
                title={
                  <span>
                    <Typography.Text strong>Assistente de reserva.</Typography.Text> Sem assistente para a pergunta, responde a rota simples ou a forte de hoje.
                  </span>
                }
              />
            </Flex>
          </Card>
        </Reveal>

        <section aria-labelledby="assistentes-lista">
          <Flex align="baseline" justify="space-between" gap={12} style={{ marginBottom: 12 }}>
            <Typography.Title level={3} id="assistentes-lista" style={{ margin: 0, fontSize: 17 }}>
              Assistentes
            </Typography.Title>
            <Typography.Text type="secondary">{plural(ASSISTENTES.length, "assistente", "assistentes")}</Typography.Text>
          </Flex>
          <Row gutter={[16, 16]}>
            {ASSISTENTES.map((assistente, i) => (
              <Col xs={24} md={12} xl={8} key={assistente.id}>
                <Reveal index={i}>
                  <CartaoAssistente assistente={assistente} />
                </Reveal>
              </Col>
            ))}
          </Row>
        </section>
      </Flex>
    </>
  );
}

function contarItens(assistente: Assistente) {
  const skills = assistente.itens.filter((id) => id.startsWith("s")).length;
  const servidores = assistente.itens.length - skills;
  return `${plural(skills, "skill", "skills")} · ${plural(servidores, "servidor", "servidores")}`;
}

function CartaoAssistente({ assistente }: { assistente: Assistente }) {
  return (
    <CartaoClicavel rotulo={`Abrir ${assistente.nome}`} onAbrir={() => goItem("assistentes", assistente.id)}>
      <Flex vertical gap={12}>
        <Flex justify="space-between" align="flex-start" gap={8}>
          <Pastilha>
            <RobotOutlined />
          </Pastilha>
          <Situacao ativo={assistente.ativo} />
        </Flex>
        <Flex vertical gap={2}>
          <Typography.Text strong style={{ fontSize: 16 }}>
            {assistente.nome}
          </Typography.Text>
          <Typography.Text type="secondary">{assistente.descricao}</Typography.Text>
        </Flex>
        <BarraLimite uso={assistente.gasto} limite={assistente.limite} texto={`${usd(assistente.gasto)} de ${usd(assistente.limite)} no mês`} rotulo={`Gasto do ${assistente.nome}`} />
        <Flex justify="space-between" align="center" gap={8} wrap>
          <Flex align="center" gap={6}>
            <Rate disabled allowHalf value={Math.round(assistente.nota * 2) / 2} style={{ fontSize: 14 }} aria-hidden />
            <Typography.Text className="tabular">{decimal(assistente.nota)}</Typography.Text>
            <Typography.Text type="secondary" style={{ fontSize: 12 }}>
              nota de exemplo
            </Typography.Text>
          </Flex>
          <Typography.Text type="secondary">{contarItens(assistente)}</Typography.Text>
        </Flex>
      </Flex>
    </CartaoClicavel>
  );
}

function Detalhe({ assistente }: { assistente: Assistente }) {
  const { itens } = useCatalogo();
  const [aba, setAba] = useState("basico");
  const p = percentual(assistente.gasto, assistente.limite);
  const usados = assistente.itens.map((id) => porId(itens, id)).filter((item) => item !== undefined);

  return (
    <>
      <Trilha chave="assistentes" lista="Assistentes por setor" nome={assistente.nome} />
      <CabecalhoVitrine chave="assistentes" titulo={assistente.nome} sub={assistente.descricao} extra={<Situacao ativo={assistente.ativo} />} />
      <Card styles={{ body: { padding: "4px 20px 20px" } }}>
        <Tabs
          activeKey={aba}
          onChange={setAba}
          items={[
            {
              key: "basico",
              label: "Básico",
              icon: <InfoCircleOutlined />,
              children: (
                <Descriptions
                  column={1}
                  size="small"
                  bordered
                  items={[
                    { key: "descricao", label: "Descrição", children: assistente.descricao },
                    { key: "setor", label: "Setor", children: assistente.setor },
                    { key: "situacao", label: "Situação", children: <Situacao ativo={assistente.ativo} /> },
                    {
                      key: "nota",
                      label: "Nota de avaliação",
                      children: (
                        <Flex align="center" gap={8} wrap>
                          <Rate disabled allowHalf value={Math.round(assistente.nota * 2) / 2} style={{ fontSize: 14 }} aria-hidden />
                          <Typography.Text className="tabular">{`${decimal(assistente.nota)} de 5, de exemplo`}</Typography.Text>
                        </Flex>
                      ),
                    },
                  ]}
                />
              ),
            },
            {
              key: "instrucoes",
              label: "Instruções",
              icon: <FileTextOutlined />,
              children: (
                <Flex vertical gap={12}>
                  <Typography.Text strong>Resumo das instruções</Typography.Text>
                  <Typography.Paragraph style={{ margin: 0 }}>{assistente.instrucoes}</Typography.Paragraph>
                  <Typography.Text type="secondary">A regra que escolhe a rota não é escrita aqui: ela continua fixa e testada no switch.</Typography.Text>
                </Flex>
              ),
            },
            {
              key: "itens",
              label: "Skills e MCP",
              icon: <AppstoreOutlined />,
              children: (
                <Flex vertical gap={12}>
                  <Typography.Text type="secondary">O que este assistente usaria. Cada item abre em "Skills e MCP".</Typography.Text>
                  <Flex vertical>
                    {usados.map((item) => (
                      <Flex key={item.id} justify="space-between" align="center" gap={12} wrap style={{ padding: "8px 0" }}>
                        <Button type="link" icon={item.tipo === "skill" ? <ToolOutlined /> : <ApiOutlined />} onClick={() => goItem("catalogo", item.id)} style={{ paddingInline: 0, height: "auto", whiteSpace: "normal", textAlign: "left" }}>
                          {item.nome}
                        </Button>
                        <Tag style={{ margin: 0 }}>{item.tipo === "skill" ? "Skill" : "Servidor MCP"}</Tag>
                      </Flex>
                    ))}
                  </Flex>
                </Flex>
              ),
            },
            {
              key: "limite",
              label: "Limite",
              icon: <DollarOutlined />,
              children: (
                <Flex vertical gap={16}>
                  <Descriptions
                    column={{ xs: 1, sm: 3 }}
                    size="small"
                    items={[
                      { key: "gasto", label: "Gasto do mês", children: <span className="tabular">{usd(assistente.gasto)}</span> },
                      { key: "limite", label: "Limite", children: <span className="tabular">{usd(assistente.limite)}</span> },
                      { key: "percentual", label: "Percentual", children: <span className="tabular">{`${p}%`}</span> },
                    ]}
                  />
                  <BarraLimite uso={assistente.gasto} limite={assistente.limite} texto={`${usd(assistente.gasto)} de ${usd(assistente.limite)} no mês`} rotulo={`Gasto do ${assistente.nome}`} />
                  <Typography.Paragraph style={{ margin: 0 }}>
                    <Typography.Text strong>Como funcionaria.</Typography.Text> O custo de cada resposta do assistente é somado. Ao chegar no limite, ele para de responder e a pergunta segue para o assistente de reserva. A conta zera no começo do mês.
                  </Typography.Paragraph>
                </Flex>
              ),
            },
          ]}
        />
      </Card>
      <Button icon={<RollbackOutlined />} onClick={() => go("assistentes")} style={{ marginTop: 20 }}>
        Voltar para a lista
      </Button>
    </>
  );
}
