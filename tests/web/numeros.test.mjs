// Os números das vitrines (critérios 24, 30, 42 e 49 do plano `vitrine-camadas`). Rodado pelo `python -m pytest`.
import assert from "node:assert/strict";
import { test } from "node:test";
import { decimal, emAlerta, faixa, inteiro, percentual, usd } from "../../web/src/vitrine/numeros.ts";

test("percentual arredonda e não divide por zero", () => {
  assert.equal(percentual(212, 250), 85);
  assert.equal(percentual(104.6, 150), 70);
  assert.equal(percentual(1290000, 1500000), 86);
  assert.equal(percentual(78, 120), 65);
  assert.equal(percentual(5, 0), 0);
});

test("a faixa segue a escala da AD-057 nas bordas", () => {
  assert.equal(faixa(49), "baixa");
  assert.equal(faixa(50), "media");
  assert.equal(faixa(79), "media");
  assert.equal(faixa(80), "alta");
  assert.equal(faixa(120), "alta");
});

test("o alerta vale a partir de 80%: Jurídico 85% tem, RH 70% não", () => {
  assert.equal(emAlerta(percentual(212, 250)), true);
  assert.equal(emAlerta(percentual(104.6, 150)), false);
  assert.equal(emAlerta(80), true);
  assert.equal(emAlerta(79), false);
});

test("dinheiro em dólar com vírgula e ponto do pt-BR", () => {
  assert.equal(usd(0), "US$ 0,00");
  assert.equal(usd(104.6), "US$ 104,60");
  assert.equal(usd(1234.5), "US$ 1.234,50");
});

test("inteiro e decimal com o separador do pt-BR", () => {
  assert.equal(inteiro(1240000), "1.240.000");
  assert.equal(decimal(4.6), "4,6");
  assert.equal(decimal(99.25), "99,3");
});
