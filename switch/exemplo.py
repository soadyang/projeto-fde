"""O banco de exemplo (portas 2 a 4 do plano `versao-banca-r3b`, AD-069).

Gera, de semente fixa, 40 pessoas fictícias em 5 setores e 24 meses de uso até o dia da geração,
com as situações da resposta 13 do autor. Nada daqui toca o banco medido: o gerador só escreve num
arquivo ausente ou vazio, e a subida para antes de abrir um banco que não é do modo em que roda.
"""

import os
import random
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

from switch.conversa import history
from switch.pricing import cost_usd
from switch.router import decide
from switch.store import Store

SEMENTE = 2026
MARCA = "dados de exemplo"
NAO_E_EXEMPLO = "Este banco não é de exemplo."
E_EXEMPLO = "Este banco é de exemplo."
SO_LEITURA = "Dados de exemplo: só leitura."
NOTA_MEDICAO = "O que foi medido está no produto da demonstração."
CPF_FICTICIO = "000.000.000-00"
DOMINIO = "empresa.ficticia"

SETORES = (
    ("financeiro", "Financeiro"),
    ("juridico", "Jurídico"),
    ("rh", "RH"),
    ("comercial", "Comercial"),
    ("operacoes", "Operações"),
)
SETOR_SEM_USO = "rh"

# Nomes inventados. Nenhum repete nome nem sobrenome do elenco medido (`switch/store.py`, USERS).
ADMIN = ("Renata Campos", "renata.campos")
GESTORES = {
    "financeiro": ("Otávio Reis", "otavio.reis"),
    "juridico": ("Marta Siqueira", "marta.siqueira"),
    "rh": ("Paulo Teixeira", "paulo.teixeira"),
    "comercial": ("Silvia Moura", "silvia.moura"),
    "operacoes": ("Rafael Antunes", "rafael.antunes"),
}
COLABORADORES = {
    "financeiro": ["Beatriz Rocha", "Caio Fontes", "Denise Albuquerque", "Eduardo Prates", "Fernanda Lobo", "Gustavo Brandão", "Heloísa Vieira", "Joaquim Pires", "Larissa Duarte"],
    "juridico": ["Marcelo Viana", "Natália Coelho", "Orlando Sampaio", "Patrícia Leal", "Quênia Barros", "Rodrigo Farias", "Sabrina Matos", "Tiago Novaes"],
    "rh": ["Úrsula Pacheco", "Valter Guedes", "Wagner Torres", "Yara Peixoto", "Zélia Cardoso"],
    "comercial": ["André Godoy", "Bianca Esteves", "Cristiano Melo", "Daniela Arruda", "Elias Bragança", "Flávia Correia", "Gilberto Moraes"],
    "operacoes": ["Hugo Freitas", "Isabela Cunha", "Júlio Bezerra", "Karina Lopes", "Leonardo Assis"],
}

# Quem carrega cada situação do mês corrente (critério 16), pelo e-mail.
BLOQUEADA = "beatriz.rocha"
ACIMA_80 = "marcelo.viana"
SEM_LIMITE = "andre.godoy"
DESATIVADA = "caio.fontes"
PENDENTE = "leonardo.assis"
MUDOU_DE_SETOR = "hugo.freitas"  # estava no Comercial, agora em Operações
SETOR_ANTERIOR = "comercial"
BONUS_PESSOA = "bianca.esteves"
BONUS_SETOR = "comercial"
ANEXO_RECUSADO = "natalia.coelho"
ENTRADA_RECUSADA = "isabela.cunha"

# O que as pessoas perguntam, por setor (critérios 18 a 21 do plano `revisao-3-8-10`). Cada pergunta
# tem a sua resposta, sempre a mesma e só dela. A rota e o motivo saem de `decide`, como no chat: as
# "simples" são curtas e sem palavra de análise, as "fortes" pedem análise ou são longas, as de
# "numero" trazem o CPF ou o CNPJ fictício. Os anexos são PDFs inventados; o de CPF vai para a máquina.
CNPJ_FICTICIO = "00.000.000/0000-00"

