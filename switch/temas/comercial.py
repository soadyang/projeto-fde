from switch.temas import Tema

TEMAS: tuple[Tema, ...] = (
    Tema(
        nome="Descontos e alçadas",
        aberturas=(
            (
                "Até quanto de desconto eu posso dar sozinho numa venda do produto A?",
                "O vendedor fecha até 5% sem pedir a ninguém. De 5% a 10% precisa do aval do coordenador, e acima de 10% a decisão sobe para o gestor do Comercial.",
            ),
            (
                "Me faz uma análise de como a política de alçadas de desconto funciona hoje e onde ela trava as vendas.",
                "A política tem três faixas (5%, 10% e acima disso), mas o pedido de aprovação roda por e-mail e leva em média dois dias úteis. O gargalo está na faixa intermediária, que concentra 60% dos pedidos e depende de um coordenador só por região.",
            ),
            (
                "Quem aprova desconto acima de 10% no Comercial?",
                "Desconto acima de 10% é aprovado pelo gestor do Comercial. Acima de 15%, além dele, a Diretoria Financeira precisa assinar, porque a margem do pedido fica abaixo do piso.",
            ),
        ),
        continuacoes=(
            (
                "O desconto de 5% que eu dou sozinho vale também para o produto B ou só para o produto A?",
                "Vale para toda a linha padrão, inclusive o produto B. A exceção são os itens em lançamento, que nos primeiros 90 dias não aceitam desconto sem aval do coordenador.",
            ),
            (
                "Compare a margem final de um pedido com 8% de desconto e outro com 12%, no produto A.",
                "Com 8% de desconto, a margem do produto A cai de 34% para cerca de 28%. Com 12%, ela fica perto de 25%, já abaixo do piso de 26% que a política usa para exigir o gestor do Comercial.",
            ),
            (
                "Como eu peço aprovação de desconto acima da minha alçada no sistema de vendas?",
                "No pedido aberto, clique em solicitar exceção, informe o percentual e a justificativa. O sistema de vendas manda o pedido para quem aprova aquela faixa e avisa você quando houver resposta.",
            ),
            (
                "Qual o prazo para o coordenador responder um pedido de desconto entre 5% e 10%?",
                "O combinado é um dia útil. Se passar disso, o pedido aparece em amarelo no painel do coordenador e você pode acionar o gestor do Comercial para destravar.",
            ),
            (
                "Faz uma análise dos descontos que o time deu no último trimestre: quanto passou da alçada sem aprovação?",
                "No último trimestre, 4% dos pedidos com desconto ficaram acima da alçada do vendedor sem registro de aprovação. Quase todos foram em fechamento de mês, o que sugere pressão de meta e não erro de cadastro.",
            ),
            (
                "Faz uma comparação entre desconto por volume e desconto negociado: os dois contam na alçada de 5%?",
                "É separado. O desconto por volume sai da tabela automaticamente e não consome a alçada do vendedor. Só o que você dá a mais em cima dele entra na conta dos 5%.",
            ),
            (
                "Um contrato anual com o cliente do varejo pode ter desconto fixo acima da alçada normal?",
                "Pode, desde que o contrato anual tenha volume mínimo garantido. Nesse caso o desconto fixo é aprovado uma vez pelo gestor do Comercial e vale para todos os pedidos do período.",
            ),
            (
                "E se o cliente pedir desconto de novo depois de um pedido já aprovado com exceção?",
                "Cada pedido é avaliado de novo. A exceção aprovada não vira direito do cliente; se ele pedir outra vez, o vendedor abre nova solicitação com a justificativa daquele pedido.",
            ),
            (
                "Qual estratégia você sugere para eu negociar sem passar da minha alçada de desconto?",
                "Troque desconto por condição: prazo de pagamento maior, frete incluso ou um pedido mínimo maior em troca de 1 ou 2 pontos. Assim o cliente sente o ganho e você fica dentro dos 5%.",
            ),
            (
                "Brinde ou frete grátis entram no cálculo da alçada de desconto?",
                "Entram. O sistema de vendas converte brinde e frete grátis em percentual do pedido e soma ao desconto. Se o total passar de 5%, o pedido pede aprovação.",
            ),
            (
                "Me dá um parecer: vale subir a alçada do vendedor de 5% para 7%?",
                "Subir para 7% reduziria em cerca de um terço os pedidos que hoje esperam o coordenador. O risco é a margem média cair perto de um ponto, então faz sentido testar por um trimestre numa região antes de mudar para todos.",
            ),
            (
                "Os descontos aprovados ficam registrados em algum lugar que eu consiga consultar?",
                "Ficam. No sistema de vendas, em pedidos com exceção, você filtra por cliente, por período ou por quem aprovou. O histórico fica guardado por cinco anos.",
            ),
            (
                "Monte um relatório curto sobre os descontos fora de alçada para eu levar à reunião com o gestor do Comercial.",
                "Sugestão de relatório: 1) total de pedidos com desconto no trimestre; 2) percentual acima da alçada sem aprovação (4%); 3) concentração nos últimos cinco dias do mês; 4) proposta de travar o pedido no sistema de vendas quando faltar aprovação.",
            ),
            (
                "Escreve uma mensagem curta para o cliente explicando que o desconto pedido precisa de aprovação.",
                "Olá! Recebi seu pedido de condição especial e já encaminhei para aprovação interna, porque passa da faixa que posso liberar sozinho. Retorno até amanhã com a resposta. Obrigado pela paciência!",
            ),
        ),
        anexos=(
            (
                "politica-de-descontos-2026.pdf",
                "Política de descontos 2026: vendedor até 5%, coordenador até 10%, gestor do Comercial acima de 10%. Pedidos com margem abaixo de 26% exigem também a Diretoria Financeira.",
                "Pela política de descontos em anexo, quem precisa assinar um pedido com margem de 24%?",
                "Com margem de 24%, o pedido fica abaixo do piso de 26% da política. Além de quem aprova a faixa de desconto, a Diretoria Financeira também precisa assinar.",
            ),
            (
                "pedidos-com-excecao-trimestre.pdf",
                "Pedidos com exceção no trimestre: 312 no total, 41 aprovados pelo gestor do Comercial, 9 recusados. Tempo médio de resposta: 1,8 dia útil.",
                "Olha o resumo de pedidos com exceção em anexo e me diz se o tempo de resposta está dentro do combinado.",
                "O tempo médio foi de 1,8 dia útil, acima do combinado de um dia útil. Dos 312 pedidos, só 9 foram recusados, então a demora não vem de recusa e sim da fila de aprovação.",
            ),
        ),
        fechos=(
            (
                "O cliente pessoa física de CPF 000.000.000-00 pediu 12% de desconto. Quem aprova?",
                "Para 12% a aprovação é do gestor do Comercial. Registre o pedido de exceção no sistema de vendas com o cadastro desse cliente e a justificativa da negociação.",
            ),
            (
                "A empresa de CNPJ 00.000.000/0000-00 tem algum desconto fixo aprovado?",
                "Pelo cadastro, esse cliente tem desconto fixo de 7% aprovado para pedidos acima do volume mínimo, válido até o fim do ano. Pedidos menores seguem a alçada normal.",
            ),
        ),
        anexo_cpf=(
            "pedido-excecao-pessoa-fisica.pdf",
            "Pedido de exceção: cliente pessoa física, CPF 000.000.000-00, desconto solicitado de 9% no produto A, justificativa: compra recorrente.",
            "Esse pedido de exceção em anexo pode ser aprovado pelo coordenador?",
            "Pode. O desconto solicitado é de 9%, dentro da faixa de 5% a 10% que o coordenador aprova. A justificativa de compra recorrente basta para o registro.",
        ),
    ),
    Tema(
        nome="Proposta para cliente grande",
        aberturas=(
            (
                "Preciso montar uma proposta para um cliente grande do atacado. Por onde começo?",
                "Comece pelo levantamento: volume anual esperado, mix de produtos, prazo de pagamento que o cliente usa e quem decide do lado dele. Com isso você escolhe o modelo de proposta e a faixa de preço.",
            ),
            (
                "Qual a estratégia para uma proposta comercial competitiva num cliente grande que já compra do concorrente?",
                "Não entre só por preço. Mostre o custo total (frete, prazo de entrega, devolução) e ofereça um pedido piloto com condição especial. Cliente grande troca de fornecedor por risco menor, não por 2% de desconto.",
            ),
            (
                "Tem modelo pronto de proposta comercial para conta grande?",
                "Tem. Na pasta do Comercial existe o modelo de proposta para contas-chave, com capa, resumo, condições, cronograma de entrega e validade. Use sempre a versão mais recente.",
            ),
        ),
        continuacoes=(
            (
                "Qual a validade padrão de uma proposta para cliente grande?",
                "A validade padrão é de 30 dias. Para clientes grandes com tabela negociada, pode ir a 60 dias, desde que o gestor do Comercial aprove por causa do reajuste de custo.",
            ),
            (
                "Compare proposta com preço fixo por 12 meses e proposta com reajuste trimestral para o cliente do atacado.",
                "Preço fixo dá previsibilidade ao cliente e ajuda a fechar, mas a empresa assume o risco de custo. Reajuste trimestral protege a margem, mas costuma pedir desconto inicial maior para ser aceito.",
            ),
            (
                "Quem precisa revisar a proposta antes de eu mandar para o cliente grande?",
                "O coordenador revisa preço e condições; se houver prazo de pagamento acima de 60 dias, o Financeiro também olha. Proposta acima de R$ 500 mil passa pelo gestor do Comercial.",
            ),
            (
                "Faz uma análise dos riscos de oferecer prazo de pagamento de 90 dias para esse cliente grande.",
                "O principal risco é de caixa: 90 dias num volume alto empurra o recebimento para o trimestre seguinte. Há também risco de crédito se o limite do cliente não cobrir. Vale condicionar a uma garantia ou a um prazo escalonado.",
            ),
            (
                "Posso incluir frete grátis na proposta para o cliente grande do atacado?",
                "Pode, se o pedido mínimo cobrir o custo. A regra prática é frete grátis a partir de R$ 50 mil por entrega; abaixo disso, o frete entra destacado na proposta.",
            ),
            (
                "Escreve o resumo executivo da proposta para o cliente grande, em um parágrafo.",
                "Propomos o fornecimento do produto A e do produto B com entrega quinzenal, preço fixo por seis meses e prazo de pagamento de 60 dias. A condição reduz o custo total do cliente em cerca de 8% frente ao fornecedor atual, com pedido piloto no primeiro mês para validar a entrega.",
            ),
            (
                "Que cláusula de reajuste eu coloco na proposta para não perder margem se o custo subir?",
                "Use reajuste por índice de inflação a cada seis meses, com gatilho extra se o custo da matéria-prima subir mais de 5% no período. Deixe claro na proposta que o reajuste é comunicado com 30 dias de antecedência.",
            ),
            (
                "O cliente grande pediu amostras antes da proposta. Quem libera?",
                "Amostra até R$ 2 mil o próprio coordenador libera pelo sistema de vendas. Acima disso, precisa do gestor do Comercial, e a amostra é registrada como custo da oportunidade.",
            ),
            (
                "Se o cliente grande aceitar, a proposta vira contrato direto ou tem outra etapa?",
                "Tem outra etapa. A proposta aceita vai para o Jurídico, que transforma as condições em contrato de fornecimento. O prazo médio é de dez dias úteis até a assinatura.",
            ),
            (
                "Qual a melhor estratégia para apresentar a proposta ao cliente grande: mando por e-mail ou marco reunião?",
                "Marque reunião. Proposta de conta grande enviada só por e-mail costuma ficar parada. Apresente em 20 minutos e mande o arquivo logo depois, com o resumo das condições no corpo do e-mail.",
            ),
            (
                "Monta um plano detalhado de follow-up depois de enviar a proposta ao cliente grande.",
                "Dia 1: envio e confirmação de recebimento. Dia 3: ligação para tirar dúvidas. Dia 7: reunião com quem decide. Dia 15: ajuste de condições, se houver. Dia 25: lembrete da validade. Registre cada contato no sistema de vendas.",
            ),
            (
                "O cliente grande pediu exclusividade na região. A gente costuma dar?",
                "Raramente. Exclusividade só entra com volume mínimo anual garantido e prazo curto, de até 12 meses. A decisão é do gestor do Comercial com a Diretoria.",
            ),
            (
                "Me dá um parecer sobre aceitar a contraproposta do cliente grande com 6% a menos no preço.",
                "Com 6% a menos, a margem do pedido cai para perto do piso, mas o volume anual compensa se o cliente garantir o mínimo em contrato. Recomendo aceitar só com volume mínimo e reajuste semestral.",
            ),
            (
                "Escreve um e-mail curto agradecendo a reunião e enviando a proposta revisada ao cliente grande.",
                "Bom dia! Obrigado pela conversa de ontem. Segue a proposta revisada com o preço ajustado e o prazo de 60 dias que combinamos. Ela vale por 30 dias. Fico à disposição para qualquer ajuste antes da decisão.",
            ),
        ),
        anexos=(
            (
                "rfp-cliente-atacado.pdf",
                "Solicitação de proposta do cliente do atacado: volume estimado de 40 mil unidades por ano do produto A, entrega mensal, prazo de pagamento desejado de 75 dias.",
                "Com base na solicitação de proposta em anexo, o prazo de pagamento pedido está dentro do que a gente oferece?",
                "O cliente pede 75 dias, acima do padrão de 60. Para 40 mil unidades por ano dá para negociar, mas o prazo acima de 60 dias precisa da revisão do Financeiro antes de entrar na proposta.",
            ),
            (
                "proposta-concorrente-resumo.pdf",
                "Resumo da oferta concorrente apresentada ao cliente: preço 4% abaixo da nossa tabela, entrega em 15 dias, sem frete incluso.",
                "Veja o resumo da oferta concorrente em anexo e me diz onde a gente consegue ganhar.",
                "O concorrente está 4% abaixo em preço, mas entrega em 15 dias e cobra frete. Se oferecermos entrega mais rápida e frete incluso acima do pedido mínimo, o custo total para o cliente fica parecido ou menor.",
            ),
        ),
        fechos=(
            (
                "O comprador responsável, de CPF 000.000.000-00, precisa assinar a proposta ou basta o aceite por e-mail?",
                "Para conta grande, o aceite por e-mail do comprador serve para reservar condições, mas a proposta só vale como pedido com assinatura de quem tem poder de compra no cadastro do cliente.",
            ),
            (
                "A proposta para o cliente de CNPJ 00.000.000/0000-00 já foi aprovada internamente?",
                "Pelo registro no sistema de vendas, a proposta desse cliente foi aprovada pelo coordenador e aguarda o gestor do Comercial, porque passa de R$ 500 mil.",
            ),
        ),
        anexo_cpf=(
            "aceite-proposta-comprador.pdf",
            "Aceite da proposta comercial número 118, assinado pelo comprador responsável, CPF 000.000.000-00, com prazo de pagamento de 60 dias.",
            "Esse aceite em anexo já basta para liberar o primeiro pedido?",
            "Basta para liberar o primeiro pedido, porque o aceite está assinado e o prazo de 60 dias está dentro do padrão. O contrato de fornecimento segue em paralelo com o Jurídico.",
        ),
    ),
    Tema(
        nome="Funil e previsão de vendas",
        aberturas=(
            (
                "Como está o funil de vendas do Comercial neste mês?",
                "O funil tem 180 oportunidades abertas, somando R$ 4,2 milhões. Metade está em proposta enviada, e a taxa de conversão dessa etapa tem ficado perto de 30%.",
            ),
            (
                "Faz uma análise da previsão de vendas do trimestre a partir do funil atual.",
                "Aplicando a conversão histórica de cada etapa ao funil atual, a previsão do trimestre fica em R$ 2,6 milhões, cerca de 8% abaixo da meta. O buraco está nas oportunidades em qualificação, que andaram devagar.",
            ),
            (
                "Onde eu vejo a previsão de vendas atualizada da minha carteira?",
                "No sistema de vendas, em previsão, filtre pela sua carteira. O número é recalculado toda noite a partir das oportunidades e das probabilidades de cada etapa.",
            ),
        ),
        continuacoes=(
            (
                "Quais são as etapas do funil de vendas que a gente usa?",
                "São cinco: prospecção, qualificação, proposta enviada, negociação e fechamento. Cada etapa tem uma probabilidade padrão, que vai de 10% em prospecção a 90% em fechamento.",
            ),
            (
                "Compare a conversão do funil deste trimestre com a do trimestre passado, etapa por etapa.",
                "Qualificação para proposta caiu de 45% para 38%. Proposta para negociação ficou estável em 30%. Negociação para fechamento subiu de 55% para 61%. O problema está no começo do funil, não no fechamento.",
            ),
            (
                "Quanto tempo uma oportunidade pode ficar parada numa etapa do funil antes de virar alerta?",
                "O sistema de vendas marca alerta depois de 21 dias sem movimentação na mesma etapa. Em negociação, o limite é menor, de 14 dias.",
            ),
            (
                "Me ajuda com uma estratégia para destravar as oportunidades paradas em qualificação no funil.",
                "Separe as paradas há mais de 21 dias, ligue para cada uma com uma pergunta objetiva sobre orçamento e prazo, e descarte as que não responderem em uma semana. Funil limpo melhora a previsão e o foco do time.",
            ),
            (
                "Posso mudar a probabilidade de uma oportunidade do funil na mão?",
                "Pode, mas precisa justificar no campo de observação. Mudança acima de 20 pontos em relação à etapa vai para o coordenador revisar antes de entrar na previsão.",
            ),
            (
                "Faz um relatório da previsão de vendas por região para a reunião de segunda.",
                "Previsão do trimestre por região: Sudeste R$ 1,3 milhão (meta 1,4), Sul R$ 620 mil (meta 600), Nordeste R$ 410 mil (meta 480), Centro-Oeste R$ 270 mil (meta 300). Só o Sul está acima da meta; o maior desvio é no Nordeste.",
            ),
            (
                "Com que frequência eu tenho de atualizar as oportunidades no funil?",
                "Toda sexta até as 17h. A previsão que vai para a diretoria na segunda sai do que estiver no sistema de vendas no fim de sexta.",
            ),
            (
                "Compare previsão comprometida e previsão otimista no funil de vendas: qual a diferença?",
                "Comprometida soma só o que o vendedor garante fechar no período, em geral negociação e fechamento. Otimista inclui também as propostas com boa chance. A diretoria cobra a comprometida.",
            ),
            (
                "Analise por que a previsão de vendas do mês passado errou por 15% para cima.",
                "O erro veio de três negócios grandes em negociação que escorregaram para o mês seguinte. Juntos eram 70% do desvio. Vale ter uma regra de não contar negócio grande como comprometido sem data de assinatura confirmada.",
            ),
            (
                "Oportunidade perdida sai do funil ou fica registrada?",
                "Fica registrada como perdida, com o motivo obrigatório (preço, prazo, concorrente, sem orçamento). Ela sai da previsão, mas entra no histórico de conversão.",
            ),
            (
                "Me dá um plano detalhado para fechar o buraco de 8% entre a previsão e a meta do trimestre.",
                "1) Priorizar as 20 maiores propostas enviadas com reunião nesta semana. 2) Antecipar pedidos de clientes recorrentes com condição de prazo. 3) Reativar 30 clientes inativos com oferta do produto A. 4) Revisar o funil toda segunda com o coordenador.",
            ),
            (
                "Qual a taxa de conversão média do funil, da prospecção até o fechamento?",
                "Da prospecção ao fechamento, a conversão média é de 6%. Ou seja, para cada 100 oportunidades abertas no começo do funil, cerca de 6 viram venda.",
            ),
            (
                "Faz uma comparação entre a previsão de vendas e o realizado nos últimos três meses.",
                "Nos últimos três meses, o realizado ficou 15% abaixo, 4% abaixo e 2% acima da previsão. A precisão melhorou depois da regra de data de assinatura confirmada para negócios grandes.",
            ),
            (
                "Escreve uma mensagem para o time lembrando de atualizar o funil até sexta.",
                "Pessoal, lembrete: atualizem as oportunidades no sistema de vendas até sexta às 17h. A previsão de segunda sai do que estiver lá. Oportunidade parada há mais de 21 dias, revisem ou fechem como perdida. Obrigado!",
            ),
        ),
        anexos=(
            (
                "funil-carteira-sudeste.pdf",
                "Funil da carteira Sudeste: 62 oportunidades, R$ 1,9 milhão. Prospecção 18, qualificação 20, proposta 14, negociação 7, fechamento 3.",
                "Pelo funil da carteira Sudeste em anexo, onde está o maior acúmulo de oportunidades?",
                "O maior acúmulo está em qualificação, com 20 das 62 oportunidades. Como só 14 chegaram à proposta, vale revisar as de qualificação que estão paradas há mais tempo.",
            ),
            (
                "previsao-trimestre-diretoria.pdf",
                "Previsão do trimestre enviada à diretoria: comprometida R$ 2,4 milhões, otimista R$ 3,1 milhões, meta R$ 2,8 milhões.",
                "Olha a previsão do trimestre em anexo e me diz se a gente bate a meta.",
                "Pela previsão comprometida, de R$ 2,4 milhões, ainda faltam R$ 400 mil para a meta de R$ 2,8 milhões. A meta só é batida se boa parte da previsão otimista, de R$ 3,1 milhões, se confirmar.",
            ),
        ),
        fechos=(
            (
                "O vendedor de CPF 000.000.000-00 está com a previsão atualizada no funil?",
                "A última atualização desse vendedor foi há nove dias, então a carteira dele não entrou completa na previsão desta semana. Vale pedir a revisão até sexta.",
            ),
            (
                "A oportunidade do cliente de CNPJ 00.000.000/0000-00 está em qual etapa do funil?",
                "A oportunidade desse cliente está em negociação há 11 dias, com probabilidade de 60% e valor de R$ 210 mil. Ainda está dentro do limite de 14 dias da etapa.",
            ),
        ),
        anexo_cpf=(
            "carteira-vendedor-funil.pdf",
            "Carteira do vendedor CPF 000.000.000-00: 24 oportunidades abertas, 6 em alerta por mais de 21 dias sem movimentação.",
            "Pela carteira em anexo, quantas oportunidades desse vendedor precisam de revisão?",
            "Seis oportunidades estão em alerta por mais de 21 dias paradas. São as que ele precisa revisar ou fechar como perdidas antes da próxima previsão.",
        ),
    ),
    Tema(
        nome="Campanha de reativação",
        aberturas=(
            (
                "Quero montar uma campanha para reativar clientes que pararam de comprar. Quem conta como inativo?",
                "Conta como inativo o cliente sem pedido há mais de 180 dias. Hoje são cerca de 420 clientes nessa situação, a maioria do pequeno varejo.",
            ),
            (
                "Preciso de uma estratégia de campanha de reativação para os clientes inativos do pequeno varejo.",
                "Divida os inativos por tempo sem compra: 6 a 12 meses recebem oferta direta do produto A; acima de 12 meses, uma ligação de pesquisa antes da oferta. Cliente que parou há muito tempo responde melhor a uma conversa do que a desconto.",
            ),
            (
                "Já fizemos campanha de reativação de clientes antes? Funcionou?",
                "Fizemos uma no ano passado, só por e-mail. Reativou 6% dos clientes contatados, com ticket médio menor que o histórico deles. A lição foi combinar e-mail com ligação.",
            ),
        ),
        continuacoes=(
            (
                "Que oferta eu posso dar na campanha de reativação sem pedir aprovação?",
                "Na campanha, o vendedor pode dar até 5% no primeiro pedido de volta, mais frete grátis acima de R$ 3 mil. Mais que isso entra na alçada normal de desconto.",
            ),
            (
                "Faz uma análise de por que os clientes inativos pararam de comprar, pelo motivo registrado.",
                "Entre os inativos com motivo registrado, 38% citam preço, 27% prazo de entrega, 20% troca de comprador e 15% fecharam ou mudaram de ramo. Só os dois primeiros grupos são alvo real da campanha.",
            ),
            (
                "Qual a duração ideal da campanha de reativação? Quero um parecer rápido.",
                "Seis semanas é um bom prazo: duas para o primeiro contato, duas para o segundo e duas para fechar pedidos. Mais que isso a oferta perde urgência.",
            ),
            (
                "Escreve o e-mail da campanha de reativação para o cliente inativo.",
                "Assunto: Sentimos sua falta. Olá! Faz um tempo que não recebemos um pedido seu e queremos entender o que mudou. Até o fim do mês, o primeiro pedido de volta tem 5% de desconto e frete grátis acima de R$ 3 mil. Posso te ligar esta semana?",
            ),
            (
                "Quem vai ligar para os clientes inativos na campanha: o vendedor da carteira ou o time interno?",
                "O vendedor da carteira liga para os clientes que já atendia. Os inativos sem vendedor ativo ficam com o time interno, que repassa o cliente reativado para a carteira da região.",
            ),
            (
                "Compare o resultado esperado da campanha só por e-mail com e-mail mais ligação.",
                "Só por e-mail, a reativação esperada é de 5% a 6%, como no ano passado. Com e-mail e ligação, campanhas parecidas no setor chegam a 12% a 15%, com custo maior de horas do time.",
            ),
            (
                "Como eu marco no sistema de vendas que um cliente veio pela campanha de reativação?",
                "No pedido, preencha o campo origem com campanha de reativação. Sem essa marca, o pedido não entra no resultado da campanha nem na comissão extra.",
            ),
            (
                "A campanha de reativação dá comissão extra para o vendedor?",
                "Dá. O primeiro pedido de cliente reativado paga 1 ponto percentual a mais de comissão, desde que o pedido seja marcado com a origem da campanha.",
            ),
            (
                "Monta um plano detalhado de ligação para a campanha de reativação, com as perguntas principais.",
                "1) Apresente-se e lembre o último pedido. 2) Pergunte o que mudou desde então. 3) Ouça o motivo sem rebater. 4) Ofereça a condição da campanha ligada ao motivo citado. 5) Proponha um pedido pequeno de teste e combine a data.",
            ),
            (
                "Cliente inativo com dívida em aberto pode entrar na campanha de reativação?",
                "Não. Cliente com título vencido fica fora até regularizar com o Financeiro. Se ele quitar, entra na campanha normalmente.",
            ),
            (
                "Me dá um parecer: vale incluir na campanha os clientes inativos há mais de dois anos?",
                "Vale só com ligação de pesquisa, sem oferta direta. Acima de dois anos, boa parte trocou de comprador ou fechou; o custo de e-mail e oferta para esse grupo tende a não se pagar.",
            ),
            (
                "Faz uma análise de quantos clientes inativos cada vendedor deve contatar por semana na campanha.",
                "A meta é 25 contatos por semana por vendedor, entre e-mail e ligação. Assim a carteira inteira de inativos é coberta nas duas primeiras semanas.",
            ),
            (
                "Faz um relatório de meio de campanha de reativação para eu mandar ao gestor do Comercial.",
                "Meio da campanha: 310 de 420 inativos contatados, 34 pedidos de volta (11% dos contatados), ticket médio de R$ 4.800. Melhor resultado no grupo que parou por prazo de entrega. Próximo passo: segundo contato com quem abriu o e-mail e não respondeu.",
            ),
            (
                "Depois que o cliente volta a comprar pela campanha, o que eu faço para ele não sumir de novo?",
                "Agende contato em 30 e 60 dias, ofereça o pedido programado mensal e acompanhe a entrega do primeiro pedido de perto. O risco de sumir de novo é maior nos três primeiros meses.",
            ),
        ),
        anexos=(
            (
                "lista-inativos-pequeno-varejo.pdf",
                "Clientes inativos do pequeno varejo: 260 entre 6 e 12 meses sem compra, 110 entre 12 e 24 meses, 50 há mais de 24 meses.",
                "Com a lista de inativos em anexo, quantos clientes entram na oferta direta da campanha?",
                "Entram na oferta direta os 260 clientes entre 6 e 12 meses sem compra. Os 110 de 12 a 24 meses recebem ligação de pesquisa antes, e os 50 acima de 24 meses só a ligação.",
            ),
            (
                "resultado-reativacao-ano-passado.pdf",
                "Campanha de reativação do ano passado: 500 e-mails enviados, 31% abertos, 30 pedidos de volta, ticket médio de R$ 3.100.",
                "Pelo resultado da campanha anterior em anexo, qual foi a taxa de reativação?",
                "Foram 30 pedidos de volta para 500 e-mails, ou seja, 6% de reativação. Como 31% abriram o e-mail, a conversão de quem abriu ficou perto de 19%.",
            ),
        ),
        fechos=(
            (
                "O cliente pessoa física de CPF 000.000.000-00 está na lista da campanha de reativação?",
                "Está, no grupo de 6 a 12 meses sem compra. Ele recebe a oferta direta da campanha, com 5% no primeiro pedido de volta.",
            ),
            (
                "A loja de CNPJ 00.000.000/0000-00 pode receber a oferta da campanha de reativação?",
                "Ainda não. Esse cliente tem um título vencido com o Financeiro e só entra na campanha depois de regularizar o pagamento.",
            ),
        ),
        anexo_cpf=(
            "ficha-cliente-inativo.pdf",
            "Ficha do cliente inativo: pessoa física, CPF 000.000.000-00, último pedido há 14 meses, motivo registrado: prazo de entrega.",
            "Pela ficha em anexo, que abordagem você recomenda para esse cliente na campanha?",
            "Como ele está há 14 meses sem comprar, comece com a ligação de pesquisa. O motivo foi prazo de entrega, então leve na conversa o prazo atual da região antes de falar em oferta.",
        ),
    ),
    Tema(
        nome="Cadastro e crédito de cliente",
        aberturas=(
            (
                "Como eu cadastro um cliente novo no sistema de vendas?",
                "Em clientes, clique em novo cadastro e preencha razão social, endereço de entrega, contato de compras e documentos. O cadastro fica pendente até o Financeiro validar o crédito.",
            ),
            (
                "Faz uma análise de como funciona a liberação de crédito para cliente novo no Comercial.",
                "O cliente novo começa com limite provisório de R$ 10 mil, liberado em até dois dias úteis após a consulta de crédito. Depois de três meses pagando em dia, o limite é revisto com base no volume comprado.",
            ),
            (
                "Quanto tempo leva para um cliente novo ser liberado para comprar a prazo?",
                "Com a documentação completa, a liberação a prazo sai em até dois dias úteis. Até lá o cliente pode comprar à vista ou com pagamento antecipado.",
            ),
        ),
        continuacoes=(
            (
                "Quais documentos o cliente novo precisa mandar para o cadastro?",
                "Comprovante de inscrição da empresa, contrato social ou documento equivalente, comprovante de endereço e as duas últimas referências comerciais. Sem as referências, o limite inicial é menor.",
            ),
            (
                "Compare o limite de crédito inicial de cliente com referência comercial e sem referência.",
                "Com duas referências comerciais boas, o limite inicial é de R$ 10 mil. Sem referência, cai para R$ 3 mil, e a revisão só acontece depois de seis meses de pagamento em dia.",
            ),
            (
                "Quem decide aumentar o limite de crédito de um cliente que pediu mais?",
                "Até R$ 50 mil, o analista de crédito do Financeiro decide. Acima disso, o pedido vai para o comitê de crédito, que se reúne às terças.",
            ),
            (
                "Escreve um parecer justificando o aumento de limite de crédito de um cliente bom do varejo.",
                "O cliente compra conosco há dois anos, nunca atrasou pagamento e teve aumento de 40% no volume nos últimos seis meses. O limite atual trava pedidos no fim do mês. Pedimos subir de R$ 30 mil para R$ 50 mil para acompanhar o crescimento.",
            ),
            (
                "O que acontece com o pedido se o cliente estourar o limite de crédito?",
                "O pedido fica bloqueado no sistema de vendas até o Financeiro liberar. O vendedor pode pedir liberação pontual, ou o cliente pode pagar parte antecipada para caber no limite.",
            ),
            (
                "Faz uma análise dos pedidos bloqueados por limite de crédito no último mês.",
                "No último mês, 46 pedidos ficaram bloqueados por limite. Em 30 deles o cliente tinha bom histórico e foi liberado em menos de um dia; os outros 16 tinham título vencido. Rever os limites dos bons pagadores reduziria a maior parte dos bloqueios.",
            ),
            (
                "Posso mudar o endereço de entrega no cadastro do cliente sozinho?",
                "Pode incluir um endereço novo de entrega, mas ele só vale depois que o time de cadastro confirmar com o cliente. Endereço de cobrança só o Financeiro altera.",
            ),
            (
                "Qual cláusula de garantia a gente pede quando o cliente quer limite de crédito alto?",
                "Para limite acima de R$ 100 mil, a política pede garantia: aval dos sócios, seguro de crédito ou carta de fiança. A escolha depende do porte do cliente e é definida pelo comitê de crédito.",
            ),
            (
                "Cliente com cadastro desatualizado pode continuar comprando?",
                "Pode por até 30 dias depois do aviso. Passado esse prazo, o sistema de vendas bloqueia novos pedidos a prazo até a atualização do cadastro.",
            ),
            (
                "Me dá um parecer sobre liberar venda a prazo para um cliente novo sem referência comercial.",
                "Dá para liberar com limite baixo, de R$ 3 mil, e pedido inicial com 50% antecipado. Se ele pagar os três primeiros pedidos em dia, o limite sobe. Assim o risco fica controlado sem perder o cliente.",
            ),
            (
                "Com que frequência o limite de crédito é revisado? Quero entender a estratégia do Financeiro.",
                "A revisão automática acontece a cada seis meses, com base no volume comprado e na pontualidade. Fora disso, só a pedido do vendedor ou do Financeiro.",
            ),
            (
                "Monta um relatório dos clientes da minha carteira com limite perto de estourar.",
                "Relatório sugerido: clientes com mais de 80% do limite usado, valor em aberto, próximos vencimentos e pedidos previstos no mês. Na sua carteira, 7 clientes estão nessa faixa; 3 deles têm pedido grande previsto para a semana que vem.",
            ),
            (
                "O cliente pode pagar com boleto e cartão no mesmo pedido?",
                "Não no mesmo pedido. Se precisar dividir, o vendedor separa em dois pedidos, um no boleto e outro no cartão, cada um com o seu limite de crédito.",
            ),
            (
                "Escreve um e-mail curto pedindo ao cliente a atualização do cadastro.",
                "Olá! Para manter seus pedidos a prazo liberados, precisamos atualizar o seu cadastro. Pode nos enviar o comprovante de endereço e o contato de compras atualizados até o fim do mês? Qualquer dúvida, estou à disposição.",
            ),
        ),
        anexos=(
            (
                "ficha-credito-cliente-novo.pdf",
                "Ficha de crédito do cliente novo: duas referências comerciais positivas, faturamento anual declarado de R$ 2 milhões, limite solicitado de R$ 25 mil.",
                "Pela ficha de crédito em anexo, o limite pedido pelo cliente novo pode ser aprovado?",
                "Pelas duas referências positivas, o limite inicial padrão seria de R$ 10 mil. Os R$ 25 mil pedidos passam disso, mas ficam abaixo de R$ 50 mil, então o analista de crédito pode aprovar olhando o faturamento de R$ 2 milhões.",
            ),
            (
                "pedidos-bloqueados-credito.pdf",
                "Pedidos bloqueados por crédito nesta semana: 12 no total, 8 de clientes com limite estourado e 4 de clientes com título vencido.",
                "Olha a lista de pedidos bloqueados em anexo e me diz quais dá para destravar mais rápido.",
                "Os 8 bloqueados por limite estourado destravam mais rápido, com liberação pontual ou pagamento antecipado parcial. Os 4 com título vencido dependem de o cliente regularizar com o Financeiro.",
            ),
        ),
        fechos=(
            (
                "O sócio de CPF 000.000.000-00 pode dar aval para o limite de crédito da empresa dele?",
                "Pode. O aval de sócio é uma das garantias aceitas para limite acima de R$ 100 mil, desde que ele conste no contrato social do cliente e o comitê de crédito aprove.",
            ),
            (
                "Qual o limite de crédito atual do cliente de CNPJ 00.000.000/0000-00?",
                "O limite atual desse cliente é de R$ 40 mil, com R$ 31 mil em uso. A próxima revisão automática é daqui a dois meses.",
            ),
        ),
        anexo_cpf=(
            "termo-aval-socio.pdf",
            "Termo de aval: o sócio, CPF 000.000.000-00, garante os pedidos a prazo da empresa até o limite de R$ 120 mil.",
            "Com o termo de aval em anexo, o pedido de limite de R$ 120 mil pode seguir?",
            "Pode seguir para o comitê de crédito. O termo cobre exatamente os R$ 120 mil pedidos, e o aval de sócio é uma das garantias aceitas para limite acima de R$ 100 mil.",
        ),
    ),
    Tema(
        nome="Metas do trimestre",
        aberturas=(
            (
                "Qual é a minha meta de vendas neste trimestre?",
                "Sua meta do trimestre é de R$ 480 mil em faturamento, com pelo menos R$ 120 mil vindos do produto B. O acompanhamento é semanal no painel do sistema de vendas.",
            ),
            (
                "Faz uma análise de como as metas do Comercial foram distribuídas entre as regiões neste trimestre.",
                "A meta total de R$ 2,8 milhões foi dividida pelo histórico de cada região com um acréscimo de crescimento: Sudeste ficou com 50%, Sul com 21%, Nordeste com 17% e Centro-Oeste com 12%. O Nordeste recebeu o maior acréscimo, de 15%.",
            ),
            (
                "Como está o time em relação à meta do trimestre até agora?",
                "Na sétima semana do trimestre, o time está com 52% da meta realizada. O ritmo ideal seria 54%, então o desvio ainda é pequeno, mas precisa de atenção.",
            ),
        ),
        continuacoes=(
            (
                "Como a meta do trimestre é calculada para cada vendedor?",
                "Parte do realizado do mesmo trimestre no ano anterior, soma o crescimento definido pela diretoria e ajusta pelo tamanho da carteira. Carteira nova recebe meta de rampa nos dois primeiros trimestres.",
            ),
            (
                "Compare o atingimento da meta do trimestre entre os vendedores do Sudeste.",
                "No Sudeste, dois vendedores já passaram de 60% da meta, quatro estão entre 45% e 55% e um está abaixo de 35%. A diferença vem mais do tamanho dos pedidos do que da quantidade de clientes atendidos.",
            ),
            (
                "Venda cancelada depois do fechamento do trimestre desconta da meta?",
                "Desconta. Se o pedido for cancelado ou devolvido em até 30 dias, o valor sai do realizado do trimestre em que foi faturado, mesmo que a meta já tenha sido apurada.",
            ),
            (
                "Me dá uma estratégia para eu chegar na meta do trimestre faltando cinco semanas.",
                "Concentre-se nas propostas já enviadas e nos clientes que compram todo mês. Antecipe pedidos recorrentes com condição de prazo, e use o produto B nas visitas, porque ele ainda está abaixo da parte dele na meta.",
            ),
            (
                "A meta do trimestre pode ser revista no meio do caminho?",
                "Só em caso excepcional, como perda de um cliente grande por motivo que o vendedor não controla. O pedido de revisão vai do coordenador ao gestor do Comercial, com justificativa.",
            ),
            (
                "Faz um relatório do atingimento da meta do trimestre por produto.",
                "Atingimento por produto na sétima semana: produto A com 58% da meta, produto B com 41% e produto C com 55%. O produto B puxa o total para baixo e merece prioridade nas próximas semanas.",
            ),
            (
                "Quanto de comissão eu ganho se passar da meta do trimestre?",
                "Acima de 100% da meta, a comissão sobe de 3% para 4% sobre o que passar. Acima de 120%, vai a 5%. O bônus é pago no mês seguinte ao fechamento do trimestre.",
            ),
            (
                "Pedido faturado no último dia do trimestre conta para a meta de qual trimestre?",
                "Conta para o trimestre em que a nota foi emitida. Se o faturamento sair até as 23h59 do último dia, entra no trimestre que está fechando.",
            ),
            (
                "Analise se a meta do produto B neste trimestre está realista para o time.",
                "A meta do produto B subiu 30% sobre o trimestre anterior, enquanto o mercado cresceu perto de 10%. Com 41% realizado na sétima semana, a projeção fecha perto de 80%. A meta parece agressiva para o prazo.",
            ),
            (
                "Onde eu acompanho a meta do trimestre dia a dia? Tem algum relatório pronto?",
                "No painel de metas do sistema de vendas. Ele mostra o realizado, a meta, o ritmo ideal da semana e quanto falta, atualizado a cada hora.",
            ),
            (
                "Monta um plano detalhado de visitas para eu recuperar a meta do produto B no trimestre.",
                "Semana 1: visitar os 10 maiores clientes do produto A que ainda não compram o B. Semana 2: demonstrações nos clientes que pediram amostra. Semanas 3 a 5: retorno com proposta e pedido de teste. Meta: 15 clientes novos no produto B.",
            ),
            (
                "Se eu bater a meta antes do fim do trimestre, a venda a mais vai para o próximo?",
                "Não. A venda conta no trimestre em que foi faturada e entra no bônus de quem passou da meta. Segurar pedido para o próximo trimestre vai contra a política do Comercial.",
            ),
            (
                "Me dá um parecer sobre dividir a meta do trimestre do time por mês em vez de por trimestre.",
                "Metas mensais dão ritmo e evitam concentração de pedidos no fim do trimestre, mas aumentam a pressão por desconto todo mês. Uma saída é manter a meta trimestral e acompanhar marcos mensais sem bônus atrelado.",
            ),
            (
                "Escreve uma mensagem motivando o time na reta final da meta do trimestre.",
                "Time, faltam três semanas e estamos a 18% da meta. Dá para chegar: as propostas abertas cobrem esse valor com folga. Foco nos clientes recorrentes e no produto B. Quem precisar de apoio numa negociação, me chama. Vamos fechar juntos!",
            ),
        ),
        anexos=(
            (
                "metas-trimestre-por-vendedor.pdf",
                "Metas do trimestre por vendedor: meta individual média de R$ 400 mil; 3 vendedores com carteira nova recebem meta de rampa de 70%.",
                "Pelo documento de metas em anexo, quanto fica a meta de um vendedor de carteira nova?",
                "Com meta de rampa de 70% sobre a média de R$ 400 mil, a meta de um vendedor de carteira nova fica em torno de R$ 280 mil no trimestre.",
            ),
            (
                "painel-metas-semana-sete.pdf",
                "Painel da sétima semana: realizado R$ 1,46 milhão de uma meta de R$ 2,8 milhões. Ritmo ideal da semana: 54%.",
                "Olha o painel de metas em anexo e me diz quanto falta por semana para bater a meta.",
                "Faltam R$ 1,34 milhão. Com seis semanas restantes no trimestre de 13, o time precisa faturar perto de R$ 223 mil por semana para fechar a meta de R$ 2,8 milhões.",
            ),
        ),
        fechos=(
            (
                "Qual o atingimento da meta do vendedor de CPF 000.000.000-00 neste trimestre?",
                "Esse vendedor está com 47% da meta na sétima semana, um pouco abaixo do ritmo ideal de 54%. A maior parte do que falta está no produto B.",
            ),
            (
                "O cliente de CNPJ 00.000.000/0000-00 já fez o pedido que contava para a meta do trimestre?",
                "Ainda não. O pedido desse cliente está em negociação, previsto para a semana 10. Se faturar até o fim do trimestre, entra na meta atual.",
            ),
        ),
        anexo_cpf=(
            "extrato-comissao-vendedor.pdf",
            "Extrato de comissão do trimestre: vendedor CPF 000.000.000-00, realizado de 112% da meta, comissão de 3% até a meta e 4% sobre o excedente.",
            "Pelo extrato em anexo, a comissão desse vendedor está calculada certo?",
            "Está. Com 112% da meta, ele recebe 3% até 100% e 4% sobre os 12% excedentes. Ele não chegou aos 120% que levariam a faixa de 5%.",
        ),
    ),
    Tema(
        nome="Representantes no interior",
        aberturas=(
            (
                "Como funciona o trabalho dos representantes comerciais no interior?",
                "Os representantes atendem as cidades do interior onde não há vendedor próprio. Eles vendem pela tabela da empresa, lançam o pedido no sistema de vendas e recebem comissão sobre o faturado.",
            ),
            (
                "Faz uma análise do desempenho dos representantes do interior no último semestre.",
                "No último semestre, os 14 representantes do interior responderam por 22% do faturamento do Comercial. Quatro deles concentram metade desse valor; outros cinco ficaram abaixo da cota mínima.",
            ),
            (
                "Quantos representantes a gente tem hoje no interior e em quais regiões?",
                "São 14 representantes: seis no interior do Sudeste, quatro no Sul, três no Centro-Oeste e um no Nordeste. Cada um cobre uma área definida por municípios.",
            ),
        ),
        continuacoes=(
            (
                "Qual a comissão padrão dos representantes do interior?",
                "A comissão padrão é de 5% sobre o valor faturado e recebido. Em pedidos com desconto acima de 5%, a comissão cai para 4%.",
            ),
            (
                "Me explica as cláusulas principais do contrato de representação comercial que a gente usa.",
                "O contrato define a área de atuação por municípios, a comissão de 5% sobre o recebido, a cota mínima por trimestre, o prazo de aviso de 30 dias para encerrar e a proibição de vender produto concorrente.",
            ),
            (
                "O representante do interior pode dar desconto ao cliente?",
                "Pode, com a mesma alçada do vendedor próprio: até 5% sem aprovação. Acima disso, ele pede pelo sistema de vendas e o coordenador da região aprova.",
            ),
            (
                "Compare o custo de venda de um representante no interior com o de um vendedor próprio.",
                "O representante custa só a comissão de 5% sobre o recebido. O vendedor próprio custa salário, encargos, carro e despesas, o que dá perto de 9% do que ele vende numa área do interior. O representante é mais barato onde o volume é baixo.",
            ),
            (
                "Qual a estratégia de visitas do representante do interior: com que frequência ele vê cada cliente?",
                "Clientes ativos devem receber visita ao menos uma vez por mês. Clientes grandes, a cada 15 dias. O registro da visita fica no sistema de vendas.",
            ),
            (
                "Faz uma análise dos representantes que ficaram abaixo da cota mínima no semestre.",
                "Dos cinco abaixo da cota, três atuam em áreas com poucos clientes ativos e dois perderam clientes grandes para concorrentes locais. Nos três primeiros o problema é de área, nos outros dois é de atendimento.",
            ),
            (
                "O que acontece se o representante do interior não bater a cota mínima?",
                "Na primeira vez, o coordenador faz um plano de recuperação de um trimestre. Se a cota não for batida de novo, a empresa pode rever a área ou encerrar a representação com o aviso de 30 dias.",
            ),
            (
                "Me ajuda com uma estratégia para crescer as vendas dos representantes no interior do Sul.",
                "Dê a eles material de apresentação do produto B, uma condição de frete para pedidos combinados de cidades próximas e uma ação de treinamento por trimestre. No Sul, o maior potencial está em cooperativas e redes regionais.",
            ),
            (
                "Quando o representante do interior recebe a comissão?",
                "A comissão é paga no dia 15 do mês seguinte ao recebimento do cliente. Pedido faturado e não pago ainda não gera comissão.",
            ),
            (
                "Dois representantes do interior disputam o mesmo cliente. Quem fica com a venda?",
                "Fica com quem tem o município do cliente na área do contrato. Se o cliente comprar para entregar em outra cidade, vale o endereço de faturamento.",
            ),
            (
                "Escreve um parecer curto sobre trocar um representante do interior por vendedor próprio no Centro-Oeste.",
                "Só compensa onde o faturamento da área passar de R$ 1,5 milhão por ano, porque abaixo disso o custo fixo do vendedor próprio pesa mais que a comissão. Hoje nenhuma área do Centro-Oeste chega a esse volume.",
            ),
            (
                "O representante do interior tem acesso ao sistema de vendas?",
                "Tem acesso restrito: ele vê os clientes da área dele, a tabela de preços e o status dos próprios pedidos. Não vê margem nem a carteira de outros representantes.",
            ),
            (
                "Monta um relatório mensal padrão para os representantes do interior mandarem ao coordenador.",
                "Modelo de relatório mensal: 1) visitas feitas e clientes atendidos; 2) pedidos fechados e valor; 3) oportunidades abertas; 4) clientes perdidos e motivo; 5) movimento de concorrentes na área; 6) pedidos de apoio da empresa.",
            ),
            (
                "Escreve um e-mail de boas-vindas para um representante novo no interior.",
                "Olá, seja bem-vindo à equipe! Na próxima semana você recebe o acesso ao sistema de vendas e a tabela de preços. Na quinta fazemos um treinamento de duas horas sobre os produtos A e B. Conte comigo para as primeiras visitas.",
            ),
        ),
        anexos=(
            (
                "areas-representantes-sul.pdf",
                "Áreas dos representantes do Sul: área 1 com 38 municípios e 120 clientes ativos; área 2 com 25 municípios e 64 clientes ativos.",
                "Pelo mapa de áreas em anexo, qual representante do Sul tem mais clientes por município?",
                "A área 1 tem perto de 3,2 clientes ativos por município (120 em 38), e a área 2 tem perto de 2,6 (64 em 25). O representante da área 1 tem a carteira mais densa.",
            ),
            (
                "comissoes-representantes-mes.pdf",
                "Comissões do mês dos representantes: total de R$ 86 mil sobre R$ 1,72 milhão recebido. Dois representantes tiveram pedidos com desconto acima de 5%.",
                "Olha o resumo de comissões em anexo e me diz se o percentual médio bate com a regra.",
                "R$ 86 mil sobre R$ 1,72 milhão dá exatamente 5%. Como dois representantes tiveram pedidos com desconto acima de 5%, que pagam 4%, vale conferir se a redução foi aplicada nesses pedidos.",
            ),
        ),
        fechos=(
            (
                "O representante de CPF 000.000.000-00 já recebeu a comissão do mês passado?",
                "Recebeu a parte dos pedidos já pagos pelos clientes, no dia 15. Dois pedidos dele ainda estão em aberto e geram comissão quando o cliente pagar.",
            ),
            (
                "A empresa de representação de CNPJ 00.000.000/0000-00 está com o cadastro em dia?",
                "Está. O cadastro dessa empresa de representação foi atualizado há três meses e os dados para pagamento da comissão estão completos.",
            ),
        ),
        anexo_cpf=(
            "ficha-representante-novo.pdf",
            "Ficha do representante novo: pessoa física, CPF 000.000.000-00, área proposta no interior do Sudeste com 22 municípios.",
            "Pela ficha em anexo, a área proposta para o representante novo conflita com alguém?",
            "A ficha propõe 22 municípios no interior do Sudeste. Antes de aprovar, confira no sistema de vendas se algum deles já está na área de outro dos seis representantes da região.",
        ),
    ),
    Tema(
        nome="Pós-venda e reclamações",
        aberturas=(
            (
                "Um cliente reclamou de produto com defeito. Qual o primeiro passo no pós-venda?",
                "Registre a reclamação no sistema de vendas com fotos e número do pedido. O pós-venda responde ao cliente em até 24 horas e define se é troca, conserto ou crédito.",
            ),
            (
                "Faz uma análise das reclamações de clientes que o pós-venda recebeu no último trimestre.",
                "No último trimestre foram 230 reclamações. 45% foram atraso de entrega, 30% produto com avaria, 15% erro no pedido e 10% cobrança. O atraso de entrega cresceu 20% sobre o trimestre anterior.",
            ),
            (
                "Qual o prazo para o cliente pedir troca depois que recebe o pedido?",
                "O cliente tem até 30 dias depois da entrega para pedir troca por defeito. Para erro de pedido, como item ou quantidade errada, o prazo é de 7 dias.",
            ),
        ),
        continuacoes=(
            (
                "Quem paga o frete da devolução quando o produto chega com defeito?",
                "Quando o defeito é confirmado, a empresa paga o frete de ida e volta. Se a análise mostrar uso indevido, o frete da devolução fica com o cliente.",
            ),
            (
                "Compare o tempo de resposta do pós-venda deste trimestre com o do anterior.",
                "O tempo médio de primeira resposta subiu de 14 para 22 horas, ainda dentro das 24 horas combinadas. Já o tempo de solução total passou de 6 para 9 dias, puxado pelas trocas que dependem de transporte.",
            ),
            (
                "O vendedor pode prometer troca ao cliente antes de o pós-venda avaliar a reclamação?",
                "Não deve. O vendedor registra e acompanha, mas quem confirma troca, conserto ou crédito é o pós-venda. Prometer antes cria expectativa que pode não se cumprir.",
            ),
            (
                "Escreve uma resposta para o cliente que reclamou de atraso na entrega.",
                "Olá! Pedimos desculpas pelo atraso no seu pedido. Ele saiu do nosso centro de distribuição ontem e a nova previsão de entrega é quinta-feira. Vou acompanhar até a entrega e te aviso se houver qualquer mudança.",
            ),
            (
                "Como o cliente acompanha a reclamação depois que abre o chamado?",
                "Ele recebe por e-mail um número de protocolo e um link para ver o status. Cada mudança de etapa gera um aviso automático.",
            ),
            (
                "Analise o que mais atrasa a solução das reclamações por avaria no pós-venda.",
                "O maior atraso está na coleta do produto avariado, que leva em média quatro dias. A troca só começa depois da coleta. Liberar a troca na hora para pedidos pequenos, com foto, cortaria metade do prazo.",
            ),
            (
                "Reclamação de cobrança errada vai para o pós-venda ou para o Financeiro?",
                "O registro é feito no pós-venda, que encaminha para o Financeiro. O Financeiro corrige o título e o pós-venda avisa o cliente quando estiver resolvido.",
            ),
            (
                "Qual a estratégia para não perder o cliente depois de uma reclamação grave?",
                "Resolva rápido, ligue em vez de só escrever e ofereça algo proporcional ao problema, como frete grátis no próximo pedido. Depois, faça um contato em 30 dias para ver se tudo voltou ao normal.",
            ),
            (
                "O contrato de venda permite ao pós-venda dar crédito ao cliente em vez de trocar o produto?",
                "Pode, se o cliente preferir. O crédito vale por 90 dias para qualquer pedido e precisa ser registrado no sistema de vendas para aparecer no próximo faturamento.",
            ),
            (
                "Faz um relatório das reclamações por região para eu levar ao gestor do Comercial.",
                "Reclamações do trimestre por região: Sudeste 98, Nordeste 61, Sul 44, Centro-Oeste 27. Proporcionalmente ao volume vendido, o Nordeste tem a maior taxa, puxada por atraso de entrega no interior.",
            ),
            (
                "Cliente que reclama muito pode ter alguma restrição de venda?",
                "Não por reclamar. Só há restrição em caso de devolução abusiva comprovada, avaliada pelo pós-venda com o gestor do Comercial, e mesmo assim a venda continua com regras mais rígidas de troca.",
            ),
            (
                "O que diz a cláusula de garantia do produto A sobre defeito de fabricação?",
                "A garantia do produto A cobre defeito de fabricação por 12 meses a partir da entrega. Não cobre dano por transporte feito pelo cliente nem uso fora das especificações.",
            ),
            (
                "Me dá um plano detalhado para reduzir as reclamações de atraso de entrega no próximo trimestre.",
                "1) Revisar com a logística os prazos prometidos no interior. 2) Avisar o cliente automaticamente quando o pedido atrasar. 3) Concentrar entregas do interior em rotas fixas semanais. 4) Medir atraso por região toda semana.",
            ),
            (
                "Escreve uma mensagem de acompanhamento 30 dias depois de resolver a reclamação do cliente.",
                "Olá! Há um mês resolvemos a questão do seu pedido e queria saber se está tudo certo desde então. Seu próximo pedido segue com frete grátis, como combinamos. Qualquer coisa, pode falar direto comigo.",
            ),
        ),
        anexos=(
            (
                "laudo-avaria-produto-a.pdf",
                "Laudo de avaria: 12 unidades do produto A com embalagem rompida no transporte. Produto sem dano interno, apto para troca de embalagem.",
                "Pelo laudo em anexo, o cliente tem direito a troca do produto A ou só da embalagem?",
                "O laudo mostra que o dano foi só na embalagem, sem dano interno nas 12 unidades. O caso é de troca de embalagem; se o cliente preferir, o pós-venda pode oferecer crédito no lugar.",
            ),
            (
                "pesquisa-satisfacao-pos-venda.pdf",
                "Pesquisa de satisfação do pós-venda: nota média 7,8 de 10. Principal crítica: demora entre a coleta e a entrega do produto trocado.",
                "Olha a pesquisa de satisfação em anexo e me diz o que mais incomoda os clientes no pós-venda.",
                "A nota média ficou em 7,8, e a principal crítica é a demora entre a coleta e a entrega do produto trocado. Isso bate com a coleta lenta, que é o maior atraso nas trocas por avaria.",
            ),
        ),
        fechos=(
            (
                "A reclamação do cliente pessoa física de CPF 000.000.000-00 já foi resolvida?",
                "Ainda não. A reclamação dele está na etapa de coleta, com retirada agendada para amanhã. A troca é enviada assim que o produto chegar ao centro de distribuição.",
            ),
            (
                "Quantas reclamações o cliente de CNPJ 00.000.000/0000-00 abriu neste ano?",
                "Esse cliente abriu quatro reclamações neste ano, três por atraso de entrega e uma por erro de quantidade. Todas foram resolvidas dentro do prazo.",
            ),
        ),
        anexo_cpf=(
            "protocolo-reclamacao-cliente.pdf",
            "Protocolo de reclamação 4471: cliente pessoa física, CPF 000.000.000-00, produto B entregue com peça faltando, pedido entregue há 5 dias.",
            "Pelo protocolo em anexo, essa reclamação ainda está dentro do prazo de troca?",
            "Está. A entrega foi há 5 dias, dentro dos 7 dias para erro de pedido e dos 30 dias para defeito. O pós-venda pode enviar a peça faltante sem pedir a devolução do produto B.",
        ),
    ),
)
