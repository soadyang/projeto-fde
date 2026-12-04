import { SaveOutlined, SlidersOutlined, TeamOutlined } from "@ant-design/icons";
import { Button, Card, Col, Empty, Flex, Grid, InputNumber, Row, Skeleton, Table, Tag, Typography, theme } from "antd";
import { useCallback, useEffect, useState, type ReactNode } from "react";
import { api, ApiError, isProprio, type PessoaUso, type ResumoSetor, type SetorUso, type UsoEquipe } from "@/api";
import { CountUp, Reveal } from "@/components/motion";
import { BlockError } from "@/pages/Uso";
import { useThemeState } from "@/theme/theme-context";
import { tint } from "@/theme/accents";

const fmt = (n: number) => Math.round(n).toLocaleString("pt-BR");
const errorText = (failure: unknown) => (failure instanceof ApiError ? failure.message : "Não foi possível concluir agora.");

type Load = { kind: "loading" } | { kind: "error"; message: string } | { kind: "ready"; data: UsoEquipe };

// ---------------------------------------------------------------- campo de tokens com "Salvar"
/**
 * Um número inteiro de tokens editado na linha. Ao salvar, a frase de recusa do servidor fica
 * junto do campo e o valor volta ao anterior (critério 57).
 */
function TokenField({ label, value, allowEmpty, versao, onSave }: { label: string; value: number | null; allowEmpty: boolean; versao: number; onSave: (tokens: number | null) => Promise<void> }) {
  const [draft, setDraft] = useState<number | null>(value);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => setDraft(value), [value]);
  // Outra gravação da tela que deu certo tira a frase de recusa que ficou de antes.
  useEffect(() => setError(null), [versao]);

  const changed = draft !== value;
  const valid = draft !== null || allowEmpty;
  const save = async () => {
    if (!changed || !valid || saving) return;
    setSaving(true);
    setError(null);
    try {
      await onSave(draft);
    } catch (failure) {
      setError(errorText(failure));
      setDraft(value);
    } finally {
      setSaving(false);
    }
  };

  return (
    <Flex vertical gap={4} style={{ minWidth: 0 }}>
      <Flex gap={8} align="center">
        <InputNumber
          value={draft}
          min={0}
          step={1000}
          precision={0}
          status={error ? "error" : undefined}
          placeholder={allowEmpty ? "sem limite" : "sem teto"}
          aria-label={label}
          disabled={saving}
          onChange={(next) => {
            setError(null);
            setDraft(next === null ? null : Math.trunc(Number(next)));
          }}
          onPressEnter={() => void save()}
          style={{ width: 150 }}
        />
        <Button icon={<SaveOutlined />} onClick={() => void save()} loading={saving} disabled={!changed || !valid} aria-label={`Salvar ${label.charAt(0).toLowerCase()}${label.slice(1)}`}>
          Salvar
        </Button>
      </Flex>
      {error && (
        <Typography.Text type="danger" role="alert" style={{ fontSize: 12, maxWidth: 320 }}>
          {error}
        </Typography.Text>
      )}
    </Flex>
  );
}

// ---------------------------------------------------------------- peças
function Numero({ label, value, onAccent, focal }: { label: string; value: number | null; onAccent: boolean; focal?: boolean }) {
  const { token } = theme.useToken();
  const fg = onAccent ? token.colorTextLightSolid : undefined;
  return (
    <Flex vertical gap={2}>
      <Typography.Text style={{ fontSize: 13, color: onAccent ? tint(token.colorTextLightSolid, 0.75) : token.colorTextSecondary }}>{label}</Typography.Text>
      <Typography.Text style={{ fontSize: focal ? 30 : 20, fontWeight: focal ? 700 : 600, lineHeight: 1.27, color: fg }}>
        {value === null ? "—" : <CountUp value={value} format={fmt} />}
        <span style={{ fontSize: focal ? 16 : 14, fontWeight: 500 }}> tokens</span>
      </Typography.Text>
    </Flex>
  );
}

