import { KeyOutlined, LockOutlined, LoginOutlined, MailOutlined } from "@ant-design/icons";
import { Alert, Button, Card, Col, Divider, Flex, Form, Input, Row, Typography, theme } from "antd";
import { motion } from "motion/react";
import { useState } from "react";
import { api, ApiError, type Sessao } from "@/api";
import { BrandMark } from "@/components/BrandMark";
import { EMAIL_ENTRADA_EXEMPLO, useAmbiente } from "@/components/Exemplo";
import { usePageVariants } from "@/components/motion";
import { palette } from "@/theme/antd-theme";

type Props = { notice: string | null; onOpened: (sessao: Sessao) => void };

// Tela de entrada, fora do menu (critério 1): cartão do formulário sobre o fundo preto.
export function Entrada({ notice, onOpened }: Props) {
  const [form] = Form.useForm<{ email: string; senha: string }>();
  const [recuperar] = Form.useForm<{ email: string }>();
  // A recuperação de senha é só o visual (AD-067): o passo troca no cartão, e nada sai do navegador nem é gravado.
  const [passo, setPasso] = useState<"entrar" | "recuperar">("entrar");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const { token } = theme.useToken();
  const pageVariants = usePageVariants();
  const { exemplo } = useAmbiente();

  const submit = async ({ email, senha }: { email: string; senha: string }) => {
    setLoading(true);
    setError(null);
    try {
      onOpened(await api.entrar(email.trim(), senha));
    } catch (failure) {
      setError(failure instanceof ApiError ? failure.message : "Não foi possível entrar agora.");
      // O e-mail fica; só a senha sai do campo.
      form.setFieldValue("senha", "");
    } finally {
      setLoading(false);
    }
  };

  const shown = passo === "entrar" ? (error ?? notice) : null;

  const abrirRecuperar = () => {
    recuperar.setFieldsValue({ email: form.getFieldValue("email") ?? "" });
    setPasso("recuperar");
  };
  const voltar = () => {
    form.setFieldsValue({ email: recuperar.getFieldValue("email") ?? "", senha: "" });
    setPasso("entrar");
  };

  return (
    <Flex align="center" justify="center" style={{ minHeight: "calc(100vh - var(--faixa-exemplo, 0px))", padding: 16, boxSizing: "border-box", background: palette.sidebar }}>
      <motion.div variants={pageVariants} initial="initial" animate="enter" style={{ width: "100%", maxWidth: 420 }}>
        <Card styles={{ body: { padding: 32 } }} style={{ boxShadow: token.boxShadowSecondary, border: "none" }}>
          <Flex align="center" gap={12} style={{ marginBottom: 24 }}>
            <BrandMark size={40} />
            <div>
              <Typography.Title level={1} style={{ fontSize: 22, margin: 0, lineHeight: 1.2 }}>
                Chat corporativo com switch
              </Typography.Title>
              <Typography.Text type="secondary">{passo === "entrar" ? "Entre com seu e-mail e senha." : "Recuperar senha"}</Typography.Text>
            </div>
          </Flex>
          {shown && (
            <Alert
              type={error ? "error" : "info"}
              showIcon
              role="alert"
              title={shown}
              style={{ marginBottom: 16 }}
            />
          )}
          <div hidden={passo !== "entrar"}>
            {/* No exemplo, o e-mail da administradora do exemplo já vem no campo; a faixa entra no desconto da altura acima. */}
            <Form form={form} layout="vertical" requiredMark={false} onFinish={submit} disabled={loading} initialValues={exemplo ? { email: EMAIL_ENTRADA_EXEMPLO } : undefined}>
              <Form.Item name="email" label="E-mail" rules={[{ required: true, message: "Informe seu e-mail." }]}>
                <Input size="large" prefix={<MailOutlined />} autoComplete="username" inputMode="email" autoFocus />
              </Form.Item>
              <Form.Item name="senha" label="Senha" rules={[{ required: true, message: "Informe sua senha." }]}>
                <Input.Password size="large" prefix={<LockOutlined />} autoComplete="current-password" />
              </Form.Item>
              <Button type="primary" htmlType="submit" size="large" block loading={loading}>
                Entrar
              </Button>
            </Form>
            {/* Vitrine (critérios 1 e 2): os dois botões não têm ação, e nenhum pedido sai do navegador. */}
            <Divider plain style={{ margin: "20px 0 16px" }}>
              ou
            </Divider>
            <Row gutter={[8, 8]}>
              <Col xs={24} sm={12}>
                <Button block size="large" icon={<KeyOutlined />}>
                  Entrar com SSO
                </Button>
              </Col>
              <Col xs={24} sm={12}>
                <Button block size="large" icon={<LoginOutlined />}>
                  Entrar com Google
                </Button>
              </Col>
            </Row>
            <Flex justify="center" style={{ marginTop: 16 }}>
              <Button type="link" onClick={abrirRecuperar}>
                Esqueci minha senha
              </Button>
            </Flex>
          </div>
          {passo === "recuperar" && (
            <Form form={recuperar} name="recuperar" layout="vertical" requiredMark={false}>
              <Form.Item name="email" label="E-mail">
                <Input size="large" prefix={<MailOutlined />} autoComplete="username" inputMode="email" autoFocus />
              </Form.Item>
              {/* "Enviar link" não faz nada (critério 4): sem pedido, sem mensagem, e o campo fica como está. */}
              <Button type="primary" htmlType="button" size="large" block>
                Enviar link
              </Button>
              <Flex justify="center" style={{ marginTop: 16 }}>
                <Button type="link" onClick={voltar}>
                  Voltar para a entrada
                </Button>
              </Flex>
            </Form>
          )}
        </Card>
      </motion.div>
    </Flex>
  );
}
