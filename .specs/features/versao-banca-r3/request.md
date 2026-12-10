# Request - versao-banca-r3

Recebido em 2026-12-10, numa sessão do Fable 5.2 (AD-004). Texto do autor, sem alteração. Não veio captura nem imagem com o pedido.

---

> /tlc-spec-lean Plano da R3 da versão da banca, no Fable 5.2 (AD-004). Só plano: nenhum código nem build nesta sessão.
>
> Antes de perguntar qualquer coisa, leia:
> - .specs/STATE.md: as AD-061 a AD-064, a AD-056, a AD-060 e o item 96;
> - .prd/chat-corporativo-com-switch.md (o PRD inteiro, atualizado em 10/12/2026);
> - .specs/features/versao-banca/plan.md, para o formato, as portas e o que a R1 e a R2 já entregaram;
> - .specs/features/perfil-completo/request.md;
> - CLAUDE.md, DESIGN.md e, se existirem na máquina, showcase/INDEX.md e showcase/README.md.
>
> Contexto:
> - O main está em 954a711. O app de pé (porta 8000) é o de 8091229.
> - A tag v1.0 não tem data: o autor avisa (AD-061). A banca é em 15/12/2026 e os ensaios em 13 e 14/12.
> - A R3 não cabe num plano só. Proponha a divisão em rodadas e pergunte ao autor antes de escrever. Sugestão de partida:
>   1. Pessoas: avatar gerado, cor, envio de imagem, edição pelo administrador, troca de setor e de perfil, regra das conversas por setor de origem, cargo, marca de primeiro acesso pendente (AD-062).
>   2. Tempo e dados: séries em Uso e Indicadores, gráfico do registro, ranking por rota e motivo, produto com dados de exemplo aberto à parte (AD-063).
>   3. Vitrines e atalho: botões da entrada, controles "Em breve" da tela de modelos, "Trocar de pessoa" só para quem entrou como administrador (AD-064).
> - A ordem de construção respeita a fila de corte do PRD: o que sai primeiro se constrói por último.
>
> O que o plano tem de resolver, com pergunta ao autor onde o PRD não responde:
> - a porta do envio de imagem: onde o arquivo fica, tipo e tamanho aceitos, quem o vê;
> - como a conversa sabe o setor em que nasceu, e o que acontece com as conversas já gravadas no banco medido;
> - se a troca de pessoa pelo atalho vira evento no registro;
> - como o produto com dados de exemplo é aberto, de onde vêm os dados fictícios e como a marca "dados de exemplo" chega a toda tela, sem tocar o banco medido (AD-056);
> - quais testes existentes mudam (leitura das conversas pelo gestor, atalho de troca de pessoa) e quais são novos;
> - os documentos da banca que cada rodada obriga a atualizar.
>
> Regras:
> - As três rotas, o limite, o que o registro guarda e a frase de segurança não se reabrem. O registro já gravado não é reescrito.
> - Nenhum código, teste, banco ou container é tocado. O data/switch.db não é aberto, nem em modo leitura.
> - Integração externa (SSO, Google, e-mail) é do time de TI: no produto, só os botões, sem ação.
> - Dado de pessoa e imagem em exemplo e teste são sintéticos.
> - Nada versionado cita empresa, cliente ou projeto de terceiros, nem a origem do material de referência (CLAUDE.local.md).
> - Plano de tela traz as seções Design e Sources, com cada componente e prop conferidos nos tipos instalados do front.
> - Uma pergunta por vez, com a recomendação. Grave cada resposta no plan.md no turno em que chegar.
> - Commit em pt-BR, passado pela humanizer, com push no main (AD-040). PR, merge, deploy e tag pedem um sim para aquele ato.
>
> Ao fechar: a linha Approved com as palavras do autor, as AD novas no STATE, um item com o que ficou aberto, e o prompt da sessão de build no Opus 5.5.

---

O pedido anterior do perfil está em `.specs/features/perfil-completo/request.md` e continua valendo como origem dos itens de pessoa.

---

## Pedido do build da R3a

