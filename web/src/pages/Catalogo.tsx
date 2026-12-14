import { ApiOutlined, AppstoreOutlined, CheckCircleOutlined, ExclamationCircleOutlined, MinusCircleOutlined, SafetyCertificateOutlined, ToolOutlined } from "@ant-design/icons";
import { Button, Col, Descriptions, Drawer, Empty, Flex, Grid, Input, Row, Segmented, Select, Tag, Typography, theme } from "antd";
import { useState } from "react";
import { Reveal } from "@/components/motion";
import { go, goItem, useItemDoEndereco } from "@/routes";
import { CONSULTA_INICIAL, porId, ver, type Consulta, type FiltroSituacao, type FiltroTipo, type Item, type Perfil } from "@/vitrine/catalogo";
import { SEGREDO_NA_TELA } from "@/vitrine/dados";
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
  const { itens } = useCatalogo();
  const [consulta, setConsulta] = useState<Consulta>(CONSULTA_INICIAL);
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
      </Flex>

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
        <Vazio admin={perfil === "admin"} onLimpar={() => setConsulta(CONSULTA_INICIAL)} />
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

      <Detalhe item={aberto} onFechar={() => go("catalogo")} />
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

function Vazio({ admin, onLimpar }: { admin: boolean; onLimpar: () => void }) {
  return (
    <Empty image={<AppstoreOutlined style={{ fontSize: 48 }} aria-hidden />} description={<Typography.Text strong>Nenhum item encontrado</Typography.Text>} style={{ padding: "40px 0" }}>
      <Flex vertical align="center" gap={12}>
        {!admin && <Typography.Text type="secondary">Quem cadastra é o administrador.</Typography.Text>}
        <Flex gap={8} wrap justify="center">
          <Button onClick={onLimpar}>Limpar a busca</Button>
        </Flex>
      </Flex>
    </Empty>
  );
}

function Detalhe({ item, onFechar }: { item: Item | undefined; onFechar: () => void }) {
  const screens = Grid.useBreakpoint();
  const { token } = theme.useToken();
  // O último item aberto fica desenhado enquanto a gaveta fecha.
  const [ultimo, setUltimo] = useState<Item | undefined>(item);
  if (item && item !== ultimo) setUltimo(item);
  const mostrado = item ?? ultimo;

  return (
    <Drawer open={Boolean(item)} onClose={onFechar} size={screens.md ? 520 : "100%"} title={mostrado?.nome} extra={mostrado && <SituacaoTag ativo={mostrado.ativo} />} destroyOnHidden={false}>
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
                        <Tag color={f.liberada ? "success" : undefined} style={{ margin: 0, flex: "none" }}>
                          {f.liberada ? "Liberada" : "Não liberada"}
                        </Tag>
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
