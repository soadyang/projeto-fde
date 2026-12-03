# **Checklist de finalização · Chat corporativo com switch**

Autor: Yang Oliveira. Versão de 02/12/2026, alinhada ao PRD atualizado nesse dia. A tag de 12/12/2026 é o que a banca avalia em 15/12/2026. A revisão é em 08/12, e os dias 13 e 14 são só de teste e ensaio. Este checklist separa o que já existe do que depende de medição, decisão ou construção.

## **Marcos**

| Data | Marco | O que precisa estar pronto | Quem decide |
| :---- | :---- | :---- | :---- |
| 08/12/2026 | Revisão | O chat novo responde nas três rotas. Se não responder, a fila inteira sai de uma vez | Yang Oliveira |
| 12/12/2026 | Corte da fila, tag e case | Cada item da fila que não funcione sai, na ordem, para Fora de escopo com o motivo. A tag é criada nesse dia e nada entra depois. Case documentado e assinado entregue (prazo do curso) | Yang Oliveira |
| 13 e 14/12/2026 | Teste e ensaio | Nada novo entra | Yang Oliveira |
| 15/12/2026 | Banca | Apresentação e demonstração no Demo Day, das 16h às 21h; formato exato a confirmar | Coordenação |

## **O que já temos**

O recorte, os documentos, a medição de 30/11 e o uso de preparação de dezembro estão no pacote documental. Os números marcados como \[a medir\] são tratados na seção seguinte.

> * Recorte, regra de corte e datas no PRD de 25/11/2026, atualizado em 02/12/2026  
> * Back-end da primeira versão: três rotas, limite, bônus, uso, registro e medição, com a suíte de testes passando no repositório  
> * Repositório privado no GitHub, com README e leitura para a banca até 18/12/2026  
> * Contrato de sucesso  
> * Mapa de ontologia  
> * Painel de evals com 22 casos propostos  
> * Relatório de impacto, com a fórmula do ponto de empate  
> * Case documentado  
> * Glossário e registro de decisão alinhados ao recorte novo  
> * Medição de 30/11, conjunto q01–q20. Passagem 1, tudo no modelo forte: US\$ 0,492972. Passagem 2, pelo switch: US\$ 0,188126. Turno médio de 827 tokens. A resposta da rota simples na máquina não serve. A rota fica no modelo barato de fora e não gasta o limite  
> * Uso de preparação em dezembro, lido pela API, com o e-mail de cada pessoa. Financeiro e Jurídico com teto de 10.000. Helena e Igor com limite de 2.000; Helena em 1.894/2.000 (94%), com o aviso de 80%. Ana e Carla com limite de 2.500; Ana em 2.584/2.500 (103%), bloqueada. Bruno, Diego e Lúcia sem limite. RH sem teto e sem uso. Novembro segue com 2.295 tokens. Essa leitura é de antes da interface nova e será refeita no chat novo  
> * Apresentação com 10 slides e notas de fala  
> * Rascunho das respostas do formulário de registro

## **O que falta**

### **Medições**

> * Valor mensal da máquina: fechado em 29/11. Não há máquina da empresa. A página de uso mostra "custo da máquina não incluído" e o ponto de empate não divide um preço por 200  
> * Escolher e registrar o câmbio, já que a licença está em dólar  
> * Rodar os 22 casos E01–E22 e comparar a rota obtida com a esperada. q01–q20 já rodaram em 30/11

### **Sistema funcionando (entrega 3\)**

> * Interface nova, refeita neste projeto a partir de 02/12  
> * Núcleo, que não sai: o chat novo respondendo nas três rotas, com a rota, o contador, o aviso e o bloqueio; a distribuição de limite pelo gestor e o teto pelo administrador; a página de uso do administrador; o painel de indicadores. As duas passagens, o ponto de empate e a frase de segurança já existem  
> * Fila, do primeiro ao último a sair em 12/12: telas de vitrine; tela de modelos; página "Como funciona"; pesquisa; cadastro de pessoas; entrada com senha; tela inicial do colaborador e do gestor; simulador de retorno; bônus; registro em tela própria; leitura das conversas pelo gestor; economia estimada na página de uso  
> * Uso de preparação no chat novo, em nome do elenco, até existirem turnos das três rotas, uma pessoa acima de 80%, uma bloqueada, uma sem limite e um setor sem uso  
> * Publicar a tag de 12/12/2026

### **Documentos**

> * Trocar cada \[a medir\] e \[a julgar\] pelos valores medidos no contrato, no relatório de impacto, no case e nos slides  
> * Atualizar "O que foi construído" no case com o que de fato funciona na tag  
> * Registrar no glossário e decisões o que for decidido em 08/12 e 12/12, e os itens da fila que passaram a Fora de escopo  
> * Acrescentar ao painel de evals as falhas reais do uso de preparação  
> * Conferir que o mapa de ontologia cabe em uma página e o relatório de impacto em uma  
> * Conferir que a mesma meta e os mesmos números aparecem em todos os documentos e nos slides  
> * Colher as assinaturas do contrato e do case

### **Apresentação e formulário**

