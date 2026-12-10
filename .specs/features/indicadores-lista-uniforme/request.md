# Pedido

2026-12-10 - user: "pode deixar a lista uniforme em 768 px"

Contexto: item 91 do `.specs/STATE.md` e o achado opcional de `.specs/features/indicadores-nomes-390/review.md`. Depois de `61863d0`, cada linha da lista do custo por pessoa em "Indicadores" decide sozinha se quebra. Em 768 px, só a linha da pessoa mais cara, a que tem a tag "mais cara", desce o valor; as outras ficam com nome e valor lado a lado.

Caminho curto do spec-lean: um arquivo (`web/src/pages/Indicadores.tsx`), sem porta sem volta, sem `plan.md`. Sem pergunta de produto. Nenhuma regra muda, então nenhum teste do `switch` muda.

Correção: o arranjo é decidido pela largura da lista. Se uma linha não cabe com nome e valor lado a lado, o valor desce em todas (`flexBasis: "100%"` no bloco do valor). Se todas cabem, a lista fica como antes. A medida é refeita quando a lista ou o conteúdo das linhas muda de tamanho (`ResizeObserver`), e o `ref` vai no `Flex` do antd, que repassa `ref` (`web/node_modules/antd/es/flex/index.d.ts`, `React.RefAttributes<HTMLElement>`, antd 6.7.0).

**Review:** sent at the commit "Indicadores: a lista do custo por pessoa com um só arranjo em cada largura"
**Fix pass:** pending
