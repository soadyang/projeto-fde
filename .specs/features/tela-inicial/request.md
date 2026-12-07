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

---

Pedido do autor em 07/12/2026, para o build da S1, como veio:

> /tlc-spec-lean
>
> Construir a S1 de "a tela inicial do colaborador e do gestor" com o tlc-spec-lean. Modelo padrão (Opus 5.5), pela AD-004; se a sessão abriu no modelo forte, avise antes de começar.
>
> Aprovação do plano: aprovado.
> (Se a linha acima estiver apagada ou em branco, apresente o plano e pare. Se estiver escrita, registre-a na linha **Approved**: do plan.md com a data de hoje e as minhas palavras, antes de qualquer código.)
>
> Antes de tudo, leia o .specs/STATE.md (em especial AD-004, AD-033, AD-035, AD-040, AD-041, AD-047 e o item 40 da "Próxima sessão"), o CLAUDE.md, o Gate do DESIGN.md, e o request.md e o plan.md em .specs/features/tela-inicial/. Salve este pedido no request.md, como veio, antes de começar. O main está em c1c7f63, igual ao GitHub.
>
> Escopo desta sessão: só a S1 (critérios 1 a 16), de ponta a ponta.
> - No switch: o módulo switch/inicio.py com o mapa da tela de abertura por perfil e a montagem da resposta; o campo inicio na pessoa de POST /api/entrar, GET /api/sessao, POST /api/trocar e GET /api/elenco; a rota GET /api/inicio com conta, turnos e vazio (setor fica para a S2).
> - Testes em tests/test_inicio.py, cada critério de 1 e de 5 a 8 com os exemplos do plano, inclusive os casos fortes: o elenco pedido pelo administrador traz "inicio" na linha da Ana; 1.999 de 2.500 dá 79% e "normal"; limite 0 sem gasto dá "bloqueio".
> - No front: web/src/pages/Inicio.tsx, o item "Início" no menu do colaborador e do gestor, e App e Shell abrindo em pessoa.inicio.
> As portas 1 e 2 do plano viram AD no STATE.md nesta fatia. A S2 (critérios 17 a 28) fica para a sessão seguinte.
>
> Restrições:
> - A regra das rotas, do limite, do registro e da frase de segurança não se reabre. switch/router.py, switch/limits.py, switch/usage.py, switch/conversa.py e switch/store.py ficam fora do diff (critério 15). Se algum teste existente quebrar, pare e me pergunte.
> - Não faça pergunta paga a modelo. Use o switch real noutra porta, com banco descartável e gateway falso; não toque em data/switch.db, no Compose nem na porta 8000 (premissa A7).
> - Confira cada prop do antd nos tipos instalados em web/node_modules/antd/es antes de usar. Nenhum par de cor novo é esperado; se entrar um, ele vai para o DESIGN.md e para tests/test_design_tokens.py.
> - Decisão de produto que o plano não cobre: pare e pergunte, com a sua recomendação e o motivo (AD-004).
>
> A fatia fecha com python -m pytest passando, tsc -b e o build do web/ passando (o web/ não tem lint configurado), e a tela usada no browser como o critério 16 pede: entrar como Ana e cair em "Início"; trocar para o administrador e cair em "Indicadores"; trocar para a Helena e cair em "Início"; os estados normal, aviso, bloqueio, sem limite e sem turnos; "Abrir o chat"; o erro com "Tentar de novo"; #/inicio digitado pelo administrador; 1440 e 390 px, claro e escuro; e o Gate do DESIGN.md. Confira que "Início", a faixa do chat e "Uso" batem entre si depois de um turno na rota forte (critério 14).
>
> Escreva a linha **Build:** da S1 no plan.md e o item da S1 na "Próxima sessão" do STATE.md. Diga o que foi rodado e o que só foi lido. Commit e push da fatia seguem a AD-040, com a mensagem em pt-BR passada pela humanizer e a procura dos nomes da origem no stage. Não rode o revisor: ele entra depois da S2, num subagente novo no Fable 5.2. Nada de tag, pull request ou deploy sem um sim para aquele ato.
>
> Se o contexto apertar, pare num ponto em que os testes passam e registre no plan.md e no STATE.md onde parou.
>
> Ao terminar, diga os próximos passos: o que depende de mim, o que vem em seguida e em qual modelo.

---

Pedido do autor em 07/12/2026, para o build da S2, como veio:

