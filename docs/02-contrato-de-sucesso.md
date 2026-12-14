# 02 · Contrato de sucesso

Chat corporativo com switch. Autor: Yang Oliveira. Versão de 13/12/2026, no recorte fechado em 25/11/2026 e atualizado em 02/12/2026. Valores em real usam a cotação de R$ 5,6696 por dólar (USD/BRL de fechamento em 09/12/2026, Investing.com).

O projeto prova, na banca de 15/12/2026, até que uso por pessoa a troca de licenças por chat com switch custa o mesmo que a licença, e que a empresa vê, limita e confere esse uso. A conta do retorno está no [relatório de impacto](05-relatorio-de-impacto.md), com cada premissa escrita como hipótese; a empresa é fictícia, e a economia dos 200 colaboradores não é resultado medido.

| Campo | Valor |
| --- | --- |
| Projeto | Chat corporativo com switch |
| Cliente | Empresa fictícia de 200 colaboradores |
| Dono do processo | O Administrador da empresa fictícia, como papel: responde pelo custo de TI e opera o produto depois da implantação |
| FDE responsável | Yang Oliveira |
| Data e versão | 01/12/2026, versão 1. Revisto em 02/12/2026 e em 10/12/2026 |

## O que combinamos

| Campo | Valor |
| --- | --- |
| Problema | Uma empresa troca licenças individuais de IA por um chat interno pago por uso, mais um modelo local na rota de número. O custo que a banca compara é o das duas passagens. A demonstração não tem máquina da empresa: a rota de número roda no computador do autor. A faixa de preço de um servidor para essa rota, e o efeito dela no ROI, estão no [relatório de impacto](05-relatorio-de-impacto.md) e a pesquisa em [`docs/pesquisa-custo-maquina.md`](pesquisa-custo-maquina.md). A banca vê até que uso por pessoa o pago por uso custa o mesmo que a licença, e que a empresa consegue ver, limitar e conferir esse uso. |
| Usuários | Colaborador: tem o próprio chat, com conversas que só ele continua, e vê o próprio consumo, o próprio limite e o próprio custo. Cada conversa fica no setor em que nasceu: depois de mudar de setor ou de perfil, a pessoa lê as antigas sem perguntar nelas. Gestor de setor: vê e limita o próprio setor, pergunta no próprio chat e lê, sem perguntar nelas, as conversas que nasceram no setor dele escritas por colaborador. Administrador (time de tecnologia): vê a empresa toda, não tem setor, não pergunta e não lê conversa. Elenco: 8 pessoas em 3 setores; o RH fica sem uso. |
| Linha de base | Licença individual de R$ 113 a 170 (US$ 20 a 30) por usuário por mês: preço de tabela, não retorno medido. Passagem 1, tudo no modelo forte, medição de 30/11/2026: R$ 2,79 (US$ 0,492972). Passagem 2, pelo switch: R$ 1,07 (US$ 0,188126). A demonstração não tem máquina da empresa; a faixa de preço de um servidor para a rota de número, com o efeito no ROI, está no [relatório de impacto](05-relatorio-de-impacto.md) e a pesquisa em [`docs/pesquisa-custo-maquina.md`](pesquisa-custo-maquina.md). |
| Métrica e meta | Ver a tabela de métricas abaixo. Prazo: a tag `v1.0`, que o autor cria antes da banca de 15/12/2026. |
| Critério de aceite | Na banca, sobre a tag `v1.0`, aparecem lado a lado: o custo do conjunto todo no modelo forte e o custo do mesmo conjunto pelo switch; o ponto de empate; o julgamento de qualidade da rota simples. Na demonstração, colaborador, gestor e administrador aparecem cada um no seu estado de uso e de limite, uma pergunta de cada rota é respondida de ponta a ponta, e o painel mostra cada indicador com baseline, meta e valor medido. |
| Fora de escopo | Excel, nota fiscal como arquivo próprio e PDF escaneado (só PDF de texto entra). Skill e MCP funcionando no chat (ficam só as cinco vitrines do grupo "Para onde o produto cresce", com dados de exemplo), memória entre conversas, matriz de permissões e segunda chamada. Histórico compartilhado do setor, administrador lendo conversas, troca de fornecedor pela tela e modelo por pessoa. Prova de LGPD, memória ou precisão pelo modelo local. Detecção de outros dados sensíveis e marca de sigiloso feita pelo colaborador. Teto para a empresa toda, pedido de bônus no produto, texto da conversa no registro. Projeção de economia para os 200 colaboradores como resultado medido. |
| Dados e acessos | Rota de número no computador pessoal do autor. Modelo forte e modelo barato de fora, pagos por uso. Conjunto de perguntas fictícias. Elenco de 8 pessoas. A página de uso mostra "custo da máquina não incluído". |
| Riscos conhecidos | A demonstração não tem máquina da empresa, e o ponto de empate não fabrica esse custo. Pelo relatório de impacto e por `docs/pesquisa-custo-maquina.md`, um servidor com GPU ligado o mês inteiro custa de R$ 1.279,91 (US$ 225,75) a R$ 7.077,36 (US$ 1.248,30) por mês, hipótese. Com uma T4 reservada por 1 ano no Brasil a R$ 2.183,76 (US$ 385,17) por mês, o ROI do cenário base cai de 50,5% para 12,7% e o payback vai do 6º para o 9º mês, se uma T4 bastar. A frase de segurança cobre só CPF e CNPJ formatados. Só o autor mantém o sistema hoje. |

