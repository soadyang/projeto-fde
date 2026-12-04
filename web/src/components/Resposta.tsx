import { Divider, Flex, Typography } from "antd";
import type { ReactNode } from "react";

// A resposta dos modelos vem em Markdown. Só um subconjunto vira formatação, montado em elementos React:
// nenhum HTML da resposta é interpretado, e link fica como texto.

type Item = { ordem: boolean; numero: number; texto: string; filhos: Bloco[] };
type Bloco =
  | { tipo: "paragrafo"; linhas: string[] }
  | { tipo: "titulo"; texto: string }
  | { tipo: "codigo"; texto: string }
  | { tipo: "separador" }
  | { tipo: "lista"; ordem: boolean; inicio: number; itens: Item[] };

const TITULO = /^ {0,3}#{1,6}\s+(.*?)\s*#*\s*$/;
const ITEM = /^(\s*)(?:([-*+])|(\d{1,9})[.)])\s+(.*)$/;
const CERCA = /^\s*```/;
const SEPARADOR = /^ {0,3}([-*_])(\s*\1){2,}\s*$/;

const recuo = (linha: string) => linha.length - linha.trimStart().length;
const ordenado = (linha: string) => linha.match(ITEM)?.[3] !== undefined;

function blocos(linhas: string[]): Bloco[] {
  const saida: Bloco[] = [];
  let i = 0;
  while (i < linhas.length) {
    const linha = linhas[i];
    if (!linha.trim()) {
      i += 1;
      continue;
    }
    if (CERCA.test(linha)) {
      const corpo: string[] = [];
      i += 1;
      while (i < linhas.length && !CERCA.test(linhas[i])) corpo.push(linhas[i++]);
      i += 1;
      saida.push({ tipo: "codigo", texto: corpo.join("\n") });
      continue;
    }
    if (SEPARADOR.test(linha)) {
      saida.push({ tipo: "separador" });
      i += 1;
      continue;
    }
    const titulo = linha.match(TITULO);
    if (titulo) {
      saida.push({ tipo: "titulo", texto: titulo[1] });
      i += 1;
      continue;
    }
    if (ITEM.test(linha)) {
      // A lista vai até a primeira linha que não é item do mesmo tipo (numerado ou com marcador) nem continuação recuada dele.
      const base = recuo(linha);
      const numerada = ordenado(linha);
      const mesmoTipo = (l: string) => ITEM.test(l) && ordenado(l) === numerada;
      const trecho: string[] = [];
      while (i < linhas.length) {
        const atual = linhas[i];
        if (!atual.trim()) {
          const seguinte = linhas.slice(i + 1).find((l) => l.trim());
          if (seguinte && (recuo(seguinte) > base || (mesmoTipo(seguinte) && recuo(seguinte) === base))) {
            trecho.push(atual);
            i += 1;
            continue;
          }
          break;
        }
        if (recuo(atual) < base || (recuo(atual) === base && !mesmoTipo(atual))) break;
        trecho.push(atual);
        i += 1;
      }
      saida.push(lista(trecho, base));
      continue;
    }
    const corpo: string[] = [];
    while (i < linhas.length && linhas[i].trim() && !CERCA.test(linhas[i]) && !TITULO.test(linhas[i]) && !ITEM.test(linhas[i]) && !SEPARADOR.test(linhas[i])) {
      corpo.push(linhas[i].trim());
      i += 1;
    }
    saida.push({ tipo: "paragrafo", linhas: corpo });
  }
  return saida;
}

function lista(linhas: string[], base: number): Bloco {
  const itens: Item[] = [];
  let resto: string[] = [];
  const fecha = () => {
    const atual = itens[itens.length - 1];
    if (atual && resto.length) atual.filhos = blocos(resto.map((l) => l.slice(Math.min(recuo(l), base + 2))));
    resto = [];
  };
  for (const linha of linhas) {
    const m = linha.match(ITEM);
    if (m && recuo(linha) === base) {
      fecha();
      itens.push({ ordem: m[3] !== undefined, numero: m[3] ? Number(m[3]) : 1, texto: m[4], filhos: [] });
    } else {
      resto.push(linha);
    }
  }
  fecha();
  const ordem = itens[0]?.ordem ?? false;
  return { tipo: "lista", ordem, inicio: itens[0]?.numero ?? 1, itens };
}

// Negrito, itálico e código dentro da linha. O resto sai como texto, do jeito que veio.
const INLINE = /`([^`\n]+)`|\*\*(?=\S)(.+?)(?<=\S)\*\*|__(?=\S)(.+?)(?<=\S)__|(?<![\w*])\*(?=\S)([^*\n]+?)(?<=\S)\*(?![\w*])|(?<![\w_])_(?=\S)([^_\n]+?)(?<=\S)_(?![\w_])/g;

function inline(texto: string, chave: string): ReactNode[] {
  const saida: ReactNode[] = [];
  let fim = 0;
  let n = 0;
  for (const m of texto.matchAll(INLINE)) {
    const inicio = m.index ?? 0;
    if (inicio > fim) saida.push(texto.slice(fim, inicio));
    const k = `${chave}-${n++}`;
    if (m[1] !== undefined) {
      saida.push(
        <Typography.Text code key={k}>
          {m[1]}
        </Typography.Text>,
      );
    } else if (m[2] !== undefined || m[3] !== undefined) {
      saida.push(
        <Typography.Text strong key={k}>
          {inline(m[2] ?? m[3], k)}
        </Typography.Text>,
      );
    } else {
      saida.push(
        <Typography.Text italic key={k}>
          {inline(m[4] ?? m[5], k)}
        </Typography.Text>,
      );
    }
    fim = inicio + m[0].length;
  }
  if (fim < texto.length) saida.push(texto.slice(fim));
  return saida;
}

// No primeiro nível o espaço vem do gap do Flex; dentro de um item, das margens do Typography.
function desenha(lista: Bloco[], chave: string, topo = false): ReactNode[] {
  const m0 = topo ? { margin: 0 } : undefined;
  return lista.map((bloco, i) => {
    const k = `${chave}.${i}`;
    switch (bloco.tipo) {
      case "titulo":
        return (
          <Typography.Title level={5} key={k} style={m0}>
            {inline(bloco.texto, k)}
          </Typography.Title>
        );
      case "codigo":
        return (
          <pre key={k} style={m0}>
            {bloco.texto}
          </pre>
        );
      case "separador":
        return <Divider key={k} style={{ margin: topo ? 0 : "12px 0" }} />;
      case "lista": {
        const itens = bloco.itens.map((item, j) => (
          <li key={`${k}-${j}`}>
            {inline(item.texto, `${k}-${j}`)}
            {desenha(item.filhos, `${k}-${j}`)}
          </li>
        ));
        return bloco.ordem ? (
          <ol key={k} start={bloco.inicio} style={m0}>
            {itens}
          </ol>
        ) : (
          <ul key={k} style={m0}>
            {itens}
          </ul>
        );
      }
      default:
        return (
          <Typography.Paragraph key={k} style={m0}>
            {bloco.linhas.map((linha, j) => (
              <span key={`${k}-${j}`}>
                {j > 0 && <br />}
                {inline(linha, `${k}-${j}`)}
              </span>
            ))}
          </Typography.Paragraph>
        );
    }
  });
}

export function Resposta({ texto }: { texto: string }) {
  return (
    <Typography style={{ overflowWrap: "anywhere" }}>
      <Flex vertical gap={10}>
        {desenha(blocos(texto.replace(/\r\n?/g, "\n").split("\n")), "r", true)}
      </Flex>
    </Typography>
  );
}
