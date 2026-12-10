import { ClearOutlined, GiftOutlined, InfoCircleOutlined, RiseOutlined, SafetyCertificateOutlined, SaveOutlined, SlidersOutlined, TeamOutlined } from "@ant-design/icons";
import { App, Button, Card, Col, Empty, Flex, Grid, Input, InputNumber, Modal, Popconfirm, Row, Skeleton, Table, Tooltip, Typography, theme, type InputRef } from "antd";
import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import { api, ApiError, isProprio, type PessoaUso, type ResumoSetor, type SetorUso, type UsoEquipe } from "@/api";
import { PessoaAvatar } from "@/components/PessoaAvatar";
import { MarcaDesativada } from "@/components/Desativada";
import { FaixaTag } from "@/components/Faixa";
import { CountUp, Reveal } from "@/components/motion";
import { BlockError, monthLabel } from "@/pages/Uso";
import { useThemeState } from "@/theme/theme-context";
import { tint } from "@/theme/accents";
import { Ajuda } from "@/components/Ajuda";

const fmt = (n: number) => Math.round(n).toLocaleString("pt-BR");
const errorText = (failure: unknown) => (failure instanceof ApiError ? failure.message : "Não foi possível concluir agora.");

type Load = { kind: "loading" } | { kind: "error"; message: string } | { kind: "ready"; data: UsoEquipe };

/** A frase de recusa do servidor, junto do campo ou da linha que a pediu (critérios 57, 11 e 32). */
function FraseRecusa({ texto, maxWidth }: { texto: string; maxWidth?: number }) {
  return (
    <Typography.Text type="danger" role="alert" style={{ fontSize: 12, maxWidth }}>
      {texto}
    </Typography.Text>
  );
}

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
      {error && <FraseRecusa texto={error} maxWidth={320} />}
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

/**
 * O teto mostrado é o do mês, para teto menos distribuído ser a reserva (critério 21). Com bônus de
 * setor no mês, a linha de baixo diz quanto é bônus e qual é o teto de todo mês.
 */
function Resumo({ titulo, resumo, aviso, index = 0 }: { titulo: ReactNode; resumo: ResumoSetor & { bonus_tokens: number }; aviso?: string | null; index?: number }) {
  const { token } = theme.useToken();
  const { mode } = useThemeState();
  const onAccent = mode === "dark";
  const comBonus = resumo.bonus_tokens > 0;
  return (
    <Reveal index={index}>
      <Card
        title={titulo}
        style={{ background: onAccent ? token.colorPrimary : undefined, border: onAccent ? "none" : undefined }}
        styles={{ header: onAccent ? { color: token.colorTextLightSolid, borderBottomColor: tint(token.colorTextLightSolid, 0.15) } : undefined, body: { padding: 20 } }}
      >
        <Flex gap={32} wrap align="flex-end">
          <Numero label="Reserva" value={resumo.reserve_tokens} onAccent={onAccent} focal />
          <Numero label={comBonus ? "Teto do mês" : "Teto"} value={resumo.effective_cap_tokens} onAccent={onAccent} />
          <Numero label="Distribuído" value={resumo.distributed_tokens} onAccent={onAccent} />
        </Flex>
        {comBonus && (
          <Typography.Text className="tabular" style={{ display: "block", marginTop: 12, fontSize: 13, color: onAccent ? tint(token.colorTextLightSolid, 0.75) : token.colorTextSecondary }}>
            <RiseOutlined /> Bônus do mês {fmt(resumo.bonus_tokens)} · Teto de todo mês {resumo.monthly_cap_tokens === null ? "—" : fmt(resumo.monthly_cap_tokens)}
          </Typography.Text>
        )}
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
      <Flex align="center" gap={6}>
        <Typography.Title level={2} style={{ margin: 0, fontWeight: 700 }}>
          Limites
        </Typography.Title>
        <Ajuda chave="limites" />
      </Flex>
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
    <Flex align="center" gap={10} style={{ minWidth: 0 }}>
      <PessoaAvatar avatar={row.avatar} size={32} />
      <Flex vertical style={{ minWidth: 0 }}>
        <Flex gap={8} align="center" wrap>
          <span>{row.name}</span>
          {row.role === "gestor" && (
            <Typography.Text type="secondary" style={{ fontSize: 12 }}>
              <SafetyCertificateOutlined aria-hidden /> gestor
            </Typography.Text>
          )}
          <FaixaTag faixa={row.faixa} />
          {row.desativada && <MarcaDesativada />}
        </Flex>
        {row.cargo && <Typography.Text style={{ fontSize: 13 }}>{row.cargo}</Typography.Text>}
        <Typography.Text type="secondary" style={{ fontSize: 12 }} ellipsis>
          {row.email}
        </Typography.Text>
      </Flex>
    </Flex>
  );
}

