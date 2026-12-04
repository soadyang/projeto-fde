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

**Review:** <escrito quando a revisão for enviada>
**Fix pass:** <escrito quando o passe de correção for feito>
