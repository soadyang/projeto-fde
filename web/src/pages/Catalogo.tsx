import { ApiOutlined, AppstoreOutlined, CheckCircleOutlined, DownOutlined, ExclamationCircleOutlined, InfoCircleOutlined, MinusCircleOutlined, PlusOutlined, SafetyCertificateOutlined, ToolOutlined } from "@ant-design/icons";
import { Alert, Button, Col, Collapse, Descriptions, Drawer, Dropdown, Empty, Flex, Form, Grid, Input, InputNumber, Row, Segmented, Select, Switch, Tag, Typography, theme } from "antd";
import { useState } from "react";
import { Reveal } from "@/components/motion";
import { goItem, useItemDoEndereco } from "@/routes";
import { alternarAtivo, CONSULTA_INICIAL, ferramentasDeExemplo, liberarFerramenta, porId, prefixoDe, salvar, ver, type Autenticacao, type Consulta, type Ferramenta, type FiltroSituacao, type FiltroTipo, type Item, type Perfil, type Tipo } from "@/vitrine/catalogo";
import { NOMES_DE_SEGREDO, SEGREDO_NA_TELA } from "@/vitrine/dados";
import { useCatalogo } from "@/vitrine/estado";
import { CabecalhoVitrine, CartaoClicavel, Pastilha } from "@/vitrine/ui";

const TIPOS: { label: string; value: FiltroTipo }[] = [
  { label: "Todos", value: "todos" },
  { label: "Servidores MCP", value: "servidor" },
  { label: "Skills", value: "skill" },
];
const SITUACOES: { label: string; value: FiltroSituacao }[] = [
  { label: "Todas as situações", value: "todas" },
  { label: "Ativos", value: "ativos" },
  { label: "Inativos", value: "inativos" },
];
const ROTULO_TIPO = { skill: "Skill", servidor: "Servidor MCP" } as const;
const pessoasNoMes = (n: number) => (n === 1 ? "1 pessoa no mês" : `${n.toLocaleString("pt-BR")} pessoas no mês`);

/**
 * "Skills e MCP" (critérios 7 a 14): o catálogo numa tela só. A regra do que aparece mora em `vitrine/catalogo.ts`
 * (door 1); aqui só se desenha. O item aberto vai no endereço, `#/catalogo?item=<id>` (door 3).
 */
