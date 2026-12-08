import { IdcardOutlined, InfoCircleOutlined, StopOutlined, TeamOutlined, UserAddOutlined } from "@ant-design/icons";
import { Alert, App, Button, Card, Col, Drawer, Flex, Form, Grid, Input, Row, Select, Skeleton, Table, Tag, Typography, theme } from "antd";
import { useCallback, useEffect, useState, type ReactNode } from "react";
import { api, ApiError, PERFIL_LABEL, type Cadastro, type NovaPessoa, type PessoaCadastro, type Perfil } from "@/api";
import { CountUp, Reveal } from "@/components/motion";
import { BlockError } from "@/pages/Uso";
import { useThemeState } from "@/theme/theme-context";
import { tint } from "@/theme/accents";

const fmt = (n: number) => Math.round(n).toLocaleString("pt-BR");
const errorText = (failure: unknown) => (failure instanceof ApiError ? failure.message : "Não foi possível concluir agora.");

type Load = { kind: "loading" } | { kind: "error"; message: string } | { kind: "ready"; data: Cadastro };

const PERFIS: { value: Perfil; label: string }[] = (["colaborador", "gestor", "admin"] as Perfil[]).map((value) => ({ value, label: PERFIL_LABEL[value] }));
const CAMPOS = ["nome", "email", "perfil", "setor"] as const;

// ---------------------------------------------------------------- cabeçalho
function Cabecalho({ onNova, pronta }: { onNova: () => void; pronta: boolean }) {
  return (
    <Flex justify="space-between" align="flex-end" wrap gap={12} style={{ margin: "4px 0 20px" }}>
      <div>
        <Typography.Title level={2} style={{ margin: 0, fontWeight: 700 }}>
          Pessoas
        </Typography.Title>
        <Typography.Text type="secondary">Quem pode entrar no chat, com perfil e setor. O gestor de cada setor define o limite.</Typography.Text>
      </div>
      <Button type="primary" icon={<UserAddOutlined />} onClick={onNova} disabled={!pronta}>
        Nova pessoa
      </Button>
    </Flex>
  );
}

// ---------------------------------------------------------------- resumo
function Numero({ label, value, onAccent, focal }: { label: string; value: number; onAccent: boolean; focal?: boolean }) {
  const { token } = theme.useToken();
  return (
    <Flex vertical gap={2}>
      <Typography.Text style={{ fontSize: 13, color: onAccent ? tint(token.colorTextLightSolid, 0.75) : token.colorTextSecondary }}>{label}</Typography.Text>
      <Typography.Text className="tabular" style={{ fontSize: focal ? 30 : 20, fontWeight: focal ? 700 : 600, lineHeight: 1.27, color: onAccent ? token.colorTextLightSolid : undefined }}>
        <CountUp value={value} format={fmt} />
      </Typography.Text>
    </Flex>
  );
}

/** Quantas podem entrar é o número focal; no escuro, o cartão amarelo (DESIGN.md). */
function Resumo({ resumo }: { resumo: Cadastro["resumo"] }) {
  const { token } = theme.useToken();
  const { mode } = useThemeState();
  const onAccent = mode === "dark";
  return (
    <Reveal>
      <Card
        title={
          <Flex align="center" gap={8}>
            <TeamOutlined />
            <span>Cadastro</span>
          </Flex>
        }
        style={{ background: onAccent ? token.colorPrimary : undefined, border: onAccent ? "none" : undefined }}
        styles={{ header: onAccent ? { color: token.colorTextLightSolid, borderBottomColor: tint(token.colorTextLightSolid, 0.15) } : undefined, body: { padding: 20 } }}
      >
        <Flex gap={32} wrap align="flex-end">
          <Numero label="Podem entrar" value={resumo.podem_entrar} onAccent={onAccent} focal />
          <Numero label="Desativadas" value={resumo.desativadas} onAccent={onAccent} />
          <Numero label="Sem limite definido" value={resumo.sem_limite} onAccent={onAccent} />
        </Flex>
      </Card>
    </Reveal>
  );
}

// ---------------------------------------------------------------- lista
function Nome({ row }: { row: PessoaCadastro }) {
  return (
    <Flex vertical style={{ minWidth: 0 }}>
      <Flex gap={8} align="center" wrap>
        <Typography.Text type={row.desativada ? "secondary" : undefined}>{row.nome}</Typography.Text>
        {row.voce && (
          <Tag variant="filled" style={{ margin: 0, borderRadius: 999 }}>
            você
          </Tag>
        )}
      </Flex>
      <Typography.Text type="secondary" style={{ fontSize: 12 }} ellipsis>
        {row.email}
      </Typography.Text>
    </Flex>
  );
}

/** "Desativada" é estado de sistema: neutro, com ícone e texto (AD-025). */
function Estado({ row }: { row: PessoaCadastro }) {
  if (row.desativada) {
    return (
      <Tag variant="outlined" icon={<StopOutlined />} style={{ margin: 0, borderRadius: 999 }}>
        desativada
      </Tag>
    );
  }
  return (
    <Flex vertical>
      <span>pode entrar</span>
      {row.perfil !== "admin" && row.limite === null && (
        <Typography.Text type="secondary" style={{ fontSize: 12 }}>
          sem limite definido
        </Typography.Text>
      )}
    </Flex>
  );
}

