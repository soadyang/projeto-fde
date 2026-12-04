# Request

Recebido em 2026-12-04. Texto do usuário, sem alteração. Nenhuma captura veio junto.

---

pode corrigir o erro espremido e a dica da rota

---

Nota da sessão (não é texto do usuário): o pedido responde aos pontos (b) e (c) do item 17 da "Próxima sessão" do `.specs/STATE.md`, que vieram dos achados 2 e 3 do `review.md` da `leitura-gestor`. Mudança de até três arquivos, sem porta sem volta: não há `plan.md`, e este arquivo é a spec da revisão. Nenhuma decisão de produto ficou aberta; o que se pede é o Gate do `DESIGN.md` (erro por bloco legível; "Hover e foco visíveis em todo controle; a tela inteira se usa pelo teclado").

1. Erro espremido. O `BlockError` (`web/src/pages/Uso.tsx`) num bloco estreito (a lista do chat e a da equipe, num cartão de 300 px, e a conversa em 390 px) deixa o botão "Tentar de novo" ao lado do texto, e o título quebra em cinco linhas. Num bloco estreito o botão passa para baixo do texto, e o título deixa de ser espremido; num bloco largo ("Uso", "Limites", "Indicadores", a conversa em 1440 px) o erro fica como está, com o botão à direita. As frases e o que o botão faz não mudam.
2. Dica da rota. A dica da rota de um turno (`RotaTag`, `web/src/components/Turno.tsx`) só aparece ao passar o mouse. Ela passa a aparecer também pelo teclado: o Tab para na etiqueta da rota, com o foco visível na cor de foco do tema (nunca o azul do navegador), e a dica abre; vale no chat e na leitura do gestor. As frases das dicas não mudam, e com o mouse fica como está.

**Review:** <escrito quando a revisão for enviada>
**Fix pass:** <escrito quando o passe de correção for feito>