## Métricas

As metas de custo do conjunto, custo por turno, custo por pessoa, rotas certas e pessoas ativas foram fixadas em 02/12/2026, depois da medição de 30/11, e o painel do produto diz isso. O medido do uso vem do uso de preparação de 09/12/2026.

Os cinco indicadores do README são o custo do conjunto pelo switch, o custo por pessoa no mês, as rotas certas nos casos de avaliação, as pessoas ativas no mês e os turnos com CPF ou CNPJ formatado respondidos fora. O custo por turno continua nesta tabela como apoio do custo do conjunto: é a mesma medição, dividida pelos turnos.

| Tipo | Métrica | Linha de base | Meta | Medido | Fonte |
| --- | --- | --- | --- | --- | --- |
| Norte | Ponto de empate: tokens por pessoa por mês em que o pago por uso custa o mesmo que a licença | Licença de US$ 20 a 30 (tabela) | Faixa medida, sem afirmar economia | 1.054.137 a 1.581.205 tokens por pessoa no mês, todo o uso na rota forte | Medição de 30/11 |
| Entrada | Custo do conjunto, passagem 1 contra passagem 2 | R$ 2,79 (US$ 0,492972) | Até a metade, R$ 1,40 (US$ 0,246486) | R$ 1,07 (US$ 0,188126) | Medição de 30/11 |
| Entrada | Custo por turno, apoio do custo do conjunto | R$ 0,1395 (US$ 0,0246), o conjunto no modelo forte | Até R$ 0,0697 (US$ 0,0123) | R$ 0,0533 (US$ 0,0094) | Medição de 30/11 |
| Entrada | Custo por pessoa no mês | Licença de US$ 20 a 30 (tabela) | Até R$ 57 (US$ 10) | R$ 0,51 (US$ 0,089742), a pessoa mais cara | Uso de preparação de 09/12 |
| Entrada | Rotas certas nos casos de avaliação | Os casos ainda não tinham rodado por inteiro | 90% na rota esperada, e todos os casos com CPF ou CNPJ formatado na rota de número | 31 de 35 (88,6%); 10 de 10 de número; 13 de 35 casos vindos de falha observada | [Painel de evals](04-painel-de-evals.md) |
| Entrada | Pessoas ativas no mês | Zero, porque o chat novo ainda não tinha sido usado | Seis das sete pessoas que têm chat | 6 de 7 | Uso de preparação de 09/12 |
| Norte | Ponto de empate nas outras misturas | Licença de US$ 20 a 30 (tabela) | Faixa medida, sem afirmar economia | Escolha do autor: 1.759.140 a 2.638.710 tokens por pessoa no mês, cerca de 2.126 a 3.189 turnos. Tudo na rota simples: 13.616.747 a 20.425.121, cerca de 16.458 a 24.687 turnos | Medição de 30/11 |
| Entrada | Passagem 2 por rota | Tudo no modelo forte | Registrar o que a medição mostrou | Número: 6 turnos, 2536 tokens, R$ 0,00. Simples: 6 turnos, 4228 tokens, R$ 0,0352 (US$ 0,00621). Forte: 8 turnos, 9783 tokens, R$ 1,0314 (US$ 0,181916) | Medição de 30/11 |
| Entrada | Turnos da passagem 2 respondidos na máquina, só a rota de número | Nenhum, com tudo no modelo forte | Registrar o que a medição mostrou | 6 de 20 turnos, 2536 tokens, R$ 0,00 | Medição de 30/11 |
| Proteção | Qualidade da rota simples, com a passagem 1 como referência | A resposta na máquina não serve | A rota simples fica no modelo barato e não gasta o limite | Mantida em 30/11 | Julgamento do autor |
| Proteção | Turnos com CPF ou CNPJ formatado respondidos por modelo de fora | Sem medida antes do switch | Nenhum | 0 de 4 no uso de preparação; 0 de 6 na medição | Registro e painel |
| Proteção | Limites e bônus somados passam do teto | Sem medida antes do switch | Nunca | Nunca: o switch recusa a distribuição acima do teto | Testes da suíte e tela "Limites" |

