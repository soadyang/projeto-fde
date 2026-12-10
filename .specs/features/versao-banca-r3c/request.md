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
