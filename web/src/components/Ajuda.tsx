import { InfoCircleOutlined } from "@ant-design/icons";
import { Button, Tooltip } from "antd";
import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { api, type AjudaTelas } from "@/api";
import type { RouteKey } from "@/routes";

const AjudaContext = createContext<AjudaTelas | null>(null);

/** Carrega a ajuda das telas uma vez por sessão. Se a chamada falha, fica `null` e nenhum (i) aparece (critério 56). */
export function AjudaProvider({ children }: { children: ReactNode }) {
  const [ajuda, setAjuda] = useState<AjudaTelas | null>(null);
  useEffect(() => {
    let vivo = true;
    api
      .comoFunciona()
      .then((data) => vivo && setAjuda(data.ajuda ?? null))
      .catch(() => undefined);
    return () => {
      vivo = false;
    };
  }, []);
  return <AjudaContext.Provider value={ajuda}>{children}</AjudaContext.Provider>;
}

/** O (i) ao lado do título: abre com o mouse, o foco ou o toque, e fecha com Esc (critérios 56 e 57). O texto vem do `switch`. */
export function Ajuda({ chave }: { chave: RouteKey }) {
  const entrada = useContext(AjudaContext)?.[chave];
  const [open, setOpen] = useState(false);
  if (!entrada?.texto) return null;
  return (
    <Tooltip title={entrada.texto} trigger={["hover", "focus"]} open={open} onOpenChange={setOpen} placement="bottom">
      <Button
        type="text"
        size="small"
        shape="circle"
        icon={<InfoCircleOutlined />}
        aria-label={`Para que serve a tela ${entrada.titulo}`}
        aria-expanded={open}
        // O toque abre e não alterna: com mouse e foco já abrindo a dica, um clique que alterna a fecharia na hora.
        onClick={() => setOpen(true)}
        onKeyDown={(event) => {
          if (event.key === "Escape") setOpen(false);
        }}
      />
    </Tooltip>
  );
}
