import { ClockCircleOutlined, DeleteOutlined, EditOutlined, IdcardOutlined, InfoCircleOutlined, SaveOutlined, StopOutlined, SwapOutlined, TeamOutlined, UserAddOutlined } from "@ant-design/icons";
import { Alert, App, Button, Card, Col, Descriptions, Drawer, Flex, Form, Grid, Input, Popconfirm, Row, Select, Skeleton, Table, Tag, Tooltip, Typography, theme } from "antd";
import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import { api, ApiError, PERFIL_LABEL, type Cadastro, type EdicaoPessoa, type NovaPessoa, type PessoaCadastro, type Perfil, type PreviaMudanca } from "@/api";
import { SO_LEITURA, useAmbiente } from "@/components/Exemplo";
import { PessoaAvatar } from "@/components/PessoaAvatar";
import { CountUp, Reveal } from "@/components/motion";
import { BlockError } from "@/pages/Uso";
import { useAtualizarPessoa } from "@/components/SessaoPessoa";
import { useThemeState } from "@/theme/theme-context";
import { tint } from "@/theme/accents";
import { Ajuda } from "@/components/Ajuda";

const fmt = (n: number) => Math.round(n).toLocaleString("pt-BR");
const errorText = (failure: unknown) => (failure instanceof ApiError ? failure.message : "Não foi possível concluir agora.");
const dia = (iso: string) => new Date(iso).toLocaleDateString("pt-BR");

type Load = { kind: "loading" } | { kind: "error"; message: string } | { kind: "ready"; data: Cadastro };

const PERFIS: { value: Perfil; label: string }[] = (["colaborador", "gestor", "admin"] as Perfil[]).map((value) => ({ value, label: PERFIL_LABEL[value] }));
const CAMPOS = ["nome", "email", "perfil", "setor", "cargo"] as const;
const CARGO_MAX = 60;

// ---------------------------------------------------------------- cabeçalho
function Cabecalho({ onNova, pronta }: { onNova: () => void; pronta: boolean }) {
  return (
    <Flex justify="space-between" align="flex-end" wrap gap={12} style={{ margin: "4px 0 20px" }}>
      <div>
        <Flex align="center" gap={6}>
          <Typography.Title level={2} style={{ margin: 0, fontWeight: 700 }}>
            Usuários
          </Typography.Title>
          <Ajuda chave="pessoas" />
        </Flex>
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
    <Flex align="center" gap={10} style={{ minWidth: 0 }}>
      <PessoaAvatar avatar={row.avatar} size={36} style={{ opacity: row.desativada ? 0.5 : 1 }} />
      <Flex vertical style={{ minWidth: 0 }}>
        <Flex gap={8} align="center" wrap>
          <Typography.Text type={row.desativada ? "secondary" : undefined}>{row.nome}</Typography.Text>
          {row.voce && (
            <Tag variant="filled" style={{ margin: 0, borderRadius: 999 }}>
              você
            </Tag>
          )}
        </Flex>
        {row.cargo && <Typography.Text style={{ fontSize: 13 }}>{row.cargo}</Typography.Text>}
        <Typography.Text type="secondary" style={{ fontSize: 12 }} ellipsis>
          {row.email}
        </Typography.Text>
      </Flex>
    </Flex>
  );
}

/** "Desativada" é estado de sistema: neutro, com ícone e texto (AD-025). */
function Estado({ row }: { row: PessoaCadastro }) {
  if (row.desativada) {
    return (
      <Flex vertical gap={2}>
        <span>
          <Tag variant="outlined" icon={<StopOutlined />} style={{ margin: 0, borderRadius: 999 }}>
            desativada
          </Tag>
        </span>
        {row.desativada_em && (
          <Typography.Text type="secondary" style={{ fontSize: 12 }}>
            em {dia(row.desativada_em)}
          </Typography.Text>
        )}
      </Flex>
    );
  }
  return (
    <Flex vertical gap={2}>
      <span>pode entrar</span>
      {row.primeiro_acesso_pendente && (
        <span>
          <Tag variant="outlined" icon={<ClockCircleOutlined />} style={{ margin: 0, borderRadius: 999 }}>
            primeiro acesso pendente
          </Tag>
        </span>
      )}
      {row.perfil !== "admin" && row.limite === null && (
        <Typography.Text type="secondary" style={{ fontSize: 12 }}>
          sem limite definido
        </Typography.Text>
      )}
    </Flex>
  );
}

