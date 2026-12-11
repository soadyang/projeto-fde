import {
  CloseOutlined,
  EyeOutlined,
  FilePdfOutlined,
  LoadingOutlined,
  LockOutlined,
  MessageOutlined,
  PaperClipOutlined,
  PlusOutlined,
  ReloadOutlined,
  SafetyCertificateOutlined,
  SearchOutlined,
  SendOutlined,
  UnorderedListOutlined,
} from "@ant-design/icons";
import { Alert, Button, Card, Drawer, Empty, Flex, Grid, Input, Skeleton, Tag, Tooltip, Typography, Upload, theme } from "antd";
import { AnimatePresence, motion, useReducedMotion } from "motion/react";
import { useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";
import { api, ApiError, ModelError, type Conversa, type Cotacao, type LinhaRota, type OndePesquisa, type Pesquisa, type ResultadoPesquisa, type Turno } from "@/api";
import { BarraUso, type ContaLoad } from "@/components/BarraUso";
import { ConversaSkeleton, Entra, Pergunta, RotaTag, TurnoView, when } from "@/components/Turno";
import { BlockError } from "@/pages/Uso";
import { Ajuda } from "@/components/Ajuda";
import { SO_LEITURA, useAmbiente } from "@/components/Exemplo";

const EMPTY_LIST = "Nenhuma conversa ainda. Escreva a primeira pergunta.";
const NEW_HINT = "Conversa nova. Escreva a primeira pergunta.";
const SEARCH_LABEL = "Pesquisar nas suas conversas";
const NOTHING_FOUND = "Nada encontrado.";
const NOTHING_NEXT = "Tente outra palavra ou limpe a pesquisa para ver suas conversas.";
const more = (shown: number) => `Aparecem as ${shown} mais recentes. Há mais conversas com esse texto; escreva algo mais específico para reduzir a lista.`;
const SEARCH_PAUSE_MS = 300;
// De onde saiu o trecho: a pergunta da pessoa, o anexo dela ou a resposta (critério 14).
const ONDE: Record<OndePesquisa, string> = { pergunta: "Sua pergunta", anexo: "Anexo", resposta: "Resposta", titulo: "Título" };

type Load<T> = { kind: "loading" } | { kind: "error"; message: string } | { kind: "ready"; data: T };
// `aviso` vem com a conversa só para leitura (R3c, porta 5): nasceu noutro setor ou noutro perfil da dona.
type Aberta = { turnos: Turno[]; cotacao: Cotacao; esta_conversa?: string; somente_leitura?: boolean; aviso?: string | null };
type Anexo = { anexo_id: number; nome: string };
type Pendente = { pergunta: string; anexo: string | null; rota: LinhaRota | null };
type Falha = { pergunta: string; anexo: Anexo | null; detalhe: string };

// A tela só decide se já dá para pedir (critério 14); quem compara, ordena e corta é o `switch`.
const searchable = (texto: string) => texto.trim().replace(/\s+/g, " ").length >= 2;
const found = (total: number) => (total === 1 ? "1 conversa encontrada" : `${total.toLocaleString("pt-BR")} conversas encontradas`);

const errorText = (failure: unknown) => (failure instanceof ApiError || failure instanceof ModelError ? failure.message : "Não foi possível concluir agora.");

// ---------------------------------------------------------------- peças do turno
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

// ---------------------------------------------------------------- lista de conversas
// Enquanto um turno ou um anexo espera, a lista fica parada: a resposta é da conversa aberta (critério 27).
type Busca = { texto: string; pesquisa: Load<Pesquisa> | null; onTexto: (texto: string) => void; onAgora: () => void; onRetry: () => void };
// O resultado abre a conversa no turno do trecho; a lista abre no fim (critérios 22 e 25).
type Abrir = (id: number, turno?: number | null) => void;

function Lista({ load, ativa, ocupado, busca, onAbrir, onNova, onRetry }: { load: Load<Conversa[]>; ativa: number | null; ocupado: boolean; busca: Busca; onAbrir: Abrir; onNova: () => void; onRetry: () => void }) {
  return (
    <Flex vertical gap={12} style={{ height: "100%", minHeight: 0 }}>
      <Button type="primary" icon={<PlusOutlined />} block onClick={onNova} disabled={ocupado}>
        Nova conversa
      </Button>
      <Input
        prefix={<SearchOutlined aria-hidden />}
        // O pt_BR do antd 6.7.0 deixa o nome do botão de limpar em inglês ("Clear").
        allowClear={{ label: "Limpar a pesquisa" }}
        maxLength={100}
        value={busca.texto}
        onChange={(event) => busca.onTexto(event.target.value)}
        onPressEnter={busca.onAgora}
        placeholder={SEARCH_LABEL}
        aria-label={SEARCH_LABEL}
      />
      <div style={{ flex: 1, minHeight: 0, overflowY: "auto", margin: "0 -4px", padding: "0 4px" }}>
        {busca.pesquisa !== null ? (
          <Resultados load={busca.pesquisa} ativa={ativa} ocupado={ocupado} onAbrir={onAbrir} onRetry={busca.onRetry} />
        ) : (
          <>
            {load.kind === "loading" && <Skeleton active title={false} paragraph={{ rows: 6 }} />}
            {load.kind === "error" && <BlockError message={load.message} onRetry={onRetry} />}
            {load.kind === "ready" && load.data.length === 0 && <Empty image={<MessageOutlined style={{ fontSize: 32 }} />} description="Suas conversas aparecem aqui." />}
            {load.kind === "ready" && (
              <Flex vertical gap={4} role="list" aria-label="Conversas">
                <AnimatePresence initial={false}>
                  {load.data.map((item) => (
                    <motion.div key={item.id} layout="position" role="listitem" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.2 }}>
                      {/* A prévia vem pronta da API (critérios 68 e 71); a dica abre no mouse e no foco. */}
                      <Tooltip title={item.previa || undefined} trigger={["hover", "focus"]} placement="bottomLeft" mouseEnterDelay={0.4}>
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
                              {diaHora(item.atualizada_em)}
                              {item.tokens_total_label && ` · ${item.tokens_total_label}`}
                              {item.somente_leitura && (
                                // A marca ao lado da data (critério 22): neutra, com ícone e texto.
                                <Tag variant="outlined" icon={<LockOutlined />} style={{ marginInlineStart: 8, borderRadius: 999, fontSize: 11, lineHeight: "18px", paddingInline: 6 }}>
                                  só leitura
                                </Tag>
                              )}
                            </Typography.Text>
                          </Flex>
                        </Button>
                      </Tooltip>
                    </motion.div>
                  ))}
                </AnimatePresence>
              </Flex>
            )}
          </>
        )}
      </div>
    </Flex>
  );
}

