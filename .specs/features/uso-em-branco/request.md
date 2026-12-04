# Request

Recebido em 2026-12-04. Texto do usuário, sem alteração. Nenhuma captura veio junto.

---

pode corrigir a tela Uso em branco

---

Nota da sessão (não é texto do usuário): o pedido responde ao que o item 20 da "Próxima sessão" do `.specs/STATE.md` deixou aberto, achado pelo revisor da `titulo-erro`: com `GET /api/uso` respondendo 200 e um item nulo em `sectors` (resposta forjada no browser; a API de verdade não devolve isso), a tela "Uso" do administrador fica em branco, porque a raiz do app desmonta. Mudança de um arquivo (`web/src/pages/Uso.tsx`), sem porta sem volta: não há `plan.md`, e este arquivo é a spec da revisão. Nenhuma decisão de produto ficou aberta; o que se pede é o Gate do `DESIGN.md`: "Erro. Por bloco, não por página."

1. Com um item de `sectors` que não dá para desenhar (nulo), só o bloco daquele setor mostra o erro com "Tentar de novo"; os outros blocos de "Uso" (o total, a economia estimada, o custo por modelo e os outros setores) continuam de pé, e o resto do app (menu, cabeçalho) também. Vale para o administrador e para o gestor.
2. Com a resposta de `GET /api/uso` num formato que a parte de baixo da tela não consegue desenhar (por exemplo, sem `sectors`), a tela mostra o erro com "Tentar de novo" no lugar dos blocos, e o app não fica em branco.
3. "Tentar de novo" pede `GET /api/uso` de novo e, com a resposta boa, a tela volta inteira.
4. Com a resposta boa, a tela "Uso" fica como está, para os três perfis.

**Review:** sent at d2698d2
**Fix pass:** done - o revisor deu os quatro itens do pedido como feitos, com quatro achados (`review.md`). Achado 2, corrigido em `web/src/pages/Uso.tsx`: com o único setor da gestora nulo, o cartão do total mostrava "Nenhum setor para mostrar.", que não era verdade. Agora o bloco do total mostra o erro, e para isso o conteúdo de todo `Block` passou a ser desenhado dentro do `BlockBoundary` dele (`Drawn`); antes a função do conteúdo rodava fora, e a falha subia para a tela inteira. Achado 1, não mudou neste passe: com o corpo `null`, `{}` ou sem `month`, a tela ainda fica em branco, porque `monthLabel` e o `Footer` rodam fora de qualquer bloco. O autor pediu em seguida a proteção geral no `Shell` ("pode fazer a proteção geral no Shell"), que cobre esses casos em todas as telas; ela é a rodada seguinte, em `.specs/features/protecao-shell/`. Achado 3, não mudou: as regras não têm teste automático, porque o `web/` não tem executor de teste; o defeito foi reproduzido no browser antes da correção. Achado 4, corrigido: item 21 do `STATE.md`. **Rodado depois do passe:** `python -m pytest`, 252 passed, nenhum teste mudou; `tsc -b` e `npm run build` do `web/`. No browser, por script Playwright próprio, com o `switch` real na 8020 e a resposta de `GET /api/uso` alterada por stub, em 1440 e 390 px, claro e escuro: a rodada do build (administrador e gestora com um item nulo e sem `sectors`, "Tentar de novo" voltando, e os três perfis com a resposta boa), 76 conferências, nenhuma falhou; e a gestora com o único setor nulo: erro no bloco do total e no do setor, "Economia estimada" e "Custo por modelo" de pé, sem o vazio falso, e "Tentar de novo" com um pedido novo e a tela inteira de volta, 8 conferências, nenhuma falhou. **Sem verificar:** o contraste do `Empty` sobre o cartão amarelo no escuro, que o revisor viu na captura e que deixou de ser alcançável por esse caminho.
