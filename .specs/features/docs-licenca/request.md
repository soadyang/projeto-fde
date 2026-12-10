# Pedido

2026-12-10 - user: "pode deixar os docs iguais também"

Contexto: item 86 do `.specs/STATE.md`, ponto (2) do "Aberto", e achado 2 de `.specs/features/readme-indicadores/review.md`: o README já escreve o custo por pessoa como a tela ("R$ 113 a 170 (US$ 20 a 30)", "até R$ 57 (US$ 10)"), e os documentos ainda escreviam "R$ 113,39 a R$ 170,09" e "até R$ 56,70".

Caminho curto do spec-lean, sem `plan.md`: são cinco arquivos, mas a mudança é uma única troca de texto, sem porta sem volta (o `docs/06-case.pdf` ainda não foi assinado). Sem pergunta de produto: o pedido manda igualar à forma da tela.

O que muda:

- "R$ 113,39 a R$ 170,09 (US$ 20 a 30)" vira "R$ 113 a 170 (US$ 20 a 30)" no README (linha 13), em `docs/02-contrato-de-sucesso.md` (linha 21), em `docs/05-relatorio-de-impacto.md` (linha 15) e em `docs/06-case.md` (linha 7).
- "até R$ 56,70 (US$ 10)" vira "até R$ 57 (US$ 10)" em `docs/02-contrato-de-sucesso.md` (linha 37) e `docs/05-relatorio-de-impacto.md` (linha 15).
- `docs/06-case.pdf` é impresso de novo a partir do `06-case.md`, pelo mesmo caminho do item 80 do STATE (HTML gerado no scratchpad, Edge sem janela com `--print-to-pdf`).

O que não muda: a premissa do ROI em `docs/05-relatorio-de-impacto.md` (linha 40, "R$ 113,39 (US$ 20,00)") e o ponto de empate (linha 64, "R$ 113,39 (US$ 20)"). São um valor único usado na conta do relatório, com o real exato da cotação, e não a faixa que a tela mostra. Os totais "R$ 22.678,40 a R$ 34.017,60" também ficam.

**Review:** sent at 15549b9; aprovado, três achados baixos, em `review.md`
**Fix pass:** done - achado 3: esta rodada ficou registrada no item 87 do STATE, que fecha o ponto (2) do item 86. Os achados 1 ("R$ 113" da tela e "R$ 113,39" da conta no mesmo relatório) e 2 (licença arredondada ao lado do total exato no README e no case) não pedem correção e ficam para o autor.
