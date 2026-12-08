# Review - pesquisa

Revisor: subagente novo (Opus 5.5), em 08/12/2026. Não escreveu o código. Revisado: os commits depois de `4cc0fb4` (`a70cb6c` S1, `2af754d` S2, `1209fef`, `0cefe24`); a árvore estava limpa, sem nada fora de commit. A spec é o `request.md` (os três pedidos) e o `plan.md` aprovado. Nenhum código, teste ou dado do repositório foi alterado nesta revisão; o único arquivo escrito no repositório é este (as capturas ficaram em `.playwright-mcp/`, que o `.gitignore` ignora).

## Veredito

**Aprovado. Nenhum bloqueador.**

Os 26 critérios estão construídos e se comportam como o plano diz. A regra inteira (normalizar, comparar, agrupar, escolher o trecho, ordenar, cortar) mora em `switch/pesquisa.py` e em `Store.search_turns`, onde o `pytest` alcança, e cada regra que a spec nomeia tem teste que cai quando ela é quebrada. No browser, o fluxo dos critérios 21 e 26 funcionou em 1440 px e 390 px, claro e escuro, com movimento reduzido e só pelo teclado. Ficam quatro observações baixas (O1 a O4), nenhuma pede correção antes da tag.

## Como foi conferido

Rodado:

- `python -m pytest` na raiz: 594 passam. `data/switch.db` com a mesma data e o mesmo tamanho antes e depois (só `stat`, o arquivo não foi aberto).
- `npx tsc -b` em `web/`: sem erro. `npm run build`: passa, só com o aviso de pedaço acima de 500 kB, que já existia.
- Mutações numa cópia de `switch/` e `tests/` em `C:\Users\Yang Oliveira\AppData\Local\Temp\claude\s\719958098592\scratchpad\mut`, rodando `tests/test_pesquisa.py` (tabela abaixo).
- Browser pelo MCP `playwright`: o `switch` real (`create_app`) na porta 8067, servindo `web/dist`, com banco descartável em `C:\Users\Yang Oliveira\AppData\Local\Temp\claude\s\719958098592\scratchpad\rev\rev.db`, `SWITCH_DEMO_PASSWORD` sintética e um gateway falso local que devolve texto fixo e 4 + 6 tokens, como o `SpyGateway` de `tests/test_conversas.py`. Nenhum modelo foi chamado. As conversas entraram pelo `Store` antes de subir, com texto sintético: a Ana com quatro (uma de 12 turnos com "aditamento contratual de fornecedor" e "altera prazo" só no turno 2; duas com "rescisão"; uma com "ditames" só no título, gravado direto no banco) e o Bruno com uma de "rescisão". O script é `C:\Users\Yang Oliveira\AppData\Local\Temp\claude\s\719958098592\scratchpad\rev\serve.py`. O servidor foi parado no fim.
- Estados que o banco não tem (resposta atrasada e erro) vieram de `page.route` no browser: o `POST /api/pesquisa` de um texto atrasado 1,5 s, e o de outro texto abortado.
- Helena, administrador e sem sessão: `curl` no `POST /api/pesquisa` da porta 8067 depois de `POST /api/entrar`.

Só lido: a leitura do gestor em "Conversas da equipe" (`web/src/pages/Equipe.tsx:202` usa `<Entra>` sem `ancora`, então sai sem `data-turno` e sem fundo; não aberta no browser nesta revisão), o menu do administrador (`web/src/routes.tsx` fora do diff) e o push para o GitHub (não conferido).

Porta 8000, `data/switch.db` e o Compose não foram tocados.

## O pedido, frase a frase

Plano (primeiro pedido):

- `request.md` com o pedido, `plan.md` com as respostas, seções Design e Sources: existem. P1 a P8 com as respostas do autor e a linha `**Approved**:` preenchida.
- "a regra que filtra e ordena mora numa camada que os testes alcançam, com teste que falha se ela estiver errada": verificado pelas mutações abaixo.
- "Sem RAG e sem chamada a modelo": `switch/pesquisa.py` é texto puro; o `NoGateway` dos testes falha se for chamado.
- "um item novo na Próxima sessão": itens 52 e 53 do `STATE.md`.

Build da S1:

