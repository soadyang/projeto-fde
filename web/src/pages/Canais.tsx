import { AudioOutlined, CommentOutlined, GlobalOutlined, PictureOutlined, RollbackOutlined } from "@ant-design/icons";
import { Button, Card, Col, Flex, Grid, Row, Steps, Table, Tag, Typography } from "antd";
import type { ReactNode } from "react";
import { Reveal } from "@/components/motion";
import { go, goItem, useItemDoEndereco } from "@/routes";
import { CANAIS, TURNOS_DE_EXEMPLO, type Canal } from "@/vitrine/dados";
import { inteiro } from "@/vitrine/numeros";
import { CabecalhoVitrine, CartaoClicavel, Pastilha, SecaoNumerada, Trilha, useTopoAoTrocar } from "@/vitrine/ui";

const ICONE: Record<string, ReactNode> = { intranet: <GlobalOutlined />, mensagens: <CommentOutlined />, audio: <AudioOutlined />, imagem: <PictureOutlined /> };

const ANTES_DA_REGRA = [
  { title: "Chega um áudio ou uma imagem", content: "Pelo chat ou por um dos canais, com a pessoa já identificada." },
  { title: "Vira texto na máquina", content: "Nada sai da empresa nessa etapa." },
  { title: "A regra do CPF e do CNPJ decide a rota", content: "Como numa pergunta digitada." },
];

/**
 * "Canais" (critérios 34 a 38): por onde a pergunta chegaria, só leitura. Sem chat sem login, sem nome de ferramenta de
 * terceiros e sem envio de arquivo. O detalhe é página própria em `#/canais?item=<id>`.
 */
export function Canais() {
  const id = useItemDoEndereco();
  useTopoAoTrocar(id);
  const aberto = CANAIS.find((c) => c.id === id);
  return aberto ? <Detalhe canal={aberto} /> : <Lista />;
}

function Lista() {
  const screens = Grid.useBreakpoint();
  return (
    <>
      <CabecalhoVitrine chave="canais" titulo="Canais" sub="O mesmo chat chegaria por outros lugares, com a mesma pessoa, o mesmo limite e o mesmo registro." />
      <Flex vertical gap={24}>
        <section aria-labelledby="canais-lista">
          <Flex align="baseline" justify="space-between" gap={12} style={{ marginBottom: 12 }}>
            <Typography.Title level={3} id="canais-lista" style={{ margin: 0, fontSize: 17 }}>
              Por onde a pergunta chegaria
            </Typography.Title>
            <Typography.Text type="secondary">{`${CANAIS.length} canais`}</Typography.Text>
          </Flex>
          <Row gutter={[16, 16]}>
            {CANAIS.map((canal, i) => (
              <Col xs={24} md={12} key={canal.id}>
                <Reveal index={i}>
                  <CartaoClicavel rotulo={`Abrir ${canal.nome}`} onAbrir={() => goItem("canais", canal.id)}>
                    <Flex gap={14} align="flex-start">
                      <Pastilha size={44}>{ICONE[canal.id]}</Pastilha>
                      <Flex vertical gap={4} style={{ minWidth: 0 }}>
                        <Typography.Text strong style={{ fontSize: 16 }}>
                          {canal.nome}
                        </Typography.Text>
                        <Typography.Text type="secondary">{canal.linha}</Typography.Text>
                      </Flex>
                    </Flex>
                  </CartaoClicavel>
                </Reveal>
              </Col>
            ))}
          </Row>
        </section>

        <Reveal style={{ height: "auto" }}>
          <Card title="Áudio e imagem: antes da regra" styles={{ body: { padding: 20 } }}>
            <Steps
              orientation={screens.md ? "horizontal" : "vertical"}
              titlePlacement={screens.md ? "vertical" : "horizontal"}
              current={ANTES_DA_REGRA.length}
              items={ANTES_DA_REGRA.map((passo, i) => ({ ...passo, icon: <span className="vitrine-passo">{i + 1}</span> }))}
            />
          </Card>
        </Reveal>

        <Reveal style={{ height: "auto" }}>
          <Card title="A origem de cada turno no registro" extra={screens.md ? <Typography.Text type="secondary">{`${TURNOS_DE_EXEMPLO.length} turnos de exemplo`}</Typography.Text> : undefined} styles={{ body: { padding: 0 } }}>
            <Table
              size="small"
              pagination={false}
              scroll={{ x: 520 }}
              rowKey="quando"
              dataSource={TURNOS_DE_EXEMPLO}
              columns={[
                { title: "Quando", dataIndex: "quando", render: (v: string) => <span className="tabular">{v}</span> },
                { title: "Setor", dataIndex: "setor" },
                { title: "Origem", dataIndex: "origem", render: (v: string) => <Tag style={{ margin: 0 }}>{v}</Tag> },
                { title: "Rota", dataIndex: "rota" },
                { title: "Tokens", dataIndex: "tokens", align: "right", render: (v: number) => <span className="tabular">{inteiro(v)}</span> },
              ]}
            />
          </Card>
        </Reveal>
      </Flex>
    </>
  );
}

function Detalhe({ canal }: { canal: Canal }) {
  return (
    <>
      <Trilha chave="canais" lista="Canais" nome={canal.nome} />
      <CabecalhoVitrine chave="canais" titulo={canal.nome} sub={canal.linha} />
      <Flex vertical gap={16}>
        <SecaoNumerada numero={1} titulo="Como a pessoa entra">
          <Typography.Paragraph style={{ margin: 0 }}>{canal.entra}</Typography.Paragraph>
        </SecaoNumerada>
        <SecaoNumerada numero={2} titulo="O que passa pela regra">
          <Typography.Paragraph style={{ margin: 0 }}>{canal.regra}</Typography.Paragraph>
        </SecaoNumerada>
        <SecaoNumerada numero={3} titulo="O que fica no registro">
          <Typography.Paragraph style={{ margin: 0 }}>{canal.registro}</Typography.Paragraph>
        </SecaoNumerada>
      </Flex>
      <Button icon={<RollbackOutlined />} onClick={() => go("canais")} style={{ marginTop: 20 }}>
        Voltar para a lista
      </Button>
    </>
  );
}
