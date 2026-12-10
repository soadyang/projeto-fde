# Request - versao-banca-r3c

Recebido em 2026-12-10, numa sessão do Fable 5.2 (AD-004). O pedido inteiro, sem alteração, está em `.specs/features/versao-banca-r3/request.md`. Esta rodada nasceu da resposta 1 do autor ("3 rodadas pela fila (Recomendado)") e da resposta 2 ("Os três planos agora (Recomendado)"), gravadas em `.specs/features/versao-banca-r3/plan.md`. O pedido anterior do perfil está em `.specs/features/perfil-completo/request.md`. Não veio captura nem imagem com o pedido.

As frases do pedido que esta rodada carrega, nas palavras do autor:

> 1. Pessoas: avatar gerado, cor, envio de imagem, edição pelo administrador, troca de setor e de perfil, regra das conversas por setor de origem, cargo, marca de primeiro acesso pendente (AD-062).

Desta linha, ficam aqui o envio de imagem, a troca de setor e de perfil e a regra das conversas por setor de origem. O resto está na R3a.

> - a porta do envio de imagem: onde o arquivo fica, tipo e tamanho aceitos, quem o vê;
> - como a conversa sabe o setor em que nasceu, e o que acontece com as conversas já gravadas no banco medido;
> - quais testes existentes mudam (leitura das conversas pelo gestor, atalho de troca de pessoa) e quais são novos;
> - os documentos da banca que cada rodada obriga a atualizar.

> - As três rotas, o limite, o que o registro guarda e a frase de segurança não se reabrem. O registro já gravado não é reescrito.
> - Nenhum código, teste, banco ou container é tocado. O data/switch.db não é aberto, nem em modo leitura.
> - Dado de pessoa e imagem em exemplo e teste são sintéticos.
> - Nada versionado cita empresa, cliente ou projeto de terceiros, nem a origem do material de referência (CLAUDE.local.md).
> - Plano de tela traz as seções Design e Sources, com cada componente e prop conferidos nos tipos instalados do front.
> - Commit em pt-BR, passado pela humanizer, com push no main (AD-040). PR, merge, deploy e tag pedem um sim para aquele ato.

As respostas do autor que valem para esta rodada são as de número 9, 11, 17, 18, 19 e 20 da tabela "Decisões do autor em 10/12/2026" de `.specs/features/versao-banca-r3/plan.md`.

## Pedido de build, 10/12/2026

Recebido numa sessão do Opus 5.5 (AD-004), sem alteração:

