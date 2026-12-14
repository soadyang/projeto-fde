import { ArrowRightOutlined, ClearOutlined, DownOutlined, SearchOutlined, FileSearchOutlined, FilterOutlined, LockOutlined, MessageOutlined, PaperClipOutlined, ProfileOutlined, ReloadOutlined, RightOutlined, StopOutlined, UserSwitchOutlined } from "@ant-design/icons";
import { Button, Card, Col, Drawer, Empty, Flex, Grid, Input, Row, Select, Skeleton, Table, Tag, Typography, theme, type TableColumnsType } from "antd";
import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import { api, ApiError, type Cotacao, type FiltroRegistros, type Registro, type Registros as RegistrosData, type Rota, type Sessao, type TipoRegistro } from "@/api";
import { PessoaAvatar } from "@/components/PessoaAvatar";
import { moeda } from "@/components/Moeda";
import { CountUp, Reveal } from "@/components/motion";
import { Motivo, RotaTag, when } from "@/components/Turno";
import { go } from "@/routes";
import { tint } from "@/theme/accents";
import { palette } from "@/theme/antd-theme";
import { useThemeState } from "@/theme/theme-context";
import { BlockBoundary, BlockError } from "@/pages/Uso";
import { MesSelect } from "@/components/Mes";
import { Ajuda } from "@/components/Ajuda";
import { BarChartOutlined } from "@ant-design/icons";
import type { RegistrosComDia } from "@/api";
import { Grafico, GraficoSkeleton } from "@/components/Grafico";
import { useChartTheme } from "@/theme/chart-theme";

// Frases do plano (critérios 8, 9 e 13, A3): a banca lê estas.
const SEM_TEXTO = "O texto das conversas não entra no registro.";
const VAZIO = "Nenhum registro neste mês.";
const VAZIO_PASSO_CHAT = "Os registros aparecem aqui depois da primeira pergunta no chat.";
const VAZIO_PASSO_ADMIN = "Os registros aparecem aqui quando alguém usar o chat.";
const VAZIO_FILTRO = "Nenhum registro com este filtro.";
const NADA = "—";
const POR_PAGINA = 20;
const SEM_FILTRO: FiltroRegistros = { event_type: null, route: null, pessoa: null, modelo: null, month: null };
const BUSCA_PESSOA = "Buscar pelo nome ou e-mail";
// "Todos" é o valor vazio do Select; o filtro em uso é null (critério 19).
const TODOS = "todos";
const OPCOES_TIPO = [
  { value: TODOS, label: "Todos os tipos" },
  { value: "turn", label: "turno" },
  { value: "blocked_by_limit", label: "bloqueado por limite" },
  { value: "access_denied", label: "entrada recusada" },
  { value: "attachment_rejected", label: "anexo recusado" },
];
// Critério 44: a opção da troca de pessoa é só do administrador.
const OPCAO_TROCA = { value: "person_swap", label: "troca de pessoa" };
// Os três apelidos que o registro grava (porta 4); o `switch` recusa outro com 422.
const OPCOES_MODELO = [
  { value: TODOS, label: "Todos os modelos" },
  { value: "local-qwen", label: "local-qwen" },
  { value: "cheap-gemini", label: "cheap-gemini" },
  { value: "strong-gemini", label: "strong-gemini" },
];
const OPCOES_ROTA = [
  { value: TODOS, label: "Todas as rotas" },
  { value: "numero", label: "número" },
  { value: "simples", label: "simples" },
  { value: "forte", label: "forte" },
];
// A imagem do Empty reserva 100 px; o ícone tem 32 e fica junto da frase (P4).
const ICONE_VAZIO = { height: "auto" };
const fmt = (n: number) => Math.round(n).toLocaleString("pt-BR");

type Pessoa = Sessao["pessoa"];
type Load = { kind: "loading" } | { kind: "error"; message: string } | { kind: "ready"; data: RegistrosData };
type Tom = "amber" | "orange" | "slate";

// O tipo é um Tag com ícone em tom de categoria; o turno fica neutro (DESIGN.md, tons de categoria).
const TIPO: Record<TipoRegistro, { contagem: string; icon: ReactNode; tom: Tom | null }> = {
  turn: { contagem: "Turnos", icon: <MessageOutlined />, tom: null },
  blocked_by_limit: { contagem: "Bloqueados por limite", icon: <LockOutlined />, tom: "amber" },
  access_denied: { contagem: "Entradas recusadas", icon: <StopOutlined />, tom: "orange" },
  attachment_rejected: { contagem: "Anexos recusados", icon: <PaperClipOutlined />, tom: "slate" },
  person_swap: { contagem: "Trocas de pessoa", icon: <UserSwitchOutlined />, tom: null },
};
const ORDEM: TipoRegistro[] = ["turn", "blocked_by_limit", "access_denied", "attachment_rejected"];
// A contagem da troca vem só para o administrador (critério 44); o `switch` decide pela chave em `summary`.
const ORDEM_ADMIN: TipoRegistro[] = [...ORDEM, "person_swap"];

