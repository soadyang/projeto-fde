import { StopOutlined, SwapOutlined } from "@ant-design/icons";
import { Tag } from "antd";

/** "Desativada" é estado de sistema: `Tag` neutro com ícone e texto, sem vermelho (AD-025), igual ao de "Pessoas". */
export function MarcaDesativada() {
  return (
    <Tag variant="outlined" icon={<StopOutlined />} style={{ margin: 0, borderRadius: 999 }}>
      desativada
    </Tag>
  );
}

/** Quem está num setor de "Uso" só pelo turno gravado nele no mês (R3c, critério 13): neutro, como a desativada. */
export function MarcaMudou() {
  return (
    <Tag variant="outlined" icon={<SwapOutlined />} style={{ margin: 0, borderRadius: 999 }}>
      mudou de setor
    </Tag>
  );
}

/** A situação de quem deixou conversa legível no setor e já não é colaborador dele (R3c, critério 23). */
export function MarcaSituacao({ situacao }: { situacao: string }) {
  return (
    <Tag variant="outlined" icon={<SwapOutlined />} style={{ margin: 0, borderRadius: 999 }}>
      {situacao}
    </Tag>
  );
}