/** Dia da semana abreviado, data e hora no fuso de quem lê (critério 70): "qua, 09/12, 10:44". */
function diaHora(iso: string) {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "";
  return `${date.toLocaleDateString("pt-BR", { weekday: "short" }).replace(".", "")}, ${when(iso)}`;
}

// ---------------------------------------------------------------- resultados da pesquisa
// O trecho vem partido do `switch` (porta 1): a tela desenha antes, achado e depois como vieram.
function Resultados({ load, ativa, ocupado, onAbrir, onRetry }: { load: Load<Pesquisa>; ativa: number | null; ocupado: boolean; onAbrir: Abrir; onRetry: () => void }) {
  const { token } = theme.useToken();
  const pronta = load.kind === "ready" ? load.data : null;
  return (
    <Flex vertical gap={8}>
      {/* A região fica montada do carregando ao resultado, para o leitor de tela anunciar a contagem ou o vazio (critério 14). */}
      <div role="status" aria-live="polite">
        {pronta && !pronta.vazio && (
          <Typography.Text type="secondary" style={{ fontSize: 13, padding: "0 12px" }}>
            {found(pronta.total)}
          </Typography.Text>
        )}
        {pronta?.vazio && (
          <Empty
            image={<SearchOutlined style={{ fontSize: 32, color: token.colorTextTertiary }} />}
            description={
              <Flex vertical gap={4}>
                <Typography.Text strong>{NOTHING_FOUND}</Typography.Text>
                <Typography.Text type="secondary">{NOTHING_NEXT}</Typography.Text>
              </Flex>
            }
          />
        )}
      </div>
      {load.kind === "loading" && (
        <Flex vertical gap={16} style={{ padding: "8px 12px" }} aria-busy="true" aria-label="Pesquisando">
          {[0, 1, 2].map((key) => (
            <Skeleton key={key} active title={{ width: "70%" }} paragraph={{ rows: 2, width: ["100%", "45%"] }} />
          ))}
        </Flex>
      )}
      {load.kind === "error" && <BlockError message={load.message} onRetry={onRetry} />}
      {pronta && !pronta.vazio && (
        <Flex vertical gap={4} role="list" aria-label="Conversas encontradas">
          <AnimatePresence initial={false}>
            {pronta.resultados.map((item) => (
              <motion.div key={item.id} role="listitem" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.2 }}>
                <ResultadoView item={item} ativa={item.id === ativa} ocupado={ocupado} onAbrir={onAbrir} />
              </motion.div>
            ))}
          </AnimatePresence>
          {pronta.mais && (
            <Typography.Text type="secondary" style={{ fontSize: 13, padding: "8px 12px" }}>
              {more(pronta.resultados.length)}
            </Typography.Text>
          )}
        </Flex>
      )}
    </Flex>
  );
}

