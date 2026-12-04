# Request

Recebido em 2026-12-04. Texto do usuário, sem alteração. Nenhuma captura veio junto.

---

pode corrigir a troca de página e a entrada ao rolar

---

Nota da sessão (não é texto do usuário): o pedido responde ao item 17 da "Próxima sessão" do `.specs/STATE.md`, ponto (a): `pageVariants` e `Reveal` em `web/src/components/motion.tsx` animam o `transform` como texto e não respeitam `prefers-reduced-motion`. Mudança de até três arquivos, sem porta sem volta: não há `plan.md`, e este arquivo é a spec da revisão. Nenhuma decisão de produto ficou aberta: o que se pede é o item Movimento do Gate do `DESIGN.md` ("respeitando `prefers-reduced-motion`"), do mesmo jeito que o `Entra` de `web/src/components/Turno.tsx` passou a fazer no commit `4dcfa08`: com a preferência ligada, só a opacidade anima; sem ela, o movimento fica como está.

**Review:** sent at 21771b4
**Fix pass:** done - o revisor deu "pronto, com três achados pequenos" (`review.md`). Achado 1, corrigido em `web/src/components/motion.tsx`: a troca de página só lia a preferência quando o `Shell` montava, e ligar `prefers-reduced-motion` com a sessão aberta ainda deslocava 8 px; `usePageVariants` passou a ouvir o `matchMedia` com `useSyncExternalStore`. O `Reveal` e o `Entra` ficam com o `useReducedMotion`, porque montam a cada tela e a cada turno. Achado 3, corrigido: a seção Movimento do `DESIGN.md` diz que, com a preferência, a entrada de rota, a entrada ao rolar e a do turno animam só a opacidade, e o `STATE.md` ganhou o item 18. Achado 2, não mudou: a regra não tem teste automático porque o `web/` não tem executor de teste; dar um ao front é decisão à parte, fora de uma mudança de três arquivos. **Rodado depois do passe:** `python -m pytest`, 252 passed, nenhum teste mudou; `tsc -b` e `npm run build` do `web/`. No browser, por script Playwright próprio, com o `switch` real na 8020, banco descartável e gateway falso: a rodada inteira de novo (login, troca entre as telas da gestora e do administrador, rolagem e 403 de perfil, em 1440 e 390 px, claro e escuro, com e sem a preferência), 424 conferências, nenhuma falhou; e a preferência ligada e desligada com a sessão aberta, nos mesmos tamanhos e modos: 0 px com ela e 8 px sem ela, 32 conferências, nenhuma falhou. **Sem verificar:** a preferência real do sistema operacional (só a emulação do Chromium) e toque de verdade em 390 px.