export function Catalogo({ perfil, setor }: { perfil: Perfil; setor: string | null }) {
  const { itens, setItens } = useCatalogo();
  const admin = perfil === "admin";
  const [consulta, setConsulta] = useState<Consulta>(CONSULTA_INICIAL);
  const [novo, setNovo] = useState<Tipo | null>(null);
  const [salvo, setSalvo] = useState(false);
  const aberto = porId(itens, useItemDoEndereco());
  const vista = ver(itens, consulta, perfil, setor);
  const mudar = (mudanca: Partial<Consulta>) => setConsulta((atual) => ({ ...atual, ...mudanca }));
  const abrir = (item: Item) => goItem("catalogo", item.id);

  return (
    <>
      <CabecalhoVitrine chave="catalogo" titulo="Skills e MCP" sub="As tarefas que a empresa ensinaria ao chat e os sistemas da empresa que ele poderia consultar." />

      <Flex wrap gap={12} align="center" style={{ marginBottom: 24 }}>
        <Input.Search
          allowClear
          value={consulta.busca}
          onChange={(event) => mudar({ busca: event.target.value })}
          placeholder="Procurar por nome ou descrição"
          aria-label="Procurar por nome ou descrição"
          style={{ flex: "1 1 260px", minWidth: 0 }}
        />
        <Segmented<FiltroTipo> options={TIPOS} value={consulta.tipo} onChange={(tipo) => mudar({ tipo })} aria-label="Tipo" />
        <Select<FiltroSituacao> options={SITUACOES} value={consulta.situacao} onChange={(situacao) => mudar({ situacao })} aria-label="Situação" popupMatchSelectWidth={false} style={{ minWidth: 190 }} />
        {admin && <Adicionar onEscolher={setNovo} />}
      </Flex>

      {salvo && (
        <Alert
          type="info"
          showIcon
          icon={<InfoCircleOutlined />}
          closable={{ onClose: () => setSalvo(false), "aria-label": "Fechar o aviso" }}
          title="Nada foi gravado. O item fica na lista só até a página ser recarregada."
          role="status"
          style={{ marginBottom: 20 }}
        />
      )}

      {vista.modo === "secoes" ? (
        <Flex vertical gap={28}>
          {vista.secoes.map((secao, s) => (
            <section key={secao.titulo} aria-labelledby={`secao-${s}`}>
              <Flex align="baseline" justify="space-between" gap={12} style={{ marginBottom: 10 }}>
                <Typography.Title level={3} id={`secao-${s}`} style={{ margin: 0, fontSize: 17 }}>
                  {secao.titulo}
                </Typography.Title>
                <Button type="link" onClick={() => mudar({ tudo: true })} style={{ paddingInline: 0 }}>
                  Mostrar tudo
                </Button>
              </Flex>
              <Row gutter={[16, 16]}>
                {secao.itens.map((item, i) => (
                  <Col xs={24} lg={12} key={item.id}>
                    <Reveal index={i}>
                      <LinhaItem item={item} onAbrir={() => abrir(item)} />
                    </Reveal>
                  </Col>
                ))}
              </Row>
            </section>
          ))}
        </Flex>
      ) : vista.itens.length === 0 ? (
        <Vazio admin={admin} onLimpar={() => setConsulta(CONSULTA_INICIAL)} onEscolher={setNovo} />
      ) : (
        <Flex vertical gap={12}>
          <Flex align="center" justify="space-between" gap={12} wrap>
            <Typography.Text type="secondary" role="status" className="tabular">
              {vista.contagem}
            </Typography.Text>
            {consulta.tudo && (
              <Button type="link" onClick={() => mudar({ tudo: false })} style={{ paddingInline: 0 }}>
                Ver por seção
              </Button>
            )}
          </Flex>
          <Row gutter={[16, 16]}>
            {vista.itens.map((item, i) => (
              <Col xs={24} lg={12} key={item.id}>
                <Reveal index={Math.min(i, 6)}>
                  <LinhaItem item={item} onAbrir={() => abrir(item)} />
                </Reveal>
              </Col>
            ))}
          </Row>
        </Flex>
      )}

      <Detalhe
        item={aberto}
        admin={admin}
        onFechar={() => window.location.replace("#/catalogo")}
        onAlternar={(id) => setItens(alternarAtivo(itens, id))}
        onLiberar={(id, ferramenta, liberada) => setItens(liberarFerramenta(itens, id, ferramenta, liberada))}
      />
      <Formulario
        tipo={novo}
        onFechar={() => setNovo(null)}
        onSalvar={(lista) => {
          setItens(lista);
          setNovo(null);
          setSalvo(true);
        }}
        itens={itens}
      />
    </>
  );
}

function SituacaoTag({ ativo }: { ativo: boolean }) {
  return ativo ? (
    <Tag color="success" icon={<CheckCircleOutlined />} style={{ margin: 0 }}>
      Ativo
    </Tag>
  ) : (
    <Tag icon={<MinusCircleOutlined />} style={{ margin: 0 }}>
      Inativo
    </Tag>
  );
}

function LinhaItem({ item, onAbrir }: { item: Item; onAbrir: () => void }) {
  const grava = item.ferramentas?.some((f) => f.grava);
  return (
    <CartaoClicavel rotulo={`Abrir ${item.nome}`} onAbrir={onAbrir} bodyStyle={{ padding: 16 }}>
      <Flex gap={14} align="flex-start">
        <Pastilha>{item.tipo === "skill" ? <ToolOutlined /> : <ApiOutlined />}</Pastilha>
        <Flex vertical gap={4} style={{ minWidth: 0, flex: 1 }}>
          <Flex wrap gap={8} align="center">
            <Typography.Text strong style={{ fontSize: 15 }}>
              {item.nome}
            </Typography.Text>
            {!item.ativo && <SituacaoTag ativo={false} />}
            {grava && <Tag style={{ margin: 0 }}>Pede confirmação</Tag>}
          </Flex>
          <Typography.Text type="secondary" ellipsis={{ tooltip: item.descricao }}>
            {item.descricao}
          </Typography.Text>
          <Typography.Text type="secondary" style={{ fontSize: 13 }} className="tabular">
            {`${ROTULO_TIPO[item.tipo]} · ${item.setor} · ${pessoasNoMes(item.pessoas)}`}
          </Typography.Text>
        </Flex>
      </Flex>
    </CartaoClicavel>
  );
}

