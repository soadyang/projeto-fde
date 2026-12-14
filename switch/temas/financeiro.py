from switch.temas import Tema

TEMAS: tuple[Tema, ...] = (
    Tema(
        nome="Fechamento do mês",
        aberturas=(
            (
                "Quando fecha o mês contábil de novembro aqui no Financeiro?",
                "O fechamento de novembro trava no quinto dia útil de dezembro. Até o terceiro dia útil entram notas e provisões; no quarto e no quinto a equipe só confere e ajusta.",
            ),
            (
                "Preciso montar o relatório de fechamento do mês para a diretoria. Por onde começo?",
                "Comece pelo balancete já conciliado, depois tire a demonstração de resultado comparada ao orçado. Com os desvios acima de 5% separados, o texto do relatório sai quase pronto.",
            ),
            (
                "Me ajuda com o checklist de fechamento mensal? Sou novo na equipe.",
                "O checklist tem cinco blocos: notas de entrada, provisões, conciliação bancária, apropriação de despesas antecipadas e conferência do balancete. Cada bloco tem um responsável e uma data dentro dos cinco primeiros dias úteis.",
            ),
        ),
        continuacoes=(
            (
                "Qual é a ordem certa das etapas do fechamento mensal?",
                "Primeiro entram as notas e as provisões, depois vêm as conciliações, em seguida as apropriações e por último a conferência do balancete. Inverter a ordem costuma gerar retrabalho na conciliação.",
            ),
            (
                "Faça uma análise de quais etapas do fechamento mais atrasam e por quê.",
                "As etapas que mais atrasam são as notas de entrada, que chegam tarde das áreas, e a conciliação de cartões corporativos, que depende do extrato da operadora. Juntas respondem por quase dois dias de atraso por mês.",
            ),
            (
                "Quem assina o balancete no fechamento do mês?",
                "O balancete é conferido pelo analista contábil responsável e assinado pelo coordenador de contabilidade. O diretor financeiro só assina o pacote trimestral.",
            ),
            (
                "Compare o fechamento de outubro com o de setembro e diga o que piorou.",
                "Outubro fechou um dia mais tarde que setembro. Pioraram as notas de serviço lançadas fora do prazo, que dobraram, e os ajustes de provisão de férias, que precisaram de duas revisões.",
            ),
            (
                "Como registro uma provisão de despesa que ainda não tem nota no fechamento?",
                "Lance a provisão pela competência do mês, com o histórico indicando o serviço e o pedido de compra. Quando a nota chegar, estorne a provisão e lance a nota no valor real.",
            ),
            (
                "Escreva uma estratégia para antecipar o fechamento mensal em dois dias.",
                "A estratégia tem três passos: corte de notas no segundo dia útil com aviso às áreas, provisões automáticas a partir dos pedidos aprovados e conciliação diária em vez de mensal. Com isso, o quinto dia útil vira terceiro em dois ou três meses.",
            ),
            (
                "Posso reabrir um mês já fechado para corrigir um lançamento?",
                "Reabrir mês fechado só com autorização do coordenador de contabilidade. Na maioria dos casos é melhor lançar o ajuste no mês corrente, com histórico explicando a correção.",
            ),
            (
                "Monte um relatório curto do fechamento com os três maiores desvios do mês.",
                "Rascunho: o mês fechou com resultado 6% abaixo do orçado. Desvios principais: frete acima do previsto, consultoria contratada sem orçamento e receita de serviços adiada para o mês seguinte. Recomendação: revisar o orçamento de frete no próximo trimestre.",
            ),
            (
                "Que horas trava o sistema contábil no último dia do fechamento?",
                "No quinto dia útil o sistema contábil trava às 18h. Lançamento depois desse horário precisa de liberação da coordenação e entra com observação de fora do prazo.",
            ),
            (
                "Analise se vale a pena fazer um pré-fechamento no dia 25 de cada mês.",
                "O pré-fechamento no dia 25 adianta provisões e conciliações e deixa para o fechamento só o que chega nos últimos dias. O custo é meio dia da equipe por mês; o ganho estimado é de um dia e meio no prazo final.",
            ),
            (
                "Onde fica guardado o pacote de fechamento dos meses anteriores?",
                "Os pacotes de fechamento ficam na pasta do Financeiro, separados por ano e mês, com balancete, conciliações e memória das provisões. O acesso é só da equipe contábil e da diretoria.",
            ),
            (
                "Preciso de um parecer sobre os ajustes de fechamento que a auditoria apontou.",
                "Os ajustes apontados pela auditoria são de classificação, sem efeito no resultado do ano: despesas de software lançadas como serviço e uma provisão de bônus no mês errado. Vale corrigir no fechamento seguinte e registrar a mudança de critério.",
            ),
            (
                "Como aviso as áreas do prazo de notas do fechamento?",
                "Mande o aviso aos gestores no dia 25 com a data de corte das notas e repita no último dia útil do mês. Nota que chegar depois do corte entra no mês seguinte.",
            ),
            (
                "Reescreva o documento de procedimento de fechamento num formato mais curto.",
                "Versão curta: 1) dias úteis 1 a 3: notas e provisões; 2) dia útil 3: conciliações bancárias e de cartões; 3) dia útil 4: apropriações e ajustes; 4) dia útil 5: conferência e assinatura do balancete. Exceções vão para a coordenação.",
            ),
        ),
        anexos=(
            (
                "cronograma-fechamento-dezembro.pdf",
                "Cronograma do fechamento de dezembro: corte de notas em 3 de janeiro, conciliações até 5 de janeiro e balancete assinado em 8 de janeiro. O fechamento anual soma dois dias ao prazo normal.",
                "Segue em anexo o cronograma do fechamento de dezembro. Quando o balancete precisa estar assinado?",
                "Pelo cronograma em anexo, o balancete de dezembro precisa estar assinado em 8 de janeiro. O corte de notas é em 3 de janeiro e as conciliações vão até o dia 5, porque o fechamento anual ganha dois dias.",
            ),
            (
                "pendencias-fechamento-outubro.pdf",
                "Pendências do fechamento de outubro: duas notas de frete sem pedido, uma provisão de energia sem medição e a conciliação do cartão corporativo com diferença de R$ 1.240,00.",
                "Te mandei em anexo as pendências do fechamento de outubro. Qual delas resolvo primeiro?",
                "Comece pela diferença de R$ 1.240,00 no cartão corporativo, que trava a conciliação. Depois peça os pedidos das duas notas de frete; a provisão de energia pode ficar pela média enquanto a medição não chega.",
            ),
        ),
        fechos=(
            (
                "O colaborador de CPF 000.000.000-00 tem algum adiantamento em aberto que precisa entrar no fechamento?",
                "No fechamento, adiantamento em aberto de colaborador fica na conta de adiantamentos até a prestação de contas.",
            ),
            (
                "O fornecedor de CNPJ 00.000.000/0000-00 tem nota pendente para o fechamento deste mês?",
                "Para saber da nota, confira a lista de notas recebidas após o corte; se ela for de serviço já prestado, entra como provisão no mês.",
            ),
        ),
        anexo_cpf=(
            "provisao-ferias-individual.pdf",
            "Memória de cálculo da provisão de férias do colaborador CPF 000.000.000-00: saldo de 20 dias, provisão de R$ 4.300,00 com encargos, competência de novembro.",
            "Pode conferir a provisão de férias deste PDF para o fechamento?",
            "A memória de cálculo traz saldo de 20 dias e provisão de R$ 4.300,00 com encargos, na competência de novembro. O valor é coerente com um terço de férias mais encargos; pode entrar no fechamento como está.",
        ),
    ),
    Tema(
        nome="Reembolso de despesas",
        aberturas=(
            (
                "Como faço para pedir reembolso de uma despesa que paguei do meu bolso?",
                "Abra um pedido no portal de despesas, informe a data, o valor e o centro de custo e anexe o comprovante. Depois da aprovação do gestor, o valor é pago na próxima janela de reembolso.",
            ),
            (
                "Analise a política de reembolso e me diga o que mudou neste ano.",
                "Mudaram três pontos: o prazo para lançar caiu de 60 para 30 dias, refeição passou a ter teto por cidade e quilometragem agora exige o trajeto no mapa. O resto segue igual ao ano passado.",
            ),
            (
                "Tem um teto para reembolso de refeição em viagem a trabalho?",
                "Sim. O teto de refeição em viagem é de R$ 90,00 por dia nas capitais e R$ 70,00 nas demais cidades. O que passar disso é reembolsado só com justificativa aprovada pelo gestor.",
            ),
        ),
        continuacoes=(
            (
                "Qual o prazo para lançar um reembolso de despesas depois da compra?",
                "O reembolso precisa ser lançado em até 30 dias da data do comprovante. Depois disso, o portal de despesas bloqueia o pedido e só o Financeiro pode liberar com justificativa.",
            ),
            (
                "Compare reembolso por quilometragem com aluguel de carro numa visita de 300 km.",
                "Em 300 km, a quilometragem a R$ 1,20 por km dá R$ 360,00. O aluguel de um dia com combustível sai perto de R$ 320,00, então para viagens acima de 250 km o aluguel tende a compensar.",
            ),
            (
                "Que comprovante vale para reembolso de despesa com táxi?",
                "Vale recibo com data, valor, origem e destino, ou o comprovante do aplicativo de transporte. Recibo em branco preenchido à mão só com aprovação extra do gestor.",
            ),
            (
                "Escreva um parecer sobre um reembolso de jantar com cliente acima do teto.",
                "Parecer: o jantar com cliente passou do teto em 40%, mas tem justificativa comercial e lista de participantes. Recomenda-se aprovar como exceção, com registro do motivo e ciência do diretor da área.",
            ),
            (
                "Quem aprova o reembolso de despesas quando o gestor está de férias?",
                "Quando o gestor está de férias, o pedido vai para o substituto indicado no portal de despesas. Se não houver substituto, sobe para o gestor imediatamente acima.",
            ),
            (
                "Faça uma análise dos reembolsos recusados no trimestre e os motivos mais comuns.",
                "No trimestre, quase metade das recusas foi por comprovante ilegível ou sem data. Em seguida vêm lançamento fora do prazo de 30 dias e despesa sem centro de custo. Uma orientação rápida às equipes cortaria boa parte delas.",
            ),
            (
                "Posso pedir reembolso de despesa de internet de casa em home office?",
                "A internet de casa não é reembolsada por pedido avulso. Quem está em home office recebe o auxílio fixo mensal na folha, que já cobre internet e energia.",
            ),
            (
                "Monte um relatório dos reembolsos de despesas por área no semestre.",
                "Rascunho do relatório: Comercial concentra 55% dos reembolsos, puxado por viagens; Operações vem com 25%, quase tudo quilometragem; as demais áreas somam 20%. O valor médio por pedido subiu 8% no semestre.",
            ),
            (
                "Em quanto tempo o reembolso aprovado cai na conta?",
                "Reembolso aprovado até quarta-feira é pago na sexta da mesma semana. Aprovação depois de quarta vai para o pagamento da sexta seguinte.",
            ),
            (
                "Proponha uma estratégia para reduzir o tempo de aprovação dos reembolsos.",
                "Três medidas: aprovação automática abaixo de R$ 100,00 com comprovante válido, lembrete ao gestor depois de dois dias parado e conferência do Financeiro por amostragem. A meta é aprovar em até três dias úteis.",
            ),
            (
                "Perdi o comprovante de um reembolso de despesa. O que eu faço?",
                "Peça a segunda via ao estabelecimento ou o extrato do cartão com a transação. Sem nenhum comprovante, preencha a declaração de despesa no portal, que precisa da assinatura do gestor.",
            ),
            (
                "Compare os gastos de reembolso deste ano com os do ano passado por categoria.",
                "Neste ano, hospedagem subiu 12% e refeição 9%, enquanto quilometragem caiu 15% com mais reuniões remotas. No total, o reembolso ficou 3% acima do ano passado.",
            ),
            (
                "Como lanço um reembolso de despesa em moeda estrangeira?",
                "Lance o valor na moeda original e anexe a fatura do cartão ou o comprovante de câmbio. O portal converte pela taxa do dia da compra, a não ser que o comprovante de câmbio mostre outra.",
            ),
            (
                "Escreva um plano detalhado para migrar os reembolsos em papel para o portal.",
                "Plano: mês 1, cadastrar todos os centros de custo e gestores no portal; mês 2, piloto com Comercial; mês 3, abrir para todas as áreas e parar de receber papel. Em cada fase, um treinamento curto e um ponto de contato no Financeiro.",
            ),
        ),
        anexos=(
            (
                "politica-reembolso-2026.pdf",
                "Política de reembolso 2026: prazo de 30 dias para lançamento, teto diário de refeição de R$ 90,00 nas capitais e quilometragem a R$ 1,20 por km com trajeto anexado.",
                "Segue em anexo a política de reembolso. Qual o valor por km rodado?",
                "Pela política em anexo, a quilometragem é reembolsada a R$ 1,20 por km, com o trajeto anexado ao pedido. O lançamento continua com prazo de 30 dias.",
            ),
            (
                "pedido-reembolso-feira.pdf",
                "Pedido de reembolso da feira do setor: hotel de três noites R$ 1.350,00, refeições R$ 310,00 e transporte R$ 180,00. Total de R$ 1.840,00, sem comprovante do transporte.",
                "Pode conferir o pedido de reembolso da feira em anexo antes de eu enviar?",
                "O pedido soma R$ 1.840,00 e as refeições ficam dentro do teto para três dias. Falta o comprovante do transporte de R$ 180,00; sem ele, essa parte será recusada.",
            ),
        ),
        fechos=(
            (
                "O reembolso do colaborador de CPF 000.000.000-00 foi pago na última sexta?",
                "O status do pagamento aparece no portal de despesas; se o pedido foi aprovado até quarta, saiu na sexta.",
            ),
            (
                "O restaurante de CNPJ 00.000.000/0000-00 pode emitir nota para reembolso de refeição?",
                "Qualquer restaurante pode emitir a nota ou o cupom fiscal; para o reembolso valem data, valor e identificação do estabelecimento.",
            ),
        ),
        anexo_cpf=(
            "declaracao-despesa-sem-comprovante.pdf",
            "Declaração de despesa sem comprovante do colaborador CPF 000.000.000-00: estacionamento em visita a cliente, R$ 45,00, comprovante extraviado.",
            "Essa declaração de despesa sem comprovante está completa?",
            "A declaração traz o motivo, o valor de R$ 45,00 e a situação do comprovante extraviado. Para valer, falta a assinatura do gestor, que é obrigatória nesse tipo de declaração.",
        ),
    ),
    Tema(
        nome="Contas a pagar",
        aberturas=(
            (
                "Quais são os dias de pagamento a fornecedor na semana?",
                "Os pagamentos a fornecedor saem às terças e sextas. O título precisa estar aprovado até o dia útil anterior para entrar no lote.",
            ),
            (
                "Faça uma análise dos títulos a pagar que vencem nos próximos 30 dias.",
                "Nos próximos 30 dias vencem cerca de 140 títulos, com concentração na segunda quinzena por causa dos aluguéis e da folha de terceiros. Vale antecipar a aprovação desses para não apertar o lote do dia 20.",
            ),
            (
                "Um fornecedor ligou cobrando um boleto. Como vejo se já pagamos?",
                "Consulte o título pelo número da nota no sistema de contas a pagar. Se estiver baixado, o comprovante fica anexado ao título e pode ser enviado ao fornecedor.",
            ),
        ),
        continuacoes=(
            (
                "Qual a alçada para aprovar pagamento a fornecedor?",
                "Até R$ 10 mil aprova o gestor da área; de R$ 10 mil a R$ 50 mil, o gestor e o coordenador financeiro; acima disso, também o diretor financeiro.",
            ),
            (
                "Compare pagar o fornecedor à vista com desconto de 2% ou no prazo de 45 dias.",
                "Com o caixa acima da reserva mínima, o desconto de 2% à vista rende mais do que manter o dinheiro aplicado por 45 dias. Se o caixa estiver apertado, o prazo preserva liquidez e vale mais.",
            ),
            (
                "O que acontece se um título a pagar for aprovado depois do horário do lote?",
                "Título aprovado depois das 14h do dia anterior fica para o lote seguinte. Se o vencimento for antes, o pagamento atrasa e pode gerar multa, então avise o Financeiro na hora.",
            ),
            (
                "Analise o risco de pagarmos duplicado o mesmo fornecedor no contas a pagar.",
                "O risco existe quando a mesma nota entra por boleto e por pedido separado. A trava de número de nota por fornecedor cobre a maioria dos casos; falta conferir notas com série diferente.",
            ),
            (
                "Como cadastro os dados bancários de um fornecedor novo?",
                "Os dados bancários entram pelo formulário de cadastro de fornecedor, com comprovante da conta em nome do próprio fornecedor. O cadastro é validado por uma segunda pessoa do Financeiro.",
            ),
            (
                "Esse pagamento segue a cláusula de multa por atraso do fornecedor de limpeza?",
                "Pela cláusula, o atraso gera multa de 2% e juros de 1% ao mês, contados a partir do quinto dia de atraso. Se o pagamento sair dentro desse prazo, não há multa.",
            ),
            (
                "Fornecedor pode trocar a conta de recebimento por e-mail?",
                "Não. Troca de conta só com o formulário de cadastro assinado e confirmação por telefone no número que já temos. Pedido só por e-mail é tratado como tentativa de fraude.",
            ),
            (
                "Monte um relatório de títulos a pagar vencidos e o motivo de cada atraso.",
                "Rascunho: 12 títulos vencidos, somando cerca de R$ 85 mil. Oito estão parados por falta de aprovação da área, três por divergência entre pedido e nota e um por dado bancário inválido. Proposta: cobrar as áreas toda segunda.",
            ),
            (
                "Como faço um pagamento urgente fora dos dias de lote?",
                "Abra o pedido de pagamento urgente no portal com a justificativa e a aprovação do coordenador financeiro. Pagamento fora do lote sai em até quatro horas úteis.",
            ),
            (
                "Proponha uma estratégia para negociar prazos maiores com fornecedores.",
                "Comece pelos 20 fornecedores de maior volume e ofereça previsibilidade em troca de prazo: pagamento sempre no mesmo dia e volume mínimo anual. Passar de 30 para 45 dias nesses fornecedores melhora bastante o caixa.",
            ),
            (
                "O que fazer quando a nota do fornecedor vem com valor diferente do pedido?",
                "Não lance a nota. Devolva ao comprador para alinhar com o fornecedor: ou sai uma nota corrigida, ou o pedido é ajustado com aprovação da área.",
            ),
            (
                "Escreva um parecer sobre pagar adiantado um fornecedor novo.",
                "Parecer: adiantamento a fornecedor novo tem risco de entrega. Recomenda-se limitar a 30% do pedido, exigir nota antes do saldo e registrar o adiantamento em conta própria até a entrega.",
            ),
            (
                "Como registro um pagamento parcial de nota no contas a pagar?",
                "Baixe o título pelo valor pago e deixe o saldo em aberto com o mesmo vencimento ou com a nova data combinada. No histórico, cite a parcela e o acordo com o fornecedor.",
            ),
            (
                "Analise o prazo médio de pagamento deste trimestre e o efeito no caixa.",
                "O prazo médio de pagamento ficou em 38 dias no trimestre, três a mais que no anterior. Isso segurou cerca de uma semana de compras no caixa, sem atrasos registrados.",
            ),
        ),
        anexos=(
            (
                "lote-pagamentos-sexta.pdf",
                "Lote de pagamentos da sexta: 46 títulos, total de R$ 312.400,00. Três títulos sem aprovação do coordenador e um com conta bancária alterada nesta semana.",
                "Pode revisar o lote de pagamentos da sexta em anexo antes de liberar?",
                "O lote tem 46 títulos e soma R$ 312.400,00. Segure os três sem aprovação do coordenador e confirme por telefone o título com conta bancária alterada nesta semana antes de liberar.",
            ),
            (
                "aging-contas-pagar.pdf",
                "Posição de contas a pagar: R$ 520 mil a vencer em 30 dias, R$ 180 mil entre 31 e 60 dias e R$ 22 mil vencidos há mais de 15 dias.",
                "Segue em anexo a posição de contas a pagar. O que preocupa mais?",
                "O que preocupa são os R$ 22 mil vencidos há mais de 15 dias, que já podem gerar multa e bloqueio de fornecimento. Os R$ 520 mil dos próximos 30 dias pedem atenção ao caixa da segunda quinzena.",
            ),
        ),
        fechos=(
            (
                "O prestador autônomo de CPF 000.000.000-00 já recebeu o pagamento do serviço de outubro?",
                "Para conferir, busque o título pelo recibo do serviço; se estiver baixado, o comprovante fica anexado nele.",
            ),
            (
                "Quanto temos em aberto com o fornecedor de CNPJ 00.000.000/0000-00?",
                "O saldo em aberto aparece na consulta de títulos por fornecedor no contas a pagar, separado em vencidos e a vencer.",
            ),
        ),
        anexo_cpf=(
            "recibo-prestador-autonomo.pdf",
            "Recibo de pagamento a autônomo, CPF 000.000.000-00: serviço de manutenção elétrica, R$ 2.800,00, com retenção de imposto de renda e contribuição previdenciária.",
            "Esse recibo de autônomo pode ir para pagamento?",
            "O recibo traz o serviço, o valor de R$ 2.800,00 e as retenções de imposto de renda e de contribuição previdenciária. Pode ir para pagamento, com o valor líquido e as guias das retenções programadas.",
        ),
    ),
    Tema(
        nome="Contas a receber e cobrança",
        aberturas=(
            (
                "Quantos dias depois do vencimento começa a cobrança de um cliente?",
                "A cobrança começa no primeiro dia útil após o vencimento, com um e-mail automático. No quinto dia vem o contato por telefone e, no décimo quinto, a carta formal.",
            ),
            (
                "Compare a inadimplência deste semestre com a do semestre passado, por favor.",
                "A inadimplência acima de 30 dias subiu de 2,8% para 3,4% da carteira. O aumento está concentrado em clientes pequenos de serviços; os grandes seguem pagando em dia.",
            ),
            (
                "Um cliente pediu para pagar uma fatura em três parcelas. Pode?",
                "Pode, desde que o parcelamento seja aprovado pelo coordenador de crédito e cobrança. Acima de três parcelas ou com fatura vencida há mais de 60 dias, precisa também do diretor financeiro.",
            ),
        ),
        continuacoes=(
            (
                "Qual a multa e os juros cobrados do cliente em fatura atrasada?",
                "A fatura atrasada tem multa de 2% e juros de 1% ao mês, proporcionais aos dias de atraso. Os valores saem calculados no boleto atualizado.",
            ),
            (
                "Faça uma análise dos dez clientes com maior saldo vencido na cobrança.",
                "Os dez maiores saldos vencidos somam 60% do total em atraso. Seis deles atrasam por disputa de medição de serviço, não por falta de caixa; resolver a medição destrava boa parte do valor.",
            ),
            (
                "Como emito a segunda via do boleto para um cliente em cobrança?",
                "Gere a segunda via no sistema de contas a receber pelo número da fatura. Se o vencimento passou, o boleto sai com multa e juros já calculados.",
            ),
            (
                "Escreva uma estratégia de cobrança para clientes com atraso acima de 60 dias.",
                "Estratégia: contato direto com o financeiro do cliente, proposta de acordo com parcelamento curto e suspensão de novos pedidos até o acordo. Sem resposta em 30 dias, o caso vai para cobrança externa.",
            ),
            (
                "Quem decide suspender o fornecimento para um cliente inadimplente?",
                "A suspensão é decidida pelo coordenador de crédito e cobrança, com ciência do gestor comercial da conta. Clientes estratégicos exigem também o aval do diretor financeiro.",
            ),
            (
                "Monte um relatório semanal de contas a receber para o diretor financeiro.",
                "Rascunho: carteira total, valor a vencer na semana, vencidos por faixa de atraso e os cinco maiores devedores com a última ação de cobrança. Fecha com a previsão de recebimento da semana seguinte.",
            ),
            (
                "Como registro um acordo de parcelamento no contas a receber?",
                "Cancele a fatura original e gere as parcelas do acordo, cada uma com o próprio vencimento. No histórico, cite a fatura de origem e a aprovação do acordo.",
            ),
            (
                "Analise se vale oferecer desconto para o cliente pagar antes do vencimento.",
                "Um desconto de 1,5% para pagamento dez dias antes custa menos que a taxa de captação de curto prazo. Faz sentido para clientes grandes e em meses de caixa apertado.",
            ),
            (
                "Quando um título vencido vira perda no contas a receber?",
                "Título vencido há mais de 180 dias, sem acordo nem garantia, é provisionado como perda. A baixa definitiva só acontece depois de esgotada a cobrança.",
            ),
            (
                "Preciso de um parecer sobre a renegociação proposta pelo cliente de transporte.",
                "Parecer: a proposta de pagar a dívida em dez parcelas sem juros alonga demais o prazo. Recomenda-se contraproposta em seis parcelas com juros reduzidos e entrada de 20%.",
            ),
            (
                "Escreva um e-mail cordial de lembrete de fatura vencida há cinco dias.",
                "Rascunho: \"Olá, notamos que a fatura de novembro venceu há cinco dias e ainda não identificamos o pagamento. Se já pagou, pode desconsiderar; se não, segue a segunda via atualizada. Qualquer dúvida, estamos à disposição.\"",
            ),
            (
                "Compare a cobrança por e-mail automático com a cobrança por telefone.",
                "O e-mail automático resolve a maioria dos atrasos curtos, a custo quase zero. O telefone recupera mais nos atrasos acima de 15 dias, mas toma tempo da equipe; o melhor é usar os dois em sequência.",
            ),
            (
                "O cliente pagou a fatura com valor menor. Como baixo a diferença?",
                "Baixe o valor recebido e deixe a diferença em aberto na mesma fatura. Avise o cliente; se a diferença for abatimento combinado, registre como desconto concedido com a aprovação.",
            ),
            (
                "Analise o prazo médio de recebimento por segmento de cliente.",
                "Indústria paga em média em 42 dias, varejo em 35 e serviços em 51. O segmento de serviços puxa o prazo médio para cima e merece atenção na próxima revisão de crédito.",
            ),
        ),
        anexos=(
            (
                "carteira-vencida-novembro.pdf",
                "Carteira vencida em novembro: R$ 410 mil no total, sendo R$ 250 mil até 30 dias, R$ 110 mil de 31 a 90 dias e R$ 50 mil acima de 90 dias.",
                "Segue em anexo a carteira vencida de novembro. Onde a cobrança deve focar?",
                "O foco deve ser a faixa de 31 a 90 dias, com R$ 110 mil, que ainda tem boa chance de recuperação. Os R$ 50 mil acima de 90 dias pedem acordo ou provisão para perda.",
            ),
            (
                "proposta-acordo-cliente.pdf",
                "Proposta de acordo do cliente: dívida de R$ 36.000,00 paga em seis parcelas mensais de R$ 6.000,00, sem multa e com juros de 0,5% ao mês.",
                "O cliente mandou a proposta de acordo em anexo. Dá para aceitar?",
                "A proposta paga os R$ 36.000,00 em seis parcelas de R$ 6.000,00, sem multa e com juros de 0,5% ao mês. Está dentro da alçada do coordenador; dá para aceitar, pedindo a primeira parcela antes de liberar novos pedidos.",
            ),
        ),
        fechos=(
            (
                "O cliente pessoa física de CPF 000.000.000-00 está com fatura em atraso?",
                "A situação do cliente aparece na consulta de faturas por cliente no contas a receber, com o histórico de cobrança.",
            ),
            (
                "Qual o saldo vencido do cliente de CNPJ 00.000.000/0000-00 na cobrança?",
                "O saldo vencido sai da consulta por cliente, separado por faixa de atraso e com a última ação de cobrança registrada.",
            ),
        ),
        anexo_cpf=(
            "termo-acordo-pessoa-fisica.pdf",
            "Termo de acordo de dívida, devedor CPF 000.000.000-00: saldo de R$ 3.600,00 em quatro parcelas de R$ 900,00, com primeiro vencimento no dia 10.",
            "O termo de acordo deste PDF está certo para eu registrar?",
            "O termo traz saldo de R$ 3.600,00 em quatro parcelas de R$ 900,00, que fecham a conta, com o primeiro vencimento no dia 10. Pode registrar as quatro parcelas e cancelar a fatura original.",
        ),
    ),
    Tema(
        nome="Conciliação bancária",
        aberturas=(
            (
                "Com que frequência fazemos a conciliação bancária aqui?",
                "A conciliação bancária é diária nas contas de movimento e mensal nas contas de aplicação. As diferenças do dia precisam estar explicadas até o meio-dia seguinte.",
            ),
            (
                "Analise por que a conciliação da conta de movimento não fecha há uma semana.",
                "A diferença vem de tarifas bancárias não lançadas e de dois recebimentos por transferência sem identificação do cliente. Lançadas as tarifas e identificados os recebimentos, a conta volta a fechar.",
            ),
            (
                "Achei uma diferença de centavos na conciliação. Preciso investigar?",
                "Diferença de até R$ 1,00 pode ser ajustada em conta de arredondamento, com histórico. Acima disso, investigue: quase sempre é tarifa ou juros não lançados.",
            ),
        ),
        continuacoes=(
            (
                "Onde baixo o extrato bancário para a conciliação?",
                "O extrato é importado todo dia cedo para o sistema financeiro. Se faltar algum dia, baixe o arquivo no portal do banco da empresa e importe manualmente.",
            ),
            (
                "Compare a conciliação manual com a importação automática do extrato.",
                "A manual dá controle linha a linha, mas toma cerca de três horas por dia. A automática concilia sozinha a maioria dos lançamentos e deixa só as exceções, o que corta o tempo para menos de uma hora.",
            ),
            (
                "Como lanço uma tarifa bancária que apareceu na conciliação?",
                "Lance a tarifa como despesa financeira, na data do extrato, com o histórico da cobrança. Tarifas recorrentes podem virar regra automática na importação.",
            ),
            (
                "Faça uma análise das pendências de conciliação acima de 30 dias.",
                "As pendências acima de 30 dias são, em sua maioria, recebimentos sem identificação e cheques antigos não compensados. Juntos somam menos de 1% do movimento, mas se arrastam por falta de dono.",
            ),
            (
                "Quem assina a conciliação bancária mensal?",
                "A conciliação mensal é feita pelo analista de tesouraria e revisada e assinada pelo coordenador financeiro. Fica arquivada junto do pacote de fechamento.",
            ),
            (
                "Escreva um relatório das diferenças de conciliação encontradas em novembro.",
                "Rascunho: em novembro, 18 diferenças foram encontradas na conciliação. Onze eram tarifas não lançadas, cinco recebimentos sem identificação e duas duplicidades de lançamento. Todas foram resolvidas até o fechamento.",
            ),
            (
                "O que faço com um depósito na conta que ninguém sabe de onde veio?",
                "Lance o depósito em conta transitória de recebimentos a identificar e peça ao banco os dados do depositante. Avise o contas a receber para cruzar com as faturas em aberto.",
            ),
            (
                "Analise o risco de deixar a conciliação da conta de aplicação só no fim do mês.",
                "O risco é perder um resgate ou um rendimento lançado errado por várias semanas. Como a conta de aplicação mexe pouco, o risco é baixo; uma conferência semanal rápida já resolve.",
            ),
            (
                "Como trato um cheque emitido que nunca foi compensado?",
                "Depois de seis meses sem compensar, o cheque é estornado e o valor volta como obrigação com o beneficiário. Antes disso, tente contato para saber se ele ainda será depositado.",
            ),
            (
                "Proponha uma estratégia para zerar as pendências antigas de conciliação.",
                "Distribua as pendências por dono, com prazo de 15 dias para cada um. O que não for explicado no prazo vai para ajuste aprovado pelo coordenador, com registro do motivo.",
            ),
            (
                "Qual conta transitória uso na conciliação para valores a identificar?",
                "Use a conta de recebimentos a identificar para entradas e a de pagamentos a identificar para saídas. As duas devem estar zeradas no fechamento do mês.",
            ),
            (
                "Compare as tarifas cobradas pelas duas contas de movimento da empresa.",
                "Uma das contas cobra pacote fixo mensal e a outra cobra por transação. Com o volume atual, o pacote fixo sai cerca de 30% mais barato; vale concentrar os pagamentos nela.",
            ),
            (
                "A conciliação do cartão corporativo também é feita pela tesouraria?",
                "Não. A conciliação do cartão corporativo é feita pela equipe de despesas, que cruza a fatura com os lançamentos do portal. A tesouraria só concilia o débito da fatura na conta.",
            ),
            (
                "Reescreva o documento de procedimento de conciliação diária em cinco passos.",
                "1) Importar o extrato do dia. 2) Rodar a conciliação automática. 3) Tratar as exceções. 4) Lançar tarifas e rendimentos. 5) Registrar as pendências com dono e prazo até o meio-dia seguinte.",
            ),
        ),
        anexos=(
            (
                "extrato-conta-movimento.pdf",
                "Extrato da conta de movimento de 1 a 15 de novembro: saldo final de R$ 845.300,00, três tarifas de R$ 38,50 e um crédito de R$ 12.000,00 sem identificação.",
                "Segue em anexo o extrato da quinzena. O que preciso lançar para conciliar?",
                "Lance as três tarifas de R$ 38,50 como despesa financeira e coloque o crédito de R$ 12.000,00 em recebimentos a identificar. Com isso, o saldo de R$ 845.300,00 deve bater com o sistema.",
            ),
            (
                "conciliacao-outubro-pendencias.pdf",
                "Conciliação de outubro: saldo do banco R$ 1.204.000,00, saldo contábil R$ 1.201.500,00. Diferença explicada por cheque não compensado de R$ 2.500,00.",
                "A conciliação de outubro em anexo está fechada?",
                "Está fechada: os R$ 2.500,00 entre o saldo do banco e o contábil são exatamente o cheque ainda não compensado. Só acompanhe esse cheque nas próximas conciliações.",
            ),
        ),
        fechos=(
            (
                "Entrou uma transferência do CPF 000.000.000-00 na conta. Como identifico?",
                "Lance em recebimentos a identificar e peça ao contas a receber para cruzar o valor com as faturas em aberto de pessoas físicas.",
            ),
            (
                "O débito do CNPJ 00.000.000/0000-00 no extrato é de algum título a pagar?",
                "Procure no contas a pagar um título baixado na mesma data e valor; se não achar, o débito vai para pagamentos a identificar.",
            ),
        ),
        anexo_cpf=(
            "comprovante-deposito-identificado.pdf",
            "Comprovante de depósito de R$ 1.150,00 feito pelo depositante CPF 000.000.000-00, referente à devolução de adiantamento de viagem.",
            "Esse comprovante explica o depósito sem identificação da conciliação?",
            "Explica: o comprovante mostra um depósito de R$ 1.150,00 para devolver adiantamento de viagem. Tire o valor de recebimentos a identificar e baixe o adiantamento do colaborador.",
        ),
    ),
    Tema(
        nome="Orçamento e previsão",
        aberturas=(
            (
                "Quando abre o ciclo de orçamento do ano que vem?",
                "O ciclo de orçamento abre em setembro, com as premissas da diretoria. As áreas entregam as propostas em outubro e a versão final é aprovada em novembro.",
            ),
            (
                "Faça uma análise do realizado contra o orçado até outubro.",
                "Até outubro, a receita está 2% abaixo do orçado e a despesa 1% acima, puxada por viagens e consultorias. O resultado acumulado fica 7% abaixo do planejado, recuperável se novembro e dezembro vierem no orçado.",
            ),
            (
                "Como peço remanejamento de verba de uma linha do orçamento para outra?",
                "Abra o pedido de remanejamento no portal de orçamento com as duas linhas, o valor e o motivo. Dentro da mesma área, aprova o gestor; entre áreas, o controller.",
            ),
        ),
        continuacoes=(
            (
                "Qual a diferença entre orçamento e previsão no nosso processo?",
                "O orçamento é fixado em novembro e não muda no ano. A previsão é revisada a cada trimestre com o que já aconteceu e o que se espera até dezembro.",
            ),
            (
                "Compare a previsão do terceiro trimestre com o orçamento original.",
                "A previsão do terceiro trimestre baixou a receita em 3% em relação ao orçamento e manteve a despesa. A margem prevista caiu cerca de dois pontos percentuais.",
            ),
            (
                "Quem aprova despesa fora do orçamento no meio do ano?",
                "Despesa fora do orçamento até R$ 20 mil é aprovada pelo controller; acima disso, pelo diretor financeiro. Em ambos os casos é preciso indicar de onde sai a verba.",
            ),
            (
                "Monte um relatório de desvios do orçamento por área no trimestre.",
                "Rascunho: Comercial gastou 8% acima por viagens, Operações ficou 3% abaixo com frete renegociado e TI 5% acima por licenças. Recomenda-se rever a verba de viagens e antecipar a renovação de licenças.",
            ),
            (
                "Até quando posso revisar a previsão da minha área neste trimestre?",
                "A revisão da previsão fica aberta até o décimo dia útil depois do fim do trimestre. Depois disso, os números são consolidados e mudam só na próxima revisão.",
            ),
            (
                "Escreva uma estratégia para cortar 5% das despesas no orçamento sem afetar a operação.",
                "Comece por viagens, eventos e consultorias, que respondem por boa parte do que é ajustável. Renegocie os três maiores contratos de serviço e congele reposições não críticas por um trimestre.",
            ),
            (
                "Que premissa de inflação usamos no orçamento deste ano?",
                "O orçamento deste ano usa 4,5% de inflação para reajuste de despesas gerais. Salários seguem a data-base e aluguéis o índice de cada contrato.",
            ),
            (
                "Analise se a previsão de receita do quarto trimestre está otimista.",
                "A previsão do quarto trimestre supõe crescimento de 9% sobre o terceiro, acima da média dos últimos três anos, de 5%. Parece otimista; uma faixa de 5% a 6% é mais prudente.",
            ),
            (
                "Como lanço no orçamento uma contratação que entra no meio do ano?",
                "Lance o salário e os encargos só a partir do mês de entrada, com a provisão de férias e décimo terceiro proporcional. O portal de orçamento calcula os encargos pelo cargo.",
            ),
            (
                "Preciso de um plano detalhado para o ciclo de orçamento do ano que vem.",
                "Plano: premissas aprovadas até 15 de setembro; propostas das áreas até 20 de outubro; rodada de ajuste com cada gestor na primeira semana de novembro; aprovação final na reunião de diretoria do fim de novembro.",
            ),
            (
                "Posso usar no ano seguinte a verba do orçamento que sobrou?",
                "Não. A verba que sobra no orçamento não passa para o ano seguinte. Se o gasto só foi adiado, ele precisa entrar de novo na proposta do próximo ciclo.",
            ),
            (
                "Compare o orçamento de base zero com o incremental para a nossa empresa.",
                "O base zero obriga cada área a justificar tudo e costuma achar mais cortes, mas toma muito tempo. O incremental é rápido e repete vícios; uma saída é base zero só nas linhas discricionárias.",
            ),
            (
                "Onde vejo o saldo disponível do orçamento da minha área?",
                "O saldo aparece no painel do portal de orçamento, por linha e por mês, já descontando pedidos aprovados ainda não pagos.",
            ),
            (
                "Escreva um parecer sobre o pedido de verba extra de marketing.",
                "Parecer: o pedido de verba extra de marketing traz retorno estimado, mas sem base em campanhas anteriores. Recomenda-se aprovar metade agora e liberar o restante se as metas do primeiro mês forem batidas.",
            ),
        ),
        anexos=(
            (
                "orcamento-proposta-ti.pdf",
                "Proposta de orçamento de TI: R$ 1,8 milhão no ano, sendo 60% licenças, 25% equipe terceirizada e 15% equipamentos. Crescimento de 14% sobre o ano corrente.",
                "Segue em anexo a proposta de orçamento de TI. Ela está dentro da premissa?",
                "A proposta de TI soma R$ 1,8 milhão e cresce 14% sobre o ano corrente, bem acima da premissa de 4,5%. As licenças, com 60% do total, são o primeiro lugar para pedir revisão.",
            ),
            (
                "previsao-receita-trimestral.pdf",
                "Previsão de receita: R$ 12,4 milhões no primeiro trimestre, R$ 13,1 milhões no segundo, R$ 13,0 milhões no terceiro e R$ 14,2 milhões no quarto.",
                "Pode resumir a previsão de receita trimestral do PDF em anexo?",
                "A previsão soma R$ 52,7 milhões no ano. A receita sobe do primeiro para o segundo trimestre, fica estável no terceiro e cresce no quarto, que concentra a maior parte do resultado.",
            ),
        ),
        fechos=(
            (
                "O colaborador de CPF 000.000.000-00 está no orçamento de pessoal da minha área?",
                "A lista de pessoas orçadas fica no módulo de pessoal do portal de orçamento, por centro de custo.",
            ),
            (
                "Quanto orçamos para o fornecedor de CNPJ 00.000.000/0000-00 neste ano?",
                "O valor orçado por fornecedor está na linha de despesa correspondente do portal, com o realizado ao lado.",
            ),
        ),
        anexo_cpf=(
            "orcamento-contratacao-individual.pdf",
            "Simulação de custo de contratação para o candidato CPF 000.000.000-00: salário de R$ 7.500,00, custo mensal total de R$ 12.100,00 com encargos e benefícios, entrada em março.",
            "Essa simulação de contratação cabe no orçamento da minha área?",
            "A simulação dá custo mensal de R$ 12.100,00 a partir de março, cerca de R$ 121 mil no ano. Confira no painel se a linha de pessoal tem esse saldo; se não tiver, peça remanejamento antes da oferta.",
        ),
    ),
    Tema(
        nome="Impostos e notas fiscais",
        aberturas=(
            (
                "Qual o prazo para pedir a emissão de uma nota fiscal de serviço?",
                "O pedido de nota de serviço precisa chegar ao Financeiro até dois dias úteis antes da data em que o cliente quer receber. Notas pedidas no último dia útil do mês saem no mês seguinte.",
            ),
            (
                "Compare as retenções de imposto em nota de serviço e em nota de produto.",
                "Na nota de serviço, o tomador costuma reter imposto de renda, contribuições federais e, conforme o município, o ISS. Na nota de produto não há essas retenções; o ICMS e o IPI vêm destacados na própria nota.",
            ),
            (
                "Recebi uma nota com o imposto destacado errado. O que faço?",
                "Não lance a nota. Peça ao fornecedor o cancelamento e a emissão de uma nova, ou uma carta de correção se o erro não mudar valor de imposto.",
            ),
        ),
        continuacoes=(
            (
                "Quais impostos são retidos na nota de um prestador de serviço?",
                "Em geral retemos imposto de renda, as contribuições federais e, quando o serviço é tributado no município do tomador, o ISS. A tabela de retenções por tipo de serviço está no manual fiscal.",
            ),
            (
                "Faça uma análise das notas de entrada lançadas com retenção errada no semestre.",
                "No semestre, 23 notas foram lançadas com retenção errada, quase todas de serviços de manutenção sem o ISS retido. A causa é o cadastro do serviço sem o código certo; corrigir o cadastro resolve.",
            ),
            (
                "Qual o vencimento das guias de impostos retidos?",
                "As guias das contribuições federais e do imposto de renda retidos vencem no dia 20 do mês seguinte. O ISS retido segue o calendário de cada município, em geral no dia 10.",
            ),
            (
                "Compare o custo tributário de contratar um serviço como pessoa jurídica ou autônomo.",
                "Contratar autônomo gera contribuição previdenciária patronal de 20% sobre o valor, além das retenções. Com pessoa jurídica, a empresa só retém e não tem esse encargo, o que costuma sair mais barato.",
            ),
            (
                "Como cancelo uma nota fiscal emitida para cliente?",
                "Peça o cancelamento ao Financeiro com o motivo e o aceite do cliente. Dentro do prazo do município ou da nota eletrônica, o cancelamento é direto; fora dele, é preciso emitir nota de devolução.",
            ),
            (
                "Escreva um parecer sobre a cobrança de ISS que o município mandou.",
                "Parecer: a cobrança trata de serviço prestado em outro município, onde o ISS já foi recolhido. Recomenda-se contestar com a nota e a guia paga, dentro do prazo de defesa de 30 dias.",
            ),
            (
                "Quem confere as notas fiscais antes do lançamento?",
                "A equipe fiscal confere dados do fornecedor, código do serviço e retenções antes de liberar a nota para o contas a pagar. Nota com problema volta para o comprador.",
            ),
            (
                "Monte um relatório mensal de impostos recolhidos e a recolher.",
                "Rascunho: lista dos impostos do mês por tipo, valor apurado, retenções sofridas e o saldo a recolher com o vencimento de cada guia. Fecha com as pendências fiscais abertas e o responsável por cada uma.",
            ),
            (
                "Posso lançar uma nota fiscal emitida no mês passado neste mês?",
                "Pode, mas na competência do mês da emissão, se o período ainda estiver aberto. Se já fechou, lance no mês corrente e avise a equipe fiscal para ajustar a apuração.",
            ),
            (
                "Analise o impacto da mudança de alíquota de ISS do município no nosso custo.",
                "A alíquota de ISS passa de 2% para 3% nos serviços de limpeza e manutenção. Com o volume atual, isso aumenta o custo desses serviços em cerca de 1% ao ano.",
            ),
            (
                "O que é carta de correção e quando posso usar?",
                "A carta de correção ajusta dados da nota que não mudam valor, imposto nem destinatário, como endereço ou descrição. Para mudar valor ou imposto, só cancelando e emitindo outra.",
            ),
            (
                "Proponha uma estratégia para evitar multa por atraso em guias de imposto.",
                "Calendário fiscal único com alerta cinco dias antes de cada vencimento, guias geradas na semana anterior e um substituto definido para cada responsável. Pagamento de guia sempre no lote da terça.",
            ),
            (
                "Onde fica o arquivo XML das notas fiscais de entrada?",
                "Os XML das notas de entrada ficam no repositório fiscal, separados por mês e fornecedor. São guardados por cinco anos, como pede a legislação.",
            ),
            (
                "Escreva um relatório curto para a diretoria sobre a reforma tributária e nossas notas.",
                "Rascunho: a reforma troca gradualmente tributos sobre consumo por novos impostos sobre valor agregado, com transição de vários anos. Para nós, o efeito imediato é ajustar cadastros e notas fiscais; o impacto no custo ainda depende das regras finais.",
            ),
        ),
        anexos=(
            (
                "nota-servico-consultoria.pdf",
                "Nota fiscal de serviço de consultoria: valor bruto R$ 25.000,00, retenção de imposto de renda de 1,5% e de contribuições federais de 4,65%. ISS não retido.",
                "Segue em anexo a nota de consultoria. As retenções estão certas?",
                "As retenções de 1,5% de imposto de renda e 4,65% de contribuições sobre R$ 25.000,00 estão certas. Confira o ISS: se o serviço foi prestado no nosso município, ele deveria ter sido retido.",
            ),
            (
                "apuracao-impostos-novembro.pdf",
                "Apuração de novembro: ISS a recolher R$ 18.400,00, contribuições federais R$ 62.300,00 e imposto de renda retido de terceiros R$ 9.150,00.",
                "Pode me dizer o total de impostos a recolher da apuração em anexo?",
                "Pela apuração em anexo, o total a recolher em novembro é de R$ 89.850,00: R$ 18.400,00 de ISS, R$ 62.300,00 de contribuições federais e R$ 9.150,00 de imposto de renda retido.",
            ),
        ),
        fechos=(
            (
                "Preciso emitir o informe de rendimentos do autônomo de CPF 000.000.000-00. Qual o prazo?",
                "O informe de rendimentos do ano precisa ser entregue ao prestador até o fim de fevereiro do ano seguinte.",
            ),
            (
                "O fornecedor de CNPJ 00.000.000/0000-00 é optante do regime simplificado?",
                "A situação do regime aparece no cadastro do fornecedor e na própria nota; se for optante, as retenções federais mudam.",
            ),
        ),
        anexo_cpf=(
            "rpa-autonomo-novembro.pdf",
            "Recibo de pagamento a autônomo de novembro, CPF 000.000.000-00: serviço de tradução, R$ 4.000,00, retenção de imposto de renda pela tabela progressiva e de 11% de contribuição previdenciária.",
            "As retenções desse recibo de autônomo estão no lugar certo?",
            "O recibo retém 11% de contribuição previdenciária, R$ 440,00, e imposto de renda pela tabela progressiva sobre o valor de R$ 4.000,00. Está correto; lembre que a empresa ainda recolhe a parte patronal.",
        ),
    ),
    Tema(
        nome="Fluxo de caixa",
        aberturas=(
            (
                "Qual a reserva mínima de caixa que a empresa precisa manter?",
                "A reserva mínima é de 45 dias de despesas fixas, hoje perto de R$ 4 milhões. Abaixo disso, a tesouraria avisa o diretor financeiro e segura pagamentos não urgentes.",
            ),
            (
                "Faça uma análise do fluxo de caixa projetado para as próximas oito semanas.",
                "O caixa fica confortável até a sexta semana e aperta na sétima, com a folha, o décimo terceiro e os impostos no mesmo período. Vale antecipar recebíveis ou adiar compras não críticas para essa janela.",
            ),
            (
                "Como atualizo a projeção de fluxo de caixa da semana?",
                "Atualize toda segunda: entradas pelo contas a receber previsto, saídas pelo contas a pagar aprovado e folha e impostos pelo calendário. A diferença do realizado na semana anterior entra como ajuste.",
            ),
        ),
        continuacoes=(
            (
                "Qual a diferença entre fluxo de caixa e resultado contábil?",
                "O fluxo de caixa mostra quando o dinheiro entra e sai; o resultado contábil reconhece receitas e despesas pela competência. Um mês pode ter lucro e caixa negativo, por exemplo.",
            ),
            (
                "Compare o fluxo de caixa realizado de novembro com o projetado.",
                "Novembro fechou com caixa 6% abaixo do projetado. As entradas vieram no previsto, mas pagamentos urgentes fora do lote somaram mais que o esperado.",
            ),
            (
                "Onde aplico o excedente de caixa do mês?",
                "O excedente acima da reserva mínima vai para aplicação de liquidez diária, aprovada pela política de investimentos. Prazos maiores só com aval do diretor financeiro.",
            ),
            (
                "Escreva uma estratégia para atravessar o mês de dezembro com caixa apertado.",
                "Antecipe a cobrança dos maiores clientes, negocie para janeiro os pagamentos que permitem, concentre as compras no essencial e deixe uma linha de crédito pré-aprovada só para emergência.",
            ),
            (
                "Com que frequência a projeção de fluxo de caixa vai para a diretoria?",
                "A projeção semanal vai para o diretor financeiro toda segunda. A diretoria recebe a visão mensal, com treze semanas à frente, na primeira reunião do mês.",
            ),
            (
                "Monte um relatório de fluxo de caixa para a reunião de diretoria.",
                "Rascunho: saldo inicial, entradas e saídas do mês por grupo, saldo final contra a reserva mínima e a projeção das próximas treze semanas. Fecha com os riscos de caixa e as ações propostas.",
            ),
            (
                "Como entra o décimo terceiro na projeção de fluxo de caixa?",
                "O décimo terceiro entra em duas saídas: a primeira parcela até 30 de novembro e a segunda até 20 de dezembro, já com os encargos. Os dois valores vêm da folha estimada.",
            ),
            (
                "Analise se vale antecipar recebíveis para cobrir a folha de dezembro.",
                "A antecipação custa cerca de 1,6% ao mês sobre o valor. Se faltar caixa só por uma ou duas semanas, compensa mais usar a linha de crédito pré-aprovada, que sai mais barata no curto prazo.",
            ),
            (
                "Quem pode autorizar o uso da linha de crédito da empresa?",
                "O uso da linha de crédito é autorizado pelo diretor financeiro, com ciência do diretor-presidente quando passar de R$ 1 milhão.",
            ),
            (
                "Preciso de um plano detalhado para projetar o fluxo de caixa de treze semanas.",
                "Plano: carteira a receber por vencimento, com histórico de atraso por cliente; títulos a pagar aprovados e previstos; folha, impostos e aluguéis pelo calendário; e uma revisão semanal comparando projetado e realizado.",
            ),
            (
                "O que faço se o saldo de caixa ficar abaixo da reserva mínima?",
                "Avise o diretor financeiro no mesmo dia, segure pagamentos não urgentes e reforce a cobrança da semana. Se o saldo seguir abaixo por mais de uma semana, aciona-se o plano de contingência.",
            ),
            (
                "Compare o fluxo de caixa pelo método direto e pelo indireto.",
                "O direto lista entradas e saídas reais e é melhor para a gestão do dia a dia. O indireto parte do lucro e ajusta pelo que não é caixa, e serve mais para as demonstrações contábeis.",
            ),
            (
                "Como registro na projeção um recebimento que o cliente prometeu e não pagou?",
                "Tire o recebimento da semana prometida e coloque na próxima, marcado como em risco. Se for um cliente grande, avise a cobrança para confirmar a nova data.",
            ),
            (
                "Escreva um parecer sobre manter caixa em aplicação de liquidez diária ou de prazo.",
                "Parecer: com a reserva mínima apertada no fim do ano, recomenda-se manter tudo em liquidez diária até fevereiro. A partir daí, até 20% do excedente pode ir para aplicação de 90 dias.",
            ),
        ),
        anexos=(
            (
                "projecao-caixa-13-semanas.pdf",
                "Projeção de caixa de treze semanas: saldo inicial R$ 6,2 milhões, menor saldo de R$ 3,4 milhões na semana 7 e saldo final de R$ 5,8 milhões.",
                "Segue em anexo a projeção de caixa de treze semanas. Tem algum risco?",
                "O risco está na semana 7, quando o saldo cai para R$ 3,4 milhões, abaixo da reserva mínima de cerca de R$ 4 milhões. Depois disso o caixa se recupera e fecha em R$ 5,8 milhões.",
            ),
            (
                "fluxo-caixa-realizado-outubro.pdf",
                "Fluxo de caixa realizado de outubro: entradas de R$ 14,8 milhões, saídas de R$ 15,3 milhões, sendo R$ 1,1 milhão de compra de equipamentos não prevista.",
                "Pode explicar o fluxo de caixa realizado de outubro em anexo?",
                "Outubro teve saída líquida de R$ 500 mil: entradas de R$ 14,8 milhões contra saídas de R$ 15,3 milhões. Sem a compra não prevista de equipamentos, de R$ 1,1 milhão, o mês teria fechado positivo.",
            ),
        ),
        fechos=(
            (
                "O pagamento de rescisão do CPF 000.000.000-00 já está na projeção de caixa?",
                "Rescisões entram na projeção pela data de pagamento informada pelo RH; confira a linha de folha da semana correspondente.",
            ),
            (
                "Quando entra no caixa o recebimento do cliente de CNPJ 00.000.000/0000-00?",
                "A data prevista vem do vencimento da fatura no contas a receber, ajustada pelo histórico de atraso desse cliente.",
            ),
        ),
        anexo_cpf=(
            "rescisao-previsao-pagamento.pdf",
            "Previsão de pagamento de rescisão do colaborador CPF 000.000.000-00: valor líquido de R$ 18.700,00, com pagamento previsto em até dez dias do desligamento.",
            "Como coloco esse pagamento de rescisão na projeção de caixa?",
            "Lance R$ 18.700,00 na linha de folha da semana que cai dez dias depois do desligamento. Se a data exata ainda não estiver fechada, use a semana mais cedo, para não superestimar o caixa.",
        ),
    ),
)