Recebido em 2026-12-10, numa sessão do Opus 5.5 (AD-004). Texto do autor, sem alteração.

> /tlc-spec-lean Build da R3a da versão da banca, no Opus 5.5 (AD-004). O plano está aprovado: construa, não replaneje.
>
> Antes de tocar no código, leia:
> - .specs/STATE.md: as AD-061 a AD-072 e os itens 97 e 98;
> - .specs/features/versao-banca-r3/request.md e plan.md, inteiros (a tabela "Decisões do autor em 10/12/2026" vale para as três rodadas);
> - CLAUDE.md, DESIGN.md e, se existirem na máquina, showcase/INDEX.md e showcase/README.md.
>
> Contexto:
> - O main está em 32faa08. O app de pé na porta 8000 é o de 8091229.
> - Outra sessão constrói a R3b ao mesmo tempo, numa worktree com o branch r3b (AD-072). Não toque nos arquivos novos dela: switch/series.py, switch/exemplo.py, switch/ranking.py, web/src/components/Grafico.tsx, web/src/pages/Ranking.tsx, web/src/theme/chart-theme.ts, nem no serviço switch-exemplo do docker-compose.yml.
> - A banca é em 15/12/2026 e os ensaios em 13 e 14/12.
>
> Como construir:
> - Fatia por fatia, na ordem do plano: S1 vitrines da entrada e de modelos, S2 cargo e primeiro acesso pendente, S3 avatar, cor e nome, S4 atalho só para o administrador com o evento de troca, S5 documentos. Cada fatia vai de ponta a ponta (rota, regra, teste, tela) e tem o próprio commit, com a fatia e os critérios que fecha na mensagem.
> - Cada critério do plano tem um teste que falha se a regra estiver errada. Os três testes que mudam estão na seção "Testes" do plano; nenhum outro teste muda para a suíte passar. Se um quebrar sem estar lá, pare e pergunte.
> - Antes de usar uma prop do antd, confira nos tipos instalados em web/node_modules/antd/es. A seção Sources do plano diz onde cada uma foi conferida.
> - Cada tela é usada no browser, no claro e no escuro, em 1440 px e 390 px: clicar, digitar, enviar e navegar no app rodando. Captura do primeiro paint não conta. Saída do Playwright não entra no git.
> - Depois de cada fatia rodam python -m pytest na raiz e o build e o lint do front. Diga o que rodou e o que só foi lido.
> - O que o autor decidir no meio do caminho vai para a linha "Settled mid-build" do plano, com as palavras dele. Escolha sua que a R3b ou a R3c tenham de seguir vai para o STATE na hora.
>
> Regras:
> - As três rotas, o limite, o que o registro guarda e a frase de segurança não se reabrem. O registro já gravado não é reescrito: a troca de pessoa vai para a tabela person_swaps, sem reconstruir usage_events.
> - O data/switch.db não é aberto, nem em modo leitura. Os testes usam o banco temporário de tests/conftest.py.
> - Não reconstrua a imagem do Compose nem reinicie o container da porta 8000 sem um sim do autor para aquele ato: é isso que leva o esquema novo ao banco medido.
> - SSO, Google e recuperação de senha são só visual, sem ação e sem chamada externa.
> - Dado de pessoa em exemplo e teste é sintético. Segredo não entra no repositório nem no chat; não leia o .env.
> - Nada versionado cita empresa, cliente ou projeto de terceiros, nem a origem do material de referência (CLAUDE.local.md). Antes de cada commit, git status e a busca desses termos no stage.
> - Commit em pt-BR, passado pela humanizer, com push no main (AD-040). PR, merge, deploy e tag pedem um sim para aquele ato.
>
> Ao fechar:
> - a revisão por um subagente novo do Opus 5.5, que recebe request.md, plan.md e o prompt fixo da skill; grave review.md e a linha Review do plano;
> - um passe de correção, com a linha Fix pass antes do commit;
> - um item novo no STATE com o que foi rodado, o que ficou sem verificar e o que ficou aberto;
> - diga ao autor que a R3a fechou, para o branch r3b poder entrar.
