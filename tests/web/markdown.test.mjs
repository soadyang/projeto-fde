// O Markdown da resposta do chat (rodada `tabela-chat`, critérios 1 a 3). Rodado pelo `python -m pytest`.
import assert from "node:assert/strict";
import { test } from "node:test";
import { blocos } from "../../web/src/components/markdown.ts";

const ler = (texto) => blocos(texto.split("\n"));

test("uma tabela com cabeçalho, separador e linhas vira um bloco de tabela, sem pipes", () => {
  const saida = ler(["| Critério | Renovar | Cotar |", "| :--- | :---: | ---: |", "| Prazo | **curto** | longo |", "| Multa | sim | não |"].join("\n"));
  assert.deepEqual(saida, [
    {
      tipo: "tabela",
      cabecalho: ["Critério", "Renovar", "Cotar"],
      alinhamento: ["left", "center", "right"],
      linhas: [
        ["Prazo", "**curto**", "longo"],
        ["Multa", "sim", "não"],
      ],
    },
  ]);
});

test("sem a linha separadora, o texto sai como parágrafo, igual a antes", () => {
  assert.deepEqual(ler("| a | b |\n| c | d |"), [{ tipo: "paragrafo", linhas: ["| a | b |", "| c | d |"] }]);
});

test("o separador com número de colunas diferente do cabeçalho não forma tabela", () => {
  assert.equal(ler("| a | b |\n| --- |\n| c | d |")[0].tipo, "paragrafo");
});

test("a linha curta ganha célula vazia e a longa é cortada no número de colunas", () => {
  const [tabela] = ler("| a | b | c |\n|---|---|---|\n| 1 |\n| 1 | 2 | 3 | 4 |");
  assert.deepEqual(tabela.linhas, [
    ["1", "", ""],
    ["1", "2", "3"],
  ]);
});

test("sem alinhamento a coluna fica sem alinhamento, e as bordas de pipe são opcionais", () => {
  const [tabela] = ler("a | b\n--- | ---\n1 | 2");
  assert.deepEqual(tabela.cabecalho, ["a", "b"]);
  assert.deepEqual(tabela.alinhamento, [undefined, undefined]);
  assert.deepEqual(tabela.linhas, [["1", "2"]]);
});

test("o pipe escapado fica dentro da célula", () => {
  const [tabela] = ler("| expressão | valor |\n| --- | --- |\n| a \\| b | 1 |");
  assert.deepEqual(tabela.linhas, [["a | b", "1"]]);
});

test("a tabela acaba na linha em branco ou na linha sem pipe, e o resto segue como antes", () => {
  const saida = ler("Antes:\n| a | b |\n| --- | --- |\n| 1 | 2 |\nDepois da tabela.\n\n- item");
  assert.deepEqual(
    saida.map((b) => b.tipo),
    ["paragrafo", "tabela", "paragrafo", "lista"],
  );
  assert.deepEqual(saida[0], { tipo: "paragrafo", linhas: ["Antes:"] });
  assert.deepEqual(saida[1].linhas, [["1", "2"]]);
  assert.deepEqual(saida[2], { tipo: "paragrafo", linhas: ["Depois da tabela."] });
});

test("título, lista, código e separador continuam com o mesmo resultado", () => {
  assert.deepEqual(ler("## Título\n\n---\n\n```\n| a | b |\n| --- | --- |\n```\n\n1. um\n2. dois\n   - filho"), [
    { tipo: "titulo", texto: "Título" },
    { tipo: "separador" },
    { tipo: "codigo", texto: "| a | b |\n| --- | --- |" },
    {
      tipo: "lista",
      ordem: true,
      inicio: 1,
      itens: [
        { ordem: true, numero: 1, texto: "um", filhos: [] },
        { ordem: true, numero: 2, texto: "dois", filhos: [{ tipo: "lista", ordem: false, inicio: 1, itens: [{ ordem: false, numero: 1, texto: "filho", filhos: [] }] }] },
      ],
    },
  ]);
});
