# Pedido

2026-12-10 - user: "pode corrigir os nomes cortados em 390 px"

Contexto: item 84 do `.specs/STATE.md`, ponto (3) do "Aberto". Em "Indicadores", no cartão "Custo por pessoa no mês", a lista de pessoas (`Pessoas` em `web/src/pages/Indicadores.tsx`) corta todos os nomes em 390 px ("Br…", "Carla N…"). A causa, vista no browser: a coluna do valor, com a nota "estimado, cotação de R$ 5,67 · US$ …", ocupa de 170 a 220 px dos 301 px da linha, e o nome fica com 28 a 78 px.

Caminho curto do spec-lean: um arquivo, sem porta sem volta, sem `plan.md`. Sem pergunta de produto. Nenhuma regra muda, então nenhum teste do `switch` muda.

Correção: a linha da pessoa passa a quebrar (`wrap` do `Flex`, confirmado em `web/node_modules/antd/es/flex/interface.d.ts:10`, antd 6.7.0). Quando o nome e o valor não cabem juntos, o valor desce para a linha de baixo, alinhado à direita (`marginLeft: "auto"`, `textAlign: "right"`). Quando cabem, a linha fica como antes.

**Settled mid-build:** 2026-12-10 - user, depois do passe: "sim, pode reconstruir a imagem do Compose".
**Review:** sent at 61863d0; aprovado, um achado baixo e opcional, em `review.md`
**Fix pass:** done - nada a corrigir. O achado opcional (em 768 px só a linha com a tag "mais cara" quebra, e a coluna de valores fica irregular) fica para o autor.
