# Pedido

2026-12-10 - user: "pode explicar o arredondamento no relatório"

Contexto: item 87 do `.specs/STATE.md`, ponto (1) do "Aberto", e achado 1 de `.specs/features/docs-licenca/review.md`: `docs/05-relatorio-de-impacto.md` escreve o mesmo US$ 20 como "R$ 113" na tabela de indicadores (linha 15, como a tela) e como "R$ 113,39" na premissa do ROI (linha 40) e no ponto de empate (linha 64).

Caminho curto do spec-lean: um arquivo, sem porta sem volta, sem `plan.md`. Sem pergunta de produto. O relatório tem de caber em 70 linhas (`tests/test_relatorio_impacto.py`), e já tem 70, então a explicação entra no parágrafo de abertura, sem linha nova. Os números não mudam. O `docs/06-case.pdf` não é impresso de novo, porque o case não muda.

**Review:** sent at the commit "Relatório de impacto: o arredondamento da licença explicado"
**Fix pass:** pending
