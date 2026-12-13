import {
  AimOutlined,
  CalculatorOutlined,
  CheckCircleOutlined,
  CloseCircleOutlined,
  FileSearchOutlined,
  InfoCircleOutlined,
  LoadingOutlined,
  MinusCircleOutlined,
  UndoOutlined,
} from "@ant-design/icons";
import { Alert, Button, Card, Col, Descriptions, Empty, Flex, Form, Input, Progress, Row, Skeleton, Tag, Typography, theme } from "antd";
import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import {
  api,
  ApiError,
  type CampoSimulador,
  type CenarioEmpate,
  type Cotacao,
  type Simulador as Resposta,
  type SituacaoSimulador,
  type TextosSimulador,
} from "@/api";
import { moeda } from "@/components/Moeda";
import { Reveal } from "@/components/motion";
import { BlockError } from "@/pages/Uso";
import { tint } from "@/theme/accents";
import { useThemeState } from "@/theme/theme-context";
import { Ajuda } from "@/components/Ajuda";

const ESPERA_MS = 400; // A3: recalcula 400 ms depois da última tecla, ou no Enter
const PROXIMO_PASSO = "O arquivo da medição não foi lido. Sem ele o simulador não calcula.";

const CAMPOS: { campo: CampoSimulador; rotulo: string; inputMode: "numeric" | "decimal"; prefixo?: string }[] = [
  { campo: "pessoas", rotulo: "Pessoas", inputMode: "numeric" },
  { campo: "licenca_usd", rotulo: "Preço da licença (US$ por pessoa por mês)", inputMode: "decimal", prefixo: "US$" },
  { campo: "perguntas_dia", rotulo: "Perguntas por pessoa por dia", inputMode: "numeric" },
];

const VAZIOS: TextosSimulador = { pessoas: "", licenca_usd: "", perguntas_dia: "" };

/** Os campos mostram o que a API leu: a licença com vírgula, como se digita em pt-BR. */
function textosDe(data: Resposta): TextosSimulador {
  return {
    pessoas: String(data.entrada.pessoas),
    licenca_usd: data.entrada.licenca_usd.replace(".", ","),
    perguntas_dia: String(data.entrada.perguntas_dia),
  };
}

// ---------------------------------------------------------------- peças do resultado
function Nota({ texto, onAccent }: { texto: string | null; onAccent: boolean }) {
  const { token } = theme.useToken();
  if (!texto) return null;
  return (
    <Typography.Text className="tabular" style={{ display: "block", fontSize: 12, color: onAccent ? tint(token.colorTextLightSolid, 0.75) : token.colorTextSecondary }}>
      {texto}
    </Typography.Text>
  );
}

function Total({ titulo, valor, real, cotacao, onAccent, testId }: { titulo: string; valor: string; real?: string; cotacao: Cotacao; onAccent: boolean; testId: string }) {
  const { token } = theme.useToken();
  const { principal, nota } = moeda(valor, real, cotacao);
  return (
    <Flex vertical gap={2}>
      <Typography.Text style={{ fontSize: 13, color: onAccent ? tint(token.colorTextLightSolid, 0.75) : token.colorTextSecondary }}>{titulo}</Typography.Text>
      <Typography.Text className="tabular" data-testid={testId} style={{ fontSize: 30, fontWeight: 700, lineHeight: 1.27, color: onAccent ? token.colorTextLightSolid : undefined, overflowWrap: "anywhere" }}>
        {principal}
      </Typography.Text>
      <Nota texto={nota} onAccent={onAccent} />
    </Flex>
  );
}

