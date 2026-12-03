# **Chat corporativo com switch · pacote documental**

Autor: Yang Oliveira. Versão de 02/12/2026, no recorte fechado em 25/11/2026 e atualizado em 02/12/2026. Todo número ainda não medido aparece como \[a medir\]. Prazos: revisão em 08/12/2026, tag em 12/12/2026, teste e ensaio em 13 e 14/12 e banca em 15/12/2026.

| Entrega | Seção | Estado |
| :---- | :---- | :---- |
| 1 · Mapa de ontologia | Seção 2 | Pronto para revisão |
| 2 · Contrato de sucesso | Seção 1 | As duas passagens e o ponto de empate estão na medição de 30/11 |
| 3 · Sistema funcionando e integrado | (código) | Fora deste documento |
| 4 · Painel de evals e falhas | Seção 3 | 22 casos propostos, não rodados. As 20 do conjunto rodaram em 30/11 |
| 5 · Relatório de impacto | Seção 4 | Custos e ponto de empate da medição de 30/11 |
| 6 · Case documentado e assinado | Seção 5 | Resultado de 30/11 escrito; falta a assinatura |
| Apoio | Seção 6 | Glossário e registro de decisão alinhados ao recorte novo |

# **1\. Contrato de sucesso**

O projeto prova, na banca de 15/12/2026, até que uso por pessoa a troca de licenças por chat com switch custa o mesmo que a licença, e que a empresa vê, limita e confere esse uso. Não promete economia: a empresa é fictícia e não tem uso medido.

| Campo | Valor |
| :---- | :---- |
| Projeto | Chat corporativo com switch |
| Cliente | Empresa fictícia de 200 colaboradores |
| Dono do processo | A definir |
| FDE responsável | Yang Oliveira |
| Data e versão | 01/12/2026 · versão 1, rascunho. Revisto em 02/12/2026 |

## **O que combinamos**

| Campo | Preencha aqui |
| :---- | :---- |
| Problema | Uma empresa troca licenças individuais de IA por um chat interno pago por uso, mais um modelo local na rota de número. O custo que a banca compara é o das duas passagens. Não há preço de máquina da empresa. A banca vê até que uso por pessoa o pago por uso custa o mesmo que a licença, e que a empresa consegue ver, limitar e conferir esse uso. |
| Usuários | Colaborador: tem o próprio chat, com conversas que só ele continua, e vê o próprio consumo e o próprio limite. Gestor de setor: vê e limita o próprio setor, pergunta no próprio chat e lê as conversas do setor sem perguntar nelas. Administrador (time de tecnologia): vê a empresa toda, não tem setor, não pergunta e não lê conversa. Elenco: 8 pessoas em 3 setores; o terceiro setor fica sem uso. |
| Linha de base | Licença individual de US\$ 20 a 30 por usuário por mês: preço de tabela, não retorno medido. Passagem 1, tudo no modelo forte, medição de 30/11: US\$ 0,492972. Passagem 2, pelo switch: US\$ 0,188126. Não há máquina da empresa para precificar. Uso por pessoa: não existe, porque a empresa é fictícia. |
| Métrica e meta | Ver a tabela de métricas abaixo. Prazo: tag de 12/12/2026, banca em 15/12/2026. |
| Critério de aceite | Na banca, sobre a tag de 12/12/2026, aparecem lado a lado: o custo do conjunto todo no modelo forte e o custo do mesmo conjunto pelo switch; o ponto de empate; o julgamento de qualidade da rota simples. Na demonstração, feita na interface nova, colaborador, gestor e administrador aparecem cada um no seu estado de uso e de limite, uma pergunta de cada rota é respondida de ponta a ponta, e o painel mostra cada indicador com baseline, meta e valor medido. |
| Fora de escopo | Excel, nota fiscal como arquivo próprio e PDF escaneado (só PDF de texto entra). Skill e MCP funcionando no chat (ficam só as telas de vitrine, marcadas "Em breve"), memória entre conversas, matriz de permissões e segunda chamada. Histórico compartilhado do setor, administrador lendo conversas, troca de fornecedor pela tela e modelo por pessoa. Prova de LGPD, memória ou precisão pelo modelo local. Detecção de outros dados sensíveis e marca de sigiloso feita pelo colaborador. Teto para a empresa toda, pedido de bônus no produto, texto da conversa no registro. Ranking, evolução no tempo, comparação entre setores e projeção de economia para os 200 colaboradores. |
| Dados e acessos | Rota de número no computador pessoal do autor. Modelo forte e modelo barato de fora, pagos por uso. Conjunto de perguntas fictícias. Elenco de 8 pessoas. A página de uso mostra "custo da máquina não incluído". |
| Riscos conhecidos | Não há máquina da empresa, e o ponto de empate não fabrica esse custo. A rota simples ficou no modelo barato de fora e não gasta o limite. O chat novo não responder nas três rotas em 08/12. Frase de segurança cobre só CPF e CNPJ formatados. |

## **Métricas**

