import { StopOutlined } from "@ant-design/icons";
import { Tag } from "antd";

/** "Desativada" é estado de sistema: `Tag` neutro com ícone e texto, sem vermelho (AD-025), igual ao de "Pessoas". */
export function MarcaDesativada() {
  return (
    <Tag variant="outlined" icon={<StopOutlined />} style={{ margin: 0, borderRadius: 999 }}>
      desativada
    </Tag>
  );
}
