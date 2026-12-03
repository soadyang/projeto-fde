# Request

Recebido em 2026-12-03. Texto do usuário, sem alteração. Nenhuma captura veio junto.

---

Feature a construir: o núcleo do Chat corporativo com switch. Use o tlc-spec-lean.

Antes de tudo, leia .specs/STATE.md inteiro (em especial AD-014, AD-022, AD-026 e AD-029 e a seção "Próxima sessão"), o PRD em .prd/chat-corporativo-com-switch.md e o DESIGN.md.

Nesta sessão eu quero só o plano, sem código:

1. Levantamento. Uma tabela com cada estado da jornada do PRD que pertence ao núcleo, o que o switch já entrega para ele hoje (arquivo:linha, conferido no código, não inferido) e o que falta em API, banco e tela. Diga o que foi rodado e o que só foi lido.

2. O plan.md do núcleo em .specs/features/, com request.md junto. O núcleo é: entrada com senha e atalho de troca de pessoa na demo, chat individual nas três rotas com conversas separadas, rota visível antes da resposta, limite na rota forte, uso, e painel de indicadores com as metas do PRD.

3. Fatias verticais: cada uma traz a mudança no switch, o teste e a tela, e termina usada no browser. O atalho "### Task:" em switch/api.py entra na fatia do chat. Os evals (E11, E16, E21 e E22 não batem com o roteador) entram na fatia dos indicadores.

4. Como o plano tem tela, inclua as seções "## Design" e "## Sources" que o CLAUDE.md pede, com as props do antd conferidas nos tipos instalados ou no MCP antd.

5. Liste as portas sem volta e as perguntas de produto que o PRD não responde, cada uma com a sua recomendação e o motivo.

Restrições: a regra das rotas, do limite, do registro e da frase de segurança não se reabre. Os itens da fila da regra de corte ficam fora deste plano. Revisão em 08/12 e tag v1.0 em 12/12: se o núcleo não couber até 08/12, diga onde cortar.

Pare quando o plano estiver escrito e espere a minha aprovação por escrito antes de construir.