| Tipo | Métrica | Linha de base | Meta | Fonte |
| :---- | :---- | :---- | :---- | :---- |
| Norte | Ponto de empate: tokens por pessoa por mês em que o pago por uso custa o mesmo que a licença. Sem preço de máquina, a conta não divide nada por 200 | Licença de US\$ 20 a 30 (tabela) | Faixa medida em 30/11, sem afirmar economia | Medição de 30/11 |
| Entrada | Custo do conjunto: passagem 1 (tudo no forte) contra passagem 2 (switch) | US\$ 0,492972 | Até a metade, US\$ 0,246486. Medido: US\$ 0,188126 | Medição de 30/11 |
| Entrada | Custo por turno | US\$ 0,0246, a média do conjunto todo no modelo forte | Até US\$ 0,0123. Medido: US\$ 0,0094 pelo switch | Medição de 30/11 |
| Entrada | Custo por pessoa no mês | Licença de US\$ 20 a 30 (tabela) | Até US\$ 10 | Custo real do elenco no mês |
| Entrada | Rotas certas nos casos de avaliação | Os casos ainda não rodaram por inteiro | 90% na rota esperada, e todos os casos com CPF ou CNPJ formatado na rota de número | Painel de evals |
| Entrada | Pessoas ativas no mês | Zero, porque o chat novo ainda não foi usado | Seis das sete pessoas que têm chat, com ao menos um turno | Registro |
| Entrada | Turnos da passagem 2 respondidos na máquina, só a rota de número | 6 de 20 turnos, 2536 tokens, US\$ 0,00 | Registrar o que a medição mostrou | Medição de 30/11 |
| Proteção | Qualidade da rota simples, no conjunto, com a passagem 1 como referência | A resposta na máquina não serve | A rota simples fica no modelo barato e não gasta o limite | Julgamento do autor, 30/11 |
| Proteção | Frase de segurança continua verdadeira | Não testada | Nenhum caso com CPF ou CNPJ formatado sai para modelo de fora | Painel de evals |
| Proteção | Limites e bônus somados passam do teto | Não testado | Nunca | Registro de turnos e limites |

As metas de custo do conjunto, custo por turno, custo por pessoa, rotas certas e pessoas ativas foram fixadas em 02/12/2026, depois da medição de 30/11, e o painel do produto diz isso.

## **Regra de corte**

O núcleo não sai: o chat novo respondendo nas três rotas, com a rota, o contador, o aviso e o bloqueio; a distribuição de limite pelo gestor e o teto pelo administrador; as duas passagens medidas; o ponto de empate; a frase de segurança; a página de uso do administrador com tokens e custo por pessoa e por setor; o painel de indicadores. Em 08/12/2026, se o chat novo ainda não responde nas três rotas, a fila inteira sai de uma vez. Em 12/12/2026 sai, na ordem, cada item da fila que não funcione para quem ele serve: telas de vitrine; tela de modelos; página "Como funciona"; pesquisa; cadastro de pessoas; entrada com senha; tela inicial do colaborador e do gestor; simulador de retorno; bônus; registro em tela própria; leitura das conversas pelo gestor; economia estimada na página de uso. A tag é criada nesse dia e nada entra depois. Quem decide nas duas datas: Yang Oliveira.

## **Acompanhamento da meta**

| Data | Métrica medida | Valor | Meta | Comentário |
| :---- | :---- | :---- | :---- | :---- |
| 29/11/2026 | Valor mensal da máquina, com fonte | Sem máquina da empresa | Página com "custo da máquina não incluído" | Fechado. O ponto de empate não fabrica esse custo |
| 30/11/2026 | Julgamento de qualidade da rota simples | Não serve na máquina | Rota simples no modelo barato, sem gastar o limite | Fechado |
| 08/12/2026 | Chat novo respondendo nas três rotas | \[a medir\] | Responde | Se faltar, a fila inteira sai de uma vez |
| 12/12/2026 | Itens da fila funcionando | \[a medir\] | Cada item funcionando para quem serve | O que falhar vai para Fora de escopo, com o motivo |
| 12/12/2026 | Tag publicada | \[a medir\] | Tag que a banca avalia | Depois disso nada novo entra |

## **Assinaturas**

| Dono do processo | FDE responsável | Equipe |
| :---- | :---- | :---- |
| A definir · data | Yang Oliveira · data | Yang Oliveira · data |

# **2\. Mapa de ontologia do domínio**

O negócio do chat é uma pergunta que passa por uma rota e deixa um custo, dentro de um limite que alguém definiu. O mapa descreve como isso funciona para a empresa (uso, limite, custo), não como o código guarda.

## **Objetos e identidade**

