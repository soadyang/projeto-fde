# Review

Revisão de 2026-12-04, por um subagente que não escreveu o código. Sem `plan.md`: a spec é o `request.md`. O trabalho revisado é o commit `60ccac6` (três arquivos do `web/`: `src/pages/Uso.tsx`, `src/components/Turno.tsx`, `src/index.css`) mais a linha `**Review:** sent at 60ccac6` do `request.md`, ainda sem commit.

## Veredito

**Pronto, com quatro achados pequenos.** Os dois itens do pedido estão feitos e se comportam como o pedido descreve, em 1440 e 390 px, claro e escuro. Nenhum achado impede o fechamento. Os achados 1 a 3 são de acabamento; o 4 é a falta de teste automático para as duas regras.

## Como foi conferido

Rodado nesta revisão:

- `python -m pytest` na raiz: 252 passando. `npx tsc -b` em `web/`: sem erro. O `npm run build` não foi rodado de novo, para não trocar o `web/dist` que o `switch` em execução serve; conferi que o `dist` servido tem a regra `.rota-tag` e os estilos novos do alerta (lidos no DOM).
- O app real em `http://127.0.0.1:8020` (banco descartável `review.db`, gateway falso), com scripts próprios de Playwright (Chromium 1228), em 1440×900 e 390×844, claro e escuro. Scripts, capturas (127) e medidas em `C:\Users\YANGOL~1\AppData\Local\Temp\claude\s\841665468250\scratchpad\revisao-erro-dica\`, fora do repositório.
- Estados de erro: **stub no browser** (`page.route`), com 500 nos GET de `/api/conversas`, `/api/conversas/{id}`, `/api/sessao` (frase de segurança), `/api/uso`, `/api/equipe`, `/api/equipe/conversas/{id}`, `/api/indicadores` e dos dados de "Limites", e conexão abortada em `/api/conta`. Nenhum dado foi alterado para isso.
- O "antes" de cada bloco: no mesmo DOM, tirei os dois estilos novos (`flex-wrap`/`row-gap` da raiz e `flex` da seção), medi e fotografei, e devolvi. É uma simulação do estado anterior, não um build do commit `4ead2da`.
- Dado acrescentado: duas conversas sintéticas da Ana ("Pergunta sintética da revisão…"), criadas pelo app na cópia descartável, para pegar o turno pendente. `data/switch.db` não foi tocado.

Só lido, não rodado: o tipo `styles.root` / `styles.section` do `Alert` em `web/node_modules/antd/es/alert/Alert.d.ts:18-21` (antd 6.7.0 instalado), que confirma as props usadas.

## O pedido, frase a frase

### 1. Erro espremido

| Frase do pedido | Resultado | Evidência |
| --- | --- | --- |
| Bloco estreito: lista do chat (cartão de 300 px) | Feito | Alerta de 266 px: título em 2 linhas, botão embaixo. Antes: 9 linhas, 430 px de altura; agora 176 px. Claro e escuro iguais. |
| Bloco estreito: lista da equipe | Feito | Alerta de 290 px em 1440: 2 linhas, botão embaixo (antes 5 linhas). Na gaveta em 390 px (272 px): 2 linhas (antes 9). |
| Bloco estreito: a conversa em 390 px | Feito | Chat e leitura, alerta de 324 px: 2 linhas, botão embaixo (antes 5). Idem a frase de segurança e a barra de uso em 390 px. |
| "o botão passa para baixo do texto, e o título deixa de ser espremido" | Feito | Em todos os blocos estreitos medidos o topo do botão fica abaixo do fim do texto; nenhum transborda o alerta nem a página. |
| Bloco largo fica como está, botão à direita: "Uso", "Limites", "Indicadores", conversa em 1440 px | Feito | Em 1440 px a geometria (alerta, seção, botão, linhas) é **idêntica** com e sem os estilos novos: "Uso" (514 e 1086 px), "Limites" e "Indicadores" (1086 px), conversa do chat e da equipe, segurança e barra de uso (778 px). |
| "As frases … não mudam" | Feito | Título "Não foi possível carregar. Tentar de novo"; descrição "Não foi possível concluir agora." (500) e "Não foi possível falar com o servidor. Confira a conexão e tente de novo." (sem conexão); botão "Tentar de novo". O diff não toca em texto. |
| "o que o botão faz não muda" | Feito | Tirado o stub e clicado o botão: a lista do chat carregou (14 conversas), a conversa do chat e a da equipe abriram com os turnos, e o alerta sumiu. |

Varredura extra: "Uso" e chat com o viewport de 320 a 1440 px, de 20 em 20 (230 medidas, alertas de 246 a 1086 px). O título nunca passou de 2 linhas (antes chegava a 16). Sempre que o botão fica ao lado, a geometria é igual à de antes. A troca acontece perto de 400 px de alerta: o mais largo com botão embaixo tem 398 px, o mais estreito com botão ao lado tem 404 px.

Em 390 px, "Uso", "Limites" e "Indicadores" têm bloco de 316 px e também passam a ter o botão embaixo (antes 5 linhas de título). É o comportamento de bloco estreito; o pedido cita essas telas como largas em 1440 px.

### 2. Dica da rota

| Frase do pedido | Resultado | Evidência |
| --- | --- | --- |
| "o Tab para na etiqueta da rota" | Feito | Chat, 1440 px: Tab passa por conversa da lista, "Segurança", **Rota simples, Rota forte, Rota de número**, anexar, pergunta. Mesma ordem em 390 px. Leitura do gestor: as três etiquetas depois da lista. |
| "foco visível na cor de foco do tema (nunca o azul do navegador)" | Feito | Contorno assentado: `solid 2px`, afastado 2 px, `rgb(20,20,20)` (#141414, `light-focus`) no claro e `rgb(255,214,10)` (#FFD60A, `dark-focus`) no escuro, nas três rotas, no chat e na leitura. É a mesma cor do contorno do botão vizinho. Na rota forte do escuro (etiqueta amarela, contorno amarelo) o vão de 2 px sobre o grafite deixa o anel visível (captura `foco-chat-dark-Rota_forte.png`). |
| "e a dica abre" | Feito | Com o foco pelo Tab a dica abre em todas; `aria-describedby` da etiqueta aponta para o `role="tooltip"`. Esc fecha; sair do foco fecha. |
| "vale no chat e na leitura do gestor" | Feito | Leitura (Helena Prado sobre a conversa da Ana): mesmas três paradas. O turno pendente do chat (`PendenteView`) também recebe foco e abre a dica; quando a resposta chega, a dica não fica órfã. |
| "As frases das dicas não mudam" | Feito | Chat: "Modelo barato, não gasta o seu limite.", "Modelo forte, gasta o seu limite do mês.", "Respondida na máquina, sem sair da empresa." Leitura: "…não gasta o limite de quem perguntou.", "…gasta o limite do mês de quem perguntou.", e a mesma da rota de número. O diff não toca nas constantes. |
| "com o mouse fica como está" | Feito | Passar o mouse abre, sair fecha. Clicar na etiqueta não desenha o contorno (`:focus-visible` não casa) e, ao sair, a dica fecha. Em toque (390 px, `hasTouch`), tocar na etiqueta abre a dica, sem contorno. |

Sem erro de console nem `pageerror` nas telas da dica. Nas telas de erro, só os 500 do stub.

## Regras e seus testes

O pedido nomeia duas regras: (1) no bloco estreito o botão desce e o título não é espremido, no largo fica igual; (2) a etiqueta da rota recebe o Tab, com o contorno na cor de foco, e a dica abre.

**Nenhuma das duas tem teste automático.** O `web/` não tem executor de teste (o `package.json` só tem `dev`, `build`, `typecheck`, `preview`), e a suíte `pytest` (252, sem teste novo ou alterado no commit) não alcança o front. Desfazer qualquer uma das três linhas do commit (tirar o `styles` do `Alert`, o `tabIndex`, o `trigger` ou a regra `.rota-tag:focus-visible`) não derruba teste nenhum, e o `tsc -b` continua passando. A prova das duas regras é só o uso no browser, o do autor (descrito na mensagem do commit) e o desta revisão. Ver achado 4.

## Achados

### 1. Pequeno: o botão, quando desce, não alinha com o texto nem com o ícone

Dentro do alerta, o ícone começa em x = 25 px, o texto em x = 61 px e o botão que desceu em x = 33 px (medido em "Uso" e no chat; visível em `chat-lista-1440-light.png` e `chat-conversa-390-dark.png`). O botão fica 8 px para dentro do ícone e 28 px à esquerda do texto: é a margem que o antd dá à ação quando ela está ao lado, mantida na linha de baixo. O pedido só diz "para baixo do texto", e isso está cumprido; o desalinhamento é de acabamento.

### 2. Pequeno: abaixo de uns 264 px de alerta o ícone fica sozinho na primeira linha

Com `flex: 1 1 180px` na seção, quando sobram menos de 180 px ao lado do ícone a própria seção de texto quebra de linha. Em 320 px de viewport ("Uso", alerta de 246 px) o ícone fica sozinho em cima, o texto embaixo e o botão embaixo do texto (`uso-320.png`). Continua legível (título em 2 linhas) e 320 px está fora dos tamanhos do pedido e do Gate. Vale registrar porque a lista do chat em 1440 px tem alerta de 266 px, a 2 px desse limite: um ajuste de padding no cartão da lista faria o ícone descer ali também.

### 3. Pequeno: o contorno da etiqueta tem medida diferente da dos controles vizinhos

A etiqueta usa `2px` afastado `2px` (`web/src/index.css:11`); os botões do antd na mesma tela usam `3px` afastado `1px` (medido em "Segurança" e no item da lista). A cor é a mesma, que é o que o pedido exige. A diferença de espessura é perceptível ao passar o Tab de um botão para a etiqueta.

### 4. Pequeno: as duas regras não têm teste

Descrito em "Regras e seus testes". O `CLAUDE.md` pede a regra numa camada que o teste alcança; aqui as duas são de layout e de foco, e o repositório não tem teste de tela automatizado, então a mudança segue o padrão das fatias anteriores do front. Fica registrado que uma regressão futura nestas duas regras só aparece no uso no browser.

## Observações (não são defeito desta mudança)

- A etiqueta é um `span` com `tabIndex={0}` e sem `role`. O leitor de tela anuncia o texto ("Rota simples") com a descrição da dica, por causa do `aria-describedby`. Funciona; não há papel que diga por que o elemento recebe foco.
- Cada turno acrescenta uma parada de Tab entre o cabeçalho e o campo da pergunta (3 turnos, 3 paradas). É o que o pedido pede; numa conversa longa o caminho até o campo pelo teclado cresce na mesma medida.
- Em 390 px a dica abre encostada na borda esquerda da tela (x = 0) e cobre parte do balão da pergunta anterior (`chat-390-dark-foco-2.png`). A posição da dica não foi alterada pelo commit; inferido que com o mouse já era assim, não medido no build anterior.
- Entre 398 e 404 px de alerta o botão troca de lugar. Num bloco médio (conversa do chat com viewport de 1060 px, alerta de 398 px) o botão agora desce e o título fica em 1 linha, onde antes ficava ao lado com o título em 2. Não é um dos tamanhos do pedido.
- O item 17 (b) e (c) da "Próxima sessão" do `.specs/STATE.md` ainda consta como aberto, e a linha `**Review:**` do `request.md` está sem commit. Ficam para o passe de correção.
- Commit: autor e mensagem em pt-BR; nenhum termo da origem no diff (busca sem resultado). Mudança cirúrgica: três arquivos, só as linhas do pedido.
