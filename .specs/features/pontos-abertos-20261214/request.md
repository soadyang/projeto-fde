# Pedido

Em 14/12/2026, numa sessão do Opus 5.5, depois do fechamento da rodada `revisao-3-8-10` (STATE, itens 133 a 136), o autor perguntou "aqui finalizamos entao?". A resposta listou três pontos abertos, e o autor pediu:

> vamos resolver esses 3 pontos.

Os três pontos, como foram ditos ao autor nessa resposta:

1. As telas do 8000 e do 8001 não foram usadas no navegador depois da imagem nova, porque a entrada pede a senha do `.env`, que o agente não lê. Faltava passar por Uso, Registros, Indicadores, a lista de conversas e a entrada nova.
2. O Registros de um mês passado inteiro: a API sozinha leva de 1,67 a 1,80 s no 8001 (4,5 MB de JSON) e, com o desenho da tela, deve passar de 2 s. O critério da rodada `revisao-3-8-10` cobria só o mês corrente.
3. Os pontos de produto da revisão da rodada `revisao-3-8-10` (`.specs/features/revisao-3-8-10/review.md`): no exemplo, uma conversa pula de assunto, porque cada turno é sorteado à parte; a saída do modelo forte tem uns 1.095 tokens por turno, contra "uns 800" do pedido daquela rodada.

## Decisões do autor

(Respostas às perguntas feitas antes do plano, nas palavras do autor.)

- Telas do 8000 e do 8001 no navegador, com a senha do `.env`: "Você entra, eu sigo (Recomendado)". O agente abre o navegador do Playwright na entrada, o autor digita a senha na janela, o agente usa as telas dali em diante. A senha não passa pelo chat nem por arquivo.
- Registros de um mês passado inteiro: "Paginar no servidor (Recomendado)". A API devolve uma página de linhas por vez e os totais do mês à parte; a tabela pede a próxima página; os totais de Uso, Registros e Indicadores continuam batendo.
- Conversa que pula de assunto: "Um assunto por conversa (Recomendado)". Cada conversa escolhe um tema do setor e segue com perguntas de continuação desse tema; o volume e as rotas continuam nas faixas.
- Saída do modelo forte: "Baixar para uns 800 (Recomendado)". A saída forte fica perto de 800 tokens; o plano ajusta volume ou entrada para o custo do mês ficar na faixa de US$ 100 a 250.