const SEM_RESERVA = "A reserva do setor está em zero. Para dar bônus, reduza o limite de outra pessoa ou peça ao administrador para subir o teto do mês.";
const SEM_LIMITE = "Defina o limite antes de dar o bônus.";
const DESATIVADA = "Pessoa desativada não recebe limite nem bônus.";

/** No lugar do campo de limite e dos botões da linha da desativada: só a frase, sem controle desligado (critério 32). */
function SemControles() {
  return (
    <Typography.Text type="secondary" style={{ fontSize: 13 }}>
      <InfoCircleOutlined /> {DESATIVADA}
    </Typography.Text>
  );
}

/** "Bônus do mês" e o limite ou o teto do mês só aparecem com bônus no mês (critérios 8 e 21). */
function BonusDoMes({ bonus, rotulo, efetivo }: { bonus: number; rotulo: string; efetivo: number | null }) {
  if (bonus <= 0) return null;
  return (
    <Typography.Text type="secondary" className="tabular" style={{ fontSize: 12 }}>
      Bônus do mês {fmt(bonus)} · {rotulo} {efetivo === null ? "—" : fmt(efetivo)}
    </Typography.Text>
  );
}

type Confirmacao = { titulo: string; frase: string; onConfirm: () => Promise<void> };

/**
 * Botão da linha que abre um diálogo, ou, com `confirmar`, uma confirmação (`Popconfirm`) com o próprio
 * rótulo no botão de confirmar. Com `dica`, fica desligado e explica o motivo no ponteiro e no foco (AD-045).
 */
function BotaoComDica({ icon, rotulo, ariaLabel, disabled, dica, onOpen, confirmar }: { icon: ReactNode; rotulo: string; ariaLabel: string; disabled: boolean; dica: string | null; onOpen?: () => void; confirmar?: Confirmacao }) {
  const off = disabled || dica !== null;
  const button = (
    <Button icon={icon} onClick={onOpen} disabled={off} aria-label={ariaLabel} style={off ? { pointerEvents: "none" } : undefined}>
      {rotulo}
    </Button>
  );
  if (confirmar && !off) {
    // Com uma promessa no `onConfirm`, o antd mostra o carregando no botão e fecha quando ela termina.
    return (
      <Popconfirm title={confirmar.titulo} description={confirmar.frase} okText={rotulo} cancelText="Cancelar" okButtonProps={{ icon }} onConfirm={confirmar.onConfirm}>
        {button}
      </Popconfirm>
    );
  }
  if (dica === null) return button;
  // Botão desligado não recebe foco nem ponteiro: quem os recebe é o invólucro, que abre a dica.
  return (
    <Tooltip title={dica} trigger={["hover", "focus"]}>
      <span tabIndex={0} className="dica-foco" role="group" aria-label={`${ariaLabel}: ${dica}`} style={{ display: "inline-block", cursor: "not-allowed", borderRadius: 8 }}>
        {button}
      </span>
    </Tooltip>
  );
}

/**
 * "Dar bônus" na linha. Desligado sem limite ou sem teto (com a explicação no ponteiro e no foco,
 * critério 15) e com a reserva em zero (a frase fica no cartão, critério 14).
 */