function useTom(tom: Tom | null) {
  const { mode } = useThemeState();
  if (tom === null) return undefined;
  const color = mode === "dark" ? { amber: palette.accent, orange: palette.accent2, slate: palette.tone.dark.slate }[tom] : palette.tone.light[tom];
  return { color, background: tint(color, 0.16) };
}

function alcance(pessoa: Pessoa) {
  if (pessoa.perfil === "admin") return "Registros da empresa";
  if (pessoa.perfil === "gestor") return `Registros do setor ${pessoa.setor ?? ""}`.trim();
  return "Seus registros";
}

// ---------------------------------------------------------------- contagens (elemento focal)
function Contagem({ tipo, value, focal, index }: { tipo: TipoRegistro; value: number; focal: boolean; index: number }) {
  const { token } = theme.useToken();
  const { mode } = useThemeState();
  const tom = useTom(TIPO[tipo].tom);
  // No escuro, "Turnos" é o cartão amarelo com texto on-accent; no claro, é o maior número da tela.
  const yellow = focal && mode === "dark";
  const fg = yellow ? token.colorTextLightSolid : undefined;
  return (
    <Reveal index={index}>
      <Card style={{ height: "100%", background: yellow ? token.colorPrimary : undefined, border: yellow ? "none" : undefined }} styles={{ body: { padding: 20 } }}>
        <Flex vertical gap={8}>
          <Flex align="center" gap={8}>
            <span
              aria-hidden
              style={{
                display: "inline-flex",
                alignItems: "center",
                justifyContent: "center",
                width: 28,
                height: 28,
                flexShrink: 0,
                borderRadius: token.borderRadiusSM,
                ...(yellow ? { background: tint(token.colorTextLightSolid, 0.12), color: token.colorTextLightSolid } : (tom ?? { background: token.colorFillSecondary, color: token.colorText })),
              }}
            >
              {TIPO[tipo].icon}
            </span>
            <Typography.Text style={{ fontWeight: 500, color: fg ?? token.colorTextSecondary }}>{TIPO[tipo].contagem}</Typography.Text>
          </Flex>
          <Typography.Text style={{ display: "block", fontSize: focal ? 30 : 24, fontWeight: 700, lineHeight: 1.27, color: fg }}>
            <CountUp value={value} format={fmt} />
          </Typography.Text>
        </Flex>
      </Card>
    </Reveal>
  );
}

function Contagens({ load, admin, onRetry }: { load: Load; admin: boolean; onRetry: () => void }) {
  if (load.kind === "error") {
    return (
      <Card styles={{ body: { padding: 20 } }}>
        <BlockError message={load.message} onRetry={onRetry} />
      </Card>
    );
  }
  const tipos = load.kind === "ready" ? (load.data.summary.person_swap === undefined ? ORDEM : ORDEM_ADMIN) : admin ? ORDEM_ADMIN : ORDEM;
  return (
    <Row gutter={[16, 16]}>
      {tipos.map((tipo, index) => (
        // Cinco cartões dividem a linha em partes iguais em tela larga; em 390 px ficam dois por linha.
        <Col xs={12} lg={tipos.length === 5 ? { flex: "1 1 0" } : 6} key={tipo}>
          {load.kind === "loading" ? (
            <Card style={{ height: "100%" }} styles={{ body: { padding: 20 } }}>
              <Skeleton active title={{ width: "70%" }} paragraph={{ rows: 1, width: "35%" }} />
            </Card>
          ) : (
            <Contagem tipo={tipo} value={load.data.summary[tipo] ?? 0} focal={tipo === "turn"} index={index} />
          )}
        </Col>
      ))}
    </Row>
  );
}

// ---------------------------------------------------------------- lista
function TipoTag({ registro }: { registro: Registro }) {
  const tom = useTom(TIPO[registro.event_type]?.tom ?? null);
  return (
    <Tag variant="filled" icon={TIPO[registro.event_type]?.icon} style={{ margin: 0, borderRadius: 999, fontWeight: 500, ...tom }}>
      {registro.event_label}
    </Tag>
  );
}

const turno = (r: Registro) => r.event_type === "turn";
const troca = (r: Registro) => r.event_type === "person_swap";

