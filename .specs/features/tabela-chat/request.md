# tabela-chat

## Request

Pedido do autor, em 14/12/2026:

> pode fazer a rodada da tabela no chat

O problema, visto na S5 da `pendencias-aulao` (`clone-limpo.md`) e anotado no item 147 do `STATE.md`: na resposta da rota forte, uma tabela em Markdown saiu com os pipes crus ("| Critério | Renovar ... || :--- |"), sem virar tabela. A resposta passa pelo conversor de Markdown próprio de `web/src/components/Resposta.tsx`, que não conhece tabela.

Rodada curta: quatro arquivos pequenos, sem porta sem volta, sem `plan.md`.

## Decisions

- O conversor (`blocos` e `lista`) sai de `Resposta.tsx` para `web/src/components/markdown.ts`, sem import, para o `node --test` alcançar a regra, como as regras da vitrine (AD-091). `Resposta.tsx` só desenha.
- A tabela segue o formato de tabela do GitHub: uma linha de cabeçalho com pipes, uma linha separadora (`---`, `:---`, `---:`, `:---:`) com o mesmo número de colunas, e as linhas seguintes até a primeira linha em branco, sem pipe ou que começa outro bloco (título, item de lista, código). A linha separadora também tem pipe, e título ou item de lista não abre tabela. Sem a linha separadora, nada vira tabela e o texto sai como antes. (Revisto no passe de correção, achados 1, 3 e 4.)
- A linha com menos células que o cabeçalho é completada com célula vazia; a com mais é cortada no número de colunas do cabeçalho. O pipe escapado (`\|`) fica dentro da célula.
- O alinhamento da linha separadora vale na coluna. Negrito, itálico e código dentro da célula viram formatação, como no parágrafo; nenhum HTML é interpretado.
- A tela desenha a tabela com o `Table` do antd, sem paginação, pequena. O texto da célula quebra entre palavras, nunca no meio delas; quando as palavras não cabem (390 px), a rolagem lateral fica dentro da própria tabela, não na página.

## Criteria

1. WHEN a resposta traz uma tabela no formato acima THEN o chat SHALL mostrá-la como tabela, com o cabeçalho e as linhas, e sem os pipes no texto.
2. IF falta a linha separadora THEN o texto SHALL sair como parágrafo, igual a antes.
3. As regras de célula faltando, célula sobrando, pipe escapado, alinhamento e fim da tabela SHALL ter teste em `tests/web/markdown.test.mjs`, rodado pelo `python -m pytest`, que falha se a regra quebrar; títulos, listas, código e separador continuam com o mesmo resultado.
4. A tela SHALL ser usada no navegador a 1440 e 390 px, no claro e no escuro, com uma resposta com tabela, sem rolagem lateral da página.

**Review:** sent at 8d526bc, a fresh sub-agent with request.md and the diff 0d8f8ce..8d526bc; verdict in review.md
**Fix pass:** done - a linha separadora precisa de pipe, e título ou item de lista não abre tabela (achados 1 e 4); a tabela acaba também no título, na lista e no código (achado 3); a tabela só com cabeçalho não mostra o "Não há dados" do antd (`locale.emptyText`, achado 2); um teste derruba a separadora que aceita qualquer célula (achado 5); o uso no navegador fica registrado no item 149 do `STATE.md` (achado 6). Quatro testes novos em `tests/web/markdown.test.mjs`, 12 no total. A tabela só com cabeçalho não foi vista no navegador.
