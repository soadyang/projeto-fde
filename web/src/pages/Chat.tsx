import {
  CloseOutlined,
  CloudServerOutlined,
  FilePdfOutlined,
  LoadingOutlined,
  MessageOutlined,
  PaperClipOutlined,
  PlusOutlined,
  ReloadOutlined,
  RocketOutlined,
  SafetyCertificateOutlined,
  SendOutlined,
  ThunderboltOutlined,
  UnorderedListOutlined,
} from "@ant-design/icons";
import { Alert, Button, Card, Drawer, Empty, Flex, Grid, Input, Skeleton, Tag, Tooltip, Typography, Upload, theme } from "antd";
import { AnimatePresence, motion } from "motion/react";
import { useCallback, useEffect, useLayoutEffect, useRef, useState, type ReactNode } from "react";
import { api, ApiError, ModelError, type Conversa, type Cotacao, type LinhaRota, type Rota, type Turno } from "@/api";
import { BarraUso, type ContaLoad } from "@/components/BarraUso";
import { BlockError, Dinheiro } from "@/pages/Uso";

const EMPTY_LIST = "Nenhuma conversa ainda. Escreva a primeira pergunta.";
const NEW_HINT = "Conversa nova. Escreva a primeira pergunta.";
const fmt = (n: number) => n.toLocaleString("pt-BR");
const ease = [0.22, 1, 0.36, 1] as const;

type Load<T> = { kind: "loading" } | { kind: "error"; message: string } | { kind: "ready"; data: T };
type Aberta = { turnos: Turno[]; cotacao: Cotacao };
type Anexo = { anexo_id: number; nome: string };
type Pendente = { pergunta: string; anexo: string | null; rota: LinhaRota | null };
type Falha = { pergunta: string; anexo: Anexo | null; detalhe: string };

const ROTA: Record<Rota, { label: string; icon: ReactNode; hint: string }> = {
  numero: { label: "Rota de número", icon: <CloudServerOutlined />, hint: "Respondida na máquina, sem sair da empresa." },
  simples: { label: "Rota simples", icon: <ThunderboltOutlined />, hint: "Modelo barato, não gasta o seu limite." },
  forte: { label: "Rota forte", icon: <RocketOutlined />, hint: "Modelo forte, gasta o seu limite do mês." },
};