function QuemEhPessoa({ avatar, nome, email }: { avatar: Registro["avatar"]; nome: string; email: string }) {
  return (
    <Flex align="center" gap={10} style={{ minWidth: 0 }}>
      <PessoaAvatar avatar={avatar} size={32} />
      <Flex vertical style={{ minWidth: 0 }}>
        <span>{nome}</span>
        <Typography.Text type="secondary" style={{ fontSize: 12, whiteSpace: "nowrap" }}>
          {email}
        </Typography.Text>
      </Flex>
    </Flex>
  );
}

// O mesmo desenho do Dinheiro de "Uso", com o valor em destaque sem partir no meio (A1, M1);
// a linha do real quebra entre palavras.
function Custo({ registro, cotacao }: { registro: Registro; cotacao: Cotacao }) {
  const { token } = theme.useToken();
  const { principal, nota } = moeda(registro.cost_label, registro.cost_brl_label, cotacao);
  return (
    <span className="tabular">
      <span style={{ whiteSpace: "nowrap" }}>{principal}</span>
      {nota && (
        <Typography.Text style={{ display: "block", fontSize: 12, color: token.colorTextSecondary }}>
          {nota}
        </Typography.Text>
      )}
    </span>
  );
}

// Cada campo de um registro, desenhado de um jeito só para a tabela e para a linha aberta em 390 px.
const CAMPO: Record<string, { titulo: string; draw: (r: Registro, cotacao: Cotacao) => ReactNode }> = {
  quem: {
    titulo: "Quem",
    // Na troca de pessoa (critério 44), quem entrou e, depois da seta, quem passou a ser visto.
    draw: (r) =>
      r.visto ? (
        <Flex align="center" gap={8} wrap style={{ minWidth: 0 }}>
          <QuemEhPessoa avatar={r.avatar} nome={r.name} email={r.email} />
          <ArrowRightOutlined aria-label="passou a ver" />
          <QuemEhPessoa avatar={r.visto.avatar} nome={r.visto.nome} email={r.visto.email} />
        </Flex>
      ) : (
        <QuemEhPessoa avatar={r.avatar} nome={r.name} email={r.email} />
      ),
  },
  setor: { titulo: "Setor", draw: (r) => (r.sector ? <span style={{ whiteSpace: "nowrap" }}>{r.sector}</span> : NADA) },
  rota: { titulo: "Rota", draw: (r) => (r.route ? <RotaTag rota={r.route} motivo="" leitura /> : NADA) },
  motivo: { titulo: "Motivo", draw: (r) => (r.route_reason ? <Motivo texto={r.route_reason} dica={r.motivo_dica} fontSize={14} /> : NADA) },
  modelo: { titulo: "Modelo", draw: (r) => (r.model_id ? <Typography.Text code style={{ whiteSpace: "nowrap" }}>{r.model_id}</Typography.Text> : NADA) },
  tokens: { titulo: "Tokens", draw: (r) => (turno(r) ? <span className="tabular" style={{ whiteSpace: "nowrap" }}>{r.tokens_label}</span> : NADA) },
};

// O painel da linha escolhida (critério 67): os campos do evento, nenhum texto de conversa, que o registro não guarda.
function Detalhe({ registro, cotacao, onClose }: { registro: Registro | null; cotacao: Cotacao; onClose: () => void }) {
  const { token } = theme.useToken();
  const linhas: [string, ReactNode][] = registro && troca(registro)
    ? [
        // Critério 44: quando, quem entrou e quem passou a ser visto; nada de rota, tokens ou custo.
        ["Quando", <span className="tabular">{when(registro.created_at)}</span>],
        ["Tipo", <TipoTag registro={registro} />],
        ["Quem entrou", <QuemEhPessoa avatar={registro.avatar} nome={registro.name} email={registro.email} />],
        ["Quem passou a ser visto", registro.visto ? <QuemEhPessoa avatar={registro.visto.avatar} nome={registro.visto.nome} email={registro.visto.email} /> : NADA],
      ]
    : registro
    ? [
        ["Quando", <span className="tabular">{when(registro.created_at)}</span>],
        ["Quem", CAMPO.quem.draw(registro, cotacao)],
        ["Setor", registro.sector],
        ["Tipo", <TipoTag registro={registro} />],
        ["Rota", registro.route ? <RotaTag rota={registro.route} motivo="" leitura /> : NADA],
        [
          "Motivo",
          registro.route_reason ? (
            <Flex vertical gap={4}>
              <span>{registro.route_reason}</span>
              {registro.motivo_dica && <Typography.Text style={{ color: token.colorTextSecondary }}>{registro.motivo_dica}</Typography.Text>}
            </Flex>
          ) : (
            NADA
          ),
        ],
        ["Modelo", CAMPO.modelo.draw(registro, cotacao)],
        ["Tokens", turno(registro) ? <span className="tabular">{registro.tokens_label}</span> : NADA],
        ["Custo", turno(registro) ? <Custo registro={registro} cotacao={cotacao} /> : NADA],
      ]
    : [];
  return (
    <Drawer open={registro !== null} onClose={onClose} title="Detalhe do registro" size={400} destroyOnHidden>
      <Flex vertical gap={14}>
        {linhas.map(([titulo, valor]) => (
          <Flex key={titulo} vertical gap={2}>
            <Typography.Text type="secondary" style={{ fontSize: 12 }}>
              {titulo}
            </Typography.Text>
            <div style={{ minWidth: 0 }}>{valor}</div>
          </Flex>
        ))}
        <Typography.Text type="secondary" style={{ fontSize: 12 }}>
          {SEM_TEXTO}
        </Typography.Text>
      </Flex>
    </Drawer>
  );
}

