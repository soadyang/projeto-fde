# Visão: do switch a uma plataforma corporativa de IA

Escrito em 13/12/2026. É um registro de ideias para o futuro, não um plano: não muda o PRD, o código nem as regras da V1. Nada aqui está medido; o único número provado do produto continua sendo a economia do roteamento (R$ 2,79 contra R$ 1,07 nas mesmas 20 perguntas). Ampliado em 15/12/2026 com a camada 6 e a comparação com as alavancas de custo do mercado. Essa comparação cita números que o repositório já mediu, cada um com a fonte, e nenhuma ideia nova é medida.

As ideias vêm de duas fontes, marcadas em cada item:

- **[visto]**: recurso observado numa plataforma interna de agentes de IA, analisada só pela leitura das telas, sem uso real (a conta estava vazia). O nome e o endereço dela ficam fora deste repositório.
- **[nosso]**: ideia que surgiu da comparação com o switch e não existe na plataforma vista.
- **[pesquisa]**: alavanca de custo citada num levantamento de mercado trazido pelo autor em 14/12/2026. Os percentuais são do levantamento e não foram conferidos em fonte primária.

Nenhum nome de modelo, preço ou texto de tela foi copiado de lá.

## O ponto de partida

O switch nasceu com a governança na frente e os modelos atrás dela:

- a proteção do CPF/CNPJ é uma regra fixa e testável, sem um modelo decidindo;
- cada pessoa tem limite, e cada turno mostra rota, motivo, tokens e custo;
- a economia foi medida no mesmo conjunto de perguntas.

A plataforma vista faz o caminho inverso: é uma fábrica de agentes, com a governança em volta. A visão aqui é crescer em volta do switch, mantendo a regra fixa como primeira camada de tudo.

## Camada 1: o switch como porta única para IA

| # | Ideia | Fonte | Como entraria | Cuidado |
| --- | --- | --- | --- | --- |
| 1.1 | API do switch para outros sistemas, com documentação navegável | [visto] | Qualquer sistema interno chama o switch e recebe rota, limite, registro e proteção. É a ideia de maior potencial: um ponto só de controle de custo e de dado | Chave de API por sistema, emitida pelo administrador, com limite e registro próprios |
| 1.2 | Chaves de API gerenciadas numa tela | [visto] | Tela do administrador para emitir, revogar e ver o uso de cada chave | A chave aparece uma vez só; nunca é exibida de novo |
| 1.3 | Vários provedores, com chave só no servidor (variável de ambiente) | [visto] | O LiteLLM já faz isso; falta a tela do administrador | Só o administrador cadastra provedor |
| 1.4 | Provedor com chave pessoal do usuário | [visto] | Não entra | Fura o limite, o orçamento e a auditoria |
| 1.5 | Proteção de dado além do CPF/CNPJ: outros dados pessoais, saúde, segredo de contrato | [nosso] | Cada tipo detectado leva a uma rota protegida, com regra fixa e teste | Cada tipo novo muda a frase de segurança, que é aprovada à parte |
| 1.6 | Catálogo de modelos com descrição, tamanho de contexto, raciocínio, preço de entrada e saída, selo "novo" e "recomendado" | [visto] | Evolução da tela de modelos, que já mostra modelo, rota e preço | Preço vem da configuração, nunca escrito à mão na tela |
| 1.7 | Cadastro de provedor por tipo (quatro fornecedores, um deles em nuvem corporativa), com nome e chave guardada criptografada | [visto] | Tela do administrador, ligada ao LiteLLM | Ver 1.4 e a seção de segurança |
| 1.8 | Perfil da pessoa: nome editável, e-mail fixo, função, situação da conta, troca de senha, datas de criação e de atualização | [visto] | O perfil daqui mostraria também o setor, o limite do mês e o uso | A pessoa não muda a própria função nem o setor |
| 1.9 | Chave de API pessoal no perfil, com mostrar, copiar e regenerar (a antiga deixa de valer na hora) | [visto] | Chave de cada pessoa para usar a API do switch (1.1) com o próprio limite | Ver a seção de segurança: lá a chave inteira chega ao navegador mesmo escondida |

## Camada 2: assistentes por setor