type OnDesativar = (row: PessoaCadastro) => Promise<void>;
type OnEditar = (row: PessoaCadastro) => void;

function Editar({ row, onEditar }: { row: PessoaCadastro; onEditar: OnEditar }) {
  return (
    <Button icon={<EditOutlined />} aria-label={`Editar ${row.nome}`} onClick={() => onEditar(row)}>
      Editar
    </Button>
  );
}

function Acoes({ row, onDesativar, onEditar }: { row: PessoaCadastro; onDesativar: OnDesativar; onEditar: OnEditar }) {
  return (
    <Flex gap={8} wrap justify="flex-end">
      <Editar row={row} onEditar={onEditar} />
      <Desativar row={row} onDesativar={onDesativar} />
    </Flex>
  );
}

const SELF = "Você não pode desativar a própria conta.";

function frase(row: PessoaCadastro): string {
  if (row.perfil === "admin") return `${row.nome} não entra mais no chat. Não há como reativar.`;
  // Sem limite, nada volta para a reserva: o `switch` devolve 0 (`Store.deactivate_person`; desativar-sem-limite).
  if (row.limite === null) return `${row.nome} não entra mais no chat. Não há limite definido, então a reserva ${row.setor_do} não muda. Os turnos continuam no registro e no custo do mês. Não há como reativar.`;
  return `${row.nome} não entra mais no chat, e o limite volta para a reserva ${row.setor_do}. Os turnos continuam no registro e no custo do mês. Não há como reativar.`;
}

/**
 * "Desativar" pede confirmação; o botão de confirmar é o único vermelho da tela. A linha de quem está
 * vendo tem o botão desligado e explica o motivo no ponteiro e no foco, como em "Limites" (AD-045).
 */
function Desativar({ row, onDesativar }: { row: PessoaCadastro; onDesativar: OnDesativar }) {
  if (row.desativada) return null;
  const aria = `Desativar ${row.nome}`;
  if (row.voce) {
    return (
      <Tooltip title={SELF} trigger={["hover", "focus"]} placement="topRight">
        <span tabIndex={0} className="dica-foco" role="group" aria-label={`${aria}: ${SELF}`} style={{ display: "inline-block", cursor: "not-allowed", borderRadius: 8 }}>
          <Button icon={<StopOutlined />} disabled style={{ pointerEvents: "none" }}>
            Desativar
          </Button>
        </span>
      </Tooltip>
    );
  }
  // Com uma promessa no `onConfirm`, o antd mostra o carregando no botão e fecha quando ela termina.
  return (
    <Popconfirm
      title={`Desativar ${row.nome}?`}
      description={<div style={{ maxWidth: 280 }}>{frase(row)}</div>}
      okText="Desativar"
      cancelText="Cancelar"
      okButtonProps={{ danger: true, icon: <StopOutlined /> }}
      placement="topRight"
      onConfirm={() => onDesativar(row)}
    >
      <Button icon={<StopOutlined />} aria-label={aria}>
        Desativar
      </Button>
    </Popconfirm>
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
function Linhas({ rows, onDesativar, onEditar }: { rows: PessoaCadastro[]; onDesativar: OnDesativar; onEditar: OnEditar }) {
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
            <Flex vertical gap={8} align="flex-end" style={{ flexShrink: 0, textAlign: "right" }}>
              <Estado row={row} />
            </Flex>
          </Flex>
          {/* Com "Editar" e "Desativar" ao lado, a coluna do nome ficaria estreita demais em 390 px. */}
          <div style={{ marginTop: 10 }}>
            <Acoes row={row} onDesativar={onDesativar} onEditar={onEditar} />
          </div>
        </div>
      ))}
    </Flex>
  );
}

