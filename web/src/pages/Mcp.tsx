import { CalendarOutlined, CustomerServiceOutlined, ShoppingCartOutlined } from "@ant-design/icons";
import { Vitrine } from "@/pages/Skills";

export function Mcp() {
  return (
    <Vitrine
      chave="mcp"
      titulo="MCP corporativo"
      abertura="MCP é o padrão que liga o chat aos sistemas da empresa, para a resposta consultar o dado onde ele está."
      exemplos={[
        { icon: <CalendarOutlined />, texto: "Consultar o saldo de férias no sistema de RH" },
        { icon: <ShoppingCartOutlined />, texto: "Buscar um pedido no sistema de vendas" },
        { icon: <CustomerServiceOutlined />, texto: "Abrir um chamado no suporte de TI" },
      ]}
      fecho="Hoje o chat não se liga a sistema nenhum. Esta tela mostra para onde o produto pode crescer."
    />
  );
}