> * Preencher os slides 5, 6, 7 e 10 com os números medidos  
> * Revisar os slides 9 e 10 no Google Slides  
> * Ensaiar os 20 minutos: 10 de apresentação (2 de dor e problema, 4 de demonstração, 2 de indicadores, 2 de falhas e passagem de bastão) e 10 de perguntas  
> * Definir o plano B para a demonstração se a internet cair  
> * Completar o formulário de registro: nomes dos integrantes, stack concreta e link do repositório  
> * Enviar o formulário, uma única vez por grupo

### **Entrega**

> * Exportar o pacote documental em Word ou PDF, no formato que a coordenação pedir  
> * Subir os documentos ao repositório, na tag de 12/12/2026

## **Decisões em aberto**

As sete primeiras vêm do PRD de 25/11. As quatro seguintes são pontos que encontrei ao cruzar o PRD com o material do curso. A última veio com o PRD de 02/12. Onde o PRD não dá data, a coluna Até quando traz uma sugestão minha, marcada como tal.

| \# | Pergunta | Quem resolve | Até quando | O que trava |
| :---- | :---- | :---- | :---- | :---- |
| 1 | Leitura do corte por um par | Yang Oliveira | Encerrada em 29/11 | Nada. O projeto é desenvolvido só pelo autor |
| 2 | Qual o valor mensal da máquina e a fonte? | Yang Oliveira | Fechada em 29/11 | Não há máquina da empresa. A página mostra "custo da máquina não incluído" e o ponto de empate não divide um preço por 200 |
| 3 | A resposta dada na máquina serve na rota simples? | Yang Oliveira | Fechada em 29/11, mantida em 30/11 | Não serve. A rota simples fica no modelo barato de fora e não gasta o limite. Só a rota forte gasta |
| 4 | O que a pessoa vê ao enviar arquivo que não é PDF de texto? | Yang Oliveira | Fechada em 29/11 | Recusado no envio com "Só aceito PDF de texto. Este arquivo não pôde ser lido." O registro guarda "anexo recusado", sem conteúdo (AD-001) |
| 5 | Quem faz e quem revisa cada uma das seis entregas? | Yang Oliveira | Fechada | O autor faz e revisa as seis. A tabela de divisão de trabalho mostra |
| 6 | Regra da rota simples numa frase. Padrão adotado: "pedido curto e direto" | Yang Oliveira | Padrão adotado no PRD | Caso E19 do painel de evals |
| 7 | Primeira entrada, sem conversas | Yang Oliveira | Fechada no PRD de 02/12 | A pessoa vê a lista vazia e o campo de pergunta |
| 8 | Como a apresentação divide o tempo? Padrão adotado no PRD: 10 minutos de apresentação e 10 de perguntas | Coordenação | Antes dos ensaios | Divisão do tempo da apresentação |
| 9 | Quem assina o case, se a empresa é fictícia? | Coordenação | Antes de 12/12 | Entrega 6 |
| 10 | Os modelos de fora e o local cumprem o requisito de sistema integrado a um sistema existente? | Coordenação | Antes da tag | Entrega 3 |
| 11 | O que saiu do escopo antigo quando a rota simples deixou a máquina? | Yang Oliveira | Fechada em 29/11 | Saíram skill, MCP e segunda chamada. A rota simples responde no modelo barato de fora e não gasta o limite. A rota de número continua na máquina |
| 12 | O colaborador é avisado de que o gestor lê as conversas dele? | Yang Oliveira | Padrão adotado no PRD de 02/12 | Sim, com um aviso fixo no chat |

## **Divisão de trabalho**

O projeto é desenvolvido só por Yang Oliveira, que faz e revisa as seis entregas. A tabela responde à pergunta 5\.

| Entrega | Quem faz | Quem revisa |
| :---- | :---- | :---- |
| 1 · Mapa de ontologia | Yang | Yang |
| 2 · Contrato de sucesso | Yang | Yang |
| 3 · Sistema funcionando | Yang | Yang |
| 4 · Painel de evals e falhas | Yang roda, registra e julga a qualidade da rota simples | Yang |
| 5 · Relatório de impacto | Yang preenche os números | Yang |
| 6 · Case documentado | Yang consolida | Yang |
| Apresentação final | Yang apresenta | Yang ensaia sozinho |
| Formulário de registro e exportação | Yang | Yang |

## **Riscos até a banca**

| Risco | O que fazer se acontecer |
| :---- | :---- |
| Em 08/12 o chat novo ainda não responde nas três rotas | A fila inteira sai de uma vez, como o PRD define; seguir só com o núcleo |
| Não há máquina da empresa para precificar | A página mostra "custo da máquina não incluído" e o ponto de empate não fabrica esse custo |
| A rota simples já está no modelo barato de fora | Ela não gasta o limite. Só a rota forte gasta e trava. O extremo do uso todo na rota simples entra no ponto de empate |
| Alguém divide um preço de máquina por 200 | Essa conta não entra. A demo roda no computador pessoal do autor |
| A passagem 2 sai mais cara que a 1 | Mostrar o resultado e explicar a causa; não esconder da banca |
| Internet cai na demonstração | A rota de número continua na máquina. A rota simples e a rota forte precisam da rede; usar o plano B (capturas ou vídeo) para as duas |
| A banca pergunta por CPF sem pontuação ou outro dado sensível | Mostrar as falhas esperadas por desenho no painel de evals: a garantia cobre só CPF e CNPJ formatados |
| Formato da banca diferente do PRD | Reajustar a divisão de 10 e 10 minutos assim que a coordenação confirmar |