function PerfilSetor({ row }: { row: PessoaCadastro }) {
  return (
    <Typography.Text type="secondary" style={{ fontSize: 13 }}>
      {PERFIL_LABEL[row.perfil]} · {row.setor ?? "sem setor"}
    </Typography.Text>
  );
}

/** Em 390 px a tabela pediria rolagem lateral: vira uma lista, um bloco por pessoa, como em "Limites". */
function Linhas({ rows }: { rows: PessoaCadastro[] }) {
  const { token } = theme.useToken();
  return (
    <Flex vertical role="list">
      {rows.map((row, index) => (
        <div key={row.email} role="listitem" style={{ padding: "14px 0", borderTop: index === 0 ? undefined : `1px solid ${token.colorBorderSecondary}` }}>
          <Flex justify="space-between" gap={12} align="flex-start">
            <Flex vertical gap={4} style={{ minWidth: 0 }}>
              <Nome row={row} />
              <PerfilSetor row={row} />
            </Flex>
            <div style={{ flexShrink: 0, textAlign: "right" }}>
              <Estado row={row} />
            </div>
          </Flex>
        </div>
      ))}
    </Flex>
  );
}

function Lista({ pessoas }: { pessoas: PessoaCadastro[] }) {
  const mobile = !Grid.useBreakpoint().md;
  return (
    <Reveal index={1}>
      <Card
        title={
          <Flex align="center" gap={8}>
            <IdcardOutlined />
            <span>Pessoas cadastradas</span>
          </Flex>
        }
        styles={{ body: { padding: mobile ? "0 20px" : 0 } }}
      >
        {mobile ? (
          <Linhas rows={pessoas} />
        ) : (
          <Table<PessoaCadastro>
            rowKey="email"
            pagination={false}
            dataSource={pessoas}
            columns={[
              { title: "Pessoa", key: "pessoa", render: (_: unknown, row) => <Nome row={row} /> },
              { title: "Perfil", dataIndex: "perfil", render: (perfil: Perfil) => PERFIL_LABEL[perfil] },
              { title: "Setor", dataIndex: "setor", render: (setor: string | null) => setor ?? <Typography.Text type="secondary">sem setor</Typography.Text> },
              { title: "Estado", key: "estado", render: (_: unknown, row) => <Estado row={row} /> },
            ]}
          />
        )}
      </Card>
    </Reveal>
  );
}

function LoadingView() {
  return (
    <Row gutter={[16, 16]}>
      <Col xs={24}>
        <Card styles={{ body: { padding: 20 } }}>
          <Skeleton active title={{ width: "20%" }} paragraph={{ rows: 1, width: ["50%"] }} />
        </Card>
      </Col>
      <Col xs={24}>
        <Card styles={{ body: { padding: 20 } }}>
          <Skeleton active title={false} paragraph={{ rows: 8 }} />
        </Card>
      </Col>
    </Row>
  );
}

// ---------------------------------------------------------------- nova pessoa
type Valores = { nome?: string; email?: string; perfil?: Perfil; setor?: string };

/**
 * O formulário de "Nova pessoa". O `switch` confere a entrada; a recusa dele fica junto do campo que
 * ele aponta, com o que foi digitado no lugar (critério 13). Falha de rede: aviso no topo (critério 14).
 */