function ResultadoView({ item, ativa, ocupado, onAbrir }: { item: ResultadoPesquisa; ativa: boolean; ocupado: boolean; onAbrir: Abrir }) {
  const { token } = theme.useToken();
  const { trecho } = item;
  // Ao virar a conversa ativa o antd troca a variante e recria o botão; quem abriu pelo teclado não perde o foco.
  const botao = useRef<HTMLButtonElement>(null);
  const devolverFoco = useRef(false);
  useEffect(() => {
    if (ativa && devolverFoco.current) botao.current?.focus();
    devolverFoco.current = false;
  }, [ativa]);
  return (
    <Button
      block
      type="text"
      variant={ativa ? "filled" : "text"}
      color="default"
      aria-current={ativa ? "true" : undefined}
      disabled={ocupado}
      ref={botao}
      onClick={(event) => {
        devolverFoco.current = document.activeElement === event.currentTarget;
        onAbrir(item.id, trecho.turno_id);
      }}
      // Quatro linhas num botão de pílula viram uma elipse que corta o texto no foco: o raio é o dos cartões.
      style={{ height: "auto", padding: "8px 12px", justifyContent: "flex-start", textAlign: "left", whiteSpace: "normal", borderRadius: token.borderRadiusLG }}
    >
      <Flex vertical gap={2} style={{ minWidth: 0, width: "100%" }}>
        <Typography.Text strong={ativa} ellipsis>
          {item.titulo}
        </Typography.Text>
        <Typography.Paragraph ellipsis={{ rows: 2 }} style={{ margin: 0, fontSize: 13 }}>
          <Typography.Text type="secondary">{ONDE[trecho.onde]}: </Typography.Text>
          {trecho.antes}
          <Typography.Text mark>{trecho.achado}</Typography.Text>
          {trecho.depois}
        </Typography.Paragraph>
        <Typography.Text type="secondary" style={{ fontSize: 12 }}>
          {when(item.atualizada_em)}
          {item.turnos_com_texto > 1 && ` · em ${item.turnos_com_texto} turnos`}
        </Typography.Text>
      </Flex>
    </Button>
  );
}

