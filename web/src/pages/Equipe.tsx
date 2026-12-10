import { ReadOutlined, TeamOutlined, UnorderedListOutlined, UserOutlined } from "@ant-design/icons";
import { Button, Card, Drawer, Empty, Flex, Grid, Skeleton, Typography, theme } from "antd";
import { useCallback, useEffect, useRef, useState } from "react";
import { api, ApiError, type ConversaEquipe, type Equipe as EquipeData } from "@/api";
import { MarcaDesativada } from "@/components/Desativada";
import { ConversaSkeleton, Entra, TurnoView, when } from "@/components/Turno";
import { BlockError } from "@/pages/Uso";
import { Ajuda } from "@/components/Ajuda";

// Frases do plano (critérios 16, 17 e 18, A5): o teste e a banca leem estas.
const ESCOLHA = "Escolha uma conversa para ler.";
const VER = "Ver as conversas";
const VAZIO = "Nenhuma conversa na equipe.";
const VAZIO_PASSO = "As conversas aparecem aqui quando alguém da equipe usar o chat.";
const SEM_CONVERSA = "Nenhuma conversa ainda.";
const TITULO = "Conversas da equipe";

type Load<T> = { kind: "loading" } | { kind: "error"; message: string } | { kind: "ready"; data: T };

const errorText = (failure: unknown) => (failure instanceof ApiError ? failure.message : "Não foi possível concluir agora.");

// ---------------------------------------------------------------- lista por pessoa
function Lista({ load, ativa, onAbrir, onRetry }: { load: Load<EquipeData>; ativa: number | null; onAbrir: (id: number) => void; onRetry: () => void }) {
  const { token } = theme.useToken();
  if (load.kind === "loading") {
    return (
      <Flex vertical gap={20} aria-busy="true" style={{ padding: "0 12px" }}>
        {[0, 1].map((i) => (
          <Flex vertical gap={8} key={i}>
            <Skeleton.Button active size="small" style={{ width: 120 }} />
            <Skeleton active title={false} paragraph={{ rows: 3 }} />
          </Flex>
        ))}
      </Flex>
    );
  }
  if (load.kind === "error") return <BlockError message={load.message} onRetry={onRetry} />;
  return (
    <Flex vertical gap={20}>
      {load.data.pessoas.map((pessoa) => (
        <section key={pessoa.email} aria-label={pessoa.nome}>
          <Flex align="center" gap={8} style={{ padding: "0 12px 6px" }}>
            <UserOutlined style={{ color: token.colorTextTertiary }} />
            <Typography.Text strong ellipsis>
              {pessoa.nome}
            </Typography.Text>
            {pessoa.desativada && <MarcaDesativada />}
          </Flex>
          {pessoa.conversas.length === 0 ? (
            <Typography.Text type="secondary" style={{ display: "block", padding: "0 12px", fontSize: 13 }}>
              {SEM_CONVERSA}
            </Typography.Text>
          ) : (
            <Flex vertical gap={4} role="list" aria-label={`Conversas de ${pessoa.nome}`}>
              {pessoa.conversas.map((item) => (
                <div role="listitem" key={item.id}>
                  <Button
                    block
                    type="text"
                    variant={item.id === ativa ? "filled" : "text"}
                    color="default"
                    aria-current={item.id === ativa ? "true" : undefined}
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
                </div>
              ))}
            </Flex>
          )}
        </section>
      ))}
    </Flex>
  );
}