function Lista({ pessoas, onDesativar, onEditar }: { pessoas: PessoaCadastro[]; onDesativar: OnDesativar; onEditar: OnEditar }) {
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
          <Linhas rows={pessoas} onDesativar={onDesativar} onEditar={onEditar} />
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
              { title: "Ação", key: "acao", align: "right", render: (_: unknown, row) => <Acoes row={row} onDesativar={onDesativar} onEditar={onEditar} /> },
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
          <Flex vertical gap={20}>
            {Array.from({ length: 5 }, (_, i) => (
              <Skeleton key={i} active avatar title={{ width: "30%" }} paragraph={{ rows: 1, width: ["50%"] }} />
            ))}
          </Flex>
        </Card>
      </Col>
    </Row>
  );
}

// ---------------------------------------------------------------- nova pessoa
type Valores = { nome?: string; email?: string; perfil?: Perfil; setor?: string; cargo?: string };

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
    const nova: NovaPessoa = { nome: valores.nome ?? "", email: valores.email ?? "", perfil: valores.perfil ?? null, setor: valores.setor ?? null, cargo: valores.cargo ?? null };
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
          <Form.Item name="cargo" label="Cargo (opcional)">
            <Input maxLength={CARGO_MAX} showCount autoComplete="off" placeholder="Ex.: Analista fiscal" />
          </Form.Item>
        </Form>
        <Typography.Text type="secondary" style={{ fontSize: 13 }}>
          <InfoCircleOutlined /> A pessoa entra com a senha da demonstração e começa sem limite definido. O gestor do setor define o limite em "Limites".
        </Typography.Text>
      </Flex>
    </Drawer>
  );
}

// ---------------------------------------------------------------- editar pessoa
type Edicao = { nome?: string; cargo?: string; perfil?: Perfil; setor?: string };
const CAMPOS_EDICAO = ["nome", "cargo", "perfil", "setor"] as const;
const DESATIVADA_NAO_MUDA = "Pessoa desativada não muda de setor nem de perfil.";

type Previa = { kind: "idle" } | { kind: "loading" } | { kind: "ready"; data: PreviaMudanca } | { kind: "error"; message: string };
export type Salva = PessoaCadastro & { limite_devolvido?: number; bonus_futuro_devolvido?: number };

/** As consequências que o `switch` escreveu para a mudança escolhida, acima de "Salvar" (critério 10). */
function Consequencias({ previa, onRetry }: { previa: Previa; onRetry: () => void }) {
  if (previa.kind === "idle") return null;
  if (previa.kind === "loading") {
    return (
      <Card size="small" aria-busy="true" aria-label="Carregando o que acontece ao salvar">
        <Skeleton active title={{ width: "45%" }} paragraph={{ rows: 3 }} />
      </Card>
    );
  }
  if (previa.kind === "error") {
    return (
      <Alert
        type="error"
        showIcon
        title="Não foi possível ver o que acontece ao salvar."
        description={previa.message}
        action={
          <Button size="small" onClick={onRetry}>
            Tentar de novo
          </Button>
        }
      />
    );
  }
  if (!previa.data.permitida) return null;
  return (
    <Alert
      type="info"
      showIcon
      icon={<SwapOutlined />}
      title="O que acontece ao salvar"
      description={
        <ul style={{ margin: "4px 0 0", paddingInlineStart: 18 }}>
          {previa.data.consequencias.map((frase) => (
            <li key={frase}>{frase}</li>
          ))}
        </ul>
      }
    />
  );
}

/**
 * "Editar pessoa": o administrador troca o nome, o cargo, o perfil e o setor (R3a, critérios 17 e 28; R3c, critérios 10, 11 e 32).
 * Ao escolher outro setor ou perfil, o painel pede a prévia ao `switch` e mostra as consequências antes de "Salvar";
 * a recusa fica no campo que ela aponta e desliga "Salvar". Falha de rede, aviso no topo.
 */
