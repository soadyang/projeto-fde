import { ArrowLeftOutlined, ReadOutlined, SearchOutlined, TeamOutlined, UnorderedListOutlined, UserOutlined } from "@ant-design/icons";
import { Button, Card, Drawer, Empty, Flex, Grid, Input, Skeleton, Typography, theme } from "antd";
import { useCallback, useEffect, useRef, useState } from "react";
import { api, ApiError, type ConversaEquipe, type Equipe as EquipeData, type PessoaEquipe } from "@/api";
import { PessoaAvatar } from "@/components/PessoaAvatar";
import { MarcaDesativada, MarcaSituacao } from "@/components/Desativada";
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
const BUSCA = "Buscar pelo nome ou e-mail";
const ESCOLHA_PESSOA = "Escolha uma pessoa da equipe para ver as conversas dela.";

type Load<T> = { kind: "loading" } | { kind: "error"; message: string } | { kind: "ready"; data: T };

const errorText = (failure: unknown) => (failure instanceof ApiError ? failure.message : "Não foi possível concluir agora.");

// ---------------------------------------------------------------- pessoas da equipe, com busca
function Pessoas({ load, busca, escolhida, onBusca, onEscolher, onRetry }: { load: Load<EquipeData>; busca: string; escolhida: string | null; onBusca: (texto: string) => void; onEscolher: (pessoa: PessoaEquipe) => void; onRetry: () => void }) {
  const { token } = theme.useToken();
  return (
    <Flex vertical gap={12} style={{ height: "100%", minHeight: 0 }}>
      {/* O campo fica fora da rolagem, à vista com qualquer tamanho de equipe (critério 61). */}
      <Input
        prefix={<SearchOutlined aria-hidden />}
        allowClear={{ label: "Limpar a busca" }}
        maxLength={100}
        value={busca}
        onChange={(event) => onBusca(event.target.value)}
        placeholder={BUSCA}
        aria-label={BUSCA}
        style={{ flexShrink: 0 }}
      />
      <div style={{ flex: 1, minHeight: 0, overflowY: "auto", margin: "0 -4px", padding: "0 4px" }}>
        {load.kind === "loading" && (
          <Flex vertical gap={14} aria-busy="true" aria-label="Carregando a equipe" style={{ padding: "4px 12px" }}>
            {[0, 1, 2, 3].map((i) => (
              <Skeleton key={i} active avatar={{ size: "small" }} title={{ width: "60%" }} paragraph={{ rows: 1, width: ["35%"] }} />
            ))}
          </Flex>
        )}
        {load.kind === "error" && <BlockError message={load.message} onRetry={onRetry} />}
        {load.kind === "ready" && load.data.pessoas.length === 0 && (
          // A busca sem ninguém: diz o que foi digitado e oferece a saída (critério 59).
          <Empty image={<SearchOutlined style={{ fontSize: 32, color: token.colorTextTertiary }} />} description={<Typography.Text>{`Ninguém da equipe com "${busca.trim()}" no nome ou no e-mail.`}</Typography.Text>}>
            <Button onClick={() => onBusca("")}>Limpar a busca</Button>
          </Empty>
        )}
        {load.kind === "ready" && load.data.pessoas.length > 0 && (
          <Flex vertical gap={4} role="list" aria-label="Pessoas da equipe">
            {load.data.pessoas.map((pessoa) => {
              const marcada = pessoa.email === escolhida;
              return (
                <div role="listitem" key={pessoa.email}>
                  <Button
                    block
                    type="text"
                    variant={marcada ? "filled" : "text"}
                    color="default"
                    aria-current={marcada ? "true" : undefined}
                    onClick={() => onEscolher(pessoa)}
                    style={{ height: "auto", padding: "8px 12px", justifyContent: "flex-start", textAlign: "left" }}
                  >
                    <Flex align="center" gap={10} style={{ minWidth: 0, width: "100%" }}>
                      <PessoaAvatar avatar={pessoa.avatar} size={32} />
                      <Flex vertical style={{ minWidth: 0, flex: 1 }}>
                        <Typography.Text strong={marcada} ellipsis>
                          {pessoa.nome}
                        </Typography.Text>
                        {pessoa.cargo && (
                          <Typography.Text type="secondary" style={{ fontSize: 12 }} ellipsis>
                            {pessoa.cargo}
                          </Typography.Text>
                        )}
                        {/* A marca vai na segunda linha, para não cortar o nome na lista estreita. */}
                        <Flex align="center" gap={8} wrap>
                          <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                            {pessoa.conversas_label}
                          </Typography.Text>
                          {pessoa.desativada && <MarcaDesativada />}
                          {pessoa.situacao && pessoa.situacao !== "desativada" && <MarcaSituacao situacao={pessoa.situacao} />}
                        </Flex>
                      </Flex>
                    </Flex>
                  </Button>
                </div>
              );
            })}
          </Flex>
        )}
      </div>
    </Flex>
  );
}

// ---------------------------------------------------------------- conversas da pessoa escolhida
function Conversas({ pessoa, ativa, onAbrir }: { pessoa: PessoaEquipe | null; ativa: number | null; onAbrir: (id: number) => void }) {
  const { token } = theme.useToken();
  if (pessoa === null) {
    return <Empty image={<UserOutlined style={{ fontSize: 32, color: token.colorTextTertiary }} />} description={ESCOLHA_PESSOA} style={{ marginTop: 32 }} />;
  }
  if (pessoa.conversas.length === 0) {
    return (
      <Typography.Text type="secondary" style={{ display: "block", padding: "0 12px", fontSize: 13 }}>
        {SEM_CONVERSA}
      </Typography.Text>
    );
  }
  return (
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
  );
}

