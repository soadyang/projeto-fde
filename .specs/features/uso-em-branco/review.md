# Review

Revisão de 2026-12-04, por um subagente que não escreveu o código. Sem `plan.md`: a spec é o `request.md`. O trabalho revisado é o commit `d2698d2` (`web/src/pages/Uso.tsx`, 9 linhas a mais e 3 a menos; o `request.md` novo) mais a linha `**Review:** sent at d2698d2` do `request.md`, que está sem commit.

## Veredito

**Os quatro itens do pedido estão feitos como escritos, com quatro achados.** O defeito do pedido (item nulo em `sectors`, ou resposta sem `sectors`) não deixa mais o app em branco, "Tentar de novo" funciona e a tela com a resposta boa não mudou em nada. Mas a tela em branco ainda existe para outros formatos de resposta 200 (achado 1), o bloco do total do gestor mostra um vazio falso quando o setor dele é o item nulo (achado 2), nenhuma das regras tem teste (achado 3) e o `STATE.md` ainda diz que o defeito está aberto (achado 4). O achado 1 pede uma decisão: entra no passe de correção ou fica registrado como aberto.

## Como foi conferido

Rodado nesta revisão:

- `python -m pytest` na raiz: 252 passando. `npx tsc -b` em `web/`: sem erro.
- Build: `vite build` com `--outDir` numa pasta do scratchpad, para não trocar o `web/dist` que o `switch` em execução serve. O JS gerado é idêntico, byte a byte, ao `web/dist/assets/index-CGpmavFh.js` servido (`cmp`): o que foi usado no browser é o código do `HEAD`.
- Build do front de antes da mudança: `git archive bd828d1 web` extraído no scratchpad e buildado lá (`index-B0lPKY2M.js`). Serviu para duas coisas: reproduzir o defeito e comparar a tela boa de antes com a de agora.
- O app real em `http://127.0.0.1:8020` (banco descartável `review.db`, gateway falso), com script próprio de Playwright (Chromium 1228), em 1440x900 e 390x844, claro e escuro. Script (`run.cjs`, `dbg.cjs`), medidas (`report-*.json`) e capturas (`shots/`) em `C:\Users\YANGOL~1\AppData\Local\Temp\claude\s\841665468250\scratchpad\rev-uso-em-branco\`, fora do repositório.
- Os estados de erro vieram de **stub no browser** (`page.route` em `GET /api/uso`: a resposta real é buscada, alterada e devolvida com 200). O build antigo também foi servido por stub (`/` e `/assets/*` trocados pelos arquivos do scratchpad; a API continuou a real). Nenhum dado foi alterado; a única escrita na cópia descartável foram as sessões das entradas. `data/switch.db` não foi tocado.
- Em cada estado li no DOM: se a raiz do app tem conteúdo, se há cabeçalho e menu (em 390, o botão "Abrir menu"), os títulos dos cards, o texto dos alertas, quantos botões "Tentar de novo", a frase de segurança e se a página transborda na horizontal. Contei os `GET /api/uso` antes e depois de cada clique.

Só lido, não rodado: o diff inteiro e o `Uso.tsx` de ponta a ponta.

Não havia captura no pedido; não há comparação com captura.

## O pedido, frase a frase

| Frase | Resultado | Evidência |
| --- | --- | --- |
| "pode corrigir a tela Uso em branco" | Feito para o caso do pedido; ver achado 1 | No build de `bd828d1`, com o stub, a raiz do app fica vazia (`#root` sem filhos) para administrador e gestor com item nulo e para administrador sem `sectors`; erros `Cannot read properties of null (reading 'slug')` e `... undefined (reading 'map')`. No `HEAD`, com os mesmos stubs, a raiz continua de pé. |
| 1. Item nulo em `sectors`: só o bloco daquele setor mostra o erro com "Tentar de novo" | Feito | Administrador, `sectors[1] = null`: 1 alerta "Não foi possível carregar." com 1 botão "Tentar de novo", no lugar do "Jurídico", entre "Financeiro" e "RH". Igual em 1440 e 390, claro e escuro. |
| 1. Os outros blocos (total, economia, custo por modelo, outros setores) continuam de pé | Feito para o administrador; para o gestor ver achado 2 | Administrador: cards "Empresa no mês", "Economia estimada", "Custo por modelo", "Financeiro" e "RH" com o conteúdo real. Gestor (`sectors[0] = null`, o único setor dele): "Economia estimada" e "Custo por modelo" de pé; o card do total vira "Setor no mês" com "Nenhum setor para mostrar.". |
| 1. O resto do app (menu, cabeçalho) também | Feito | Cabeçalho e menu no DOM nos 8 casos (2 perfis x 2 tamanhos x 2 modos); em 390 o botão "Abrir menu". Frase de segurança presente. Sem transbordo horizontal. |
| 1. Vale para o administrador e para o gestor | Feito | Rodado com `admin@empresa.ficticia` e `gestor.financeiro@empresa.ficticia`. |
| 2. Resposta sem `sectors`: erro com "Tentar de novo" no lugar dos blocos, e o app não fica em branco | Feito para o exemplo; ver achado 1 | Administrador e gestor, 1440 e 390, claro e escuro: nenhum card, 1 alerta com 1 botão, título "Uso", mês, frase de segurança, cabeçalho e menu de pé. Também com `sectors` igual a um texto. |
| 3. "Tentar de novo" pede `GET /api/uso` de novo | Feito | Cada clique gerou exatamente 1 `GET /api/uso` novo, nos 16 casos, com a resposta ainda ruim (o erro volta no mesmo lugar) e com a boa. |
| 3. Com a resposta boa, a tela volta inteira | Feito | Tirado o stub e acionado o botão pelo teclado (foco e Enter): 0 alertas, e os títulos dos cards voltam iguais aos da tela boa lida antes (6 no administrador, 4 no gestor), nos 16 casos. O foco no botão é visível (`shots/nullSector-admin-foco.png`). |
| 4. Com a resposta boa, a tela fica como está, para os três perfis | Feito | Administrador, gestor e colaborador, 1440 e 390, claro e escuro (12 casos), com movimento reduzido para a comparação ser estável: o DOM da raiz do `HEAD` é igual ao do build de `bd828d1`, e a captura de página inteira é igual byte a byte. Sem erro de página. |

Além do pedido, por stub, só em 1440 claro: um item `{}` em `sectors` fica no bloco dele; `models: null` fica no card "Custo por modelo" (já era assim); colaborador com `person: null` mostra o erro no lugar dos blocos, com o app de pé (o `BlockBoundary` novo em volta do `Proprio`).

## Testes das regras

Nenhuma das quatro regras do pedido tem teste. O front não tem executor de teste (aberto no item 20 do `STATE.md`), e os 252 testes do `pytest` não carregam `web/src`. Se qualquer uma das regras estivesse errada, por exemplo se alguém tirasse o `BlockBoundary` de `Uso.tsx:317` ou `:322`, ou voltasse a chave para `sector.slug`, `pytest`, `tsc -b` e o build continuariam passando. A única prova é o uso no browser, desta revisão e da sessão que fez a mudança. Ver achado 3.

## Achados

### 1. A tela em branco continua para outros formatos de resposta 200 (médio; pede decisão)

Com `GET /api/uso` respondendo 200 e o corpo `null`, `{}` ou sem `month`, o app inteiro some de novo, nos três perfis.

- Evidência (stub, 1440 claro, `report-extra.json`): administrador com corpo `null`, `{}` e sem `month`; gestor sem `month`; colaborador com corpo `null` e sem `month`. Nos seis casos `#root` fica sem filhos, sem cabeçalho e sem menu. Erros: `Cannot read properties of null (reading 'month')` e `Cannot read properties of undefined (reading 'split')`.
- Causa (lido): `Uso.tsx:303` chama `monthLabel(load.data.month)` no corpo do componente `Uso`, fora de qualquer `BlockBoundary`. O `Footer` (`Uso.tsx:368`, lê `load.data.safety` em `:381`) também está fora, e com corpo `null` quebraria do mesmo jeito se a linha 303 não quebrasse antes.
- Contra o pedido: o item 2 fala da "parte de baixo da tela" e dá "sem `sectors`" como exemplo, e isso está feito. O mês fica no cabeçalho da tela, então estes casos estão fora da letra do item 2. Mas o pedido do usuário é "corrigir a tela Uso em branco" e o Gate citado é "Erro. Por bloco, não por página", e para estes formatos a tela ainda fica em branco. Como no caso do pedido, a API de verdade não devolve isso.
- Decisão para o passe: cobrir estes formatos agora, ou registrar no `STATE.md` como aberto.

### 2. Gestor com o setor nulo: o card do total mostra um vazio falso, e no escuro o texto mal se lê (pequeno)

Com `sectors[0] = null` para o gestor, o card focal perde o nome do setor e mostra um estado vazio em vez do total ou do erro.

- Evidência (stub; `shots/nullSector-gestor-1440-dark.png`, `shots/nullSector-gestor-390-light.png`): título "Setor no mês", ilustração padrão do `Empty` e "Nenhum setor para mostrar.". A resposta do stub tem o total do setor nos outros campos (a economia e o custo por modelo aparecem), então a frase diz que não há setor quando o que houve foi um dado que não deu para desenhar. No escuro o card é amarelo e a frase do `Empty` aparece quase da cor do fundo; isso foi visto na captura, o contraste não foi medido.
- Causa (lido): `Uso.tsx:391` usa `data.sectors[0]` como total do gestor; com o item nulo, `:396` cai em "Setor" e `:399` devolve o `Empty`. Esse código já existia; antes da mudança o estado não era alcançável, porque a tela quebrava antes.
- Contra o pedido: o item 1 diz que "o total" continua de pé e que vale para o gestor. O card continua, mas sem o total e com uma frase que não é verdadeira para o caso. O vazio também não segue o Gate (ícone e próximo passo).

### 3. Nenhum teste para as regras (pequeno, já conhecido)

O `CLAUDE.md` pede que o conserto de bug comece por um teste que reproduz o bug. Não há: o front não tem executor de teste. O commit diz que o defeito foi reproduzido no browser antes da correção, e esta revisão reproduziu de novo com o build de `bd828d1`. A falta do executor já está aberta no item 20 do `STATE.md`; aqui ela deixa as quatro regras sem nada que falhe numa regressão.

### 4. O `STATE.md` ainda diz que o defeito está aberto (pequeno)

O item 20 da "Próxima sessão" (`.specs/STATE.md:80`) lista entre os abertos que "a tela 'Uso' do administrador fica em branco em vez de o erro ficar num bloco". O commit `d2698d2` não tocou o `STATE.md`. Falta registrar que isso foi fechado e o que ficou aberto (achados 1 e 2, conforme a decisão).

## Observações, sem pedir mudança

- O erro do setor é um alerta solto entre os cards, sem o nome do setor (o item nulo não tem nome para mostrar). Quem lê não sabe qual setor falhou. O pedido não pede o nome.
- "Tentar de novo" num bloco recarrega a tela inteira (os blocos voltam ao `Skeleton` por um instante). É o mesmo comportamento dos outros blocos de "Uso" e bate com o item 3.
- O commit tem autor e mensagem em pt-BR como o repositório pede, e nenhum termo da origem aparece no diff nem na mensagem (procurado com o `grep` do critério 27).

## Fora do pedido

- Em 390 px, no cabeçalho do card de setor, o custo fica por cima do nome do setor ("Financeiro" aparece cortado; `shots/nullSector-admin-390-dark.png`). O card não foi tocado por esta mudança e o DOM da tela boa é igual ao de `bd828d1`, então já era assim.
- Sair de "Uso" e voltar em menos de 160 ms (o tempo da saída da rota) não pede `GET /api/uso` de novo: a tela não chega a desmontar. Visto ao montar o script; não é desta mudança.
