// As regras da entrada (critérios 7 e 19 do plano `entrada-showcase`). Rodado pelo `python -m pytest`.
import assert from "node:assert/strict";
import { test } from "node:test";
import { emailValido } from "../../web/src/entrada/email.ts";
import { mascararEmail } from "../../web/src/entrada/mascara.ts";

test("a máscara guarda a primeira letra, quatro asteriscos e o domínio inteiro", () => {
  assert.equal(mascararEmail("ana@empresa.ficticia"), "a****@empresa.ficticia");
  assert.equal(mascararEmail("x@b.co"), "x****@b.co");
  // Pontas sem espaço, caixa mantida.
  assert.equal(mascararEmail(" Ana@Empresa.Ficticia "), "A****@Empresa.Ficticia");
  // Nome longo não vaza além da primeira letra.
  assert.equal(mascararEmail("gestor.financeiro@empresa.ficticia"), "g****@empresa.ficticia");
});

test("o sinal de e-mail válido aparece só com nome, arroba e domínio com ponto", () => {
  assert.equal(emailValido("ana@empresa.ficticia"), true);
  assert.equal(emailValido("x@b.co"), true);
  assert.equal(emailValido("  ana@empresa.ficticia  "), true);
  assert.equal(emailValido(""), false);
  assert.equal(emailValido("ana"), false);
  assert.equal(emailValido("ana@"), false);
  assert.equal(emailValido("ana@empresa"), false);
  assert.equal(emailValido("@empresa.ficticia"), false);
  assert.equal(emailValido("ana silva@empresa.ficticia"), false);
  assert.equal(emailValido("ana@empresa.ficticia@outra.co"), false);
});
