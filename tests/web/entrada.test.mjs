// As regras da entrada (critério 7 do plano `entrada-showcase`). Rodado pelo `python -m pytest`.
import assert from "node:assert/strict";
import { test } from "node:test";
import { emailValido } from "../../web/src/entrada/email.ts";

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
