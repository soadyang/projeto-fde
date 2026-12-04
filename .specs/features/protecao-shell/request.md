# Request

Recebido em 2026-12-04. Texto do usuário, sem alteração. Nenhuma captura veio junto.

---

pode fazer a proteção geral no Shell

---

Nota da sessão (não é texto do usuário): o pedido responde à sugestão dada ao autor no fim da rodada `uso-em-branco` e ao que o item 21 da "Próxima sessão" do `.specs/STATE.md` deixou aberto. Uma tela que recebe uma resposta 200 num formato que ela não consegue desenhar quebra fora de qualquer bloco de erro, e o app inteiro some (a raiz desmonta); o revisor da `uso-em-branco` mediu isso em "Uso" com o corpo `null`, `{}` ou sem `month`. A API de verdade não devolve esses formatos. Mudança de dois arquivos (`web/src/components/Shell.tsx` e `web/src/pages/Uso.tsx`, que passa a exportar o `BlockBoundary`), sem porta sem volta: não há `plan.md`, e este arquivo é a spec da revisão. Nenhuma decisão de produto ficou aberta.

1. Quando a tela aberta quebra ao desenhar, o `Shell` mostra no lugar dela o erro que os blocos já usam ("Não foi possível carregar.", com "Tentar de novo"), e o menu e o cabeçalho continuam de pé: o app não fica em branco. Vale para toda tela do menu (Indicadores, Chat, Conversas da equipe, Limites, Uso) e para os três perfis.
2. "Tentar de novo" monta a tela de novo, que pede os dados outra vez; com a resposta boa, a tela volta inteira.
3. Ir para outra tela pelo menu tira o erro: a outra tela abre normalmente.
4. O erro que já fica num bloco (a resposta 500, ou um bloco que quebra dentro do limite dele) continua no bloco, como está; a proteção do `Shell` só aparece quando nada mais segurou a falha.
5. Com as respostas boas, as telas ficam como estão.

**Review:** sent at 5b3f777
**Fix pass:** done - o revisor deu os cinco itens do pedido como feitos, sem falha, com dois achados pequenos que não são de comportamento (`review.md`). Nenhum código mudou no passe. Achado 1, não mudou: nenhuma das cinco regras tem teste automático, porque o `web/` não tem executor de teste; o defeito foi reproduzido no browser antes da correção, pelo build e pelo revisor. Achado 2, corrigido: item 22 do `STATE.md`. O revisor conferiu por conta própria: o app em branco no build de `5cc9122` nas cinco telas e nunca no HEAD; 44 rodadas do erro no lugar da tela, com "Tentar de novo" e a outra tela pelo menu; o 500 de cada pedido continuando no bloco dele; e as telas com a resposta boa iguais byte a byte ao build anterior, em 36 casos. **Sem verificar:** um 500 ao clicar numa conversa; em 390 px, a lista de conversas do chat em 500 não mostra alerta na tela de chegada, porque a lista fica na gaveta fechada (o revisor não comparou com o build anterior). Observado, sem mudança: o erro do `Shell` não diz qual tela falhou; clicar no item do menu da mesma tela com o erro à vista não faz nada; quando o chat quebra depois de montado, o rascunho digitado se perde ao tentar de novo (inferido pelo revisor, não rodado).
