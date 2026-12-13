# Visão: do switch a uma plataforma corporativa de IA

Escrito em 13/12/2026. É um registro de ideias para o futuro, não um plano: não muda o PRD, o código nem as regras da V1. Nada aqui está medido; o único número provado do produto continua sendo a economia do roteamento (R$ 2,79 contra R$ 1,07 nas mesmas 20 perguntas).

As ideias vêm de duas fontes, marcadas em cada item:

- **[visto]**: recurso observado numa plataforma interna de agentes de IA, analisada só pela leitura das telas, sem uso real (a conta estava vazia). O nome e o endereço dela ficam fora deste repositório.
- **[nosso]**: ideia que surgiu da comparação com o switch e não existe na plataforma vista.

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

## Camada 3: conexões com a empresa

| # | Ideia | Fonte | Como entraria | Cuidado |
| --- | --- | --- | --- | --- |
| 3.1 | Cadastro de servidor MCP: nome (vira prefixo das ferramentas), URL, tempo limite, descrição | [visto] | Tira o "MCP corporativo" do "Em breve" | Só servidores aprovados pela TI |
| 3.2 | Autenticação do servidor MCP: nenhuma, token, cabeçalho próprio; cabeçalhos extras só para valor não sensível | [visto] | Segredo guardado no servidor, nunca na tela | Servidor sem autenticação só dentro da rede |
| 3.3 | Botão "testar e descobrir ferramentas" e a escolha de quais liberar | [visto] | O administrador libera ferramenta por ferramenta | Ferramenta que grava ou envia pede confirmação da pessoa no chat |
| 3.4 | Ferramenta própria com parâmetros, tempo limite e botão de teste | [visto] | Base das "Skills corporativas" | Ver 3.6 |
| 3.5 | Descrição de "quando e para que usar" a ferramenta, com exemplo ruim e bom; modelos prontos (busca, cálculo, envio) | [visto] | Regra de escrita de toda ferramenta e skill | A descrição decide quando o modelo chama: revisar como regra |
| 3.6 | Ferramenta que roda código Python escrito pelo usuário | [visto] | Só com ambiente isolado e aprovação da TI | Risco alto; nunca como recurso aberto |
| 3.7 | Cofre de segredos das ferramentas, com contagem na tela | [visto] | Segredo cadastrado uma vez, usado por nome | Valor nunca volta à tela |
| 3.8 | Seleção em massa para ativar, desativar ou filtrar | [visto] | Listas de ferramentas e conexões | Ação em massa que apaga pede confirmação |
| 3.9 | Base de conhecimento com documentos, PDF e URL | [visto] | Busca nos documentos, filtrada pela permissão de quem pergunta | Hoje o projeto é "sem RAG": muda por decisão |
| 3.10 | Conteúdo da base injetado inteiro no contexto a cada execução | [visto] | Não entra assim | Gasta tokens a cada turno, o contrário do switch. Buscar só o trecho |
| 3.11 | Saída estruturada em JSON | [visto] | Chat preenche formulário, relatório ou chamado | Validar o JSON antes de gravar em outro sistema |

## Camada 4: canais

| # | Ideia | Fonte | Como entraria | Cuidado |
| --- | --- | --- | --- | --- |
| 4.1 | Chat público, sem login | [visto] | Não entra assim. Vira chat embutido na intranet ou na ferramenta de mensagens, com login único (SSO) | Sem pessoa identificada não há limite, registro nem responsável |
| 4.2 | Multimídia: áudio e imagem, com aba própria nos logs | [visto] | Rota e custo próprios para cada tipo | Imagem pode trazer dado pessoal; a regra fixa precisa olhar o anexo |
| 4.3 | Login único (SSO) funcionando | [nosso] | Hoje é só o botão da vitrine da entrada | Integração feita pela TI |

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

## Padrões de tela que valem já

Vistos lá e úteis em qualquer tela nova daqui:

- Lista com busca, filtro de ativo e inativo, contagem ("N encontrados") e vazio que explica o que é e oferece o primeiro passo. **[visto]**
- Guia rápido recolhível no topo de cada formulário ("O que é?"). **[visto]**
- Trilha de navegação (início / seção / novo). **[visto]**
- Aviso fixo sob o campo do chat: "nada é criado sem a sua aprovação". **[visto]**
- Diferença do que não se copia: lá os ícones são emoji; aqui ícone só de `@ant-design/icons`.

## A vitrine dentro do produto

A V1 já usa vitrine em três lugares: Skills e MCP corporativos, os controles "Em breve" da tela de modelos e os botões de SSO e Google na entrada. A ideia é usar o mesmo recurso para mostrar o tamanho do crescimento, sem nada funcionar.

Duas formas possíveis:

1. **Uma tela "Para onde o produto cresce"**, com as cinco camadas deste documento em cartões, cada um marcado "Em breve" e com dois ou três exemplos. Uma tela, um item de menu.
2. **Uma vitrine por camada**, como Skills e MCP hoje: "Assistentes por setor", "API do switch", "Orçamento por setor". Mais itens de menu, mais telas.

A primeira é mais barata e não enche o menu. Qualquer das duas muda o PRD (hoje ele fixa dois itens de vitrine, PRD:48) e passa por `tlc-prd` e por uma rodada do `tlc-spec-lean`, como a vitrine de Skills e MCP passou.

## Ordem sugerida

1. API do switch (1.1, 1.2) e proteção de dado ampliada (1.5): amplia o que já funciona.
2. Assistentes por setor com roteamento em duas etapas (2.1 a 2.7): um setor primeiro, medido.
3. Conexões MCP e ferramentas (3.1 a 3.8): tira a vitrine do "Em breve".
4. Gestão completa (5.x).
5. Conhecimento com busca (3.9), canais novos e multimídia (4.x).

Cada etapa começa por uma alteração do PRD com `tlc-prd` e segue com `tlc-spec-lean`.

## O que não entra, nem na versão grande

- Chave de API pessoal do usuário (1.4).
- Chat sem login (4.1 como foi visto).
- Código de usuário rodando sem isolamento e sem a TI (3.6).
- Base inteira injetada no contexto a cada turno (3.10).
- Hospedagem fora do ambiente da organização.