function NovaPessoaDrawer({ open, setores, onClose, onCreated }: { open: boolean; setores: Cadastro["setores"]; onClose: () => void; onCreated: (pessoa: PessoaCadastro) => void }) {
  const [form] = Form.useForm<Valores>();
  const perfil = Form.useWatch("perfil", form);
  const mobile = !Grid.useBreakpoint().sm;
  const [sending, setSending] = useState(false);
  const [aviso, setAviso] = useState<string | null>(null);
  const [foco, setFoco] = useState<(typeof CAMPOS)[number] | null>(null);
  const semSetor = perfil === "admin";

  // O foco vai ao campo recusado depois que o formulário volta a ser editável.
  useEffect(() => {
    if (!sending && foco) {
      form.focusField(foco);
      setFoco(null);
    }
  }, [sending, foco, form]);

  useEffect(() => {
    if (semSetor) form.setFieldValue("setor", undefined);
  }, [semSetor, form]);

  const enviar = async (valores: Valores) => {
    if (sending) return;
    setSending(true);
    setAviso(null);
    form.setFields(CAMPOS.map((name) => ({ name, errors: [] })));
    const nova: NovaPessoa = { nome: valores.nome ?? "", email: valores.email ?? "", perfil: valores.perfil ?? null, setor: valores.setor ?? null };
    try {
      onCreated(await api.criarPessoa(nova));
    } catch (failure) {
      const campo = failure instanceof ApiError ? failure.campo : null;
      if (failure instanceof ApiError && campo && (CAMPOS as readonly string[]).includes(campo)) {
        form.setFields([{ name: campo as (typeof CAMPOS)[number], errors: [failure.message] }]);
        setFoco(campo as (typeof CAMPOS)[number]);
      } else {
        setAviso(errorText(failure));
      }
    } finally {
      setSending(false);
    }
  };

  // Sem `rules`, o Form não tira sozinho a recusa do servidor: ela sai quando o campo muda.
  const limpar = (mudou: Valores) => form.setFields(Object.keys(mudou).map((name) => ({ name: name as keyof Valores, errors: [] })));

  return (
    <Drawer
      open={open}
      onClose={() => !sending && onClose()}
      title="Nova pessoa"
      size={mobile ? "100%" : 440}
      destroyOnHidden
      footer={
        <Flex justify="flex-end" gap={8}>
          <Button onClick={onClose} disabled={sending}>
            Cancelar
          </Button>
          <Button type="primary" htmlType="submit" form="nova-pessoa" icon={<UserAddOutlined />} loading={sending}>
            Criar pessoa
          </Button>
        </Flex>
      }
    >
      <Flex vertical gap={16}>
        {aviso && <Alert type="error" showIcon title={aviso} />}
        <Form<Valores> form={form} name="nova-pessoa" layout="vertical" requiredMark={false} onFinish={(valores) => void enviar(valores)} onValuesChange={limpar} disabled={sending}>
          <Form.Item name="nome" label="Nome">
            <Input maxLength={80} autoComplete="off" placeholder="Nome e sobrenome" />
          </Form.Item>
          <Form.Item name="email" label="E-mail" extra="A pessoa entra com este e-mail.">
            <Input autoComplete="off" inputMode="email" placeholder="nome@empresa.ficticia" />
          </Form.Item>
          <Form.Item name="perfil" label="Perfil">
            <Select options={PERFIS} placeholder="Escolha um perfil" />
          </Form.Item>
          <Form.Item name="setor" label="Setor" extra={semSetor ? "O administrador não tem setor." : undefined}>
            <Select options={setores.map((s) => ({ value: s.slug, label: s.nome }))} placeholder={semSetor ? "Sem setor" : "Escolha o setor"} disabled={semSetor} />
          </Form.Item>
        </Form>
        <Typography.Text type="secondary" style={{ fontSize: 13 }}>
          <InfoCircleOutlined /> A pessoa entra com a senha da demonstração e começa sem limite definido. O gestor do setor define o limite em "Limites".
        </Typography.Text>
      </Flex>
    </Drawer>
  );
}

function criada(pessoa: PessoaCadastro): ReactNode {
  if (pessoa.perfil === "admin") return `${pessoa.nome} entrou no cadastro como administrador.`;
  return `Cadastro de ${pessoa.nome} criado sem limite definido. O gestor do ${pessoa.setor} define o limite.`;
}

// ---------------------------------------------------------------- página
export function Pessoas() {
  const { message } = App.useApp();
  const [load, setLoad] = useState<Load>({ kind: "loading" });
  const [novaAberta, setNovaAberta] = useState(false);

  const fetchData = useCallback(() => {
    setLoad({ kind: "loading" });
    api
      .pessoas()
      .then((data) => setLoad({ kind: "ready", data }))
      .catch((failure: unknown) => setLoad({ kind: "error", message: errorText(failure) }));
  }, []);
  useEffect(fetchData, [fetchData]);

  // A ordem e o resumo vêm do `switch`: depois de criar, a tela relê sem trocar pelo carregando.
  const onCreated = async (pessoa: PessoaCadastro) => {
    setNovaAberta(false);
    message.success({ content: criada(pessoa), duration: 6 });
    try {
      const data = await api.pessoas();
      setLoad({ kind: "ready", data });
    } catch {
      setLoad((atual) => (atual.kind === "ready" ? { kind: "ready", data: { ...atual.data, pessoas: [...atual.data.pessoas, pessoa] } } : atual));
      message.warning("Não foi possível atualizar a lista agora.");
    }
  };

  return (
    <>
      <Cabecalho onNova={() => setNovaAberta(true)} pronta={load.kind === "ready"} />
      {load.kind === "loading" && <LoadingView />}
      {load.kind === "error" && (
        <Card styles={{ body: { padding: 20 } }}>
          <BlockError message={load.message} onRetry={fetchData} />
        </Card>
      )}
      {load.kind === "ready" && (
        <Row gutter={[16, 16]}>
          <Col xs={24}>
            <Resumo resumo={load.data.resumo} />
          </Col>
          <Col xs={24}>
            <Lista pessoas={load.data.pessoas} />
          </Col>
        </Row>
      )}
      {load.kind === "ready" && <NovaPessoaDrawer open={novaAberta} setores={load.data.setores} onClose={() => setNovaAberta(false)} onCreated={(pessoa) => void onCreated(pessoa)} />}
    </>
  );
}