// ---------------------------------------------------------------- página
export function Chat() {
  const { token } = theme.useToken();
  const { exemplo } = useAmbiente();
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
  // O aviso de que o gestor do setor lê (porta 2) vem com a lista e não some enquanto ela recarrega (critério 25).
  const [lidoPor, setLidoPor] = useState<string | null>(null);
  const [seguranca, setSeguranca] = useState<Load<string> | null>(null);
  const [conta, setConta] = useState<ContaLoad>({ kind: "loading" });
  // A pesquisa: o texto do campo e o resultado dele; `null` mostra a lista de conversas (critérios 14 e 15).
  const [busca, setBusca] = useState("");
  const [pesquisa, setPesquisa] = useState<Load<Pesquisa> | null>(null);
  const buscaPedido = useRef(0);
  const buscaPausa = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  const buscaAtual = useRef("");
  // O turno a pôr à vista quando a conversa estiver na tela; `vez` muda a cada abertura e acende o destaque de novo.
  const [irPara, setIrPara] = useState<{ turno: number; vez: number } | null>(null);
  const [destaque, setDestaque] = useState<{ turno: number; vez: number } | null>(null);
  const vezes = useRef(0);
  const rolado = useRef(0);
  const reduce = useReducedMotion();
  const rolagem = useRef<HTMLDivElement>(null);
  const campo = useRef<HTMLTextAreaElement | null>(null);
  // Cada abertura de conversa ganha um número; uma resposta atrasada de outra não sobrescreve a tela.
  const pedido = useRef(0);

  const carregarLista = useCallback(() => {
    setLista({ kind: "loading" });
    api
      .conversas()
      .then((data) => {
        setLista({ kind: "ready", data: data.conversas });
        setLidoPor(data.aviso);
      })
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

  const abrir = useCallback((id: number, turno: number | null = null) => {
    setIrPara(turno === null ? null : { turno, vez: ++vezes.current });
    setDestaque(null);
    // A conversa já aberta não se pede de novo: só rola até o turno (critério 23).
    if (turno !== null && id === ativa && aberta.kind === "ready") {
      setPainel(false);
      return;
    }
    const meu = ++pedido.current;
    setAtiva(id);
    setFalha(null);
    setAviso(null);
    setAnexo(null);
    setPainel(false);
    setAberta({ kind: "loading" });
    api
      .conversa(id)
      .then((data) => meu === pedido.current && setAberta({ kind: "ready", data: { turnos: data.turnos, cotacao: data.cotacao, esta_conversa: data.esta_conversa, somente_leitura: data.somente_leitura, aviso: data.aviso } }))
      .catch((failure: unknown) => meu === pedido.current && setAberta({ kind: "error", message: errorText(failure) }));
  }, [ativa, aberta.kind]);

  // Cada pesquisa ganha um número; a resposta de um texto que já saiu do campo é ignorada (critério 19).
  const pesquisar = useCallback((texto: string) => {
    clearTimeout(buscaPausa.current);
    const meu = ++buscaPedido.current;
    setPesquisa({ kind: "loading" });
    api
      .pesquisar(texto)
      .then((data) => meu === buscaPedido.current && setPesquisa({ kind: "ready", data }))
      .catch((failure: unknown) => meu === buscaPedido.current && setPesquisa({ kind: "error", message: errorText(failure) }));
  }, []);
  useEffect(() => () => clearTimeout(buscaPausa.current), []);

  const mudarBusca = (texto: string) => {
    setBusca(texto);
    buscaAtual.current = texto;
    clearTimeout(buscaPausa.current);
    buscaPedido.current++;
    if (!searchable(texto)) {
      // Menos de 2 caracteres, ou o campo limpo: volta a lista como estava, sem pedir de novo.
      setPesquisa(null);
      return;
    }
    // Durante a pausa a lista fica como está; o `Skeleton` entra quando o pedido sai, em `pesquisar` (critério 18).
    buscaPausa.current = setTimeout(() => pesquisar(texto), SEARCH_PAUSE_MS);
  };

  const nova = () => {
    pedido.current++;
    setIrPara(null);
    setDestaque(null);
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
  // A conversa que nasceu noutro setor ou perfil da dona se lê e não recebe pergunta (critério 21).
  const soLeitura = aberta.kind === "ready" && Boolean(aberta.data.somente_leitura);
  const travado = exemplo || soLeitura;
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
      setAberta((atual) => (atual.kind === "ready" ? { kind: "ready", data: { turnos: [...atual.data.turnos, feito.turno], cotacao: feito.cotacao, esta_conversa: feito.esta_conversa } } : atual));
      subir(feito.conversa);
      // A barra muda com a conta que veio na linha 2, sem outro pedido (critérios 48 e 49).
      setConta({ kind: "ready", conta: feito.conta, cotacao: feito.cotacao });
      // O turno novo pode ter o texto pesquisado: a pesquisa se refaz com o texto do campo (critério 24).
      if (searchable(buscaAtual.current)) pesquisar(buscaAtual.current);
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

  // A lista de turnos acompanha o fim da conversa, salvo quando um resultado pediu um turno: aí ele fica à
  // vista, uma vez por abertura (critério 22). Um turno novo, depois, volta a levar ao fim (critério 24).
  const turnos = aberta.kind === "ready" ? aberta.data.turnos : [];
  useLayoutEffect(() => {
    const el = rolagem.current;
    if (!el) return;
    const alvo = irPara && irPara.vez !== rolado.current ? el.querySelector<HTMLElement>(`[data-turno="${irPara.turno}"]`) : null;
    if (irPara && alvo) {
      rolado.current = irPara.vez;
      const top = alvo.getBoundingClientRect().top - el.getBoundingClientRect().top + el.scrollTop - 16;
      // Com movimento reduzido o turno já aparece no lugar, sem rolagem animada.
      el.scrollTo({ top, behavior: reduce ? "auto" : "smooth" });
      setDestaque(irPara);
      return;
    }
    el.scrollTop = el.scrollHeight;
  }, [turnos.length, pendente, falha, irPara, reduce]);

  const titulo = ativa !== null && lista.kind === "ready" ? (lista.data.find((item) => item.id === ativa)?.titulo ?? "Nova conversa") : "Nova conversa";
  const semConversas = lista.kind === "ready" && lista.data.length === 0;
  const altura = mobile ? "calc(100dvh - 64px - 52px - var(--faixa-exemplo, 0px) - var(--faixa-troca, 0px))" : "calc(100dvh - 64px - 64px - var(--faixa-exemplo, 0px) - var(--faixa-troca, 0px))";
  const buscaView: Busca = {
    texto: busca,
    pesquisa,
    onTexto: mudarBusca,
    onAgora: () => searchable(busca) && pesquisar(busca),
    onRetry: () => pesquisar(busca),
  };
  const listaView = <Lista load={lista} ativa={ativa} ocupado={ocupado} busca={buscaView} onAbrir={abrir} onNova={nova} onRetry={carregarLista} />;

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
          <Flex align="center" gap={4} style={{ flex: 1, minWidth: 0 }}>
            <Typography.Title level={4} style={{ margin: 0, minWidth: 0 }} ellipsis>
              {titulo}
            </Typography.Title>
            <Ajuda chave="chat" />
          </Flex>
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
                <Entra key={turno.id} ancora={turno.id} destaque={destaque?.turno === turno.id ? destaque.vez : 0}>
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
            {lidoPor && (
              <Typography.Text type="secondary" style={{ fontSize: 13 }}>
                <EyeOutlined aria-hidden style={{ marginRight: 6 }} />
                {lidoPor}
              </Typography.Text>
            )}
            {aviso && <Alert type="error" showIcon title={aviso} closable={{ onClose: () => setAviso(null) }} role="alert" />}
            {soLeitura && aberta.kind === "ready" && (
              <Alert
                type="info"
                showIcon
                icon={<LockOutlined />}
                role="status"
                title={aberta.data.aviso}
                action={
                  <Button size="small" icon={<PlusOutlined />} onClick={nova} disabled={ocupado}>
                    Nova conversa
                  </Button>
                }
              />
            )}
            {anexo && (
              <Tag icon={<FilePdfOutlined />} closable={{ closeIcon: <CloseOutlined aria-label={`Tirar ${anexo.nome}`} /> }} onClose={() => setAnexo(null)} style={{ alignSelf: "flex-start", margin: 0, borderRadius: 999, padding: "2px 10px" }}>
                {anexo.nome}
              </Tag>
            )}
            <Flex gap={8} align="flex-end">
              <Upload
                showUploadList={false}
                disabled={travado || ocupado || aberta.kind !== "ready"}
                beforeUpload={(file) => {
                  void anexar(file);
                  return false;
                }}
              >
                <Tooltip title="Anexar um PDF de texto">
                  <Button icon={<PaperClipOutlined />} loading={anexando} disabled={travado || ocupado || aberta.kind !== "ready"} aria-label="Anexar um PDF de texto" />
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
                placeholder={exemplo ? SO_LEITURA : soLeitura ? "Esta conversa fica só para leitura." : "Escreva sua pergunta. Enter envia, Shift+Enter quebra a linha."}
                disabled={travado || ocupado || aberta.kind !== "ready"}
                aria-label="Pergunta"
              />
              <Button type="primary" icon={<SendOutlined />} aria-label={mobile ? "Enviar" : undefined} onClick={() => enviar(rascunho, anexo)} disabled={travado || vazio || ocupado || aberta.kind !== "ready"} loading={pendente !== null}>
                {!mobile && "Enviar"}
              </Button>
            </Flex>
            {exemplo && (
              // No exemplo o campo vem desligado com a frase da recusa (critério 24).
              <Typography.Text type="secondary" style={{ fontSize: 13 }} role="status">
                {SO_LEITURA}
              </Typography.Text>
            )}
            {aberta.kind === "ready" && aberta.data.esta_conversa && (
              <Typography.Text type="secondary" style={{ fontSize: 12 }} aria-live="polite">
                {aberta.data.esta_conversa}
              </Typography.Text>
            )}
          </Flex>
        </div>
      </Card>
    </Flex>
  );
}
