# Pedido

2026-12-14 - user: "gera de novo o docs/06-case.pdf"

Contexto: problema 6 da revisão de 13/12 (`.specs/evaluations/revisao-sessao-20261213.md`) e item 126 do `.specs/STATE.md`. O `docs/06-case.pdf` da tag `v1.0` (`d75e9ad`) não tem as duas frases que a rodada `correcao-revisao-20261213` pôs no `docs/06-case.md`: a das 105 pessoas (52,5%) na seção 6 e a da T4 reservada (ROI de 12,7%, payback no 9º mês, "se uma T4 bastar, o que não foi medido") na seção 7.

Caminho curto do spec-lean: um arquivo (o PDF), sem porta sem volta, sem `plan.md`, sem pergunta de produto. O `.md` não muda. O PDF é impresso de novo pelo caminho do item 80 (HTML gerado no scratchpad, fora do repositório, e Edge sem janela com `--print-to-pdf`), com o espaço não separável depois de "R$" e "US$" do item 89. O conversor do item 80 não estava mais no scratchpad; foi escrito outro, com as medidas lidas no PDF anterior (A4, margem de 18 mm, Segoe UI 10,5 pt, títulos de 18 e 13 pt, tabelas de 9,5 pt com cabeçalho em `#f2f2f0`, código em Consolas 9 pt, link impresso como texto). Mover a tag para o commit novo é outro ato, que espera o sim do autor (AD-097).

**Review:** sent at cae6a1e; aprovado com observações (três baixas, três informativas), em `review.md`
**Fix pass:** done - achado 1: as linhas `**Review:**` e `**Fix pass:**` entraram aqui. Achado 3: o item 127 do STATE diz que o PDF anterior não tinha espaço não separável e quebrava uma linha em "= R$", e que o novo tem 28 e nenhuma linha termina na moeda (conferido com pypdf). Achado 4: o item 127 diz "Este é o PDF que o autor assina". Achado 2 (teste que prenda o PDF ao `.md`) fica registrado no item 127 para uma rodada própria, porque pede uma dependência de teste. Achado 5: a `vitrine-camadas` avançou até `cae6a1e`; o `main` e a tag esperam o sim do autor. Achado 6 não pede correção. Testes de documento: 55 passed.
