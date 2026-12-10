import { CalendarOutlined } from "@ant-design/icons";
import { Flex, Select } from "antd";
import type { MesOpcao } from "@/api";

/** O mês de "Uso" e de "Registros" (critério 66). A lista e os nomes vêm do `switch`; a tela só escolhe. */
export function MesSelect({ meses, valor, onChange, disabled }: { meses: MesOpcao[]; valor: string | null; onChange: (mes: string) => void; disabled?: boolean }) {
  if (meses.length === 0 || valor === null) return null;
  return (
    <Flex align="center" gap={8}>
      <label htmlFor="mes-escolhido" style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
        <CalendarOutlined aria-hidden />
        Mês
      </label>
      <Select id="mes-escolhido" value={valor} onChange={onChange} disabled={disabled} options={meses.map((mes) => ({ value: mes.valor, label: mes.label }))} style={{ minWidth: 200 }} />
    </Flex>
  );
}
