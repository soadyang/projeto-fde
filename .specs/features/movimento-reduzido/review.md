# Review: movimento-reduzido

Revisor: subagente novo, que não escreveu o código. Base `4dcfa08`, HEAD `21771b4` (um commit), mais o `request.md` não commitado (só a linha `**Review:**`). Não há `plan.md`: a spec é o `request.md`. Data: 2026-12-04.

## Veredito

**Pronto, com três achados pequenos.** O pedido foi cumprido. Com `prefers-reduced-motion` ligado, a troca de página, o cartão da entrada e os blocos que entram ao rolar animam só a opacidade: zero quadros com deslocamento em 1440 e 390 px, claro e escuro. Sem a preferência, o movimento é o de antes (8 px na entrada de rota, -6 px na saída, 16 px na entrada ao rolar). Nenhum achado impede o fechamento.

O que sobra: a troca de página só lê a preferência quando o `Shell` monta (achado 1), a regra não tem teste automático (achado 2) e o `DESIGN.md` e o `STATE.md` ainda não contam a mudança (achado 3).

## Como foi conferido

- **Rodado:** `python -m pytest` na raiz: 252 passed, 2 avisos. `npx tsc -b --noEmit` em `web/`: saída 0. `npx vite build --outDir <scratchpad>/rev-mr/dist`: passou, e o `sha1` de todos os arquivos é igual ao do `web/dist` em uso (`index-BDY18AiR.js`, `index-BN7jtZ-r.css`). O app servido em `http://127.0.0.1:8020` é, portanto, o do HEAD `21771b4`.
- **Browser:** scripts Playwright próprios (pacote do cache do `npx`, Chromium 1228 já instalado), no `switch` real com o gateway falso. Não usei o MCP `playwright`. Oito combinações: 1440 e 390 px, claro e escuro (`chat.modo`), `reducedMotion: "reduce"` e `"no-preference"` no contexto (`matchMedia` conferido em cada uma). Em cada combinação: entrada pela tela de login, administrador (Indicadores, Limites, Uso, Indicadores pelo menu, com rolagem de cada tela até o fim), `#/chat` como administrador (403) e o botão "Ir para Indicadores", sair, gestora Helena (Chat, Conversas da equipe, Limites, Uso, Chat), sair, colaboradora Ana (Uso). Em 390 px o menu foi aberto pelo botão "Abrir menu".
- **Como medi:** um amostrador por quadro (`requestAnimationFrame`) lê o `transform` e a `opacity` computados de todo elemento do `#root` com `opacity` ou `transform` inline, e os keyframes de `document.getAnimations()`. Depois de cada rolagem, procuro bloco preso com opacidade abaixo de 1 e estouro horizontal.
- **Banco:** o descartável do ambiente (`scratchpad/env/review.db`). Só entrei e saí com as pessoas da demo. Não enviei pergunta, não mudei limite, não criei conversa. `data/switch.db` não foi tocado. Nenhum stub de resposta foi preciso: a mudança não cria estado de dado.
- **Capturas:** nenhuma veio com o pedido, então não houve captura para comparar. As telas foram julgadas contra o `request.md` e o item Movimento do Gate do `DESIGN.md`. As 80 imagens, os dois scripts (`run.cjs`, `toggle.cjs`) e a saída (`out-all.txt`) estão em `C:\Users\YANGOL~1\AppData\Local\Temp\claude\s\841665468250\scratchpad\rev-mr\`, fora do repositório.
- **Só lido:** o diff de `4dcfa08..21771b4`, `web/src/components/motion.tsx`, `Shell.tsx:51,208-209`, `Entrada.tsx:18,38`, o `Entra` de `Turno.tsx:68-79`, `web/node_modules/framer-motion/dist/es/utils/reduced-motion/use-reduced-motion.mjs`, o item 17 do `STATE.md` e a seção Movimento do `DESIGN.md`.
- **Não verificado:** a preferência de verdade do Windows (usei a emulação do Chromium); toque em tela de 390 px (só a janela nesse tamanho); nenhuma pergunta passou por modelo.

## O pedido, frase a frase

| O que o `request.md` pede | Resultado | Evidência |
| --- | --- | --- |
| "corrigir a troca de página" (`pageVariants`) | cumprido | Com a preferência: 0 quadros com deslocamento no `main > div` em 12 trocas por combinação, nas quatro combinações; a opacidade vai de 0 a 1 nas 12. Inclui o 403 e a saída dele. |
| A entrada (`Entrada.tsx` usa o mesmo `pageVariants`) | cumprido | Com a preferência: 0 quadros com deslocamento no cartão de login, na primeira carga e depois de sair; opacidade de 0 a 1. |
| "e a entrada ao rolar" (`Reveal`) | cumprido | Com a preferência: 0 quadros com deslocamento nos blocos de Indicadores, Limites e Uso, na chegada e rolando; opacidade de 0 a 1. Nenhum bloco preso com opacidade abaixo de 1 depois de rolar (9 rolagens por combinação). |
| "só a opacidade anima" | cumprido | Com a preferência, nenhuma animação de `transform` nesses três elementos em `getAnimations()`; só `opacity`. |
| "sem ela, o movimento fica como está" | cumprido | Sem a preferência: pico de 8 px na entrada de rota e no login, saída até -6 px, 16 px na entrada ao rolar, com os keyframes `translateY(8px)→0`, `0→translateY(-6px)` e `translateY(16px)→0`. As variantes cheias não mudaram no diff, só deixaram de ser exportadas. |
| "do mesmo jeito que o `Entra`" | cumprido | Mesma forma: `useReducedMotion` e variante só de opacidade (`motion.tsx:16-20,23,38-46`). |
| "até três arquivos, sem porta sem volta" | cumprido | Três arquivos de código (`motion.tsx`, `Shell.tsx`, `Entrada.tsx`) e o `request.md`. Mudança cirúrgica: nada vizinho foi mexido. |

Números por combinação (quadros com deslocamento, somados no percurso inteiro):

| Combinação | Página | Entrada ao rolar | Login | Presos | Estouro horizontal |
| --- | --- | --- | --- | --- | --- |
| 1440 claro, com preferência | 0 | 0 | 0 | 0 | não |
| 1440 escuro, com preferência | 0 | 0 | 0 | 0 | não |
| 390 claro, com preferência | 0 | 0 | 0 | 0 | não |
| 390 escuro, com preferência | 0 | 0 | 0 | 0 | não |
| 1440 claro, sem preferência | 271 (pico 8 px) | 1988 (pico 16 px) | 33 (pico 8 px) | 0 | não |
| 1440 escuro, sem preferência | 267 (pico 8 px) | 1965 (pico 16 px) | 33 (pico 8 px) | 0 | não |
| 390 claro, sem preferência | 272 (pico 8 px) | 2924 (pico 16 px) | 34 (pico 8 px) | 0 | não |
| 390 escuro, sem preferência | 275 (pico 8 px) | 2923 (pico 16 px) | 34 (pico 8 px) | 0 | não |

O console só trouxe o 401 da sessão ainda não aberta, na primeira carga, nas oito combinações. Não vem deste diff.

O commit confere com o que afirma: 252 testes, `tsc -b` e build passam. A mensagem não cita nome de terceiros (procurei os termos no diff do commit: zero).

## Regras e testes

A spec nomeia uma regra: com a preferência ligada, só a opacidade anima; sem ela, o movimento fica como está.

**Não há teste para ela.** O diff não traz teste, o `web/package.json` não tem executor de teste, e nenhum arquivo de `tests/` lê `web/` (procurei `web/` e `motion` em `tests/*.py`: nada). Trocar `usePageVariants` para devolver sempre a variante cheia, ou `Reveal` para usar sempre `reveal`, não derrubaria nenhum dos 252 testes. Isso é lido, não mutado: os testes são Python e não importam o front. A regra só está provada pelo uso no browser descrito acima. Ver achado 2.

## Achados

### 1. A troca de página só lê a preferência quando o `Shell` monta (pequeno)

Quem liga o movimento reduzido no sistema com o app já aberto continua vendo a página subir 8 px e sair 6 px para cima, até recarregar ou entrar de novo.

Evidência, rodada (`toggle.cjs`, 1440 px): sessão aberta sem a preferência, administrador. Depois de `page.emulateMedia({ reducedMotion: "reduce" })`, sem recarregar (`matchMedia` deu `true`), a troca para Limites teve 25 quadros com deslocamento no `main > div` (pico 8 px, saída até -6 px) e a troca para Uso teve 23. Depois de recarregar, 0. No sentido contrário (aberta com a preferência, desligada no meio), a página seguiu sem deslocamento até recarregar. O `Reveal` não tem o problema na prática, porque monta de novo a cada tela: na segunda troca depois de ligar a preferência, 0 quadros.

Causa, lida: o `useReducedMotion` do `motion` 13.4.4 guarda o valor num `useState` e não acompanha a mudança (`use-reduced-motion.mjs:37`, com um `TODO` logo abaixo). O `Shell` chama `usePageVariants()` uma vez e fica montado a sessão inteira (`Shell.tsx:51`).

O `request.md` pede o mesmo jeito do `Entra`, e é o mesmo jeito; o `Entra` não sofre porque monta a cada turno. Saídas: (a) aceitar e anotar no `STATE.md`, já que a preferência costuma estar ligada antes de o app abrir; (b) no passe de correção, fazer o `usePageVariants` ouvir `matchMedia("(prefers-reduced-motion: reduce)")` (por exemplo com `useSyncExternalStore`), só em `motion.tsx`, e repetir o `toggle.cjs`.

### 2. A regra não tem teste automático (pequeno, mesmo estado do `Entra`)

O `CLAUDE.md` pede que a regra que muda resultado more numa camada que o teste alcança. Esta mora em componente React, e o `web/` não tem teste. O passe de correção de `4dcfa08` fechou o `Entra` do mesmo jeito, só com o browser. Saídas: (a) aceitar para esta mudança e deixar anotado; (b) decidir à parte se o front ganha um executor de teste, o que não cabe numa mudança de três arquivos.

### 3. `DESIGN.md` e `STATE.md` ainda não contam a mudança (pequeno)

A seção Movimento do `DESIGN.md` (`:277-281`) diz o que acontece com a contagem e com o hover da lateral sob `prefers-reduced-motion`, mas não diz que a entrada de rota e a entrada ao rolar ficam só com a opacidade. O item 17 do `STATE.md` ainda lista o ponto (a) como aberto. O `STATE.md` se atualiza no fechamento; o `DESIGN.md` é a fonte do visual e merece a frase.

## Observações fora do pedido

- Com a preferência ligada, a pílula amarela do menu (`layoutId="nav-indicator"`) pula para o item novo em um quadro, sem deslizar. Quem cuida disso é o `MotionConfig reducedMotion="user"`. Está certo e não vem deste diff.
- `git status -sb` mostra `main` um commit à frente de `origin/main` pela referência local (não fiz `fetch`). O commit `21771b4` está só na máquina, se a referência estiver em dia.
- Nas capturas de página inteira depois de rolar, o cabeçalho e a lateral fixos aparecem no meio da imagem. É efeito da captura, não da tela.