| # | Ideia | Fonte | Como entraria | Cuidado |
| --- | --- | --- | --- | --- |
| 2.1 | Agente = nome, descrição, modelo, instruções, conhecimento, ferramentas, limite | [visto] | Assistente do jurídico, do RH, do financeiro. A [proposta do modelo pequeno por setor](proposta-slm-por-setor.md) entra aqui | Um setor primeiro, com medição |
| 2.2 | Criação em passos (básico, modelo, comportamento, saída, conhecimento, ferramentas, canal, limites, multimídia), com "passo X de N", anterior e próximo | [visto] | Formulário do administrador para montar um assistente | Usar `Steps` e `Form` do antd |
| 2.3 | Instruções do assistente com modelos prontos e contador de caracteres | [visto] | Campo de instruções com exemplos por setor | Instrução não contorna a regra fixa de proteção |
| 2.4 | Orquestrador: um modelo barato lê a mensagem e escolhe o assistente; o escolhido responde com o próprio modelo | [visto] | Roteamento em duas etapas: primeiro a regra fixa do switch (proteção, limite), depois o modelo escolhe o assistente | A regra fixa sempre decide antes. A frase de segurança depende dela |
| 2.5 | Instruções de roteamento escritas em texto, somadas à descrição de cada assistente | [visto] | O administrador descreve quando cada assistente responde | A descrição do assistente vira parte da regra: revisar como regra |
| 2.6 | Assistente de reserva (fallback) quando nenhum serve, ou erro claro | [visto] | Reserva = a rota simples ou a forte de hoje | Sem reserva silenciosa para fora quando a regra fixa mandou ficar na máquina |
| 2.7 | Mostrar na resposta qual assistente respondeu | [visto] | O chat já mostra rota e motivo; passaria a mostrar o assistente | Já está à frente da plataforma vista |
| 2.8 | Assistente que ajuda a criar recursos: faz perguntas curtas, mostra um plano e só cria depois do OK | [visto] | Ajuda ao administrador para montar assistentes e conexões | Nada é criado sem aprovação explícita |
| 2.9 | Atalhos na tela inicial do assistente: criar, listar recursos, custos, diagnosticar falhas | [visto] | A tela inicial de cada perfil ganha atalhos para o que ele mais faz | Atalho por perfil, não um menu igual para todos |
| 2.10 | Ativar e desativar assistente sem apagar | [visto] | Filtro de ativos e inativos nas listas | Desativar não apaga o registro de uso |
| 2.11 | Avaliação de qualidade por assistente: conjunto de perguntas de teste e nota da pessoa na resposta | [nosso] | Mesmo método do conjunto de medição da V1 | Dado de teste sintético ou anonimizado |
| 2.12 | Modelos prontos de instruções por papel (assistente geral, atendimento, analista de dados, desenvolvedor) | [visto] | Modelos por setor da empresa: jurídico, RH, financeiro | O modelo pronto é revisado pelo setor dono |
| 2.13 | Orquestrador com até dez assistentes ligados, ativo ou inativo | [visto] | Limite de assistentes por roteador, para a escolha não ficar confusa | Número a medir, não copiar |
| 2.14 | Exemplos de instruções de roteamento por cenário, em forma de regras por palavra-chave ("se falar de pagamento, vai para o financeiro") | [visto] | É o mesmo jeito da regra fixa do switch, escrito em texto para o modelo ler | Regra por palavra-chave que muda resultado deveria morar no código, com teste, não no texto do modelo |
| 2.15 | Cada assistente escolhe quais ferramentas e quais servidores MCP pode usar | [visto] | Permissão de ferramenta por assistente | Assistente do RH não usa ferramenta do financeiro |

## Camada 3: conexões com a empresa