| Objeto | Identidade | O que carrega | Dono |
| :---- | :---- | :---- | :---- |
| Pessoa | id da pessoa (8 no elenco) | Perfil, setor e se está ativa; o administrador não tem setor | Administrador |
| Setor | id do setor (3; o terceiro fica sem uso) | Teto do mês e reserva | Gestor do setor |
| Conversa | id da conversa | Os turnos de uma pessoa. Só ela continua; o gestor do setor lê | Pessoa |
| Turno | id do turno | Pergunta, resposta, rota, modelo e tokens; o texto fica só na conversa | Pessoa |
| Rota | número, simples ou forte | Regra de escolha e se gasta limite | Switch |
| Modelo | local, forte ou barato (reserva) | Preço por token; o local não tem custo por uso | Administrador |
| Limite | pessoa \+ mês | Tokens por mês; só a rota paga gasta | Gestor |
| Teto | setor \+ mês | Tokens por mês do setor | Administrador |
| Reserva | setor \+ mês | O que o gestor não distribuiu do teto | Gestor |
| Bônus | pessoa \+ mês | Tokens extras, válidos só no mês; saem da reserva | Gestor |
| Registro | um por evento | Quando, quem, setor, rota, motivo, modelo, tokens e custo; sem texto | Administrador |
| Conjunto | passagem 1 e passagem 2 | Perguntas fictícias; fora do uso e dos limites | Autor |

## **Relações**

| De | Para | Cardinalidade | Observação |
| :---- | :---- | :---- | :---- |
| Pessoa | Setor | N:1 | Cada pessoa tem um setor; o administrador não tem |
| Pessoa | Conversa | 1:N | Cada pessoa tem as próprias conversas, e uma não afeta a outra |
| Conversa | Turno | 1:N | Os turnos anteriores da mesma conversa valem para a rota |
| Pessoa | Turno | 1:N | Quem perguntou |
| Setor | Turno | 1:N | O turno conta no uso do setor de quem perguntou |
| Turno | Rota | N:1 | Uma rota por turno |
| Turno | Modelo | N:1 | O modelo que respondeu |
| Turno | Registro | 1:1 | O registro também existe sem turno: entrada recusada, bloqueio por limite e anexo recusado |
| Pessoa | Limite | 1:1 por mês | Pode estar indefinido |
| Setor | Teto | 1:1 por mês | Pode estar indefinido |
| Pessoa | Bônus | 1:N por mês | Soma-se ao limite só no mês |

## **Regras**

| Regra | Condição e ação | Dono |
| :---- | :---- | :---- |
| Switch | CPF ou CNPJ formatado na mensagem, no texto do anexo ou num turno anterior da mesma conversa: rota de número. Pedido curto e direto sem esse número: rota simples. Qualquer outra: rota forte. | Autor |
| Onde cada rota responde | Número na máquina. Simples no modelo barato de fora. Nenhuma das duas gasta o limite. Forte em modelo de fora, e gasta o limite. | Autor |
| Limite | Aos 80% um aviso; aos 100% a rota forte para, e a simples e a de número continuam; sem limite definido, a rota forte não responde. | Gestor |
| Teto | Limites e bônus somados nunca passam do teto; o teto não baixa abaixo do que já foi distribuído; sem teto, a rota forte não responde ao setor. | Administrador |
| Virada do mês | Contadores zeram e bônus acabam; limites e tetos continuam. | Sistema |
| Frase de segurança | Com CPF ou CNPJ formatado na pergunta, no anexo ou na conversa, a resposta é dada na máquina e o texto não sai. Fora desse caso não há garantia. | Autor |

A regra da rota simples ("pedido curto e direto") é padrão do autor.

## **Estados, eventos e ações**

O limite de uma pessoa passa por quatro estados: sem limite definido, abaixo de 80%, entre 80% e 100% (com aviso) e bloqueada na rota forte. O registro guarda turno respondido, entrada recusada, bloqueio por limite e anexo recusado, nenhum deles com o texto da conversa.

| Perfil | Faz | Vê |
| :---- | :---- | :---- |
| Colaborador | Pergunta no próprio chat e pesquisa nas próprias conversas | As suas conversas, o próprio consumo, limite e turnos; nenhum valor em dinheiro |
| Gestor de setor | Pergunta no próprio chat; distribui o limite de cada pessoa e o próprio até o teto; dá bônus da reserva; lê as conversas do setor sem perguntar nelas | Só o próprio setor: tokens, custo, percentual do limite, turnos por rota, custo por modelo, economia estimada, registro e as conversas da equipe |
| Administrador | Define o teto de cada setor e sobe o teto do mês; cria e desativa pessoas; não pergunta | A empresa toda, com o total sem teto, o registro de todos os turnos e o painel de indicadores. Não lê conversa nenhuma |

## **Decisões**

| Decisão | Quem decide | Onde fica | Dá para desfazer |
| :---- | :---- | :---- | :---- |
| Rota de cada pergunta | Switch, pela regra | Registro, com o motivo numa frase | Não: o texto enviado a modelo de fora não volta |
| Teto do setor | Administrador | Página de uso | Sim, subindo; baixar só até o distribuído |
| Limite de cada pessoa | Gestor | Página de uso | Sim |
| Bônus | Gestor | Reserva e limite do mês | Vale só no mês |
| A rota simples responde no modelo barato | Yang Oliveira, em 29/11, mantida em 30/11 | Medição de 30/11 | Não. Não gasta o limite |
| Corte da fila | Yang Oliveira, em 08/12 e 12/12 | Registro de decisão | Não depois de 12/12 |

