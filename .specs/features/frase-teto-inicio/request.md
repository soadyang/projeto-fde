# Request

Pedido do autor em 07/12/2026, como veio:

> sim, pode trocar a frase com subagent

Era a resposta a esta pergunta do assistente, depois da revisão da feature `tela-inicial` (observação O3 de `.specs/features/tela-inicial/review.md`):

> Troco a frase repetida no cartão do limite da gestora de setor sem teto por "Seu limite depende do teto do setor."?

O que a pergunta trazia: na tela "Início" da Lúcia, gestora de um setor sem teto, a mesma frase aparece duas vezes lado a lado, em grafias diferentes. No cartão da reserva vem "o administrador ainda não definiu o teto do setor" (`setor.aviso_teto`, de `cap_notice`); no cartão do limite dela vem "O administrador ainda não definiu o teto do setor." (`conta.mensagem`). A recomendação, agora aceita: trocar a frase do cartão do limite, só para o gestor e só quando o setor não tem teto, por "Seu limite depende do teto do setor.", sem mexer na regra nem no texto que "Uso", "Limites" e a faixa do chat mostram. Mudança de um arquivo, `web/src/pages/Inicio.tsx`.

Capturas que vieram com o pedido: nenhuma.

## Decisões de produto

- O texto: "Seu limite depende do teto do setor.", palavra do autor ao aceitar a pergunta.
- Quando: o gestor, com `setor.aviso_teto` não nulo. O colaborador e o gestor de setor com teto continuam como estão.
- Onde: só em "Início". `conta` continua igual a `GET /api/conta` (critério 6 do plano `tela-inicial`), e a faixa do chat, "Uso" e "Limites" não mudam.

**Build:** `Inicio.tsx` troca `conta.mensagem` por "Seu limite depende do teto do setor." no cartão do limite quando é gestor, `setor.aviso_teto` não é nulo e a conta está sem limite; pytest 444 passando, `tsc -b` e `npm run build` limpos, e no browser (switch real na 8063, banco descartável) a Lúcia vê a frase nova em 1440x900 e 390x844, claro e escuro, volta à frase do `switch` depois do teto de 3000 no RH, e a Ana não muda.
**Review:** sent at fddbbb4, com o build sem commit
**Fix pass:** done - no changes needed. Veredito "aprovado". O P1 (a condição e a frase moram em `Inicio.tsx`, onde nenhum teste alcança) fica como está: fechá-lo no `switch` mudaria o formato da resposta da AD-049 e sairia da mudança de um arquivo que o autor aceitou; num teste de tela, pede o executor de teste no `web/` que o plano `tela-inicial` deixou fora. Levado ao autor. O1 a O3 sem ação: O1 não tem estado alcançável (sem teto o `switch` recusa limite), O2 se resolve neste commit, O3 é a animação do `CountUp`, fora do diff.