// "Adicionar" pede a escolha entre skill e servidor antes de abrir o formulário (critério 15). Só o administrador o vê.
function Adicionar({ onEscolher }: { onEscolher: (tipo: Tipo) => void }) {
  return (
    <Dropdown
      trigger={["click"]}
      menu={{
        items: [
          { key: "skill", icon: <ToolOutlined />, label: "Skill" },
          { key: "servidor", icon: <ApiOutlined />, label: "Servidor MCP" },
        ],
        onClick: ({ key }) => onEscolher(key as Tipo),
      }}
    >
      <Button type="primary" icon={<PlusOutlined />}>
        Adicionar <DownOutlined aria-hidden />
      </Button>
    </Dropdown>
  );
}

function Vazio({ admin, onLimpar, onEscolher }: { admin: boolean; onLimpar: () => void; onEscolher: (tipo: Tipo) => void }) {
  return (
    <Empty image={<AppstoreOutlined style={{ fontSize: 48 }} aria-hidden />} description={<Typography.Text strong>Nenhum item encontrado</Typography.Text>} style={{ padding: "40px 0" }}>
      <Flex vertical align="center" gap={12}>
        {!admin && <Typography.Text type="secondary">Quem cadastra é o administrador.</Typography.Text>}
        <Flex gap={8} wrap justify="center">
          <Button onClick={onLimpar}>Limpar a busca</Button>
          {admin && <Adicionar onEscolher={onEscolher} />}
        </Flex>
      </Flex>
    </Empty>
  );
}