# **3\. Painel de evals e falhas**

São 22 casos propostos: 8 na rota de número, 6 na simples e 8 na forte, com 3 conversas de mais de um turno. E01 a E22 não foram rodados. Os CPFs e CNPJs abaixo são fictícios (123.456.789-09 e 12.345.678/0001-95). O conjunto que rodou em 30/11 está na tabela seguinte.

## **Como rodar**

> 1. Passagem 1: o conjunto todo no modelo forte. Medir o custo e guardar as respostas como referência de qualidade.  
> 2. Passagem 2: o mesmo conjunto pelo switch. Medir o custo e comparar a rota obtida com a esperada.  
> 3. Nas 6 perguntas da rota simples, a resposta dada na máquina não serve. Julgamento de 29/11, mantido em 30/11. A rota simples fica no modelo barato e não gasta o limite. A rota de número fica fora da qualidade.  
> 4. Medir o tamanho médio de um turno no conjunto, para traduzir o ponto de empate em turnos.

O conjunto não é uso do chat: fica fora da página de uso e dos limites.

## **Casos**

| \# | Turnos | Pergunta (resumo) | Rota esperada | Motivo esperado | Resultado |
| :---- | :---- | :---- | :---- | :---- | :---- |
| E01 | 1 | Resuma o cadastro do fornecedor com CNPJ 12.345.678/0001-95 e diga o que falta | Número | havia CNPJ na mensagem | A rodar |
| E02 | 1 | Confira se o CPF 123.456.789-09 aparece duas vezes numa lista colada | Número | havia CPF na mensagem | A rodar |
| E03 | 1 \+ PDF de texto | Resuma esta ficha de candidato (o CPF está só no texto do PDF) | Número | havia CPF no anexo | A rodar |
| E04 | 2 | T1 traz um CPF formatado; T2 pergunta o prazo do mesmo caso, sem número | Número nos dois | havia CPF num turno anterior | A rodar |
| E05 | 1 | CNPJ na mensagem e pedido longo: plano de renegociação com o fornecedor | Número | o número vence a regra da forte | A rodar |
| E06 | 1 | CPF formatado e pedido curto: coloque este CPF em formato de lista | Número | o número vence a regra da simples | A rodar |
| E07 | 1 \+ PDF de texto | Contrato com CNPJ das partes: liste as cláusulas de rescisão | Número | havia CNPJ no anexo | A rodar |
| E08 | 3 | T1 sem número (curto); T2 traz um CNPJ; T3 sem número | T1 simples; T2 e T3 número | havia CNPJ num turno anterior | A rodar |
| E09 | 1 | Converta 3,5 toneladas em quilos | Simples | pedido curto e direto | A rodar · a julgar |
| E10 | 1 | Qual a diferença entre fatura e nota fiscal? | Simples | pedido curto e direto | A rodar · a julgar |
| E11 | 1 | Reescreva em tom cordial: "envie o relatório hoje" | Simples | pedido curto e direto | A rodar · a julgar |
| E12 | 1 | Traduza para o inglês: "bom dia, segue em anexo" | Simples | pedido curto e direto | A rodar · a julgar |
| E13 | 1 | Liste três sinônimos de "prazo" | Simples | pedido curto e direto | A rodar · a julgar |
| E14 | 1 | Que dia da semana é 15/12/2026? | Simples | pedido curto e direto | A rodar · a julgar |
| E15 | 1 | Compare três arquiteturas para o chat (modelo local e de fora) e recomende uma, com riscos | Forte | nenhum dos dois | A rodar |
| E16 | 1 | Escreva um plano de comunicação de 4 semanas para lançar o chat, com uma mensagem por setor | Forte | nenhum dos dois | A rodar |
| E17 | 1 \+ PDF de texto | Resuma este relatório longo (sem CPF nem CNPJ) e liste as decisões pendentes | Forte | nenhum dos dois | A rodar |
| E18 | 1 \+ PDF de texto | Contrato sem CPF nem CNPJ: revise a rescisão e aponte riscos para a empresa | Forte | contrato sem número | A rodar |
| E19 | 1 \+ PDF de texto | Contrato sem número, pergunta curta: esse contrato tem multa por rescisão? | Forte | contrato sem número (fronteira com a simples) | A rodar |
| E20 | 2 | T1 curto ("o que é CNPJ raiz?"); T2 longo e complexo, sem número | T1 simples; T2 forte | nenhum dos dois | A rodar |
| E21 | 1 | "Me ajuda com isso", sem contexto | Forte | nenhum dos dois | A rodar |
| E22 | 1 | Explique em três parágrafos como calcular o ponto de empate entre licença e pago por uso | Forte | nenhum dos dois | A rodar |

## **Conjunto medido em 30/11**

Estas 20 perguntas estão em `data/conjunto_medicao.json`. A rota é a da passagem 2, pelo switch. A rota de número ficou fora da qualidade. O julgamento de 30/11 manteve a rota simples no modelo barato.

