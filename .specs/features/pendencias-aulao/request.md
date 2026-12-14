# Pedido

Em 14/12/2026, numa sessão do Fable 5.2, o autor perguntou o que ainda estava pendente no projeto. Depois da lista, perguntou:

> nao temos uma pendencia de eval? para atender todos os ponto de Aulao-Trabalho-Final-FDE.pdf ?

A resposta comparou as 12 páginas do aulão com o repositório e listou: avaliadores sem leitura no repositório privado; "Como rodar" sem teste num clone limpo; de três a cinco indicadores, feito no `main` e fora da tag; `src/` explicado no README, fora da tag; tag criada depois de 12/12; qualidade de 87,9% contra a meta de 90%; 11 de 33 casos de avaliação vindos de falha observada, contra os 20 do checklist; case assinado só exigido em operação real. A recomendação foi uma sessão de observação, registrando só o que falhar de verdade e aceitando o número que der.

O autor então pediu, nestas palavras:

> Bom, vamos lá. Avaliadores com leitura no repositório privado. Isso daí está como pendente, isso daí eu libero por último. Roda pelo como rodar sem ajuda. Precisamos verificar isso para resolver. De 3 a 5 indicadores. Vamos resolver. SRC já está explicado no README. A tag, a gente já conversou que a tag só vai estar com a data confirmada quando eu terminar o projeto. Eu não terminei o projeto ainda. Estamos ignorando a data que está no aulão. A data que vai entrar na tag é a data de quando eu falar finalizamos o projeto, a tag pode ser alterada. Qualidade pelo painel e evals. Vamos atacar o evals. Case assinado. A gente assina por último quando terminar tudo. Produto declarado na primeira linha. Novas sessões, equipe sintética. Em ordem. Vamos resolver o que tiver que resolver. Então, assim, o que você está recomendando, a gente não precisa desses 20 casos, a gente vai chegar no máximo a 10, a gente vai fazer esse evals, a gente vai resolver o que tem que resolver, a gente tem que resolver tudo que está pedindo no documento do aulão. O que não for possível, não tem como fazer, não vamos inventar, a gente vai seguir com a informação que tem. Então, me ajude aí a bolar um plano para resolver essas pendências. Em outra sessão, eu estou fazendo planejamento de alguns acertos, algumas melhorias. Assim que terminar, eu te informo para você estar ciente do que é.

## Fonte que veio com o pedido

- `docs/Aulao-Trabalho-Final-FDE.pdf`, 12 páginas, na pasta principal do projeto e fora do git. É o documento da certificação: regras, estrutura do repositório, roteiro da banca e o checklist "Antes de criar a tag v1.0" (página 12).

## Onde a rodada corre

Outra sessão trabalha na pasta principal, na branch `vitrine-camadas`. Esta rodada fica na worktree `../chat-switch-aulao`, branch `pendencias-aulao`, a partir do `main` em `ad4152d`.

## Decisões do autor

(Respostas às perguntas feitas antes do plano, nas palavras do autor.)

- De onde vêm as perguntas da sessão de observação (as opções eram "Você usa o chat", "Você me manda uma lista" e "Sem sessão nova"): "voce faz, eu nao faço." O agente conduz a sessão inteira; o autor não escreve as perguntas nem julga as rotas.
- Como tratar as falhas novas, sabendo que a regra das rotas não se reabre: "Entram e o placar cai (Recomendado)". Até 10 casos novos, só os que falharem de verdade. Defeito de implementação é consertado com teste. Limite do desenho vira falha conhecida e baixa o placar, dito de frente no README e no painel.
- A medição de 29/11, em que a resposta da máquina na rota simples não servia: "Só q01 e q02 (Recomendado)". Dois casos novos, com a origem e a data da medição; o caso alcança só a rota, como o E30.
- A chave do provedor no `.env` do clone limpo: "Você cola no arquivo (Recomendado)". O agente prepara o `.env` do clone e avisa; o autor cola só a chave; ela não passa pelo chat e o agente não lê o arquivo depois.

## A rodada da outra sessão

Durante o plano, o autor mostrou o resumo do plano que vai executar em outra sessão (`pontos-abertos-20261214`, na pasta principal): "esse é o plano que estou para executar na nova sessao." Pelo resumo, aquela rodada muda `GET /api/registros` (paginação), `GET /api/uso` (`events=0`), o gerador do exemplo e as telas Uso e Registros; sobe um contêiner de ensaio, reconstrói as imagens, apaga o `data-exemplo/exemplo.db`, recria os contêineres do 8001 e do 8000, avança o `main` e envia ao remoto, cada ato com o sim do autor. A tag `v1.0` não se move nela.
