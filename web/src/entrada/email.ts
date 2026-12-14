// Regras da entrada que decidem o que a pessoa vê (AD-091): sem import, testadas pelo `node --test`.

const FORMATO = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

/** O e-mail tem o formato `nome@dominio.tld`, sem contar os espaços das pontas (critério 7). */
export function emailValido(email: string): boolean {
  return FORMATO.test(email.trim());
}