// A tabela desenha a página que o `switch` mandou; a paginação usa o `total` dele (porta 1 do plano `pontos-abertos-20261214`).
function Lista({ data, pessoa, onLimpar, pagina, paginando, onPagina }: { data: RegistrosData; pessoa: Pessoa; onLimpar: () => void; pagina: number; paginando: boolean; onPagina: (pagina: number) => void }) {
  const screens = Grid.useBreakpoint();
  const mobile = !screens.md;
  const [aberto, setAberto] = useState<Registro | null>(null);
  const cotacao = data.cotacao;

  // P4: o colaborador não vê "Quem" nem "Setor"; o gestor não vê "Setor".
  const campos = ["quem", "setor", "rota", "motivo", "modelo", "tokens"].filter(
    (key) => !(key === "quem" && pessoa.perfil === "colaborador") && !(key === "setor" && pessoa.perfil !== "admin"),
  );

  // Em 390 px a data e a hora podem ir em duas linhas: a largura fica para o custo (M1).
  const quando = { title: "Quando", key: "quando", render: (_: unknown, r: Registro) => <span className="tabular" style={{ whiteSpace: mobile ? "normal" : "nowrap" }}>{when(r.created_at)}</span> };
  // Em 390 px a coluna "Tipo" mede a etiqueta mais longa; na linha de turno a etiqueta é curta, e a
  // célula do tipo ocupa também a do custo, para o valor usar a largura que sobra ao lado (M1).
  const tipo = {
    title: "Tipo",
    key: "tipo",
    ...(mobile ? { onCell: (r: Registro) => ({ colSpan: turno(r) ? 2 : 1 }) } : {}),
    render: (_: unknown, r: Registro) =>
      mobile && turno(r) ? (
        <Flex justify="space-between" align="flex-start" gap={12}>
          <TipoTag registro={r} />
          <span style={{ textAlign: "right" }}>
            <Custo registro={r} cotacao={cotacao} />
          </span>
        </Flex>
      ) : (
        <TipoTag registro={r} />
      ),
  };
  const custo = {
    title: "Custo",
    key: "custo",
    align: "right" as const,
    // Em tela larga o custo fica preso à direita: a tabela rola por dentro do cartão sem esconder o valor.
    ...(mobile ? { onCell: (r: Registro) => ({ colSpan: turno(r) ? 0 : 1 }) } : { width: 160, fixed: "right" as const }),
    render: (_: unknown, r: Registro) => (turno(r) ? <Custo registro={r} cotacao={cotacao} /> : NADA),
  };
  // O motivo quebra entre palavras numa largura fixa; o resto mede o próprio conteúdo (A1).
  const meio = campos.map((key) => ({ title: CAMPO[key].titulo, key, ...(key === "motivo" ? { width: 110 } : {}), render: (_: unknown, r: Registro) => CAMPO[key].draw(r, cotacao) }));
  // Em 390 px ficam quando, tipo e custo; o resto abre na linha, pelo botão de expandir, que o toque e o Tab alcançam.
  const columns: TableColumnsType<Registro> = mobile ? [quando, tipo, custo] : [quando, ...meio.slice(0, campos.indexOf("rota")), tipo, ...meio.slice(campos.indexOf("rota")), custo];

  // Critério 23: o mês tem registro, o filtro não trouxe nenhum.
  if (data.total === 0) return <VazioFiltro onLimpar={onLimpar} />;

  return (
    <>
    <Table<Registro>
      size="small"
      rowKey="id"
      dataSource={data.events}
      columns={columns}
      // Na troca de página as linhas de antes e a paginação ficam no lugar, para o foco do teclado não sair (critério 10).
      loading={paginando}
      // A linha abre o painel com o clique, o toque ou Enter (critério 67); a escolhida fica marcada.
      onRow={(registro) => ({
        tabIndex: 0,
        "aria-label": `Ver o detalhe do registro de ${when(registro.created_at)}`,
        onClick: () => setAberto(registro),
        onKeyDown: (event: React.KeyboardEvent) => {
          if (event.key === "Enter") setAberto(registro);
        },
        style: { cursor: "pointer" },
      })}
      rowClassName={(registro) => (registro.id === aberto?.id ? "ant-table-row-selected" : "")}
      // "max-content" deixa a tabela no layout automático: cada coluna mede o próprio conteúdo e, se
      // não couber, a tabela rola dentro do cartão em vez de uma etiqueta cobrir a vizinha (A1).
      scroll={mobile ? undefined : { x: "max-content" }}
      expandable={
        mobile
          ? {
              columnWidth: 40,
              // Botão de 24 px, o alvo mínimo da WCAG 2.2 (P3); os nomes são os do locale pt-BR do antd.
              expandIcon: ({ expanded, record, onExpand }) => (
                <Button
                  type="text"
                  size="small"
                  aria-label={expanded ? "Colapsar linha" : "Expandir linha"}
                  aria-expanded={expanded}
                  icon={expanded ? <DownOutlined /> : <RightOutlined />}
                  onClick={(event) => {
                    // Expandir a linha não abre o painel.
                    event.stopPropagation();
                    onExpand(record, event);
                  }}
                />
              ),
              expandedRowRender: (r) => (
                <Flex vertical gap={8}>
                  {campos.filter((key) => !troca(r) || key === "quem").map((key) => (
                    <Flex key={key} justify="space-between" align="flex-start" gap={12}>
                      <Typography.Text type="secondary" style={{ whiteSpace: "nowrap" }}>
                        {CAMPO[key].titulo}:
                      </Typography.Text>
                      <span style={{ textAlign: "right", minWidth: 0 }}>{CAMPO[key].draw(r, cotacao)}</span>
                    </Flex>
                  ))}
                </Flex>
              ),
            }
          : undefined
      }
      pagination={{
        current: pagina,
        pageSize: POR_PAGINA,
        total: data.total,
        showSizeChanger: false,
        onChange: onPagina,
        showTotal: (total) => `${total} ${total === 1 ? "registro" : "registros"}`,
      }}
    />
    <Detalhe registro={aberto} cotacao={cotacao} onClose={() => setAberto(null)} />
    </>
  );
}

