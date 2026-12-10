import { Alert, Descriptions, Drawer, Flex, Grid, Radio, Typography, theme } from "antd";
import { useEffect, useState } from "react";
import { api, ApiError, PERFIL_LABEL, type Pessoa } from "@/api";
import { SO_LEITURA, useAmbiente } from "@/components/Exemplo";
import { PessoaAvatar } from "@/components/PessoaAvatar";
import { signatureGradient, sidebarSurface } from "@/theme/accents";
import { avatarFundo, avatarRotulo, CORES_AVATAR, type CorAvatar } from "@/theme/avatar";

/**
 * "Meu perfil" (critérios 25 a 27): o avatar grande, os dados só para leitura e as cinco cores do fundo.
 * A cor troca na hora; se o `switch` recusa ou não responde, volta à anterior e o painel diz por quê.
 */
export function MeuPerfil({ open, pessoa, onClose, onPessoa }: { open: boolean; pessoa: Pessoa; onClose: () => void; onPessoa: (pessoa: Pessoa) => void }) {
  const { token } = theme.useToken();
  const mobile = !Grid.useBreakpoint().sm;
  const [cor, setCor] = useState<CorAvatar>(pessoa.avatar.cor);
  const [salvando, setSalvando] = useState(false);
  // No exemplo a cor não grava (decisão do autor de 10/12/2026): o seletor vem desativado, com a frase, sem pedido.
  const { exemplo } = useAmbiente();
  const [erro, setErro] = useState<string | null>(null);

  useEffect(() => {
    if (open) setErro(null);
  }, [open]);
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
        <Flex vertical gap={10} role="group" aria-labelledby="cor-do-avatar">
          <Typography.Text strong id="cor-do-avatar">
            Cor do avatar
          </Typography.Text>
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