function when(iso: string) {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "";
  return date.toLocaleString("pt-BR", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
}

const errorText = (failure: unknown) => (failure instanceof ApiError || failure instanceof ModelError ? failure.message : "Não foi possível concluir agora.");

// ---------------------------------------------------------------- peças do turno
function RotaTag({ rota, motivo }: { rota: Rota; motivo: string }) {
  const { token } = theme.useToken();
  const info = ROTA[rota];
  // A rota forte é a que gasta: preenchimento amarelo com texto on-accent (DESIGN.md).
  const style = rota === "forte" ? { background: token.colorPrimary, color: token.colorTextLightSolid } : undefined;
  return (
    <Flex align="center" gap={8} wrap>
      <Tooltip title={info.hint}>
        <Tag variant="filled" icon={info.icon} style={{ margin: 0, borderRadius: 999, fontWeight: 600, ...style }}>
          {info.label}
        </Tag>
      </Tooltip>
      <Typography.Text type="secondary" style={{ fontSize: 13 }}>
        {motivo}
      </Typography.Text>
    </Flex>
  );
}

function Pergunta({ texto, anexo }: { texto: string; anexo: string | null }) {
  const { token } = theme.useToken();
  return (
    <Flex vertical align="flex-end" gap={6}>
      {anexo && (
        <Tag icon={<FilePdfOutlined />} style={{ margin: 0, borderRadius: 999 }}>
          {anexo}
        </Tag>
      )}
      {texto && (
        <div style={{ maxWidth: "min(640px, 88%)", background: token.colorFillSecondary, borderRadius: 14, padding: "10px 14px", whiteSpace: "pre-wrap", overflowWrap: "anywhere" }}>
          {texto}
        </div>
      )}
    </Flex>
  );
}

function Entra({ children }: { children: ReactNode }) {
  return (
    <motion.div initial={{ opacity: 0, transform: "translateY(8px)" }} animate={{ opacity: 1, transform: "translateY(0px)" }} transition={{ duration: 0.3, ease }}>
      {children}
    </motion.div>
  );
}

function TurnoView({ turno, cotacao }: { turno: Turno; cotacao: Cotacao }) {
  const { token } = theme.useToken();
  return (
    <Flex vertical gap={10}>
      <Pergunta texto={turno.pergunta} anexo={turno.anexo} />
      <Flex vertical gap={8}>
        <RotaTag rota={turno.rota} motivo={turno.motivo} />
        <Typography.Paragraph style={{ margin: 0, whiteSpace: "pre-wrap", overflowWrap: "anywhere" }}>{turno.resposta}</Typography.Paragraph>
        <Flex gap={16} wrap align="flex-start" style={{ fontSize: 12, color: token.colorTextSecondary }}>
          <Typography.Text code style={{ fontSize: 12 }}>
            {turno.modelo}
          </Typography.Text>
          <span className="tabular">
            {fmt(turno.tokens_entrada)} + {fmt(turno.tokens_saida)} = {fmt(turno.tokens_total)} tokens
          </span>
          <Dinheiro custo={turno} cotacao={cotacao} />
        </Flex>
      </Flex>
    </Flex>
  );
}

function PendenteView({ pendente }: { pendente: Pendente }) {
  return (
    <Flex vertical gap={10} aria-live="polite">
      <Pergunta texto={pendente.pergunta} anexo={pendente.anexo} />
      {pendente.rota ? (
        <RotaTag rota={pendente.rota.rota} motivo={pendente.rota.motivo} />
      ) : (
        <Tag icon={<LoadingOutlined />} style={{ margin: 0, borderRadius: 999, alignSelf: "flex-start" }}>
          Escolhendo a rota
        </Tag>
      )}
      <Skeleton active title={false} paragraph={{ rows: 2, width: ["90%", "60%"] }} />
    </Flex>
  );
}

function ConversaSkeleton() {
  return (
    <Flex vertical gap={24} style={{ padding: 20 }}>
      {[0, 1].map((i) => (
        <Flex vertical gap={10} key={i}>
          <Flex justify="flex-end">
            <Skeleton.Button active style={{ width: 220, height: 40, borderRadius: 14 }} />
          </Flex>
          <Skeleton active title={{ width: 140 }} paragraph={{ rows: 3, width: ["95%", "85%", "40%"] }} />
        </Flex>
      ))}
    </Flex>
  );
}

// ---------------------------------------------------------------- lista de conversas
// Enquanto um turno ou um anexo espera, a lista fica parada: a resposta é da conversa aberta (critério 27).
function Lista({ load, ativa, ocupado, onAbrir, onNova, onRetry }: { load: Load<Conversa[]>; ativa: number | null; ocupado: boolean; onAbrir: (id: number) => void; onNova: () => void; onRetry: () => void }) {
  return (
    <Flex vertical gap={12} style={{ height: "100%", minHeight: 0 }}>
      <Button type="primary" icon={<PlusOutlined />} block onClick={onNova} disabled={ocupado}>
        Nova conversa
      </Button>
      <div style={{ flex: 1, minHeight: 0, overflowY: "auto", margin: "0 -4px", padding: "0 4px" }}>
        {load.kind === "loading" && <Skeleton active title={false} paragraph={{ rows: 6 }} />}
        {load.kind === "error" && <BlockError message={load.message} onRetry={onRetry} />}
        {load.kind === "ready" && load.data.length === 0 && <Empty image={<MessageOutlined style={{ fontSize: 32 }} />} description="Suas conversas aparecem aqui." />}
        {load.kind === "ready" && (
          <Flex vertical gap={4} role="list" aria-label="Conversas">
            <AnimatePresence initial={false}>
              {load.data.map((item) => (
                <motion.div key={item.id} layout="position" role="listitem" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.2 }}>
                  <Button
                    block
                    type="text"
                    variant={item.id === ativa ? "filled" : "text"}
                    color="default"
                    aria-current={item.id === ativa ? "true" : undefined}
                    disabled={ocupado}
                    onClick={() => onAbrir(item.id)}
                    style={{ height: "auto", padding: "8px 12px", justifyContent: "flex-start", textAlign: "left" }}
                  >
                    <Flex vertical style={{ minWidth: 0, width: "100%" }}>
                      <Typography.Text strong={item.id === ativa} ellipsis>
                        {item.titulo}
                      </Typography.Text>
                      <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                        {when(item.atualizada_em)}
                      </Typography.Text>
                    </Flex>
                  </Button>
                </motion.div>
              ))}
            </AnimatePresence>
          </Flex>
        )}
      </div>
    </Flex>
  );
}

