// A regra do catálogo "Skills e MCP" (door 1, AD-091), com os exemplos dos critérios 7 a 11 e 19 a 22 do
// plano `vitrine-camadas`. Rodado pelo `python -m pytest` em `tests/test_vitrine_catalogo.py`.
import assert from "node:assert/strict";
import { test } from "node:test";
import {
  CONSULTA_INICIAL,
  SEM_NOME,
  alternarAtivo,
  contagem,
  ferramentasDeExemplo,
  liberarFerramenta,
  porId,
  prefixoDe,
  salvar,
  ver,
} from "../../web/src/vitrine/catalogo.ts";
import { CATALOGO } from "../../web/src/vitrine/dados.ts";

const nomes = (itens) => itens.map((item) => item.nome);
const consulta = (mudanca) => ({ ...CONSULTA_INICIAL, ...mudanca });
const secao = (vista, titulo) => vista.secoes.find((s) => s.titulo === titulo);
const lista = (mudanca, itens = CATALOGO) => ver(itens, consulta(mudanca), "admin", null);
const servidor = (nome) => ({ tipo: "servidor", nome, endereco: "https://x.intranet.example/mcp", tempoLimite: 30, autenticacao: "Token", nomeDoSegredo: "Token do suporte de TI", ferramentas: [] });
const skill = (nome) => ({ tipo: "skill", nome, quando: "Quando pedirem.", parametros: "a\n\n b ", entrega: "Arquivo" });

test("o catálogo fixo tem cinco skills e cinco servidores, na ordem do plano", () => {
  assert.deepEqual(
    CATALOGO.map((item) => item.id),
    ["s1", "s2", "s3", "s4", "s5", "m1", "m2", "m3", "m4", "m5"],
  );
});

// Critério 7
test("sem busca nem filtro, gestor do Jurídico vê as três seções, com os três itens do setor", () => {
  const vista = ver(CATALOGO, CONSULTA_INICIAL, "gestor", "Jurídico");
  assert.equal(vista.modo, "secoes");
  assert.deepEqual(vista.secoes.map((s) => s.titulo), ["Do seu setor", "Da empresa", "Mais usados"]);
  assert.deepEqual(nomes(secao(vista, "Do seu setor").itens), ["Resumir contrato no padrão do setor", "Calcular prazo de contrato", "Repositório de contratos"]);
});

test("colaborador do RH vê só o Sistema de RH em Do seu setor", () => {
  const vista = ver(CATALOGO, CONSULTA_INICIAL, "colaborador", "RH");
  assert.deepEqual(nomes(secao(vista, "Do seu setor").itens), ["Sistema de RH"]);
});

test("o administrador não vê Do seu setor, mesmo com um setor", () => {
  const vista = ver(CATALOGO, CONSULTA_INICIAL, "admin", "Jurídico");
  assert.deepEqual(vista.secoes.map((s) => s.titulo), ["Da empresa", "Mais usados"]);
});

test("Da empresa traz os outros itens, até seis, na ordem do catálogo", () => {
  const admin = ver(CATALOGO, CONSULTA_INICIAL, "admin", null);
  assert.deepEqual(secao(admin, "Da empresa").itens.map((i) => i.id), ["s1", "s2", "s3", "s4", "s5", "m1"]);
  const juridico = ver(CATALOGO, CONSULTA_INICIAL, "gestor", "Jurídico");
  assert.deepEqual(secao(juridico, "Da empresa").itens.map((i) => i.id), ["s2", "s3", "s4", "m1", "m2", "m3"]);
});

test("Mais usados traz os quatro com mais pessoas, empate pela ordem do catálogo", () => {
  const vista = ver(CATALOGO, CONSULTA_INICIAL, "colaborador", "RH");
  // s4 e m3 têm 40 pessoas: s4 vem antes no catálogo.
  assert.deepEqual(secao(vista, "Mais usados").itens.map((i) => i.id), ["s4", "m3", "m1", "s3"]);
});

test("Mais usados segue o número de pessoas, não a ordem do catálogo", () => {
  const invertido = [...CATALOGO].reverse();
  const vista = ver(invertido, CONSULTA_INICIAL, "admin", null);
  assert.deepEqual(secao(vista, "Mais usados").itens.map((i) => i.id), ["m3", "s4", "m1", "s3"]);
});