function Resultado({ data, onAccent }: { data: Resposta; onAccent: boolean }) {
  const { token } = theme.useToken();
  const r = data.resultado;
  if (!r) return null;
  const muted = onAccent ? tint(token.colorTextLightSolid, 0.75) : token.colorTextSecondary;
  const fg = onAccent ? token.colorTextLightSolid : undefined;
  const comReal = (valor: string, real?: string) => {
    const { principal, nota } = moeda(valor, real, data.cotacao);
    return (
      <div>
        <span className="tabular">{principal}</span>
        <Nota texto={nota} onAccent={onAccent} />
      </div>
    );
  };
  return (
    <Flex vertical gap={18}>
      <Row gutter={[24, 16]}>
        <Col xs={24} sm={12}>
          <Total titulo="Pago por uso no mês" valor={r.uso_total_label} real={r.uso_total_brl_label} cotacao={data.cotacao} onAccent={onAccent} testId="uso-total" />
        </Col>
        <Col xs={24} sm={12}>
          <Total titulo="Licenças no mês" valor={r.licencas_total_label} real={r.licencas_total_brl_label} cotacao={data.cotacao} onAccent={onAccent} testId="licencas-total" />
        </Col>
      </Row>
      <div>
        <Progress
          percent={Math.min(r.percentual, 100)}
          showInfo={false}
          // No claro a barra é a cor do texto: o amarelo sobre o trilho claro não chega a 3:1.
          strokeColor={onAccent ? token.colorTextLightSolid : token.colorText}
          railColor={onAccent ? tint(token.colorTextLightSolid, 0.15) : undefined}
          aria-label={`O pago por uso é ${r.percentual_label} do custo das licenças`}
        />
        <Typography.Text style={{ fontSize: 12, color: muted }} data-testid="percentual">
          O pago por uso é {r.percentual_label} do custo das licenças
        </Typography.Text>
      </div>
      <Descriptions
        size="small"
        column={1}
        items={[
          { key: "diferenca", label: "Diferença no cenário", children: comReal(r.diferenca_label, r.diferenca_brl_label) },
          { key: "pessoa", label: "Pago por uso por pessoa", children: comReal(r.uso_pessoa_label, r.uso_pessoa_brl_label) },
        ]}
        styles={{ label: { color: onAccent ? tint(token.colorTextLightSolid, 0.7) : undefined, width: 170 }, content: { color: fg } }}
      />
      <Typography.Text style={{ color: muted }} data-testid="cenario">
        Calculado para: {r.cenario_real ?? r.cenario}
      </Typography.Text>
    </Flex>
  );
}

function NaoMedido({ frase }: { frase: string }) {
  return (
    <Empty image={<FileSearchOutlined style={{ fontSize: 32 }} aria-hidden />} description={
      <Flex vertical gap={4}>
        <Typography.Text strong>{frase}</Typography.Text>
        <Typography.Text type="secondary">{PROXIMO_PASSO}</Typography.Text>
      </Flex>
    } />
  );
}

function Premissas({ data }: { data: Resposta }) {
  const p = data.premissas;
  if (!p) return null;
  return (
    <Descriptions
      size="small"
      column={1}
      items={[
        { key: "dias", label: "Dias no mês", children: <span className="tabular">{p.dias_mes}</span> },
        {
          key: "turno",
          label: "Custo por turno",
          children: (
            <div>
              <span className="tabular">{moeda(p.custo_turno_label, p.custo_turno_brl_label, data.cotacao).principal}</span>
              <Nota texto={moeda(p.custo_turno_label, p.custo_turno_brl_label, data.cotacao).nota} onAccent={false} />
            </div>
          ),
        },
        { key: "origem", label: "Origem", children: p.origem },
      ]}
      styles={{ label: { width: 120 } }}
    />
  );
}

// ---------------------------------------------------------------- ponto de empate (S2)
// Verde e vermelho só aqui, que é estado (AD-025), sempre com ícone e texto; "no ponto" fica neutro.
const SITUACAO: Record<SituacaoSimulador, { texto: string; color?: "success" | "error"; icon: ReactNode }> = {
  abaixo: { texto: "Abaixo da licença", color: "success", icon: <CheckCircleOutlined /> },
  acima: { texto: "Acima da licença", color: "error", icon: <CloseCircleOutlined /> },
  "no ponto": { texto: "No ponto de empate", icon: <MinusCircleOutlined /> },
};

function Numeros({ cenario }: { cenario: CenarioEmpate }) {
  return (
    <Descriptions
      size="small"
      column={1}
      items={[
        { key: "turnos", label: "Turnos por pessoa no mês", children: <span className="tabular">{cenario.turnos_mes_label}</span> },
        { key: "tokens", label: "Tokens por pessoa no mês", children: <span className="tabular">{cenario.tokens_mes_label}</span> },
      ]}
      styles={{ label: { width: 190 } }}
    />
  );
}