| # | Ideia | Fonte | Como entraria | Cuidado |
| --- | --- | --- | --- | --- |
| 3.1 | Cadastro de servidor MCP: nome (vira prefixo das ferramentas), URL, tempo limite, descrição | [visto] | Faz funcionar o cadastro de servidor que a vitrine "Skills e MCP" só mostra | Só servidores aprovados pela TI |
| 3.2 | Autenticação do servidor MCP: nenhuma, token, cabeçalho próprio; cabeçalhos extras só para valor não sensível | [visto] | Segredo guardado no servidor, nunca na tela | Servidor sem autenticação só dentro da rede |
| 3.3 | Botão "testar e descobrir ferramentas" e a escolha de quais liberar | [visto] | O administrador libera ferramenta por ferramenta | Ferramenta que grava ou envia pede confirmação da pessoa no chat |
| 3.4 | Ferramenta própria com parâmetros, tempo limite e botão de teste | [visto] | Base das skills da vitrine "Skills e MCP" | Ver 3.6 |
| 3.5 | Descrição de "quando e para que usar" a ferramenta, com exemplo ruim e bom; modelos prontos (busca, cálculo, envio) | [visto] | Regra de escrita de toda ferramenta e skill | A descrição decide quando o modelo chama: revisar como regra |
| 3.6 | Ferramenta que roda código Python escrito pelo usuário | [visto] | Só com ambiente isolado e aprovação da TI | Risco alto; nunca como recurso aberto |
| 3.7 | Cofre de segredos das ferramentas, com contagem na tela | [visto] | Segredo cadastrado uma vez, usado por nome | Valor nunca volta à tela |
| 3.8 | Seleção em massa para ativar, desativar ou filtrar | [visto] | Listas de ferramentas e conexões | Ação em massa que apaga pede confirmação |
| 3.9 | Base de conhecimento com documentos, PDF e URL | [visto] | Busca nos documentos, filtrada pela permissão de quem pergunta | Hoje o projeto é "sem RAG": muda por decisão |
| 3.10 | Conteúdo da base injetado inteiro no contexto a cada execução | [visto] | Não entra assim | Gasta tokens a cada turno, o contrário do switch. Buscar só o trecho |
| 3.11 | Saída estruturada em JSON | [visto] | Chat preenche formulário, relatório ou chamado | Validar o JSON antes de gravar em outro sistema |
| 3.12 | Guia da ferramenta em quatro passos: a pessoa pergunta, o modelo decide chamar, o código roda, o modelo usa o resultado | [visto] | Texto do "Como funciona" quando houver ferramentas | — |
| 3.13 | Parâmetros da ferramenta com atalhos prontos e "detectar do código"; exemplo completo de um parâmetro (nome, tipo, descrição, obrigatório, valor padrão) | [visto] | Formulário de ferramenta do administrador | — |
| 3.14 | Editor de código com atalhos de teclado e tela cheia, e uma lista fechada de módulos permitidos | [visto] | A lista fechada é um controle de segurança que vale copiar, se 3.6 um dia entrar | Lista fechada não substitui o ambiente isolado |
| 3.15 | Exemplos prontos de ferramenta: buscar dados, enviar dados, usar segredo, calcular, buscar na web | [visto] | Catálogo inicial de skills da empresa | — |
| 3.16 | Ferramentas que geram arquivo: planilha, PDF, documento de texto, imagem | [visto] | Skill corporativa "gerar o relatório no modelo da empresa", que já é exemplo da vitrine de Skills | O arquivo gerado conta no registro |
| 3.17 | Ajudante que escreve o pedido para outro modelo gerar o código da ferramenta | [visto] | Ajuda ao administrador | O código gerado passa pela mesma revisão de qualquer código |
| 3.18 | Segredos da ferramenta escolhidos numa lista, com "detectar do código" | [visto] | Ligação entre ferramenta e cofre (3.7) | — |
| 3.19 | Base de conhecimento criada só com nome e descrição; o conteúdo entra depois | [visto] | Criação em duas etapas | — |

## Camada 4: canais

| # | Ideia | Fonte | Como entraria | Cuidado |
| --- | --- | --- | --- | --- |
| 4.1 | Chat público, sem login | [visto] | Não entra assim. Vira chat embutido na intranet ou na ferramenta de mensagens, com login único (SSO) | Sem pessoa identificada não há limite, registro nem responsável |
| 4.2 | Multimídia: áudio e imagem, com aba própria nos logs | [visto] | Rota e custo próprios para cada tipo | Imagem pode trazer dado pessoal; a regra fixa precisa olhar o anexo |
| 4.3 | Login único (SSO) funcionando | [nosso] | Hoje é só o botão da vitrine da entrada | Integração feita pela TI |
| 4.4 | Mídia convertida em texto antes de chegar ao assistente: áudio transcrito, imagem descrita, cada um com modelo e preço próprios; formatos aceitos e limite de tamanho; imagem reduzida antes de enviar | [visto] | Transcrição e descrição feitas na máquina, para a regra do CPF/CNPJ olhar o texto que saiu da mídia | Lá a conversão só aceita um fornecedor de fora: o áudio sai da empresa antes de qualquer regra |

## Camada 5: gestão

