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

**Review:** <escrito quando a revisão for enviada>
**Fix pass:** <escrito quando o passe de correção for feito>