function Resumo({ titulo, resumo, aviso, index = 0 }: { titulo: ReactNode; resumo: ResumoSetor; aviso?: string | null; index?: number }) {
  const { token } = theme.useToken();
  const { mode } = useThemeState();
  const onAccent = mode === "dark";
  return (
    <Reveal index={index}>
      <Card
        title={titulo}
        style={{ background: onAccent ? token.colorPrimary : undefined, border: onAccent ? "none" : undefined }}
        styles={{ header: onAccent ? { color: token.colorTextLightSolid, borderBottomColor: tint(token.colorTextLightSolid, 0.15) } : undefined, body: { padding: 20 } }}
      >
        <Flex gap={32} wrap align="flex-end">
          <Numero label="Reserva" value={resumo.reserve_tokens} onAccent={onAccent} focal />
          <Numero label="Teto" value={resumo.monthly_cap_tokens} onAccent={onAccent} />
          <Numero label="Distribuído" value={resumo.distributed_tokens} onAccent={onAccent} />
        </Flex>
        {aviso && (
          <Typography.Text strong style={{ display: "block", marginTop: 12, color: onAccent ? token.colorTextLightSolid : undefined }} id="cap-notice">
            {aviso}
          </Typography.Text>
        )}
      </Card>
    </Reveal>
  );
}

function PageTitle({ subtitle }: { subtitle: string }) {
  return (
    <div style={{ margin: "4px 0 20px" }}>
      <Typography.Title level={2} style={{ margin: 0, fontWeight: 700 }}>
        Limites
      </Typography.Title>
      <Typography.Text type="secondary">{subtitle}</Typography.Text>
    </div>
  );
}

function LoadingView() {
  return (
    <Row gutter={[16, 16]}>
      <Col xs={24}>
        <Card styles={{ body: { padding: 20 } }}>
          <Skeleton active title={{ width: "30%" }} paragraph={{ rows: 2, width: ["60%", "40%"] }} />
        </Card>
      </Col>
      <Col xs={24}>
        <Card styles={{ body: { padding: 20 } }}>
          <Skeleton active title={false} paragraph={{ rows: 5 }} />
        </Card>
      </Col>
    </Row>
  );
}

// ---------------------------------------------------------------- gestor
/** Em 390 px a tabela esconderia o campo atrás da rolagem lateral: vira uma lista, um bloco por linha. */
function Linhas<T>({ rows, rowKey, render }: { rows: T[]; rowKey: (row: T) => string; render: (row: T) => ReactNode }) {
  const { token } = theme.useToken();
  return (
    <Flex vertical role="list">
      {rows.map((row, index) => (
        <div key={rowKey(row)} role="listitem" style={{ padding: "14px 0", borderTop: index === 0 ? undefined : `1px solid ${token.colorBorderSecondary}` }}>
          {render(row)}
        </div>
      ))}
    </Flex>
  );
}

function PessoaNome({ row }: { row: PessoaUso }) {
  return (
    <Flex vertical style={{ minWidth: 0 }}>
      <Flex gap={8} align="center">
        <span>{row.name}</span>
        {row.role === "gestor" && (
          <Tag variant="filled" style={{ margin: 0, borderRadius: 999 }}>
            gestor
          </Tag>
        )}
      </Flex>
      <Typography.Text type="secondary" style={{ fontSize: 12 }} ellipsis>
        {row.email}
      </Typography.Text>
    </Flex>
  );
}