function SemCustoToken({ aviso }: { aviso: string }) {
  return (
    <Flex align="start" gap={8}>
      <InfoCircleOutlined aria-hidden style={{ marginTop: 4 }} />
      <Typography.Text type="secondary">{aviso}</Typography.Text>
    </Flex>
  );
}

function Faixa({ cenario }: { cenario: CenarioEmpate }) {
  const { token } = theme.useToken();
  return (
    <Flex vertical gap={6} data-testid={`empate-${cenario.id}`}>
      <Typography.Text strong>{cenario.rotulo}</Typography.Text>
      {cenario.perguntas_dia_label === null ? (
        <SemCustoToken aviso={cenario.aviso ?? ""} />
      ) : (
        <>
          <Typography.Text>
            <span className="tabular" style={{ fontSize: 22, fontWeight: 700, color: token.colorText }} data-testid={`empate-${cenario.id}-perguntas`}>
              {cenario.perguntas_dia_label}
            </span>{" "}
            <Typography.Text type="secondary">{cenario.perguntas_dia_unidade}</Typography.Text>
          </Typography.Text>
          <Numeros cenario={cenario} />
        </>
      )}
    </Flex>
  );
}

function PontoDeEmpate({ data }: { data: Resposta }) {
  const { token } = theme.useToken();
  const empate = data.empate;
  const r = data.resultado;
  if (!empate || !r) return null;
  const { ponto, faixa } = empate;
  const situacao = SITUACAO[r.situacao];
  return (
    <Card
      data-testid="bloco-empate"
      title={
        <Flex align="center" gap={8}>
          <AimOutlined aria-hidden />
          <span>Ponto de empate</span>
        </Flex>
      }
      styles={{ body: { padding: 20 } }}
    >
      <Flex vertical gap={20}>
        <Row gutter={[24, 20]}>
          <Col xs={24} lg={9}>
            <Flex vertical gap={6} data-testid="empate-mix">
              <Typography.Text style={{ fontSize: 13, color: token.colorTextSecondary }} data-testid="empate-licenca">
                Na licença de <span className="tabular">{data.entrada.licenca_real ?? data.entrada.licenca_label}</span>, o pago por uso empata em
              </Typography.Text>
              {ponto.perguntas_dia_label === null ? (
                <SemCustoToken aviso={ponto.aviso ?? ""} />
              ) : (
                <>
                  <Typography.Text className="tabular" style={{ fontSize: 44, fontWeight: 700, lineHeight: 1.1 }} data-testid="empate-mix-perguntas">
                    {ponto.perguntas_dia_label}
                  </Typography.Text>
                  <Typography.Text strong>{ponto.perguntas_dia_unidade}</Typography.Text>
                  <Typography.Text type="secondary">{ponto.rotulo}</Typography.Text>
                  <Numeros cenario={ponto} />
                </>
              )}
            </Flex>
          </Col>
          <Col xs={24} lg={15}>
            <Flex vertical gap={10}>
              <Typography.Text style={{ fontSize: 13, color: token.colorTextSecondary }}>Faixa, da rota forte à simples</Typography.Text>
              <Row gutter={[24, 16]}>
                {faixa.map((cenario) => (
                  <Col key={cenario.id} xs={24} sm={12}>
                    <Faixa cenario={cenario} />
                  </Col>
                ))}
              </Row>
            </Flex>
          </Col>
        </Row>
        <Flex align="center" gap={10} wrap data-testid="situacao">
          <Tag color={situacao.color} variant="filled" icon={situacao.icon} style={{ margin: 0, borderRadius: 999 }} data-testid="situacao-tag">
            {situacao.texto}
          </Tag>
          <Typography.Text data-testid="situacao-frase">{r.frase_real ?? r.frase}</Typography.Text>
        </Flex>
      </Flex>
    </Card>
  );
}

