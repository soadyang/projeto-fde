import { ArrowLeftOutlined, CheckCircleFilled, KeyOutlined, LockOutlined, LoginOutlined, MailOutlined } from "@ant-design/icons";
import { Alert, Button, Card, Checkbox, Col, Divider, Flex, Form, Input, Result, Row, Segmented, Typography, theme } from "antd";
import { AnimatePresence, motion, useAnimate, useReducedMotion, type Variants } from "motion/react";
import { useState, type ReactNode } from "react";
import { api, ApiError, type Sessao } from "@/api";
import { BrandMark } from "@/components/BrandMark";
import { EMAIL_ENTRADA_EXEMPLO, useAmbiente } from "@/components/Exemplo";
import { usePageVariants } from "@/components/motion";
import { emailValido } from "@/entrada/email";
import { mascararEmail } from "@/entrada/mascara";
import { tint } from "@/theme/accents";
import { palette } from "@/theme/antd-theme";
import { useThemeState } from "@/theme/theme-context";

type Props = { notice: string | null; onOpened: (sessao: Sessao) => void };
type Passo = "entrar" | "primeiro" | "recuperar";
type Valores = { email: string; senha: string; lembrar: boolean };

// Ordem horizontal dos passos: diz para que lado o passo entra e sai.
const ORDEM: Record<Passo, number> = { recuperar: -1, entrar: 0, primeiro: 1 };
const ease = [0.22, 1, 0.36, 1] as const;

const deslizar: Variants = {
  enter: (dir: number) => ({ opacity: 0, x: dir * 48 }),
  center: { opacity: 1, x: 0, transition: { duration: 0.32, ease } },
  exit: (dir: number) => ({ opacity: 0, x: dir * -48, transition: { duration: 0.16 } }),
};
// Com movimento reduzido, o passo troca sem deslizar (critério 13).
const trocar: Variants = {
  enter: { opacity: 0 },
  center: { opacity: 1, transition: { duration: 0.12 } },
  exit: { opacity: 0, transition: { duration: 0.08 } },
};

// Os tons do fundo, por modo, só da paleta (DESIGN.md).
const FUNDO = {
  light: { brilho1: palette.tone.light.amber, brilho2: palette.light.textSecondary, ponto: palette.light.text },
  dark: { brilho1: palette.accent, brilho2: palette.dark.textSecondary, ponto: palette.accent },
} as const;

function TituloPasso({ title, text }: { title: string; text: string }) {
  return (
    <div style={{ marginBottom: 20 }}>
      <Typography.Title level={1} style={{ fontSize: 26, margin: 0 }}>
        {title}
      </Typography.Title>
      <Typography.Text type="secondary">{text}</Typography.Text>
    </div>
  );
}

