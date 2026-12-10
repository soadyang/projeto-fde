# Pedido

2026-12-10 - user: "pode explicar no README e no case também"

Contexto: item 88 do `.specs/STATE.md`, ponto (2) do item 87 que continuava aberto. No README (linha 13) e em `docs/06-case.md` (linha 7), a licença arredondada ("R$ 113 a 170") está na mesma frase do total exato ("R$ 22.678,40 a R$ 34.017,60"). Quem faz 200 × 113 chega a 22.600.

Caminho curto do spec-lean: três arquivos (README, case e o PDF impresso do case), sem porta sem volta, porque o PDF ainda não foi assinado. Sem `plan.md`. Sem pergunta de produto. A explicação segue a do relatório de impacto (item 88): o valor por pessoa sai em real inteiro, como na tela, e o total sai do dólar vezes a cotação, sem arredondar (200 × R$ 113,392 = R$ 22.678,40). O `docs/06-case.pdf` é impresso de novo pelo mesmo caminho do item 80. Nenhum número muda.

**Review:** sent at d964e6c; aprovado com correções (três baixas), em `review.md`
**Fix pass:** done - achados 1 e 2: a frase do README e do case passa a dizer "convertido pela cotação" e mostra os dois extremos (200 × R$ 113,392 = R$ 22.678,40 e 200 × R$ 170,088 = R$ 34.017,60). Achado 3: o HTML de impressão põe espaço não separável depois de "R$" e "US$", e o PDF foi impresso de novo; continua com 3 páginas, sem caminho local nos metadados nem nos bytes, e nenhuma linha termina em "R$" ou "US$". O `.md` não leva o espaço não separável. Testes de documento: 22 passed.
