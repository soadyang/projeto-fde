# Request: equipe-altura-enviar

## Pedido, 10/12/2026

Depois do passe de correção da R3c, perguntei se as duas pendências pequenas anotadas no item 101 do STATE (pontos 4 e 5) seriam corrigidas agora. O autor respondeu:

> "ok, estou aguardando, sim, concordo"

As duas pendências, como estão no item 101:

1. "no exemplo, "Equipe" passa da janela (938/900 e 904/844 sem troca; 978/900 e 1008/844 com troca), porque `web/src/pages/Equipe.tsx:188` não desconta `--faixa-exemplo` nem `--faixa-troca` (AD-074)"
2. "no celular, o botão de enviar do chat só tem o ícone, sem nome acessível"

## Decisões

- A altura de "Equipe" desconta as duas faixas do mesmo jeito que `web/src/pages/Chat.tsx` já faz (`var(--faixa-exemplo, 0px)` e `var(--faixa-troca, 0px)`). Sem regra nova de produto.
- O botão de enviar ganha o nome "Enviar" só no celular, onde o texto não aparece; no computador o texto visível já dá o nome.
- Mudança de dois arquivos, sem porta sem volta: sem `plan.md` (CLAUDE.md, "O que o spec-lean conduz").

## Critérios

1. Quando o produto de exemplo estiver aberto em "Equipe", com ou sem a troca de pessoa, a página não passa da janela em 1440×900 e 390×844, claro e escuro.
2. Quando o chat estiver aberto em 390 px, o botão de enviar tem o nome acessível "Enviar".
3. O produto medido (sem faixas) mantém a altura de antes em "Equipe".

**Review:** sent at 1e132a6
**Fix pass:** done - o item 102 do `.specs/STATE.md` registra a rodada (achado 1); os comentários de `web/src/components/Shell.tsx` e `web/src/components/Exemplo.tsx` passam a dizer que a "Equipe" também desconta as faixas. Fica sem mudar o achado 2 (nenhum teste automático guarda as duas regras): o front não tem script de teste, e criar um passa do tamanho deste pedido; está aberto no item 102.