function Vazio({ pessoa }: { pessoa: Pessoa }) {
  const admin = pessoa.perfil === "admin";
  return (
    <Empty image={<FileSearchOutlined style={{ fontSize: 32 }} />} styles={{ image: ICONE_VAZIO }} description={
      <Flex vertical gap={4}>
        <Typography.Text strong>{VAZIO}</Typography.Text>
        <Typography.Text type="secondary">{admin ? VAZIO_PASSO_ADMIN : VAZIO_PASSO_CHAT}</Typography.Text>
      </Flex>
    }>
      {!admin && (
        <Button type="primary" icon={<MessageOutlined />} onClick={() => go("chat")}>
          Ir para o chat
        </Button>
      )}
    </Empty>
  );
}

function VazioFiltro({ onLimpar }: { onLimpar: () => void }) {
  return (
    <div style={{ padding: 20 }}>
      <Empty image={<FilterOutlined style={{ fontSize: 32 }} />} styles={{ image: ICONE_VAZIO }} description={<Typography.Text strong>{VAZIO_FILTRO}</Typography.Text>}>
        <Button icon={<ClearOutlined />} onClick={onLimpar}>
          Limpar filtros
        </Button>
      </Empty>
    </div>
  );
}

// Critério 19: dois controles com rótulo visível; escolher já filtra, sem botão de consultar.
function Filtros({ filtro, onChange, busca, onBusca, perfil }: { filtro: FiltroRegistros; onChange: (filtro: FiltroRegistros) => void; busca: string; onBusca: (texto: string) => void; perfil: Pessoa["perfil"] }) {
  const { token } = theme.useToken();
  const rotulo = { display: "block", marginBottom: 4, fontWeight: 500, color: token.colorTextSecondary };
  return (
    <Row gutter={[12, 12]} style={{ padding: "16px 20px" }}>
      {/* O colaborador só vê os próprios registros: sem o campo de pessoa (critério 65). */}
      {perfil !== "colaborador" && (
        <Col xs={24} sm={12} lg={6}>
          <label htmlFor="registros-pessoa" style={rotulo}>
            Pessoa
          </label>
          <Input
            id="registros-pessoa"
            prefix={<SearchOutlined aria-hidden />}
            allowClear={{ label: "Limpar a busca" }}
            maxLength={100}
            value={busca}
            onChange={(event) => onBusca(event.target.value)}
            placeholder={BUSCA_PESSOA}
          />
        </Col>
      )}
      <Col xs={24} sm={12} lg={6}>
        <label htmlFor="registros-tipo" style={rotulo}>
          Tipo
        </label>
        <Select
          id="registros-tipo"
          style={{ width: "100%" }}
          options={perfil === "admin" ? [...OPCOES_TIPO, OPCAO_TROCA] : OPCOES_TIPO}
          value={filtro.event_type ?? TODOS}
          onChange={(value: string) => onChange({ ...filtro, event_type: value === TODOS ? null : (value as TipoRegistro) })}
        />
      </Col>
      <Col xs={24} sm={12} lg={6}>
        <label htmlFor="registros-rota" style={rotulo}>
          Rota
        </label>
        <Select
          id="registros-rota"
          style={{ width: "100%" }}
          options={OPCOES_ROTA}
          value={filtro.route ?? TODOS}
          onChange={(value: string) => onChange({ ...filtro, route: value === TODOS ? null : (value as Rota) })}
        />
      </Col>
      <Col xs={24} sm={12} lg={6}>
        <label htmlFor="registros-modelo" style={rotulo}>
          Modelo
        </label>
        <Select
          id="registros-modelo"
          style={{ width: "100%" }}
          options={OPCOES_MODELO}
          value={filtro.modelo ?? TODOS}
          onChange={(value: string) => onChange({ ...filtro, modelo: value === TODOS ? null : value })}
        />
      </Col>
    </Row>
  );
}