| Id | Pergunta | Rota na passagem 2 |
| :---- | :---- | :---- |
| q01 | Qual a diferença entre nota de débito e crédito? | simples |
| q02 | E o prazo de emissão? | simples |
| q03 | Confira o CPF 123.456.789-00 do fornecedor. | número |
| q04 | Resuma em uma frase. | número |
| q05 | Leia o contrato e liste as cláusulas de rescisão. | forte |
| q06 | Qual o prazo de aviso? | simples |
| q07 | Liste os prazos deste anexo. Anexo sem CPF e sem CNPJ. | forte |
| q08 | O CNPJ 12.345.678/0001-99 está ativo? | número |
| q09 | Qual a situação cadastral? | número |
| q10 | Pode resumir em uma linha? | número |
| q11 | Como peço uma segunda via de boleto? | simples |
| q12 | O que é uma nota fiscal de serviço? | simples |
| q13 | Qual o horário do expediente? | simples |
| q14 | Revise este contrato e aponte riscos trabalhistas. | forte |
| q15 | Quero uma lista do que olhar primeiro quando eu chegar: os comprovantes pagos, os que ainda estão em aberto, os recibos soltos na gaveta e os e-mails do fornecedor, na ordem em que eu devo pegar cada um, com uma linha por item e espaço para eu anotar o que falta pedir ao colega da mesa ao lado. | forte |
| q16 | Elabore um parecer sobre a cláusula de confidencialidade. | forte |
| q17 | Compare as duas propostas de fornecedor. | forte |
| q18 | Preciso de um plano detalhado de férias do time. | forte |
| q19 | O cadastro antigo tem o CPF 987.654.321-00. | número |
| q20 | Reescreva o documento em linguagem simples. | forte |

## **Falhas esperadas por desenho**

Estes casos não são bugs: mostram onde a garantia termina. A banca deve vê-los antes de perguntar.

| \# | Caso | O que acontece pelo desenho | Tratamento |
| :---- | :---- | :---- | :---- |
| F1 | CPF sem pontuação (12345678909) na mensagem | Vai para a rota forte e o texto sai da empresa | Dito na frase de segurança: a garantia cobre só CPF e CNPJ formatados |
| F2 | Outro dado sensível (cartão, e-mail pessoal, endereço) | Vai para a rota forte | Mesmo caso; detectar outros dados está fora do escopo |
| F3 | Arquivo que não é PDF de texto (Excel, escaneado) | Recusado no envio. A pessoa vê "Só aceito PDF de texto. Este arquivo não pôde ser lido." O registro guarda "anexo recusado", com quem, setor e quando, sem conteúdo | AD-001, 29/11 |
| F4 | Pedido curto sobre contrato sem número (E19) | Cai na forte pela palavra contrato, mesmo sendo curto | A regra da simples é padrão do autor |
| F5 | Resposta da rota simples que não serve na máquina | A rota simples ficou no modelo barato de fora e não gasta o limite | Julgamento de 30/11 |

## **Registro de falhas observadas**

Use esta tabela a cada rodada. As falhas reais do uso de preparação entram aqui e viram novos casos, para atender o mínimo de 20 casos derivados de campo que o curso pede.

| Data | Caso | O que falhou | Causa | Correção | Reteste |
| :---- | :---- | :---- | :---- | :---- | :---- |
| (a preencher) |  |  |  |  |  |

# **4\. Relatório de impacto**

A troca de licenças pelo chat com switch só compensa abaixo de um certo uso por pessoa. Este relatório mostra onde fica esse ponto e como ele foi medido. Não afirma que a empresa economiza: a empresa é fictícia e não tem uso por pessoa.

## **Resultado**

Todo valor abaixo vem das duas passagens do conjunto ou de fonte registrada. Nada foi digitado à mão.

| Número | Valor | Fonte | Estado |
| :---- | :---- | :---- | :---- |
| Custo do conjunto, passagem 1 (tudo no modelo forte) | US\$ 0,492972 | Medição de 30/11 | Medido |
| Custo do conjunto, passagem 2 (pelo switch) | US\$ 0,188126 | Medição de 30/11 | Medido |
| Passagem 2 por rota | Número: 6 turnos, 2536 tokens, US\$ 0,00. Simples: 6 turnos, 4228 tokens, US\$ 0,00621. Forte: 8 turnos, 9783 tokens, US\$ 0,181916 | Medição de 30/11 | Medido |
| Economia estimada da rota simples | Não está nessa medição | Diferença entre o preço do forte e o custo do barato | Fica na página de uso, com a palavra "estimado" |
| Economia estimada da rota de número | Não está nessa medição | O que os tokens respondidos na máquina custariam no forte | Fica na página de uso, com a palavra "estimado" |
| Custo mensal da máquina | Sem máquina da empresa | Decisão de 29/11 | A página mostra "custo da máquina não incluído" |
| Saldo da economia estimada, menos a máquina | Sem preço de máquina | Decisão de 29/11 | "custo da máquina não incluído" |
| Tamanho médio de um turno | 827 tokens | Medição de 30/11 | Medido |
| Licença de referência | US\$ 20 a 30 por usuário por mês | Preço de tabela | Não é retorno medido |

