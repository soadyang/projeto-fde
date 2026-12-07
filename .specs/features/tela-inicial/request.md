# Request

Pedido do autor em 07/12/2026, como veio:

> /tlc-spec-lean
>
> Plano curto do próximo item da fila: a tela inicial do colaborador e do gestor (PRD:34, PRD:117, critério J04 da baseline). Rode no modelo forte (Fable 5.2), pela AD-004: é plano, não execução. Se a sessão abriu no Opus 5.5, avise antes de começar.
>
> Antes de tudo, leia o .specs/STATE.md (em especial AD-004, AD-029, AD-035, AD-040 e o item 39 da "Próxima sessão"), o CLAUDE.md, o PRD em .prd/chat-corporativo-com-switch.md, o Gate do DESIGN.md e o relatório .specs/evaluations/p0-p1-prd-inteiro-20261207T212016Z.md (seção "Lacunas contra o PRD"). O main está em 6f1b82e, igual ao GitHub, com a árvore limpa.
>
> Decisões do autor em 07/12/2026, a registrar no STATE.md como AD nova antes do plano:
> - A fila segue de trás para frente na ordem de saída do PRD (PRD:73): tela inicial do colaborador e do gestor, cadastro de pessoas, pesquisa, "Como funciona", tela de modelos, vitrine. O que não estiver funcionando em 12/12 sai para Out pela regra de corte (PRD:75), começando pela vitrine.
> - O "Uso de preparação" (PRD:68) e a decisão do banco da demo (item 28 (c)) ficam para depois das telas da fila, perto da tag.
> - A frase de segurança fica como está: botão "Segurança" no chat e fixa no rodapé de "Uso".
>
> O que o plano entrega: request.md e plan.md em .specs/features/tela-inicial/, com o levantamento do que o switch já devolve (GET /api/uso, GET /api/conta) contra o que a tela pede. O colaborador vê o limite e os turnos por rota. O gestor vê a reserva, quem passou de 80% e quem está bloqueado. O administrador continua abrindo em Indicadores. Como é feature com tela, o plano traz as seções Design e Sources. Inclua um critério com teste para a tela em que cada perfil abre (J04.T1 da baseline está sem teste).
>
> Restrições:
> - Não construa nada nesta sessão. O build é noutra sessão, no Opus 5.5, depois da minha aprovação por escrito.
> - Não faça pergunta paga a modelo. Não toque em data/switch.db, no Compose nem na porta 8000.
> - A regra das rotas, do limite, do registro e da frase de segurança não se reabre.
> - Toda pergunta para mim vem com a sua recomendação e o motivo (AD-004).
> - Diga no plano quanto do prazo até 12/12 esta feature consome e o que isso deixa para os outros cinco itens.
>
> Saída: request.md, plan.md, a AD nova e um item novo na "Próxima sessão" do STATE.md. Commit e push seguem a AD-040, com a mensagem em pt-BR passada pela humanizer e a procura dos nomes da origem no stage. Nada de tag, pull request ou deploy sem um sim para aquele ato.
>
> Ao terminar, diga os próximos passos: o que depende de mim, o que vem em seguida e em qual modelo.

Capturas que vieram com o pedido: nenhuma.