| # | Ideia | Fonte | Como entraria | Cuidado |
| --- | --- | --- | --- | --- |
| 5.1 | Painel com cartões de assistentes ativos, execuções e taxa de sucesso, custo e tokens, provedores configurados | [visto] | Painel do gestor e do administrador | Cada número bate com a página de uso e o registro |
| 5.2 | Gráficos dos últimos 7 dias: execuções (total e sucesso) e custo | [visto] | A página de uso já tem o uso no tempo; somar sucesso e falha | `@ant-design/charts`, tema do projeto |
| 5.3 | Ranking de assistentes por execuções; execuções recentes | [visto] | Ranking por assistente e por setor | Sem ranking de pessoa visível para colega |
| 5.4 | Estado das execuções: concluídas, falhas, em execução, pendentes | [visto] | Painel de saúde do switch | Falha mostra o motivo, não o texto da conversa |
| 5.5 | Logs com abas: visão geral, execuções, ferramentas, sessões, orquestrador, multimídia; total, sucesso, falha, duração média | [visto] | O registro ganha tempo de resposta e falha por rota | O registro continua sem o texto da conversa |
| 5.6 | Diagnóstico de falhas: investigar execução e ferramenta com erro | [visto] | Tela do administrador a partir do registro | Idem |
| 5.7 | Limite de gasto mensal por assistente | [visto] | Orçamento em camadas: pessoa, setor e assistente. Soma ao limite por pessoa, não substitui | A regra do limite da V1 não se reabre na V1 |
| 5.8 | Cobrança do custo por setor (chargeback) e alerta antes de estourar | [nosso] | Relatório mensal por setor | Custo da máquina incluído quando houver máquina da empresa |
| 5.9 | Compartilhamento com níveis: leitura (ver e usar), edição, dono (inclui apagar); "compartilhei" e "compartilhados comigo" | [visto] | Permissão por papel sobre assistente e conexão | Dono é quem responde pelo recurso |
| 5.10 | Retenção e auditoria do registro para a área de privacidade | [nosso] | Prazo de guarda e exportação do registro | Definido com o jurídico e a TI |
| 5.11 | Tabela de execuções: assistente, situação, tokens, custo, duração, data | [visto] | O registro daqui já tem rota, tokens e custo; somar duração e situação | Sem texto da conversa |
| 5.12 | Tabela de chamadas de ferramenta: ferramenta, assistente, situação, duração | [visto] | Registro das ferramentas, quando existirem | Sem os parâmetros enviados, que podem ter dado pessoal |
| 5.13 | Sessões: identificador, assistente, número de mensagens, origem (chat, API, público), última atualização | [visto] | A origem do turno (chat, API, intranet) passa a ser uma coluna do registro | — |
| 5.14 | Logs do roteador com o **custo do roteamento separado** do custo da resposta, e a **razão** de cada escolha | [visto] | O switch já grava o motivo. Mostrar que o roteamento por regra custa zero é um argumento forte a favor dele | — |
| 5.15 | Logs de mídia: conversões de áudio e imagem, modelo, duração, custo | [visto] | Junto com 4.4 | — |

## Camada 6: fluxo de desenvolvimento com IA

Ideia do autor, de 14/12/2026. Hoje cada pessoa monta o próprio projeto com IA na própria máquina, sem contexto da empresa, sem padrão, sem teste e sem ninguém ver: é IA fora da governança (shadow AI). A plataforma ofereceria um caminho oficial, com etapas, para a pessoa criar com liberdade e a empresa ver o que é feito. O ganho é de velocidade, de acesso e de padrão, e ele não aparece no ROI de licença e token medido na V1.

| # | Ideia | Fonte | Como entraria | Cuidado |
| --- | --- | --- | --- | --- |
| 6.1 | Um fluxo em etapas: ideia, especificação, plano, tarefas, código e avaliação, com aprovação entre elas | [nosso] | Tela de projeto com as etapas numa trilha. Cada etapa deixa um documento: o pedido, a especificação, o plano e a revisão | Etapa pulada fica visível. Nada chega ao código sem plano aprovado, nem sai sem avaliação |
| 6.2 | Um agente por etapa: descoberta, especificação, plano, código, revisão e avaliação | [nosso] | Cada agente chama o modelo pelo switch, então rota, limite e registro valem para ele | Quem revisa não é quem escreveu o código |
| 6.3 | Contexto e padrão da empresa já carregados: regras, segurança e testes | [nosso] | O projeto nasce com o padrão da empresa, não do zero | O padrão é mantido pela TI, não pela pessoa |
| 6.4 | Painel do fluxo: projetos por etapa, tempo em cada etapa e custo por projeto | [nosso] | Junto da gestão (5.x) | O custo do projeto sai do registro, como o do chat |