function EditarPessoaDrawer({ pessoa: aberta, setores, onClose, onSaved }: { pessoa: PessoaCadastro | null; setores: Cadastro["setores"]; onClose: () => void; onSaved: (pessoa: Salva, antes: PessoaCadastro) => void }) {
  // Enquanto o painel fecha, ele continua mostrando a última pessoa aberta.
  const ultima = useRef<PessoaCadastro | null>(null);
  if (aberta) ultima.current = aberta;
  const pessoa = aberta ?? ultima.current;
  const [form] = Form.useForm<Edicao>();
  const mobile = !Grid.useBreakpoint().sm;
  const { exemplo } = useAmbiente();
  const [sending, setSending] = useState(false);
  const [aviso, setAviso] = useState<string | null>(null);
  const [previa, setPrevia] = useState<Previa>({ kind: "idle" });
  const pedido = useRef(0);
  const setor = Form.useWatch("setor", form);
  const perfil = Form.useWatch("perfil", form) ?? pessoa?.perfil;
  const semSetor = perfil === "admin";
  const travado = exemplo || Boolean(pessoa?.desativada);
  const mudaPerfil = Boolean(pessoa && perfil && perfil !== pessoa.perfil);
  const mudaSetor = Boolean(pessoa && !semSetor && setor && setor !== pessoa.setor_slug);
  const muda = mudaPerfil || mudaSetor;
  const recusada = previa.kind === "ready" && !previa.data.permitida;

  // O formulário é o mesmo entre aberturas: cada abertura começa do que a pessoa tem agora, sem erro antigo.
  useEffect(() => {
    if (!aberta) return;
    setAviso(null);
    setPrevia({ kind: "idle" });
    pedido.current += 1;
    form.setFields([
      { name: "nome", value: aberta.nome, errors: [] },
      { name: "cargo", value: aberta.cargo ?? "", errors: [] },
      { name: "perfil", value: aberta.perfil, errors: [] },
      { name: "setor", value: aberta.setor_slug ?? undefined, errors: [] },
    ]);
  }, [aberta, form]);

  // A prévia sai do `switch` a cada escolha; uma resposta antiga não troca a de uma escolha mais nova.
  const pedirPrevia = useCallback(
    (novoPerfil: Perfil | undefined, slug: string | undefined) => {
      const vez = ++pedido.current;
      form.setFields([
        { name: "perfil", errors: [] },
        { name: "setor", errors: [] },
      ]);
      if (!pessoa) return;
      const pedidoMudanca: { perfil?: Perfil; setor?: string } = {};
      if (novoPerfil && novoPerfil !== pessoa.perfil) pedidoMudanca.perfil = novoPerfil;
      if (novoPerfil !== "admin" && slug && slug !== pessoa.setor_slug) pedidoMudanca.setor = slug;
      if (!pedidoMudanca.perfil && !pedidoMudanca.setor) {
        setPrevia({ kind: "idle" });
        return;
      }
      setPrevia({ kind: "loading" });
      api.previaMudanca(pessoa.email, pedidoMudanca).then(
        (data) => {
          if (vez !== pedido.current) return;
          setPrevia({ kind: "ready", data });
          if (data.recusa && (CAMPOS_EDICAO as readonly string[]).includes(data.recusa.campo)) {
            form.setFields([{ name: data.recusa.campo as (typeof CAMPOS_EDICAO)[number], errors: [data.recusa.detail] }]);
          } else if (data.recusa) {
            form.setFields([{ name: "setor", errors: [data.recusa.detail] }]);
          }
        },
        (failure: unknown) => vez === pedido.current && setPrevia({ kind: "error", message: errorText(failure) }),
      );
    },
    [pessoa, form],
  );

  const salvar = async (valores: Edicao) => {
    if (!pessoa || sending || recusada) return;
    setSending(true);
    setAviso(null);
    form.setFields(CAMPOS_EDICAO.map((name) => ({ name, errors: [] })));
    const campos: EdicaoPessoa = { nome: valores.nome ?? "", cargo: valores.cargo ?? "" };
    if (valores.perfil && valores.perfil !== pessoa.perfil) campos.perfil = valores.perfil;
    if (valores.perfil !== "admin" && valores.setor && valores.setor !== pessoa.setor_slug) campos.setor = valores.setor;
    try {
      onSaved(await api.editarPessoa(pessoa.email, campos), pessoa);
    } catch (failure) {
      const campo = failure instanceof ApiError ? failure.campo : null;
      if (failure instanceof ApiError && campo && (CAMPOS_EDICAO as readonly string[]).includes(campo)) {
        form.setFields([{ name: campo as (typeof CAMPOS_EDICAO)[number], errors: [failure.message] }]);
        form.focusField(campo as (typeof CAMPOS_EDICAO)[number]);
      } else {
        setAviso(errorText(failure));
      }
    } finally {
      setSending(false);
    }
  };

  // Sem `rules`, o Form não tira sozinho a recusa do servidor: ela sai quando o campo muda.
  const limpar = (mudou: Edicao) => {
    form.setFields(Object.keys(mudou).map((name) => ({ name: name as keyof Edicao, errors: [] })));
    // Quem passa a administrador fica sem setor (porta 8); quem deixa de ser escolhe um (critério 32).
    if (mudou.perfil === "admin") form.setFieldValue("setor", undefined);
    // Voltando de administrador, o setor de antes volta ao campo (revisão da R3c, P3).
    else if (mudou.perfil && pessoa?.setor_slug && !form.getFieldValue("setor")) form.setFieldValue("setor", pessoa.setor_slug);
    if ("perfil" in mudou || "setor" in mudou) pedirPrevia(form.getFieldValue("perfil"), form.getFieldValue("setor"));
  };

  const bloqueio = exemplo ? SO_LEITURA : pessoa?.desativada ? DESATIVADA_NAO_MUDA : undefined;
  const ajudaSetor = bloqueio ?? (semSetor ? "O administrador não tem setor." : pessoa?.perfil === "admin" && mudaPerfil ? "Escolha o setor em que a pessoa vai entrar." : mudaSetor ? undefined : "Ao trocar, a pessoa chega ao setor novo sem limite definido.");

  return (
    <Drawer
      open={aberta !== null}
      onClose={() => !sending && onClose()}
      title="Editar pessoa"
      size={mobile ? "100%" : 440}
      destroyOnHidden
      footer={
        <Flex justify="flex-end" gap={8}>
          <Button onClick={onClose} disabled={sending}>
            Cancelar
          </Button>
          <Button type="primary" htmlType="submit" form="editar-pessoa" icon={<SaveOutlined />} loading={sending} disabled={recusada || (muda && previa.kind !== "ready")}>
            Salvar
          </Button>
        </Flex>
      }
    >
      {pessoa && (
        <Flex vertical gap={16}>
          {aviso && <Alert type="error" showIcon title={aviso} />}
          <Form<Edicao> form={form} name="editar-pessoa" layout="vertical" requiredMark={false} initialValues={{ nome: pessoa.nome, cargo: pessoa.cargo ?? "", perfil: pessoa.perfil, setor: pessoa.setor_slug ?? undefined }} onFinish={(valores) => void salvar(valores)} onValuesChange={limpar} disabled={sending}>
            <Form.Item name="nome" label="Nome">
              <Input maxLength={80} autoComplete="off" placeholder="Nome e sobrenome" />
            </Form.Item>
            <Form.Item name="cargo" label="Cargo (opcional)">
              <Input maxLength={CARGO_MAX} showCount autoComplete="off" placeholder="Ex.: Analista fiscal" />
            </Form.Item>
            <Form.Item name="perfil" label="Perfil" extra={bloqueio}>
              <Select options={PERFIS} disabled={travado} />
            </Form.Item>
            <Form.Item name="setor" label="Setor" extra={ajudaSetor}>
              <Select options={setores.map((s) => ({ value: s.slug, label: s.nome }))} placeholder={semSetor ? "Sem setor" : "Escolha o setor"} disabled={travado || semSetor} />
            </Form.Item>
          </Form>
          <Consequencias previa={previa} onRetry={() => pedirPrevia(perfil, setor)} />
          <Descriptions column={1} size="small" items={[{ key: "email", label: "E-mail", children: pessoa.email }]} />
          <RemoverImagem key={pessoa.email} pessoa={pessoa} onRemovida={(salva) => onSaved(salva, pessoa)} />
        </Flex>
      )}
    </Drawer>
  );
}