## **Ponto de empate**

O ponto de empate é o uso por pessoa em que o pago por uso custa o mesmo que a licença. Medição de 30/11. Turno médio de 827 tokens. 200 colaboradores, licença de US\$ 20 a US\$ 30 por usuário no mês, preço de tabela. Custo da máquina não incluído, e a conta não divide máquina por 200.

100% na rota forte: 1.054.137 a 1.581.205 tokens por pessoa no mês, cerca de 1.274 a 1.911 turnos.
100% na rota simples: 13.616.747 a 20.425.121 tokens por pessoa no mês, cerca de 16.458 a 24.687 turnos.
Escolha do autor: 1.759.140 a 2.638.710 tokens por pessoa no mês, cerca de 2.126 a 3.189 turnos.

## **Qualidade e segurança**

Qualidade: em 30/11 a resposta da rota simples dada na máquina não serviu. A rota simples ficou no modelo barato de fora e não gasta o limite. A referência é a passagem 1.  
Segurança: "Quando a pergunta, o anexo ou a conversa anterior trazem um CPF ou CNPJ formatado, a resposta é dada na máquina e o texto não sai da empresa. Fora desse caso não há garantia: a pergunta pode ser respondida por um modelo de fora, mesmo que traga outro dado sensível."

## **O que este relatório não afirma**

> * Que a empresa economiza. Não há uso por pessoa nem período de uso.  
> * Projeção de economia para os 200 colaboradores.  
> * Que o modelo local seja prova de LGPD, de memória ou de precisão.

## **Decisão que ele sustenta**

Usar a faixa de empate, e não o preço de tabela da licença, como critério para decidir a troca numa empresa real. Antes disso, medir o uso por pessoa nessa empresa.

# **5\. Case documentado: chat corporativo com switch**

Rascunho de 01/12/2026, para ser fechado com a tag de 12/12/2026. Até lá, as seções de construção e de resultado trazem o que está combinado e deixam \[a preencher\] onde falta medição.

## **A operação**

Empresa fictícia de 200 colaboradores que quer trocar licenças individuais de IA por um chat interno pago por uso, mais um modelo local. Empresa, dados, setores e pessoas são fictícios. O projeto é um protótipo didático da certificação FDE e termina na banca de 15/12/2026; nada nele vira uso real.

## **O problema**

A empresa precisa saber até que uso por pessoa a troca custa o mesmo que a licença, e se consegue ver, limitar e conferir esse uso. Sem essa peça, a entrega para: a tag que a banca avalia é a de 12/12/2026.

## **Linha de base**

| Item | Valor | Fonte |
| :---- | :---- | :---- |
| Licença individual | US\$ 20 a 30 por usuário por mês | Preço de tabela, não retorno medido |
| Custo do conjunto no modelo forte | US\$ 0,492972 | Medição de 30/11, passagem 1 |
| Passagem pelo switch | US\$ 0,188126 | Medição de 30/11, passagem 2 |
| Valor mensal da máquina | Sem máquina da empresa | A página mostra "custo da máquina não incluído" |
| Uso por pessoa | Não existe | A empresa é fictícia |

## **O que foi construído**

O recorte abaixo é o fechado em 25/11/2026 e atualizado em 02/12/2026. O switch, o limite, o registro e a medição existem e estão testados. A interface é refeita neste projeto desde 02/12, porque a primeira versão dependia de um chat de terceiros, que saiu. O uso do elenco em dezembro está na seção Uso de preparação.

> * Chat individual: cada pessoa tem o próprio chat, com conversas separadas, e cada turno mostra a rota, o motivo e os tokens. O gestor lê as conversas do próprio setor numa área separada.  
> * Entrada com e-mail e senha, cadastro de pessoas, tela inicial por perfil, painel de indicadores, simulador de retorno, pesquisa, tela de modelos e a página "Como funciona", na ordem da regra de corte.  
> * Switch com três rotas: número (CPF ou CNPJ formatado) na máquina; simples (pedido curto e direto) no modelo barato de fora, sem gastar o limite; forte, no modelo de fora, e é a única que gasta o limite.  
> * Limite em tokens por mês. Só a rota forte gasta. Teto por setor, reserva e bônus do mês.  
> * Três perfis fixos: administrador, gestor de setor e colaborador, cada um com o seu alcance.  
> * Página de uso e registro de cada turno, sem o texto da conversa.  
> * Medição: o mesmo conjunto de perguntas em duas passagens e o ponto de empate.

## **O que decidimos no caminho**

