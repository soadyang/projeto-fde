import { LockOutlined, MailOutlined } from "@ant-design/icons";
import { Alert, Button, Card, Flex, Form, Input, Typography, theme } from "antd";
import { motion } from "motion/react";
import { useState } from "react";
import { api, ApiError, type Sessao } from "@/api";
import { BrandMark } from "@/components/BrandMark";
import { usePageVariants } from "@/components/motion";
import { palette } from "@/theme/antd-theme";

type Props = { notice: string | null; onOpened: (sessao: Sessao) => void };

// Tela de entrada, fora do menu (critério 1): cartão do formulário sobre o fundo preto.
export function Entrada({ notice, onOpened }: Props) {
  const [form] = Form.useForm<{ email: string; senha: string }>();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const { token } = theme.useToken();
  const pageVariants = usePageVariants();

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

  const shown = error ?? notice;

  return (
    <Flex align="center" justify="center" style={{ minHeight: "100vh", padding: 16, boxSizing: "border-box", background: palette.sidebar }}>
      <motion.div variants={pageVariants} initial="initial" animate="enter" style={{ width: "100%", maxWidth: 420 }}>
        <Card styles={{ body: { padding: 32 } }} style={{ boxShadow: token.boxShadowSecondary, border: "none" }}>
          <Flex align="center" gap={12} style={{ marginBottom: 24 }}>
            <BrandMark size={40} />
            <div>
              <Typography.Title level={1} style={{ fontSize: 22, margin: 0, lineHeight: 1.2 }}>
                Chat corporativo com switch
              </Typography.Title>
              <Typography.Text type="secondary">Entre com seu e-mail e senha.</Typography.Text>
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
          <Form form={form} layout="vertical" requiredMark={false} onFinish={submit} disabled={loading}>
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
        </Card>
      </motion.div>
    </Flex>
  );
}
