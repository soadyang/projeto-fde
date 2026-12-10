import { createContext, useContext } from "react";
import type { Pessoa } from "@/api";

/**
 * Troca a pessoa da sessão na casca sem remontá-la: a cor escolhida em "Meu perfil" e o nome que o
 * administrador corrige em si mesmo chegam ao menu e ao cabeçalho (critérios 26 e 28).
 */
export const AtualizarPessoa = createContext<(pessoa: Pessoa) => void>(() => undefined);

export function useAtualizarPessoa() {
  return useContext(AtualizarPessoa);
}