CONTEUDO = {
    "financeiro": {
        "simples": (
            ("Qual o prazo para lançar uma nota fiscal de fornecedor no mês?", "As notas de fornecedor entram até o terceiro dia útil do mês seguinte. Depois disso o lançamento vai para a competência do mês em que chegou."),
            ("Como peço o reembolso de um táxi de visita a cliente?", "Abra o pedido no portal de despesas, anexe o recibo e marque o centro de custo da visita. O gestor aprova e o valor cai na folha seguinte."),
            ("Qual a data de corte da folha deste mês?", "O corte da folha é no dia 20. O que chegar depois disso entra na folha do mês seguinte, com a diferença paga em folha complementar se for urgente."),
            ("Quem aprova pagamento acima de dez mil reais?", "Pagamento acima de dez mil reais precisa da aprovação do gestor do Financeiro e de mais um diretor, nessa ordem."),
            ("Como se escreve o histórico de um lançamento de adiantamento?", "Use \"Adiantamento a fornecedor\", o número do pedido e o mês de competência, nessa ordem, sem abreviar o nome do fornecedor."),
            ("Em que conta entra a assinatura anual de software?", "A assinatura anual entra como despesa antecipada e é apropriada mês a mês, um doze avos por competência."),
        ),
        "forte": (
            ("Faça uma análise da variação das despesas de viagem entre o primeiro e o segundo semestre e diga o que explica a alta.", "A alta vem de três frentes: mais visitas a cliente no segundo semestre, passagens compradas com menos antecedência e diárias de hotel mais caras nas capitais. Comprar com 15 dias de antecedência e usar a lista de hotéis conveniados reduziria a despesa em cerca de um quinto."),
            ("Compare pagar o fornecedor à vista com 3% de desconto ou em 60 dias sem desconto, com o caixa que temos hoje.", "Com o caixa folgado, o desconto de 3% à vista rende mais do que a aplicação no período de 60 dias. Se o caixa do mês estiver abaixo da reserva mínima, vale pagar em 60 dias e preservar o caixa."),
            ("Monte um relatório curto do fechamento do mês para a diretoria, com receita, despesa, resultado e os três desvios mais relevantes.", "Rascunho do relatório: receita dentro do orçado, despesa 4% acima por conta de viagens e consultoria, resultado positivo, menor que o previsto. Desvios: viagens, consultoria jurídica e manutenção da frota. Proposta: rever as viagens do próximo trimestre."),
            ("Proponha uma estratégia para reduzir o prazo médio de recebimento sem perder clientes grandes.", "Três frentes: desconto pequeno para pagamento antecipado, cobrança automática dois dias antes do vencimento e negociação caso a caso com os cinco maiores clientes. A meta razoável é encurtar o prazo em uma semana em dois trimestres."),
            ("Analise se vale trocar a conciliação bancária manual por importação automática do extrato, considerando o tempo da equipe.", "A importação automática elimina a digitação e deixa para a equipe só as exceções. Pelo volume de lançamentos de hoje, o ganho é de cerca de dois dias de trabalho por mês, e o custo de implantação se paga no primeiro trimestre."),
            ("Revise o plano detalhado de fechamento contábil e aponte as etapas que podem correr em paralelo para ganhar um dia.", "A conciliação de fornecedores e a apuração de impostos podem correr juntas, e a provisão de férias pode começar antes do corte da folha. Com isso o fechamento ganha um dia sem mudar o responsável de nenhuma etapa."),
        ),
        "numero": (
            (f"Confira se o CPF {CPF_FICTICIO} tem reembolso pendente.", "Há um reembolso pendente de aprovação para esse cadastro, lançado no mês passado e ainda sem o recibo anexado."),
            (f"Qual o saldo em aberto do fornecedor de CNPJ {CNPJ_FICTICIO}?", "O fornecedor tem duas notas em aberto, uma vencendo nesta semana e outra no fim do mês, sem nenhuma em atraso."),
        ),
        "anexos": (
            ("demonstrativo-trimestral.pdf", "Demonstrativo do trimestre. Receita 1.250 mil. Despesa operacional 980 mil. Viagens 85 mil. Consultoria 60 mil. Resultado 270 mil.", "Resuma o demonstrativo em anexo e diga qual linha mais pesou no resultado.", "O resultado do trimestre foi positivo, e a despesa operacional foi a linha que mais pesou. Dentro dela, viagens e consultoria somam a maior parte do que passou do orçado."),
            ("orcamento-viagens.pdf", "Orçamento de viagens. Previsto 70 mil por trimestre. Realizado 85 mil. Passagens 52 mil. Hospedagem 25 mil. Diárias 8 mil.", "O orçamento de viagens em anexo estourou? Explique onde.", "Estourou em cerca de 21%. Passagens respondem pela maior parte do excesso, compradas em cima da hora; a hospedagem ficou perto do previsto."),
            ("politica-reembolso.pdf", "Política de reembolso. Recibo obrigatório. Prazo de envio de 30 dias. Teto de refeição por dia. Quilometragem paga pela tabela interna.", "Pela política em anexo, um recibo enviado depois de 40 dias é pago?", "Pela política, não: o prazo de envio é de 30 dias. O caminho é pedir exceção ao gestor, que pode aprovar com justificativa."),
        ),
        "anexo_cpf": ("cadastro-reembolso.pdf", f"Ficha de reembolso. Titular com CPF {CPF_FICTICIO}. Valor de 320 reais. Motivo: visita a cliente.", "Confira a ficha de reembolso em anexo e diga se falta algo.", "A ficha está completa: tem o titular, o valor e o motivo. Falta só o recibo digitalizado para seguir para aprovação."),
    },
    "juridico": {
        "simples": (
            ("Qual o prazo para responder uma notificação extrajudicial?", "O prazo é o que a própria notificação fixa; quando ela não fixa, a prática da casa é responder em até dez dias corridos."),
            ("Onde fica o modelo de procuração para representação em cartório?", "O modelo está na pasta de modelos do setor, na subpasta de procurações, na versão revisada deste ano."),
            ("Quem assina o termo de confidencialidade com fornecedor?", "Assina o diretor da área que contrata o fornecedor, com o visto do Jurídico na última página."),
            ("Como peço a revisão de um aditivo com urgência?", "Abra o chamado no portal do Jurídico com a marca de urgência e diga a data limite; o prazo padrão cai de cinco para dois dias úteis."),
            ("Qual a diferença entre prazo de vigência e prazo de execução?", "Vigência é o período em que o acordo vale; execução é o tempo para entregar o que foi combinado, que costuma ser menor."),
            ("Um e-mail serve como aceite formal de proposta?", "Serve quando a proposta prevê aceite por escrito e o e-mail vem de quem tem poder para aceitar; guarde a mensagem com a proposta."),
        ),
        "forte": (
            ("Revise a cláusula de multa do contrato de prestação de serviços e diga se o valor é proporcional ao atraso.", "A multa do contrato é fixa e não acompanha o tempo de atraso, o que a torna desproporcional nos atrasos curtos. A sugestão é trocar por multa diária com teto, mantendo a rescisão para atraso longo."),
            ("Compare o contrato de locação atual com a proposta de renovação e aponte o que piorou para a empresa.", "Na renovação do contrato pioraram dois pontos: o reajuste passou a ser anual por um índice mais alto e a multa de saída antecipada dobrou. O prazo e a garantia ficaram iguais."),
            ("Escreva um parecer curto sobre a possibilidade de rescindir o contrato com o fornecedor de limpeza por baixa qualidade.", "Parecer: o contrato permite rescisão por descumprimento depois de notificação com prazo para corrigir. Sem os registros das falhas, a rescisão fica frágil; o caminho é notificar, documentar por 30 dias e então rescindir."),
            ("Faça uma análise dos riscos de assinar o contrato de software sem a cláusula de proteção de dados.", "Sem a cláusula, o contrato não diz quem responde por um vazamento nem como os dados voltam no fim da relação. O risco é alto; a recomendação é não assinar sem a cláusula de tratamento e devolução de dados."),
            ("Reescreva o documento de política de assinaturas para deixar claro quem pode assinar o quê e até que valor.", "Proposta de texto: diretores assinam acordos até o valor da sua alçada; acima dela, assinam dois diretores; procuradores assinam só o que a procuração descreve; o Jurídico vista tudo que tem multa ou exclusividade."),
            ("Monte uma estratégia para renegociar os contratos de manutenção que vencem no próximo semestre.", "Agrupar os contratos por fornecedor, pedir proposta de pacote com prazo maior e trocar reajuste anual por índice com teto. Começar pelos três maiores, que concentram a maior parte do gasto."),
        ),
        "numero": (
            (f"Verifique se há processo em nome do CPF {CPF_FICTICIO}.", "Não há processo ativo para esse cadastro na base do setor; há um registro antigo, já arquivado."),
            (f"O fornecedor de CNPJ {CNPJ_FICTICIO} tem certidões em dia?", "As certidões do fornecedor estão em dia; a trabalhista vence no mês que vem e precisa ser pedida de novo."),
        ),
        "anexos": (
            ("minuta-prestacao-servicos.pdf", "Minuta de contrato de prestação de serviços. Objeto: suporte técnico. Prazo de 12 meses. Multa de 20% por rescisão. Foro da capital.", "Leia a minuta de contrato em anexo e aponte as cláusulas que pedem negociação.", "Na minuta de contrato, pedem negociação a multa de 20% por rescisão, que é alta para um contrato de 12 meses, e a falta de nível de serviço para o suporte. O foro está adequado."),
            ("aditivo-locacao.pdf", "Aditivo ao contrato de locação. Novo valor mensal. Reajuste anual. Prazo prorrogado por 24 meses. Multa de saída de três aluguéis.", "O aditivo em anexo muda o que no contrato de locação?", "O aditivo prorroga o contrato de locação por 24 meses, atualiza o aluguel e fixa a multa de saída em três aluguéis. O resto do contrato original continua valendo."),
            ("termo-confidencialidade.pdf", "Termo de confidencialidade. Vigência de cinco anos. Informação confidencial definida de forma ampla. Sem exceção para informação pública.", "O termo de confidencialidade em anexo está equilibrado?", "Está amplo demais: não exclui a informação que já é pública nem a que a outra parte já tinha. Vale incluir essas duas exceções antes de assinar."),
        ),
        "anexo_cpf": ("procuracao-representante.pdf", f"Procuração. Outorgado com CPF {CPF_FICTICIO}. Poderes para representar a empresa em cartório. Validade de um ano.", "A procuração em anexo dá poderes suficientes para registrar o aditivo?", "Dá: a procuração cobre representação em cartório e está dentro da validade de um ano. O registro do aditivo pode seguir."),
    },
    "comercial": {
        "simples": (
            ("Qual o desconto máximo que posso dar sem aprovação?", "Sem aprovação, o desconto máximo é de 8% sobre a tabela; acima disso, o gestor do Comercial aprova."),
            ("Como cadastro um cliente novo no sistema de vendas?", "Use o formulário de cliente novo, preencha os dados de faturamento e anexe o comprovante de endereço; o cadastro é validado em um dia útil."),
            ("Até quando vale a tabela de preços deste trimestre?", "A tabela vale até o último dia do trimestre; a nova é publicada na última semana e passa a valer no primeiro dia útil seguinte."),
            ("Escreva uma saudação curta para abrir um e-mail a um cliente novo.", "Bom dia! É um prazer começar a trabalhar com vocês. Sou do time comercial e fico à disposição para o que precisarem."),
            ("Qual o prazo de entrega padrão para pedidos da capital?", "Para a capital, o prazo padrão é de três dias úteis depois da confirmação do pagamento."),
            ("Como registro uma visita no funil de vendas?", "Abra a oportunidade, registre a visita com data e resumo e mova a etapa se o cliente pediu proposta."),
        ),
        "forte": (
            ("Analise a queda de vendas da região sul no último trimestre e proponha três ações para recuperar.", "A queda vem de dois clientes grandes que reduziram pedidos e de um concorrente com preço menor. Ações: visita da gerência aos dois clientes, pacote com frete incluso e campanha para clientes inativos da região."),
            ("Compare vender por representante ou por equipe própria no interior, com custo e alcance.", "O representante custa menos no começo e já conhece a região, mas o time próprio dá mais controle do preço e do relacionamento. Para o volume de hoje, representante no interior e equipe própria nas capitais."),
            ("Monte uma proposta comercial para um cliente que pede 15% de desconto em troca de contrato de dois anos.", "Proposta: 10% de desconto no primeiro ano e 15% no segundo, com volume mínimo mensal e reajuste anual pela tabela. Isso protege a margem do início e premia a fidelidade."),
            ("Faça uma estratégia de campanha para o fim do ano focada em clientes que não compram há seis meses.", "Segmentar os inativos por ticket, oferecer condição especial com validade curta e ligar para os vinte maiores antes do e-mail. A meta é reativar um em cada cinco."),
            ("Escreva um relatório curto do funil deste mês, com oportunidades abertas, ganhas, perdidas e o motivo principal das perdas.", "Relatório do funil: mais oportunidades abertas que no mês anterior, taxa de ganho estável e perdas concentradas em preço. Sugestão: revisar a política de desconto para pedidos grandes."),
            ("Faça uma análise do roteiro de apresentação do produto para clientes do varejo e diga o que cortar para caber em dez minutos.", "Corte a história da empresa e a parte técnica detalhada; mantenha o problema do cliente, a demonstração e o preço. Termine com a próxima etapa combinada."),
        ),
        "numero": (
            (f"Atualize o contato do cliente de CPF {CPF_FICTICIO}.", "O contato foi conferido no cadastro: telefone e e-mail estão atualizados desde a última compra."),
            (f"Qual o limite de crédito do cliente de CNPJ {CNPJ_FICTICIO}?", "O cliente tem limite aprovado para pedidos mensais e nenhum título vencido; o próximo pedido pode seguir sem análise extra."),
        ),
        "anexos": (
            ("pedido-cliente-varejo.pdf", "Pedido de compra. Cliente do varejo. 40 unidades do produto A. Entrega em 15 dias. Pagamento em 30 dias.", "Confira o pedido em anexo e diga se dá para atender no prazo.", "Dá para atender: as 40 unidades estão em estoque e a entrega em 15 dias está dentro do prazo padrão. O pagamento em 30 dias segue a condição do cliente."),
            ("proposta-concorrente.pdf", "Proposta de concorrente. Preço 12% menor. Frete por conta do cliente. Prazo de entrega de 20 dias. Sem suporte local.", "Esta proposta do concorrente em anexo é melhor que a nossa?", "No preço sim, mas o frete por conta do cliente e o prazo de 20 dias comem boa parte da diferença. O suporte local é o argumento mais forte para manter o cliente."),
            ("metas-trimestre.pdf", "Metas do trimestre. Capital: 1.200 mil. Interior: 600 mil. Novos clientes: 25. Ticket médio: 8 mil.", "Resuma as metas em anexo e diga qual é a mais difícil.", "As metas somam 1.800 mil em vendas, 25 clientes novos e ticket médio de 8 mil. A de clientes novos é a mais difícil, porque o funil de hoje tem menos oportunidades novas do que isso pede."),
        ),
        "anexo_cpf": ("ficha-cliente.pdf", f"Ficha de cliente pessoa física. CPF {CPF_FICTICIO}. Compras nos últimos 12 meses: 6. Ticket médio de 1.500 reais.", "A ficha de cliente em anexo justifica um desconto de fidelidade?", "Justifica: seis compras em um ano com ticket estável. Um desconto de fidelidade pequeno no próximo pedido é razoável."),
    },
    "operacoes": {
        "simples": (
            ("Qual o horário de recebimento de mercadoria no depósito?", "O depósito recebe de segunda a sexta, das 7h às 16h; fora disso, só com agendamento."),
            ("Como agendo a manutenção preventiva de um veículo da frota?", "Abra o pedido de manutenção com a placa e a quilometragem; a oficina conveniada confirma a data em até dois dias."),
            ("Quem libera a saída de material do estoque?", "A saída é liberada pelo líder do estoque, com a requisição assinada pelo gestor da área que pediu."),
            ("Qual o estoque mínimo de caixas de papelão?", "O mínimo é de 500 caixas; abaixo disso o pedido de reposição sai automático para o fornecedor."),
            ("Como registro uma avaria na entrega?", "Registre na nota de entrega, tire foto da avaria e abra a ocorrência no sistema no mesmo dia."),
            ("Qual a escala de plantão do fim de semana?", "O plantão do fim de semana é de um líder e dois operadores, em rodízio mensal publicado no mural."),
        ),
        "forte": (
            ("Analise os atrasos de entrega do mês e diga quais rotas concentram o problema e por quê.", "Os atrasos se concentram em duas rotas do interior, onde a janela de entrega do cliente é curta e a saída do depósito atrasa. Antecipar a saída em uma hora resolveria a maior parte."),
            ("Compare manter a frota própria ou terceirizar as entregas da capital, com custo e controle.", "A frota própria dá controle do horário e da qualidade, mas custa mais com manutenção e motoristas parados. Terceirizar a capital reduz o custo fixo; o risco é a pontualidade, que pede contrato com multa por atraso."),
            ("Monte um plano detalhado de inventário anual que não pare o depósito por mais de um dia.", "Contar por setores ao longo de duas semanas, deixando para o dia de parada só os itens de maior giro. Usar coletor de código de barras e dupla contagem nos itens de valor alto."),
            ("Proponha uma estratégia para reduzir o tempo de separação de pedidos no depósito.", "Reorganizar o depósito pela curva de giro, separar por onda em vez de pedido a pedido e medir o tempo por separador. A meta realista é reduzir um quarto do tempo em dois meses."),
            ("Faça um relatório curto das ocorrências de segurança do trimestre e das medidas tomadas.", "Relatório: poucas ocorrências, todas leves, concentradas na doca de carga. Medidas: faixa de pedestres na doca, treinamento de empilhadeira e checagem diária dos equipamentos."),
            ("Faça uma análise do procedimento de devolução de mercadoria e aponte onde ele demora mais do que deveria.", "A demora está na conferência, que espera o retorno do vendedor para liberar. Dar ao estoque autonomia para conferir e devolver até um valor reduz o prazo pela metade."),
        ),
        "numero": (
            (f"Confira o cadastro do motorista de CPF {CPF_FICTICIO}.", "O cadastro do motorista está ativo, com habilitação válida e o último exame em dia."),
            (f"A transportadora de CNPJ {CNPJ_FICTICIO} está homologada?", "A transportadora está homologada, com seguro de carga em dia e avaliação satisfatória no último semestre."),
        ),
        "anexos": (
            ("relatorio-entregas.pdf", "Relatório de entregas do mês. Entregas no prazo: 92%. Atrasos em duas rotas do interior. Avarias: 0,8%.", "Leia o relatório de entregas em anexo e diga se a meta foi cumprida.", "A meta de entregas no prazo é de 95%, então ficou abaixo, com 92%. Os atrasos estão em duas rotas do interior; as avarias ficaram dentro do limite."),
            ("checklist-veiculo.pdf", "Checklist de veículo. Pneus ok. Freios com desgaste. Luzes ok. Documentação em dia. Próxima revisão em 2 mil quilômetros.", "O checklist do veículo em anexo libera a viagem?", "Libera com ressalva: os freios têm desgaste e a revisão está próxima. Vale antecipar a troca das pastilhas antes de uma viagem longa."),
            ("inventario-parcial.pdf", "Inventário parcial. Itens contados: 1.200. Divergências: 18. Maior divergência em fita adesiva e etiquetas.", "Resuma o inventário parcial em anexo e diga o que investigar.", "Foram contados 1.200 itens com 18 divergências, a maior em fita adesiva e etiquetas. Vale investigar a saída desses dois itens, que costuma ser feita sem requisição."),
        ),
        "anexo_cpf": ("ficha-motorista.pdf", f"Ficha de motorista terceirizado. CPF {CPF_FICTICIO}. Habilitação categoria D. Curso de direção defensiva concluído.", "O motorista da ficha em anexo pode dirigir o caminhão da rota do interior?", "Pode: a habilitação categoria D cobre o caminhão e o curso de direção defensiva está concluído."),
    },
}