function BotaoBonus({ row, semTeto, semReserva, onOpen }: { row: PessoaUso; semTeto: boolean; semReserva: boolean; onOpen: () => void }) {
  const semLimite = semTeto || row.monthly_limit_tokens === null;
  return <BotaoComDica icon={<GiftOutlined />} rotulo="Dar bônus" ariaLabel={`Dar bônus a ${row.name}`} disabled={semReserva} dica={semLimite ? SEM_LIMITE : null} onOpen={onOpen} />;
}

/**
 * Tokens inteiros digitados no diálogo: só dígitos, ou milhar com ponto como a tela escreve ("1.000").
 * Vírgula, decimal ou sinal não viram outro número: devolvem nulo e o botão fica desligado (critério 12).
 */
function tokensDoTexto(texto: string): number | null {
  const t = texto.trim();
  if (!/^\d+$/.test(t) && !/^\d{1,3}(\.\d{3})+$/.test(t)) return null;
  const n = Number(t.replace(/\./g, ""));
  return Number.isSafeInteger(n) && n > 0 ? n : null;
}

/**
 * Diálogo de um bônus do mês: o campo de tokens, a frase de que não se desfaz e a recusa da API junto
 * do campo (critérios 9 a 13; 22 a 24). `alvo` nulo fecha; trocar de alvo limpa o campo.
 */
function DialogoTokens({ alvo, titulo, okText, icon, linha, frase, onClose, onConfirm }: { alvo: string | null; titulo: string; okText: string; icon: ReactNode; linha: ReactNode; frase: string; onClose: () => void; onConfirm: (tokens: number) => Promise<void> }) {
  const [texto, setTexto] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const campo = useRef<InputRef>(null);
  useEffect(() => {
    setTexto("");
    setError(null);
  }, [alvo]);

  const tokens = tokensDoTexto(texto);
  const enviar = async () => {
    if (alvo === null || tokens === null || sending) return;
    setSending(true);
    setError(null);
    try {
      await onConfirm(tokens);
    } catch (failure) {
      setError(errorText(failure));
      // O foco volta ao campo, junto da frase de recusa, para corrigir o valor pelo teclado.
      campo.current?.focus();
    } finally {
      setSending(false);
    }
  };

  return (
    <Modal
      open={alvo !== null}
      title={titulo}
      okText={okText}
      cancelText="Cancelar"
      okButtonProps={{ disabled: tokens === null, icon }}
      confirmLoading={sending}
      onOk={() => void enviar()}
      onCancel={() => !sending && onClose()}
      destroyOnHidden
      focusable={{ focusTriggerAfterClose: true }}
    >
      <Flex vertical gap={12}>
        <Typography.Text>{linha}</Typography.Text>
        <Flex vertical gap={4}>
          {/* Só leitura enquanto envia, e não desligado, para o foco ficar no campo. */}
          <Input
            ref={campo}
            value={texto}
            inputMode="numeric"
            status={error ? "error" : undefined}
            placeholder="tokens"
            aria-label="Bônus em tokens"
            readOnly={sending}
            autoFocus
            onChange={(event) => {
              setError(null);
              setTexto(event.target.value);
            }}
            onPressEnter={() => void enviar()}
            style={{ width: 180 }}
          />
          {error && <FraseRecusa texto={error} />}
        </Flex>
        <Typography.Text type="secondary" style={{ fontSize: 13 }}>
          <InfoCircleOutlined /> {frase}
        </Typography.Text>
      </Flex>
    </Modal>
  );
}