// ---------------------------------------------------------------- carregando
function Carregando() {
  return (
    <Row gutter={[16, 16]} aria-busy="true">
      <Col xs={24} lg={9}>
        <Card styles={{ body: { padding: 20 } }} style={{ height: "100%" }}>
          <Skeleton active title={{ width: "40%" }} paragraph={{ rows: 7, width: ["30%", "100%", "50%", "100%", "45%", "100%", "60%"] }} />
        </Card>
      </Col>
      <Col xs={24} lg={15}>
        <Card styles={{ body: { padding: 20 } }} style={{ height: "100%" }}>
          <Skeleton active title={{ width: "35%" }} paragraph={{ rows: 6, width: ["60%", "100%", "40%", "80%", "70%", "90%"] }} />
        </Card>
      </Col>
      <Col xs={24}>
        <Card styles={{ body: { padding: 20 } }}>
          <Skeleton active title={{ width: "25%" }} paragraph={{ rows: 4, width: ["20%", "60%", "100%", "70%"] }} />
        </Card>
      </Col>
    </Row>
  );
}

// ---------------------------------------------------------------- página
type Falha = { message: string } | null;
type Recusa = { campo: CampoSimulador | null; message: string } | null;

export function Simulador() {
  const { token } = theme.useToken();
  const { mode } = useThemeState();
  const [textos, setTextos] = useState<TextosSimulador>(VAZIOS);
  const [data, setData] = useState<Resposta | null>(null);
  const [primeira, setPrimeira] = useState(true);
  const [calculando, setCalculando] = useState(false);
  const [falha, setFalha] = useState<Falha>(null);
  const [recusa, setRecusa] = useState<Recusa>(null);
  const pedido = useRef(0);
  const espera = useRef<number | undefined>(undefined);
  const respondeu = useRef(false);

  /** Chama a rota; `textos` nulo é o cenário inicial, que também preenche os campos. Só a última resposta vale. */
  const calcular = useCallback((enviados: TextosSimulador | null) => {
    window.clearTimeout(espera.current);
    const id = ++pedido.current;
    setCalculando(true);
    api
      .simulador(enviados ?? undefined)
      .then((resposta) => {
        if (id !== pedido.current) return;
        respondeu.current = true;
        setData(resposta);
        setFalha(null);
        setRecusa(null);
        if (enviados === null) setTextos(textosDe(resposta));
      })
      .catch((failure: unknown) => {
        if (id !== pedido.current) return;
        if (failure instanceof ApiError && failure.status === 422) {
          setRecusa({ campo: (failure.campo as CampoSimulador | null) ?? null, message: failure.message });
          // Sem nenhuma resposta boa, o erro da primeira carga continua no bloco (critério 18).
          if (respondeu.current) setFalha(null);
        } else {
          setFalha({ message: failure instanceof ApiError ? failure.message : "" });
        }
      })
      .finally(() => {
        if (id !== pedido.current) return;
        setCalculando(false);
        setPrimeira(false);
      });
  }, []);

  useEffect(() => {
    calcular(null);
    return () => window.clearTimeout(espera.current);
  }, [calcular]);

  const mudar = (campo: CampoSimulador, valor: string) => {
    const novos = { ...textos, [campo]: valor };
    setTextos(novos);
    window.clearTimeout(espera.current);
    espera.current = window.setTimeout(() => calcular(novos), ESPERA_MS);
  };

  const tentarDeNovo = () => (data === null ? calcular(null) : calcular(textos));

  if (primeira && data === null) {
    return (
      <>
        <Cabecalho />
        <Carregando />
      </>
    );
  }

  const onAccent = mode === "dark" && data?.resultado != null && falha === null;
  const recusaGeral = recusa !== null && recusa.campo === null ? recusa.message : null;

  let bloco: ReactNode;
  if (falha) bloco = <BlockError message={falha.message} onRetry={tentarDeNovo} />;
  else if (data?.nao_medido) bloco = <NaoMedido frase={data.nao_medido} />;
  else if (data) bloco = <Resultado data={data} onAccent={onAccent} />;

  return (
    <>
      <Cabecalho />
      {data && (
        <Alert
          type="info"
          showIcon
          icon={<InfoCircleOutlined />}
          title="Antes de ler os números"
          description={
            <ul style={{ margin: 0, paddingInlineStart: 18 }} data-testid="avisos">
              {data.avisos.map((aviso) => (
                <li key={aviso}>{aviso}</li>
              ))}
            </ul>
          }
          style={{ marginBottom: 16 }}
        />
      )}
      <Row gutter={[16, 16]}>
        <Col xs={24} lg={9}>
          <Reveal index={0}>
            <Card
              title={
                <Flex align="center" gap={8}>
                  <CalculatorOutlined aria-hidden />
                  <span>Premissas</span>
                </Flex>
              }
              style={{ height: "100%" }}
              styles={{ body: { padding: 20 } }}
            >
              <Form layout="vertical" requiredMark={false} onSubmitCapture={(event) => event.preventDefault()}>
                {CAMPOS.map(({ campo, rotulo, inputMode, prefixo }) => {
                  const erro = recusa?.campo === campo ? recusa.message : null;
                  return (
                    <Form.Item key={campo} label={rotulo} htmlFor={`sim-${campo}`} validateStatus={erro ? "error" : undefined} help={erro ?? undefined} style={{ marginBottom: 16 }}>
                      <Input
                        id={`sim-${campo}`}
                        value={textos[campo]}
                        inputMode={inputMode}
                        prefix={prefixo}
                        autoComplete="off"
                        status={erro ? "error" : undefined}
                        aria-invalid={erro ? true : undefined}
                        onChange={(event) => mudar(campo, event.target.value)}
                        onPressEnter={() => calcular(textos)}
                      />
                    </Form.Item>
                  );
                })}
              </Form>
              {recusaGeral && (
                <Typography.Text type="danger" role="alert" style={{ display: "block", marginBottom: 12 }}>
                  {recusaGeral}
                </Typography.Text>
              )}
              <Button icon={<UndoOutlined />} onClick={() => calcular(null)} block>
                Voltar ao cenário inicial
              </Button>
              {data && (
                <div style={{ marginTop: 20 }}>
                  <Premissas data={data} />
                </div>
              )}
            </Card>
          </Reveal>
        </Col>
        <Col xs={24} lg={15}>
          <Reveal index={1}>
            <Card
              data-testid="bloco-resultado"
              aria-busy={calculando || undefined}
              title={
                <Flex align="center" gap={8} style={{ color: onAccent ? token.colorTextLightSolid : undefined }}>
                  <span>Resultado do mês</span>
                </Flex>
              }
              extra={
                calculando ? (
                  <Flex align="center" gap={6} style={{ color: onAccent ? token.colorTextLightSolid : token.colorTextSecondary, fontSize: 12 }}>
                    <LoadingOutlined aria-hidden />
                    <span>Recalculando</span>
                  </Flex>
                ) : null
              }
              style={{ height: "100%", background: onAccent ? token.colorPrimary : undefined, border: onAccent ? "none" : undefined }}
              styles={{ header: onAccent ? { borderBottomColor: tint(token.colorTextLightSolid, 0.15) } : undefined, body: { padding: 20 } }}
            >
              {bloco}
            </Card>
          </Reveal>
        </Col>
        {data?.empate && !falha && (
          <Col xs={24}>
            <Reveal index={2}>
              <PontoDeEmpate data={data} />
            </Reveal>
          </Col>
        )}
      </Row>
    </>
  );
}

function Cabecalho() {
  return (
    <Flex vertical gap={4} style={{ margin: "4px 0 20px" }}>
      <Flex align="center" gap={10} wrap>
        <Flex align="center" gap={6}>
          <Typography.Title level={2} style={{ margin: 0, fontWeight: 700 }}>
            Simulador de retorno
          </Typography.Title>
          <Ajuda chave="simulador" />
        </Flex>
        <Tag variant="filled" style={{ margin: 0, borderRadius: 999 }} data-testid="tag-simulacao">
          Simulação
        </Tag>
      </Flex>
      <Typography.Text type="secondary">Quanto o pago por uso custaria no mês contra o preço das licenças.</Typography.Text>
    </Flex>
  );
}
