// A resposta dos modelos vem em Markdown. Aqui só se lê a estrutura dos blocos, sem import, para o `node --test`
// alcançar a regra (`tests/web/markdown.test.mjs`); `Resposta.tsx` desenha.

export type Alinhamento = "left" | "center" | "right" | undefined;
export type Item = { ordem: boolean; numero: number; texto: string; filhos: Bloco[] };
export type Bloco =
  | { tipo: "paragrafo"; linhas: string[] }
  | { tipo: "titulo"; texto: string }
  | { tipo: "codigo"; texto: string }
  | { tipo: "separador" }
  | { tipo: "lista"; ordem: boolean; inicio: number; itens: Item[] }
  | { tipo: "tabela"; cabecalho: string[]; alinhamento: Alinhamento[]; linhas: string[][] };

const TITULO = /^ {0,3}#{1,6}\s+(.*?)\s*#*\s*$/;
const ITEM = /^(\s*)(?:([-*+])|(\d{1,9})[.)])\s+(.*)$/;
const CERCA = /^\s*```/;
const SEPARADOR = /^ {0,3}([-*_])(\s*\1){2,}\s*$/;

const CELULA_SEPARADORA = /^\s*:?-+:?\s*$/;

// Tabela no formato do GitHub: as células são separadas por pipe que não está escapado; as bordas são opcionais.
function celulas(linha: string): string[] {
  let corpo = linha.trim();
  if (corpo.startsWith("|")) corpo = corpo.slice(1);
  if (corpo.endsWith("|") && !corpo.endsWith("\\|")) corpo = corpo.slice(0, -1);
  return corpo.split(/(?<!\\)\|/).map((c) => c.trim().replace(/\\\|/g, "|"));
}

function alinhamento(celula: string): Alinhamento {
  const c = celula.trim();
  if (c.startsWith(":") && c.endsWith(":")) return "center";
  if (c.endsWith(":")) return "right";
  if (c.startsWith(":")) return "left";
  return undefined;
}

// A linha abre uma tabela quando tem pipe, não é título nem item de lista, e a seguinte é a separadora, também com
// pipe (sem ele, "---" é o separador de sempre), com o mesmo número de colunas.
function abreTabela(linhas: string[], i: number): boolean {
  const cabecalho = linhas[i];
  const separador = linhas[i + 1];
  if (!cabecalho?.includes("|") || !separador?.includes("|") || !separador.includes("-")) return false;
  if (TITULO.test(cabecalho) || ITEM.test(cabecalho)) return false;
  const partes = celulas(separador);
  return partes.every((p) => CELULA_SEPARADORA.test(p)) && partes.length === celulas(cabecalho).length;
}

const recuo = (linha: string) => linha.length - linha.trimStart().length;
const ordenado = (linha: string) => linha.match(ITEM)?.[3] !== undefined;

export function blocos(linhas: string[]): Bloco[] {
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
    if (abreTabela(linhas, i)) {
      const cabecalho = celulas(linha);
      const n = cabecalho.length;
      const tabela: string[][] = [];
      const colunas = celulas(linhas[i + 1]).map(alinhamento);
      i += 2;
      // A tabela acaba na linha em branco, na linha sem pipe e no começo de outro bloco.
      const fimDaTabela = (l: string) => !l.trim() || !l.includes("|") || CERCA.test(l) || TITULO.test(l) || ITEM.test(l);
      while (i < linhas.length && !fimDaTabela(linhas[i])) {
        const linhaTabela = celulas(linhas[i]).slice(0, n);
        while (linhaTabela.length < n) linhaTabela.push("");
        tabela.push(linhaTabela);
        i += 1;
      }
      saida.push({ tipo: "tabela", cabecalho, alinhamento: colunas, linhas: tabela });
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
    while (i < linhas.length && linhas[i].trim() && !CERCA.test(linhas[i]) && !TITULO.test(linhas[i]) && !ITEM.test(linhas[i]) && !SEPARADOR.test(linhas[i]) && !abreTabela(linhas, i)) {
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
