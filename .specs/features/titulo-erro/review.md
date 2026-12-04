# Review

Revisão de 2026-12-04, por um subagente que não escreveu o código. Sem `plan.md`: a spec é o `request.md`. O trabalho revisado é o commit `8f435fa` (`web/src/pages/Uso.tsx`, uma linha; `.specs/STATE.md`, a linha do AD-043; o `request.md` novo) mais a linha `**Review:** sent at 8f435fa` do `request.md`, que está sem commit.

## Veredito

**Pronto, com dois achados pequenos.** Os três itens do pedido estão feitos e se comportam como o pedido descreve, em todas as telas que usam o `BlockError`, em 1440 e 390 px, claro e escuro. Nenhum achado impede o fechamento. O achado 1 é uma frase do `STATE.md` que ficou desatualizada; o 2 é a falta de teste automático para a frase.

## Como foi conferido

Rodado nesta revisão:

- `python -m pytest` na raiz: 252 passando. `npm run typecheck` (`tsc -b`) em `web/`: sem erro.
- Build: `vite build` com `--outDir` numa pasta do scratchpad, para não trocar o `web/dist` que o `switch` em execução serve. O JS gerado é idêntico, byte a byte, ao `web/dist/assets/index-B0lPKY2M.js` servido (`cmp`), então o que foi usado no browser é o código do `HEAD`. No `dist` servido a frase antiga não aparece nenhuma vez.
- O app real em `http://127.0.0.1:8020` (banco descartável `review.db`, gateway falso), com scripts próprios de Playwright (Chromium 1228), em 1440x900 e 390x844, claro e escuro. Scripts (`run.cjs`, `run2.cjs`), medidas (`out.json`) e capturas (`shots/`) em `C:\Users\YANGOL~1\AppData\Local\Temp\claude\s\841665468250\scratchpad\rev-titulo-erro\`, fora do repositório.
- Estados de erro: **stub no browser** (`page.route`), com 500 nos GET de `/api/uso` (tela "Uso" dos três perfis e os dados de "Limites"), `/api/indicadores`, `/api/conversas`, `/api/conversas/{id}`, `/api/conta`, `/api/sessao` (frase de segurança), `/api/equipe` e `/api/equipe/conversas/{id}`, e conexão abortada em `/api/uso`. Bloco que quebra ao desenhar: resposta 200 de `/api/uso` com `models` estragado, também por stub. Nenhum dado foi alterado para chegar a esses estados; a única escrita na cópia descartável foram as sessões das entradas. `data/switch.db` não foi tocado.
- Em cada estado: li no DOM o título, a descrição e o rótulo do botão de cada alerta de erro; depois tirei o stub, cliquei em "Tentar de novo" e conferi que o erro sumiu e o conteúdo real apareceu.

Só lido, não rodado: os onze usos do `BlockError` (`Uso.tsx:49`, `Uso.tsx:76`, `BarraUso.tsx:25`, `Chat.tsx:60`, `Chat.tsx:279`, `Chat.tsx:288`, `Equipe.tsx:35`, `Equipe.tsx:175`, `Equipe.tsx:190`, `Indicadores.tsx:297`, `Limites.tsx:367`), todos sem título próprio: a frase vem só da constante `FAILED` (`Uso.tsx:9`).

Não havia captura no pedido; não há comparação com captura.

## O pedido, frase a frase

| Frase | Resultado | Evidência |
| --- | --- | --- |
| "pode encurtar o título do erro" | Feito | `FAILED` passou de "Não foi possível carregar. Tentar de novo" para "Não foi possível carregar." (`web/src/pages/Uso.tsx:9`); é a única linha de código do commit. |
| 1. O título passa a ser "Não foi possível carregar.", em todas as telas que usam o `BlockError` | Feito | No browser, o título lido no DOM é exatamente "Não foi possível carregar." em todos os blocos da tabela abaixo, nos quatro tamanhos/modos. A frase antiga não existe mais em `web/src` nem no `dist` servido. |
| 2. O botão continua "Tentar de novo" | Feito | Rótulo lido no DOM em todos os blocos: "Tentar de novo". |
| 2. "e faz o mesmo" | Feito | Tirado o stub e clicado o botão, o erro some e o dado real entra em todos os blocos (0 alertas depois do clique); na conversa do chat e na da equipe os turnos aparecem. |
| 2. A descrição do erro não muda | Feito | 500: "Não foi possível concluir agora."; conexão abortada: "Não foi possível falar com o servidor. Confira a conexão e tente de novo." (as frases de `web/src/api.ts:144` e `:154`, que o commit não toca). Bloco que quebra ao desenhar: sem descrição, como antes (`Uso.tsx:49` não passa `message`). |
| 3. A troca fica registrada no `STATE.md` (AD-043) | Feito | `.specs/STATE.md:44`: AD-043, com a frase nova, o botão, a frase que substitui e as palavras do autor. O critério 20 de `nucleo-chat/plan.md:212` segue com a frase antiga, como o pedido previa (o registro é o AD). Ver o achado 1 para o item 19 da "Próxima sessão". |

## Telas usadas no browser

Todas em 1440 claro, 1440 escuro, 390 claro e 390 escuro. Em todas: título "Não foi possível carregar.", botão "Tentar de novo", nada transborda o alerta nem a página.

| Bloco | Pessoa | Stub | 1440 | 390 |
| --- | --- | --- | --- | --- |
| "Uso", blocos da empresa | administrador | 500 e conexão abortada em `/api/uso` | 4 alertas (514 e 1086 px), título em 1 linha, botão à direita | 4 alertas de 316 px, 1 linha, botão embaixo |
| "Uso", blocos do setor | Helena (gestor) | 500 | 4 alertas, idem | idem |
| "Uso", blocos próprios | Ana (colaborador) | 500 | 3 alertas, idem | idem |
| "Indicadores" | administrador | 500 em `/api/indicadores` | 1 alerta de 1086 px, 1 linha | 316 px, 1 linha, botão embaixo |
| "Limites" | administrador e Helena | 500 nos dados | 1 alerta de 1086 px | 316 px |
| Chat, lista de conversas | Ana | 500 em `/api/conversas` | alerta de 266 px: título em **2 linhas** ("Não foi possível / carregar."), botão embaixo | na gaveta, 272 px: 1 linha, botão embaixo |
| Chat, conversa | Ana | 500 em `/api/conversas/{id}` | 778 px, 1 linha | 324 px, 1 linha, botão embaixo |
| Chat, barra de uso | Ana | 500 em `/api/conta` | 778 px, 1 linha | 324 px |
| Chat, frase de segurança | Ana | 500 em `/api/sessao` depois de a tela carregar | 778 px, 1 linha | 324 px |
| Equipe, lista | Helena | 500 em `/api/equipe` | 290 px, 1 linha, botão embaixo | 324 px, 1 linha |
| Equipe, conversa | Helena | 500 em `/api/equipe/conversas/{id}` | 778 px, 1 linha | 324 px |
| "Uso", bloco que quebra ao desenhar ("Custo por modelo") | administrador | 200 com `models` estragado | só o bloco mostra o título e o botão, sem descrição; os outros blocos de pé | não usado em 390 |

O título, que antes ocupava de 2 a 5 linhas nos blocos estreitos (medidas do `review.md` de `erro-estreito-dica-teclado`), agora cabe em uma linha em todos, menos na lista do chat em 1440 (266 px), onde fica em duas. Não é defeito do pedido; fica anotado.

## Regras e testes

| Regra da spec | Teste | Falharia se a regra estivesse errada? |
| --- | --- | --- |
| Título "Não foi possível carregar." | Nenhum | Não. A frase mora numa constante de `web/src/pages/Uso.tsx`, e o front não tem executor de teste; nenhum dos 252 testes do `pytest` lê essa frase (a busca por "Não foi possível carregar" em `tests/` e `switch/` não acha nada). Voltar à frase antiga deixaria a suíte, o `tsc -b` e o build verdes. |
| Botão "Tentar de novo" e o que ele faz | Nenhum | Não, pelo mesmo motivo. |
| Descrição do erro não muda | Nenhum no front | Não. As frases de `web/src/api.ts` não têm teste. |

A única prova das três regras é o uso no browser desta revisão.

## Achados

### 1. O item 19 da "Próxima sessão" do `STATE.md` ainda dá o título como aberto (pequeno)

`.specs/STATE.md:79` continua dizendo: "Aberto: [...] o título do erro, 'Não foi possível carregar. Tentar de novo', repete o rótulo do botão, e trocar a frase é decisão do autor". O commit acrescentou o AD-043 (linha 44), que é o que o item 3 do pedido pede, mas não acrescentou um item à "Próxima sessão" nem marcou esse ponto como fechado. Quem começa a sessão seguinte pelo item 19 lê como pendente uma decisão já tomada e construída; o AD-043 desmente, mas é preciso cruzar as duas linhas. O `CLAUDE.md` pede que o que mudou de estado fique escrito no fim da sessão. Sugestão: um item 20 curto na "Próxima sessão" dizendo que o título foi encurtado (AD-043, `titulo-erro/`), sem reescrever o item 19.

### 2. A frase não tem teste automático (pequeno, já conhecido)

Ver a tabela acima. O `STATE.md` já registra que "o front segue sem executor de teste"; este pedido, de uma linha, não é o lugar de criar um. Fica como limite nomeado: a regra do `CLAUDE.md` "a regra que muda resultado mora numa camada que o teste alcança" não é atendida para as frases do `BlockError`.

## Fora do pedido (não corrigir nesta rodada)

- Com `/api/uso` respondendo 200 e `sectors` com itens nulos (stub sintético; a API real não devolve isso), a tela "Uso" do administrador fica em branco: a raiz do app desmonta, em vez de o erro ficar num bloco (`shots/boundary-sectors.png`). Com `models` estragado o `BlockBoundary` segura o erro no bloco, como esperado. É anterior a este commit e não toca na frase.
- O `CastDrawer` (`web/src/components/CastDrawer.tsx:21`) tem um alerta próprio, que não é o `BlockError`, com o mesmo texto "Não foi possível carregar." como título de reserva e o botão "Tentar de novo". Não mudou e não fazia parte do pedido.
- O commit `8f435fa` diz "visto no browser por stub em seis blocos"; esta revisão usou doze, e não achou diferença entre eles.

## Sem verificar

- O Compose desta pasta não sobe neste ambiente; a revisão usou o `switch` local na porta 8020.
- O bloco que quebra ao desenhar só foi usado em 1440 claro.
- Leitor de tela: não usado. O `Alert` do antd segue com o mesmo papel; só o texto do título mudou.
