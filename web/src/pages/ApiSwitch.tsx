import { ApiOutlined, CheckCircleOutlined, KeyOutlined, MinusCircleOutlined, RollbackOutlined, SafetyCertificateOutlined, StopOutlined } from "@ant-design/icons";
import { Button, Card, Col, Collapse, Descriptions, Flex, Row, Tag, Typography } from "antd";
import { Reveal } from "@/components/motion";
import { go, goItem, useItemDoEndereco } from "@/routes";
import { SISTEMAS, TIPOS_DE_DADO, type Sistema } from "@/vitrine/dados";
import { contarChaves, inteiro } from "@/vitrine/numeros";
import { BarraLimite, CabecalhoVitrine, CartaoClicavel, Numero, Pastilha, SecaoNumerada, Trilha, useTopoAoTrocar } from "@/vitrine/ui";

const COMO_FUNCIONARIA =
  "Um sistema da empresa recebe uma chave, emitida pelo time de tecnologia. Cada pergunta que ele manda passa pela mesma regra do switch que escolhe a rota, gasta o limite do mês do sistema e entra no registro com o nome dele. A chave revogada deixa de chamar o switch.";

function SituacaoChave({ ativa }: { ativa: boolean }) {
  return ativa ? (
    <Tag color="success" icon={<CheckCircleOutlined />} style={{ margin: 0 }}>
      Chave ativa
    </Tag>
  ) : (
    <Tag color="error" icon={<StopOutlined />} style={{ margin: 0 }}>
      Chave revogada
    </Tag>
  );
}

const tokens = (s: Sistema) => `${inteiro(s.uso)} de ${inteiro(s.limite)} tokens`;

/**
 * "API do switch" (critérios 29 a 33): sistemas que usariam o switch, só leitura. O detalhe é página própria em
 * `#/api-switch?item=<id>`; nenhum caractere de chave aparece em lugar nenhum.
 */
export function ApiSwitch() {
  const id = useItemDoEndereco();
  useTopoAoTrocar(id);
  const aberto = SISTEMAS.find((s) => s.id === id);
  return aberto ? <Detalhe sistema={aberto} /> : <Lista />;
}

function Lista() {
  const contagem = contarChaves(SISTEMAS);
  return (
    <>
      <CabecalhoVitrine chave="api-switch" titulo="API do switch" sub="Outros sistemas da empresa usariam o switch: a mesma regra de rota, o mesmo limite e o mesmo registro do chat." />
      <Flex vertical gap={24}>
        <Collapse items={[{ key: "como", label: "Como funcionaria?", children: <Typography.Paragraph style={{ margin: 0 }}>{COMO_FUNCIONARIA}</Typography.Paragraph> }]} />

        <Row gutter={[16, 16]}>
          <Col xs={24} md={8}>
            <Reveal index={0}>
              <Numero rotulo="Sistemas" valor={inteiro(contagem.sistemas)} nota="de exemplo" icone={<ApiOutlined />} focal />
            </Reveal>
          </Col>
          <Col xs={24} md={8}>
            <Reveal index={1}>
              <Numero rotulo="Chaves ativas" valor={inteiro(contagem.ativas)} nota="emitidas pelo time de tecnologia" icone={<KeyOutlined />} />
            </Reveal>
          </Col>
          <Col xs={24} md={8}>
            <Reveal index={2}>
              <Numero rotulo="Chaves revogadas" valor={inteiro(contagem.revogadas)} nota="não chamam mais o switch" icone={<StopOutlined />} />
            </Reveal>
          </Col>
        </Row>

        <Row gutter={[16, 16]}>
          <Col xs={24} lg={16}>
            <section aria-labelledby="sistemas-lista">
              <Flex align="baseline" justify="space-between" gap={12} style={{ marginBottom: 12 }}>
                <Typography.Title level={3} id="sistemas-lista" style={{ margin: 0, fontSize: 17 }}>
                  Sistemas da empresa
                </Typography.Title>
                <Typography.Text type="secondary">{`${SISTEMAS.length} sistemas`}</Typography.Text>
              </Flex>
              <Flex vertical gap={16}>
                {SISTEMAS.map((sistema, i) => (
                  <Reveal index={i} key={sistema.id}>
                    <CartaoSistema sistema={sistema} />
                  </Reveal>
                ))}
              </Flex>
            </section>
          </Col>
          <Col xs={24} lg={8}>
            <Reveal index={1}>
              <Card
                title={
                  <Flex align="center" gap={8}>
                    <SafetyCertificateOutlined aria-hidden />
                    <span style={{ whiteSpace: "normal" }}>O que a proteção poderia cobrir</span>
                  </Flex>
                }
                styles={{ body: { padding: 20 } }}
              >
                <Flex vertical gap={10}>
                  {TIPOS_DE_DADO.map((tipo) => (
                    <Flex key={tipo.nome} justify="space-between" align="center" gap={8} wrap>
                      <Typography.Text strong={tipo.hoje}>{tipo.nome}</Typography.Text>
                      {tipo.hoje ? (
                        <Tag color="success" icon={<CheckCircleOutlined />} style={{ margin: 0 }}>
                          Funciona hoje
                        </Tag>
                      ) : (
                        <Tag icon={<MinusCircleOutlined />} style={{ margin: 0 }}>
                          Não coberto
                        </Tag>
                      )}
                    </Flex>
                  ))}
                  <Typography.Text type="secondary" style={{ marginTop: 6 }}>
                    Cada tipo novo mudaria a frase de segurança, que é aprovada à parte.
                  </Typography.Text>
                </Flex>
              </Card>
            </Reveal>
          </Col>
        </Row>
      </Flex>
    </>
  );
}

