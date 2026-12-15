Verdict: approved with reservations

Revisor novo, sem ter escrito o código. Revisado o diff 0d8f8ce..8d526bc contra `request.md`.

## O que foi rodado

- `node --test tests/web/markdown.test.mjs` (Node v24.16.0): 8 de 8 passam.
- `python -m pytest tests/test_vitrine_catalogo.py -q`: 2 passed (o `markdown.test.mjs` entra pelo pytest).
- `cd web && npx tsc -b`: sai com 0, sem erro.
- Comparação do conversor antigo com o novo: o `blocos`/`lista` de `git show 0d8f8ce:web/src/components/Resposta.tsx` foi copiado para um arquivo no scratchpad e rodado lado a lado com `web/src/components/markdown.ts` em 19 entradas (script `probe.mjs` no scratchpad, fora do repositório).
- 14 mutações temporárias em `markdown.ts`, cada uma seguida de `node --test`. O arquivo foi restaurado da cópia e `git status --short` ficou limpo no fim.
- Tipos do `Table` conferidos em `web/node_modules/antd` (6.7.0) e `@rc-component/table`.

## O que só foi lido

- Critério 4 (uso no navegador a 1440 e 390 px, claro e escuro). Não rodei: as regras desta revisão não deixam subir o 8000/8001. A mensagem do commit 8d526bc diz que a tela foi usada, mas não há registro em `request.md` nem no `STATE.md`.

## O que está certo

- Sem tabela, o conversor dá o mesmo resultado que o antigo. Ficaram iguais: parágrafo seguido de `---`, `a | b` seguido de `---` ou `***`, lista com pipe no texto, código cercado, título, separador entre parágrafos e separadora com `- - -` (que não vira tabela).
- Decisões do request: cabeçalho e separadora com o mesmo número de colunas, alinhamento por coluna, célula faltando completada, célula sobrando cortada, `\|` fica dentro da célula, fim na linha em branco ou sem pipe, CRLF (o `Resposta.tsx:134` já normaliza, e `trim` cobre `\r`), tabela dentro de item de lista (passa a sair como tabela; antes era parágrafo com pipes).
- Pipe sem escape dentro de código inline divide a célula, como no GitHub. No cabeçalho, isso muda o número de colunas, a tabela não se forma e o texto sai como antes.
- Props do `Table` confirmadas nos tipos instalados: `scroll.x?: number | true | string` (`@rc-component/table/lib/Table.d.ts:53-55`), `rowKey` (`Table.d.ts:51`), `pagination?: false | ...`, `size`, `bordered` (`antd/es/table/InternalTable.d.ts:50-53`), `onHeaderCell` e `align: AlignType`, que aceita `left`/`center`/`right` (`@rc-component/table/lib/interface.d.ts:82,84,90`), e `onCell` (`interface.d.ts:99`).
- `CELULA` com `overflowWrap`/`wordBreak` em `normal` está certo. A raiz põe `overflowWrap: "anywhere"` (`Resposta.tsx:132`), o Typography põe `wordBreak: 'break-word'` (`antd/es/typography/style/index.js:12`), e o `td`/`th` sobrescreve o que herdaria. Sem hex solto.
- Nenhum HTML da resposta é interpretado. Cabeçalho e célula passam pelo `inline()`, que monta elementos React a partir de strings.

## Achados

1. **`web/src/components/markdown.ts:38-43`: uma linha com pipe só na borda, seguida de `---`, vira uma tabela de uma coluna sem linhas e engole o separador.** Antes era parágrafo + separador.
   Prova (`node probe.mjs`):
   - `"Resultado: sim |\n---"` → antes `[paragrafo, separador]`, agora `[{tipo:"tabela", cabecalho:["Resultado: sim"], linhas:[]}]`.
   - `"| nota\n---"` → tabela de cabeçalho `["nota"]`.
   - `"|\n---"` → tabela de cabeçalho `[""]`.
   - `"a |\n-"` → tabela de cabeçalho `["a"]` (antes, parágrafo de duas linhas).

   A separadora sem nenhum pipe só fecha a contagem quando o cabeçalho tem uma coluna. Somado ao achado 2, o resultado na tela é uma tabela vazia com o aviso de sem dados no lugar de uma linha e um separador. É raro numa resposta de modelo. **Gravidade: baixa a média.** Correção sugerida: com uma coluna só, exigir pipe na separadora, e um teste para isso.

2. **`web/src/components/Resposta.tsx:100-117`: tabela só com cabeçalho mostra o vazio padrão do antd.** O `Table` com `dataSource` vazio desenha `renderEmpty('Table')` (`antd/es/table/InternalTable.js:433-436`), que em pt-BR é o ícone com "Não há dados". Uma tabela só com cabeçalho é válida no formato do GitHub e também sai do achado 1. **Gravidade: baixa.** Correção sugerida: `locale={{ emptyText: ... }}` neutro ou não desenhar o corpo quando não há linhas.

3. **`markdown.ts:72`: o corpo da tabela continua por linhas de título ou de lista que tenham pipe.**
   - `"| a | b |\n| --- | --- |\n## x | y"` → linha `["## x","y"]`; antes, o título saía como título.
   - `"... \n- x | y"` → linha `["- x","y"]`.

   O request manda parar "na primeira linha em branco ou sem pipe", e a regra cumpre isso ao pé da letra. O GitHub também para no início de outro bloco. **Gravidade: baixa** (informativo; segue a decisão escrita).

4. **`markdown.ts:66` contra `:92`: a tabela é testada antes da lista.** `"- a | b\n--- | ---"` vira tabela de cabeçalho `["- a","b"]`. Antes era lista + parágrafo. Muito raro. **Gravidade: baixa.**

5. **`tests/web/markdown.test.mjs`: uma regra fica sem teste que a pegue.** Trocar `CELULA_SEPARADORA` por `/.*/` (`markdown.ts:19`) deixa os 8 testes passando. O único caso sem separadora (`"| a | b |\n| c | d |"`) é barrado antes, pelo `includes("-")` da linha 41. Uma segunda linha como `| a-b | c |` viraria tabela e nenhum teste falharia. As outras 13 mutações foram pegas: completar, cortar, `split` do escape, desescape, direita/centro, fim sem pipe, contagem de colunas, parágrafo que não para antes da tabela, tabela desligada, borda final, `trim` da célula e `includes("-")`. **Gravidade: baixa.** Correção sugerida: um teste com segunda linha que tem hífen e não é separadora.

6. **Critério 4 sem prova registrada.** Ver "O que só foi lido". **Gravidade: informativa.** Sugestão: anotar no `STATE.md` ou no `request.md` o que foi usado no navegador.
