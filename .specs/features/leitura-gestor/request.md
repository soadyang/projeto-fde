# Request

Recebido em 2026-12-03. Texto do usuário, sem alteração. Nenhuma captura veio junto.

---

Plano curto da leitura das conversas pelo gestor, com o tlc-spec-lean. Nesta sessão, só o plano, sem código.

Antes de tudo, leia .specs/STATE.md inteiro (em especial AD-004, AD-022, AD-034, AD-039 e o item 12 da "Próxima sessão"), o PRD em .prd/chat-corporativo-com-switch.md e o DESIGN.md. A economia estimada está fechada nos commits 70419b8 e 2673efd.

[Sua resposta sobre o critério 12 da economia estimada, se já tiver: "reescrever como recomendado" ou outra.]
[Push: "pode enviar 70419b8 e 2673efd" ou "ainda não".]

Restrições: a regra das rotas, do limite, do registro e da frase de segurança não se reabre. O Compose desta pasta não sobe aqui; no build, o switch real sobe noutra porta com um gateway falso. Pare com o plano escrito e espere a minha aprovação.

---

Nota da sessão (não é texto do usuário): as duas linhas entre colchetes chegaram como estavam no modelo do pedido, sem resposta preenchida. Elas não foram lidas como resposta: o critério 12 da economia estimada continua sem decisão, e nenhum push foi autorizado.

---

# Pedido da revisão do plano

Recebido em 2026-12-03, numa sessão nova. Texto do usuário, sem alteração. Nenhuma captura veio junto.

---

Revisão do plano da leitura das conversas pelo gestor, com o tlc-spec-lean. Nesta sessão, só a revisão do plano, sem código.

Antes de tudo, leia .specs/STATE.md inteiro (em especial AD-004, AD-022, AD-034, AD-037, AD-039 e o item 13 da "Próxima sessão"), o PRD em .prd/chat-corporativo-com-switch.md, o DESIGN.md e os arquivos da rodada: .specs/features/leitura-gestor/request.md e plan.md. Como referência do que o chat já entrega, .specs/features/nucleo-chat/plan.md. O main está em fe79f99, igual ao GitHub.

O plano foi escrito e aprovado numa sessão com o modelo de desenvolvimento, contra a AD-004 (2). Esta sessão é a revisão com o modelo forte, como foi feita na economia estimada (item 10 do STATE).

O que conferir:
1. Cada arquivo:linha do Levantamento, do Shape, do Design e do Sources contra o código atual. Diga o que foi rodado e o que só foi lido.
2. Cada frase do request.md e cada linha do PRD sobre a leitura pelo gestor (Boundary, Out, Journey e Open question 1) caem num critério, num Out of scope ou numa pergunta.
3. Os critérios: um requisito cada, valor concreto, um teste imaginável, a regra numa camada que python -m pytest alcança.
4. As duas portas (rotas e campos da leitura; campo aviso em GET /api/conversas) e as alternativas recusadas.
5. As premissas A1 a A4, ainda sem confirmação.
6. O prazo: revisão em 08/12, tag em 12/12.

P1 a P4 já foram respondidas ("P1 a P4: recomendado") e não se reabrem. Toda pergunta nova de produto vem com a sua recomendação e o motivo (AD-004).

Restrições: a regra das rotas, do limite, do registro e da frase de segurança não se reabre. O Compose desta pasta não sobe aqui; no build, o switch real sobe noutra porta com um gateway falso.

Se a revisão mudar o plano, rode o validate_plan.py, registre a revisão no plan.md e no STATE, e pare: o plano volta para a minha aprovação por escrito. Se não mudar nada, diga isso e indique o próximo passo e o modelo dele.