function Detalhe({ item, admin, onFechar, onAlternar, onLiberar }: { item: Item | undefined; admin: boolean; onFechar: () => void; onAlternar: (id: string) => void; onLiberar: (id: string, ferramenta: string, liberada: boolean) => void }) {
  const screens = Grid.useBreakpoint();
  const { token } = theme.useToken();
  // O último item aberto fica desenhado enquanto a gaveta fecha.
  const [ultimo, setUltimo] = useState<Item | undefined>(item);
  if (item && item !== ultimo) setUltimo(item);
  const mostrado = item ?? ultimo;

  return (
    <Drawer open={Boolean(item)} onClose={onFechar} size={screens.md ? 520 : "100%"} title={mostrado?.nome} extra={mostrado && <SituacaoTag ativo={mostrado.ativo} />} destroyOnHidden={false}
      footer={
        admin && mostrado ? (
          <Flex justify="flex-end">
            <Button onClick={() => onAlternar(mostrado.id)}>{mostrado.ativo ? "Desativar" : "Ativar"}</Button>
          </Flex>
        ) : undefined
      }
    >
      {mostrado && (
        <Flex vertical gap={20}>
          <Typography.Paragraph style={{ margin: 0 }}>{mostrado.descricao}</Typography.Paragraph>
          <Descriptions
            size="small"
            column={1}
            bordered
            items={[
              { key: "tipo", label: "Tipo", children: ROTULO_TIPO[mostrado.tipo] },
              { key: "setor", label: "Setor dono", children: mostrado.setor },
              { key: "uso", label: "Uso", children: `${pessoasNoMes(mostrado.pessoas)} (exemplo)` },
              ...(mostrado.tipo === "skill"
                ? [{ key: "entrega", label: "Entrega", children: mostrado.entrega }]
                : [
                    { key: "prefixo", label: "Prefixo das ferramentas", children: <Typography.Text code>{mostrado.prefixo}</Typography.Text> },
                    { key: "endereco", label: "Endereço", children: <Typography.Text code>{mostrado.endereco || "Não informado"}</Typography.Text> },
                    { key: "tempo", label: "Tempo limite", children: `${mostrado.tempoLimite} segundos` },
                    { key: "auth", label: "Autenticação", children: mostrado.autenticacao },
                    ...(mostrado.nomeDoSegredo ? [{ key: "segredo", label: "Segredo", children: mostrado.nomeDoSegredo }] : []),
                  ]),
            ]}
          />

          {mostrado.tipo === "skill" ? (
            <>
              <Flex vertical gap={6}>
                <Typography.Title level={4} style={{ margin: 0, fontSize: 15 }}>
                  Quando e para que usar
                </Typography.Title>
                <Typography.Paragraph style={{ margin: 0 }}>{mostrado.quando || "Não informado."}</Typography.Paragraph>
              </Flex>
              <Flex vertical gap={6}>
                <Typography.Title level={4} style={{ margin: 0, fontSize: 15 }}>
                  Parâmetros
                </Typography.Title>
                {mostrado.parametros && mostrado.parametros.length > 0 ? (
                  <ul style={{ margin: 0, paddingInlineStart: 20 }}>
                    {mostrado.parametros.map((p) => (
                      <li key={p}>{p}</li>
                    ))}
                  </ul>
                ) : (
                  <Typography.Text type="secondary">Nenhum parâmetro.</Typography.Text>
                )}
              </Flex>
            </>
          ) : (
            <>
              <Flex gap={8} align="flex-start">
                <SafetyCertificateOutlined style={{ marginTop: 4, color: token.colorTextSecondary }} aria-hidden />
                <Typography.Text type="secondary">{SEGREDO_NA_TELA}</Typography.Text>
              </Flex>
              <Flex vertical gap={8}>
                <Typography.Title level={4} style={{ margin: 0, fontSize: 15 }}>
                  Ferramentas
                </Typography.Title>
                {mostrado.ferramentas && mostrado.ferramentas.length > 0 ? (
                  <Flex vertical>
                    {mostrado.ferramentas.map((f) => (
                      <Flex key={f.nome} justify="space-between" align="center" gap={12} style={{ padding: "10px 0", borderBottom: `1px solid ${token.colorBorderSecondary}` }}>
                        <Flex vertical style={{ minWidth: 0 }}>
                          <Typography.Text code style={{ alignSelf: "flex-start" }}>
                            {f.nome}
                          </Typography.Text>
                          <Typography.Text type="secondary" style={{ fontSize: 13 }}>
                            {f.descricao}
                            {f.grava && (
                              <>
                                {" · "}
                                <ExclamationCircleOutlined aria-hidden /> grava: pede confirmação
                              </>
                            )}
                          </Typography.Text>
                        </Flex>
                        <Flex align="center" gap={8} style={{ flex: "none" }}>
                          <Tag color={f.liberada ? "success" : undefined} style={{ margin: 0 }}>
                            {f.liberada ? "Liberada" : "Não liberada"}
                          </Tag>
                          {admin && <Switch size="small" checked={f.liberada} onChange={(liberada) => onLiberar(mostrado.id, f.nome, liberada)} aria-label={`Liberar ${f.nome}`} />}
                        </Flex>
                      </Flex>
                    ))}
                  </Flex>
                ) : (
                  <Typography.Text type="secondary">Nenhuma ferramenta descoberta.</Typography.Text>
                )}
              </Flex>
            </>
          )}
        </Flex>
      )}
    </Drawer>
  );
}

const AUTENTICACOES: Autenticacao[] = ["Sem autenticação", "Token", "Cabeçalho próprio"];
const GUIA = {
  skill: "Uma skill é uma instrução que a empresa escreve uma vez para o chat repetir uma tarefa sempre do mesmo jeito. Diga quando usar, o que ela pede e o que entrega.",
  servidor: "Um servidor MCP liga o chat a um sistema da empresa. Cada ferramenta que ele oferece leva o prefixo do nome, e a que grava pede a confirmação da pessoa no chat.",
} as const;

