# Request

Recebido em 2026-12-04. Texto do usuário, sem alteração. Nenhuma captura veio junto.

---

pode corrigir o erro espremido e a dica da rota

---

Nota da sessão (não é texto do usuário): o pedido responde aos pontos (b) e (c) do item 17 da "Próxima sessão" do `.specs/STATE.md`, que vieram dos achados 2 e 3 do `review.md` da `leitura-gestor`. Mudança de até três arquivos, sem porta sem volta: não há `plan.md`, e este arquivo é a spec da revisão. Nenhuma decisão de produto ficou aberta; o que se pede é o Gate do `DESIGN.md` (erro por bloco legível; "Hover e foco visíveis em todo controle; a tela inteira se usa pelo teclado").

1. Erro espremido. O `BlockError` (`web/src/pages/Uso.tsx`) num bloco estreito (a lista do chat e a da equipe, num cartão de 300 px, e a conversa em 390 px) deixa o botão "Tentar de novo" ao lado do texto, e o título quebra em cinco linhas. Num bloco estreito o botão passa para baixo do texto, e o título deixa de ser espremido; num bloco largo ("Uso", "Limites", "Indicadores", a conversa em 1440 px) o erro fica como está, com o botão à direita. As frases e o que o botão faz não mudam.
2. Dica da rota. A dica da rota de um turno (`RotaTag`, `web/src/components/Turno.tsx`) só aparece ao passar o mouse. Ela passa a aparecer também pelo teclado: o Tab para na etiqueta da rota, com o foco visível na cor de foco do tema (nunca o azul do navegador), e a dica abre; vale no chat e na leitura do gestor. As frases das dicas não mudam, e com o mouse fica como está.

**Review:** sent at 60ccac6
**Fix pass:** done - o revisor deu "pronto, com quatro achados pequenos" (`review.md`); os dois itens do pedido estavam feitos. Achado 2, corrigido em `web/src/pages/Uso.tsx`: abaixo de uns 264 px de largura o texto do erro descia para baixo do ícone, e a lista do chat em 1440 px (266 px) ficava a 2 px disso; o texto ganhou `maxWidth: calc(100% - 40px)` e fica sempre ao lado do ícone. Achado 3, corrigido em `web/src/index.css`: o contorno do foco da etiqueta passou de 2 px com 2 px de distância para o dos botões do antd, 3 px com 1 px, na mesma cor. Achado 1, não mudou: com o botão embaixo, ele começa em 33 px, o ícone em 25 px e o texto em 61 px; é a margem do `action` do `Alert` do antd, que não sabe quando quebrou de linha, e alinhar pede escrever o bloco à mão. Achado 4, não mudou: nenhuma das duas regras tem teste automático, porque o `web/` não tem executor de teste. **Rodado depois do passe:** `python -m pytest`, 252 passed, nenhum teste mudou; `tsc -b` e `npm run build` do `web/`. No browser, por script Playwright próprio, com o `switch` real na 8020, banco descartável e gateway falso, em 1440 e 390 px, claro e escuro: o erro por stub na lista da equipe, na conversa da equipe, na lista do chat e em "Uso", "Limites" e "Indicadores" do administrador (título em até 2 linhas, ícone ao lado do texto, botão embaixo no bloco estreito e à direita no largo, tudo dentro do bloco, sem rolagem lateral), "Tentar de novo" voltando nos três primeiros, e a dica aberta pelo Tab e pelo mouse no chat e na leitura, com o contorno `solid 3px` a 1 px, preto no claro e amarelo no escuro; 172 conferências, nenhuma falhou. **Fora dos tamanhos pedidos:** em 320 px só a lista da equipe foi medida: bloco de 254 px, ícone ao lado do texto, botão embaixo e o título em 3 linhas. **Sem verificar:** leitor de tela e toque de verdade.