/**
 * "Remover imagem" (R3c, critério 46): só quando a pessoa tem imagem, com a confirmação dentro do painel.
 * O administrador não envia imagem por outra pessoa.
 */
function RemoverImagem({ pessoa, onRemovida }: { pessoa: PessoaCadastro; onRemovida: (pessoa: Salva) => void }) {
  const [confirmando, setConfirmando] = useState(false);
  const [removendo, setRemovendo] = useState(false);
  const [erro, setErro] = useState<string | null>(null);
  if (!pessoa.avatar.imagem) return null;
  const remover = async () => {
    setRemovendo(true);
    setErro(null);
    try {
      onRemovida(await api.removerImagemDe(pessoa.email));
    } catch (failure) {
      setErro(failure instanceof ApiError ? failure.message : "Não foi possível remover a imagem agora.");
    } finally {
      setRemovendo(false);
    }
  };
  return (
    <Flex vertical gap={8}>
      <Flex align="center" gap={12}>
        <PessoaAvatar avatar={pessoa.avatar} size={40} />
        <Typography.Text>{`${pessoa.nome} usa uma imagem no avatar.`}</Typography.Text>
      </Flex>
      {erro && <Alert type="error" showIcon title={erro} role="alert" />}
      {confirmando ? (
        <Alert
          type="warning"
          showIcon
          title={`Remover a imagem de ${pessoa.nome}?`}
          description="O avatar volta a ser o desenho, com a cor escolhida."
          action={
            <Flex vertical gap={6}>
              <Button size="small" danger icon={<DeleteOutlined />} loading={removendo} onClick={() => void remover()}>
                Remover
              </Button>
              <Button size="small" onClick={() => setConfirmando(false)} disabled={removendo}>
                Cancelar
              </Button>
            </Flex>
          }
        />
      ) : (
        <Button icon={<DeleteOutlined />} onClick={() => setConfirmando(true)} style={{ alignSelf: "flex-start" }}>
          Remover imagem
        </Button>
      )}
    </Flex>
  );
}

