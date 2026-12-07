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

# Pedido do build da S2

Recebido em 2026-12-07, numa sessão nova. Texto do usuário, sem alteração. Nenhuma captura veio junto. Registrado depois do build da S2 (commit `f40e691`), no pedido da revisão: o build não o salvou aqui antes de começar.

---

Construir a S2 de "o simulador de retorno" com o tlc-spec-lean. Modelo padrão (Opus 5.5), pela AD-004; se a sessão abriu no modelo forte, avise antes de começar.

Antes de tudo, leia o .specs/STATE.md (em especial AD-004, AD-025, AD-036, AD-040, AD-046 e o item 36 da "Próxima sessão"), o CLAUDE.md, o Gate do DESIGN.md, e o request.md e o plan.md em .specs/features/simulador-retorno/, com a linha **Build:** da S1. O plano está aprovado desde 07/12/2026. O main está em 34ec517, igual ao GitHub.

Escopo desta sessão: só a S2 (critérios 23 a 29), de ponta a ponta. No switch: load_medicao passa a ler o custo por token dos cenários forte, simples e mistura (breakeven.scenarios[].cost_per_token), sem mudar switch.indicators.build nem GET /api/indicadores; switch.simulador chama switch.breakeven.breakeven com a licença informada e preenche empate (ponto e faixa, com tokens_mes, turnos_mes e perguntas_dia) e resultado.situacao e resultado.frase. Na tela, o bloco "Ponto de empate" em web/src/pages/Simulador.tsx, com a situação como Tag com ícone além da cor. O formato segue a porta 1 do plano e a AD-046; o que a S2 acrescentar entra na AD-046 e em Landing.

Testes: cada critério de 23 a 26 com os exemplos do plano, inclusive o caso forte da licença 30 conferido contra medicoes/20261130T081633329158.md:432-434, a passagem de 96 para 97 perguntas por dia e o cenário sem custo por token. tests/test_indicadores.py e tests/test_medicao.py passam sem mudança; se algum teste existente quebrar, pare e me pergunte. Verde e vermelho só na situação (AD-025); se entrar par de cor novo, ele vai para tests/test_design_tokens.py. Confira cada prop do antd nos tipos instalados em web/node_modules/antd/es antes de usar.

O build não chama modelo: não faça pergunta paga. Use bancos descartáveis noutra porta, como na S1; não toque em data/switch.db nem no Compose (premissa A8).

A fatia fecha com python -m pytest passando, tsc -b e o build do web/ passando (o web/ não tem lint configurado), e a tela usada no browser como o critério 29 pede: licença 20 e 30 conferidas contra o relatório, 96 e 97 perguntas digitadas com a situação mudando, o cenário inicial com "abaixo", o sem medição, 1440 e 390 px, claro e escuro, e o Gate do DESIGN.md. Escreva a linha **Build:** da S2 no plan.md e o item da S2 na "Próxima sessão" do STATE.md. Diga o que foi rodado e o que só foi lido. Commit e push da fatia seguem a AD-040. Não rode o revisor: ele entra depois, numa sessão no modelo forte, sobre a feature inteira.

Restrições: a regra das rotas, do limite, do registro e da frase de segurança não se reabre. switch/router.py, switch/limits.py, switch/medicao.py e switch/breakeven.py ficam fora do diff. Sem @ant-design/charts (P6). Decisão de produto que o plano não cobre: pare e pergunte, com a sua recomendação e o motivo (AD-004).

Se o contexto apertar, pare num ponto em que os testes passam e registre no plan.md e no STATE.md onde parou.

Ao terminar, diga os próximos passos: o revisor do spec-lean sobre a feature inteira, num subagente novo no Fable 5.2, e o passe de correção no Opus 5.5.

# Pedido da revisão

Recebido em 2026-12-07, na mesma sessão do build da S2 (modelo padrão, Opus 5.5). Texto do usuário, sem alteração:

> rode o revisor do spec-lean sobre a feature inteira no Fable 5.2 subagent
