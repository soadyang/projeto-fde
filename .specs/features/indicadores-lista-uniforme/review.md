# Review: indicadores-lista-uniforme (commit a38e895)

Revisor: subagente novo do Opus 5.5, que não escreveu a mudança.

**Veredito:** aprovado.

## Critérios
1. **Um só arranjo em cada largura: passa.**
   - Com cotação, claro e escuro: o valor fica embaixo em 7 de 7 linhas em 320, 390, 768 e 1024 px, e ao lado em 7 de 7 em 1280 e 1440 px.
   - Sem cotação: o valor fica embaixo em 7 de 7 linhas em 320 px, e ao lado em 7 de 7 de 390 a 1440 px.
   - A linha mais larga precisa de 417,4 px, e a lista empilha só abaixo disso. Uma varredura de 1258 a 1272 px, de 1 em 1 px, não achou estado misto.
2. **1440 px como antes: passa.** Nenhum nome saiu cortado e não apareceu rolagem horizontal em nenhuma das 24 combinações de largura, tema e cotação.
3. **Hook `useEmpilhar`: passa.**
   - Não entra em laço nem oscila. A janela foi redimensionada sem recarregar de 1440 a 320 px e de volta. Um `MutationObserver` contou 0 mutações em 800 ms parado em cada largura. Não apareceu erro de `ResizeObserver`.
   - A medida não depende do `flexBasis` que o hook aplica.
   - A lista vazia e a troca de `card.pessoas` estão tratadas (lido).
   - O caso sem cotação foi rodado.
4. **`CLAUDE.md`: passa.** O diff não tem hex solto. O `ref` do `Flex` é aceito pelos tipos instalados (`web/node_modules/antd/es/flex/index.d.ts:5`, antd 6.7.0).
5. **`npm run typecheck`: passa.** O `npm run build` também passou.

## Achados
1. `web/src/pages/Indicadores.tsx:116` e `:149`, baixa. As dependências chegam ao hook por um parâmetro, e nenhuma ferramenta confere se estão completas. O repositório não tem ESLint.
2. `web/src/pages/Indicadores.tsx:122-131`, baixa. A medida depende da ordem dos filhos da linha. Além disso, `parseFloat(estilo.columnGap || "0")` dá `NaN` se o gap for `normal`. Hoje o `gap={8}` garante `8px`.
3. `web/src/pages/Indicadores.tsx:133`, baixa, só lido. A medida compara uma largura fracionária com o `clientWidth`, que é arredondado. Isso deixa um risco teórico de menos de 1 px na fronteira, que a varredura não mostrou.

## Rodado
- `git show a38e895`, `npm run typecheck` e `npm run build`.
- Duas cópias temporárias do banco, com a senha de teste, e duas instâncias do app: 8011 com cotação e 8012 sem.
- No Playwright: 6 larguras × 2 temas × 2 cenários de cotação, o redimensionamento ao vivo, a varredura de 1 em 1 px, o contador de mutações, o console e duas capturas.
- No fim: servidores parados e cópias apagadas.
