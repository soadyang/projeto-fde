# Pedido

2026-12-10 - user: "corrige o README para bater com a tela"

Contexto: item 84 do `.specs/STATE.md`, ponto (1) do "Aberto": a tabela "Indicadores" do README escrevia a baseline e a meta em real com contas sobre o valor inteiro, e a tela, depois de `2ff1a8e`, escreve o real a partir do dólar do cartão.

Caminho curto do spec-lean: um arquivo, sem porta sem volta, sem `plan.md`. Sem pergunta de produto: a tabela diz "Valores da tela Indicadores", então os valores seguem a tela. A coluna "Medido" já batia e não muda. A linha 13 do README (seção "Dor e problema") e os documentos de `docs/` descrevem o preço da licença e o ROI, não a tela, e ficam como estão.

Valores da tela, lidos pelo próprio `switch` (`build` de `switch/indicators.py` com `with_brl`) numa cópia temporária do banco, com a cotação 5,6696, mês 2026-12:

- Custo por pessoa no mês: baseline "R$ 113 a 170 (US$ 20 a 30), licença a preço de tabela"; meta "até R$ 57 (US$ 10)".
- Custo por turno: baseline "R$ 0,1395 (US$ 0,0246), a média do conjunto no modelo forte"; meta "até R$ 0,0697 (US$ 0,0123), a metade".

**Review:** sent at 4653e42; aprovado, dois achados baixos, em `review.md`
**Fix pass:** done - nada a corrigir; os achados 1 (texto ao lado dos números parafraseado) e 2 (`docs/05` e `docs/02` com R$ 113,39 a R$ 170,09 e até R$ 56,70) ficam para o autor.
