import { CabecalhoVitrine } from "@/vitrine/ui";

/** "API do switch": vitrine de leitura (AD-090). O conteúdo entra na fatia dela. */
export function ApiSwitch() {
  return <CabecalhoVitrine chave="api-switch" titulo="API do switch" sub="Outros sistemas da empresa usariam o switch: a mesma regra de rota, o mesmo limite e o mesmo registro do chat." />;
}