function ListaSkeleton() {
  return (
    <Flex vertical gap={14} aria-busy="true" style={{ padding: 20 }}>
      <Skeleton.Input active block size="small" />
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <Skeleton key={i} active title={false} paragraph={{ rows: 1, width: "100%" }} />
      ))}
    </Flex>
  );
}

type ListaProps = {
  load: Load;
  filtrando: boolean;
  paginando: boolean;
  pagina: number;
  onPagina: (pagina: number) => void;
  onRetryLista: () => void;
  erroLista: string | null;
  filtro: FiltroRegistros;
  pessoa: Pessoa;
  busca: string;
  onBusca: (texto: string) => void;
  onFiltro: (filtro: FiltroRegistros) => void;
  onLimpar: () => void;
  onRetry: () => void;
};

function ListaBloco({ load, filtrando, paginando, pagina, onPagina, onRetryLista, erroLista, filtro, pessoa, busca, onBusca, onFiltro, onLimpar, onRetry }: ListaProps) {
  // O mês sem registro não tem o que filtrar (critério 13): os controles saem junto com a lista.
  const mesVazio = load.kind === "ready" && load.data.empty;
  return (
    <Reveal index={4}>
      <Card
        title={
          <Flex align="center" gap={8}>
            <ProfileOutlined />
            <span>Registros do mês</span>
          </Flex>
        }
        styles={{ body: { padding: 0 } }}
      >
        {!mesVazio && <Filtros filtro={filtro} onChange={onFiltro} busca={busca} onBusca={onBusca} perfil={pessoa.perfil} />}
        {(load.kind === "loading" || filtrando) && <ListaSkeleton />}
        {(load.kind === "error" || erroLista !== null) && !filtrando && (
          <div style={{ padding: 20 }}>
            {/* A falha de uma página ou de um filtro pede de novo só a lista, na mesma página (critério 13). */}
            <BlockError message={load.kind === "error" ? load.message : (erroLista ?? "")} onRetry={load.kind === "error" ? onRetry : onRetryLista} />
          </div>
        )}
        {load.kind === "ready" && erroLista === null && !filtrando && (
          <BlockBoundary onRetry={onRetry}>
            {load.data.empty ? (
              <div style={{ padding: 20 }}>
                <Vazio pessoa={pessoa} />
              </div>
            ) : (
              // A chave muda com o filtro: a lista nova abre na página 1 (critério 22).
              <Lista key={`${filtro.event_type ?? TODOS}-${filtro.route ?? TODOS}-${filtro.modelo ?? TODOS}-${filtro.pessoa ?? ""}-${filtro.month ?? ""}`} data={load.data} pessoa={pessoa} onLimpar={onLimpar} pagina={pagina} paginando={paginando} onPagina={onPagina} />
            )}
          </BlockBoundary>
        )}
      </Card>
    </Reveal>
  );
}