def exemplo_on() -> bool:
    return os.environ.get("SWITCH_EXEMPLO", "").strip() == "1"


class BancoErrado(RuntimeError):
    pass


def _email(local: str) -> str:
    return f"{local}@{DOMINIO}"


def _local(nome: str) -> str:
    trocas = str.maketrans("áàâãéêíóôõúüçÁÉÍÓÚÂÊÔÃÕÇ", "aaaaeeiooouucAEIOUAEOAOC")
    return ".".join(nome.translate(trocas).lower().split())


def _estado(path: Path) -> str:
    """"ausente", "vazio", "exemplo" ou "medido", lido sem gravar nada no arquivo."""
    if not path.exists() or path.stat().st_size == 0:
        return "ausente"
    con = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
    try:
        tabelas = {row[0] for row in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        if "example_marker" in tabelas:
            return "exemplo"
        if "users" in tabelas and con.execute("SELECT COUNT(*) FROM users").fetchone()[0] > 0:
            return "medido"
        return "vazio"
    finally:
        con.close()


def preparar(db_path: str | Path, exemplo: bool, hoje: date | None = None) -> None:
    """A conferência da subida (porta 3). Para antes de qualquer escrita quando o banco não é do modo.

    Com `exemplo`, gera o banco num arquivo ausente ou vazio e não toca num banco de exemplo que já existe.
    """
    path = Path(db_path)
    estado = _estado(path)
    if exemplo:
        if estado == "medido":
            raise BancoErrado(NAO_E_EXEMPLO)
        if estado in ("ausente", "vazio"):
            gerar(path, hoje or _hoje())
        return
    if estado == "exemplo":
        raise BancoErrado(E_EXEMPLO)


# ---------------------------------------------------------------- o gerador


def _hoje() -> date:
    """O dia da geração, no relógio que grava `created_at`."""
    return datetime.now().astimezone().date()


# O volume de uma empresa média (critérios 1 a 6 do plano `revisao-3-8-10`): a chance de uma pessoa
# usar o chat num dia útil cresce de ADOCAO_INICIAL, no primeiro mês com uso, a ADOCAO_FINAL, no
# corrente, numa curva que acelera (CURVA); quem usa abre uma conversa de 5 a 15 turnos, às vezes duas
# (DUAS_CONVERSAS). O volume é o menor que fica nas faixas do plano: a tela tem de abrir em até 2 s. No fim de semana quase ninguém
# usa. Nos últimos dias úteis do mês o Financeiro fecha o mês e todo mundo dele usa, mais vezes.
MESES = 24
ADOCAO_INICIAL = 0.13
ADOCAO_FINAL = 0.66
CURVA = 1.5
FIM_DE_SEMANA = 0.02
SETOR_FECHAMENTO = "financeiro"
DIAS_FECHAMENTO = 5
TURNOS_POR_CONVERSA = (5, 15)
FORTE_PESO = 0.53
ANEXO = 0.07
NUMERO_NO_FIM = 0.3
NUMERO_NO_ANEXO = 1 / 3
DUAS_CONVERSAS = 0.2


def _meses(hoje: date) -> list[tuple[int, int]]:
    ano, mes = hoje.year, hoje.month
    saida = []
    for _ in range(MESES):
        saida.append((ano, mes))
        mes -= 1
        if mes == 0:
            ano, mes = ano - 1, 12
    return list(reversed(saida))


def _dias(ano: int, mes: int, hoje: date) -> list[date]:
    d = date(ano, mes, 1)
    dias = []
    while d.month == mes and d <= hoje:
        dias.append(d)
        d += timedelta(days=1)
    return dias


def _uteis_do_mes(ano: int, mes: int) -> list[date]:
    """Os dias úteis do mês inteiro, também os que ainda não chegaram: o fechamento é o fim do mês."""
    d = date(ano, mes, 1)
    dias = []
    while d.month == mes:
        if d.weekday() < 5:
            dias.append(d)
        d += timedelta(days=1)
    return dias


def _momento(dia: date, rnd: random.Random) -> datetime:
    return datetime(dia.year, dia.month, dia.day, rnd.randint(8, 18), rnd.randint(0, 59), rnd.randint(0, 59)).astimezone()


def _momentos(dia: date, n: int, rnd: random.Random) -> list[datetime]:
    """Os turnos de uma conversa, no mesmo dia, de um a seis minutos um do outro."""
    atual = datetime(dia.year, dia.month, dia.day, rnd.randint(8, 16), rnd.randint(0, 59), rnd.randint(0, 59))
    saida = []
    for _ in range(n):
        saida.append(atual.astimezone())
        atual += timedelta(minutes=rnd.randint(1, 6), seconds=rnd.randint(0, 59))
    return saida


def _tokens(rota: str, rnd: random.Random) -> tuple[int, int]:
    if rota == "forte":
        return rnd.randint(3400, 3990), rnd.randint(1000, 1190)
    if rota == "simples":
        return rnd.randint(150, 900), rnd.randint(80, 400)
    return rnd.randint(300, 1500), rnd.randint(100, 500)


def _perguntas(rnd: random.Random, slug: str) -> list[tuple[str, tuple[str, str] | None, str]]:
    """Os turnos de uma conversa do setor: pergunta, anexo (nome e texto) ou nada, e a resposta da pergunta.

    O CPF ou o CNPJ só no último turno: depois dele a conversa toda iria para a máquina.
    """
    banco = CONTEUDO[slug]
    saida = []
    for _ in range(rnd.randint(*TURNOS_POR_CONVERSA)):
        sorteio = rnd.random()
        if sorteio < ANEXO:
            nome, texto, pergunta, resposta = rnd.choice(banco["anexos"])
            saida.append((pergunta, (nome, texto), resposta))
        else:
            pergunta, resposta = rnd.choice(banco["forte"] if sorteio < ANEXO + FORTE_PESO else banco["simples"])
            saida.append((pergunta, None, resposta))
    if rnd.random() < NUMERO_NO_FIM:
        if rnd.random() < NUMERO_NO_ANEXO:
            nome, texto, pergunta, resposta = banco["anexo_cpf"]
            saida[-1] = (pergunta, (nome, texto), resposta)
        else:
            pergunta, resposta = rnd.choice(banco["numero"])
            saida[-1] = (pergunta, None, resposta)
    return saida


class _Gerador:
    """Junta as linhas em memória, com os ids já dados, e grava tudo de uma vez no fim."""

    def __init__(self, con: sqlite3.Connection, rnd: random.Random):
        self.con = con
        self.rnd = rnd
        self.eventos: list[tuple] = []
        self.turnos: list[tuple] = []
        self.conversas: list[tuple] = []
        self.anexos: list[tuple] = []

    def evento(self, user_id, sector_id, tipo, momento, *, rota=None, motivo=None):
        self.eventos.append(
            (len(self.eventos) + 1, momento.isoformat(timespec="seconds"), momento.strftime("%Y-%m"), user_id, sector_id, tipo, rota, motivo, None, 0, 0, 0, 0.0)
        )

    def conversa(self, user_id, sector_id, momentos: list[datetime], turnos: list[tuple]) -> list[tuple[str, int]]:
        """Uma conversa com um turno por pergunta; devolve a rota e os tokens totais de cada turno.

        A rota sai de `decide` com o anexo e a conversa anterior que o chat lê (`switch.conversa.history`).
        O anexo fica também em `attachments`, na mesma conversa (critério 20).
        """
        conversa_id = len(self.conversas) + 1
        self.conversas.append(
            (conversa_id, user_id, sector_id, turnos[0][0][:60], momentos[0].isoformat(timespec="seconds"), momentos[-1].isoformat(timespec="seconds"))
        )
        anteriores: list[dict] = []
        feitos = []
        for momento, (pergunta, anexo, resposta) in zip(momentos, turnos):
            nome, texto = anexo if anexo else (None, None)
            decisao = decide(pergunta, texto, history(anteriores))
            prompt, completion = _tokens(decisao.route, self.rnd)
            carimbo = momento.isoformat(timespec="seconds")
            evento_id = len(self.eventos) + 1
            self.eventos.append(
                (
                    evento_id,
                    carimbo,
                    momento.strftime("%Y-%m"),
                    user_id,
                    sector_id,
                    "turn",
                    decisao.route,
                    decisao.reason,
                    decisao.model_id,
                    prompt,
                    completion,
                    prompt + completion,
                    float(cost_usd(decisao.model_id, prompt, completion)),
                )
            )
            self.turnos.append((len(self.turnos) + 1, conversa_id, carimbo, pergunta, nome, texto, resposta, evento_id))
            if anexo:
                self.anexos.append((len(self.anexos) + 1, conversa_id, nome, texto, carimbo))
            anteriores.append({"question": pergunta, "attachment_text": texto, "answer": resposta})
            feitos.append((decisao.route, prompt + completion))
        return feitos

    def gravar(self) -> None:
        self.con.executemany(
            """
            INSERT INTO usage_events (id, created_at, month_key, user_id, sector_id, event_type, route,
                route_reason, model_id, prompt_tokens, completion_tokens, total_tokens, cost_usd)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            self.eventos,
        )
        self.con.executemany(
            "INSERT INTO conversations (id, user_id, sector_id, title, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            self.conversas,
        )
        self.con.executemany(
            """
            INSERT INTO turns (id, conversation_id, created_at, question, attachment_name, attachment_text, answer, usage_event_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            self.turnos,
        )
        self.con.executemany(
            "INSERT INTO attachments (id, conversation_id, name, text, created_at) VALUES (?, ?, ?, ?, ?)",
            self.anexos,
        )


def _mil_acima(tokens: float) -> int:
    return int(-(-tokens // 1000)) * 1000


def gerar(path: str | Path, hoje: date) -> None:
    """Gera o banco de exemplo em `path`, que tem de estar ausente ou vazio. Mesma data, mesmas linhas."""
    path = Path(path)
    store = Store(path)
    store.init(seed_cast=False)
    rnd = random.Random(SEMENTE)
    meses = _meses(hoje)
    mes_atual = hoje.strftime("%Y-%m")
    with store.immediate() as con:
        for slug, nome in SETORES:
            con.execute("INSERT OR IGNORE INTO sectors (slug, name) VALUES (?, ?)", (slug, nome))
        setor = {row["slug"]: row["id"] for row in con.execute("SELECT id, slug FROM sectors")}
        slug_de = {i: slug for slug, i in setor.items()}

        def pessoa(nome, local, perfil, slug):
            return con.execute(
                "INSERT INTO users (email, name, role, sector_id) VALUES (?, ?, ?, ?)",
                (_email(local), nome, perfil, setor[slug] if slug else None),
            ).lastrowid

        ids: dict[str, int] = {}
        onde: dict[str, str] = {}
        ids[ADMIN[1]] = pessoa(ADMIN[0], ADMIN[1], "admin", None)
        for slug, _ in SETORES:
            nome, local = GESTORES[slug]
            ids[local] = pessoa(nome, local, "gestor", slug)
            onde[local] = slug
            for nome in COLABORADORES[slug]:
                local = _local(nome)
                ids[local] = pessoa(nome, local, "colaborador", slug)
                onde[local] = slug

        g = _Gerador(con, rnd)
        com_chat = [local for local in ids if local != ADMIN[1]]
        usam = [local for local in com_chat if onde[local] != SETOR_SEM_USO and local != PENDENTE]
        fator = {local: rnd.uniform(0.85, 1.15) for local in usam}
        dias_atuais = _dias(hoje.year, hoje.month, hoje)
        meio_do_mes = max(1, hoje.day // 2)

        def setor_do_turno(local: str, dia: date) -> int:
            # A pessoa que mudou de setor esteve no anterior até a metade do mês corrente.
            if local == MUDOU_DE_SETOR and (dia.strftime("%Y-%m") != mes_atual or dia.day <= meio_do_mes):
                return setor[SETOR_ANTERIOR]
            return setor[onde[local]]

        def conversa_no_dia(local: str, dia: date, setor_id: int | None = None, so_forte: bool = False) -> None:
            setor_id = setor_do_turno(local, dia) if setor_id is None else setor_id
            if so_forte:
                turnos = [(p, None, r) for p, r in (rnd.choice(CONTEUDO[slug_de[setor_id]]["forte"]) for _ in range(TURNOS_POR_CONVERSA[0]))]
            else:
                turnos = _perguntas(rnd, slug_de[setor_id])
            g.conversa(ids[local], setor_id, _momentos(dia, len(turnos), rnd), turnos)

        for indice, (ano, mes) in enumerate(meses):
            if indice == 0:
                continue  # o primeiro mês da janela fica sem uso na empresa
            adocao = ADOCAO_INICIAL + (ADOCAO_FINAL - ADOCAO_INICIAL) * ((indice - 1) / (len(meses) - 2)) ** CURVA
            fechamento = set(_uteis_do_mes(ano, mes)[-DIAS_FECHAMENTO:])
            for dia in _dias(ano, mes, hoje):
                util = dia.weekday() < 5
                for local in usam:
                    if not util:
                        if rnd.random() < FIM_DE_SEMANA:
                            conversa_no_dia(local, dia)
                        continue
                    if onde[local] == SETOR_FECHAMENTO and dia in fechamento:
                        for _ in range(2):
                            conversa_no_dia(local, dia)
                        continue
                    if rnd.random() < min(1.0, adocao * fator[local]):
                        for _ in range(2 if rnd.random() < DUAS_CONVERSAS else 1):
                            conversa_no_dia(local, dia)

        # As situações do mês corrente valem em qualquer dia da geração, também no dia 1 e num fim de semana
        # (passe de correção da revisão): o primeiro e o último dia do mês até hoje, úteis ou não.
        primeiro, ultimo = dias_atuais[0], dias_atuais[-1]
        # A troca de setor tem turno nos dois setores: no anterior no primeiro dia, no novo no último.
        conversa_no_dia(MUDOU_DE_SETOR, primeiro, setor[SETOR_ANTERIOR])
        conversa_no_dia(MUDOU_DE_SETOR, ultimo, setor[onde[MUDOU_DE_SETOR]])
        # A desativada tem turno no mês corrente.
        conversa_no_dia(DESATIVADA, primeiro)
        # A bloqueada e a que passou de 80% têm uso na rota forte, para o limite ficar abaixo do gasto.
        for local in (BLOQUEADA, ACIMA_80):
            conversa_no_dia(local, ultimo, so_forte=True)

        # Limites proporcionais ao uso forte do mês corrente (critério 9): cada pessoa fica abaixo de
        # 80%; a bloqueada passa de 100% e a outra fica entre 80% e 99%; uma sem limite.
        forte_no_mes: dict[int, int] = {}
        for e in g.eventos:
            if e[5] == "turn" and e[6] == "forte" and e[2] == mes_atual:
                forte_no_mes[e[3]] = forte_no_mes.get(e[3], 0) + e[11]
        limites: dict[str, int | None] = {}
        for local in com_chat:
            gasto = forte_no_mes.get(ids[local], 0)
            if gasto:
                limites[local] = int(-(-gasto / rnd.uniform(0.40, 0.75) // 10000)) * 10000
            else:
                limites[local] = rnd.choice((100000, 150000, 200000))
        limites[BLOQUEADA] = forte_no_mes[ids[BLOQUEADA]] * 9 // 10 // 1000 * 1000
        limites[ACIMA_80] = _mil_acima(forte_no_mes[ids[ACIMA_80]] / 0.88)
        limites[SEM_LIMITE] = None
        limites[DESATIVADA] = None
        for local, limite in limites.items():
            con.execute("UPDATE users SET monthly_limit_tokens = ? WHERE id = ?", (limite, ids[local]))
        desativada_em = datetime(hoje.year, hoje.month, hoje.day, 19, 0, 0).astimezone()
        con.execute("UPDATE users SET deactivated_at = ? WHERE id = ?", (desativada_em.isoformat(timespec="seconds"), ids[DESATIVADA]))

        # Tetos: a soma dos limites do setor mais 10%, arredondada para cima ao milhar.
        for slug, _ in SETORES:
            soma = sum(limites[l] or 0 for l in com_chat if onde[l] == slug)
            con.execute("UPDATE sectors SET monthly_cap_tokens = ? WHERE id = ?", (-(-soma * 11 // 10_000) * 1000, setor[slug]))
        agora = _momento(dias_atuais[0], rnd).isoformat(timespec="seconds")
        con.execute(
            "INSERT INTO user_month_bonuses (user_id, sector_id, month_key, tokens, created_at) VALUES (?, ?, ?, ?, ?)",
            (ids[BONUS_PESSOA], setor[onde[BONUS_PESSOA]], mes_atual, 5000, agora),
        )
        con.execute(
            "INSERT INTO sector_month_bonuses (sector_id, month_key, tokens, created_at) VALUES (?, ?, ?, ?)",
            (setor[BONUS_SETOR], mes_atual, 10000, agora),
        )

        # Os eventos sem texto do mês corrente.
        g.evento(ids[BLOQUEADA], setor[onde[BLOQUEADA]], "blocked_by_limit", _momento(dias_atuais[-1], rnd), rota="forte", motivo="bloqueado por limite")
        g.evento(ids[ANEXO_RECUSADO], setor[onde[ANEXO_RECUSADO]], "attachment_rejected", _momento(dias_atuais[-1], rnd))
        g.evento(ids[ENTRADA_RECUSADA], setor[onde[ENTRADA_RECUSADA]], "access_denied", _momento(dias_atuais[-1], rnd))
        g.gravar()
        # A lista de conversas soma os turnos de cada conversa: sem o índice, ela varre `turns` inteira uma vez
        # por conversa e leva segundos no volume do exemplo. Só o banco de exemplo o tem (decisão do autor, S2).
        con.execute("CREATE INDEX turns_conversation ON turns(conversation_id)")

        # A pessoa que mudou de setor está hoje no setor novo; os turnos antigos ficam no setor em que foram gravados.
        con.execute("CREATE TABLE example_marker (seed INTEGER NOT NULL, generated_on TEXT NOT NULL)")
        con.execute("INSERT INTO example_marker (seed, generated_on) VALUES (?, ?)", (SEMENTE, hoje.isoformat()))
    con = sqlite3.connect(path)
    try:
        con.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    finally:
        con.close()