function Gestor({ sector: initial }: { sector: SetorUso }) {
  const mobile = !Grid.useBreakpoint().md;
  const [sector, setSector] = useState(initial);
  useEffect(() => setSector(initial), [initial]);
  const [versao, setVersao] = useState(0);

  const salvar = async (person: PessoaUso, tokens: number | null) => {
    const saved = await api.definirLimite(person.email, tokens);
    setVersao((n) => n + 1);
    // A tela mostra o teto, o distribuído e a reserva que a resposta devolve (critério 56).
    setSector((atual) => ({
      ...atual,
      ...saved.sector,
      people: atual.people.map((row) => (row.email === person.email ? { ...row, monthly_limit_tokens: saved.monthly_limit_tokens } : row)),
    }));
  };

  return (
    <Row gutter={[16, 16]}>
      <Col xs={24}>
        <Resumo
          titulo={
            <Flex align="center" gap={8}>
              <TeamOutlined />
              <span>{sector.name}</span>
            </Flex>
          }
          resumo={sector}
          aviso={sector.cap_notice}
        />
      </Col>
      <Col xs={24}>
        <Reveal index={1}>
          <Card title="Limite de cada pessoa na rota forte" styles={{ body: { padding: 20 } }}>
            {sector.people.length === 0 ? (
              <Empty image={<TeamOutlined style={{ fontSize: 32 }} />} description="Nenhuma pessoa neste setor." />
            ) : mobile ? (
              <Linhas
                rows={sector.people}
                rowKey={(row) => row.email}
                render={(row) => (
                  <Flex vertical gap={8}>
                    <Flex justify="space-between" gap={12} align="flex-start">
                      <PessoaNome row={row} />
                      <Typography.Text type="secondary" className="tabular" style={{ flexShrink: 0, fontSize: 13 }}>
                        gasto {fmt(row.spent_strong_tokens)}
                      </Typography.Text>
                    </Flex>
                    <TokenField label={`Limite de ${row.name}`} value={row.monthly_limit_tokens} allowEmpty versao={versao} onSave={(tokens) => salvar(row, tokens)} />
                  </Flex>
                )}
              />
            ) : (
              <Table<PessoaUso>
                size="small"
                rowKey="email"
                pagination={false}
                dataSource={sector.people}
                scroll={{ x: 560 }}
                columns={[
                  {
                    title: "Pessoa",
                    dataIndex: "name",
                    render: (_name: string, row) => <PessoaNome row={row} />,
                  },
                  { title: "Gasto no mês", dataIndex: "spent_strong_tokens", align: "right", render: (n: number) => <span className="tabular">{fmt(n)} tokens</span> },
                  {
                    title: "Limite mensal (tokens)",
                    key: "limite",
                    render: (_: unknown, row) => <TokenField label={`Limite de ${row.name}`} value={row.monthly_limit_tokens} allowEmpty versao={versao} onSave={(tokens) => salvar(row, tokens)} />,
                  },
                ]}
              />
            )}
            <Typography.Text type="secondary" style={{ display: "block", marginTop: 12, fontSize: 12 }}>
              Apagar o número e salvar deixa a pessoa sem limite e devolve o valor à reserva.
            </Typography.Text>
          </Card>
        </Reveal>
      </Col>
    </Row>
  );
}