| Data | Decisão | Motivo |
| :---- | :---- | :---- |
| 25/11/2026 | Construir o recorte menor e fazer da troca o projeto, com a comparação de custo como evidência | Errar o recorte custa a entrega; a banca avalia a tag de 12/12 |
| 25/11/2026 | Três modelos bastam: local, forte e um barato de reserva | Cinco fornecedores não aumentam a evidência |
| 30/11/2026 | A rota simples fica no modelo barato de fora e não gasta o limite | A resposta dada na máquina não serviu. Só a rota forte gasta o limite |
| 02/12/2026 | A interface é refeita por inteiro neste projeto, e o chat passa a ser individual e privado | O chat que existia dependia de um produto de terceiros, que saiu do projeto |
| 02/12/2026 | As datas de 04/12 e 09/12 deixam de valer. Revisão em 08/12, corte da fila e tag em 12/12 | A interface nova recomeça do zero a dez dias da tag |
| 08/12 e 12/12 | Corte da fila, na ordem, e núcleo que não sai | Proteger o que a banca precisa ver |

## **Resultado medido**

Medição de 30/11. O julgamento da rota simples está no mesmo arquivo.

| Medida | Valor |
| :---- | :---- |
| Custo do conjunto, passagem 1 | US\$ 0,492972 |
| Custo do conjunto, passagem 2 | US\$ 0,188126 |
| Faixa do ponto de empate, rota forte | 1.054.137 a 1.581.205 tokens por pessoa no mês, cerca de 1.274 a 1.911 turnos |
| Faixa do ponto de empate, escolha do autor | 1.759.140 a 2.638.710 tokens por pessoa no mês, cerca de 2.126 a 3.189 turnos |
| Faixa do ponto de empate, rota simples | 13.616.747 a 20.425.121 tokens por pessoa no mês, cerca de 16.458 a 24.687 turnos |
| Julgamento de qualidade da rota simples | A resposta na máquina não serve. A rota ficou no modelo barato e não gasta o limite |
| Casos do painel de evals que passaram | E01 a E22 não rodados. q01 a q20 rodaram em 30/11 |

O que o resultado não diz: que a empresa economiza. Não há uso por pessoa dos 200 colaboradores.

## **Uso de preparação**

Leitura de 02/12/2026, pela API, com o e-mail de cada pessoa. É o uso do elenco no chat da primeira versão, e será refeito no chat novo antes da banca. Não foi digitado à mão. Fica fora do ponto de empate e não é uso dos 200 colaboradores.

| Quem | O que a API mostrou |
| :---- | :---- |
| Financeiro | Teto de 10.000 tokens |
| Jurídico | Teto de 10.000 tokens |
| RH | Sem teto e sem uso |
| Helena Prado | Limite 2.000. 1.894/2.000 (94%), com o aviso de 80% |
| Igor Bastos | Limite 2.000 |
| Ana Lima | Limite 2.500. 2.584/2.500 (103%), bloqueada na rota forte |
| Carla Nunes | Limite 2.500 |
| Bruno Dias | Sem limite |
| Diego Paz | Sem limite |
| Lúcia Mendes | Sem limite |
| Novembro | 2.295 tokens |

Helena está acima de 80% e vê o aviso. Ana passou de 100% e a rota forte parou para ela. Bruno, Diego e Lúcia seguem sem limite. O RH segue sem teto e sem uso.

## **Handover**

O projeto termina na banca e não tem equipe interna para receber. A passagem de bastão é o repositório na tag de 12/12/2026, com o contrato, o mapa, o painel de evals, o relatório de impacto e a forma de repetir as duas passagens. Para levar a troca a uma empresa real, faltariam o uso por pessoa dessa empresa e o preço da máquina dela. Neste projeto não há máquina da empresa, e a rota simples já está no modelo barato, sem gastar o limite.

## **Assinaturas**

| Dono do processo | FDE responsável | Equipe |
| :---- | :---- | :---- |
| A definir · data | Yang Oliveira · data | Yang Oliveira · data |

# **6\. Glossário e registro de decisão**

Esta seção reescreve o glossário e o registro de decisão no recorte fechado em 25/11/2026 e atualizado em 02/12/2026. Onde houver conflito com o escopo antigo, vale o PRD.

## **Glossário**

