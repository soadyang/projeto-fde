# Request

Recebido em 2026-12-04. Texto do usuário, sem alteração. Nenhuma captura veio junto.

---

pode corrigir a troca de página e a entrada ao rolar

---

Nota da sessão (não é texto do usuário): o pedido responde ao item 17 da "Próxima sessão" do `.specs/STATE.md`, ponto (a): `pageVariants` e `Reveal` em `web/src/components/motion.tsx` animam o `transform` como texto e não respeitam `prefers-reduced-motion`. Mudança de até três arquivos, sem porta sem volta: não há `plan.md`, e este arquivo é a spec da revisão. Nenhuma decisão de produto ficou aberta: o que se pede é o item Movimento do Gate do `DESIGN.md` ("respeitando `prefers-reduced-motion`"), do mesmo jeito que o `Entra` de `web/src/components/Turno.tsx` passou a fazer no commit `4dcfa08`: com a preferência ligada, só a opacidade anima; sem ela, o movimento fica como está.

**Review:** <escrito quando a revisão for enviada>
**Fix pass:** <escrito quando o passe de correção for feito>
