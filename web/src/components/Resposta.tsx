import { Divider, Flex, Table, Typography } from "antd";
import type { ReactNode } from "react";
import { blocos, type Bloco } from "./markdown";

// A resposta dos modelos vem em Markdown. Só um subconjunto vira formatação, montado em elementos React:
// nenhum HTML da resposta é interpretado, e link fica como texto. A leitura dos blocos está em `markdown.ts`.

// Negrito, itálico e código dentro do parágrafo; o negrito pode atravessar a quebra de linha. O resto sai como texto, do jeito que veio.
// Grupos: 1 código, 2 negrito e itálico (***), 3 negrito (**), 4 negrito (__, só fora de palavra), 5 itálico (*), 6 itálico (_, só fora de palavra).
const INLINE =
  /`([^`\n]+)`|\*\*\*(?=\S)([\s\S]+?)(?<=\S)\*\*\*|\*\*(?=\S)([\s\S]+?)(?<=\S)\*\*|(?<![\w_])__(?=\S)((?:(?!__)[\s\S])+?)(?<=\S)__(?![\w_])|(?<![\w*])\*(?=\S)([^*\n]+?)(?<=\S)\*(?![\w*])|(?<![\w_])_(?=\S)([^_\n]+?)(?<=\S)_(?![\w_])/g;

// Texto puro: a quebra de linha simples dentro do parágrafo continua quebra de linha.
function puro(texto: string, chave: string): ReactNode[] {
  return texto.split("\n").flatMap((parte, i) => (i === 0 ? [parte] : [<br key={`${chave}-br${i}`} />, parte]));
}

function inline(texto: string, chave: string): ReactNode[] {
  const saida: ReactNode[] = [];
  let fim = 0;
  let n = 0;
  for (const m of texto.matchAll(INLINE)) {
    const inicio = m.index ?? 0;
    if (inicio > fim) saida.push(...puro(texto.slice(fim, inicio), `${chave}-t${n}`));
    const k = `${chave}-${n++}`;
    if (m[1] !== undefined) {
      saida.push(
        <Typography.Text code key={k}>
          {m[1]}
        </Typography.Text>,
      );
    } else if (m[2] !== undefined) {
      saida.push(
        <Typography.Text strong italic key={k}>
          {inline(m[2], k)}
        </Typography.Text>,
      );
    } else if (m[3] !== undefined || m[4] !== undefined) {
      saida.push(
        <Typography.Text strong key={k}>
          {inline(m[3] ?? m[4], k)}
        </Typography.Text>,
      );
    } else {
      saida.push(
        <Typography.Text italic key={k}>
          {inline(m[5] ?? m[6], k)}
        </Typography.Text>,
      );
    }
    fim = inicio + m[0].length;
  }
  if (fim < texto.length) saida.push(...puro(texto.slice(fim), `${chave}-t${n}`));
  return saida;
}

const CELULA = { overflowWrap: "normal", wordBreak: "normal" } as const;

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
      case "tabela":
        // Sem paginação. A célula quebra entre palavras, nunca no meio delas: o Typography põe `overflow-wrap` e
        // `word-break` que partem a palavra, e a célula os desfaz. Se as palavras não cabem, a rolagem fica na tabela.
        return (
          <Table
            key={k}
            style={m0}
            size="small"
            bordered
            pagination={false}
            locale={{ emptyText: "" }}
            scroll={{ x: true }}
            rowKey="chave"
            columns={bloco.cabecalho.map((titulo, c) => ({
              key: String(c),
              dataIndex: String(c),
              title: inline(titulo, `${k}-h${c}`),
              align: bloco.alinhamento[c],
              onCell: () => ({ style: CELULA }),
              onHeaderCell: () => ({ style: CELULA }),
              render: (celula: string, _linha: unknown, l: number) => inline(celula, `${k}-${l}-${c}`),
            }))}
            dataSource={bloco.linhas.map((linha, l) => ({ chave: l, ...Object.fromEntries(linha.map((celula, c) => [String(c), celula])) }))}
          />
        );
      default:
        return (
          <Typography.Paragraph key={k} style={m0}>
            {inline(bloco.linhas.join("\n"), k)}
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
