import { FileTextOutlined, MailOutlined, ReconciliationOutlined } from "@ant-design/icons";
import { Card, Col, Flex, Row, Tag, Typography, theme } from "antd";
import type { ReactNode } from "react";
import { Reveal } from "@/components/motion";
import { tint } from "@/theme/accents";
import { Ajuda } from "@/components/Ajuda";

type Exemplo = { icon: ReactNode; texto: string };

/** Tela estática da vitrine: não chama a API e nada nela age (PRD:46, 88-89). "MCP corporativo" usa a mesma composição. */
export function Vitrine({ chave, titulo, abertura, exemplos, fecho }: { chave: "skills" | "mcp"; titulo: string; abertura: string; exemplos: Exemplo[]; fecho: string }) {
  const { token } = theme.useToken();
  return (
    <Flex vertical gap={24}>
      <Flex vertical gap={8} style={{ margin: "4px 0 0" }}>
        <Flex wrap align="center" gap={12}>
          <Typography.Title level={2} style={{ margin: 0, fontWeight: 700 }}>
            {titulo}
          </Typography.Title>
          <Ajuda chave={chave} />
          <Tag variant="filled" style={{ margin: 0, borderRadius: 999, fontWeight: 600, background: token.colorPrimary, color: token.colorTextLightSolid }}>
            Em breve
          </Tag>
        </Flex>
        <Typography.Paragraph style={{ margin: 0, fontSize: 16, maxWidth: 720 }}>{abertura}</Typography.Paragraph>
      </Flex>

      <Flex vertical gap={16}>
        <Typography.Title level={3} style={{ margin: 0, fontSize: 18 }}>
          Exemplos do que poderia existir aqui
        </Typography.Title>
        <Row gutter={[16, 16]}>
          {exemplos.map((exemplo, i) => (
            <Col xs={24} lg={8} key={exemplo.texto}>
              <Reveal index={i}>
                <Card style={{ height: "100%" }} styles={{ body: { padding: 20, height: "100%" } }}>
                  <Flex vertical gap={14}>
                    <span
                      aria-hidden
                      style={{ display: "inline-flex", alignItems: "center", justifyContent: "center", width: 40, height: 40, borderRadius: 999, fontSize: 18, background: tint(token.colorPrimary, 0.18), color: token.colorText }}
                    >
                      {exemplo.icon}
                    </span>
                    <Typography.Text strong style={{ fontSize: 15 }}>
                      {exemplo.texto}
                    </Typography.Text>
                  </Flex>
                </Card>
              </Reveal>
            </Col>
          ))}
        </Row>
      </Flex>

      <Typography.Paragraph type="secondary" style={{ margin: 0 }}>
        {fecho}
      </Typography.Paragraph>
    </Flex>
  );
}

export function Skills() {
  return (
    <Vitrine
      chave="skills"
      titulo="Skills corporativas"
      abertura="Uma skill é uma instrução que a empresa escreve uma vez para o chat repetir uma tarefa sempre do mesmo jeito."
      exemplos={[
        { icon: <FileTextOutlined />, texto: "Resumir um contrato no padrão do setor" },
        { icon: <ReconciliationOutlined />, texto: "Montar o relatório mensal no modelo da empresa" },
        { icon: <MailOutlined />, texto: "Revisar um e-mail para cliente no tom da empresa" },
      ]}
      fecho="Hoje o chat não usa skill nenhuma. Esta tela mostra para onde o produto pode crescer."
    />
  );
}