// ---------------------------------------------------------------- administrador
function Admin({ sectors: initial }: { sectors: SetorUso[] }) {
  const mobile = !Grid.useBreakpoint().md;
  const [sectors, setSectors] = useState(initial);
  useEffect(() => setSectors(initial), [initial]);
  const [versao, setVersao] = useState(0);

  const salvar = async (slug: string, tokens: number | null) => {
    if (tokens === null) return;
    const saved = await api.definirTeto(slug, tokens);
    setVersao((n) => n + 1);
    setSectors((atual) => atual.map((row) => (row.slug === slug ? { ...row, ...saved, cap_notice: null } : row)));
  };

  const total: ResumoSetor = sectors.reduce(
    (acc, row) => ({
      monthly_cap_tokens: (acc.monthly_cap_tokens ?? 0) + (row.monthly_cap_tokens ?? 0),
      effective_cap_tokens: null,
      distributed_tokens: acc.distributed_tokens + row.distributed_tokens,
      reserve_tokens: (acc.reserve_tokens ?? 0) + (row.reserve_tokens ?? 0),
    }),
    { monthly_cap_tokens: 0, effective_cap_tokens: null, distributed_tokens: 0, reserve_tokens: 0 },
  );
  const semTeto = sectors.filter((row) => row.monthly_cap_tokens === null).length;

  return (
    <Row gutter={[16, 16]}>
      <Col xs={24}>
        <Resumo
          titulo={
            <Flex align="center" gap={8}>
              <SlidersOutlined />
              <span>Empresa, somando os setores</span>
            </Flex>
          }
          resumo={total}
          aviso={semTeto > 0 ? `${semTeto} ${semTeto === 1 ? "setor ainda sem teto" : "setores ainda sem teto"}: a rota forte fica parada para quem é de lá.` : null}
        />
      </Col>
      <Col xs={24}>
        <Reveal index={1}>
          <Card title="Teto mensal de cada setor" styles={{ body: { padding: 20 } }}>
            {mobile ? (
              <Linhas
                rows={sectors}
                rowKey={(row) => row.slug}
                render={(row) => (
                  <Flex vertical gap={8}>
                    <Flex justify="space-between" gap={12} align="baseline">
                      <Typography.Text strong>{row.name}</Typography.Text>
                      <Typography.Text type="secondary" className="tabular" style={{ fontSize: 13 }}>
                        {row.monthly_cap_tokens === null ? "sem teto" : `distribuído ${fmt(row.distributed_tokens)} · reserva ${row.reserve_tokens === null ? "—" : fmt(row.reserve_tokens)}`}
                      </Typography.Text>
                    </Flex>
                    <TokenField label={`Teto de ${row.name}`} value={row.monthly_cap_tokens} allowEmpty={false} versao={versao} onSave={(tokens) => salvar(row.slug, tokens)} />
                  </Flex>
                )}
              />
            ) : (
            <Table<SetorUso>
              size="small"
              rowKey="slug"
              pagination={false}
              dataSource={sectors}
              scroll={{ x: 600 }}
              columns={[
                { title: "Setor", dataIndex: "name", render: (name: string, row) => <Flex vertical><span>{name}</span>{row.monthly_cap_tokens === null && <Typography.Text type="secondary" style={{ fontSize: 12 }}>sem teto</Typography.Text>}</Flex> },
                {
                  title: "Teto (tokens)",
                  key: "teto",
                  render: (_: unknown, row) => <TokenField label={`Teto de ${row.name}`} value={row.monthly_cap_tokens} allowEmpty={false} versao={versao} onSave={(tokens) => salvar(row.slug, tokens)} />,
                },
                { title: "Distribuído", dataIndex: "distributed_tokens", align: "right", render: (n: number) => <span className="tabular">{fmt(n)}</span> },
                { title: "Reserva", dataIndex: "reserve_tokens", align: "right", render: (n: number | null) => <span className="tabular">{n === null ? "—" : fmt(n)}</span> },
              ]}
            />
            )}
          </Card>
        </Reveal>
      </Col>
    </Row>
  );
}

// ---------------------------------------------------------------- página
export function Limites() {
  const [load, setLoad] = useState<Load>({ kind: "loading" });
  const fetchData = useCallback(() => {
    setLoad({ kind: "loading" });
    api
      .uso()
      .then((data) => (isProprio(data) ? setLoad({ kind: "error", message: "Esta tela é do gestor e do administrador." }) : setLoad({ kind: "ready", data })))
      .catch((failure: unknown) => setLoad({ kind: "error", message: errorText(failure) }));
  }, []);
  useEffect(fetchData, [fetchData]);

  const admin = load.kind === "ready" && load.data.company !== undefined;
  const subtitle = load.kind !== "ready" ? "Teto do setor e limite de cada pessoa na rota forte" : admin ? "O teto de cada setor na rota forte. O gestor distribui dentro dele." : "Distribua o teto do setor entre as pessoas. O limite vale todo mês.";

  return (
    <>
      <PageTitle subtitle={subtitle} />
      {load.kind === "loading" && <LoadingView />}
      {load.kind === "error" && (
        <Card styles={{ body: { padding: 20 } }}>
          <BlockError message={load.message} onRetry={fetchData} />
        </Card>
      )}
      {load.kind === "ready" && (admin ? <Admin sectors={load.data.sectors} /> : load.data.sectors[0] ? <Gestor sector={load.data.sectors[0]} /> : <Empty description="Nenhum setor para mostrar." />)}
    </>
  );
}
