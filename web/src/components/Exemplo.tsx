import { ExperimentOutlined } from "@ant-design/icons";
import { Alert, Typography } from "antd";
import { createContext, useContext, useEffect, useRef } from "react";

/** A frase que o `switch` devolve a toda escrita no exemplo (porta 4); a tela a mostra onde a pessoa agiu. */
export const SO_LEITURA = "Dados de exemplo: só leitura.";
/** O e-mail que a entrada do exemplo traz preenchido: a administradora que o gerador grava (teste em `tests/test_exemplo.py`). */
export const EMAIL_ENTRADA_EXEMPLO = "renata.campos@empresa.ficticia";
const FRASE = "Tudo o que aparece aqui é fictício. O que foi medido está no produto da demonstração.";
const TITULO = "Chat corporativo com switch";

const AmbienteContext = createContext<{ exemplo: boolean }>({ exemplo: false });
export const AmbienteProvider = AmbienteContext.Provider;
export const useAmbiente = () => useContext(AmbienteContext);

/**
 * A faixa fixa do produto com dados de exemplo (critério 23), acima da entrada e de toda tela.
 * A altura dela vai para `--faixa-exemplo`, que a casca, o chat e a "Equipe" descontam do topo e da altura.
 */
export function FaixaExemplo() {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const raiz = document.documentElement;
    document.title = `Dados de exemplo · ${TITULO}`;
    raiz.classList.add("exemplo");
    const medir = () => raiz.style.setProperty("--faixa-exemplo", `${ref.current?.offsetHeight ?? 0}px`);
    medir();
    const observador = new ResizeObserver(medir);
    if (ref.current) observador.observe(ref.current);
    return () => {
      observador.disconnect();
      raiz.classList.remove("exemplo");
      raiz.style.removeProperty("--faixa-exemplo");
      document.title = TITULO;
    };
  }, []);
  return (
    <div ref={ref} className="faixa-exemplo" role="region" aria-label="Dados de exemplo">
      <Alert
        banner
        type="warning"
        showIcon
        icon={<ExperimentOutlined />}
        title={
          <span>
            <Typography.Text strong>Dados de exemplo</Typography.Text>
            <Typography.Text>{` · ${FRASE}`}</Typography.Text>
          </span>
        }
      />
    </div>
  );
}