test("pessoa de um setor sem item não vê a seção Do seu setor vazia", () => {
  const vista = ver(CATALOGO, CONSULTA_INICIAL, "colaborador", "Outro");
  assert.deepEqual(vista.secoes.map((s) => s.titulo), ["Da empresa", "Mais usados"]);
});

// Critério 8
test("a busca ignora acento: ferias acha o Sistema de RH, que diz férias na descrição", () => {
  const vista = lista({ busca: "ferias" });
  assert.equal(vista.modo, "lista");
  assert.deepEqual(nomes(vista.itens), ["Sistema de RH"]);
  assert.equal(vista.contagem, "1 encontrado");
});

test("a busca ignora maiúscula: CONTRATO acha os três itens de contrato", () => {
  const vista = lista({ busca: "CONTRATO" });
  assert.deepEqual(vista.itens.map((i) => i.id), ["s1", "s5", "m4"]);
  assert.equal(vista.contagem, "3 encontrados");
});

test("a busca acha texto no meio da descrição, não só no começo do nome", () => {
  assert.deepEqual(lista({ busca: "outra parte" }).itens.map((i) => i.id), ["m4"]);
});

test("busca só com espaços conta como vazia e mantém as seções", () => {
  assert.equal(lista({ busca: "   " }).modo, "secoes");
});

// Critério 9
test("Skills e Inativos ao mesmo tempo trazem só Calcular prazo de contrato", () => {
  const vista = lista({ tipo: "skill", situacao: "inativos" });
  assert.deepEqual(nomes(vista.itens), ["Calcular prazo de contrato"]);
  assert.equal(vista.contagem, "1 encontrado");
});

test("o filtro de tipo separa servidores de skills", () => {
  assert.deepEqual(lista({ tipo: "servidor" }).itens.map((i) => i.id), ["m1", "m2", "m3", "m4", "m5"]);
  assert.deepEqual(lista({ tipo: "skill" }).itens.map((i) => i.id), ["s1", "s2", "s3", "s4", "s5"]);
});

test("o filtro de situação separa ativos de inativos", () => {
  assert.deepEqual(lista({ situacao: "inativos" }).itens.map((i) => i.id), ["s5", "m5"]);
  assert.equal(lista({ situacao: "ativos" }).contagem, "8 encontrados");
});

test("busca, tipo e situação valem juntos", () => {
  assert.deepEqual(lista({ busca: "contrato", tipo: "servidor", situacao: "ativos" }).itens.map((i) => i.id), ["m4"]);
});

// Critério 10
test("Mostrar tudo traz os dez itens numa lista só, e sem ele voltam as seções", () => {
  const vista = lista({ tudo: true });
  assert.equal(vista.modo, "lista");
  assert.equal(vista.itens.length, 10);
  assert.equal(vista.contagem, "10 encontrados");
  assert.equal(lista({ tudo: false }).modo, "secoes");
});

// Critério 11
test("nada encontrado é uma lista vazia com 0 encontrados", () => {
  const vista = lista({ busca: "planilha de ponto", tipo: "servidor" });
  assert.deepEqual(vista.itens, []);
  assert.equal(vista.contagem, "0 encontrados");
});

test("limpar a busca volta à consulta inicial, que mostra as seções", () => {
  assert.deepEqual(CONSULTA_INICIAL, { busca: "", tipo: "todos", situacao: "todas", tudo: false });
  assert.equal(ver(CATALOGO, CONSULTA_INICIAL, "admin", null).modo, "secoes");
});

test("contagem no singular e no plural", () => {
  assert.equal(contagem(1), "1 encontrado");
  assert.equal(contagem(0), "0 encontrados");
  assert.equal(contagem(1200), "1.200 encontrados");
});

// Critérios 12 e 13
test("porId acha o item da lista da visita e não acha id que não existe", () => {
  assert.equal(porId(CATALOGO, "m4").nome, "Repositório de contratos");
  assert.equal(porId(CATALOGO, "zz"), undefined);
  assert.equal(porId(CATALOGO, null), undefined);
});

// Critério 19
test("salvar sem nome ou só com espaços não põe item e pede o nome", () => {
  for (const nome of ["", "   "]) {
    const resultado = salvar(CATALOGO, servidor(nome));
    assert.deepEqual(resultado, { ok: false, erro: SEM_NOME });
  }
  assert.equal(SEM_NOME, "Informe o nome.");
  assert.equal(CATALOGO.length, 10);
});

