from switch.temas import Tema

TEMAS: tuple[Tema, ...] = (
    Tema(
        nome="Entregas e rotas",
        aberturas=(
            (
                "Qual o horário de corte para um pedido sair na rota do mesmo dia?",
                "O corte é às 11h para a rota da capital e às 9h para a rota do interior. Pedido faturado depois disso entra na carga do dia seguinte, salvo liberação do coordenador de expedição.",
            ),
            (
                "Preciso de uma análise das entregas atrasadas da rota do interior no último mês.",
                "No último mês a rota do interior teve 38 entregas atrasadas de 612, cerca de 6%. A maior parte veio de cliente fechado na primeira tentativa e de duas paradas longas no trecho da serra; vale rever a janela de horário desses pontos.",
            ),
            (
                "Como faço para incluir um cliente novo na roteirização semanal?",
                "Cadastre o endereço completo com janela de recebimento no sistema de roteirização até quinta-feira. Na sexta o planejador de rotas fecha a malha da semana seguinte e encaixa o cliente na rota mais próxima.",
            ),
        ),
        continuacoes=(
            (
                "Quantas paradas cabem por veículo na rota da capital?",
                "O padrão é até 22 paradas por veículo leve e 14 por caminhão toco, considerando o trânsito da manhã. Acima disso o motorista estoura a jornada e o planejador divide a rota.",
            ),
            (
                "Compare o custo por entrega da frota própria com o da transportadora na rota do interior.",
                "Na rota do interior a frota própria sai a cerca de R$ 41 por entrega e a transportadora cobra R$ 47, já com pedágio. A diferença cai quando a carga é baixa, porque a transportadora consolida com outros clientes.",
            ),
            (
                "O que fazer quando o cliente da rota não está no endereço na hora da entrega?",
                "O motorista registra a tentativa com foto da fachada e liga para o contato do pedido. Sem retorno em 15 minutos, segue a rota e a mercadoria volta para reentrega no dia útil seguinte.",
            ),
            (
                "Monte um plano detalhado para reduzir a quilometragem vazia nas rotas de retorno.",
                "Primeiro, mapear as rotas que voltam vazias por mais de 40% do trajeto. Depois, combinar coletas de devolução e de fornecedores nesses trechos e fixar um dia de retorno carregado. Por fim, medir a quilometragem vazia toda semana por 60 dias.",
            ),
            (
                "Quem libera uma entrega fora da janela de horário combinada com o cliente?",
                "Entrega fora da janela precisa do aval do coordenador de expedição, que confirma com o comercial se o cliente aceita. Sem esse aval o motorista não faz a parada.",
            ),
            (
                "Faça um relatório das ocorrências de avaria em entregas desta semana.",
                "Nesta semana foram 9 avarias em entregas: 5 por embalagem amassada, 3 por carga mal amarrada e 1 por queda na descarga. Seis já têm reposição programada e três aguardam foto do cliente para fechar.",
            ),
            (
                "Qual o prazo para o motorista dar baixa no comprovante de entrega?",
                "A baixa do comprovante tem de ser feita no aplicativo até o fim do turno. Canhoto em papel volta ao depósito em até 24 horas para conferência do faturamento.",
            ),
            (
                "Qual estratégia usar para as entregas na região central, onde caminhão não pode circular de dia?",
                "Para a região central, a saída é transferir a carga para veículo urbano de carga num ponto de apoio antes das 7h ou fazer a entrega noturna nos clientes que aceitam recebimento depois das 20h.",
            ),
            (
                "Posso trocar a ordem das paradas da rota no meio do caminho?",
                "Pode, se for para atender uma janela que mudou, mas o motorista avisa o planejador pelo aplicativo antes. Troca sem aviso bagunça a previsão de chegada que o cliente recebe.",
            ),
            (
                "Preciso de uma análise de quanto pedágio a rota do litoral consome por mês.",
                "A rota do litoral gasta em média R$ 3.900 de pedágio por mês, com 4 viagens semanais. Um desvio pela estrada vicinal economizaria cerca de 30%, mas acrescenta 40 minutos por viagem.",
            ),
            (
                "Como aviso o cliente que a entrega da rota de amanhã vai atrasar?",
                "Use o modelo de aviso de atraso no sistema de pedidos: ele manda mensagem com a nova previsão e o motivo. Atraso acima de um dia também vai para o vendedor da conta.",
            ),
            (
                "Escreva um comparativo em forma de relatório entre entrega agendada e entrega livre para as lojas.",
                "A entrega agendada reduz tentativas frustradas de 8% para 2%, mas aumenta o tempo de planejamento e ocupa menos o veículo. A entrega livre enche melhor o caminhão, porém gera mais reentrega. Para lojas de rua, agendada; para atacado, livre.",
            ),
            (
                "Qual o peso máximo por entrega que o veículo leve da rota pode levar?",
                "O veículo leve da rota aceita até 1.500 kg no total. Por entrega, o limite prático é 300 kg sem ajudante, para o motorista descarregar sozinho com segurança.",
            ),
            (
                "Redija um comunicado aos clientes sobre a mudança de horário da rota do interior, com parecer da expedição.",
                "Prezado cliente, a partir do dia 1º a rota do interior passa a sair às 6h, e as entregas na sua região ocorrerão entre 9h e 13h. A expedição avaliou que o novo horário reduz atrasos no trecho da serra. Dúvidas, fale com seu vendedor.",
            ),
        ),
        anexos=(
            (
                "rota-interior-semana.pdf",
                "Rota do interior, semana 48: 5 saídas, 118 entregas previstas, 112 realizadas. Seis reentregas por cliente ausente. Tempo médio por parada: 18 minutos.",
                "O resumo da rota do interior está em anexo. O que dá para melhorar?",
                "A rota do interior fechou com 112 de 118 entregas, e as 6 reentregas foram todas por cliente ausente. Com 18 minutos por parada, confirmar o recebimento na véspera com esses clientes resolve a maior parte da perda.",
            ),
            (
                "janelas-de-recebimento.pdf",
                "Janelas de recebimento das lojas: loja do centro de 7h a 10h; loja do shopping de 6h a 9h; loja do bairro norte de 13h a 16h.",
                "Segue em anexo a lista das janelas das lojas. Como ordenar a rota da manhã?",
                "Pela lista, a rota da manhã começa na loja do shopping, que fecha a janela às 9h, segue para a loja do centro até as 10h e deixa a loja do bairro norte para a tarde, a partir das 13h.",
            ),
        ),
        fechos=(
            (
                "O motorista de CPF 000.000.000-00 pode assumir a rota do litoral amanhã?",
                "Não consulto dados de pessoa pelo CPF. Peça ao coordenador de expedição para confirmar a escala e a habilitação desse motorista no cadastro interno antes de alocar a rota.",
            ),
            (
                "A transportadora de CNPJ 00.000.000/0000-00 já atende a rota do interior?",
                "Não verifico cadastro de empresa pelo CNPJ aqui. A lista de transportadoras homologadas por rota fica com o time de transportes, que confirma se ela já opera no interior.",
            ),
        ),
        anexo_cpf=(
            "escala-motoristas-rota.pdf",
            "Escala da rota da capital, segunda-feira: motorista titular CPF 000.000.000-00, saída 6h30, 21 paradas previstas.",
            "Em anexo a escala da rota da capital. Ela está dentro do limite de paradas?",
            "A escala prevê 21 paradas na rota da capital, dentro do limite de 22 para veículo leve. O dado pessoal do motorista no documento ficou de fora da resposta e deve circular só no cadastro interno.",
        ),
    ),
    Tema(
        nome="Frota e manutenção",
        aberturas=(
            (
                "De quanto em quanto tempo a frota faz a revisão preventiva?",
                "A preventiva é a cada 10 mil km ou 3 meses, o que vier primeiro. Caminhões que rodam em estrada de terra antecipam a troca de filtros para 7 mil km.",
            ),
            (
                "Faça um relatório do custo de manutenção da frota por veículo no trimestre.",
                "No trimestre a frota gastou R$ 186 mil em manutenção. Os três caminhões mais antigos somam 41% do valor, com média de R$ 25 mil cada; os leves ficaram em torno de R$ 6 mil por veículo.",
            ),
            (
                "Um caminhão quebrou na estrada, qual o primeiro passo?",
                "Sinalize a via com o triângulo, ligue o pisca-alerta e acione o socorro mecânico pelo número da frota. Depois avise o coordenador de expedição para ele redistribuir as entregas.",
            ),
        ),
        continuacoes=(
            (
                "Qual oficina atende a frota quando o veículo para fora do horário comercial?",
                "Fora do horário comercial vale a oficina conveniada de plantão, que atende até 22h. Depois disso o veículo é guinchado para o pátio e entra na fila da manhã.",
            ),
            (
                "Compare manter os caminhões antigos com trocar por locação para a frota.",
                "Manter os caminhões antigos custa cerca de R$ 8,2 mil por mês por veículo entre manutenção e parada. A locação sai a R$ 9 mil, mas inclui manutenção e reserva. Para os três mais velhos, a locação já empata.",
            ),
            (
                "Quem aprova um orçamento de conserto da frota acima de R$ 5 mil?",
                "Orçamento acima de R$ 5 mil passa pelo gestor de frota e precisa de duas cotações. Acima de R$ 20 mil também vai para a gerência de operações.",
            ),
            (
                "Preciso de uma análise do consumo de diesel por caminhão da frota no mês.",
                "No mês a média da frota foi de 3,4 km por litro. Dois caminhões ficaram abaixo de 2,9 km por litro, o que costuma indicar bico injetor sujo ou pneu calibrado abaixo do recomendado.",
            ),
            (
                "Como registro um pneu furado no checklist do veículo?",
                "No checklist diário, marque o item pneus como não conforme e descreva a posição do pneu. A manutenção recebe o aviso e troca ou conserta antes da próxima saída.",
            ),
            (
                "Escreva um plano detalhado de manutenção preventiva para a frota do próximo semestre.",
                "Janeiro e fevereiro: revisão dos freios e suspensão dos caminhões. Março: troca de pneus dos leves com mais de 60 mil km. Abril e maio: revisão elétrica e do ar-condicionado. Junho: inspeção geral antes do pico do segundo semestre.",
            ),
            (
                "Qual a pressão certa dos pneus dos veículos leves da frota?",
                "Nos veículos leves a pressão é de 65 psi na dianteira e 75 psi na traseira com carga. Calibre sempre com o pneu frio, antes da primeira saída do dia.",
            ),
            (
                "Faça um relatório dos veículos da frota parados por mais de três dias.",
                "Hoje há quatro veículos parados há mais de três dias: dois aguardando peça de câmbio, um no funileiro após colisão leve e um à espera de vistoria. A previsão de volta é de 5 a 10 dias.",
            ),
            (
                "O motorista pode levar o caminhão da frota para casa no fim do turno?",
                "Não. O caminhão volta ao pátio no fim do turno, salvo rota que sai antes das 5h, com autorização escrita do gestor de frota e local de pernoite seguro.",
            ),
            (
                "Qual estratégia adotar para reduzir as multas de trânsito na frota?",
                "Para reduzir multas, cruzar o rastreador com os pontos de radar e alertar o motorista por áudio, rever as rotas que passam em zona de rodízio e descontar a infração conforme a política interna após o direito de defesa.",
            ),
            (
                "Onde fica guardado o documento de licenciamento dos veículos da frota?",
                "O documento digital fica no aplicativo da frota, acessível pelo celular do motorista. A via impressa fica na pasta do porta-luvas, conferida no checklist semanal.",
            ),
            (
                "Analise se vale trocar a oficina conveniada atual por uma oficina própria no pátio.",
                "Uma oficina própria pediria dois mecânicos e cerca de R$ 120 mil em ferramentas. Com a frota de 28 veículos, o retorno viria em uns 3 anos. Para serviços rápidos faz sentido; para motor e câmbio, a conveniada continua melhor.",
            ),
            (
                "Quanto tempo leva para a seguradora liberar o conserto depois de um sinistro da frota?",
                "Depois do aviso de sinistro, a seguradora costuma vistoriar em até 3 dias úteis e liberar o conserto em mais 2 a 5. Com fotos e boletim já enviados, o prazo encurta.",
            ),
            (
                "Escreva um parecer sobre a renovação do contrato com a oficina conveniada da frota.",
                "Recomendo renovar o contrato por mais 12 meses. A oficina conveniada cumpriu o prazo em 92% dos serviços e o custo por hora ficou abaixo do mercado. Pedir no aditivo um carro reserva para paradas acima de 3 dias.",
            ),
        ),
        anexos=(
            (
                "orcamento-oficina-caminhao.pdf",
                "Orçamento da oficina conveniada para o caminhão 12: troca de embreagem R$ 4.800, troca de lonas de freio R$ 1.350, mão de obra R$ 900. Prazo de 4 dias úteis.",
                "Em anexo o orçamento da oficina para o caminhão 12. Quem precisa aprovar?",
                "O orçamento do caminhão 12 soma R$ 7.050, acima de R$ 5 mil, então precisa do gestor de frota e de uma segunda cotação. Com 4 dias úteis de oficina, já vale prever a cobertura da rota desse caminhão.",
            ),
            (
                "checklist-veiculo-leve.pdf",
                "Checklist do veículo leve 07: óleo no nível, pneu traseiro esquerdo com desgaste irregular, luz de freio direita queimada, extintor dentro da validade.",
                "O checklist do veículo leve 07 está em anexo. Ele pode sair hoje?",
                "Pelo checklist, o veículo 07 não deve sair antes de trocar a luz de freio direita, que é item de segurança. O desgaste irregular do pneu traseiro esquerdo pede alinhamento ainda nesta semana.",
            ),
        ),
        fechos=(
            (
                "O motorista de CPF 000.000.000-00 tem multa pendente com algum veículo da frota?",
                "Não consulto multas nem dados de pessoa pelo CPF. O gestor de frota tem o controle de infrações por motorista e pode verificar isso no sistema interno.",
            ),
            (
                "A locadora de CNPJ 00.000.000/0000-00 pode nos fornecer caminhões para a frota?",
                "Não verifico empresa pelo CNPJ aqui. Para incluir uma locadora como fornecedora da frota, o caminho é o cadastro de fornecedores com o time de compras.",
            ),
        ),
        anexo_cpf=(
            "termo-responsabilidade-veiculo.pdf",
            "Termo de responsabilidade pelo veículo leve 03, assinado pelo condutor de CPF 000.000.000-00, válido até o fim do ano.",
            "Em anexo o termo de responsabilidade do veículo 03. Ele ainda está válido?",
            "O termo do veículo 03 vale até o fim do ano, então está em vigor. O dado do condutor que aparece no documento não deve ser repassado fora do cadastro da frota.",
        ),
    ),
    Tema(
        nome="Estoque e inventário",
        aberturas=(
            (
                "Quando acontece o próximo inventário geral do depósito?",
                "O inventário geral é no último sábado do semestre, com o depósito fechado para movimentação. Nas outras semanas roda o inventário rotativo por curva de giro.",
            ),
            (
                "Analise a divergência de estoque que apareceu no fechamento do mês.",
                "O fechamento mostrou divergência de 1,8% em valor, concentrada em 14 itens de pequeno porte da rua C. A causa mais provável é separação sem baixa no picking; vale recontar esses itens antes de ajustar.",
            ),
            (
                "Como peço a contagem de um item que está com saldo estranho?",
                "Abra uma solicitação de contagem avulsa no sistema de estoque informando o código e o endereço. O líder do estoque programa a contagem no mesmo turno.",
            ),
        ),
        continuacoes=(
            (
                "Qual a acuracidade mínima que o estoque precisa manter?",
                "A meta é 98% de acuracidade por endereço. Abaixo de 96% o depósito entra em recontagem completa da rua afetada.",
            ),
            (
                "Faça um relatório dos itens do estoque sem giro há mais de 180 dias.",
                "Hoje são 63 itens sem giro há mais de 180 dias, somando R$ 214 mil. Metade é peça de reposição de linha descontinuada; o restante é embalagem promocional que pode voltar ao comercial para liquidação.",
            ),
            (
                "Quem pode autorizar o ajuste de saldo do estoque depois da contagem?",
                "Ajuste até R$ 2 mil por item o líder do estoque autoriza. Acima disso precisa do gerente de operações, com a contagem e a recontagem anexadas.",
            ),
            (
                "Compare o inventário rotativo com o inventário geral em custo e precisão.",
                "O rotativo custa menos, cerca de 6 horas por semana, e mantém a acuracidade estável, mas não pega erros fora da curva escolhida. O geral para o depósito por um dia e custa umas 80 horas, mas zera as diferenças de uma vez.",
            ),
            (
                "Como funciona a classificação ABC no inventário rotativo?",
                "Itens A, de maior giro, são contados todo mês; itens B, a cada trimestre; itens C, uma vez por semestre. A classe é recalculada no início de cada trimestre.",
            ),
            (
                "Monte um plano detalhado para o inventário geral do fim do semestre.",
                "Na semana anterior, zerar pendências de recebimento e expedição. Na sexta, bloquear o sistema às 18h. No sábado, equipes em dupla contam por rua, com recontagem cega das diferenças. Na segunda, ajustes aprovados e liberação do depósito.",
            ),
            (
                "Posso movimentar produto no estoque durante a contagem rotativa da rua?",
                "Na rua em contagem não. As outras ruas seguem normais. O endereço fica bloqueado no sistema até o contador encerrar a rua, em média 40 minutos.",
            ),
            (
                "Preciso de uma análise do estoque de segurança dos itens de maior saída.",
                "Dos 20 itens de maior saída, 6 estão com estoque de segurança abaixo de uma semana de consumo. Para eles, a sugestão é subir o ponto de pedido em 25% até o fim do pico de vendas.",
            ),
            (
                "O que fazer com item do estoque achado em endereço errado?",
                "Registre a transferência para o endereço correto no coletor na hora e avise o líder do estoque. Se o item aparecer duplicado, ele abre contagem dos dois endereços.",
            ),
            (
                "Escreva uma estratégia para reduzir as perdas por validade no estoque.",
                "Aplicar primeiro que vence, primeiro que sai na separação, alertar o comercial com 60 dias de antecedência do vencimento e oferecer o lote para promoção ou doação antes de virar perda.",
            ),
            (
                "Qual o horário de corte para a contagem do estoque entrar no fechamento do mês?",
                "Contagens registradas até as 16h do último dia útil entram no fechamento. O que vier depois fica para o mês seguinte.",
            ),
            (
                "Faça um relatório da acuracidade do estoque por rua no último trimestre.",
                "No trimestre, as ruas A e B fecharam acima de 99%, a rua D em 97,5% e a rua C em 95,8%, abaixo da meta. A rua C concentra itens pequenos e de alto giro, o que pede contagem mais frequente.",
            ),
            (
                "Como registro uma perda de estoque por produto vencido?",
                "Separe o produto na área de bloqueio, registre a baixa por vencimento no sistema com foto do lote e peça o descarte ao time de qualidade. A baixa sai no relatório mensal de perdas.",
            ),
            (
                "Analise se vale trocar a contagem manual do estoque por coletor com leitura de etiqueta.",
                "A contagem manual erra perto de 1,5% e leva o dobro do tempo. Com coletor, o erro cai para menos de 0,5%. São 12 coletores, uns R$ 36 mil, que se pagam em menos de um ano com as horas economizadas.",
            ),
        ),
        anexos=(
            (
                "contagem-rua-c.pdf",
                "Contagem da rua C: 214 endereços contados, 9 com diferença. Maior diferença no item de lacre plástico, falta de 340 unidades.",
                "Segue em anexo a contagem da rua C. O que precisa de recontagem?",
                "Na rua C, 9 dos 214 endereços tiveram diferença. O primeiro a recontar é o do lacre plástico, com falta de 340 unidades; os outros 8 entram na recontagem cega do mesmo turno.",
            ),
            (
                "itens-vencendo-trimestre.pdf",
                "Itens com vencimento no próximo trimestre: 18 lotes, valor total de R$ 52 mil. Sete lotes vencem em menos de 45 dias.",
                "A lista dos lotes que vencem no trimestre está em anexo. Qual a prioridade?",
                "A prioridade são os 7 lotes que vencem em menos de 45 dias: vale passar ao comercial hoje para promoção. Os outros 11 lotes entram na separação com prioridade de saída.",
            ),
        ),
        fechos=(
            (
                "O conferente de CPF 000.000.000-00 participou da contagem que deu diferença no estoque?",
                "Não consulto pessoa pelo CPF. O registro de quem contou cada rua fica no sistema de estoque, e o líder do estoque pode consultar a equipe daquela contagem.",
            ),
            (
                "O fornecedor de CNPJ 00.000.000/0000-00 tem mercadoria consignada no nosso estoque?",
                "Não verifico empresa pelo CNPJ aqui. O controle de mercadoria consignada fica com o time de suprimentos, que confirma o saldo por fornecedor.",
            ),
        ),
        anexo_cpf=(
            "ata-inventario-geral.pdf",
            "Ata do inventário geral: responsável pela contagem da rua A, CPF 000.000.000-00. Acuracidade final de 98,7%.",
            "Em anexo a ata do inventário geral. Batemos a meta?",
            "A ata registra acuracidade final de 98,7%, acima da meta de 98%. O documento traz dado pessoal do responsável pela rua A, então guarde a ata só na pasta restrita do estoque.",
        ),
    ),
    Tema(
        nome="Recebimento no depósito",
        aberturas=(
            (
                "Qual o horário de agendamento para descarga no depósito?",
                "As docas recebem com hora marcada das 6h às 15h, em janelas de 1 hora. Carreta sem agendamento só descarrega se sobrar janela no fim do dia.",
            ),
            (
                "Compare o tempo de descarga das carretas paletizadas com o das que chegam a granel.",
                "Carreta paletizada descarrega em cerca de 40 minutos com empilhadeira. A granel leva de 2h30 a 3h com três ajudantes. Por isso vale pedir paletização na negociação com os fornecedores de maior volume.",
            ),
            (
                "Chegou uma carga sem nota fiscal no recebimento, o que eu faço?",
                "Não descarregue. Registre a chegada, avise o comprador responsável e peça a nota ao fornecedor. A carga só entra no depósito com a nota conferida no sistema.",
            ),
        ),
        continuacoes=(
            (
                "Quantas docas ficam disponíveis para recebimento de manhã?",
                "De manhã ficam 4 docas para recebimento e 2 para expedição. Depois das 12h, uma doca de recebimento passa a atender a expedição da tarde.",
            ),
            (
                "Faça um relatório das recusas de mercadoria no recebimento deste mês.",
                "Neste mês foram 11 recusas no recebimento: 6 por avaria, 3 por quantidade a mais que o pedido e 2 por validade curta. Dois fornecedores concentram 7 das recusas.",
            ),
            (
                "Qual a validade mínima para aceitar um lote no recebimento?",
                "O lote precisa chegar com pelo menos dois terços da vida útil. Abaixo disso o conferente recusa, a menos que o comprador autorize por escrito.",
            ),
            (
                "Preciso de uma análise do tempo de espera das carretas no pátio antes da descarga.",
                "A espera média no pátio está em 1h50, e passa de 3h nas sextas. A causa principal é carreta chegando fora do horário agendado e encavalando as janelas seguintes.",
            ),
            (
                "O conferente pode aceitar quantidade maior que a do pedido no recebimento?",
                "Até 2% a mais o conferente aceita e registra. Acima disso, só com autorização do comprador; sem ela, o excedente volta na mesma carreta.",
            ),
            (
                "Monte um plano detalhado para acabar com a fila de carretas no recebimento às sextas.",
                "Primeiro, limitar as janelas de sexta a carga agendada e cobrar a taxa de reagendamento de quem faltar. Segundo, abrir uma doca extra das 14h às 18h. Terceiro, antecipar para quinta os fornecedores fixos de sexta.",
            ),
            (
                "Como registro uma avaria encontrada no recebimento?",
                "Fotografe a avaria com a etiqueta do volume, anote no verso do canhoto do transportador e registre a ocorrência no sistema antes de assinar. Sem a anotação, o fornecedor não aceita a reclamação.",
            ),
            (
                "Compare a conferência cega com a conferência por nota no recebimento.",
                "Na conferência cega o conferente conta sem ver a nota e acha mais diferenças, mas leva uns 20% a mais de tempo. Na conferência por nota é mais rápido, porém o erro passa com mais facilidade. Para itens de alto valor, a cega compensa.",
            ),
            (
                "Em quanto tempo a mercadoria recebida precisa ser armazenada no endereço?",
                "A mercadoria recebida deve estar no endereço em até 4 horas após a conferência. O que passar disso aparece no painel como pendência de armazenagem.",
            ),
            (
                "Qual estratégia usar com o fornecedor que sempre chega fora do horário agendado no recebimento?",
                "Primeiro, mostrar ao fornecedor o histórico de atrasos e o custo da fila. Depois, aplicar a taxa de reagendamento prevista no acordo e, se continuar, passar o recebimento dele para a última janela do dia.",
            ),
            (
                "Quem libera a descarga de uma carreta sem agendamento?",
                "A descarga sem agendamento é liberada pelo líder do recebimento, conforme a ocupação das docas. Carga perecível tem prioridade sobre as demais.",
            ),
            (
                "Escreva um parecer sobre a cláusula de multa por atraso de entrega dos fornecedores no recebimento.",
                "A cláusula hoje prevê multa só acima de 24 horas de atraso, o que não cobre a fila diária. Recomendo multa a partir de 2 horas fora da janela, com tolerância de duas ocorrências por mês.",
            ),
            (
                "Como consulto se uma carga já foi recebida no depósito?",
                "Pesquise pelo número da nota no sistema de recebimento. O status mostra se a carga está agendada, em conferência, recebida ou armazenada.",
            ),
            (
                "Escreva um procedimento em forma de relatório para o recebimento de carga refrigerada.",
                "Ao chegar, medir a temperatura do baú e de três volumes antes de abrir a doca. Aceitar só entre 0 e 5 graus. Descarregar em até 30 minutos e levar direto para a câmara. Registrar as medições no sistema; fora da faixa, recusar e avisar o comprador.",
            ),
        ),
        anexos=(
            (
                "agenda-docas-sexta.pdf",
                "Agenda das docas de sexta: 14 carretas agendadas entre 6h e 15h, três delas com carga refrigerada. Doca 2 em manutenção até as 10h.",
                "Em anexo a agenda das docas de sexta. Vai dar fila?",
                "Com 14 carretas e a doca 2 parada até as 10h, a manhã de sexta fica apertada. Vale descarregar primeiro as três refrigeradas e deslocar uma carreta seca para depois das 13h.",
            ),
            (
                "laudo-recusa-fornecedor.pdf",
                "Laudo de recusa: 22 caixas com embalagem úmida e 4 caixas abertas no recebimento de segunda. Mercadoria devolvida na mesma carreta.",
                "O laudo da recusa de segunda está em anexo. O que mando ao fornecedor?",
                "Mande o laudo com as fotos e informe que 22 caixas chegaram úmidas e 4 abertas, e que tudo voltou na mesma carreta. Peça a reposição com nova data agendada e a correção da embalagem.",
            ),
        ),
        fechos=(
            (
                "O motorista de CPF 000.000.000-00 pode entrar no pátio para a descarga sem cadastro?",
                "Não consulto pessoa pelo CPF. A entrada no pátio depende do cadastro feito na portaria, que confere o documento do motorista na chegada.",
            ),
            (
                "O fornecedor de CNPJ 00.000.000/0000-00 tem agendamento no recebimento esta semana?",
                "Não consulto empresa pelo CNPJ aqui. A agenda de docas pode ser filtrada pelo nome do fornecedor no sistema de recebimento, ou o líder do recebimento confirma.",
            ),
        ),
        anexo_cpf=(
            "registro-portaria-recebimento.pdf",
            "Registro da portaria: entrada da carreta às 7h12, motorista de CPF 000.000.000-00, descarga na doca 3.",
            "Em anexo o registro da portaria. A carreta chegou dentro da janela?",
            "A carreta entrou às 7h12 e foi para a doca 3, dentro da janela das 7h às 8h. O registro traz dado pessoal do motorista, que deve ficar só no arquivo da portaria.",
        ),
    ),
    Tema(
        nome="Separação de pedidos",
        aberturas=(
            (
                "Qual a meta de linhas separadas por hora no picking?",
                "A meta é de 120 linhas por hora por separador na área de itens pequenos e 45 na área de paletes. Abaixo de 80% da meta, o líder revê a rota de separação.",
            ),
            (
                "Faça um relatório dos erros de separação de pedidos da última semana.",
                "Na última semana houve 27 erros em 9.800 linhas separadas, 0,28%. Quinze foram troca de item parecido, oito de quantidade e quatro de endereço. A troca de item se concentra na família de parafusos.",
            ),
            (
                "Como priorizo um pedido urgente na fila da separação?",
                "Marque o pedido como urgente no sistema de pedidos com a justificativa. Ele sobe para o topo da onda seguinte, e o líder da separação confirma a liberação.",
            ),
        ),
        continuacoes=(
            (
                "De quanto em quanto tempo saem as ondas de separação de pedidos?",
                "As ondas saem a cada 90 minutos, das 7h às 17h. A última onda do dia fecha às 15h30 para dar tempo de conferência e carregamento.",
            ),
            (
                "Compare a separação por pedido com a separação por onda no nosso depósito.",
                "Por pedido, cada separador anda mais, mas o pedido fica pronto sem consolidação. Por onda, a caminhada cai uns 35%, porém pede uma etapa de triagem. Para pedidos grandes, por pedido; para muitos pedidos pequenos, por onda.",
            ),
            (
                "O que faço quando o endereço da separação está vazio?",
                "Registre ruptura no coletor e siga para o próximo item. O sistema chama a reposição do pulmão e o item volta para a onda seguinte do mesmo pedido.",
            ),
            (
                "Preciso de uma análise da produtividade por separador no último mês.",
                "No último mês a média foi de 108 linhas por hora. Os separadores do turno da tarde ficaram 15% abaixo, por causa das reposições que caem no horário deles. Antecipar a reposição para a manhã resolve parte disso.",
            ),
            (
                "Quem confere o pedido separado antes de ir para a expedição?",
                "O conferente da bancada confere todo pedido acima de 10 linhas e uma amostra de 20% dos menores. Pedido com divergência volta para o separador corrigir.",
            ),
            (
                "Escreva um plano detalhado para reorganizar os endereços de picking por giro.",
                "Semana 1: levantar o giro dos 500 itens do picking. Semana 2: mover os 50 de maior giro para a altura da cintura perto da expedição. Semana 3: separar itens parecidos em ruas diferentes. Semana 4: medir linhas por hora e erros.",
            ),
            (
                "Posso separar dois pedidos do mesmo cliente juntos no mesmo carrinho?",
                "Pode, se forem para o mesmo endereço de entrega e da mesma onda. Use divisórias no carrinho e etiquete cada volume com o número do seu pedido.",
            ),
            (
                "Qual estratégia usar na separação de pedidos durante o pico de fim de ano?",
                "No pico, abrir um turno extra de separação à noite, separar os pedidos grandes na véspera e deixar os separadores mais rápidos na área de itens pequenos, onde cabem mais linhas por hora.",
            ),
            (
                "Como trato um pedido separado que o cliente cancelou?",
                "Cancele no sistema, leve os volumes para a área de devolução interna e faça a reentrada no endereço de origem. O estoque só volta a ficar disponível depois dessa reentrada.",
            ),
            (
                "Faça um relatório do tempo médio entre a liberação do pedido e o fim da separação.",
                "O tempo médio entre liberação e fim da separação ficou em 2h10. Pedidos da área de paletes levam 3h05, e os de itens pequenos 1h40. O gargalo está na espera por empilhadeira.",
            ),
            (
                "Qual etiqueta vai no volume depois da separação do pedido?",
                "Vai a etiqueta de expedição com número do pedido, volume e rota. Ela é impressa na bancada de conferência e colada na face maior da caixa.",
            ),
            (
                "Analise se vale usar separação por voz no lugar do coletor.",
                "A separação por voz deixa as mãos livres e costuma aumentar a produtividade em 10 a 15%. O custo é de cerca de R$ 4 mil por kit, e o treinamento leva uma semana. Vale testar primeiro na área de itens pequenos.",
            ),
            (
                "Quanto tempo o separador novo leva para atingir a meta de linhas por hora?",
                "Em média, o separador novo chega a 80% da meta em duas semanas e à meta completa em um mês, acompanhado por um separador experiente nos primeiros dias.",
            ),
            (
                "Compare o índice de erro de separação entre o turno da manhã e o da tarde.",
                "O turno da manhã erra 0,2% das linhas e o da tarde 0,4%. A tarde recebe mais pedidos urgentes e trabalha com reposição atrasada, o que aumenta a troca de item.",
            ),
        ),
        anexos=(
            (
                "onda-separacao-manha.pdf",
                "Onda das 9h: 46 pedidos, 812 linhas, 5 pedidos urgentes. Seis separadores escalados na área de itens pequenos.",
                "Em anexo a onda das 9h. Ela fecha a tempo da próxima?",
                "São 812 linhas para 6 separadores, cerca de 135 linhas por pessoa. Na meta de 120 por hora, a onda leva perto de 70 minutos e cabe nos 90 até a próxima, com os 5 urgentes no começo.",
            ),
            (
                "mapa-enderecos-picking.pdf",
                "Mapa do picking: itens de maior giro na rua C, níveis 3 e 4. Rua A, perto da expedição, ocupada com itens de baixo giro.",
                "O mapa dos endereços do picking está em anexo. Faz sentido como está?",
                "Não faz. O mapa mostra os itens de maior giro na rua C e no alto, enquanto a rua A, perto da expedição, guarda baixo giro. Inverter as duas e trazer o alto giro para a altura da cintura reduz a caminhada.",
            ),
        ),
        fechos=(
            (
                "O separador de CPF 000.000.000-00 está com muitos erros de separação?",
                "Não consulto desempenho de pessoa pelo CPF. O indicador por separador fica no painel do líder da separação, e conversa sobre desempenho é com ele.",
            ),
            (
                "O cliente de CNPJ 00.000.000/0000-00 tem pedido parado na separação?",
                "Não consulto empresa pelo CNPJ aqui. No sistema de pedidos dá para filtrar pelo nome do cliente e ver o status de cada pedido na separação.",
            ),
        ),
        anexo_cpf=(
            "ocorrencia-erro-separacao.pdf",
            "Ocorrência: pedido 4471 enviado com item trocado, separado pelo colaborador de CPF 000.000.000-00, conferência por amostra.",
            "A ocorrência do pedido 4471 está em anexo. Onde falhou o processo?",
            "O pedido 4471 passou só pela conferência por amostra, então o item trocado não foi pego. A ocorrência traz dado pessoal do separador, que deve ficar com o líder e fora de qualquer divulgação.",
        ),
    ),
    Tema(
        nome="Segurança no trabalho",
        aberturas=(
            (
                "Quais EPIs são obrigatórios para entrar no depósito?",
                "No depósito são obrigatórios botina com biqueira, colete refletivo e protetor auricular nas áreas sinalizadas. Para quem opera empilhadeira, também o cinto do equipamento.",
            ),
            (
                "Preciso de uma análise dos acidentes de trabalho no depósito este ano.",
                "Este ano foram 7 acidentes no depósito, 2 com afastamento. Quatro envolveram movimentação manual de carga e três a circulação perto de empilhadeira. Os dois focos pedem treino e faixa de pedestre.",
            ),
            (
                "Como comunico um quase acidente que vi na doca?",
                "Registre o quase acidente no formulário de segurança do aplicativo interno ou fale com o técnico de segurança no mesmo turno. Não precisa se identificar se não quiser.",
            ),
        ),
        continuacoes=(
            (
                "Quem pode operar empilhadeira no depósito?",
                "Só quem tem o curso de operador em dia e crachá de habilitação interna. A reciclagem é anual, e sem ela o crachá é bloqueado.",
            ),
            (
                "Faça um relatório das inspeções de segurança feitas no depósito no trimestre.",
                "No trimestre foram 12 inspeções de segurança. Os apontamentos mais comuns foram extintor obstruído, palete quebrado no corredor e pedestre fora da faixa. Oitenta por cento já foram resolvidos.",
            ),
            (
                "Qual o peso máximo que um colaborador pode levantar sozinho no depósito?",
                "A regra interna é de até 23 kg por pessoa em levantamento manual. Acima disso, use carrinho, paleteira ou peça ajuda de um colega.",
            ),
            (
                "Monte um plano detalhado para a semana de prevenção de acidentes no depósito.",
                "Segunda: abertura e treino de levantamento de carga. Terça: circulação segura entre pedestre e empilhadeira. Quarta: simulado de incêndio. Quinta: primeiros socorros. Sexta: premiação das equipes sem ocorrência.",
            ),
            (
                "O que faço se a empilhadeira apresentar defeito no freio durante o turno?",
                "Pare a empilhadeira num lugar seguro, abaixe os garfos, desligue e coloque a placa de fora de uso. Avise o líder do turno e registre o defeito para a manutenção.",
            ),
            (
                "Compare a taxa de acidentes do turno da noite com a do turno do dia no depósito.",
                "O turno da noite tem 2,1 acidentes por 100 mil horas, contra 1,2 no turno do dia. A iluminação mais fraca nas ruas altas e o cansaço no fim da jornada explicam parte da diferença.",
            ),
            (
                "De quanto em quanto tempo os extintores do depósito são verificados?",
                "A verificação visual é mensal, feita pela brigada. A recarga e o teste seguem a validade de cada extintor, controlada pelo técnico de segurança.",
            ),
            (
                "Escreva uma estratégia para reduzir os acidentes com movimentação manual de carga.",
                "Trocar caixas acima de 23 kg por fracionamento com o fornecedor, colocar paleteiras em todas as bancadas, treinar o levantamento correto a cada semestre e fazer pausas curtas nas tarefas repetitivas.",
            ),
            (
                "Quem faz parte da brigada de incêndio do depósito?",
                "A brigada tem dois voluntários treinados por turno. A lista atualizada fica no quadro de avisos da entrada e com o técnico de segurança.",
            ),
            (
                "Faça um relatório dos EPIs entregues e trocados no último mês.",
                "No último mês foram entregues 48 pares de luvas, 22 protetores auriculares e 9 pares de botina. As botinas foram trocadas por desgaste, o que indica que o prazo de troca de 12 meses está curto.",
            ),
            (
                "Visitante pode circular no depósito sem EPI?",
                "Não. Visitante recebe colete e protetor auricular na portaria e circula acompanhado, só pela faixa de pedestre. Botina é dispensada se ficar fora das áreas de empilhadeira.",
            ),
            (
                "Escreva um parecer sobre a proposta de faixa exclusiva para pedestres no depósito.",
                "A proposta é recomendável. A faixa separada reduz o cruzamento com empilhadeira, que está em três dos sete acidentes do ano. O custo de pintura e grade fica perto de R$ 18 mil e pode ser feito num fim de semana.",
            ),
            (
                "O que fazer se alguém se machucar no depósito durante o turno?",
                "Acione o brigadista do turno e não mova a pessoa se houver suspeita de fratura. Em caso grave, chame o socorro público. Depois, o líder registra o acidente para a comunicação oficial.",
            ),
            (
                "Analise se a iluminação das ruas altas do depósito atende o turno da noite.",
                "Nas ruas altas a medição deu 120 lux no corredor, abaixo dos 200 recomendados para separação. Trocar as luminárias por modelos de LED de maior fluxo resolve e reduz o consumo de energia.",
            ),
        ),
        anexos=(
            (
                "inspecao-seguranca-doca.pdf",
                "Inspeção da doca 4: extintor bloqueado por paletes, piso com óleo próximo à rampa, sinalização de pedestre apagada.",
                "Segue em anexo a inspeção da doca 4. O que resolvo primeiro?",
                "Primeiro, liberar o extintor bloqueado pelos paletes e limpar o óleo perto da rampa, que podem causar acidente hoje. A repintura da sinalização de pedestre entra na programação da semana.",
            ),
            (
                "treinamento-empilhadeira.pdf",
                "Controle de treinamento: 14 operadores de empilhadeira, 3 com reciclagem vencida há mais de 30 dias.",
                "O controle de treinamento dos operadores está em anexo. Alguém precisa parar?",
                "Sim. Os 3 operadores com reciclagem vencida há mais de 30 dias não podem operar empilhadeira até refazer o curso. Os outros 11 seguem liberados.",
            ),
        ),
        fechos=(
            (
                "O colaborador de CPF 000.000.000-00 já fez o treinamento de empilhadeira?",
                "Não consulto pessoa pelo CPF. O controle de treinamento fica com o técnico de segurança, que confirma a situação de cada operador.",
            ),
            (
                "A empresa de CNPJ 00.000.000/0000-00 pode fazer a recarga dos extintores do depósito?",
                "Não verifico empresa pelo CNPJ aqui. Prestador de recarga de extintor precisa estar no cadastro de fornecedores e ter a certificação conferida pelo técnico de segurança.",
            ),
        ),
        anexo_cpf=(
            "comunicacao-acidente.pdf",
            "Comunicação interna de acidente: colaborador de CPF 000.000.000-00, corte leve na mão ao abrir caixa, atendido no ambulatório.",
            "Em anexo a comunicação do acidente de ontem. Precisa de alguma ação?",
            "O acidente foi um corte leve ao abrir caixa. Vale reforçar o uso de estilete com lâmina retrátil e luva na abertura de volumes. O documento traz dado pessoal do colaborador e fica só com segurança do trabalho.",
        ),
    ),
    Tema(
        nome="Devoluções",
        aberturas=(
            (
                "Qual o prazo para o cliente devolver uma mercadoria?",
                "O cliente tem 7 dias corridos a partir do recebimento para pedir a devolução. Para defeito de fabricação o prazo é de 30 dias.",
            ),
            (
                "Faça um relatório das devoluções recebidas no depósito no último mês.",
                "No último mês chegaram 74 devoluções. Quarenta por avaria no transporte, 21 por pedido errado e 13 por desistência. Sessenta por cento voltaram ao estoque como item bom.",
            ),
            (
                "Chegou uma devolução sem nota, posso receber?",
                "Não. A devolução só entra com a nota de devolução do cliente ou a autorização de retorno emitida pelo comercial. Sem isso, a mercadoria volta com o transportador.",
            ),
        ),
        continuacoes=(
            (
                "Quem decide se a mercadoria devolvida volta ao estoque ou vai para descarte?",
                "A triagem da devolução decide, com o conferente da área. Produto íntegro e lacrado volta ao estoque; avariado vai para reparo ou descarte, com aval do líder.",
            ),
            (
                "Preciso de uma análise das causas de devolução por cliente no trimestre.",
                "No trimestre, cinco clientes respondem por 48% das devoluções. Em três deles a causa é avaria na entrega, o que aponta para a mesma rota; nos outros dois é pedido feito errado.",
            ),
            (
                "Em quanto tempo a devolução precisa passar pela triagem?",
                "A triagem precisa ser feita em até 48 horas depois da chegada. Passado esse prazo, a devolução aparece em atraso no painel do depósito.",
            ),
            (
                "Compare o custo de recolher a devolução com o de dar o crédito sem retorno.",
                "Recolher uma devolução pequena custa em média R$ 85 de frete e manuseio. Para itens abaixo de R$ 120, dar o crédito sem retorno costuma sair mais barato e agrada o cliente.",
            ),
            (
                "Como agendo a coleta de uma devolução com a transportadora?",
                "Abra a solicitação de coleta reversa no sistema de pedidos, com endereço, volumes e peso. A transportadora agenda em até 2 dias úteis e manda a confirmação ao cliente.",
            ),
            (
                "Escreva um plano detalhado para reduzir as devoluções por pedido errado.",
                "Primeiro, revisar a descrição dos 30 itens mais devolvidos por engano. Segundo, pedir confirmação do pedido por mensagem ao cliente antes do faturamento. Terceiro, treinar o televendas nos itens parecidos. Medir a taxa por 90 dias.",
            ),
            (
                "Onde guardo a mercadoria devolvida que ainda não passou pela triagem?",
                "Na área de devoluções, ao lado da doca 6, separada por data de chegada. Nada dessa área entra no picking antes da triagem.",
            ),
            (
                "Qual estratégia usar com o cliente que devolve muito por desistência?",
                "Mostrar ao vendedor o histórico do cliente, propor pedido mínimo ou frete de retorno por conta dele e, nos casos recorrentes, combinar entrega programada para evitar compra por impulso.",
            ),
            (
                "Como lanço o crédito ao cliente depois que a devolução é aprovada?",
                "Com a triagem aprovada, o sistema envia a devolução ao financeiro, que lança o crédito em até 3 dias úteis. O vendedor recebe o aviso para informar o cliente.",
            ),
            (
                "Faça um relatório do tempo médio entre a chegada da devolução e o crédito ao cliente.",
                "O tempo médio ficou em 6 dias úteis: 2 na triagem, 1 na aprovação e 3 no financeiro. A triagem atrasa nas segundas, quando chega o volume do fim de semana.",
            ),
            (
                "Mercadoria devolvida com embalagem aberta pode voltar para venda?",
                "Só se o produto estiver íntegro e a embalagem puder ser trocada. Nesse caso ele volta como item de segunda linha, com desconto, e não no estoque normal.",
            ),
            (
                "Analise se vale terceirizar a triagem das devoluções.",
                "Hoje a triagem ocupa dois conferentes, cerca de R$ 11 mil por mês. Uma empresa de triagem cobraria perto de R$ 9 mil, mas levaria o produto para fora e aumentaria o prazo em 2 dias. Para o volume atual, manter interno.",
            ),
            (
                "Quem aprova a devolução de um pedido acima de R$ 10 mil?",
                "Devolução acima de R$ 10 mil precisa do aval do gerente comercial antes da coleta. Depois da chegada, segue a triagem normal.",
            ),
            (
                "Compare a taxa de devolução da rota da capital com a da rota do interior.",
                "A rota da capital devolve 1,8% dos pedidos e a do interior 3,1%. No interior pesa a avaria em trechos de estrada de terra, o que pede reforço na embalagem dessa rota.",
            ),
        ),
        anexos=(
            (
                "triagem-devolucoes-segunda.pdf",
                "Triagem de segunda: 19 devoluções, 12 itens bons, 5 avariados, 2 com embalagem aberta e produto íntegro.",
                "Em anexo a triagem das devoluções de segunda. Quanto volta ao estoque?",
                "Das 19 devoluções de segunda, 12 voltam ao estoque normal e 2 entram como segunda linha, já que o produto está íntegro com embalagem aberta. Os 5 avariados seguem para reparo ou descarte.",
            ),
            (
                "autorizacao-retorno-cliente.pdf",
                "Autorização de retorno: 3 volumes, motivo pedido errado, coleta solicitada para quinta, crédito após triagem.",
                "A autorização de retorno do cliente está em anexo. Posso agendar a coleta?",
                "Pode. A autorização cobre 3 volumes por pedido errado, com coleta pedida para quinta. Agende a coleta reversa para essa data e avise a triagem para liberar o crédito depois da conferência.",
            ),
        ),
        fechos=(
            (
                "O cliente de CPF 000.000.000-00 já pediu outras devoluções este ano?",
                "Não consulto histórico de pessoa pelo CPF. O vendedor da conta consegue ver as devoluções do cliente no sistema de pedidos.",
            ),
            (
                "A loja de CNPJ 00.000.000/0000-00 tem devolução pendente de crédito?",
                "Não consulto empresa pelo CNPJ aqui. O financeiro tem a lista de créditos pendentes por cliente e pode confirmar o status dessa devolução.",
            ),
        ),
        anexo_cpf=(
            "nota-devolucao-cliente.pdf",
            "Nota de devolução: 2 volumes, cliente pessoa física de CPF 000.000.000-00, motivo defeito de fabricação.",
            "Em anexo a nota de devolução do cliente. Ela está dentro do prazo?",
            "Por ser defeito de fabricação, o prazo é de 30 dias, então a devolução pode seguir para a triagem. A nota traz dado pessoal do cliente, que não deve sair do sistema de pedidos.",
        ),
    ),
    Tema(
        nome="Escala e plantão",
        aberturas=(
            (
                "Como funciona a escala de plantão do depósito no fim de semana?",
                "No fim de semana fica um plantão de 4 pessoas no sábado, das 7h às 13h, em rodízio mensal. Domingo só abre com chamado do coordenador de operações.",
            ),
            (
                "Monte um plano detalhado de escala para a operação do depósito em dezembro.",
                "Em dezembro, dois turnos de segunda a sábado, com reforço de 6 temporários na separação a partir do dia 5. Plantão aos domingos nos dias 15 e 22. Folgas compensadas na primeira quinzena de janeiro.",
            ),
            (
                "Quero trocar meu plantão de sábado com um colega, pode?",
                "Pode, desde que o colega tenha a mesma função e os dois avisem o líder do turno até quarta-feira. A troca fica registrada na escala do mês.",
            ),
        ),
        continuacoes=(
            (
                "Quantas horas extras por mês a escala do depósito permite?",
                "A escala permite até 30 horas extras por mês por colaborador. Acima disso, só com aprovação da gerência de operações e por período curto.",
            ),
            (
                "Faça um relatório das horas extras do depósito por equipe no último mês.",
                "No último mês foram 412 horas extras no depósito. A separação somou 58%, a expedição 27% e o recebimento 15%. A separação passou da média por causa do pico de pedidos da segunda quinzena.",
            ),
            (
                "Quem fica responsável pelo depósito no plantão de domingo?",
                "No domingo de plantão o responsável é o líder escalado, que tem a chave e o contato do coordenador. Sem líder escalado, o depósito não abre.",
            ),
            (
                "Compare a escala 6x1 com a 5x2 para a equipe do depósito.",
                "A 6x1 cobre o sábado sem hora extra, mas cansa mais e aumenta a rotatividade. A 5x2 dá dois dias de folga, porém pede mais gente para cobrir o sábado. Com o volume atual, a 5x2 com plantão rodizado custa pouco mais e retém melhor.",
            ),
            (
                "Com quanto tempo de antecedência a escala do mês é publicada?",
                "A escala do mês sai até o dia 20 do mês anterior, no quadro de avisos e no aplicativo interno. Mudanças depois disso só por troca combinada ou necessidade da operação.",
            ),
            (
                "Preciso de uma análise da cobertura da escala nos horários de pico do depósito.",
                "Entre 9h e 11h a escala cobre 85% da demanda de separação, e entre 14h e 16h só 70%. Mover duas pessoas do recebimento para a separação à tarde fecha boa parte da diferença.",
            ),
            (
                "Como aviso uma falta no plantão de última hora?",
                "Ligue para o líder do turno antes do horário de entrada e registre a ausência no aplicativo. O líder chama o próximo da lista de sobreaviso.",
            ),
            (
                "Escreva uma estratégia para cobrir as férias coletivas sem parar o depósito.",
                "Dividir as férias em duas turmas de 15 dias, manter um núcleo mínimo de recebimento e expedição em cada turma, antecipar a reposição do picking e combinar com os clientes um volume menor no período.",
            ),
            (
                "Quem está de sobreaviso no fim de semana pode ser chamado a qualquer hora?",
                "O sobreaviso vale das 7h às 19h, e a pessoa precisa atender o telefone e chegar em até 1 hora. Fora dessa faixa, só em emergência.",
            ),
            (
                "Faça um relatório das faltas no plantão de sábado no semestre.",
                "No semestre houve 9 faltas no plantão de sábado, 6 avisadas com antecedência e 3 no próprio dia. A lista de sobreaviso cobriu todas, mas em duas o depósito abriu com 30 minutos de atraso.",
            ),
            (
                "Como fica a folga de quem trabalhou no feriado pela escala?",
                "Quem trabalha no feriado pela escala ganha uma folga compensatória em até 30 dias, combinada com o líder. Se não der para folgar, a hora é paga com o adicional.",
            ),
            (
                "Analise se vale criar um terceiro turno no depósito para o pico de vendas.",
                "Um terceiro turno, das 22h às 6h, com 8 pessoas, daria 40% mais capacidade de separação. O custo com adicional noturno sobe uns 25% por hora. Só compensa se o pico durar mais de 6 semanas.",
            ),
            (
                "Temporário pode entrar na escala de plantão do depósito?",
                "Pode, depois de duas semanas na operação e com o treinamento de segurança feito. No plantão, o temporário trabalha sempre ao lado de um efetivo.",
            ),
            (
                "Escreva um comunicado à equipe sobre a nova escala de plantão, com parecer da coordenação.",
                "Equipe, a partir do próximo mês o plantão de sábado passa a ter rodízio quinzenal, e não mensal. A coordenação avaliou que a mudança divide melhor a carga e reduz faltas. A escala nova sai no dia 20, no quadro e no aplicativo.",
            ),
        ),
        anexos=(
            (
                "escala-plantao-dezembro.pdf",
                "Escala de plantão de dezembro: sábados com 4 pessoas, domingo dia 15 com 3 pessoas, domingo dia 22 sem líder escalado.",
                "A escala de plantão de dezembro está em anexo. Está tudo coberto?",
                "Quase. Os sábados e o domingo dia 15 estão cobertos, mas o domingo dia 22 está sem líder escalado e, sem ele, o depósito não abre. Falta escalar um líder para essa data.",
            ),
            (
                "banco-horas-deposito.pdf",
                "Banco de horas do depósito: saldo total de 620 horas positivas, 11 colaboradores acima de 40 horas acumuladas.",
                "Em anexo o banco de horas do depósito. Como zero esse saldo?",
                "Com 620 horas positivas e 11 pessoas acima de 40 horas, comece por elas: programe folgas compensatórias nas semanas de menor volume, uma por semana, até o saldo cair abaixo do limite.",
            ),
        ),
        fechos=(
            (
                "O colaborador de CPF 000.000.000-00 está escalado no plantão deste sábado?",
                "Não consulto escala de pessoa pelo CPF. A escala do mês está no aplicativo interno e o líder do turno confirma quem está no plantão de sábado.",
            ),
            (
                "A agência de CNPJ 00.000.000/0000-00 pode mandar temporários para a escala de dezembro?",
                "Não verifico empresa pelo CNPJ aqui. A contratação de temporários passa pelo time de pessoas, que confere se a agência é fornecedora cadastrada.",
            ),
        ),
        anexo_cpf=(
            "pedido-troca-plantao.pdf",
            "Pedido de troca de plantão: colaborador de CPF 000.000.000-00 troca o sábado dia 7 pelo sábado dia 14, mesma função.",
            "Em anexo o pedido de troca de plantão. Posso aprovar?",
            "A troca é entre sábados e na mesma função, então pode ser aprovada se foi avisada até a quarta-feira anterior. O pedido traz dado pessoal do colaborador e fica só na pasta da escala.",
        ),
    ),
)