> /tlc-spec-lean
>
> Construir a S2 de "a tela inicial do colaborador e do gestor" com o tlc-spec-lean. Modelo padrão (Opus 5.5), pela AD-004; se a sessão abriu no modelo forte, avise antes de começar.
>
> O plano já está aprovado (linha **Approved**: do plan.md, 07/12/2026). A S1 está no commit e21fee2, igual ao GitHub.
>
> Antes de tudo, leia o .specs/STATE.md (em especial AD-004, AD-033, AD-035, AD-040, AD-041, AD-047, AD-048, AD-049 e o item 41 da "Próxima sessão"), o CLAUDE.md, o Gate do DESIGN.md, e o request.md e o plan.md em .specs/features/tela-inicial/ (inclusive as linhas **Settled mid-build:** e **Build:** da S1). Salve este pedido no request.md, como veio, antes de começar.
>
> Escopo desta sessão: só a S2 (critérios 17 a 28), de ponta a ponta.
> - No switch: em switch/inicio.py, o bloco `setor` do gestor no formato da porta 2 (AD-049): nome, slug, teto, distribuido, reserva e aviso_teto iguais a sectors[0] de GET /api/uso do mesmo gestor; e os grupos acima_80, bloqueados, sem_limite e em_dia, cada pessoa do setor (colaboradores e o próprio gestor) num grupo só, pela rota forte contra o limite com o bônus, com a ordem do critério 19. Para o colaborador, `setor` continua null. Nenhum número é calculado de novo: tudo sai de report e da linha de cada pessoa que "Uso" já mostra.
> - Testes em tests/test_inicio.py, cada critério de 17 a 20 com os exemplos do plano, inclusive os casos fortes: 1.999 de 2.500 cai em em_dia; 3.000 de 2.500 aparece só em bloqueados; limite 0 sem gasto cai em bloqueados; Ana bloqueada que recebe bônus de 1.000 vai para em_dia (71%); a Carla, do Jurídico, a 100% não aparece para a Helena; dez turnos simples não mudam o grupo; empate de percentual e sem_limite por nome.
> - O teste da S1 test_colaborador_and_gestor_200_and_nothing_written afirma `setor` null também para a Helena e a Lúcia. Essa afirmação era da S1 e muda com o critério 17: ajuste só a parte do gestor e registre no **Build:** da S2. (Se preferir que a sessão pare e pergunte, apague esta linha.)
> - No front: em web/src/pages/Inicio.tsx, o bloco da reserva (o cartão amarelo no escuro para o gestor; o limite dele passa a cartão comum), as listas "Passaram de 80%" e "Bloqueados" com o vazio de cada uma, "Sem limite definido" só quando houver alguém, a linha do gestor marcada "você", a frase de aviso_teto no lugar da reserva, e o botão "Ir para Limites" só para o gestor. O tipo Inicio de web/src/api.ts passa a aceitar o setor.
>
> Restrições:
> - A regra das rotas, do limite, do registro e da frase de segurança não se reabre. switch/router.py, switch/limits.py, switch/usage.py, switch/conversa.py e switch/store.py ficam fora do diff. Se algum teste existente quebrar, fora o citado acima, pare e me pergunte.
> - Não faça pergunta paga a modelo. Use o switch real noutra porta, com banco descartável e gateway falso; não toque em data/switch.db, no Compose nem na porta 8000 (premissa A7).
> - Confira cada prop do antd nos tipos instalados em web/node_modules/antd/es antes de usar (para as listas, a recomendação do plano é Flex com linhas próprias, sem List). Nenhum par de cor novo é esperado; se entrar um, ele vai para o DESIGN.md e para tests/test_design_tokens.py.
> - Arquivos de web/src e do .specs podem estar com CRLF só na cópia de trabalho (o índice é LF). Não troque o final de linha de um arquivo no diff.
> - Decisão de produto que o plano não cobre: pare e pergunte, com a sua recomendação e o motivo (AD-004).
>
> A fatia fecha com python -m pytest passando, tsc -b e o build do web/ passando (o web/ não tem lint configurado), e a tela usada no browser como o critério 28 pede: a Helena com alguém acima de 80%, alguém bloqueado e alguém sem limite; os grupos vazios; o setor sem teto; a Lúcia só com a linha dela; um bônus dado em "Limites" tirando a pessoa de "Bloqueados"; "Ir para Limites"; 1440 e 390 px, claro e escuro; e o Gate do DESIGN.md. Confira que "Início", "Limites" e "Uso" mostram a mesma reserva depois de um limite ou bônus gravado (critério 27), e que a tela da Ana da S1 continua como estava.
>
> Escreva a linha **Build:** da S2 no plan.md e o item da S2 na "Próxima sessão" do STATE.md. Diga o que foi rodado e o que só foi lido. Commit e push da fatia seguem a AD-040, com a mensagem em pt-BR passada pela humanizer e a procura dos nomes da origem no stage. Não rode o revisor nesta sessão: ele entra depois, numa sessão com o Fable 5.2, num subagente novo sobre a feature inteira. Nada de tag, pull request ou deploy sem um sim para aquele ato.
>
> Se o contexto apertar, pare num ponto em que os testes passam e registre no plan.md e no STATE.md onde parou.
>
> Ao terminar, diga os próximos passos: o que depende de mim, o que vem em seguida e em qual modelo.