Este repositório foi construído assim: PRD, plano aprovado, fatias com commit, revisão por um agente novo e painel de evals. Ele serve de exemplo do fluxo, não de prova de ganho.

## Alavancas de custo do mercado, comparadas ao switch

Um levantamento trazido pelo autor em 14/12/2026 lista as alavancas que grandes empresas usam para cortar o gasto com modelos de linguagem. Os percentuais da segunda coluna são do levantamento, não medidas deste projeto. Os da terceira coluna são do repositório.

| Alavanca | O que o levantamento diz | No switch hoje | Próximo passo |
| --- | --- | --- | --- |
| Roteamento de modelos | Um classificador manda o simples para modelo barato; corta de 40% a 80% da fatura | Regra fixa de três rotas, sem classificador. No conjunto medido, US$ 0,492972 todo no forte contra US$ 0,188126 pelo switch (PRD), ou seja, 61,8% a menos pela conta 1 − 0,188126/0,492972, em cerca de 20 perguntas fictícias | Um classificador, se entrar, vem depois da regra do CPF e do CNPJ, nunca antes. A falha do E36 (a regra mede o tamanho da pergunta, não o trabalho) é o ponto de partida para afinar a rota simples |
| Controle de saída e de contexto | A saída custa de 3 a 5 vezes a entrada; limitar resposta e enxugar o contexto | Sem `max_tokens` na chamada, e o histórico inteiro da conversa vai a cada turno. No forte a saída custa 5 vezes a entrada; no barato, 6 vezes | `max_tokens` por rota e corte ou resumo do histórico em conversa longa |
| Prompt caching | De 75% a 90% de desconto na entrada repetida | Não usa. Não há instrução fixa longa, e o turno médio é de 827 tokens | Passa a valer com os assistentes por setor (2.1), que têm instruções longas |
| Cache semântico | Pergunta parecida recebe a resposta guardada, sem chamar o modelo | Não usa | Não entra entre pessoas: o chat é individual, e a resposta de uma pessoa chegaria a outra |
| Processamento em lote | 50% de desconto para entrega em até 24 horas | Não se aplica: o chat responde na hora | Serve à API do switch (1.1), quando um sistema mandar tarefas em lote |
| Modelo aberto em máquina própria | Controle do dado e custo previsível, mas só compensa em escala | A rota de número roda o `qwen2.5:7b` na máquina para proteger o dado, não para economizar. Medido em 14/12/2026 no notebook da demo (`medicoes/capacidade-20261214.json`): cerca de 15 tokens por segundo somados, mediana de 84 s com 10 pedidos ao mesmo tempo | O custo da máquina entra na conta quando houver máquina da empresa ([pesquisa do custo da máquina](pesquisa-custo-maquina.md)) |
| Avaliação contínua | Baterias de evals garantem que a economia não derruba a qualidade | Painel de evals da rota: 31 de 41 casos na rota esperada (75,6%). A qualidade da rota simples foi julgada pelo autor, uma vez (AD-015 do `.specs/STATE.md`) | Eval de qualidade da resposta, rodado a cada troca de modelo ou de regra |
| Gateway de IA | Todo o tráfego passa por um gateway | LiteLLM na frente dos três modelos. Limite, uso e registro ficam no switch, numa camada testada | — |
| Chave e cobrança por centro de custo | Cada área com a sua chave e a sua fatura | Teto por setor, limite por pessoa e custo por setor na página de uso | Cobrança por setor (5.8) e chave por sistema (1.1, 1.2) |
| Orçamento e disjuntor | Limite diário e mensal, com bloqueio em pico anômalo | Limite mensal na rota forte, com aviso em 80% e bloqueio em 100% | Limite por hora, por pessoa e por chave, para conter um laço ou um abuso antes do fim do mês |
| Custo por resultado | Gasto de IA contra o ganho da operação | Custo por turno, custo por pessoa e ponto de empate | Custo por tarefa resolvida, quando houver uso real |
| Troca de assento por uso | Portal interno pago por uso no lugar da licença por pessoa | É a tese do projeto | — |
| Contrato de nuvem já negociado | Abater o gasto com IA do compromisso anual de nuvem | Chave direta do provedor | Decisão comercial da empresa, com a TI |