function Gestor({ sector: initial, month, onRefresh }: { sector: SetorUso; month: string; onRefresh: () => Promise<void> }) {
  const mobile = !Grid.useBreakpoint().md;
  const { message } = App.useApp();
  const [sector, setSector] = useState(initial);
  useEffect(() => setSector(initial), [initial]);
  const [versao, setVersao] = useState(0);
  const [bonusPara, setBonusPara] = useState<PessoaUso | null>(null);

  // A resposta do PUT e do POST não traz o estado da pessoa; a tela relê "Uso" sem o carregando (A2).
  const reler = () => onRefresh().catch(() => void message.warning("Não foi possível atualizar a tela agora."));

  const salvar = async (person: PessoaUso, tokens: number | null) => {
    const saved = await api.definirLimite(person.email, tokens);
    setVersao((n) => n + 1);
    // A tela mostra o teto, o distribuído e a reserva que a resposta devolve (critério 56).
    setSector((atual) => ({
      ...atual,
      ...saved.sector,
      people: atual.people.map((row) => (row.email === person.email ? { ...row, monthly_limit_tokens: saved.monthly_limit_tokens, effective_limit_tokens: saved.effective_limit_tokens } : row)),
    }));
    void reler();
  };

  const darBonus = async (person: PessoaUso, tokens: number) => {
    const granted = await api.darBonus(person.email, tokens);
    setBonusPara(null);
    setVersao((n) => n + 1);
    message.success(`Bônus de ${fmt(granted.tokens)} tokens para ${person.name}.`);
    setSector((atual) => ({
      ...atual,
      ...granted.sector,
      people: atual.people.map((row) => (row.email === person.email ? { ...row, effective_limit_tokens: granted.effective_limit_tokens } : row)),
    }));
    await reler();
  };

  // A recusa de "Zerar limite" fica junto da linha; o limite não muda, porque `salvar` só mexe depois da resposta (critério 32).
  const [recusaZerar, setRecusaZerar] = useState<{ email: string; texto: string } | null>(null);
  // Outra gravação da tela que deu certo tira a recusa que ficou de antes, como no campo de limite.
  useEffect(() => setRecusaZerar(null), [versao]);
  const zerar = async (person: PessoaUso) => {
    setRecusaZerar(null);
    try {
      await salvar(person, 0);
    } catch (failure) {
      setRecusaZerar({ email: person.email, texto: errorText(failure) });
    }
  };

  const semTeto = sector.monthly_cap_tokens === null;
  const semReserva = !semTeto && (sector.reserve_tokens ?? 0) <= 0;
  // Quem mudou de setor vem em "Uso" pelo turno gravado aqui, mas o limite dela é do setor novo (R3c, critério 12).
  const pessoas = sector.people.filter((row) => !row.mudou_de_setor);
  const acoes = (row: PessoaUso) => (
    <Flex vertical gap={4} align="flex-start">
      <Flex gap={8} wrap>
        <BotaoBonus row={row} semTeto={semTeto} semReserva={semReserva} onOpen={() => setBonusPara(row)} />
        <BotaoComDica
          icon={<ClearOutlined />}
          rotulo="Zerar limite"
          ariaLabel={`Zerar o limite de ${row.name}`}
          disabled={!row.monthly_limit_tokens}
          dica={null}
          confirmar={{ titulo: `Zerar o limite de ${row.name}?`, frase: "O valor volta à reserva do setor e a rota forte para de responder a ela, a não ser que haja bônus neste mês. O gasto do mês não muda.", onConfirm: () => zerar(row) }}
        />
      </Flex>
      {recusaZerar?.email === row.email && <FraseRecusa texto={recusaZerar.texto} maxWidth={320} />}
    </Flex>
  );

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
            {semReserva && pessoas.length > 0 && (
              <Typography.Text strong style={{ display: "block", marginBottom: 12 }}>
                <InfoCircleOutlined /> {SEM_RESERVA}
              </Typography.Text>
            )}
            {pessoas.length === 0 ? (
              <Empty image={<TeamOutlined style={{ fontSize: 32 }} />} description="Nenhuma pessoa neste setor." />
            ) : mobile ? (
              <Linhas
                rows={pessoas}
                rowKey={(row) => row.email}
                render={(row) => (
                  <Flex vertical gap={8}>
                    <Flex justify="space-between" gap={12} align="flex-start">
                      <PessoaNome row={row} />
                      <Typography.Text type="secondary" className="tabular" style={{ flexShrink: 0, fontSize: 13 }}>
                        gasto {fmt(row.spent_strong_tokens)}
                      </Typography.Text>
                    </Flex>
                    {row.desativada ? (
                      <SemControles />
                    ) : (
                      <>
                        <TokenField label={`Limite de ${row.name}`} value={row.monthly_limit_tokens} allowEmpty versao={versao} onSave={(tokens) => salvar(row, tokens)} />
                        <BonusDoMes bonus={row.bonus_tokens} rotulo="Limite do mês" efetivo={row.effective_limit_tokens} />
                        {acoes(row)}
                      </>
                    )}
                  </Flex>
                )}
              />
            ) : (
              <Table<PessoaUso>
                size="small"
                rowKey="email"
                pagination={false}
                dataSource={pessoas}
                scroll={{ x: 720 }}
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
                    render: (_: unknown, row) =>
                      row.desativada ? (
                        <SemControles />
                      ) : (
                        <Flex vertical gap={4}>
                          <TokenField label={`Limite de ${row.name}`} value={row.monthly_limit_tokens} allowEmpty versao={versao} onSave={(tokens) => salvar(row, tokens)} />
                          <BonusDoMes bonus={row.bonus_tokens} rotulo="Limite do mês" efetivo={row.effective_limit_tokens} />
                        </Flex>
                      ),
                  },
                  { title: "Ações", key: "acoes", render: (_: unknown, row) => (row.desativada ? null : acoes(row)) },
                ]}
              />
            )}
            <Typography.Text type="secondary" style={{ display: "block", marginTop: 12, fontSize: 12 }}>
              Apagar o número e salvar deixa a pessoa sem limite e devolve o valor à reserva.
            </Typography.Text>
          </Card>
        </Reveal>
      </Col>
      <DialogoTokens
        alvo={bonusPara?.email ?? null}
        titulo={bonusPara ? `Dar bônus a ${bonusPara.name}` : "Dar bônus"}
        okText="Dar bônus"
        icon={<GiftOutlined />}
        linha={
          <>
            Mês: <strong>{monthLabel(month)}</strong> · Reserva do setor: <strong className="tabular">{sector.reserve_tokens === null ? "—" : `${fmt(sector.reserve_tokens)} tokens`}</strong>
          </>
        }
        frase="O bônus vale só neste mês, sai da reserva do setor e não pode ser desfeito."
        onClose={() => setBonusPara(null)}
        onConfirm={(tokens) => (bonusPara ? darBonus(bonusPara, tokens) : Promise.resolve())}
      />
    </Row>
  );
}