function CartaoSistema({ sistema }: { sistema: Sistema }) {
  return (
    <CartaoClicavel rotulo={`Abrir ${sistema.nome}`} onAbrir={() => goItem("api-switch", sistema.id)}>
      <Flex vertical gap={14}>
        <Flex justify="space-between" align="flex-start" gap={12} wrap>
          <Flex gap={12} align="center">
            <Pastilha>
              <ApiOutlined />
            </Pastilha>
            <Flex vertical>
              <Typography.Text strong style={{ fontSize: 16 }}>
                {sistema.nome}
              </Typography.Text>
              <Typography.Text type="secondary">{`Setor dono: ${sistema.setor}`}</Typography.Text>
            </Flex>
          </Flex>
          <SituacaoChave ativa={sistema.chaveAtiva} />
        </Flex>
        <BarraLimite uso={sistema.uso} limite={sistema.limite} texto={`Uso do mês: ${tokens(sistema)}`} rotulo={`Uso do ${sistema.nome}`} />
        <Typography.Text type="secondary" className="tabular">{`Chave emitida em ${sistema.emitida}`}</Typography.Text>
      </Flex>
    </CartaoClicavel>
  );
}

function Detalhe({ sistema }: { sistema: Sistema }) {
  return (
    <>
      <Trilha chave="api-switch" lista="API do switch" nome={sistema.nome} />
      <CabecalhoVitrine chave="api-switch" titulo={sistema.nome} sub={sistema.para} extra={<SituacaoChave ativa={sistema.chaveAtiva} />} />
      <Flex vertical gap={16}>
        <SecaoNumerada numero={1} titulo="Sistema">
          <Descriptions
            column={1}
            size="small"
            items={[
              { key: "nome", label: "Nome", children: sistema.nome },
              { key: "setor", label: "Setor dono", children: sistema.setor },
              { key: "para", label: "Para que usaria", children: sistema.para },
            ]}
          />
        </SecaoNumerada>
        <SecaoNumerada numero={2} titulo="Chave">
          <Descriptions
            column={1}
            size="small"
            items={[
              { key: "situacao", label: "Situação", children: <SituacaoChave ativa={sistema.chaveAtiva} /> },
              { key: "emitida", label: "Emitida em", children: <span className="tabular">{sistema.emitida}</span> },
              { key: "valor", label: "Valor da chave", children: "Não aparece aqui. Fica com o time de tecnologia." },
            ]}
          />
        </SecaoNumerada>
        <SecaoNumerada numero={3} titulo="Limite e uso do mês">
          <Flex vertical gap={12}>
            <BarraLimite uso={sistema.uso} limite={sistema.limite} texto={tokens(sistema)} rotulo={`Uso do ${sistema.nome}`} />
            <Typography.Text type="secondary">O sistema passaria pelas mesmas três rotas e pela mesma regra do CPF e do CNPJ. Cada chamada entraria no registro com o nome do sistema.</Typography.Text>
          </Flex>
        </SecaoNumerada>
      </Flex>
      <Button icon={<RollbackOutlined />} onClick={() => go("api-switch")} style={{ marginTop: 20 }}>
        Voltar para a lista
      </Button>
    </>
  );
}