> Build da R3c da versão da banca, no Opus 5.5 (AD-004). O plano está aprovado: construa, não replaneje.
>
> Só comece se a R3a e a R3b estiverem fechadas e no main: confira no .specs/STATE.md e no git log. Se uma não estiver, pare e diga.
>
> Contexto:
> - O main está em e6c6560, com a R3a e a R3b. O app da porta 8000 ainda é o de antes da R3a, e a imagem do Compose não foi reconstruída. O serviço switch-exemplo não foi subido.
> - Trabalhe na pasta principal do repositório, no main. A worktree chat-switch-r3b ficou no branch antigo: não use nem altere.
> - A banca é em 15/12/2026 e os ensaios em 13 e 14/12.
>
> Antes de tocar no código, leia:
> - .specs/STATE.md: as AD-061 a AD-072 e os itens 99 e 100 (fechamento da R3a e da R3b);
> - .specs/features/versao-banca-r3c/request.md e plan.md, inteiros;
> - a tabela "Decisões do autor em 10/12/2026" em .specs/features/versao-banca-r3/plan.md (respostas 17 a 20);
> - os review.md da R3a e da R3b, e a linha "Settled mid-build" dos dois planos, pelo que ficou aberto e pelo que o autor decidiu no meio do build;
> - CLAUDE.md, DESIGN.md e, se existirem, showcase/INDEX.md e showcase/README.md.
>
> Como construir:
> - Antes da S1, um conserto à parte, com commit próprio: durante uma troca de pessoa a página do chat fica 40 px mais alta que a janela, no medido e no exemplo, por causa da faixa "Você entrou como…" (item 100 do STATE). Reproduza no browser, corrija, e confira em 1440 e 390 px, claro e escuro, nos dois produtos. Um subagente novo revisa esse conserto junto com a revisão da R3c.
> - Depois, fatia por fatia, na ordem do plano: S1 mudar de setor, S2 conversas no setor de origem, S3 mudar de perfil, S4 envio de imagem, S5 documentos. Cada fatia vai de ponta a ponta (rota, regra, teste, tela) e tem o próprio commit no main, com a fatia e os critérios que fecha na mensagem.
> - Os testes que mudam estão na tabela do plano: quatro em tests/test_equipe.py, um em tests/test_pessoas.py, a soma em tests/test_usage.py e os de formato de chave. Cada um muda junto com a regra que prova, na mesma fatia. Nenhum outro muda para a suíte passar: se quebrar, pare e pergunte.
> - O preenchimento de conversations.author_role roda uma vez na subida e é a única escrita em linha antiga. Ele tem teste com banco temporário que prova que a segunda subida não reescreve.
> - Um gestor ativo por setor vale em tudo (criar, editar, reativar), dentro da transação.
> - A imagem aceita PNG, JPEG e WebP pelos bytes iniciais, até 1.048.576 bytes, com 413 para tamanho e 422 para tipo. É servida só a quem tem sessão, com nosniff. As imagens de teste são sintéticas, geradas no próprio teste.
> - No produto de exemplo vale o que a R3b fixou: só leitura. Mudar setor, mudar perfil e enviar imagem respondem 403 "Dados de exemplo: só leitura.", com o controle desativado e essa frase à vista na tela, e cada recusa tem teste. O gerador do exemplo não muda.
> - Fila de corte: se o prazo apertar, a S4 (imagem) sai primeiro. Cortar é decisão do autor: pare e pergunte, e registre no STATE.
> - Antes de usar uma prop do antd, confira nos tipos instalados em web/node_modules/antd/es. A seção Sources do plano diz onde cada uma foi conferida.
> - Cada tela é usada no browser, no claro e no escuro, em 1440 px e 390 px: clicar, digitar, enviar e navegar no app rodando, sobre banco temporário e em porta que não seja a 8000 nem a 8001. Captura do primeiro paint não conta. Saída do Playwright não entra no git.
> - Uso, Registros, Pessoas e Ranking têm de bater entre si depois de uma mudança de setor.
> - Depois de cada fatia rodam python -m pytest na raiz e o typecheck e o build do front (o web/ não tem script de lint). Diga o que rodou e o que só foi lido.
> - O que o autor decidir no meio do caminho vai para a linha "Settled mid-build" do plano, com as palavras dele. Escolha sua que uma feature seguinte tenha de seguir vai para o STATE na hora.
>
> Regras:
> - As três rotas, o limite, o que o registro guarda e a frase de segurança não se reabrem. O registro já gravado não é reescrito.
> - O data/switch.db não é aberto, nem em modo leitura. Os testes usam o banco temporário de tests/conftest.py.
> - Não reconstrua a imagem do Compose, não reinicie o container da porta 8000 e não suba o switch-exemplo sem um sim do autor para aquele ato: é a imagem nova que roda o preenchimento no banco medido.
> - Dado de pessoa e imagem são sintéticos. Segredo não entra no repositório nem no chat; não leia o .env.
> - Nada versionado cita empresa, cliente ou projeto de terceiros, nem a origem do material de referência (CLAUDE.local.md). Antes de cada commit, git status e a busca desses termos no stage.
> - Commit em pt-BR, passado pela humanizer, com push no main (AD-040). PR, merge, deploy e tag pedem um sim para aquele ato.
>
> Ao fechar:
> - a revisão por um subagente novo do Opus 5.5, que recebe request.md, plan.md e o prompt fixo da skill, e olha também o conserto dos 40 px; grave review.md e a linha Review do plano;
> - um passe de correção, com a linha Fix pass antes do commit;
> - um item novo no STATE com o que foi rodado, o que ficou sem verificar e o que ficou aberto, incluindo as pendências que seguem do item 99 (CHANGELOG com a data da v1.0, cores do avatar, roteiro do ensaio) e os dois atos que esperam o sim do autor (imagem do Compose e switch-exemplo);
> - a tag v1.0 segue sem data (AD-061).
