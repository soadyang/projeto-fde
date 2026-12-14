import { createContext, useContext, useState, type ReactNode } from "react";
import type { Item } from "./catalogo";
import { CATALOGO } from "./dados";

// A lista do catálogo desta visita (critério 22): vive só na memória, acima das páginas, e some ao recarregar.
// Nada é gravado, nem no navegador (AD-088).

type Estado = { itens: Item[]; setItens: (itens: Item[]) => void };

const VitrineContext = createContext<Estado>({ itens: CATALOGO, setItens: () => undefined });

export function VitrineProvider({ children }: { children: ReactNode }) {
  const [itens, setItens] = useState<Item[]>(CATALOGO);
  return <VitrineContext.Provider value={{ itens, setItens }}>{children}</VitrineContext.Provider>;
}

export const useCatalogo = () => useContext(VitrineContext);