- `switch/pesquisa.py` como função pura com as frases de recusa: feito (`parse_texto`, `search`, `TOO_SHORT`, `TOO_LONG`).
- método só de leitura no `Store` com título e `updated_at`: `Store.search_turns` (`switch/store.py:668`), um `SELECT` filtrado por `c.user_id`, sem `attachment_text`.
- `POST /api/pesquisa` com `_chatter` e o contrato da Surface: `switch/api.py:361-369`, `_chatter` antes de ler o corpo. Conferido no `curl`: Helena 200 `vazio` `true` para "rescisao" (só a Ana e o Bruno têm), administrador 403 "O administrador não pergunta no chat.", sem sessão 401.
- `tests/test_pesquisa.py` com cada critério de 1 a 12 e o caso forte: 67 testes; os exemplos do plano estão lá, inclusive empate, 50 e 51, 40 e 80 exatos, `%`, `_`, regex e o banco inteiro igual antes e depois.
- "Rode mutações ... e diga quais derrubam teste": o builder listou 32 no `plan.md`. Esta revisão refez 17 (abaixo).
- Campo e resultados em `Chat.tsx`, `api.pesquisar` e tipos em `api.ts`: feito.
- "O front não filtra, não ordena, não corta trecho e não acha o termo": `Chat.tsx` só decide se já pode pedir (`searchable`, 2 caracteres depois de reduzir espaços) e desenha `antes`, `achado`, `depois` como vieram.
- "O texto pesquisado vai no corpo do POST ... e não é gravado": `api.ts` manda `{ texto }` no corpo; a lista de pedidos do browser mostra só `POST /api/pesquisa`, sem texto no endereço; o log do servidor de revisão não tem nenhum dos textos pesquisados; o critério 12 é provado pelo teste do banco inteiro.
- `router.py`, `limits.py`, `usage.py`, `routes.tsx` fora do diff, sem tabela, índice ou dependência nova: verificado com `git diff --stat` (nem `web/package.json` muda).
- Cor da marca: decidida com o autor na linha **Settled mid-build:** (regra em `web/src/index.css` com `--ant-color-primary` e `--ant-color-text-light-solid`, sem hex). No browser: amarelo do tema com texto preto no claro e no escuro.
- Frases pela `humanizer`, "Nada encontrado." intacto: a frase aparece igual; a passagem pela skill não dá para conferir daqui. Inferido.
- "Pronto quando": o `plan.md` registra as passadas; esta revisão refez as principais (abaixo).
- AD da porta 1: AD-053.

Build da S2:

- Rolar até o turno e destaque breve; título abre no fim (critério 22): verificado.
- Conversa já aberta só rola, sem novo `GET` (critério 23): verificado.
- Turno novo refaz a pesquisa e a conversa fica no fim (critério 24): verificado com o gateway falso.
- Abrir pela lista abre no fim (critério 25): verificado pelo código (`abrir(id)` zera `irPara`) e no browser (abrir "ditames" levou ao fim).
- "Nenhuma mudança no switch" na S2: `2af754d` só toca `web/` e `.specs/`.
- Destaque com `motion`, nunca `framer-motion`: `useAnimate` de `motion/react`; `grep` de `framer-motion` em `web/src` vazio. Com movimento reduzido, `useReducedMotion` e `scrollTo` com `behavior: "auto"`.
- Registro do ponto de rolagem na AD-041 por acréscimo: o diff do `STATE.md` mexe na AD-041.
- Fora do escopo (o foco da lista e o "Clear" dos outros campos): não foram mexidos.

Nomes da origem: a procura do `CLAUDE.local.md` nas linhas acrescentadas pelo diff não achou nada.

## As regras e os testes que as seguram

Cada linha é uma mutação aplicada à cópia; "cai" quer dizer que ao menos um teste de `tests/test_pesquisa.py` falhou.

| Regra (critério) | Mutação | Resultado |
| --- | --- | --- |
| sem acento (2) | não tirar o sinal combinante | cai |
| sem caixa (2) | sem `casefold` | cai |
| espaços reduzidos no texto guardado (2, 7) | comparar no texto sem reduzir | cai |
| mínimo 2 (3) | mínimo 1 | cai |
| só as próprias (4) | `search_turns` pelo setor da pessoa | cai |
| guarda do administrador (5) | `_viewer` no lugar de `_chatter` | cai |
| ordem (6) | crescente | cai |
| empate por id (6) | ordenar só por `updated_at` | cai |
| `turnos_com_texto` (6) | sempre 1 | cai |
| turno mais recente (7) | o de menor id | cai |
| 40 antes (7) | 41 | cai |
| "…" à direita (7) | sem reticências | cai |
| só no título (8) | sem o título | cai |
| `total` antes do corte (9) | `total` limitado a 50 | cai |
| sem o texto do PDF (1) | `attachment_text` só em `pesquisa.py` | **não cai**: o `Store` não lê a coluna, então a linha não tem o campo |
| sem o texto do PDF (1) | `attachment_text` em `pesquisa.py` e no `SELECT` do `Store` | cai |
| base | nenhuma | 67 passam |

A regra do PDF mora no `SELECT` de `Store.search_turns`, e o teste `test_does_not_search_inside_the_pdf_text` passa pela rota e pelo banco, então ele cai quando a coluna entra na leitura. A mutação que só mexe em `pesquisa.py` sobrevive porque o campo nunca chega ali. Não é uma falha: a regra tem uma camada só, e é a que o teste alcança.

