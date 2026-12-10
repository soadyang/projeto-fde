import { useCallback, useEffect, useState } from "react";
import { Flex, Skeleton } from "antd";
import { api, ApiError, whenExpired, type Pessoa, type Sessao } from "@/api";
import { AtualizarPessoa } from "@/components/SessaoPessoa";
import { Shell } from "@/components/Shell";
import { Entrada } from "@/pages/Entrada";
import { go, homeFor } from "@/routes";

export const EXPIRED = "Sua sessão terminou. Entre de novo.";

type State = { kind: "checking" } | { kind: "out"; notice: string | null } | { kind: "in"; sessao: Sessao };

export default function App() {
  const [state, setState] = useState<State>({ kind: "checking" });

  useEffect(() => {
    whenExpired(() => setState({ kind: "out", notice: EXPIRED }));
    api
      .sessao()
      .then((sessao) => setState({ kind: "in", sessao }))
      .catch((error: unknown) =>
        setState({ kind: "out", notice: error instanceof ApiError && error.status === 0 ? error.message : null }),
      );
  }, []);

  const opened = useCallback((sessao: Sessao) => {
    setState({ kind: "in", sessao });
    go(homeFor(sessao.pessoa));
  }, []);

  const left = useCallback(() => setState({ kind: "out", notice: null }), []);
  // A mesma pessoa com dado novo (cor, nome): a casca não remonta, porque a chave é o e-mail.
  const atualizarPessoa = useCallback((pessoa: Pessoa) => setState((s) => (s.kind === "in" ? { kind: "in", sessao: { ...s.sessao, pessoa } } : s)), []);

  if (state.kind === "checking") {
    return (
      <Flex justify="center" style={{ padding: 48 }}>
        <Skeleton active paragraph={{ rows: 4 }} style={{ maxWidth: 420 }} />
      </Flex>
    );
  }
  if (state.kind === "out") return <Entrada notice={state.notice} onOpened={opened} />;
  // key: trocar de pessoa remonta a casca e as telas com a sessão nova.
  return (
    <AtualizarPessoa.Provider value={atualizarPessoa}>
      <Shell key={state.sessao.pessoa.email} sessao={state.sessao} onSwap={opened} onLeft={left} />
    </AtualizarPessoa.Provider>
  );
}