// ---------------------------------------------------------------- eventos por dia (R3b, S4)
const ALTURA_DIA = 220;

/**
 * Os eventos por dia, acima da tabela (critérios 35 a 37): colunas empilhadas por tipo, nas cores das
 * contagens, do mesmo pedido da tabela. Some no mês sem evento; a dica só tem dia, tipo e contagem.
 */
function PorDiaBloco({ load, filtrando, erroLista, erroDaPagina }: { load: Load; filtrando: boolean; erroLista: string | null; erroDaPagina: boolean }) {
  const c = useChartTheme();
  const amber = useTom("amber");
  const orange = useTom("orange");
  const slate = useTom("slate");
  // A falha de uma página não muda o recorte: o gráfico fica (critério 13). A de um filtro o tira.
  if (load.kind !== "ready" || load.data.empty || (erroLista !== null && !erroDaPagina)) return null;
  const pontos = (load.data as RegistrosComDia).por_dia ?? [];
  if (!filtrando && !pontos.some((p) => p.total > 0)) return null;
  // A troca de pessoa (critério 34) leva o neutro da lateral, o único tom que não repete as outras quatro cores nos dois modos.
  const cor: Record<TipoRegistro, string> = { turn: c.rotas.numero, blocked_by_limit: amber!.color, access_denied: orange!.color, attachment_rejected: slate!.color, person_swap: c.palette[4] };
  // O quinto tipo vem só para o administrador; a legenda segue os tipos que o `switch` mandou.
  const ordem = pontos.some((p) => p.tipo === "person_swap") ? ORDEM_ADMIN : ORDEM;
  const nomes = ordem.map((tipo) => ({ tipo, nome: pontos.find((p) => p.tipo === tipo)?.tipo_nome ?? tipo }));
  const totais = ordem.map((tipo) => `${nomes.find((n) => n.tipo === tipo)!.nome}, ${pontos.filter((p) => p.tipo === tipo).reduce((soma, p) => soma + p.total, 0)}`);
  return (
    <Reveal index={3}>
      <Card
        title={
          <Flex align="center" gap={8}>
            <BarChartOutlined />
            <span>Eventos por dia</span>
          </Flex>
        }
        styles={{ body: { padding: 20 } }}
      >
        {filtrando ? (
          <GraficoSkeleton altura={ALTURA_DIA} />
        ) : (
          <Grafico
            tipo="coluna"
            stack
            data={pontos}
            xField="rotulo"
            yField="total"
            colorField="tipo_nome"
            series={nomes.map((n) => ({ valor: n.nome, cor: cor[n.tipo] }))}
            altura={ALTURA_DIA}
            yNome="eventos"
            yInteiro
            resumo={`${load.data.mes_titulo}, eventos por dia. Total do mês: ${totais.join("; ")}.`}
            focaveis={pontos.filter((p) => p.total > 0)}
            dica={{
              titulo: (d) => String(d.rotulo),
              item: (d) => ({ name: String(d.tipo_nome), value: fmt(Number(d.total)), color: cor[d.tipo as TipoRegistro] }),
            }}
          />
        )}
      </Card>
    </Reveal>
  );
}

