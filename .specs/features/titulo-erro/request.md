# Request

Recebido em 2026-12-04. Texto do usuário, sem alteração. Nenhuma captura veio junto.

---

pode encurtar o título do erro

---

Nota da sessão (não é texto do usuário): o pedido responde ao que ficou aberto no item 19 da "Próxima sessão" do `.specs/STATE.md`. O título do erro por bloco (`BlockError`, `web/src/pages/Uso.tsx`) é "Não foi possível carregar. Tentar de novo" e repete o rótulo do botão "Tentar de novo", que fica no mesmo bloco. A recomendação dada ao autor, e aceita com esta frase, foi encurtar para "Não foi possível carregar.". Mudança de um arquivo, sem porta sem volta: não há `plan.md`, e este arquivo é a spec da revisão.

1. O título do erro por bloco passa a ser "Não foi possível carregar.", em todas as telas que usam o `BlockError`.
2. O botão continua "Tentar de novo" e faz o mesmo. A descrição do erro (a mensagem que vem da API ou da falha de conexão) não muda.
3. O critério 20 do plano do núcleo (`.specs/features/nucleo-chat/plan.md:212`) citava a frase antiga; a troca fica registrada como decisão no `STATE.md` (AD-043).

**Review:** <escrito quando a revisão for enviada>
**Fix pass:** <escrito quando o passe de correção for feito>
