import { DeleteOutlined, UploadOutlined } from "@ant-design/icons";
import { Alert, Button, Descriptions, Drawer, Flex, Grid, Radio, Typography, Upload, theme } from "antd";
import { useEffect, useState } from "react";
import { api, ApiError, PERFIL_LABEL, type Pessoa } from "@/api";
import { SO_LEITURA, useAmbiente } from "@/components/Exemplo";
import { PessoaAvatar } from "@/components/PessoaAvatar";
import { signatureGradient, sidebarSurface } from "@/theme/accents";
import { avatarFundo, avatarRotulo, CORES_AVATAR, type CorAvatar } from "@/theme/avatar";

const SO_A_PROPRIA = "Só a própria pessoa envia a imagem dela.";

/**
 * "Meu perfil" (critérios 25 a 27): o avatar grande, os dados só para leitura e as cinco cores do fundo.
 * A cor troca na hora; se o `switch` recusa ou não responde, volta à anterior e o painel diz por quê.
 * A imagem (R3c, critérios 42 a 44): enviar e remover; a recusa do `switch` aparece aqui e o avatar fica como estava.
 */
export function MeuPerfil({ open, pessoa, trocada, onClose, onPessoa }: { open: boolean; pessoa: Pessoa; trocada: boolean; onClose: () => void; onPessoa: (pessoa: Pessoa) => void }) {
  const { token } = theme.useToken();
  const mobile = !Grid.useBreakpoint().sm;
  const [cor, setCor] = useState<CorAvatar>(pessoa.avatar.cor);
  const [salvando, setSalvando] = useState(false);
  // No exemplo a cor não grava (decisão do autor de 10/12/2026): o seletor vem desativado, com a frase, sem pedido.
  const { exemplo } = useAmbiente();
  const [erro, setErro] = useState<string | null>(null);
  const [imagem, setImagem] = useState<{ fazendo: "enviando" | "removendo" | null; erro: string | null }>({ fazendo: null, erro: null });

  useEffect(() => {
    if (open) {
      setErro(null);
      setImagem({ fazendo: null, erro: null });
    }
  }, [open]);

  // No exemplo nada grava; na sessão do atalho, a imagem é só da própria pessoa (critério 39).
  const bloqueioImagem = exemplo ? SO_LEITURA : trocada ? SO_A_PROPRIA : null;
  const mexerNaImagem = async (fazendo: "enviando" | "removendo", pedido: () => Promise<{ pessoa: Pessoa }>) => {
    setImagem({ fazendo, erro: null });
    try {
      onPessoa((await pedido()).pessoa);
      setImagem({ fazendo: null, erro: null });
    } catch (failure) {
      setImagem({ fazendo: null, erro: failure instanceof ApiError ? failure.message : "Não foi possível salvar a imagem agora." });
    }
  };
  useEffect(() => setCor(pessoa.avatar.cor), [pessoa.avatar.cor]);

  const escolher = async (nova: CorAvatar) => {
    const anterior = cor;
    setCor(nova);
    setErro(null);
    setSalvando(true);
    try {
      onPessoa((await api.mudarCor(nova)).pessoa);
    } catch (failure) {
      setCor(anterior);
      setErro(failure instanceof ApiError ? failure.message : "Não foi possível salvar a cor agora.");
    } finally {
      setSalvando(false);
    }
  };

  const avatar = { ...pessoa.avatar, cor };
  return (
    <Drawer open={open} onClose={onClose} title="Meu perfil" size={mobile ? "100%" : 440} styles={{ body: { paddingTop: 0 } }}>
      <div style={{ margin: "0 -24px 56px", height: 96, background: sidebarSurface.background, position: "relative" }}>
        <div aria-hidden style={{ position: "absolute", inset: "auto 0 0 0", height: 3, background: signatureGradient }} />
        <PessoaAvatar avatar={avatar} size={88} style={{ position: "absolute", left: 24, bottom: -44, border: `4px solid ${token.colorBgElevated}` }} />
      </div>
      <Flex vertical gap={20}>
        <div>
          <Typography.Title level={4} style={{ margin: 0 }}>
            {pessoa.nome}
          </Typography.Title>
          {pessoa.cargo && <Typography.Text type="secondary">{pessoa.cargo}</Typography.Text>}
        </div>
        <Descriptions
          column={1}
          size="small"
          items={[
            { key: "email", label: "E-mail", children: pessoa.email },
            { key: "cargo", label: "Cargo", children: pessoa.cargo ?? "sem cargo" },
            { key: "perfil", label: "Perfil", children: PERFIL_LABEL[pessoa.perfil] },
            { key: "setor", label: "Setor", children: pessoa.setor ?? "sem setor" },
          ]}
        />
        <Flex vertical gap={10} role="group" aria-labelledby="imagem-do-avatar">
          <Typography.Text strong id="imagem-do-avatar">
            Imagem do avatar
          </Typography.Text>
          <Typography.Text type="secondary" style={{ fontSize: 13 }}>
            {bloqueioImagem ?? "PNG, JPEG ou WebP, até 1 MB. Ela entra no lugar do desenho, recortada no círculo."}
          </Typography.Text>
          {imagem.erro && <Alert type="error" showIcon title={imagem.erro} role="alert" />}
          <Flex gap={8} wrap>
            <Upload
              accept="image/png,image/jpeg,image/webp"
              showUploadList={false}
              disabled={bloqueioImagem !== null || imagem.fazendo !== null}
              beforeUpload={(file) => {
                void mexerNaImagem("enviando", () => api.enviarImagem(file));
                return false;
              }}
            >
              <Button icon={<UploadOutlined />} loading={imagem.fazendo === "enviando"} disabled={bloqueioImagem !== null || imagem.fazendo === "removendo"}>
                {imagem.fazendo === "enviando" ? "Enviando imagem" : "Enviar imagem"}
              </Button>
            </Upload>
            {pessoa.avatar.imagem && (
              <Button icon={<DeleteOutlined />} loading={imagem.fazendo === "removendo"} disabled={bloqueioImagem !== null || imagem.fazendo === "enviando"} onClick={() => void mexerNaImagem("removendo", api.removerImagem)}>
                Remover imagem
              </Button>
            )}
          </Flex>
        </Flex>
        <Flex vertical gap={10} role="group" aria-labelledby="cor-do-avatar">
          <Typography.Text strong id="cor-do-avatar">
            Cor do avatar
          </Typography.Text>
          {pessoa.avatar.imagem && (
            <Typography.Text type="secondary" style={{ fontSize: 13 }}>
              A cor vale para o desenho, que volta quando a imagem sai.
            </Typography.Text>
          )}
          {exemplo && (
            <Typography.Text type="secondary" style={{ fontSize: 13 }}>
              {SO_LEITURA}
            </Typography.Text>
          )}
          {erro && <Alert type="error" showIcon title={erro} />}
          <Radio.Group
            name="cor-do-avatar"
            value={cor}
            disabled={exemplo || salvando}
            onChange={(e) => void escolher(e.target.value as CorAvatar)}
            options={CORES_AVATAR.map((valor) => ({
              value: valor,
              label: (
                <Flex align="center" gap={8}>
                  <span aria-hidden style={{ width: 14, height: 14, borderRadius: 999, background: avatarFundo[valor], border: `1px solid ${token.colorBorder}`, display: "inline-block" }} />
                  {avatarRotulo[valor]}
                </Flex>
              ),
            }))}
            style={{ display: "flex", flexWrap: "wrap", rowGap: 8 }}
          />
        </Flex>
      </Flex>
    </Drawer>
  );
}
