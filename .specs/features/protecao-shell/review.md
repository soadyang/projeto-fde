# Review

Revisão de 2026-12-04, por um subagente que não escreveu o código. Sem `plan.md`: a spec é o `request.md`. O trabalho revisado é o commit `5b3f777` (`web/src/components/Shell.tsx`, 3 linhas a mais e 2 a menos; `web/src/pages/Uso.tsx`, o `export` do `BlockBoundary`; o `request.md` novo) mais a linha `**Review:** sent at 5b3f777` do `request.md`, que está sem commit.

## Veredito

**Os cinco itens do pedido estão feitos como escritos. Nenhum falhou. Dois achados pequenos, nenhum no comportamento:** nenhuma das regras tem teste (achado 1) e o `STATE.md` não registra esta rodada (achado 2). O passe de correção não precisa mudar código.

## Como foi conferido

Rodado nesta revisão:

- `python -m pytest` na raiz: 252 passando. `npx tsc -b` em `web/`: sem erro (regravou o `web/tsconfig.tsbuildinfo`, que está no `.gitignore`).
- Build do `HEAD`: `vite build` com `--outDir` numa pasta do scratchpad, para não trocar o `web/dist` que o `switch` em execução serve. O JS gerado é idêntico, byte a byte, ao `web/dist/assets/index-C9t7M0Gp.js` servido (`cmp`): o que foi usado no browser é o código do `HEAD`.
- Build de antes da mudança: `git archive 5cc9122 web` extraído no scratchpad e buildado lá (`index-D2DifGbX.js`). Serviu para reproduzir a tela em branco e para comparar as telas boas e os erros por bloco de antes com os de agora.
- O app real em `http://127.0.0.1:8020` (banco descartável `review.db`, gateway falso), com script próprio de Playwright (Chromium 1228), em 1440x900 e 390x844, claro e escuro. Scripts (`run.cjs`, `extra.cjs`, `cases.json`), medidas (`report-disc.json`, `report-crit.json`, `report-block.json`, `report-good.json`, `report-extra.json`) e capturas (`shots/`) em `C:\Users\YANGOL~1\AppData\Local\Temp\claude\s\841665468250\scratchpad\rev-protecao-shell\`, fora do repositório.
- Os estados de erro vieram de **stub no browser** (`page.route` nos `GET` de `/api/...`: corpo `null`, corpo `{}`, resposta 500, ou a resposta real alterada). O build antigo também foi servido por stub (`/` e `/assets/*` trocados pelos arquivos do scratchpad; a API continuou a real). Nenhum dado foi alterado; a única escrita na cópia descartável foram as sessões das entradas e uma troca de pessoa. `data/switch.db` não foi tocado.
- A navegação dos itens 1 a 3 foi por clique no menu (em 390, abrindo o menu pelo botão do cabeçalho). Em cada estado li no DOM: se a raiz tem conteúdo, se há cabeçalho e menu (em 390, o botão "Abrir menu"), se o alerta é filho direto da área da tela (`main > div > .ant-alert`, o erro do `Shell`) ou está dentro de um bloco, o texto dos alertas, quantos botões "Tentar de novo", os títulos e se a página transborda na horizontal. Contei os `GET` do endpoint antes e depois de cada clique em "Tentar de novo".

Só lido, não rodado: o diff inteiro, o `Shell.tsx` de ponta a ponta e o `BlockBoundary`/`BlockError` de `Uso.tsx`.

Não havia captura no pedido; não há comparação com captura. As telas foram vistas nos quatro casos do Gate (1440 e 390, claro e escuro).

## O que quebra cada tela (descoberta, 1440 claro)

Para saber em que casos a proteção do `Shell` entra, cada tela de cada perfil foi aberta com cada `GET` dela respondendo 200 com `null` e com `{}`, no build de `5cc9122` e no `HEAD` (`report-disc.json`).

| Tela | Perfis | Resposta que quebra a tela | `5cc9122` | `HEAD` |
| --- | --- | --- | --- | --- |
| Indicadores | administrador | `GET /api/indicadores` com `{}` | raiz vazia (`reading 'split'`) | erro do `Shell` |
| Limites | administrador, gestor | `GET /api/uso` com `{}` | raiz vazia (`reading '0'`) | erro do `Shell` |
| Uso | os três | `GET /api/uso` com `null`, `{}` ou sem `month` | raiz vazia (`reading 'month'`) | erro do `Shell` |
| Chat | gestor, colaborador | `GET /api/conversas` com `{}`; `GET /api/conta` com `{}`; `GET /api/conversas/{id}` com `{}`, ao abrir uma conversa | raiz vazia (`reading 'length'`) | erro do `Shell` |
| Conversas da equipe | gestor | `GET /api/equipe` com `null` ou `{}`; `GET /api/equipe/conversas/{id}` com `{}`, ao abrir uma conversa | raiz vazia (`reading 'vazio'`) | erro do `Shell` |

Onde a tela já tratava o formato (por exemplo `null` em Indicadores, Limites e na lista do Chat, que caem no `catch` do pedido e viram erro de bloco), o `HEAD` se comporta como antes: o erro fica no bloco e a proteção do `Shell` não aparece. No `HEAD` a raiz não ficou vazia em nenhum caso.

## O pedido, frase a frase

| Frase | Resultado | Evidência |
| --- | --- | --- |
| "pode fazer a proteção geral no Shell" | Feito | `Shell.tsx:224` põe a tela aberta dentro de um `BlockBoundary`. Tabela acima: os cinco casos que deixavam a raiz vazia em `5cc9122` mostram o erro no `HEAD`. |
| 1. Quando a tela quebra ao desenhar, o `Shell` mostra no lugar dela o erro que os blocos já usam ("Não foi possível carregar.", com "Tentar de novo") | Feito | 11 casos (tela x perfil x resposta) x 2 tamanhos x 2 modos = 44 execuções (`report-crit.json`): em todas, 1 alerta "Não foi possível carregar." com 1 botão "Tentar de novo", filho direto da área da tela, e nada mais nela. É o mesmo `BlockError` dos blocos (`Uso.tsx:49`). Capturas `shots/err-*.png`. |
| 1. O menu e o cabeçalho continuam de pé: o app não fica em branco | Feito | Nas 44: cabeçalho no DOM, menu no DOM em 1440 e botão "Abrir menu" em 390, item da tela marcado no menu, sem transbordo horizontal, nenhum erro de página não tratado. Com o erro na tela, em 390 o menu abre e fecha, o tema troca, "Trocar de pessoa" troca e "Sair" volta à entrada (`report-extra.json`). |
| 1. Vale para toda tela do menu (Indicadores, Chat, Conversas da equipe, Limites, Uso) | Feito | Casos rodados: Indicadores, Limites e Uso (2 formatos) com o administrador; Chat (2 endpoints), Conversas da equipe, Limites e Uso com a gestora; Chat e Uso com a colaboradora. Também quando a tela quebra depois de montada: abrir uma conversa com resposta `{}` em Chat e em Conversas da equipe mostra o erro do `Shell`. E ao abrir o app direto no endereço da tela que quebra (recarregar em `#/indicadores`). |
| 1. Vale para os três perfis | Feito | `admin@empresa.ficticia`, `gestor.financeiro@empresa.ficticia` e `ana@empresa.ficticia` nas 44 execuções; `gestor.juridico@empresa.ficticia` no caso com movimento reduzido. |
| 2. "Tentar de novo" monta a tela de novo, que pede os dados outra vez | Feito | Cada clique gerou exatamente 1 `GET` novo do endpoint da tela, nas 44 execuções, com a resposta ainda ruim (o erro volta no mesmo lugar) e com a boa. |
| 2. Com a resposta boa, a tela volta inteira | Feito | Tirado o stub e acionado o botão pelo teclado (foco e Enter): 0 alertas, e os títulos e os cards voltam iguais aos da tela boa lida antes, nas 44 execuções. O foco no botão é visível (contorno de 3 px; `shots/foco-*.png`). Capturas `shots/volta-*.png`. |
| 3. Ir para outra tela pelo menu tira o erro: a outra tela abre normalmente | Feito | Com o erro na tela e a resposta ainda ruim, clique em outro item do menu: a outra tela abre com o conteúdo dela e 0 alertas, nas 44 execuções. Voltar à tela ruim pelo menu mostra o erro de novo, como esperado. Lido: o `BlockBoundary` fica dentro do `motion.div` com `key` igual à rota (`Shell.tsx:209`), então trocar de rota monta um limite novo. |
| 4. O erro que já fica num bloco (a resposta 500) continua no bloco, como está | Feito | Cada `GET` de cada tela de cada perfil com 500 (14 casos), em 1440 claro e 390 escuro: o erro do `Shell` não apareceu em nenhum; os alertas ficam nos blocos (4 em "Uso" de administrador e gestor, 3 no do colaborador, 1 nas outras telas em 1440). Nos 5 casos do `GET` de uma conversa (`/api/conversas/{id}`, `/api/equipe/conversas/{id}`) a tela não faz esse pedido ao abrir, então eles só mostram que a tela abre normal; o 500 ao abrir uma conversa não foi clicado. Em 1440 claro o DOM da raiz é igual ao do build de `5cc9122` nos 14 casos (`report-block.json`). |
| 4. Um bloco que quebra dentro do limite dele continua no bloco | Feito | "Uso" com um item nulo em `sectors`, administrador e gestor: o erro fica no bloco (1 alerta no administrador, 2 no gestor), o resto da tela de pé, sem erro do `Shell`; DOM igual ao de `5cc9122`. |
| 4. A proteção do `Shell` só aparece quando nada mais segurou a falha | Feito | Vale pelo que está acima: nos 16 casos (14 de 500, 2 de bloco que quebra), o alerta do `Shell` não existe. Com o `GET` de uma conversa respondendo `null` ao clicar nela, o Chat mostra o erro no bloco da conversa e o `Shell` não entra (`report-extra.json`). |
| 5. Com as respostas boas, as telas ficam como estão | Feito | As 9 telas dos três perfis, em 1440 e 390, claro e escuro (36 casos), com movimento reduzido para a comparação ser estável: o DOM da raiz do `HEAD` é igual ao do build de `5cc9122` e a captura de página inteira é igual byte a byte, nos 36. Sem erro de página, sem alerta, sem transbordo (`report-good.json`). |

Além do pedido, rodado em 1440 (`report-extra.json`): com `prefers-reduced-motion`, o erro aparece e "Tentar de novo" traz a tela de volta do mesmo jeito; trocar o tema com o erro na tela mantém o erro, legível no escuro (`shots/extra-erro-tema-trocado.png`); trocar de pessoa com o erro na tela abre a primeira tela da outra pessoa sem erro.

## Testes das regras

Nenhuma das cinco regras tem teste. O front não tem executor de teste (aberto desde o item 20 do `STATE.md`), e os 252 testes do `pytest` não carregam `web/src`. Regra por regra:

| Regra | Teste | Falharia se a regra estivesse errada? |
| --- | --- | --- |
| 1. Tela que quebra mostra o erro, menu e cabeçalho de pé | nenhum | Não. Tirar o `BlockBoundary` de `Shell.tsx:224` deixa `pytest`, `tsc -b` e o build passando. |
| 2. "Tentar de novo" monta a tela de novo | nenhum | Não. |
| 3. Outra tela pelo menu tira o erro | nenhum | Não. Mover o limite para fora do `motion.div` com `key` quebraria a regra sem nada acusar. |
| 4. Erro de bloco continua no bloco | nenhum | Não. |
| 5. Telas boas como estão | nenhum | Não. |

A única prova é o uso no browser, desta revisão e da sessão que fez a mudança. Ver achado 1.

## Achados

### 1. Nenhum teste para as regras (pequeno, já conhecido)

O `CLAUDE.md` pede que a regra more numa camada que o teste alcança e que o conserto de bug comece por um teste que reproduz o bug. Não há: o front não tem executor de teste. O commit diz que o defeito foi reproduzido no browser antes da correção, e esta revisão reproduziu de novo com o build de `5cc9122` (raiz vazia nas cinco telas). A falta do executor já está aberta no `STATE.md`; aqui ela deixa as cinco regras sem nada que falhe numa regressão, e a mudança inteira é uma linha fácil de tirar sem perceber.

### 2. O `STATE.md` não registra esta rodada (pequeno)

O item 21 da "Próxima sessão" (`.specs/STATE.md:81`) ainda diz que "com o corpo `null`, `{}` ou sem `month`, 'Uso' ainda fica em branco" e que a proteção geral no `Shell` "é a rodada seguinte". O commit `5b3f777` não tocou o `STATE.md`. Falta registrar que isso foi fechado, nas cinco telas, e o que continua aberto (o executor de teste do front).

## Observações, sem pedir mudança

- O erro do `Shell` não diz qual tela falhou: o título da tela some junto com ela, e só o item marcado no menu indica onde a pessoa está. Em 390, com o menu fechado, nada na tela diz qual é (`shots/err-admin-indicadores-empty-390-light.png`). O pedido não pede o nome.
- Clicar no item do menu da própria tela com o erro aberto não faz nada: o erro fica e nenhum `GET` sai (medido em "Uso" com a gestora). O item 3 fala de "outra tela", e a saída na mesma tela é o "Tentar de novo".
- Quando Chat ou Conversas da equipe quebram depois de montadas (abrir uma conversa com resposta `{}`), a tela inteira dá lugar ao erro, e "Tentar de novo" a monta do zero: a conversa que estava aberta não volta sozinha. Inferido, não rodado: um rascunho digitado no campo do Chat se perde nesse caminho, porque o estado da tela é recriado. Antes da mudança o app inteiro sumia, então é melhora.
- `Shell.tsx:224` passa `onRetry={() => undefined}`: o limite não tem o que pedir de novo, e é a remontagem da tela que refaz o pedido. Funciona como o item 2 descreve (1 `GET` por clique). O `BlockBoundary` continua morando em `pages/Uso.tsx` e sendo importado pelo `Shell`, como o `BlockError` já era por outras telas; o pedido previa isso.
- O commit tem autor e mensagem em pt-BR como o repositório pede, e nenhum termo da origem aparece no diff nem na mensagem (procurado com o `grep` do critério 27). A mensagem diz "com o administrador, a gestora e uma colaboradora, em 1440 e 390 px, claro e escuro", e esta revisão repetiu esse uso.

## Fora do pedido

- Em 390, com a lista de conversas do Chat respondendo 500, nenhum alerta aparece na tela de entrada do Chat (a lista fica no painel que abre à parte); em 1440 o alerta aparece na lista. O Chat não foi tocado por esta mudança e em 1440 o DOM é igual ao de `5cc9122`; em 390 não comparei com o build antigo. Visto na medida, não investigado.