// Tela de entrada, fora do menu: o layout "Centralizado" do showcase (plano `entrada-showcase`, AD-098 a AD-101).
export function Entrada({ notice, onOpened }: Props) {
  const [form] = Form.useForm<Valores>();
  const [recuperar] = Form.useForm<{ email: string }>();
  const email: string = Form.useWatch("email", form) ?? "";
  const [passo, setPasso] = useState<Passo>("entrar");
  const [dir, setDir] = useState(1);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  // E-mail da recuperação depois de "Enviar link": a confirmação é só o visual (AD-100), nada sai do navegador.
  const [enviado, setEnviado] = useState<string | null>(null);
  // O e-mail que a recuperação abre já preenchido: vai em initialValues, porque o formulário só existe nesse passo.
  const [emailRecuperar, setEmailRecuperar] = useState("");
  const [scope, animate] = useAnimate<HTMLDivElement>();
  const reduce = useReducedMotion();
  const { token } = theme.useToken();
  const { mode } = useThemeState();
  const pageVariants = usePageVariants();
  const { exemplo } = useAmbiente();
  const fundo = FUNDO[mode];

  const ir = (proximo: Passo) => {
    setDir(Math.sign(ORDEM[proximo] - ORDEM[passo]) || 1);
    setPasso(proximo);
  };

  // "Lembrar-me" é vitrine (AD-099): o valor da caixa não entra no pedido.
  const submit = async ({ email: digitado, senha }: Valores) => {
    setLoading(true);
    setError(null);
    try {
      onOpened(await api.entrar(digitado.trim(), senha));
    } catch (failure) {
      setError(failure instanceof ApiError ? failure.message : "Não foi possível entrar agora.");
      // O e-mail fica; só a senha sai do campo.
      form.setFieldValue("senha", "");
      if (!reduce && scope.current) animate(scope.current, { x: [0, -10, 10, -6, 6, -2, 0] }, { duration: 0.45 });
    } finally {
      setLoading(false);
    }
  };

  const shown = passo === "entrar" ? (error ?? notice) : null;

  const abrirRecuperar = () => {
    setEmailRecuperar(String(form.getFieldValue("email") ?? "").trim());
    ir("recuperar");
  };
  const voltar = () => {
    form.setFieldsValue({ email: enviado ?? recuperar.getFieldValue("email") ?? "", senha: "" });
    setEnviado(null);
    ir("entrar");
  };

  // Vitrine (AD-067): os dois botões não têm ação, e nenhum pedido sai do navegador.
  const vitrine = [
    { key: "sso", label: "Entrar com SSO", icon: <KeyOutlined /> },
    { key: "google", label: "Entrar com Google", icon: <LoginOutlined /> },
  ];

  const passos: Record<Passo, ReactNode> = {
    entrar: (
      <>
        <TituloPasso title="Bem-vindo(a) de volta" text="Entre com seu e-mail e senha." />
        <div ref={scope}>
          <AnimatePresence initial={false}>
            {shown && (
              <motion.div key={shown} initial={reduce ? false : { opacity: 0, y: -6 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}>
                <Alert type={error ? "error" : "info"} showIcon role="alert" title={shown} style={{ marginBottom: 16 }} />
              </motion.div>
            )}
          </AnimatePresence>
          {/* No exemplo, o e-mail da administradora do exemplo já vem no campo; a faixa entra no desconto da altura abaixo. */}
          <Form
            form={form}
            layout="vertical"
            requiredMark={false}
            onFinish={submit}
            disabled={loading}
            initialValues={{ lembrar: true, ...(exemplo ? { email: EMAIL_ENTRADA_EXEMPLO } : {}) }}
          >
            <Form.Item name="email" label="E-mail" rules={[{ required: true, message: "Informe seu e-mail." }]}>
              <Input
                size="large"
                prefix={<MailOutlined />}
                autoComplete="username"
                inputMode="email"
                autoFocus
                // O suffix está sempre lá: trocar de nada para um nó remonta o campo e tira o foco.
                suffix={
                  <span style={{ display: "inline-flex", width: 16 }}>
                    <AnimatePresence initial={false}>
                      {emailValido(email) && (
                        <motion.span
                          key="ok"
                          initial={reduce ? false : { scale: 0 }}
                          animate={{ scale: 1 }}
                          exit={reduce ? { opacity: 0 } : { scale: 0 }}
                          transition={{ type: "spring", bounce: 0, visualDuration: 0.3 }}
                          style={{ display: "inline-flex" }}
                        >
                          <CheckCircleFilled style={{ color: token.colorSuccess }} aria-label="E-mail válido" />
                        </motion.span>
                      )}
                    </AnimatePresence>
                  </span>
                }
              />
            </Form.Item>
            <Form.Item name="senha" label="Senha" rules={[{ required: true, message: "Informe sua senha." }]}>
              <Input.Password size="large" prefix={<LockOutlined />} placeholder="Sua senha" autoComplete="current-password" />
            </Form.Item>
            <Flex justify="space-between" align="center" style={{ marginTop: -8, marginBottom: 16 }}>
              <Form.Item name="lembrar" valuePropName="checked" noStyle>
                <Checkbox>Lembrar-me</Checkbox>
              </Form.Item>
              <Button type="link" size="small" style={{ paddingInline: 0 }} onClick={abrirRecuperar}>
                Esqueci a senha
              </Button>
            </Flex>
            <Button type="primary" htmlType="submit" size="large" block loading={loading}>
              Entrar
            </Button>
          </Form>
        </div>
        <Divider plain style={{ fontSize: 12 }}>
          ou continue com
        </Divider>
        <Row gutter={[8, 8]}>
          {vitrine.map((v) => (
            <Col key={v.key} xs={24} sm={12}>
              <motion.div whileHover={reduce ? undefined : { y: -2 }} transition={{ type: "spring", bounce: 0, visualDuration: 0.2 }}>
                <Button block icon={v.icon}>
                  {v.label}
                </Button>
              </motion.div>
            </Col>
          ))}
        </Row>
      </>
    ),
    // Vitrine (AD-098): sem formulário de cadastro e sem pedido; quem cria o acesso é o administrador.
    primeiro: (
      <>
        <TituloPasso title="Primeiro acesso" text="Seu acesso é criado pelo administrador. Use o e-mail e a senha que ele passou para entrar." />
        <Button type="text" block icon={<ArrowLeftOutlined />} onClick={() => ir("entrar")}>
          Voltar para a entrada
        </Button>
      </>
    ),
    recuperar: enviado ? (
      <motion.div initial={reduce ? false : { opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} transition={{ duration: 0.3, ease }}>
        <Result
          icon={<MailOutlined />}
          title="Verifique seu e-mail"
          subTitle={`Se houver uma conta para ${mascararEmail(enviado)}, você receberá um link para criar uma nova senha.`}
          style={{ padding: "16px 0" }}
          extra={
            <Button type="primary" onClick={voltar} autoFocus>
              Voltar para o login
            </Button>
          }
        />
      </motion.div>
    ) : (
      <>
        <TituloPasso title="Recuperar senha" text="Informe o e-mail da sua conta e enviaremos um link de redefinição." />
        {/* "Enviar link" só confere o e-mail e mostra a confirmação (AD-100): sem pedido e sem gravar nada. */}
        <Form form={recuperar} name="recuperar" layout="vertical" requiredMark={false} preserve={false} initialValues={{ email: emailRecuperar }} onFinish={({ email: digitado }) => setEnviado(digitado)}>
          <Form.Item
            name="email"
            label="E-mail"
            rules={[
              { required: true, message: "Informe seu e-mail" },
              { type: "email", message: "E-mail inválido" },
            ]}
          >
            <Input size="large" prefix={<MailOutlined />} autoComplete="username" inputMode="email" autoFocus />
          </Form.Item>
          <Button type="primary" htmlType="submit" size="large" block>
            Enviar link
          </Button>
          <Button type="text" block icon={<ArrowLeftOutlined />} onClick={voltar} style={{ marginTop: 8 }}>
            Voltar para o login
          </Button>
        </Form>
      </>
    ),
  };

  return (
    <Flex
      vertical
      align="center"
      justify="center"
      style={{
        boxSizing: "border-box",
        minHeight: "calc(100vh - var(--faixa-exemplo, 0px))",
        padding: "48px 16px",
        backgroundColor: token.colorBgLayout,
        backgroundImage: [
          `radial-gradient(circle at 15% 10%, ${tint(fundo.brilho1, 0.14)} 0%, transparent 38%)`,
          `radial-gradient(circle at 85% 90%, ${tint(fundo.brilho2, 0.14)} 0%, transparent 40%)`,
          `radial-gradient(${tint(fundo.ponto, 0.12)} 1px, transparent 1px)`,
        ].join(", "),
        backgroundSize: "auto, auto, 22px 22px",
      }}
    >
      <motion.div variants={pageVariants} initial="initial" animate="enter" style={{ width: "100%", maxWidth: 440 }}>
        <Card style={{ boxShadow: token.boxShadowSecondary }} styles={{ body: { padding: "32px 28px", display: "flex", flexDirection: "column", alignItems: "center" } }}>
          <Flex vertical align="center" style={{ marginBottom: 24 }}>
            <BrandMark size={48} />
            <Typography.Text type="secondary" style={{ fontSize: 12, marginTop: 8 }}>
              Chat corporativo com switch
            </Typography.Text>
          </Flex>
          {/* overflow corta o deslize do passo; o padding e a margem de 4 px preservam o anel de foco dos campos. */}
          <div style={{ width: "calc(100% + 8px)", maxWidth: 392, overflow: "hidden", padding: 4, margin: -4, boxSizing: "border-box" }}>
            {passo !== "recuperar" && (
              <Segmented<Passo>
                block
                value={passo}
                onChange={ir}
                options={[
                  { label: "Entrar", value: "entrar" },
                  { label: "Primeiro acesso", value: "primeiro" },
                ]}
                style={{ marginBottom: 24 }}
                aria-label="Entrar ou primeiro acesso"
              />
            )}
            <AnimatePresence mode="wait" custom={dir} initial={false}>
              <motion.div key={passo} custom={dir} variants={reduce ? trocar : deslizar} initial="enter" animate="center" exit="exit">
                {passos[passo]}
              </motion.div>
            </AnimatePresence>
          </div>
        </Card>
      </motion.div>
    </Flex>
  );
}