// ---------------------------------------------------------------- página
export function Chat() {
  const { token } = theme.useToken();
  const screens = Grid.useBreakpoint();
  const mobile = !screens.lg;

  const [lista, setLista] = useState<Load<Conversa[]>>({ kind: "loading" });
  const [ativa, setAtiva] = useState<number | null>(null);
  const [aberta, setAberta] = useState<Load<Aberta>>({ kind: "ready", data: { turnos: [], cotacao: null } });
  const [rascunho, setRascunho] = useState("");
  const [anexo, setAnexo] = useState<Anexo | null>(null);
  const [anexando, setAnexando] = useState(false);
  const [pendente, setPendente] = useState<Pendente | null>(null);
  const [falha, setFalha] = useState<Falha | null>(null);
  const [aviso, setAviso] = useState<string | null>(null);
  const [painel, setPainel] = useState(false);
  const [seguranca, setSeguranca] = useState<Load<string> | null>(null);
  const [conta, setConta] = useState<ContaLoad>({ kind: "loading" });
  const rolagem = useRef<HTMLDivElement>(null);
  const campo = useRef<HTMLTextAreaElement | null>(null);
  // Cada abertura de conversa ganha um número; uma resposta atrasada de outra não sobrescreve a tela.
  const pedido = useRef(0);

  const carregarLista = useCallback(() => {
    setLista({ kind: "loading" });
    api
      .conversas()
      .then((data) => setLista({ kind: "ready", data: data.conversas }))
      .catch((failure: unknown) => setLista({ kind: "error", message: errorText(failure) }));
  }, []);
  useEffect(carregarLista, [carregarLista]);

  const carregarConta = useCallback(() => {
    setConta((atual) => (atual.kind === "ready" ? atual : { kind: "loading" }));
    api
      .conta()
      .then(({ cotacao, ...data }) => setConta({ kind: "ready", conta: data, cotacao }))
      .catch((failure: unknown) => setConta({ kind: "error", message: errorText(failure) }));
  }, []);
  useEffect(carregarConta, [carregarConta]);

  const abrir = useCallback((id: number) => {
    const meu = ++pedido.current;
    setAtiva(id);
    setFalha(null);
    setAviso(null);
    setAnexo(null);
    setPainel(false);
    setAberta({ kind: "loading" });
    api
      .conversa(id)
      .then((data) => meu === pedido.current && setAberta({ kind: "ready", data: { turnos: data.turnos, cotacao: data.cotacao } }))
      .catch((failure: unknown) => meu === pedido.current && setAberta({ kind: "error", message: errorText(failure) }));
  }, []);

  const nova = () => {
    pedido.current++;
    setAtiva(null);
    setFalha(null);
    setAviso(null);
    setAnexo(null);
    setRascunho("");
    setPainel(false);
    setAberta({ kind: "ready", data: { turnos: [], cotacao: null } });
    campo.current?.focus();
  };

  const subir = (conversa: Conversa) =>
    setLista((atual) => (atual.kind === "ready" ? { kind: "ready", data: [conversa, ...atual.data.filter((item) => item.id !== conversa.id)] } : atual));

  // A conversa nasce no primeiro envio ou no primeiro anexo (critério 26) e entra na lista com o
  // primeiro turno: sem turno ela não é listada (AD-037).
  const garantir = async (): Promise<number> => {
    if (ativa !== null) return ativa;
    const { id } = await api.criarConversa();
    pedido.current++;
    setAtiva(id);
    return id;
  };

  const ocupado = pendente !== null || anexando;
  const vazio = !rascunho.trim() && anexo === null;

  const enviar = async (texto: string, comAnexo: Anexo | null) => {
    if (ocupado || (!texto.trim() && comAnexo === null)) return;
    setFalha(null);
    setAviso(null);
    setPendente({ pergunta: texto.trim(), anexo: comAnexo?.nome ?? null, rota: null });
    setRascunho("");
    setAnexo(null);
    try {
      const id = await garantir();
      const feito = await api.perguntar(id, texto, comAnexo?.anexo_id ?? null, (rota) => setPendente((atual) => (atual ? { ...atual, rota } : atual)));
      setAberta((atual) => (atual.kind === "ready" ? { kind: "ready", data: { turnos: [...atual.data.turnos, feito.turno], cotacao: feito.cotacao } } : atual));
      subir(feito.conversa);
      // A barra muda com a conta que veio na linha 2, sem outro pedido (critérios 48 e 49).
      setConta({ kind: "ready", conta: feito.conta, cotacao: feito.cotacao });
    } catch (failure) {
      // A pergunta volta ao campo (critérios 41 e 52); o erro do modelo fica no lugar do turno.
      setRascunho(texto);
      setAnexo(comAnexo);
      if (failure instanceof ModelError) setFalha({ pergunta: texto, anexo: comAnexo, detalhe: failure.message });
      else setAviso(errorText(failure));
      // Um 429 por limite muda o estado da barra; ela se relê.
      if (failure instanceof ApiError && failure.status === 429) carregarConta();
    } finally {
      setPendente(null);
      requestAnimationFrame(() => campo.current?.focus());
    }
  };

  const anexar = async (file: File) => {
    setAviso(null);
    setAnexando(true);
    try {
      const id = await garantir();
      setAnexo(await api.anexar(id, file));
    } catch (failure) {
      setAviso(errorText(failure));
    } finally {
      setAnexando(false);
    }
  };

  const abrirSeguranca = () => {
    if (seguranca?.kind === "ready" || seguranca?.kind === "loading") {
      setSeguranca(null);
      return;
    }
    setSeguranca({ kind: "loading" });
    api
      .sessao()
      .then((data) => setSeguranca({ kind: "ready", data: data.frase_seguranca ?? "" }))
      .catch((failure: unknown) => setSeguranca({ kind: "error", message: errorText(failure) }));
  };

  // A lista de turnos acompanha o fim da conversa.
  const turnos = aberta.kind === "ready" ? aberta.data.turnos : [];
  useLayoutEffect(() => {
    const el = rolagem.current;
    if (el) el.scrollTop = el.scrollHeight;
  }, [turnos.length, pendente, falha]);

  const titulo = ativa !== null && lista.kind === "ready" ? (lista.data.find((item) => item.id === ativa)?.titulo ?? "Nova conversa") : "Nova conversa";
  const semConversas = lista.kind === "ready" && lista.data.length === 0;
  const altura = mobile ? "calc(100dvh - 64px - 52px)" : "calc(100dvh - 64px - 64px)";
  const listaView = <Lista load={lista} ativa={ativa} ocupado={ocupado} onAbrir={abrir} onNova={nova} onRetry={carregarLista} />;

  return (
    <Flex gap={16} style={{ height: altura, minHeight: 460 }}>
      {!mobile && (
        <Card style={{ width: 300, flexShrink: 0 }} styles={{ body: { height: "100%", padding: 16, display: "flex", flexDirection: "column" } }}>
          {listaView}
        </Card>
      )}
      {mobile && (
        <Drawer open={painel} onClose={() => setPainel(false)} title="Conversas" placement="left" size={320} destroyOnHidden={false}>
          {listaView}
        </Drawer>
      )}

      <Card style={{ flex: 1, minWidth: 0, display: "flex", flexDirection: "column" }} styles={{ body: { flex: 1, minHeight: 0, padding: 0, display: "flex", flexDirection: "column" } }}>
        <Flex align="center" gap={8} style={{ padding: "12px 16px", borderBottom: `1px solid ${token.colorBorderSecondary}` }}>
          {mobile && <Button icon={<UnorderedListOutlined />} aria-label="Abrir a lista de conversas" onClick={() => setPainel(true)} />}
          <Typography.Title level={4} style={{ margin: 0, flex: 1, minWidth: 0 }} ellipsis>
            {titulo}
          </Typography.Title>
          {mobile && <Button icon={<PlusOutlined />} aria-label="Nova conversa" onClick={nova} disabled={ocupado} />}
          <Button icon={<SafetyCertificateOutlined />} onClick={abrirSeguranca} aria-expanded={seguranca !== null} aria-label="Segurança">
            {!mobile && "Segurança"}
          </Button>
        </Flex>

        <BarraUso load={conta} onRetry={() => { setConta({ kind: "loading" }); carregarConta(); }} compact={mobile} />

        {seguranca && (
          <div style={{ padding: "12px 16px 0" }}>
            {seguranca.kind === "loading" && <Skeleton active title={false} paragraph={{ rows: 2 }} />}
            {seguranca.kind === "error" && <BlockError message={seguranca.message} onRetry={() => { setSeguranca(null); abrirSeguranca(); }} />}
            {seguranca.kind === "ready" && (
              <Alert type="info" showIcon icon={<SafetyCertificateOutlined />} title="Segurança" description={<span id="chat-safety">{seguranca.data}</span>} closable={{ onClose: () => setSeguranca(null) }} />
            )}
          </div>
        )}

        <div ref={rolagem} style={{ flex: 1, minHeight: 0, overflowY: "auto", padding: "20px 16px" }}>
          {aberta.kind === "loading" && <ConversaSkeleton />}
          {aberta.kind === "error" && <BlockError message={aberta.message} onRetry={() => ativa !== null && abrir(ativa)} />}
          {aberta.kind === "ready" && (
            <Flex vertical gap={28} style={{ maxWidth: 860, margin: "0 auto" }}>
              {turnos.length === 0 && !pendente && !falha && (
                <Empty
                  image={<MessageOutlined style={{ fontSize: 40, color: token.colorTextTertiary }} />}
                  description={
                    <Flex vertical gap={4}>
                      <Typography.Text strong>{semConversas ? EMPTY_LIST : NEW_HINT}</Typography.Text>
                      <Typography.Text type="secondary">A rota aparece antes da resposta. CPF ou CNPJ formatado fica na máquina.</Typography.Text>
                    </Flex>
                  }
                  style={{ marginTop: 48 }}
                />
              )}
              {turnos.map((turno) => (
                <Entra key={turno.id}>
                  <TurnoView turno={turno} cotacao={aberta.data.cotacao} />
                </Entra>
              ))}
              {pendente && (
                <Entra>
                  <PendenteView pendente={pendente} />
                </Entra>
              )}
              {falha && (
                <Entra>
                  <Flex vertical gap={10}>
                    <Pergunta texto={falha.pergunta} anexo={falha.anexo?.nome ?? null} />
                    <Alert
                      type="error"
                      showIcon
                      title={falha.detalhe}
                      action={
                        <Button size="small" icon={<ReloadOutlined />} onClick={() => enviar(falha.pergunta, falha.anexo)}>
                          Tentar de novo
                        </Button>
                      }
                    />
                  </Flex>
                </Entra>
              )}
            </Flex>
          )}
        </div>

        <div style={{ padding: "12px 16px 16px", borderTop: `1px solid ${token.colorBorderSecondary}` }}>
          <Flex vertical gap={8} style={{ maxWidth: 860, margin: "0 auto" }}>
            {aviso && <Alert type="error" showIcon title={aviso} closable={{ onClose: () => setAviso(null) }} role="alert" />}
            {anexo && (
              <Tag icon={<FilePdfOutlined />} closable={{ closeIcon: <CloseOutlined aria-label={`Tirar ${anexo.nome}`} /> }} onClose={() => setAnexo(null)} style={{ alignSelf: "flex-start", margin: 0, borderRadius: 999, padding: "2px 10px" }}>
                {anexo.nome}
              </Tag>
            )}
            <Flex gap={8} align="flex-end">
              <Upload
                showUploadList={false}
                disabled={ocupado || aberta.kind !== "ready"}
                beforeUpload={(file) => {
                  void anexar(file);
                  return false;
                }}
              >
                <Tooltip title="Anexar um PDF de texto">
                  <Button icon={<PaperClipOutlined />} loading={anexando} disabled={ocupado || aberta.kind !== "ready"} aria-label="Anexar um PDF de texto" />
                </Tooltip>
              </Upload>
              <Input.TextArea
                ref={(el) => {
                  campo.current = el?.resizableTextArea?.textArea ?? null;
                }}
                value={rascunho}
                onChange={(event) => setRascunho(event.target.value)}
                onKeyDown={(event) => {
                  if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
                    event.preventDefault();
                    void enviar(rascunho, anexo);
                  }
                }}
                autoSize={{ minRows: 1, maxRows: 6 }}
                placeholder="Escreva sua pergunta. Enter envia, Shift+Enter quebra a linha."
                disabled={ocupado || aberta.kind !== "ready"}
                aria-label="Pergunta"
              />
              <Button type="primary" icon={<SendOutlined />} onClick={() => enviar(rascunho, anexo)} disabled={vazio || ocupado || aberta.kind !== "ready"} loading={pendente !== null}>
                {!mobile && "Enviar"}
              </Button>
            </Flex>
          </Flex>
        </div>
      </Card>
    </Flex>
  );
}