function criada(pessoa: PessoaCadastro): ReactNode {
  if (pessoa.perfil === "admin") return `${pessoa.nome} entrou no cadastro como administrador.`;
  return `Cadastro de ${pessoa.nome} criado sem limite definido. O gestor ${pessoa.setor_do} define o limite.`;
}

/** A mensagem de "Salvar" (critério 11): com mudança de setor, o que voltou à reserva do setor antigo. */
function salva(pessoa: Salva, antes: PessoaCadastro): string {
  if (pessoa.limite_devolvido === undefined && antes.avatar.imagem && !pessoa.avatar.imagem) return `A imagem de ${pessoa.nome} saiu; volta o desenho.`;
  if (pessoa.limite_devolvido === undefined) return "Pessoa atualizada.";
  const perfil = pessoa.perfil !== antes.perfil ? ` agora tem o perfil de ${PERFIL_LABEL[pessoa.perfil].toLowerCase()}` : "";
  if (pessoa.setor_slug === antes.setor_slug) return `${pessoa.nome}${perfil}.`;
  const chegou = pessoa.setor ? `${pessoa.nome}${perfil ? `${perfil} e` : " agora"} está ${pessoa.setor_no}, sem limite definido.` : `${pessoa.nome}${perfil}, sem setor.`;
  if (!antes.setor) return chegou;
  // O bônus dos meses seguintes que voltou, com o número da prévia (pendências antes da tag, critério 13; AD-084).
  const futuro = pessoa.bonus_futuro_devolvido ?? 0;
  if (pessoa.limite_devolvido > 0) {
    const tambem = futuro > 0 ? ` O bônus de ${fmt(futuro)} tokens de meses seguintes também voltou para a reserva ${antes.setor_do}.` : "";
    return `${chegou} ${fmt(pessoa.limite_devolvido)} tokens voltaram para a reserva ${antes.setor_do}.${tambem}`;
  }
  return `${chegou} Não havia limite, então a reserva ${antes.setor_do} não mudou.`;
}