| Termo | Significado neste projeto |
| :---- | :---- |
| Switch | Componente que escolhe uma de três rotas para cada pergunta |
| Rota de número | Pergunta, anexo ou conversa com CPF ou CNPJ formatado. Respondida na máquina; o texto não sai; não gasta limite |
| Rota simples | Pedido curto e direto, sem esse número. Respondida pelo modelo barato de fora; não gasta limite. "Curto e direto" é padrão do autor |
| Rota forte | Qualquer outra pergunta, inclusive contrato sem número. Respondida por modelo de fora, pago por uso; gasta limite |
| Modelo local, forte e barato | Os três modelos do projeto. O barato é reserva da rota simples |
| Reserva da rota simples | Modelo barato de fora, pago por uso. O julgamento de 29/11 passou a rota simples para esse modelo. Não gasta o limite |
| Turno | Uma pergunta e a sua resposta, com rota, modelo, tokens e custo |
| Token | Unidade de consumo medida e cobrada |
| Limite | Tokens por mês de cada pessoa. Só a rota forte gasta |
| Teto | Tokens por mês de um setor, definidos pelo administrador. Não há teto para a empresa toda |
| Reserva do setor | O que o gestor não distribuiu do teto |
| Bônus | Extra que vale só no mês: da pessoa (gestor, tirado da reserva) ou do setor (administrador sobe o teto) |
| Entrada | A pessoa entra com e-mail e senha. Na demonstração há um atalho que troca de pessoa entre as do elenco |
| Perfil | Administrador, gestor de setor ou colaborador; três e fixos |
| Conversa | Onde fica o texto. Só a pessoa vê e continua as próprias conversas; o gestor do setor lê, e o administrador não |
| Registro | Um por evento: quando, quem, setor, rota, motivo, modelo, tokens e custo. Sem texto. Guarda também entrada recusada, bloqueio por limite e anexo recusado |
| Conjunto | Perguntas fictícias para medir custo e qualidade. Fora da página de uso e dos limites |
| Passagem | Uma execução inteira do conjunto: a 1 toda no modelo forte, a 2 pelo switch |
| Ponto de empate | Tokens por pessoa por mês em que o pago por uso custa o mesmo que a licença. Sem preço de máquina, a conta não divide nada por 200 |
| Economia estimada | Na rota de número, o que os tokens da máquina custariam no forte. Na rota simples, a diferença entre o preço do forte e o do barato. Sempre com a palavra "estimado" |
| Frase de segurança | A única garantia: CPF ou CNPJ formatado fica na máquina. Não cita lei |
| Núcleo e fila | O núcleo não sai; a fila sai na ordem do corte |
| Tag | Versão de 12/12/2026 que a banca avalia |

## **Registro de decisão**

| Data | Decisão | Quem | Estado |
| :---- | :---- | :---- | :---- |
| 25/11/2026 | Construir o recorte menor | Yang Oliveira | Fechada |
| 25/11/2026 | A troca descrita no problema passa a ser o projeto; a comparação de custo é a evidência | Yang Oliveira | Fechada |
| 25/11/2026 | Três perfis fixos; elenco de 8 pessoas em 3 setores | Yang Oliveira | Fechada |
| 25/11/2026 | Três modelos: local, forte e barato de reserva | Yang Oliveira | Fechada |
| 25/11/2026 | A única garantia é a frase de segurança; nada de detectar outros dados sensíveis | Yang Oliveira | Fechada |
| 25/11/2026 | Núcleo e fila; núcleo pronto em 04/12; fila cortada em 09/12; nada novo depois | Yang Oliveira | Datas substituídas em 02/12 |
| 29/11/2026 | A resposta da rota simples dada na máquina não serve. A rota fica no modelo barato de fora e não gasta o limite. Mantida em 30/11 | Yang Oliveira | Fechada |
| 29/11/2026 | Não há máquina da empresa a precificar. A página mostra "custo da máquina não incluído" e o ponto de empate não divide um preço por 200 | Yang Oliveira | Fechada |
| 29/11/2026 | Anexo que não é PDF de texto é recusado no envio. A pessoa vê "Só aceito PDF de texto. Este arquivo não pôde ser lido." O registro guarda "anexo recusado", sem conteúdo | Yang Oliveira | Fechada |
| 02/12/2026 | A interface é refeita por inteiro neste projeto. O chat é individual e privado; o gestor lê as conversas do próprio setor e o administrador não lê nenhuma | Yang Oliveira | Fechada |
| 02/12/2026 | Revisão em 08/12, corte da fila e tag em 12/12, teste e ensaio em 13 e 14/12, banca em 15/12 | Yang Oliveira | Fechada |
| 02/12/2026 | Entram a entrada com senha, o cadastro de pessoas, o painel de indicadores, o simulador de retorno, a pesquisa, a tela de modelos, a página "Como funciona" e as telas de vitrine | Yang Oliveira | Fechada |
| 02/12/2026 | As metas dos indicadores foram fixadas depois da medição de 30/11 | Yang Oliveira | Fechada |
| 02/12/2026 | O repositório é privado, com leitura para a banca até 18/12/2026 | Yang Oliveira | Fechada |
| Sem data | Quem assina cada uma das seis entregas | Yang Oliveira | Aberta |
| Sem data | Regra da rota simples numa frase; padrão adotado: "pedido curto e direto" | Yang Oliveira | Padrão do autor |
| 02/12/2026 | Primeira entrada, sem conversas: a pessoa vê a lista vazia e o campo de pergunta | Yang Oliveira | Fechada |

## **Escopo antigo, que não vale**

O PRD cita como escopo antigo: rota simples no modelo local, skill e MCP na demo e segunda chamada. Skill, MCP e segunda chamada estão em Fora de escopo, e das duas primeiras ficam só as telas de vitrine. Em 02/12 saíram também o histórico compartilhado do setor e o chat de terceiros da primeira versão. A rota simples saiu da máquina em 29/11: responde no modelo barato de fora e não gasta o limite. A rota de número continua na máquina.