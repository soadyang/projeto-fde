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

## Pedido do plano

Em 14/12/2026, numa sessão do Fable 5.2, o autor pediu o plano com este texto:

> Leia CLAUDE.md, .specs/STATE.md (itens 133 a 136 e AD-102, AD-103) e
> .specs/features/pontos-abertos-20261214/request.md, que já tem o pedido e as
> quatro decisões do autor. Leia também .specs/features/revisao-3-8-10/plan.md
> e review.md, que são a origem dos pontos.
>
> Escreva o plan.md desta rodada com tlc-spec-lean, na branch vitrine-camadas.
> O plano tem de cobrir:
> - Registros paginado no servidor: forma do pedido e da resposta, totais do mês
>   à parte, a tabela da tela, e Uso, Registros e Indicadores batendo. Tem tela,
>   então leva ## Design e ## Sources.
> - Gerador do exemplo: um tema por conversa, com perguntas de continuação por
>   setor, e a saída forte perto de 800 tokens, mantendo as faixas dos critérios
>   da revisao-3-8-10 (custo de US$ 100 a 250 por mês, 5 a 15 turnos por
>   conversa, forte de 40 a 60%, anexos a partir de 5%).
> - O tempo de 2 s também para um mês passado inteiro, medido no app compilado.
> - A conferência no navegador do 8000 e do 8001 no fim, em que o autor digita a
>   senha na janela do Playwright e o agente segue dali.
> - Quais atos esperam o sim do autor (imagens, contêineres, apagar o
>   exemplo.db, push).
>
> Pergunte o que faltar de produto antes de apresentar o plano. Não construa nada.

## Decisões do autor antes do plano

(Respostas às perguntas da sessão do plano, em 14/12/2026, nas palavras do autor.)

- Onde vale o limite de 2 s num mês passado inteiro: "Três telas, local e 8001 (Recomendado)". Uso, Registros e Indicadores de um mês passado inteiro em até 2 s: medido no build, no app compilado sobre um banco gerado, e de novo no 8001 na conferência final. Para o Uso caber, a tela nova passa a pedir o Uso sem a lista de eventos; a página antiga do 8000 continua recebendo a lista. Se o 8001 passar de 2 s, a rodada não fecha e o número volta para o autor.
- Custo do mês na tela Registros: "Só na API (Recomendado)". A tela não ganha número novo. A resposta da API traz os totais do mês à parte (turnos, tokens e custo), e um teste confere que batem com Uso e Indicadores. No navegador, confere-se o número de turnos entre as três telas, como hoje.
- Temas do gerador: "8 temas, 3 aberturas (Recomendado)". Cada um dos 4 setores com uso tem 8 temas. Cada tema tem 3 jeitos de abrir (24 títulos por setor) e uma sequência de perguntas de continuação, com resposta própria, que dá para conversas de 5 a 15 turnos.
- Lista de conversas do 8000 na conferência final: "Você entra duas vezes (Recomendado)". O autor digita a senha como administrador (Uso, Registros, Indicadores) e depois como uma pessoa com conversas (lista de conversas). No 8000 o agente só lê: não pergunta no chat, não troca de pessoa, não muda limite. No 8001 ele troca de pessoa à vontade, porque lá a troca não grava.
