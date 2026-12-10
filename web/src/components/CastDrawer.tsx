import { CheckOutlined } from "@ant-design/icons";
import { Alert, Button, Drawer, Flex, Skeleton, Tag, Typography, theme } from "antd";
import { useEffect, useState } from "react";
import { api, ApiError, PERFIL_LABEL, type Pessoa, type Sessao } from "@/api";
import { PessoaAvatar } from "@/components/PessoaAvatar";

type Props = { open: boolean; current: string; onClose: () => void; onSwap: (sessao: Sessao) => void };

// "Trocar de pessoa" da demonstração (critério 10): lista do elenco, sem pedir senha.
export function CastDrawer({ open, current, onClose, onSwap }: Props) {
  const [people, setPeople] = useState<Pessoa[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState<string | null>(null);
  const { token } = theme.useToken();

  const load = () => {
    setError(null);
    setPeople(null);
    api
      .elenco()
      .then((data) => setPeople(data.elenco))
      .catch((failure: unknown) => setError(failure instanceof ApiError ? failure.message : "Não foi possível carregar."));
  };

  useEffect(() => {
    if (open) load();
  }, [open]);

  const pick = async (email: string) => {
    setBusy(email);
    setError(null);
    try {
      const sessao = await api.trocar(email);
      onClose();
      onSwap(sessao);
    } catch (failure) {
      setError(failure instanceof ApiError ? failure.message : "Não foi possível trocar agora.");
    } finally {
      setBusy(null);
    }
  };

  return (
    <Drawer open={open} onClose={onClose} title="Trocar de pessoa" size={420} destroyOnHidden>
      <Typography.Paragraph type="secondary">Atalho da demonstração: entra como outra pessoa do elenco sem digitar a senha.</Typography.Paragraph>
      {error && (
        <Alert
          type="error"
          showIcon
          title={error}
          action={
            <Button size="small" onClick={load}>
              Tentar de novo
            </Button>
          }
          style={{ marginBottom: 12 }}
        />
      )}
      {people === null && !error && <Skeleton active avatar paragraph={{ rows: 6 }} />}
      {people && (
        <Flex vertical gap={8} role="list">
          {people.map((person) => {
            const here = person.email === current;
            return (
              <div role="listitem" key={person.email}>
              <Button
                block
                aria-current={here ? "true" : undefined}
                disabled={here || busy !== null}
                loading={busy === person.email}
                onClick={() => pick(person.email)}
                style={{ height: "auto", padding: "10px 14px", justifyContent: "flex-start", textAlign: "left", borderRadius: token.borderRadiusLG }}
              >
                <Flex align="center" gap={12} style={{ width: "100%" }}>
                  <PessoaAvatar avatar={person.avatar} size={36} />
                  <Flex vertical style={{ flex: 1, minWidth: 0, lineHeight: 1.3 }}>
                    <Typography.Text strong ellipsis>
                      {person.nome}
                    </Typography.Text>
                    {person.cargo && (
                      <Typography.Text style={{ fontSize: 12 }} ellipsis>
                        {person.cargo}
                      </Typography.Text>
                    )}
                    <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                      {PERFIL_LABEL[person.perfil]} · {person.setor ?? "sem setor"}
                    </Typography.Text>
                  </Flex>
                  {here ? (
                    <Tag variant="filled" icon={<CheckOutlined />} style={{ margin: 0, borderRadius: 999 }}>
                      agora
                    </Tag>
                  ) : null}
                </Flex>
              </Button>
              </div>
            );
          })}
        </Flex>
      )}
    </Drawer>
  );
}