// ---------------------------------------------------------------- página
export function Equipe() {
  const { token } = theme.useToken();
  const screens = Grid.useBreakpoint();
  const mobile = !screens.lg;

  const [lista, setLista] = useState<Load<EquipeData>>({ kind: "loading" });
  const [busca, setBusca] = useState("");
  // A pessoa escolhida fica guardada inteira: uma busca que a tira da lista não fecha as conversas dela.
  const [escolhida, setEscolhida] = useState<PessoaEquipe | null>(null);
  const [ativa, setAtiva] = useState<number | null>(null);
  const [aberta, setAberta] = useState<Load<ConversaEquipe> | null>(null);
  const [painel, setPainel] = useState(false);
  // Cada abertura ganha um número; uma resposta atrasada de outra conversa não sobrescreve a tela.
  const pedido = useRef(0);

  // A busca vai ao `switch` (critério 59); a última digitação vence, e uma resposta atrasada não sobrescreve a lista.
  const consulta = useRef(0);
  const carregarLista = useCallback((texto: string) => {
    const minha = ++consulta.current;
    setLista({ kind: "loading" });
    api
      .equipe(texto.trim() || undefined)
      .then((data) => minha === consulta.current && setLista({ kind: "ready", data }))
      .catch((failure: unknown) => minha === consulta.current && setLista({ kind: "error", message: errorText(failure) }));
  }, []);
  useEffect(() => {
    const espera = window.setTimeout(() => carregarLista(busca), busca ? 250 : 0);
    return () => window.clearTimeout(espera);
  }, [busca, carregarLista]);
  const recarregar = useCallback(() => carregarLista(busca), [busca, carregarLista]);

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

  // Cabeçalho, margens, as abas do grupo "Equipe" (S8) e as faixas do exemplo e da troca de pessoa (AD-074) saem da altura da janela.
  const altura = mobile
    ? "calc(100dvh - 64px - 52px - 66px - var(--faixa-exemplo, 0px) - var(--faixa-troca, 0px))"
    : "calc(100dvh - 64px - 64px - 66px - var(--faixa-exemplo, 0px) - var(--faixa-troca, 0px))";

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

  const escolher = (pessoa: PessoaEquipe) => {
    setEscolhida(pessoa);
    setAtiva(null);
    setAberta(null);
    pedido.current++;
  };
  const pessoasView = <Pessoas load={lista} busca={busca} escolhida={escolhida?.email ?? null} onBusca={setBusca} onEscolher={escolher} onRetry={recarregar} />;
  const conversasView = <Conversas pessoa={escolhida} ativa={ativa} onAbrir={abrir} />;
  const tituloConversas = escolhida ? `Conversas de ${escolhida.nome}` : "Conversas";
  const lida = aberta?.kind === "ready" ? aberta.data : null;
  // A conversa aberta não traz o estado da autora; ele vem da lista de GET /api/equipe que a tela já tem.
  const autora = lida !== null && lista.kind === "ready" ? lista.data.pessoas.find((p) => p.email.toLowerCase() === lida.pessoa.email.toLowerCase()) : undefined;
  const autoraDesativada = Boolean(autora?.desativada);

  return (
    <Flex gap={16} style={{ height: altura, minHeight: 460 }}>
      {!mobile && (
        <>
          <Card title={<Flex align="center" gap={4}>Equipe<Ajuda chave="equipe" /></Flex>} style={{ width: 280, flexShrink: 0, display: "flex", flexDirection: "column" }} styles={{ body: { flex: 1, minHeight: 0, padding: "16px 12px" } }}>
            {pessoasView}
          </Card>
          <Card title={<Typography.Text strong ellipsis>{tituloConversas}</Typography.Text>} style={{ width: 280, flexShrink: 0, display: "flex", flexDirection: "column" }} styles={{ body: { flex: 1, minHeight: 0, overflowY: "auto", padding: "16px 4px" } }}>
            {conversasView}
          </Card>
        </>
      )}
      {mobile && (
        // No celular, a gaveta mostra a equipe; escolhida a pessoa, mostra as conversas dela, com a volta para a equipe.
        <Drawer
          open={painel}
          onClose={() => setPainel(false)}
          title={escolhida ? <Flex align="center" gap={8} style={{ minWidth: 0 }}><Button type="text" size="small" icon={<ArrowLeftOutlined />} aria-label="Voltar para a equipe" onClick={() => setEscolhida(null)} /><Typography.Text strong ellipsis>{tituloConversas}</Typography.Text></Flex> : "Equipe"}
          placement="left"
          size={320}
          destroyOnHidden={false}
          styles={{ body: { display: "flex", flexDirection: "column", minHeight: 0 } }}
        >
          {escolhida ? conversasView : pessoasView}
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
                  {autora?.situacao && autora.situacao !== "desativada" && <MarcaSituacao situacao={autora.situacao} />}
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
                {mobile && <Ajuda chave="equipe" />}
              </Flex>
            )}
          </Flex>
        </Flex>

        <div style={{ flex: 1, minHeight: 0, overflowY: "auto", padding: "20px 16px" }}>
          {aberta === null && mobile && lista.kind === "error" && <BlockError message={lista.message} onRetry={recarregar} />}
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