O critério 12 (não grava) é seguro por um retrato de todas as tabelas antes e depois, menos `sessions`, mais a procura do texto em todas elas, inclusive `sessions`. Ele cai se a rota gravar evento ou mexer em `updated_at`.

Critérios 13 a 26 são de tela e não têm teste automatizado: o `web/` não tem executor (fora do escopo no plano, item 44). Foram usados no browser.

## No browser

Sem capturas no pedido: a comparação é com o texto dos critérios e o Gate.

| Largura, modo | O que foi feito | Resultado |
| --- | --- | --- |
| 1440, claro | "rescisao" digitado tecla a tecla | um só `POST /api/pesquisa` (pausa de 300 ms), "2 conversas encontradas", título, "Sua pergunta:"/"Resposta:", o termo marcado em amarelo com texto preto, data por `when`; a conversa do Bruno não aparece |
| 1440, claro | abrir o segundo resultado | os turnos daquela conversa, `aria-current` no resultado, texto e resultados mantidos |
| 1440, claro | limpar o campo | as quatro conversas de volta, sem novo `GET /api/conversas` |
| 1440, claro | "aditamento", abrir o resultado | turno 2 à vista (2 a 4 na janela), turno 12 fora; fundo do destaque 1 por ~0,4 s e 0 aos ~1,4 s, animado |
| 1440, claro | pergunta nova com "aditamento" | `POST .../turnos` e logo um `POST /api/pesquisa`; o resultado diz "em 2 turnos"; o painel no fim, com o turno novo à vista |
| 1440, claro | "altera prazo", abrir o resultado da conversa já aberta | só `POST /api/pesquisa`, nenhum `GET /api/conversas/1`; turno 2 à vista |
| 1440, claro | "ditames" (`onde` "titulo") | rótulo "Título:", a conversa abre no fim, sem destaque |
| 390, escuro, movimento reduzido, página recarregada | "fornecedor" no painel "Conversas", abrir | o painel fecha; turno 2 à vista e 12 fora desde a primeira medida; fundo 1 sem animação WAAPI até ~1,6 s, depois 0; `scrollTop` parado desde a primeira medida |
| 1440, escuro | "aviso" atrasado 1,5 s, depois "multa" | a lista fica com o resultado de "multa" (critério 19) |
| 1440, escuro | "zzfalha" com o pedido abortado | `BlockError` no bloco da lista, "Não foi possível carregar." e "Tentar de novo"; a conversa aberta ao lado não mudou; "Tentar de novo" refez e mostrou o ícone, "Nada encontrado." e o próximo passo |
| 1440, claro, só teclado | foco no campo, digitar, Enter, Tab, Tab, Tab, Enter | Tab passa por "Limpar a pesquisa" e pelos dois resultados; depois do Enter o foco fica no botão do resultado, agora com `aria-current`, contorno sólido de 2,4 px |

Gate do `DESIGN.md`: elemento focal (o trecho com o termo marcado), carregando em `Skeleton` no formato das linhas, vazio com ícone e próximo passo, erro por bloco, foco visível, claro e escuro, sem hex no componente, ícones de `@ant-design/icons`, animação só no fundo do turno e nas entradas que já existiam. Passa.

A única entrada de console foi o 401 da verificação de sessão na tela de entrada, que já existia antes da feature.

## Observações (baixas, sem correção pedida antes da tag)

- **O1.** Abrir um resultado da conversa já aberta (`Chat.tsx`, ramo do critério 23 em `abrir`) sai antes de `setFalha(null)` e `setAviso(null)`. Se havia um aviso ou uma falha de envio na tela, eles continuam lá enquanto o painel rola até o turno. Nenhum critério pede outra coisa; fica anotado.
- **O2.** A preferência de movimento é lida ao montar (`useReducedMotion` no `Chat` e no `Entra`). O builder já registrou que a troca com a página aberta não foi conferida; esta revisão também só usou a página recarregada.
- **O3.** A regra `.ant-typography mark` em `web/src/index.css` vale para o app inteiro. Hoje só a pesquisa usa `mark`. Foi a escolha do autor no **Settled mid-build:**, no lugar do `ConfigProvider` que o pedido da S1 citava, porque nenhum token do antd 6.7.0 troca essa cor.
- **O4.** O campo vai para "carregando" já na primeira tecla, antes da pausa de 300 ms acabar. O critério 18 pede o `Skeleton` enquanto a pesquisa espera; mostrar durante a pausa está dentro disso, mas a lista pisca para o esqueleto a cada tecla.

Não verificado nesta revisão: o leitor de tela (só o `role="status"` no DOM), "Conversas da equipe" no browser, o menu do administrador no browser, e se o `main` local é igual ao do GitHub.