## Uso de preparação de 09/12/2026

O chat novo foi usado pela tela, com os modelos de verdade, em nome do elenco. Nenhum número foi digitado no banco. Os números desta página vêm desse banco medido; o banco do produto de exemplo é outro, fictício, e nenhum número dele entra aqui. Empresa: 19.390 tokens, R$ 1,32 (US$ 0,233138), 17 turnos (número 4, simples 6, forte 7), 2 bloqueios por limite, 1 anexo recusado; 6 de 7 pessoas ativas. Os seis estados que a demonstração precisa:

| Estado | Quem | Leitura |
| --- | --- | --- |
| Bloqueada na rota forte | Carla Nunes | 2.312 de 1.500 (154%) |
| Acima de 80% | Bruno Dias | 5.405 de 6.200 (87%), depois do ajuste do limite pela gestora |
| Sem limite definido | Diego Paz | a rota forte não responde |
| Em dia | Ana Lima, Helena Prado, Igor Bastos | 9%, 14% e 28% do limite |
| Setor com teto e sem uso | RH | teto de 10.000 tokens, nenhum turno |
| Tetos | Financeiro 40.000, Jurídico 12.000, RH 10.000 | definidos pelo administrador na tela |

## Regra de corte

O núcleo não sai: o chat novo respondendo nas três rotas, com a rota, o contador, o aviso e o bloqueio; a distribuição de limite pelo gestor e o teto pelo administrador; as duas passagens medidas; o ponto de empate; a frase de segurança; a página de uso do administrador com tokens e custo por pessoa e por setor; o painel de indicadores. O corte é no dia da tag `v1.0`, que o autor cria quando avisar. Nesse dia sai, na ordem, cada item que não funcione para quem ele serve. Primeiro a fila de 10/12/2026, do primeiro ao último a sair: o envio de imagem do avatar; a troca de perfil e de setor pelo administrador, com a regra das conversas; o ranking por rota e motivo; o gráfico do registro; as séries no tempo e o produto com dados de exemplo; o atalho "Trocar de pessoa" só para o administrador, voltando a valer para todos; a cor do avatar e a edição do nome; o cargo e a marca "primeiro acesso pendente"; os botões de vitrine da entrada e da tela de modelos. Depois, a fila anterior: telas de vitrine; tela de modelos; página "Como funciona"; pesquisa; cadastro de pessoas; entrada com senha; tela inicial do colaborador e do gestor; simulador de retorno; bônus; registro em tela própria; leitura das conversas pelo gestor; economia estimada na página de uso. Nada entra depois da tag. Quem decide: Yang Oliveira.

## Acompanhamento da meta

| Data | Métrica medida | Valor | Meta | Comentário |
| --- | --- | --- | --- | --- |
| 29/11/2026 | Valor mensal da máquina, com fonte | Sem máquina da empresa | Página com "custo da máquina não incluído" | Fechado. O ponto de empate não fabrica esse custo |
| 30/11/2026 | Julgamento de qualidade da rota simples | Não serve na máquina | Rota simples no modelo barato, sem gastar o limite | Fechado |
| 08/12/2026 | Chat novo respondendo nas três rotas | Responde desde 03/12/2026 | Responde | A fila inteira ficou; nada saiu em 08/12 |
| 09/12/2026 | Uso de preparação | 17 turnos nas três rotas, os seis estados da demonstração | Estados da jornada do PRD | Feito pela tela, com os modelos de verdade |
| No dia da tag | Itens da fila funcionando e tag publicada | Registrado no [CHANGELOG](../CHANGELOG.md), na entrada `v1.0` | Cada item funcionando para quem serve | O que falhar vai para Fora de escopo, com o motivo |

## Assinaturas

O Administrador é papel da empresa fictícia; quem assina pelo projeto é o autor.

| Dono do processo | FDE responsável | Equipe |
| --- | --- | --- |
| Administrador (papel), representado pelo autor | Yang Oliveira | Yang Oliveira |