## Lições de segurança da leitura

Duas coisas aconteceram durante a leitura, só olhando, e viram regra para quando estas telas forem construídas aqui:

- **Segredo escondido na tela, mas inteiro no navegador.** No perfil, a chave de API aparece mascarada, mas o valor completo vem no código da página, com um botão "mostrar". Aqui, a chave só é mostrada inteira uma vez, na criação. Depois, o servidor manda só o final dela, e quem perdeu a chave gera outra.
- **O navegador preenche login salvo em campo de segredo.** Na janela de segredos, o navegador encheu os campos "chave" e "valor" com o e-mail e a senha guardados. Se a pessoa clicasse em "adicionar", a senha dela viraria um segredo da ferramenta. Aqui, todo campo de segredo desliga o preenchimento automático e não usa o tipo de campo de senha de login.
- **Link que leva a erro.** O atalho "documentação da API" leva a uma página inexistente. Na vitrine daqui, o que é "Em breve" não é link.

## O que não foi visto

Ficou de fora, de propósito ou por limite: a tela de chaves de API, que poderia expor segredo, assim como o perfil expôs; a conversa com o assistente da tela inicial, porque mandar mensagem gera uso na conta; a janela de compartilhar conta; e o guia rápido do formulário de MCP. Nada foi preenchido, criado ou salvo.

## Padrões de tela que valem já

Vistos lá e úteis em qualquer tela nova daqui:

- Lista com busca, filtro de ativo e inativo, contagem ("N encontrados") e vazio que explica o que é e oferece o primeiro passo. **[visto]**
- Guia rápido recolhível no topo de cada formulário ("O que é?"). **[visto]**
- Trilha de navegação (início / seção / novo). **[visto]**
- Aviso fixo sob o campo do chat: "nada é criado sem a sua aprovação". **[visto]**
- Diferença do que não se copia: lá os ícones são emoji; aqui ícone só de `@ant-design/icons`.

## A vitrine dentro do produto

A V1 já usa vitrine em três lugares: o grupo "Para onde o produto cresce", os controles "Em breve" da tela de modelos e os botões de SSO e Google na entrada. A ideia é usar o mesmo recurso para mostrar o tamanho do crescimento, sem nada funcionar.

Duas formas possíveis:

1. **Uma tela "Para onde o produto cresce"**, com as cinco camadas deste documento em cartões, cada um marcado "Em breve" e com dois ou três exemplos. Uma tela, um item de menu.
2. **Uma vitrine por camada**, como Skills e MCP hoje: "Assistentes por setor", "API do switch", "Orçamento por setor". Mais itens de menu, mais telas.

A primeira é mais barata e não enche o menu. Em 13/12/2026 o PRD ficou com a segunda: cinco vitrines com dados de exemplo no grupo "Para onde o produto cresce" ("API do switch", "Assistentes por setor", "Skills e MCP", "Canais" e "Gestão da plataforma"), feitas por uma rodada do `tlc-spec-lean`.

## Ordem sugerida

1. API do switch (1.1, 1.2) e proteção de dado ampliada (1.5): amplia o que já funciona.
2. Assistentes por setor com roteamento em duas etapas (2.1 a 2.7): um setor primeiro, medido.
3. Conexões MCP e ferramentas (3.1 a 3.8): faz funcionar o que a vitrine "Skills e MCP" mostra.
4. Gestão completa (5.x).
5. Conhecimento com busca (3.9), canais novos e multimídia (4.x).
6. Fluxo de desenvolvimento com IA (6.x): depende da API do switch (1.1) e dos assistentes (2.x).

Cada etapa começa por uma alteração do PRD com `tlc-prd` e segue com `tlc-spec-lean`.

## O que não entra, nem na versão grande

- Chave de API pessoal do usuário (1.4).
- Chat sem login (4.1 como foi visto).
- Código de usuário rodando sem isolamento e sem a TI (3.6).
- Base inteira injetada no contexto a cada turno (3.10).
- Cache semântico entre pessoas: a resposta de uma conversa privada chegaria a outra pessoa.
- Hospedagem fora do ambiente da organização.
