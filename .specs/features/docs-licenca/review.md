# Review: docs-licenca

Revisor: subagente novo do Opus 5.5, que não escreveu a mudança, sobre o commit 15549b9 ("Docs: preço da licença escrito como na tela").

Veredito: aprovado.

Rodado: `git show 15549b9` (stat e diff dos .md); busca de `113,39|170,09|56,70` no repositório e das formas da licença em `README.md`, `docs/*.md` e `docs/diagramas/*.html`; `_em_real` e `_whole_usd` de `switch/indicators.py` com 20, 30 e a meta de 10 na cotação 5.6696 (saída "R$ 113 a 170 (US$ 20 a 30)" e "até R$ 57 (US$ 10)"); pypdf sobre `docs/06-case.pdf` contra `15549b9~1` (3 e 3 páginas, diferença de texto só no parágrafo de `06-case.md:7`, metadados sem caminho local, nenhum `C:\`, `Users`, `file:`, `scratchpad` ou `Temp` nos bytes); `python -m pytest tests/test_readme.py tests/test_entregas.py tests/test_relatorio_impacto.py -q`: 22 passed. Os arquivos temporários foram apagados, e o `data/switch.db` não foi aberto.

Só lido: `request.md`, `docs/05` (seções 1 a 8), `docs/06-case.md:55-62`, itens 84 e 86 do STATE.

Escopo: as seis trocas do pedido estão no diff, e nada além delas, do PDF e do `request.md`. As formas antigas que sobram são as exclusões pedidas (`docs/05:40` e `:64`), o histórico em `.specs/` e um comentário de teste. As outras menções à licença (`docs/02:34,37,40`; `docs/05:23`; `docs/06-case.md:59`; `docs/analise-do-prd-2026-12-02.md:74,160`) não têm valor em real.

## Achados

1. `docs/05-relatorio-de-impacto.md:15` contra `:40` e `:64`, baixa. O mesmo US$ 20 aparece como "R$ 113" (tela) e como "R$ 113,39" (conta). Nenhum número está errado. É coerente com o pedido, porque 113,392 é o valor de que saem 13.607,04 e 22.678,40. Fica para o autor decidir se explica o arredondamento.
2. `README.md:13` e `docs/06-case.md:7`, baixa. Na mesma frase, a licença está arredondada ("R$ 113 a 170") e o total exato ("R$ 22.678,40 a R$ 34.017,60"); 200 × 113 dá 22.600. Os totais estão certos e o pedido manda mantê-los. É só uma observação de leitura.
3. `.specs/STATE.md:172`, baixa. O ponto (2) do "Aberto" do item 86 ainda descreve `docs/05:15`, `docs/02:37` e `README:13` com a forma antiga. Falta o registro desta rodada no STATE.