type Campos = { nome: string; quando: string; parametros: string; entrega: "Texto" | "Arquivo"; endereco: string; tempoLimite: number; autenticacao: Autenticacao; nomeDoSegredo: string; ferramentas: Ferramenta[] };
const VAZIO: Campos = { nome: "", quando: "", parametros: "", entrega: "Texto", endereco: "", tempoLimite: 30, autenticacao: "Token", nomeDoSegredo: NOMES_DE_SEGREDO[0], ferramentas: [] };

/**
 * Os formulários de skill e de servidor (critérios 15 a 20), em gaveta. Nenhum campo de senha e nenhum campo de valor de
 * segredo: o segredo é escolhido pelo nome. "Testar" não faz requisição; "Salvar" põe o item na lista da visita.
 */
function Formulario({ tipo, itens, onFechar, onSalvar }: { tipo: Tipo | null; itens: Item[]; onFechar: () => void; onSalvar: (itens: Item[]) => void }) {
  const screens = Grid.useBreakpoint();
  const [campos, setCampos] = useState<Campos>(VAZIO);
  const [erro, setErro] = useState<string | null>(null);
  const [testado, setTestado] = useState(false);
  const [guia, setGuia] = useState<string[]>([]);
  const [ultimo, setUltimo] = useState<Tipo | null>(tipo);
  if (tipo && tipo !== ultimo) setUltimo(tipo);
  const mostrado = tipo ?? ultimo;
  const mudar = (mudanca: Partial<Campos>) => setCampos((atual) => ({ ...atual, ...mudanca }));
  const limpar = () => {
    setCampos(VAZIO);
    setErro(null);
    setTestado(false);
    setGuia([]);
  };
  const fechar = () => {
    limpar();
    onFechar();
  };
  const enviar = () => {
    const resultado =
      mostrado === "skill"
        ? salvar(itens, { tipo: "skill", nome: campos.nome, quando: campos.quando, parametros: campos.parametros, entrega: campos.entrega })
        : salvar(itens, { tipo: "servidor", nome: campos.nome, endereco: campos.endereco, tempoLimite: campos.tempoLimite, autenticacao: campos.autenticacao, nomeDoSegredo: campos.nomeDoSegredo, ferramentas: campos.ferramentas });
    if (!resultado.ok) {
      setErro(resultado.erro);
      return;
    }
    limpar();
    onSalvar(resultado.itens);
  };
  const prefixo = prefixoDe(campos.nome);

  return (
    <Drawer
      open={tipo !== null}
      onClose={fechar}
      size={screens.md ? 520 : "100%"}
      title={mostrado === "servidor" ? "Novo servidor MCP" : "Nova skill"}
      footer={
        <Flex justify="flex-end" gap={8}>
          <Button onClick={fechar}>Cancelar</Button>
          <Button type="primary" onClick={enviar}>
            Salvar
          </Button>
        </Flex>
      }
    >
      {mostrado && (
        <Form layout="vertical" requiredMark={false} autoComplete="off" onFinish={enviar}>
          <Collapse ghost activeKey={guia} onChange={(chaves) => setGuia(chaves)} items={[{ key: "guia", label: "O que é?", children: <Typography.Paragraph style={{ margin: 0 }}>{GUIA[mostrado]}</Typography.Paragraph> }]} style={{ marginBottom: 12 }} />
          <Form.Item
            label="Nome"
            htmlFor="vitrine-nome"
            validateStatus={erro ? "error" : undefined}
            help={erro ?? (mostrado === "servidor" ? (prefixo ? `Prefixo das ferramentas: ${prefixo}` : "O nome vira o prefixo das ferramentas.") : undefined)}
          >
            <Input
              id="vitrine-nome"
              value={campos.nome}
              onChange={(event) => {
                mudar({ nome: event.target.value });
                if (erro) setErro(null);
              }}
              placeholder={mostrado === "servidor" ? "Sistema de viagens" : "Resumir ata de reunião"}
              aria-invalid={erro ? true : undefined}
            />
          </Form.Item>
          {mostrado === "skill" ? (
            <>
              <Form.Item label="Quando e para que usar" htmlFor="vitrine-quando">
                <Input.TextArea id="vitrine-quando" value={campos.quando} onChange={(event) => mudar({ quando: event.target.value })} autoSize={{ minRows: 3 }} placeholder="Quando a pessoa colar uma ata e pedir um resumo com responsáveis e prazos." />
              </Form.Item>
              <Form.Item label="Parâmetros" help="Um por linha." htmlFor="vitrine-parametros">
                <Input.TextArea id="vitrine-parametros" value={campos.parametros} onChange={(event) => mudar({ parametros: event.target.value })} autoSize={{ minRows: 2 }} placeholder={"texto da ata (obrigatório)\nformato do resumo"} />
              </Form.Item>
              <Form.Item label="Entrega">
                <Segmented<"Texto" | "Arquivo"> options={["Texto", "Arquivo"]} value={campos.entrega} onChange={(entrega) => mudar({ entrega })} aria-label="Entrega" />
              </Form.Item>
            </>
          ) : (
            <>
              <Form.Item label="Endereço" help="Fictício: não leva a lugar nenhum." htmlFor="vitrine-endereco">
                <Input id="vitrine-endereco" value={campos.endereco} onChange={(event) => mudar({ endereco: event.target.value })} placeholder="https://viagens.intranet.example/mcp" />
              </Form.Item>
              <Form.Item label="Tempo limite" htmlFor="vitrine-tempo">
                <InputNumber id="vitrine-tempo" min={1} max={300} value={campos.tempoLimite} onChange={(valor) => mudar({ tempoLimite: valor ?? 30 })} suffix="segundos" style={{ width: 180 }} />
              </Form.Item>
              <Form.Item label="Autenticação" htmlFor="vitrine-auth">
                <Select<Autenticacao> id="vitrine-auth" options={AUTENTICACOES.map((a) => ({ value: a, label: a }))} value={campos.autenticacao} onChange={(autenticacao) => mudar({ autenticacao })} />
              </Form.Item>
              {campos.autenticacao !== "Sem autenticação" && (
                <Form.Item label="Segredo" htmlFor="vitrine-segredo" help="O segredo é escolhido pelo nome. O valor nunca é digitado nem mostrado aqui.">
                  <Select<string> id="vitrine-segredo" options={NOMES_DE_SEGREDO.map((n) => ({ value: n, label: n }))} value={campos.nomeDoSegredo} onChange={(nomeDoSegredo) => mudar({ nomeDoSegredo })} />
                </Form.Item>
              )}
              <Flex vertical gap={12}>
                <Button
                  icon={<ApiOutlined />}
                  onClick={() => {
                    setTestado(true);
                    mudar({ ferramentas: ferramentasDeExemplo(campos.nome) });
                  }}
                  style={{ alignSelf: "flex-start" }}
                >
                  Testar e descobrir ferramentas
                </Button>
                {testado && (
                  <>
                    <Alert type="info" showIcon icon={<InfoCircleOutlined />} title="Resultado de exemplo. Nenhuma conexão foi feita." role="status" />
                    {campos.ferramentas.map((f) => (
                      <Flex key={f.nome} justify="space-between" align="center" gap={12}>
                        <Flex vertical style={{ minWidth: 0 }}>
                          <Typography.Text code style={{ alignSelf: "flex-start" }}>
                            {f.nome}
                          </Typography.Text>
                          <Typography.Text type="secondary" style={{ fontSize: 13 }}>
                            {f.descricao}
                            {f.grava && " · grava: pede confirmação"}
                          </Typography.Text>
                        </Flex>
                        <Switch
                          size="small"
                          checked={f.liberada}
                          onChange={(liberada) => mudar({ ferramentas: campos.ferramentas.map((x) => (x.nome === f.nome ? { ...x, liberada } : x)) })}
                          aria-label={`Liberar ${f.nome}`}
                        />
                      </Flex>
                    ))}
                  </>
                )}
              </Flex>
            </>
          )}
        </Form>
      )}
    </Drawer>
  );
}
