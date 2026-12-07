# Request

Pedido do autor em 07/12/2026, como veio:

> Escrever o plano curto de "o simulador de retorno", o próximo item da fila do PRD lida de trás para frente (.prd/chat-corporativo-com-switch.md:73), com o tlc-spec-lean. Modelo forte (Fable 5.2), pela AD-004; se a sessão abriu no modelo padrão, avise antes de começar.
>
> Antes de tudo, leia o .specs/STATE.md (em especial AD-004, AD-012, AD-040 e o item 34 da "Próxima sessão"), o CLAUDE.md e o PRD: o número da aposta e o que ele não cobre (:17-19), o simulador (:42), o ponto de empate (:65), a regra de corte (:72-73), o Out sobre a economia dos 200 colaboradores (:104) e as linhas da Journey do simulador e do ponto de empate (:122, :162). O main está em a47d06f, igual ao GitHub. O Compose está de pé com os modelos de verdade; não faça pergunta paga sem dizer antes quantas e o custo.
>
> O plano sai com request.md e plan.md em .specs/features/simulador-retorno/, com o levantamento do que o switch e o web/ já têm para o custo por turno medido, o ponto de empate e o painel de indicadores, fatias verticais, portas sem volta e perguntas com resposta recomendada. Não escreva código e não aprove o plano por mim. Commit e push do plano seguem a AD-040.

Capturas que vieram com o pedido: nenhuma.

# Pedido do build da S1

Recebido em 2026-12-07, numa sessão nova. Texto do usuário, sem alteração. Nenhuma captura veio junto.

---

Construir a S1 de "o simulador de retorno" com o tlc-spec-lean. Modelo padrão (Opus 5.5), pela AD-004; se a sessão abriu no modelo forte, avise antes de começar.

Antes de tudo, leia o .specs/STATE.md (em especial AD-004, AD-012, AD-036, AD-040 e o item 35 da "Próxima sessão"), o CLAUDE.md, e o request.md e o plan.md em .specs/features/simulador-retorno/. O plano está aprovado desde 07/12/2026. O main está em efb83e2, igual ao GitHub.

Escopo desta sessão: só a S1 (critérios 1 a 22), de ponta a ponta: o módulo switch.simulador, a rota GET /api/simulador com os testes, e a tela web/src/pages/Simulador.tsx com o item de menu. A porta 1 (o formato da resposta da rota) vira AD no STATE.md nesta fatia. A S2 (critérios 23 a 29) fica para a sessão seguinte.

O build não chama modelo: não faça pergunta paga. Use um banco descartável noutra porta; não toque em data/switch.db nem no Compose (premissa A8).

A fatia fecha com python -m pytest passando, o build e o lint do web/ passando, e a tela usada no browser (digitar, trocar cenário, erro, 390 px, claro e escuro), como o plano pede. Diga o que foi rodado e o que só foi lido. Commit e push da fatia seguem a AD-040. Não rode o revisor ainda: ele entra depois da S2, no modelo forte.

Se o contexto apertar, pare num ponto em que os testes passam e registre no plan.md e no STATE.md onde parou.