// ---------------------------------------------------------------- página
export function Registros({ pessoa }: { pessoa: Pessoa }) {
  const [load, setLoad] = useState<Load>({ kind: "loading" });
  const [filtro, setFiltro] = useState<FiltroRegistros>(SEM_FILTRO);
  // Enquanto a chamada do filtro corre, só a lista mostra o carregando; as contagens ficam.
  const [filtrando, setFiltrando] = useState(false);
  // Critério 15: a falha da troca de um filtro fica só na lista; as contagens já na tela não dependem do filtro (AD-044).
  const [erroLista, setErroLista] = useState<string | null>(null);
  // A página da tabela é pedida ao `switch`; a troca de página só marca a tabela como carregando (critério 10).
  const [pagina, setPagina] = useState(1);
  const [paginando, setPaginando] = useState(false);
  const [erroDaPagina, setErroDaPagina] = useState(false);
  // Só a última chamada desenha: a resposta de um filtro ou de uma página já trocados é descartada (critério 12).
  const pedido = useRef(0);

  // "tudo": contagens, gráfico e lista recarregam; "lista": só a lista e o gráfico; "pagina": só a tabela.
  const buscar = useCallback((escolhido: FiltroRegistros, modo: "tudo" | "lista" | "pagina", numero: number) => {
    const atual = ++pedido.current;
    setErroLista(null);
    setErroDaPagina(modo === "pagina");
    setPagina(numero);
    setFiltrando(modo === "lista");
    setPaginando(modo === "pagina");
    if (modo === "tudo") setLoad({ kind: "loading" });
    api
      .registros(escolhido, numero)
      .then((data) => {
        if (atual === pedido.current) setLoad({ kind: "ready", data });
      })
      .catch((failure: unknown) => {
        if (atual !== pedido.current) return;
        const message = failure instanceof ApiError ? failure.message : "";
        if (modo === "tudo") setLoad({ kind: "error", message });
        else setErroLista(message);
      })
      .finally(() => {
        if (atual !== pedido.current) return;
        setFiltrando(false);
        setPaginando(false);
      });
  }, []);

  useEffect(() => buscar(SEM_FILTRO, "tudo", 1), [buscar]);
  // "Atualizar" e "Tentar de novo" refazem a chamada com os filtros em uso, na página 1 (critérios 11 e 16).
  const fetchRegistros = useCallback(() => buscar(filtro, "tudo", 1), [buscar, filtro]);
  // O erro de uma página ou de um filtro pede de novo a mesma página, só na lista (critério 13).
  const retryLista = () => buscar(filtro, erroDaPagina ? "pagina" : "lista", pagina);
  const paginar = (numero: number) => buscar(filtro, "pagina", numero);
  const filtrar = (novo: FiltroRegistros) => {
    setFiltro(novo);
    buscar(novo, load.kind === "ready" ? "lista" : "tudo", 1);
  };
  // A pessoa e o mês mudam também as contagens (critérios 63 e 66): a página inteira recarrega.
  const recortar = (novo: FiltroRegistros) => {
    setFiltro(novo);
    buscar(novo, "tudo", 1);
  };

  // A busca por pessoa espera a digitação parar e vai ao `switch`.
  const [busca, setBusca] = useState("");
  const filtroAtual = useRef(filtro);
  filtroAtual.current = filtro;
  const primeira = useRef(true);
  useEffect(() => {
    if (primeira.current) {
      primeira.current = false;
      return;
    }
    const espera = window.setTimeout(() => recortar({ ...filtroAtual.current, pessoa: busca.trim() || null }), 300);
    return () => window.clearTimeout(espera);
  }, [busca]);
  const limpar = () => {
    setBusca("");
    recortar({ ...SEM_FILTRO, month: filtro.month });
  };

  const [meses, setMeses] = useState<RegistrosData["meses"]>([]);
  useEffect(() => {
    if (load.kind === "ready" && load.data.meses) setMeses(load.data.meses);
  }, [load]);
  const titulo = load.kind === "ready" ? load.data.mes_titulo : (meses.find((opcao) => opcao.valor === filtro.month)?.label ?? "Mês corrente");

  return (
    <>
      <Flex justify="space-between" align="flex-end" wrap gap={12} style={{ margin: "4px 0 20px" }}>
        <Flex vertical gap={2}>
          <Flex align="center" gap={6}>
            <Typography.Title level={2} style={{ margin: 0, fontWeight: 700 }}>
              Registros
            </Typography.Title>
            <Ajuda chave="registros" />
          </Flex>
          <Typography.Text type="secondary">
            {titulo} · {alcance(pessoa)}
          </Typography.Text>
          <Typography.Text type="secondary">{SEM_TEXTO}</Typography.Text>
        </Flex>
        <Flex gap={12} align="center" wrap>
          <MesSelect meses={meses} valor={filtro.month ?? meses[0]?.valor ?? null} onChange={(mes) => recortar({ ...filtro, month: mes })} disabled={load.kind === "loading"} />
          <Button icon={<ReloadOutlined />} onClick={fetchRegistros} loading={load.kind === "loading"}>
            Atualizar
          </Button>
        </Flex>
      </Flex>

      <Flex vertical gap={16}>
        <BlockBoundary onRetry={fetchRegistros}>
          <Contagens load={load} admin={pessoa.perfil === "admin"} onRetry={fetchRegistros} />
        </BlockBoundary>
        <BlockBoundary onRetry={fetchRegistros}>
          <PorDiaBloco load={load} filtrando={filtrando} erroLista={erroLista} erroDaPagina={erroDaPagina} />
        </BlockBoundary>
        <ListaBloco load={load} filtrando={filtrando} paginando={paginando} pagina={pagina} onPagina={paginar} onRetryLista={retryLista} erroLista={erroLista} filtro={filtro} pessoa={pessoa} busca={busca} onBusca={setBusca} onFiltro={filtrar} onLimpar={limpar} onRetry={fetchRegistros} />
      </Flex>
    </>
  );
}