// ---------------------------------------------------------------- página
export function Equipe() {
  const { token } = theme.useToken();
  const screens = Grid.useBreakpoint();
  const mobile = !screens.lg;

  const [lista, setLista] = useState<Load<EquipeData>>({ kind: "loading" });
  const [ativa, setAtiva] = useState<number | null>(null);
  const [aberta, setAberta] = useState<Load<ConversaEquipe> | null>(null);
  const [painel, setPainel] = useState(false);
  // Cada abertura ganha um número; uma resposta atrasada de outra conversa não sobrescreve a tela.
  const pedido = useRef(0);

  const carregarLista = useCallback(() => {
    setLista({ kind: "loading" });
    api
      .equipe()
      .then((data) => setLista({ kind: "ready", data }))
      .catch((failure: unknown) => setLista({ kind: "error", message: errorText(failure) }));
  }, []);
  useEffect(carregarLista, [carregarLista]);

  const abrir = useCallback((id: number) => {
    const meu = ++pedido.current;
    setAtiva(id);
    setPainel(false);
    setAberta({ kind: "loading" });
    api
      .conversaEquipe(id)
      .then((data) => meu === pedido.current && setAberta({ kind: "ready", data }))
      .catch((failure: unknown) => meu === pedido.current && setAberta({ kind: "error", message: errorText(failure) }));
  }, []);

  const altura = mobile ? "calc(100dvh - 64px - 52px)" : "calc(100dvh - 64px - 64px)";

  // A equipe sem conversa nenhuma: o vazio, sem a lista (critério 17).
  if (lista.kind === "ready" && lista.data.vazio) {
    return (
      <Card style={{ minHeight: 360 }}>
        <Empty
          image={<TeamOutlined style={{ fontSize: 40, color: token.colorTextTertiary }} />}
          description={
            <Flex vertical gap={4}>
              <Typography.Text strong>{VAZIO}</Typography.Text>
              <Typography.Text type="secondary">{VAZIO_PASSO}</Typography.Text>
            </Flex>
          }
          style={{ marginTop: 64 }}
        />
      </Card>
    );
  }

  const listaView = <Lista load={lista} ativa={ativa} onAbrir={abrir} onRetry={carregarLista} />;
  const lida = aberta?.kind === "ready" ? aberta.data : null;
  // A conversa aberta não traz o estado da autora; ele vem da lista de GET /api/equipe que a tela já tem.
  const autoraDesativada =
    lida !== null && lista.kind === "ready" && lista.data.pessoas.some((p) => p.desativada && p.email.toLowerCase() === lida.pessoa.email.toLowerCase());

  return (
    <Flex gap={16} style={{ height: altura, minHeight: 460 }}>
      {!mobile && (
        <Card title={TITULO} style={{ width: 300, flexShrink: 0, display: "flex", flexDirection: "column" }} styles={{ body: { flex: 1, minHeight: 0, overflowY: "auto", padding: "16px 4px" } }}>
          {listaView}
        </Card>
      )}
      {mobile && (
        <Drawer open={painel} onClose={() => setPainel(false)} title={TITULO} placement="left" size={320} destroyOnHidden={false}>
          {listaView}
        </Drawer>
      )}

      <Card style={{ flex: 1, minWidth: 0, display: "flex", flexDirection: "column" }} styles={{ body: { flex: 1, minHeight: 0, padding: 0, display: "flex", flexDirection: "column" } }}>
        <Flex align="center" gap={8} style={{ padding: "12px 16px", borderBottom: `1px solid ${token.colorBorderSecondary}`, minHeight: 64 }}>
          {mobile && <Button icon={<UnorderedListOutlined />} aria-label="Abrir a lista de conversas" onClick={() => setPainel(true)} />}
          <Flex vertical style={{ flex: 1, minWidth: 0 }}>
            {aberta?.kind === "loading" && <Skeleton active title={{ width: 200 }} paragraph={false} />}
            {lida && (
              <>
                <Flex align="center" gap={8} style={{ minWidth: 0 }}>
                  <Typography.Text type="secondary" style={{ fontSize: 13 }} ellipsis>
                    {lida.pessoa.nome}
                  </Typography.Text>
                  {autoraDesativada && <MarcaDesativada />}
                </Flex>
                <Typography.Title level={4} style={{ margin: 0 }} ellipsis>
                  {lida.titulo}
                </Typography.Title>
              </>
            )}
            {(aberta === null || aberta.kind === "error") && (
              <Flex align="center" gap={4}>
                <Typography.Title level={4} style={{ margin: 0 }} ellipsis>
                  {TITULO}
                </Typography.Title>
                <Ajuda chave="equipe" />
              </Flex>
            )}
          </Flex>
        </Flex>

        <div style={{ flex: 1, minHeight: 0, overflowY: "auto", padding: "20px 16px" }}>
          {aberta === null && mobile && lista.kind === "error" && <BlockError message={lista.message} onRetry={carregarLista} />}
          {aberta === null && !(mobile && lista.kind === "error") && (
            <Empty
              image={<ReadOutlined style={{ fontSize: 40, color: token.colorTextTertiary }} />}
              description={<Typography.Text strong>{ESCOLHA}</Typography.Text>}
              style={{ marginTop: 48 }}
            >
              {mobile && (
                <Button type="primary" icon={<UnorderedListOutlined />} onClick={() => setPainel(true)}>
                  {VER}
                </Button>
              )}
            </Empty>
          )}
          {aberta?.kind === "loading" && <ConversaSkeleton />}
          {aberta?.kind === "error" && <BlockError message={aberta.message} onRetry={() => ativa !== null && abrir(ativa)} />}
          {lida && (
            <Flex vertical gap={28} style={{ maxWidth: 860, margin: "0 auto" }}>
              {lida.turnos.map((turno) => (
                <Entra key={turno.id}>
                  <TurnoView turno={turno} cotacao={lida.cotacao} leitura />
                </Entra>
              ))}
            </Flex>
          )}
        </div>
      </Card>
    </Flex>
  );
}
