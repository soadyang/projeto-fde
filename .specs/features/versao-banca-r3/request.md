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