/** O setor sem gestor ativo (critério 33): o nome de cada um e o próximo passo, no topo da tela. */
function SemGestor({ setores }: { setores: Cadastro["setores_sem_gestor"] }) {
  if (setores.length === 0) return null;
  const nomes = setores.map((s) => s.nome);
  const lista = nomes.length === 1 ? nomes[0] : `${nomes.slice(0, -1).join(", ")} e ${nomes[nomes.length - 1]}`;
  return (
    <Alert
      type="warning"
      showIcon
      icon={<TeamOutlined />}
      role="status"
      title={`${nomes.length === 1 ? "Setor sem gestor" : "Setores sem gestor"}: ${lista}.`}
      description="Escolha uma pessoa do setor e mude o perfil para gestor. Até lá, ninguém muda limite nem dá bônus nele; os limites já dados continuam valendo."
    />
  );
}

function desativada(pessoa: PessoaCadastro & { limite_devolvido: number }): string {
  if (pessoa.perfil === "admin") return `${pessoa.nome} não entra mais.`;
  if (pessoa.limite_devolvido > 0) return `${pessoa.nome} não entra mais. ${fmt(pessoa.limite_devolvido)} tokens voltaram para a reserva ${pessoa.setor_do}.`;
  return `${pessoa.nome} não entra mais. Não havia limite, então a reserva ${pessoa.setor_do} não mudou.`;
}

// ---------------------------------------------------------------- página
export function Pessoas() {
  const { message } = App.useApp();
  const [load, setLoad] = useState<Load>({ kind: "loading" });
  const [novaAberta, setNovaAberta] = useState(false);
  const [editando, setEditando] = useState<PessoaCadastro | null>(null);
  const atualizarPessoa = useAtualizarPessoa();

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

  // Salvo, o painel fecha e a lista é relida; se a releitura falha, a linha troca pela pessoa que voltou.
  const onSaved = async (pessoa: Salva, antes: PessoaCadastro) => {
    setEditando(null);
    message.success({ content: salva(pessoa, antes), duration: 6 });
    // O administrador que corrige o próprio nome vê o nome novo no menu e no cabeçalho (critério 28).
    if (pessoa.voce) void api.sessao().then((sessao) => atualizarPessoa(sessao.pessoa), () => undefined);
    try {
      setLoad({ kind: "ready", data: await api.pessoas() });
    } catch {
      setLoad((atual) => (atual.kind === "ready" ? { kind: "ready", data: { ...atual.data, pessoas: atual.data.pessoas.map((p) => (p.email === pessoa.email ? pessoa : p)) } } : atual));
      message.warning("Não foi possível atualizar a lista agora.");
    }
  };

  // A falha deixa a linha como estava e diz por quê (critério 29); o sucesso relê a lista e o resumo.
  const onDesativar = async (row: PessoaCadastro) => {
    let pessoa: PessoaCadastro & { limite_devolvido: number };
    try {
      pessoa = await api.desativarPessoa(row.email);
    } catch (failure) {
      message.error({ content: errorText(failure), duration: 6 });
      return;
    }
    message.success({ content: desativada(pessoa), duration: 6 });
    try {
      setLoad({ kind: "ready", data: await api.pessoas() });
    } catch {
      setLoad((atual) => (atual.kind === "ready" ? { kind: "ready", data: { ...atual.data, pessoas: atual.data.pessoas.map((p) => (p.email === pessoa.email ? pessoa : p)) } } : atual));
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
          {load.data.setores_sem_gestor.length > 0 && (
            <Col xs={24}>
              <SemGestor setores={load.data.setores_sem_gestor} />
            </Col>
          )}
          <Col xs={24}>
            <Resumo resumo={load.data.resumo} />
          </Col>
          <Col xs={24}>
            <Lista pessoas={load.data.pessoas} onDesativar={onDesativar} onEditar={setEditando} />
          </Col>
        </Row>
      )}
      <EditarPessoaDrawer pessoa={editando} setores={load.kind === "ready" ? load.data.setores : []} onClose={() => setEditando(null)} onSaved={(pessoa, antes) => void onSaved(pessoa, antes)} />
      {load.kind === "ready" && <NovaPessoaDrawer open={novaAberta} setores={load.data.setores} onClose={() => setNovaAberta(false)} onCreated={(pessoa) => void onCreated(pessoa)} />}
    </>
  );
}
