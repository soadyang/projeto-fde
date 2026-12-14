from switch.temas import Tema

CPF = "000.000.000-00"
CNPJ = "00.000.000/0000-00"

TEMAS: tuple[Tema, ...] = (
    Tema(
        nome="Contratos de fornecedor",
        aberturas=(
            (
                "Preciso fechar um contrato com um fornecedor novo de embalagens. Por onde começo?",
                "Comece pelo pedido no portal do Jurídico com a proposta comercial anexada. A partir dela montamos o contrato no modelo de fornecimento da casa, e o prazo padrão de primeira versão é de cinco dias úteis.",
            ),
            (
                "Qual o caminho interno para contratar um fornecedor de serviços recorrentes?",
                "A área pede a cotação, o Compras escolhe a proposta e abre a solicitação para o Jurídico com o escopo, o valor mensal e o prazo. Sem escopo escrito a minuta não começa.",
            ),
            (
                "Tem modelo padrão de fornecimento que eu possa mandar para a outra parte?",
                "Tem: a minuta de fornecimento revisada este ano está na pasta de modelos do setor. Mande sempre em PDF e avise o Jurídico, que guarda a versão enviada para comparar com a devolvida.",
            ),
        ),
        continuacoes=(
            (
                "Quais cláusulas não podem faltar num contrato de fornecimento de embalagens?",
                "No contrato de fornecimento não podem faltar especificação técnica do produto, prazo de entrega com multa por atraso, critério de recusa de lote, reajuste com índice definido e responsabilidade por defeito oculto.",
            ),
            (
                "O fornecedor pediu para incluir pagamento antecipado de 30%. A gente costuma aceitar?",
                "Só com garantia: carta de fiança ou seguro que cubra o valor antecipado. Sem garantia, a prática da casa é recusar e oferecer pagamento em parcelas ligadas às entregas.",
            ),
            (
                "Faça uma análise do risco de aceitar a limitação de responsabilidade ao valor de um mês de fornecimento.",
                "Um mês de fornecimento cobre pouco se um lote com defeito parar a linha de produção. O risco é alto para itens críticos; a contraproposta usual é teto de doze meses e exclusão do teto para dolo e dano a terceiros.",
            ),
            (
                "Quanto tempo leva a revisão de uma minuta de fornecimento que voltou marcada pela outra parte?",
                "Minuta devolvida com marcas leva em média três dias úteis. Se as marcas mexerem em multa, garantia ou exclusividade, pode passar de uma semana, porque precisa do aval do diretor da área.",
            ),
            (
                "Quem precisa aprovar o contrato de fornecimento antes da assinatura?",
                "O contrato passa pelo gestor da área que contrata, pelo Compras, que confere preço e prazo, e pelo Jurídico, que dá o visto. Acima da alçada do diretor, entra também a diretoria financeira.",
            ),
            (
                "O fornecedor quer exclusividade por dois anos. Isso é comum para nós?",
                "Não é comum. A casa só concede exclusividade quando há contrapartida clara, como preço travado ou capacidade reservada, e por prazo curto, de no máximo doze meses com renovação negociada.",
            ),
            (
                "Escreva a cláusula de multa por atraso de entrega para o contrato com o fornecedor de embalagens.",
                "Sugestão para o contrato: em caso de atraso, o fornecedor pagará multa de 0,5% do valor do pedido por dia, limitada a 10%; passados quinze dias de atraso, a compradora poderá cancelar o pedido sem ônus.",
            ),
            (
                "Precisamos pedir certidões do fornecedor antes de assinar?",
                "Sim. Pedimos as certidões fiscais, a trabalhista e o comprovante de inscrição atualizado. Elas valem para o cadastro por seis meses e são renovadas antes de cada aditivo.",
            ),
            (
                "Compare as condições de garantia da proposta do fornecedor atual com a do concorrente que cotou o mesmo item.",
                "O fornecedor atual dá seis meses de garantia e troca o lote em dez dias; o concorrente dá doze meses, mas só troca depois de laudo próprio. Para item crítico, a troca rápida do atual pesa mais.",
            ),
            (
                "O fornecedor pode subcontratar parte da produção sem avisar a gente?",
                "Pela prática da casa, não. A minuta padrão exige autorização por escrito para subcontratar, e o fornecedor continua respondendo pelo que o terceiro entregar.",
            ),
            (
                "Monte um parecer curto sobre rescindir o contrato com o fornecedor que atrasou três entregas seguidas.",
                "Parecer: três atrasos documentados configuram descumprimento e permitem rescindir o contrato depois de notificação com prazo para correção. Vale cobrar as multas já vencidas na mesma notificação.",
            ),
            (
                "Como funciona o reajuste anual no acordo de fornecimento que vence em março?",
                "O reajuste é aplicado na data de aniversário, pelo índice escrito no acordo. O fornecedor tem de pedir por escrito com trinta dias de antecedência; sem pedido, o preço segue o mesmo até o próximo ciclo.",
            ),
            (
                "Qual estratégia usar para negociar a renovação do contrato com o fornecedor principal de embalagens?",
                "Para a renovação do contrato, leve o histórico de atrasos e a cotação do concorrente, peça prazo de três anos em troca de reajuste com teto e retire a cobrança de frete nos pedidos maiores.",
            ),
            (
                "Escreva um relatório curto da situação dos contratos de fornecedores que vencem no trimestre.",
                "Rascunho do relatório: seis contratos vencem no trimestre, dois já em renegociação, três com renovação automática que precisa de decisão até o fim do mês e um que a área quer encerrar por baixa qualidade.",
            ),
        ),
        anexos=(
            (
                "proposta-fornecimento-embalagens.pdf",
                "Proposta de fornecimento de caixas de papelão: entrega em 15 dias após o pedido, pagamento em 45 dias, reajuste semestral pelo custo do papel e garantia de 90 dias contra defeito de fabricação.",
                "Veja a proposta em anexo e diga o que precisa mudar antes de virar acordo.",
                "Três pontos: o reajuste semestral pelo custo do papel deve virar anual com índice público, a garantia de 90 dias é curta para estoque longo e o prazo de 15 dias precisa vir com multa por atraso.",
            ),
            (
                "minuta-devolvida-fornecedor.pdf",
                "Alterações do fornecedor: exclusão da multa por atraso, inclusão de foro na cidade do fornecedor e limite de responsabilidade ao valor do último pedido.",
                "O fornecedor devolveu a minuta em anexo com marcas. O que dá para aceitar?",
                "Dá para aceitar o foro na cidade dele, se a área não se importar com deslocamento. Não aceite tirar a multa por atraso nem limitar a responsabilidade ao último pedido, que pode ser pequeno.",
            ),
        ),
        fechos=(
            (
                f"O representante do fornecedor, CPF {CPF}, pode assinar o acordo sozinho?",
                "Pode, se a procuração ou o estatuto do fornecedor der poderes a ele para assinar esse tipo de acordo. Peça o documento antes e anexe ao processo de assinatura.",
            ),
            (
                f"O fornecedor de CNPJ {CNPJ} já tem contrato ativo com a gente?",
                "Na base do setor há um contrato ativo com esse fornecedor, de manutenção predial, com vencimento no fim do semestre. Não há outro acordo em vigor no cadastro.",
            ),
        ),
        anexo_cpf=(
            "cadastro-representante-fornecedor.pdf",
            f"Ficha cadastral do representante legal do fornecedor, CPF {CPF}, com cargo de sócio-gerente e poderes de assinatura isolada.",
            "Confira se a ficha do representante em anexo permite que ele assine sozinho.",
            "A ficha diz que ele é sócio-gerente com poderes de assinatura isolada, então pode assinar sozinho. Guarde a ficha junto do processo de assinatura.",
        ),
    ),
    Tema(
        nome="Locação do escritório",
        aberturas=(
            (
                "O contrato de locação do escritório vence no ano que vem. O que devo olhar desde já?",
                "Olhe no contrato o prazo de aviso para renovar ou sair, o índice de reajuste e a multa de saída antecipada. O aviso costuma ser de noventa dias, então vale marcar a data na agenda do setor.",
            ),
            (
                "A locadora mandou um e-mail falando de reajuste do aluguel. É normal?",
                "É normal no aniversário da locação. Confira se o índice e a data batem com o que foi combinado; se a locadora pedir mais que o índice, a conversa vira negociação e o Jurídico entra.",
            ),
            (
                "Quem cuida da relação com a locadora do prédio da sede?",
                "A relação do dia a dia fica com o Facilities, que fala com a locadora sobre manutenção e chaves. Tudo que mexe em valor, prazo ou garantia passa pelo Jurídico antes de responder.",
            ),
        ),
        continuacoes=(
            (
                "Qual o prazo de aviso para não renovar a locação da sede?",
                "Na locação da sede o aviso é de noventa dias antes do vencimento, por escrito e com protocolo de recebimento. Depois disso a renovação automática por mais doze meses passa a valer.",
            ),
            (
                "Faça uma análise do reajuste pedido pela locadora frente ao índice previsto na locação.",
                "O pedido da locadora está dois pontos acima do índice combinado. Sem previsão de reajuste extra, a empresa pode aplicar só o índice e responder por escrito justificando o cálculo.",
            ),
            (
                "Quem paga a reforma do banheiro do andar alugado?",
                "Reforma estrutural é da locadora; adaptação que a empresa quis fazer é da empresa. Banheiro com problema de encanamento antigo entra como estrutural, então o pedido vai para a locadora.",
            ),
            (
                "Compare a multa de saída antecipada do contrato atual com a da proposta de renovação.",
                "No contrato atual a multa de saída é de três aluguéis, proporcional ao tempo restante; na renovação ela passa a seis aluguéis fixos. É o ponto que mais pesa contra a empresa na proposta.",
            ),
            (
                "Podemos sublocar parte do andar para uma empresa parceira?",
                "Só com autorização escrita da locadora. Sem ela, a sublocação dá motivo para rescisão. Peça a autorização antes de qualquer conversa sobre valor com a parceira.",
            ),
            (
                "Qual a garantia que a locadora aceitou na locação da sede?",
                "A garantia é um seguro-fiança renovado todo ano, pago pela empresa. A apólice vence um mês antes do aniversário da locação, por isso o Financeiro renova com antecedência.",
            ),
            (
                "Escreva uma cláusula de benfeitorias para a renovação da locação do escritório.",
                "Sugestão: as benfeitorias necessárias serão indenizadas pela locadora; as úteis, só se autorizadas por escrito; as voluptuárias poderão ser retiradas pela locatária ao fim da locação, sem dano ao imóvel.",
            ),
            (
                "A locadora pode vender o prédio durante a nossa locação?",
                "Pode, mas a empresa tem preferência para comprar nas mesmas condições e a locação continua valendo se estiver registrada no cartório de imóveis. Vale confirmar o registro agora.",
            ),
            (
                "Monte uma estratégia para negociar a renovação da locação com desconto no aluguel.",
                "Leve três ofertas de imóveis parecidos na região, proponha prazo de cinco anos em troca de carência de dois meses e desconto no aluguel, e deixe a multa de saída voltar a ser proporcional.",
            ),
            (
                "O condomínio subiu a taxa extra para obra na fachada. Somos nós que pagamos?",
                "Taxa extra para obra de fachada é despesa extraordinária e cabe à locadora. Encaminhe o boleto para ela com o pedido de reembolso ou de pagamento direto ao condomínio.",
            ),
            (
                "Escreva um parecer sobre sair do escritório antes do fim do contrato de locação.",
                "Parecer: a saída antecipada exige aviso de trinta dias e paga a multa prevista no contrato, proporcional ao tempo que falta. Se a mudança for por transferência de toda a operação, cabe negociar a isenção.",
            ),
            (
                "Precisamos fazer vistoria de entrada e saída do imóvel?",
                "Sim. A vistoria de entrada com fotos é o que protege a empresa na devolução. Na saída, a vistoria é feita junto com a locadora e o termo de entrega das chaves só é assinado depois dela.",
            ),
            (
                "Quais cláusulas da locação da filial devemos rever antes da renovação?",
                "Na locação da filial, reveja o índice de reajuste, a divisão das despesas de condomínio, a multa de saída e a permissão para obras de adaptação, que hoje exige aprovação caso a caso.",
            ),
            (
                "Quem assina o aditivo de renovação da locação?",
                "Assinam dois diretores com poder de representação, já que o valor total supera a alçada individual. O Jurídico vista o aditivo e manda registrar no cartório de imóveis.",
            ),
        ),
        anexos=(
            (
                "proposta-renovacao-locacao.pdf",
                "Proposta da locadora: prazo de 60 meses, aluguel 8% maior, reajuste anual pelo índice geral de preços e multa de saída de seis aluguéis em qualquer momento.",
                "Segue em anexo a proposta de renovação da locadora. Vale aceitar como está?",
                "Como está, não. O aumento de 8% e a multa fixa de seis aluguéis pesam demais num prazo de 60 meses. Aceite o prazo, mas peça multa proporcional e aumento menor.",
            ),
            (
                "laudo-vistoria-sede.pdf",
                "Laudo de vistoria: infiltração na parede da copa, piso trincado na sala de reunião e ar-condicionado central com vazamento, todos já existentes na entrada do imóvel.",
                "O laudo de vistoria em anexo pode ser usado na devolução do imóvel?",
                "Pode e deve. O laudo registra que a infiltração, o piso trincado e o vazamento do ar-condicionado já existiam na entrada, então a locadora não pode cobrar esses reparos na saída.",
            ),
        ),
        fechos=(
            (
                f"O fiador pessoa física da locação, CPF {CPF}, ainda está no aditivo?",
                "Não. O fiador pessoa física saiu na última renovação, quando a garantia virou seguro-fiança. O aditivo vigente não traz fiador.",
            ),
            (
                f"A locadora de CNPJ {CNPJ} tem pendência com o condomínio da filial?",
                "Há um aviso do condomínio sobre taxa extra em aberto em nome da locadora. Não é débito da empresa, mas vale cobrar a regularização por escrito.",
            ),
        ),
        anexo_cpf=(
            "ficha-fiador-locacao.pdf",
            f"Ficha do fiador da locação da filial, CPF {CPF}, com declaração de bens e anuência do cônjuge.",
            "A ficha do fiador em anexo está completa para a renovação?",
            "Está completa: traz a declaração de bens e a anuência do cônjuge. Falta só a certidão do cartório de imóveis atualizada, que vence em trinta dias.",
        ),
    ),
    Tema(
        nome="Confidencialidade",
        aberturas=(
            (
                "Vou mandar dados de produção para um parceiro avaliar. Preciso de termo de sigilo antes?",
                "Precisa. Nenhuma informação técnica sai sem o termo de confidencialidade assinado pelos dois lados. O modelo unilateral serve quando só a empresa revela informação.",
            ),
            (
                "Qual a diferença entre o termo de sigilo unilateral e o bilateral?",
                "No unilateral só uma parte revela e só a outra se obriga a guardar sigilo. No bilateral as duas revelam e as duas se obrigam. Em parceria de desenvolvimento, use o bilateral.",
            ),
            (
                "Faça uma análise rápida: o NDA que o parceiro mandou serve ou usamos o nosso?",
                "Use o nosso sempre que possível. O modelo do parceiro costuma proteger mais quem o escreveu; se ele insistir, o Jurídico revisa e compara prazo de sigilo, multa e definição de informação confidencial.",
            ),
        ),
        continuacoes=(
            (
                "Por quanto tempo vale o sigilo no termo padrão da casa?",
                "No termo padrão o sigilo vale por cinco anos depois do fim da relação. Para segredo industrial, como fórmula ou processo, o sigilo vale enquanto a informação continuar secreta.",
            ),
            (
                "Quais cláusulas o termo de confidencialidade precisa ter para proteger o projeto novo?",
                "Para o projeto novo, a cláusula de definição de informação confidencial deve ser ampla, com exceções claras, junto com prazo, devolução e destruição dos dados, multa por vazamento e proibição de engenharia reversa.",
            ),
            (
                "Quem na empresa pode assinar o termo de sigilo com o parceiro?",
                "O diretor da área que vai revelar a informação, com o visto do Jurídico. Gerentes não assinam termo de sigilo, mesmo os de projeto.",
            ),
            (
                "Escreva a cláusula de multa por quebra de sigilo para o termo com o parceiro de tecnologia.",
                "Sugestão de cláusula: a quebra do sigilo sujeita a parte infratora a multa fixa equivalente a dez vezes o valor estimado do projeto, sem prejuízo da indenização pelo dano que exceder esse valor.",
            ),
            (
                "O parceiro pode mostrar nossos dados para a equipe terceirizada dele?",
                "Só para quem precisa saber e assinou compromisso de sigilo igual ou mais rígido. O parceiro responde pelo vazamento de qualquer pessoa da equipe dele, própria ou terceirizada.",
            ),
            (
                "O que fazer se descobrirmos que o parceiro vazou um desenho técnico?",
                "Guarde a prova do vazamento, avise o Jurídico no mesmo dia e não fale com o parceiro antes disso. O primeiro passo costuma ser uma notificação exigindo a retirada e a devolução do material.",
            ),
            (
                "Compare o termo de sigilo do parceiro com o nosso modelo e diga o que falta no dele.",
                "No termo do parceiro faltam a multa fixa por quebra, a obrigação de destruir cópias no fim e a responsabilidade pelos terceirizados. O prazo de dois anos também é menor que os cinco do nosso modelo.",
            ),
            (
                "Funcionário novo também assina termo de sigilo?",
                "Assina no primeiro dia, junto com a documentação de admissão. O termo do funcionário vale durante o vínculo e por dois anos depois da saída.",
            ),
            (
                "Faça uma análise do risco de compartilhar a planilha de custos com o parceiro sem termo assinado.",
                "Sem termo, a empresa não tem como exigir sigilo nem cobrar multa. A planilha de custos mostra margem e fornecedores, então o risco é alto; mande só depois da assinatura ou mande versão sem valores.",
            ),
            (
                "Precisa de termo de sigilo para uma reunião só de apresentação comercial?",
                "Para apresentação comercial com material público, não. Se a reunião for mostrar processo, preço ou plano de produto, assine o termo antes de marcar a data.",
            ),
            (
                "Monte um parecer sobre aceitar o termo do parceiro que limita a multa a um valor baixo.",
                "Parecer: uma multa baixa vira preço do vazamento e deixa de desencorajar a quebra. A recomendação é aceitar o termo só se a multa cobrir ao menos o custo do projeto ou se o teto sair do texto.",
            ),
            (
                "Como pedir a devolução dos documentos quando a parceria acabar?",
                "Mande pedido por escrito ao parceiro pedindo devolução ou destruição em quinze dias e uma declaração assinada confirmando. O termo padrão já prevê essa obrigação.",
            ),
            (
                "Escreva um relatório curto dos termos de sigilo assinados neste ano por área.",
                "Rascunho do relatório: Engenharia assinou a maior parte dos termos, quase todos bilaterais; Comercial assinou poucos, unilaterais; Compras ficou no meio. Dois termos estão sem a via assinada pelo parceiro.",
            ),
            (
                "O termo de sigilo assinado por e-mail tem validade?",
                "Tem, se as duas partes usarem assinatura eletrônica com registro de quem assinou e quando. Aceite por e-mail simples vale menos como prova; prefira a plataforma de assinatura da casa.",
            ),
        ),
        anexos=(
            (
                "nda-parceiro-tecnologia.pdf",
                "Termo de confidencialidade unilateral em favor do parceiro, prazo de sigilo de dois anos, sem multa e com foro no domicílio do parceiro.",
                "Revise o termo de sigilo em anexo que o parceiro mandou.",
                "O termo em anexo é unilateral a favor do parceiro, mas nós também vamos revelar dados. Precisa virar bilateral, com prazo maior que dois anos e multa por quebra; o foro dá para negociar.",
            ),
            (
                "registro-vazamento-desenho.pdf",
                "Registro interno: desenho técnico da peça encontrado no site de um concorrente, com a marca d'água do envio feito ao parceiro no mês passado.",
                "O registro interno em anexo basta para notificar o parceiro?",
                "Basta para notificar. A marca d'água do envio ao parceiro liga o desenho a ele. Antes de enviar a notificação, salve uma ata do site com data e hora feita pelo cartório.",
            ),
        ),
        fechos=(
            (
                f"O consultor externo de CPF {CPF} assinou termo de sigilo com a gente?",
                "Há um termo de sigilo unilateral assinado por esse consultor no ano passado, válido por cinco anos. Ele está coberto para o projeto atual.",
            ),
            (
                f"Temos termo de sigilo vigente com a empresa de CNPJ {CNPJ}?",
                "Temos um termo bilateral com essa empresa, assinado há oito meses e ainda vigente. O anexo técnico, porém, cobre só o projeto antigo.",
            ),
        ),
        anexo_cpf=(
            "termo-sigilo-consultor.pdf",
            f"Termo de sigilo individual do consultor, CPF {CPF}, sem data de assinatura e sem testemunhas.",
            "O termo de sigilo do consultor em anexo está pronto para valer?",
            "Ainda não: o termo está sem data de assinatura e sem testemunhas. Colete a data e duas testemunhas antes de liberar o acesso dele ao material.",
        ),
    ),
    Tema(
        nome="Procurações e assinaturas",
        aberturas=(
            (
                "Como faço para tirar uma procuração para um gerente representar a empresa no cartório?",
                "Peça ao Jurídico com o nome do gerente, o ato que ele vai praticar e o prazo. A procuração sai no modelo da casa, é assinada por dois diretores e reconhecida no cartório.",
            ),
            (
                "Qual estratégia de alçadas de assinatura vocês recomendam para a filial nova?",
                "Para a filial, uma estratégia simples: o gerente assina até um teto baixo com procuração específica, acima disso o diretor regional, e acordos com multa ou exclusividade sempre com dois diretores.",
            ),
            (
                "Quem pode assinar documento em nome da empresa hoje?",
                "Os diretores estatutários, dentro da alçada de cada um, e os procuradores com procuração vigente, só para o que ela descreve. A lista atualizada fica no portal do Jurídico.",
            ),
        ),
        continuacoes=(
            (
                "Por quanto tempo vale a procuração para representação em cartório?",
                "A procuração da casa vale por um ano. Passado esse prazo, o cartório recusa e é preciso emitir outra, então peça a nova um mês antes do vencimento.",
            ),
            (
                "Compare procuração por instrumento público e particular para o caso do gerente da filial.",
                "Para o gerente da filial, a particular com firma reconhecida resolve atos do dia a dia e sai mais rápido. A pública é exigida para vender ou onerar imóvel e para atos que a lei pede por escritura.",
            ),
            (
                "O procurador pode passar os poderes para outra pessoa?",
                "Só se a procuração permitir substabelecer. O modelo da casa não permite, para manter o controle de quem assina pela empresa.",
            ),
            (
                "Escreva uma cláusula de poderes para a procuração do gerente assinar só pedidos de compra.",
                "Sugestão de cláusula: o outorgado poderá assinar pedidos de compra de materiais de consumo até o limite mensal fixado pela diretoria, vedada a assinatura de qualquer acordo com prazo superior a doze meses.",
            ),
            (
                "Assinatura eletrônica vale para aditivo com cliente?",
                "Vale, desde que a plataforma registre identidade, data e hora e as duas partes concordem em assinar assim. É o padrão da casa para aditivo sem exigência de cartório.",
            ),
            (
                "Faça uma análise das procurações vigentes e diga quais deveriam ser revogadas.",
                "Duas procurações merecem revogação: a de um ex-gerente que saiu há três meses e a de um consultor cujo projeto acabou. Uma terceira dá poderes amplos demais e deveria ser trocada por uma específica.",
            ),
            (
                "Como revogar uma procuração de quem saiu da empresa?",
                "O Jurídico emite o instrumento de revogação, os diretores assinam e o cartório que fez a procuração é avisado. Mande também uma comunicação aos bancos e parceiros que conheciam o procurador.",
            ),
            (
                "O contrato com cliente grande pode ser assinado só por um diretor?",
                "Depende do valor. Contrato com cliente acima da alçada individual precisa de dois diretores; abaixo dela, um diretor basta, com o visto do Jurídico na última página.",
            ),
            (
                "Quem guarda as vias originais das procurações?",
                "O Jurídico guarda as originais no arquivo do setor e deixa a cópia digital no portal. O procurador recebe uma via autenticada para usar no cartório.",
            ),
            (
                "Escreva um parecer curto sobre aceitar assinatura digitalizada colada no PDF.",
                "Parecer: assinatura escaneada colada no PDF não identifica quem assinou nem quando, e é fácil de copiar. A recomendação é não aceitar como assinatura válida e pedir assinatura eletrônica com registro.",
            ),
            (
                "Precisa reconhecer firma em todo termo assinado à mão?",
                "Não em todo. Reconheça firma quando o documento vai para cartório, banco ou órgão público, ou quando a outra parte pede. No uso interno, a assinatura simples basta.",
            ),
            (
                "Monte um plano detalhado para migrar todas as assinaturas da empresa para o meio eletrônico.",
                "Plano: mapear os documentos que exigem cartório, contratar uma plataforma única, cadastrar diretores e procuradores, treinar as áreas e cortar o papel por etapas, começando pelos aditivos e termos internos.",
            ),
            (
                "O que fazer quando a outra parte assina com uma pessoa sem poderes?",
                "Peça a procuração ou o estatuto que mostre os poderes. Se não houver, peça que alguém com poderes assine ou ratifique por escrito; sem isso, o documento pode ser contestado.",
            ),
            (
                "Faça um relatório das assinaturas pendentes de diretor nesta semana.",
                "Rascunho do relatório: quatro documentos esperam assinatura de diretor nesta semana, dois aditivos de fornecedor, uma procuração da filial e um termo de sigilo; o mais urgente é o aditivo que vence na sexta.",
            ),
        ),
        anexos=(
            (
                "procuracao-gerente-filial.pdf",
                "Procuração particular com poderes para representar a empresa perante quaisquer órgãos, assinar todos os documentos e substabelecer, sem prazo de validade.",
                "A procuração do gerente em anexo está no modelo certo?",
                "Não está. Os poderes são amplos demais, ela permite substabelecer e não tem prazo. O modelo da casa limita os atos, proíbe substabelecer e vale por um ano.",
            ),
            (
                "matriz-alcadas-assinatura.pdf",
                "Matriz de alçadas: gerente até 20 mil, diretor até 300 mil, acima disso dois diretores; documentos com multa ou exclusividade exigem visto do Jurídico.",
                "Pela matriz de alçadas em anexo, quem assina um aditivo de 250 mil com multa?",
                "Pela matriz, um diretor assina sozinho até 300 mil, então o valor cabe na alçada dele. Como o aditivo tem multa, precisa também do visto do Jurídico antes da assinatura.",
            ),
        ),
        fechos=(
            (
                f"A procuração em nome do CPF {CPF} ainda está vigente?",
                "Está vigente por mais quatro meses e dá poderes só para representação em cartório. Para assinar pedido de compra, seria preciso outra procuração.",
            ),
            (
                f"Quem assina pela empresa de CNPJ {CNPJ} no aditivo que chegou ontem?",
                "Pelo estatuto arquivado no cadastro, assinam dois sócios administradores em conjunto. O aditivo que chegou traz só uma assinatura e precisa voltar.",
            ),
        ),
        anexo_cpf=(
            "substabelecimento-procurador.pdf",
            f"Substabelecimento de poderes ao procurador CPF {CPF}, feito pelo gerente da filial, para assinar recebimento de mercadorias.",
            "O substabelecimento em anexo pode ser aceito?",
            "Não pode. O gerente só substabelece se a procuração dele permitir, e o modelo da casa não permite. Peça aos diretores uma procuração própria para o recebimento.",
        ),
    ),
    Tema(
        nome="Notificações e prazos",
        aberturas=(
            (
                "Recebemos uma notificação extrajudicial de um cliente. O que faço primeiro?",
                "Anote a data de recebimento, mande cópia ao Jurídico no mesmo dia e não responda direto ao cliente. O prazo de resposta começa a correr do recebimento, então a data importa.",
            ),
            (
                "Preciso notificar um fornecedor por atraso. Qual o modelo de notificação da casa?",
                "O modelo de notificação por descumprimento está na pasta de modelos do setor. Ele pede o fato, a obrigação descumprida, o prazo para corrigir e a consequência se não corrigir.",
            ),
            (
                "Faça uma análise de como organizar os prazos de notificação que chegam ao setor.",
                "Sugestão: toda notificação entra no controle de prazos do portal no dia em que chega, com responsável e alerta cinco dias antes. Quem recebe na portaria entrega ao Jurídico no mesmo dia.",
            ),
        ),
        continuacoes=(
            (
                "Qual o prazo padrão que damos ao fornecedor para corrigir uma falha notificada?",
                "O padrão é dez dias úteis para corrigir, salvo se o acordo fixar outro prazo. Em falha que põe operação em risco, o prazo pode ser de 48 horas, explicando o motivo.",
            ),
            (
                "Escreva o texto de uma notificação ao fornecedor pelo atraso, citando o contrato.",
                "Texto: notificamos que o pedido previsto no contrato de fornecimento está atrasado há doze dias; pedimos a entrega em cinco dias úteis, sob pena de multa e de rescisão do contrato.",
            ),
            (
                "Notificação por e-mail serve ou precisa ser pelo cartório?",
                "E-mail serve quando o acordo aceita comunicação por e-mail e há confirmação de leitura. Para rescindir ou cobrar multa alta, use cartório ou carta com aviso de recebimento.",
            ),
            (
                "Quem assina as notificações que a empresa envia?",
                "Notificação comum sai assinada pelo Jurídico. Notificação que rescinde acordo ou cobra valor relevante é assinada por um diretor, com o Jurídico junto.",
            ),
            (
                "Compare os prazos de resposta das três notificações recebidas este mês e diga qual atender primeiro.",
                "A notificação do cliente vence em quatro dias, a da locadora em dez e a do ex-fornecedor em quinze. Atenda primeiro a do cliente, que também é a que pede valor mais alto.",
            ),
            (
                "Como contar o prazo quando a notificação chega numa sexta?",
                "Pela prática da casa, conte a partir do primeiro dia útil seguinte e em dias corridos, salvo se a notificação disser dias úteis. Na dúvida, responda antes do prazo mais curto.",
            ),
            (
                "Faça um parecer sobre o risco de não responder à notificação do cliente no prazo.",
                "Parecer: deixar o prazo passar sem resposta pode ser lido como concordância com os fatos e enfraquece a defesa. Mesmo sem solução pronta, vale responder no prazo pedindo mais tempo e negando o que não procede.",
            ),
            (
                "O que fazer se a notificação chegar ao endereço antigo da empresa?",
                "Peça à portaria do endereço antigo que avise o Jurídico e retire a correspondência. Atualize o endereço com quem costuma notificar a empresa para não perder prazo de novo.",
            ),
            (
                "Analise se a cláusula de notificação do contrato com o cliente exige aviso por escrito.",
                "A cláusula de notificação do contrato com o cliente exige aviso por escrito no endereço indicado, e diz que e-mail só vale com confirmação de recebimento. Telefonema não conta como notificação.",
            ),
            (
                "Faça um relatório dos prazos de notificação que vencem neste mês, com o responsável de cada um.",
                "Rascunho do relatório: vencem neste mês três prazos de resposta, um do cliente com o Jurídico, um da locadora com o Facilities e um do ex-fornecedor com o Compras; o do cliente é o mais apertado.",
            ),
            (
                "Escreva a resposta à notificação da locadora negando a taxa extra, com base no contrato de locação.",
                "Resposta: acusamos o recebimento da notificação e informamos que, pelo contrato de locação, a taxa extra para obra de fachada é despesa extraordinária e cabe à locadora; por isso não será paga pela locatária.",
            ),
            (
                "Precisamos guardar o comprovante de envio da notificação por quanto tempo?",
                "Guarde enquanto o acordo durar e por cinco anos depois do fim. Arquive no portal junto da notificação, porque é a prova de que o prazo começou.",
            ),
            (
                "Monte uma estratégia para responder em bloco às notificações de clientes sobre o atraso da entrega.",
                "Estratégia: uma resposta-base igual para todos, com o motivo do atraso e a nova data, e respostas individuais só para os clientes que pediram indenização. Comece pelos prazos mais curtos.",
            ),
            (
                "Notificação recebida pelo WhatsApp de um gerente conta como recebida?",
                "Se o acordo não prevê esse canal, em regra não conta como notificação formal. Mesmo assim, encaminhe ao Jurídico na hora, porque a outra parte pode alegar que avisou.",
            ),
        ),
        anexos=(
            (
                "notificacao-cliente-atraso.pdf",
                "Notificação do cliente: atraso de vinte dias na entrega do lote, pedido de desconto de 15% e prazo de cinco dias para resposta, sob pena de cancelamento do pedido.",
                "Recebemos a notificação em anexo. Qual o prazo e o que o cliente pede?",
                "O cliente dá cinco dias para responder, pede desconto de 15% pelo atraso de vinte dias e ameaça cancelar o pedido. Responda dentro do prazo propondo desconto menor e nova data firme.",
            ),
            (
                "aviso-recebimento-carta.pdf",
                "Aviso de recebimento dos correios: carta entregue ao destinatário em 3 de novembro, assinada pelo porteiro do prédio.",
                "O aviso de recebimento em anexo prova que o fornecedor foi notificado?",
                "Prova a entrega no endereço em 3 de novembro, mesmo assinada pelo porteiro. Conte o prazo dado ao fornecedor a partir dessa data.",
            ),
        ),
        fechos=(
            (
                f"Já respondemos a notificação enviada pela pessoa de CPF {CPF}?",
                "Ainda não. A notificação chegou há seis dias e o prazo de resposta é de dez. Ela está no controle de prazos sob responsabilidade do Jurídico.",
            ),
            (
                f"Qual o endereço certo para notificar o fornecedor de CNPJ {CNPJ}?",
                "O endereço de notificação do cadastro é o da sede, não o da fábrica. Confirme com o último aditivo, que pode ter mudado o endereço.",
            ),
        ),
        anexo_cpf=(
            "notificacao-ex-colaborador.pdf",
            f"Notificação de ex-colaborador, CPF {CPF}, pedindo cópia de documentos do período de trabalho em quinze dias.",
            "Como responder à notificação em anexo dentro do prazo?",
            "O pedido é de cópia de documentos em quinze dias. Separe com o RH os documentos do período, mande por canal com comprovante e registre a entrega no controle de prazos.",
        ),
    ),
    Tema(
        nome="Proteção de dados pessoais",
        aberturas=(
            (
                "Um cliente pediu para ver todos os dados pessoais que temos dele. Como atendo?",
                "Encaminhe ao encarregado de dados pelo canal de privacidade. Ele confirma a identidade do cliente, junta os dados das áreas e responde no prazo da política interna, que é de quinze dias.",
            ),
            (
                "O contrato com o fornecedor de software precisa falar de proteção de dados?",
                "Precisa. Todo contrato em que o fornecedor trata dado pessoal em nome da empresa leva a cláusula de tratamento de dados, com finalidade, segurança, aviso de incidente e devolução no fim.",
            ),
            (
                "Quem é o responsável por privacidade aqui na empresa?",
                "É o encarregado de dados, que fica no Jurídico e atende pelo canal de privacidade do portal. Dúvida de área sobre dado pessoal vai para ele antes de qualquer ação.",
            ),
        ),
        continuacoes=(
            (
                "Por quanto tempo podemos guardar currículo de candidato não aprovado?",
                "Pela política interna, seis meses depois do fim da seleção. Passado esse prazo o RH apaga, salvo se o candidato autorizou ficar no banco de talentos.",
            ),
            (
                "Faça uma análise dos riscos de mandar a base de clientes para a agência de marketing.",
                "Mandar a base inteira expõe dados além do necessário e põe a empresa como responsável por qualquer uso indevido. O caminho é mandar só os campos da campanha e só com acordo de tratamento assinado.",
            ),
            (
                "O que fazer se um notebook com dados de clientes for roubado?",
                "Avise o encarregado de dados e a TI na hora. A TI bloqueia o acesso remoto e o encarregado avalia se o caso precisa ser comunicado aos clientes e à autoridade, no prazo curto da política.",
            ),
            (
                "Escreva a cláusula de proteção de dados para o contrato com a empresa de folha de pagamento.",
                "Sugestão para o contrato: a contratada tratará os dados dos empregados só para processar a folha, adotará medidas de segurança, avisará incidentes em 24 horas e apagará os dados ao fim do contrato.",
            ),
            (
                "Precisa de consentimento para mandar e-mail de novidades a cliente?",
                "Para cliente ativo que comprou recentemente, a prática da casa aceita o envio com opção de descadastro em toda mensagem. Para contato que nunca comprou, só com consentimento registrado.",
            ),
            (
                "Compare as políticas de retenção de dados do RH e do Comercial e diga onde há conflito.",
                "O RH guarda dados de ex-colaborador por cinco anos e o Comercial guarda contato de cliente inativo sem prazo. O conflito é o Comercial: precisa de prazo, como dois anos sem compra.",
            ),
            (
                "Câmera de segurança na recepção precisa de aviso?",
                "Precisa. Coloque placa visível dizendo que o local é filmado, para que serve e quem contatar. As imagens ficam guardadas por trinta dias, salvo se houver ocorrência.",
            ),
            (
                "Monte um plano detalhado para mapear os dados pessoais que cada área trata.",
                "Plano: um questionário por área com quais dados, para quê, onde ficam e por quanto tempo; entrevista com os responsáveis; consolidação num inventário único e revisão anual com o encarregado.",
            ),
            (
                "Colaborador pode levar planilha de clientes no pendrive pessoal?",
                "Não pode. Dado de cliente só circula em equipamento e armazenamento da empresa. Se precisar trabalhar fora, use o acesso remoto liberado pela TI.",
            ),
            (
                "Faça um parecer sobre usar a biometria do ponto eletrônico dos colaboradores.",
                "Parecer: biometria é dado sensível e exige finalidade clara, aviso aos colaboradores e segurança reforçada. Para o ponto é aceitável, desde que a imagem da digital não fique guardada, só o código gerado.",
            ),
            (
                "Quanto tempo temos para responder o pedido de exclusão de dados de um cliente?",
                "A política interna dá quinze dias. Antes de apagar, confira se algum dado precisa ficar guardado por obrigação fiscal; esses ficam, e o cliente é informado do motivo.",
            ),
            (
                "Analise se o aviso de privacidade do site cobre os cookies de publicidade.",
                "O aviso de privacidade do site fala de cookies de funcionamento, mas não diz nada dos de publicidade nem de quem recebe os dados. Precisa de um item novo e do banner com opção de recusar.",
            ),
            (
                "O fornecedor de nuvem guarda dados fora do país. Isso é problema?",
                "Não é proibido, mas exige garantia no acordo de que o país e o fornecedor protegem os dados no mesmo nível. Peça ao Jurídico para conferir o termo de transferência do fornecedor.",
            ),
            (
                "Escreva um relatório curto dos pedidos de titulares atendidos no semestre.",
                "Rascunho do relatório: no semestre chegaram pedidos de acesso, correção e exclusão, todos atendidos dentro do prazo de quinze dias, exceto dois de exclusão que esperavam conferência fiscal.",
            ),
        ),
        anexos=(
            (
                "acordo-tratamento-dados-agencia.pdf",
                "Acordo de tratamento de dados com a agência: finalidade de campanhas, sem prazo de exclusão, sem aviso de incidente e com permissão para a agência usar os dados em estudos próprios.",
                "Revise o acordo de dados em anexo com a agência de marketing.",
                "Três problemas: falta prazo para apagar os dados, falta aviso de incidente e a agência não pode usar os dados em estudos próprios. Sem essas correções, o acordo não deve ser assinado.",
            ),
            (
                "registro-incidente-email.pdf",
                "Registro de incidente: planilha com nome e e-mail de 40 clientes enviada por engano a outro cliente; o destinatário confirmou por escrito que apagou o arquivo.",
                "O incidente descrito no registro em anexo precisa ser comunicado?",
                "O vazamento foi de nome e e-mail de 40 clientes e o destinatário confirmou que apagou. O risco é baixo; registre o caso e avise os clientes atingidos, sem comunicação à autoridade.",
            ),
        ),
        fechos=(
            (
                f"Quais dados temos do cliente de CPF {CPF} para responder o pedido de acesso?",
                "Na base constam nome, e-mail, telefone, endereço de entrega e o histórico de compras dos últimos dois anos. Não há dado sensível registrado.",
            ),
            (
                f"O operador de CNPJ {CNPJ} assinou o acordo de tratamento de dados?",
                "Assinou há cinco meses, no modelo da casa, com aviso de incidente em 24 horas. O próximo passo é a revisão anual de segurança dele.",
            ),
        ),
        anexo_cpf=(
            "pedido-exclusao-titular.pdf",
            f"Pedido de exclusão de dados do titular CPF {CPF}, recebido pelo canal de privacidade, com cópia do documento de identidade.",
            "Como tratar o pedido de exclusão em anexo?",
            "O pedido veio pelo canal certo e com identidade, então pode seguir. Apague os dados de marketing e cadastro e mantenha só as notas fiscais, que têm guarda obrigatória.",
        ),
    ),
    Tema(
        nome="Contencioso trabalhista",
        aberturas=(
            (
                "Chegou uma citação de ação trabalhista de um ex-colaborador. Para quem encaminho?",
                "Encaminhe ao Jurídico no mesmo dia, com o envelope e a data de recebimento. O escritório externo é acionado por nós e o prazo para a defesa começa a contar da citação.",
            ),
            (
                "Faça uma análise do risco das ações trabalhistas que temos em aberto hoje.",
                "O maior risco está nas ações sobre horas extras de vendedores externos, onde o controle de jornada era fraco. As de verbas rescisórias têm risco baixo, porque os pagamentos estão documentados.",
            ),
            (
                "Como o RH deve guardar os documentos para uma possível ação trabalhista?",
                "Guarde folha de ponto, holerites, recibos de férias e termo de rescisão por cinco anos depois da saída, digitalizados e com o original no arquivo. É o que sustenta a defesa.",
            ),
        ),
        continuacoes=(
            (
                "Quem da empresa vai à audiência como preposto?",
                "Vai um gestor que conhecia a rotina do ex-colaborador, com carta de preposição assinada pelo diretor. O Jurídico prepara o preposto uma semana antes.",
            ),
            (
                "Faça um parecer sobre fazer acordo na ação de horas extras do vendedor externo.",
                "Parecer: sem controle de jornada confiável, a chance de perder as horas extras é alta. Um acordo perto da metade do pedido costuma sair mais barato que a condenação com juros.",
            ),
            (
                "Que documentos o escritório externo vai pedir para a defesa?",
                "Ficha de registro, folhas de ponto, holerites, termo de rescisão, recibos de férias e e-mails relevantes do período. Separe tudo em pasta digital por tipo de documento.",
            ),
            (
                "Compare o custo de acordo e de seguir até a sentença na ação do ex-supervisor.",
                "O acordo proposto custa cerca de 60% do pedido e encerra o caso agora. Seguir até a sentença pode custar menos se a defesa vencer, mas soma honorários e juros se perder.",
            ),
            (
                "A empresa terceirizada de limpeza foi processada. Podemos ser chamados também?",
                "Podemos, como responsáveis subsidiários pelos empregados dela que trabalharam aqui. Por isso pedimos todo mês a prova de que a terceirizada pagou salários e encargos.",
            ),
            (
                "Escreva a cláusula do contrato com a terceirizada que nos protege de ações trabalhistas.",
                "Sugestão para o contrato: a contratada assume toda responsabilidade trabalhista dos seus empregados, apresentará mensalmente a prova dos pagamentos e reembolsará qualquer valor que a contratante pagar por eles.",
            ),
            (
                "Quanto tempo depois de sair o ex-colaborador pode entrar com ação?",
                "Pela regra que a casa segue, até dois anos depois da saída, cobrando os últimos cinco anos de trabalho. Por isso a guarda de documentos é de pelo menos cinco anos.",
            ),
            (
                "Monte uma estratégia para reduzir as ações de horas extras na equipe de vendas.",
                "Estratégia: ponto eletrônico pelo celular para os externos, regra clara de aprovação de hora extra, banco de horas formalizado e revisão mensal das jornadas pelo gestor.",
            ),
            (
                "Testemunha da empresa precisa ser colaborador atual?",
                "Não precisa, mas costuma ser. O importante é que tenha visto os fatos e não tenha interesse no resultado. O Jurídico conversa com cada testemunha antes da audiência.",
            ),
            (
                "Analise se o termo de rescisão do ex-colaborador tem alguma falha que ajude o pedido dele.",
                "O termo de rescisão está assinado e com as verbas pagas no prazo, mas as férias vencidas foram pagas sem o terço. É uma diferença pequena que vale reconhecer logo para não pesar no resto da defesa.",
            ),
            (
                "Posso falar com o ex-colaborador que processou a empresa?",
                "Melhor não. Qualquer conversa sobre o processo passa pelo Jurídico e pelo escritório externo, para não virar prova contra a empresa ou parecer pressão.",
            ),
            (
                "Escreva um relatório curto das ações trabalhistas por tipo de pedido.",
                "Rascunho do relatório: a maioria das ações pede horas extras, seguidas de diferenças rescisórias e de adicional de insalubridade. Metade está na fase inicial e as demais aguardam sentença.",
            ),
            (
                "O valor do acordo trabalhista sai de qual verba?",
                "Sai da provisão para processos, que o Financeiro mantém com base na estimativa do Jurídico. Acordo acima da provisão precisa de aprovação do diretor financeiro.",
            ),
            (
                "Faça uma análise dos pedidos de insalubridade e diga se a perícia tende a confirmar.",
                "Nos setores com laudo atualizado e entrega de equipamento registrada, a perícia tende a afastar a insalubridade. Onde o registro de entrega está falho, o risco de perder é maior.",
            ),
        ),
        anexos=(
            (
                "peticao-inicial-horas-extras.pdf",
                "Pedido do ex-vendedor: duas horas extras por dia durante três anos, intervalo de almoço reduzido e diferenças de comissão sobre vendas canceladas.",
                "O que o ex-vendedor pede no documento em anexo?",
                "Ele pede duas horas extras por dia por três anos, o intervalo de almoço reduzido e diferenças de comissão sobre vendas canceladas. A comissão é o pedido mais fraco dele.",
            ),
            (
                "laudo-pericial-insalubridade.pdf",
                "Laudo do perito: ambiente do almoxarifado com ruído acima do limite, protetor auricular entregue, mas sem registro de troca nos últimos oito meses.",
                "O laudo em anexo ajuda ou atrapalha a defesa?",
                "Atrapalha em parte. O protetor foi entregue, mas a falta de registro de troca por oito meses deixa o perito concluir que a proteção não era eficaz nesse período.",
            ),
        ),
        fechos=(
            (
                f"Há ação trabalhista em nome do CPF {CPF}?",
                "Há uma ação ativa, de horas extras, na fase de instrução, com audiência marcada para o mês que vem. O preposto ainda não foi definido.",
            ),
            (
                f"A terceirizada de CNPJ {CNPJ} entregou a prova de pagamento dos empregados deste mês?",
                "Ainda não entregou a deste mês. O prazo é o dia 10 e a última entrega veio sem o comprovante do fundo de garantia de dois empregados.",
            ),
        ),
        anexo_cpf=(
            "ficha-registro-ex-colaborador.pdf",
            f"Ficha de registro do ex-colaborador, CPF {CPF}, admitido como vendedor externo, sem controle de jornada anotado.",
            "A ficha de registro em anexo ajuda na defesa das horas extras?",
            "Pouco. A ficha confirma o cargo de vendedor externo, mas não traz controle de jornada anotado, que é o que sustentaria a falta de horas extras.",
        ),
    ),
    Tema(
        nome="Propriedade intelectual e marca própria",
        aberturas=(
            (
                "Vamos lançar uma linha de produtos com nome novo. Precisamos registrar a marca?",
                "Precisamos, antes do lançamento. O Jurídico faz a busca de anterioridade e pede o registro nas classes dos produtos; enquanto o pedido corre, o uso já fica protegido como prioridade.",
            ),
            (
                "Faça uma análise de risco de usar o nome sugerido pelo Marketing para a marca nova.",
                "A busca mostrou um nome parecido registrado na mesma classe por outra empresa. O risco de oposição é alto; a sugestão é testar duas variações antes de fechar a embalagem.",
            ),
            (
                "De quem é o software que um freelancer desenvolveu para a gente?",
                "Depende do que foi assinado. Sem termo de cessão de direitos, o código pode continuar sendo do freelancer. Por isso todo serviço de desenvolvimento leva cessão total na contratação.",
            ),
        ),
        continuacoes=(
            (
                "Quanto tempo leva para o registro de marca sair?",
                "Na experiência da casa, de um a dois anos, se não houver oposição. Com oposição de terceiro, pode passar de três anos. O pedido já garante prioridade desde a data do depósito.",
            ),
            (
                "Escreva a cláusula de cessão de direitos autorais para o contrato com o freelancer de design.",
                "Sugestão para o contrato: o contratado cede à contratante, de forma total e definitiva, todos os direitos patrimoniais sobre as peças criadas, para qualquer uso e meio, sem pagamento além do preço ajustado.",
            ),
            (
                "Podemos usar uma foto achada na internet no catálogo?",
                "Não sem licença. Use banco de imagens contratado pela empresa ou fotos próprias. Foto da internet sem autorização gera cobrança do autor e retirada do catálogo.",
            ),
            (
                "Compare registrar a marca só no Brasil ou também nos países para onde exportamos.",
                "Registrar só aqui é mais barato, mas deixa a marca livre nos países de exportação, onde outro pode registrar antes. Para os dois maiores mercados, vale registrar já; os demais podem esperar.",
            ),
            (
                "Um concorrente está usando um nome parecido com a nossa marca. O que fazer?",
                "Junte prova do uso, como fotos, links e datas, e mande ao Jurídico. Se a nossa marca estiver registrada, o primeiro passo é uma notificação pedindo que o concorrente pare.",
            ),
            (
                "Monte um parecer sobre o uso do logotipo antigo pelos revendedores depois da troca de identidade.",
                "Parecer: os revendedores só podem usar o logotipo nos termos da licença, que prevê troca em noventa dias após aviso. Passado esse prazo, o uso do antigo pode ser cobrado como descumprimento.",
            ),
            (
                "Precisamos renovar o registro da marca principal quando?",
                "O registro vale por dez anos e a renovação é pedida no último ano. A marca principal vence daqui a catorze meses, então o pedido entra no ano que vem.",
            ),
            (
                "Analise o risco de o funcionário que criou o processo novo reivindicar a invenção.",
                "Como ele foi contratado para pesquisa e usou recursos da empresa, a invenção é da empresa. O risco é baixo, mas vale reforçar no termo de admissão e pagar o prêmio interno previsto.",
            ),
            (
                "Quem decide se uma invenção interna vira pedido de patente?",
                "Um comitê com Engenharia, Jurídico e a diretoria da área avalia novidade, custo e uso comercial. O pedido só sai depois de a ideia ficar em sigilo até o depósito.",
            ),
            (
                "Escreva uma estratégia de proteção para a fórmula nova: patente ou segredo industrial?",
                "Estratégia: segredo industrial se a fórmula não puder ser descoberta analisando o produto; patente se puder. Como a fórmula é fácil de copiar pela análise do produto, a patente protege melhor.",
            ),
            (
                "Podemos usar a música de fundo no vídeo institucional?",
                "Só com licença do titular ou se a música vier de biblioteca licenciada. Vídeo com música sem licença pode ser derrubado das redes e gerar cobrança.",
            ),
            (
                "Faça um relatório das marcas da empresa com status e vencimento.",
                "Rascunho do relatório: a marca principal está registrada e vence em catorze meses; duas marcas de linha estão em exame, uma com oposição; e um pedido antigo foi arquivado por falta de uso.",
            ),
            (
                "O revendedor pode criar um perfil em rede social com o nome da nossa marca?",
                "Não pode sem autorização por escrito. A licença dos revendedores permite usar a marca nos pontos de venda, mas não criar perfil próprio com o nome dela.",
            ),
            (
                "Qual cláusula de licença de marca usar para o contrato com o revendedor exclusivo?",
                "No contrato com o revendedor exclusivo, a cláusula de licença deve ser não exclusiva de uso da marca, limitada ao território e ao prazo, com manual de uso obrigatório e fim automático quando o contrato acabar.",
            ),
        ),
        anexos=(
            (
                "busca-anterioridade-marca.pdf",
                "Resultado da busca: um nome idêntico registrado em outra classe, de cosméticos, e um nome semelhante pedido na mesma classe, ainda em exame.",
                "O resultado da busca em anexo impede o pedido da marca nova?",
                "Não impede, mas preocupa. O nome idêntico está em classe diferente, o que é aceitável; o semelhante na mesma classe pode gerar oposição. Vale ajustar o nome antes de depositar.",
            ),
            (
                "termo-cessao-freelancer.pdf",
                "Termo de cessão: o desenvolvedor autoriza o uso do software pela empresa por cinco anos, mantendo a titularidade do código e o direito de revendê-lo a terceiros.",
                "O termo de cessão do freelancer em anexo protege a empresa?",
                "Não protege. É só uma licença de cinco anos e o freelancer fica dono do código, podendo revender a terceiros. Precisa virar cessão total e definitiva, sem direito de revenda.",
            ),
        ),
        fechos=(
            (
                f"O designer de CPF {CPF} assinou cessão de direitos das peças da campanha?",
                "Assinou cessão total no início do projeto, cobrindo as peças da campanha e as adaptações. As peças podem ser usadas sem nova autorização.",
            ),
            (
                f"A empresa de CNPJ {CNPJ} tem licença para usar a nossa marca?",
                "Tem licença de uso como revendedora, limitada à região sul e válida até o fim do ano. Para uso em embalagem própria, a licença não cobre.",
            ),
        ),
        anexo_cpf=(
            "declaracao-autoria-desenhista.pdf",
            f"Declaração do desenhista, CPF {CPF}, afirmando ser o autor das ilustrações da embalagem e autorizando o uso por dois anos.",
            "A declaração do desenhista em anexo é suficiente para usar as ilustrações?",
            "Por dois anos, sim. Como a embalagem deve durar mais, peça ao desenhista a cessão total dos direitos patrimoniais antes da impressão do lote grande.",
        ),
    ),
)