// ---------------------------------------------------------------- administrador
const SEM_TETO = "Defina o teto antes de subir o teto do mês.";

function Admin({ sectors: initial, month, onRefresh }: { sectors: SetorUso[]; month: string; onRefresh: () => Promise<void> }) {
  const mobile = !Grid.useBreakpoint().md;
  const { message } = App.useApp();
  const [sectors, setSectors] = useState(initial);
  useEffect(() => setSectors(initial), [initial]);
  const [versao, setVersao] = useState(0);
  const [tetoPara, setTetoPara] = useState<SetorUso | null>(null);

  // A resposta traz o resumo do setor, não o bônus somado; a tela relê "Uso" sem o carregando (A2).
  const reler = () => onRefresh().catch(() => void message.warning("Não foi possível atualizar a tela agora."));

  const subirTeto = async (setor: SetorUso, tokens: number) => {
    const raised = await api.subirTetoDoMes(setor.slug, tokens);
    setTetoPara(null);
    setVersao((n) => n + 1);
    message.success(`Teto de ${setor.name} neste mês: ${raised.effective_cap_tokens === null ? "—" : fmt(raised.effective_cap_tokens)} tokens.`);
    const { monthly_cap_tokens, effective_cap_tokens, distributed_tokens, reserve_tokens } = raised;
    setSectors((atual) => atual.map((row) => (row.slug === setor.slug ? { ...row, monthly_cap_tokens, effective_cap_tokens, distributed_tokens, reserve_tokens } : row)));
    await reler();
  };

  const botao = (row: SetorUso) => (
    <BotaoComDica icon={<RiseOutlined />} rotulo="Subir teto do mês" ariaLabel={`Subir teto do mês de ${row.name}`} disabled={false} dica={row.monthly_cap_tokens === null ? SEM_TETO : null} onOpen={() => setTetoPara(row)} />
  );

  const salvar = async (slug: string, tokens: number | null) => {
    if (tokens === null) return;
    const saved = await api.definirTeto(slug, tokens);
    setVersao((n) => n + 1);
    setSectors((atual) => atual.map((row) => (row.slug === slug ? { ...row, ...saved, cap_notice: null } : row)));
  };

  const total: ResumoSetor & { bonus_tokens: number } = sectors.reduce(
    (acc, row) => ({
      monthly_cap_tokens: (acc.monthly_cap_tokens ?? 0) + (row.monthly_cap_tokens ?? 0),
      bonus_tokens: acc.bonus_tokens + row.bonus_tokens,
      effective_cap_tokens: (acc.effective_cap_tokens ?? 0) + (row.effective_cap_tokens ?? 0),
      distributed_tokens: acc.distributed_tokens + row.distributed_tokens,
      reserve_tokens: (acc.reserve_tokens ?? 0) + (row.reserve_tokens ?? 0),
    }),
    { monthly_cap_tokens: 0, bonus_tokens: 0, effective_cap_tokens: 0, distributed_tokens: 0, reserve_tokens: 0 },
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
                    <BonusDoMes bonus={row.bonus_tokens} rotulo="Teto do mês" efetivo={row.effective_cap_tokens} />
                    <div>{botao(row)}</div>
                  </Flex>
                )}
              />
            ) : (
            <Table<SetorUso>
              size="small"
              rowKey="slug"
              pagination={false}
              dataSource={sectors}
              scroll={{ x: 780 }}
              columns={[
                { title: "Setor", dataIndex: "name", render: (name: string, row) => <Flex vertical><span>{name}</span>{row.monthly_cap_tokens === null && <Typography.Text type="secondary" style={{ fontSize: 12 }}>sem teto</Typography.Text>}</Flex> },
                {
                  title: "Teto (tokens)",
                  key: "teto",
                  render: (_: unknown, row) => (
                    <Flex vertical gap={4}>
                      <TokenField label={`Teto de ${row.name}`} value={row.monthly_cap_tokens} allowEmpty={false} versao={versao} onSave={(tokens) => salvar(row.slug, tokens)} />
                      <BonusDoMes bonus={row.bonus_tokens} rotulo="Teto do mês" efetivo={row.effective_cap_tokens} />
                    </Flex>
                  ),
                },
                { title: "Distribuído", dataIndex: "distributed_tokens", align: "right", render: (n: number) => <span className="tabular">{fmt(n)}</span> },
                { title: "Reserva", dataIndex: "reserve_tokens", align: "right", render: (n: number | null) => <span className="tabular">{n === null ? "—" : fmt(n)}</span> },
                { title: "Teto do mês", key: "bonus", render: (_: unknown, row) => botao(row) },
              ]}
            />
            )}
          </Card>
        </Reveal>
      </Col>
      <DialogoTokens
        alvo={tetoPara?.slug ?? null}
        titulo={tetoPara ? `Subir teto do mês de ${tetoPara.name}` : "Subir teto do mês"}
        okText="Subir teto do mês"
        icon={<RiseOutlined />}
        linha={
          <>
            Mês: <strong>{monthLabel(month)}</strong> · Teto de todo mês: <strong className="tabular">{tetoPara?.monthly_cap_tokens == null ? "—" : `${fmt(tetoPara.monthly_cap_tokens)} tokens`}</strong>
          </>
        }
        frase="O teto sobe só neste mês e a diferença entra na reserva do setor. Não pode ser desfeito."
        onClose={() => setTetoPara(null)}
        onConfirm={(tokens) => (tetoPara ? subirTeto(tetoPara, tokens) : Promise.resolve())}
      />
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
  // Depois de gravar: relê sem trocar a tela pelo carregando (A2).
  const refresh = useCallback(async () => {
    const data = await api.uso();
    if (!isProprio(data)) setLoad({ kind: "ready", data });
  }, []);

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
      {load.kind === "ready" && (admin ? <Admin sectors={load.data.sectors} month={load.data.month} onRefresh={refresh} /> : load.data.sectors[0] ? <Gestor sector={load.data.sectors[0]} month={load.data.month} onRefresh={refresh} /> : <Empty description="Nenhum setor para mostrar." />)}
    </>
  );
}