// Critério 20
test("salvar com nome põe o item no começo, ativo, em Todos os setores, sem mexer na lista de antes", () => {
  const resultado = salvar(CATALOGO, servidor("  Sistema de viagens "));
  assert.equal(resultado.ok, true);
  const [novo] = resultado.itens;
  assert.equal(novo.nome, "Sistema de viagens");
  assert.equal(novo.ativo, true);
  assert.equal(novo.setor, "Todos os setores");
  assert.equal(novo.tipo, "servidor");
  assert.equal(novo.prefixo, "viagens_");
  assert.equal(resultado.itens.length, 11);
  assert.equal(CATALOGO.length, 10);
});

test("o item salvo entra na busca, nos filtros e na contagem de Mostrar tudo", () => {
  const { itens } = salvar(CATALOGO, servidor("Sistema de viagens"));
  assert.equal(lista({ tudo: true }, itens).contagem, "11 encontrados");
  assert.deepEqual(lista({ busca: "viagens" }, itens).itens.map((i) => i.nome), ["Sistema de viagens"]);
  assert.equal(lista({ tipo: "servidor", situacao: "ativos" }, itens).itens[0].nome, "Sistema de viagens");
});

test("a skill salva guarda um parâmetro por linha e a entrega em arquivo", () => {
  const { itens } = salvar(CATALOGO, skill("Resumir ata"));
  assert.equal(itens[0].tipo, "skill");
  assert.deepEqual(itens[0].parametros, ["a", "b"]);
  assert.equal(itens[0].entrega, "Um arquivo");
});

test("dois itens salvos na mesma visita têm ids diferentes", () => {
  const primeiro = salvar(CATALOGO, skill("A")).itens;
  const segundo = salvar(primeiro, skill("B")).itens;
  assert.notEqual(segundo[0].id, segundo[1].id);
  assert.equal(new Set(segundo.map((i) => i.id)).size, 12);
});

// Critério 18
test("testar mostra sempre as mesmas três ferramentas, com o prefixo do nome", () => {
  const ferramentas = ferramentasDeExemplo("Sistema de Viagens");
  assert.deepEqual(ferramentas.map((f) => f.nome), ["viagens_buscar", "viagens_listar", "viagens_criar"]);
  assert.deepEqual(ferramentasDeExemplo("Sistema de Viagens"), ferramentas);
  assert.equal(prefixoDe("Sistema de RH"), "rh_");
  assert.equal(prefixoDe("Repositório de Contratos"), "contratos_");
});

// Critério 21
test("desativar o Sistema de RH o tira de Ativos e o põe em Inativos; ativar devolve", () => {
  const desativado = alternarAtivo(CATALOGO, "m1");
  assert.ok(lista({ situacao: "inativos" }, desativado).itens.some((i) => i.id === "m1"));
  assert.ok(!lista({ situacao: "ativos" }, desativado).itens.some((i) => i.id === "m1"));
  assert.equal(porId(CATALOGO, "m1").ativo, true);
  assert.equal(porId(alternarAtivo(desativado, "m1"), "m1").ativo, true);
  // Só o item pedido muda.
  assert.deepEqual(desativado.filter((i) => i.id !== "m1"), CATALOGO.filter((i) => i.id !== "m1"));
});

test("liberar uma ferramenta muda só ela, numa lista nova", () => {
  const mudado = liberarFerramenta(CATALOGO, "m1", "rh_pedir_ferias", true);
  const ferramentas = porId(mudado, "m1").ferramentas;
  assert.deepEqual(ferramentas.map((f) => f.liberada), [true, true, true]);
  assert.equal(porId(CATALOGO, "m1").ferramentas[2].liberada, false);
  assert.deepEqual(porId(liberarFerramenta(mudado, "m1", "rh_saldo_ferias", false), "m1").ferramentas.map((f) => f.liberada), [false, true, true]);
});

// Critério 22: a lista da visita é a que as funções devolvem; o catálogo fixo nunca muda.
test("nenhuma função muda o catálogo fixo", () => {
  const antes = JSON.stringify(CATALOGO);
  salvar(CATALOGO, servidor("X"));
  alternarAtivo(CATALOGO, "s1");
  liberarFerramenta(CATALOGO, "m1", "rh_beneficios", false);
  ver(CATALOGO, consulta({ busca: "rh" }), "admin", null);
  assert.equal(JSON.stringify(CATALOGO), antes);
});
