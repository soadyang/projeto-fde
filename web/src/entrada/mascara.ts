// A máscara do e-mail na confirmação da recuperação (critério 19, AD-100): sem import, testada pelo `node --test`.

/** A primeira letra do nome, quatro asteriscos, `@` e o domínio inteiro, sem os espaços das pontas. */
export function mascararEmail(email: string): string {
  const limpo = email.trim();
  const arroba = limpo.indexOf("@");
  return `${limpo.charAt(0)}****${limpo.slice(arroba)}`;
}
