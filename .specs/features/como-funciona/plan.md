# Como funciona

**Approved**: 2026-12-08 - user: "concordo, vamos recomendado, aprovado."
**Build:** S1 (critérios 1 a 17) construída em 08/12/2026 no Opus 5.5. `switch/jornada.py` (novo): `build()` sem banco, com os seis passos, as três rotas, a `regra` e `frase_seguranca`; lê `SIMPLE_LIMIT` de `switch/router.py`, `SAFETY`, `EVENT_LABEL` e `SUMMARY_TYPES` de `switch/usage.py` e `REFUSAL` de `switch/pdf.py`; escreve os oito motivos, os 80% e os 100%, as palavras de exemplo e `REGISTRO_COLUNAS` (cada coluna de `usage_events` e o dado que a página diz que ela guarda). `GET /api/como-funciona` em `switch/api.py`, só com `_viewer` (porta 1, AD-054). `tests/test_jornada.py`, 15 testes: o mesmo corpo byte a byte para Ana, Helena e o administrador e nenhum dado da pessoa nele; 401 sem sessão e nenhuma linha nova em `usage_events` para os três perfis; os oito motivos por `decide`, um exemplo de cada; `onde` e nenhum apelido nem nome de produto ou fornecedor (os de `RATES`, dos apelidos e de `litellm/config.yaml`); `gasta_limite` com turnos de verdade pelo gateway falso (número e simples não mexem em `gasto`, forte sobe pelos tokens, no limite só a forte dá 429); 200 e 201 caracteres e cada palavra de exemplo em `KEYWORDS`; 799/800/999/1.000 em `account_view` e `forte_block`; a sentinela na pergunta, no anexo e na resposta sem aparecer em coluna nenhuma de `usage_events`, e as colunas iguais a `REGISTRO_COLUNAS`; `SAFETY` igual em `/api/como-funciona`, `/api/sessao` e `/api/uso`. No front: `web/src/pages/ComoFunciona.tsx` (novo), `api.comoFunciona` e o tipo `ComoFunciona` em `web/src/api.ts`, o item "Como funciona" com `NodeIndexOutlined` como último do menu dos três perfis em `web/src/routes.tsx`, a página em `web/src/components/Shell.tsx` e `ROTA` exportado de `web/src/components/Turno.tsx` para o ícone da rota (A8, sem mudar o que o chat e a leitura desenham). Nenhum teste existente mudou; `switch/router.py`, `switch/limits.py`, `switch/usage.py` e o esquema ficaram fora do diff. Dois ajustes que o browser pediu, só nesta página: o título do passo foi para dentro do conteúdo (com `title`, o `Timeline` põe o título numa coluna à parte, na metade da largura), e o ícone do último item ganhou o tamanho dos outros (o `Timeline` fixa `current` no último item e o Steps de baixo o desenha com 10 px). As frases passaram pela `humanizer` sem mudança. Rodado: `python -m pytest` (609 passando, eram 594; `data/switch.db` com a mesma data e tamanho, só `stat`); 24 mutações numa cópia no scratchpad, todas derrubam teste (em `switch/jornada.py`: o número da simples, um motivo a menos e um a mais, `onde`, `gasta_limite` da simples e da forte, 75% e 99%, a coluna do custo, a frase de segurança, o apelido do modelo no texto, palavra fora de `KEYWORDS`, a ordem dos passos, o passo do limite sem "continuam respondendo", o registro sem "anexo recusado", a frase da simples sem o número; em `switch/api.py`: sem guarda, com `_chatter`, com o nome da pessoa no corpo; e as regras que a página conta: `SIMPLE_LIMIT` 250 e o motivo da simples em `router.py`, o aviso a 70% em `conversa.py`, `>` no lugar de `>=` em `limits.py`, uma coluna de texto nova em `usage_events`); `npx tsc -b`; `npm run build`; o fluxo do critério 17 no browser pelo MCP `playwright`, com o `switch` real de `create_app` na porta 8093, banco descartável no scratchpad, `SWITCH_DEMO_PASSWORD` sintética e gateway falso de texto fixo, parado no fim: 1440 e 390 px, claro e escuro, a Ana entrando pela senha, abrindo "Como funciona" pelo menu, `ol` com seis `li`, as três rotas lado a lado em 1440 e empilhadas em 390, sem rolagem horizontal; a varredura de cor azul no DOM rodou no escuro em 1440 px e não achou nenhum elemento, e o claro foi conferido nas capturas; a frase igual à do botão "Segurança" do chat e à do rodapé de "Uso"; "Registros" da Ana com o mesmo turno antes e depois; Helena e administrador pelo "Trocar de pessoa", com o mesmo texto na página e o item por último e ativo; uma passada só de teclado em 390 px (Tab até "Abrir menu", Enter, Tab até o menu, setas até "Como funciona", Enter), com o anel de foco visível; carregando (`Skeleton` com a resposta atrasada), erro por bloco (500 simulado, título da AD-043, menu e cabeçalho de pé) e "Tentar de novo" pelo teclado, que pede de novo e mostra a página; movimento reduzido: só a opacidade muda e o `transform` fica `none`, e sem a preferência os passos sobem 16 px. Só lido, sem rodar: nada; o Compose, a porta 8000 e qualquer pergunta a modelo ficaram de fora
**Settled mid-build:** none
**Review:** sent at c26b989
**Fix pass:** done - só a O1, pela decisão do autor ("O1 entra, só no teste; O2 e O3 ficam."). `tests/test_jornada.py` ganhou `test_card_sentences_agree_with_where_and_limit`: para cada uma das três rotas de `GET /api/como-funciona`, `responde` diz "na máquina" (e não "de fora") quando `onde` é `"maquina"` e "de fora" (e não "na máquina") quando é `"fora"`, e `limite` começa com "Não gasta" se e só se `gasta_limite` for falso. Nenhum teste existente perdeu asserção; `switch/` e `web/` fora do diff. O teste passa com o código de hoje. Numa cópia de `switch/`, `tests/` e `litellm/` no scratchpad, rodando `tests/test_jornada.py`: M3 (`limite` da simples vira "Gasta o limite do mês.") derruba o teste novo, 1 falha e 15 passando; M4 (`responde` da rota de número vira "Um modelo de fora responde.") derruba o teste novo, 1 falha e 15 passando. Rodado: `python -m pytest` (610 passando, eram 609; `data/switch.db` com a mesma data e tamanho, só `stat`), `npx tsc -b` e `npm run build` em `web/`, sem mudança no front. O2 e O3 ficam como estão. Sem browser, porque a tela não muda; nenhuma pergunta a modelo; o Compose e a porta 8000 não foram tocados.

## Ordem

É o quarto dos seis itens da fila, lida de trás para frente (`.prd/chat-corporativo-com-switch.md:73`, AD-047). A tela inicial, o cadastro de pessoas e a pesquisa fecharam. Depois deste vêm a tela de modelos e a vitrine. Se sair no corte, o PRD deixa o diagrama na apresentação (`:73`) e a página passa para Out com o motivo (`:75`).

## Problem

Quem usa o chat vê, em cada turno, a rota, o motivo e os tokens, mas não tem onde ler a regra inteira: por que uma pergunta curta com a palavra "contrato" foi para a rota forte, o que acontece quando o limite acaba, o que fica guardado no registro e o que não fica. A frase de segurança existe em dois lugares, atrás do botão "Segurança" do chat (`web/src/pages/Chat.tsx:468-482`) e no rodapé de "Uso" (`web/src/pages/Uso.tsx:390-391`), e o administrador, que não tem chat, só a lê no rodapé. O PRD pede uma página "Como funciona", aberta a todos os perfis, com o diagrama da jornada de uma mensagem e a frase (`:45`, `:125`), e ela não existe em nenhuma camada: nem rota no `switch`, nem tela, nem item de menu.

Quando isto sair: qualquer pessoa, de qualquer perfil, abre "Como funciona" pelo menu e lê os seis passos de uma mensagem, da pergunta à resposta, com a regra de cada rota como o código a aplica, e a frase de segurança inteira, sem clicar em nada.

## Levantamento

O diagrama descreve o que o código faz hoje. Cada passo, com o lugar do `switch` que o faz:

| Passo | O que acontece | Onde |
| --- | --- | --- |
| 1. Pergunta | A pessoa envia a mensagem e, se quiser, um PDF de texto, numa conversa dela. O arquivo que não é PDF de texto é recusado no envio, com "Só aceito PDF de texto. Este arquivo não pôde ser lido.", e fica um "anexo recusado" no registro. O administrador não pergunta | `switch/api.py:291-308` (a pergunta); `:273-289` e `switch/pdf.py:5`, `:12` (o anexo e a recusa); `switch/api.py:649-656` (`_chatter`) |
| 2. Escolha da rota | `decide` testa nesta ordem: CPF ou CNPJ formatado na mensagem, no anexo ou na conversa anterior é rota de número; senão, pedido sem anexo, com até 200 caracteres e sem palavra de análise é rota simples; o resto é rota forte. A conversa anterior são a pergunta, o texto do anexo e a resposta de cada turno gravado. A rota e o motivo saem para a tela antes de o modelo ser chamado | `switch/router.py:35-41` (a ordem); `:4-5`, `:44-58` (número e os seis motivos); `:8-22`, `:70-76` (simples: `KEYWORDS`, `SIMPLE_LIMIT`); `:41` (forte); `switch/conversa.py:19-27` (conversa anterior); `:111` (a linha `rota`) |
| 3. Limite | Só a rota forte passa pela conferência. Sem teto no setor, sem limite da pessoa, ou com o gasto do mês na rota forte igual ou acima do limite, a pergunta para aqui: 429 com a frase do bloqueio, um "bloqueado por limite" no registro, e nada entra na conversa. As rotas de número e simples seguem. A partir de 80% a pessoa vê o aviso | `switch/api.py:312-323`; `switch/limits.py:100-111` (`forte_block`), `:9`, `:122` (aviso de 80%); `switch/conversa.py:91`; `switch/store.py:536` (o gasto só conta a rota forte) |
| 4. Modelo | O modelo da rota responde: o local, na máquina, na rota de número; o barato, de fora, na simples; o forte, de fora, na forte. Se o modelo falha, a pessoa lê o erro e nada é gravado | `switch/conversa.py:113-115`; `switch/router.py:23-25`; `switch/pricing.py:4-8` (o local custa zero); `switch/conversa.py:130-132` (a falha) |
| 5. Registro | O evento do turno e o turno com o texto são gravados na mesma transação. O evento guarda quando, quem, o setor, a rota, o motivo, o modelo, os tokens e o custo; a tabela do registro não tem coluna de texto. O texto fica só na conversa. O registro guarda também o que não virou resposta: bloqueado por limite, entrada recusada e anexo recusado | `switch/store.py:778-864` (`add_turn`), `:800-805` (as colunas gravadas); `:974-988` (`usage_events`, e os quatro tipos em `:980`); `switch/pricing.py:14-19` (o custo); `switch/usage.py:424` |
| 6. Resposta | A pessoa recebe a resposta e, no turno, a rota, o motivo, os tokens de entrada e de saída e o custo; a barra do limite vem atualizada na mesma resposta | `switch/conversa.py:133-141`; `:52-71` (`present_turn`); `:78-102` (`account_view`) |

```mermaid
flowchart TD
    P[1. Pergunta e PDF de texto] --> R{2. Escolha da rota}
    R -->|CPF ou CNPJ formatado| N[Rota de número]
    R -->|sem anexo, até 200 caracteres, sem palavra de análise| S[Rota simples]
    R -->|o resto| F[Rota forte]
    F --> L{3. Limite}
    L -->|sem teto, sem limite ou 100%| B[Bloqueio: 429, fica no registro, nada entra na conversa]
    L -->|dentro do limite| M[4. Modelo responde]
    N --> M
    S --> M
    M --> G[5. Registro: evento sem texto, turno com texto]
    G --> A[6. Resposta com rota, motivo, tokens e custo]
```

A frase de segurança é a constante `SAFETY` (`switch/usage.py:16-21`), servida hoje em `frase_seguranca` de `GET /api/sessao` (`switch/api.py:229`) e em `safety` de `GET /api/uso` (`switch/usage.py:340`).

Do que a página precisa e não existe: os motivos estão escritos dentro de `_number_reason` e de `decide`, sem constante; os 80% e os 100% também estão no corpo das funções de `limits.py`. Como esses três arquivos não entram no diff, o módulo novo escreve o que mostra e o teste confere contra o comportamento do código (critérios 3 a 8).

## Shape

Reusa `decide`, `forte_block`, `SAFETY`, `SIMPLE_LIMIT` e `KEYWORDS` como estão, lidos e não alterados, a guarda de sessão `_viewer`, o `Reveal` e o `BlockError` do front, e o menu de `web/src/routes.tsx`; nenhuma tabela, coluna ou dependência entra. As regras que a página conta (os motivos de cada rota, os 200 caracteres, as palavras de exemplo, os 80% e os 100%, o que o registro guarda, qual rota gasta o limite) saem de `switch/jornada.py`, uma função pura sem banco, que o `pytest` alcança; o front não escreve frase de regra, não ordena e não escolhe o que mostrar: desenha os passos e as rotas como vieram.

1. A pessoa clica em "Como funciona" no menu -> `web/src/routes.tsx` (exists) leva a `#/como-funciona`, e `web/src/components/Shell.tsx` (exists) desenha a página
2. `web/src/pages/ComoFunciona.tsx` (new) pede `GET /api/como-funciona`
3. `switch/api.py` (exists) confere a sessão com `_viewer` (exists); qualquer perfil passa
4. `switch/jornada.py` (new) monta os seis passos, as três rotas, os números da regra e a frase, lendo `SIMPLE_LIMIT` de `switch/router.py` (exists) e `SAFETY` de `switch/usage.py` (exists); não lê o banco. `KEYWORDS` é conferido pelo teste, que exige cada palavra de exemplo dentro dele (mudado no build: o módulo não precisa ler a lista para escrever os exemplos)
5. out: a resposta do contrato da seção Surface (door 1); a página mostra o diagrama e a frase de segurança

```mermaid
sequenceDiagram
    participant M as routes.tsx e Shell.tsx
    participant T as ComoFunciona.tsx
    participant A as switch/api.py
    participant J as switch/jornada.py
    participant R as switch/router.py
    participant U as switch/usage.py
    M->>T: 1. #/como-funciona
    T->>A: 2. GET /api/como-funciona
    A->>A: 3. _viewer: sessão
    A->>J: 4. build()
    J->>R: 4. lê SIMPLE_LIMIT
    J->>U: 4. lê SAFETY
    J-->>A: passos, rotas, regra, frase_seguranca
    A-->>T: 5. 200
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | "Como funciona" não existia. Passa a ser a página que conta a jornada de uma mensagem. Não é o diagrama da apresentação da banca, que fica fora. "Jornada" é a de uma mensagem no chat, não a tabela Journey do PRD |
| stored data | nada: a rota não lê nem grava no banco |
| readers | só a página nova. "Uso", "Registros", "Início", "Indicadores" e o chat não leem nada novo. O botão "Segurança" do chat e o rodapé de "Uso" continuam como estão (AD-047) e mostram a mesma `SAFETY` (critério 9) |

Dos módulos que não se reabrem: `switch/router.py`, `switch/limits.py`, `switch/usage.py` e o esquema de `usage_events` ficam fora do diff. `web/src/routes.tsx` e `web/src/components/Shell.tsx` entram: um item de menu e uma página.

Data: none - a rota devolve texto e números fixos do código; nenhuma entidade guardada é lida ou escrita.

New: nothing - read only.

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `GET /api/como-funciona` | nada | `{"passos": [<passo>], "rotas": [<rota>], "regra": <regra>, "frase_seguranca"}` | `200`, `401` com `{"detail"}` | colaborador, gestor e administrador, com a mesma resposta; sem sessão 401 "Entre com seu e-mail e senha." |

`<passo>` é `{"id", "titulo", "texto", "pontos": [<frase>]}`, seis, nesta ordem de `id`: `"pergunta"`, `"rota"`, `"limite"`, `"modelo"`, `"registro"`, `"resposta"`. `pontos` pode vir vazio.

`<rota>` é `{"id", "nome", "quando", "motivos": [<frase>], "responde", "onde", "gasta_limite", "limite"}`, três, nesta ordem de `id`: `"numero"`, `"simples"`, `"forte"`. `nome` é "Rota de número", "Rota simples" ou "Rota forte"; `quando` é a regra numa frase; `motivos` são as frases que o registro grava para a rota; `responde` é o papel do modelo, sem apelido nem fornecedor; `onde` é `"maquina"` ou `"fora"`; `gasta_limite` é booleano; `limite` é a frase que diz se a rota gasta o limite.

`<regra>` é `{"simples_max_caracteres": 200, "palavras_exemplo": [<palavra>], "aviso_percentual": 80, "bloqueio_percentual": 100}`.

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. O contrato de `GET /api/como-funciona` | o formato da seção Surface, com os nomes de campo em português como em `present_turn`, as frases já escritas pelo `switch` e os números da regra também em campos próprios, para o teste os conferir | Texto fixo no front, com a frase vinda de `GET /api/sessao`: nenhum teste perceberia a regra mudar e o diagrama ficar errado (o `web/` não tem executor de teste). Pôr os passos dentro de `GET /api/sessao`: a sessão é pedida em toda carga do app e ganharia um corpo que só uma página lê. Devolver só os números e deixar o front escrever as frases: a frase da regra passaria a existir fora do alcance do `pytest` |

- Nada mais nesta mudança é difícil de desfazer: nenhuma tabela, coluna ou dependência nova, no `switch` ou no `web/`.
- A porta vira AD no `STATE.md` na fatia que a constrói.

## Criteria

Pessoas dos exemplos, todas do elenco fictício: Ana Lima (colaboradora do Financeiro), Helena (gestora do Financeiro) e o administrador. Os textos das perguntas dos testes são sintéticos, e o CPF e o CNPJ deles são números inventados no formato; nenhum modelo é chamado (o gateway dos testes é falso, como em `tests/test_conversas.py`).

### S1: Qualquer pessoa abre "Como funciona" e lê a jornada de uma mensagem e a frase de segurança (P1)

A Ana clica em "Como funciona", o último item do menu, e lê os seis passos, as três rotas com a regra de cada uma e a frase de segurança.

**Acceptance Criteria**

1. WHEN o colaborador, o gestor ou o administrador envia `GET /api/como-funciona` THEN the system SHALL responder 200 com o formato da seção Surface: seis `passos` na ordem `pergunta`, `rota`, `limite`, `modelo`, `registro`, `resposta`, três `rotas` na ordem `numero`, `simples`, `forte`, a `regra` e a `frase_seguranca`; a resposta é a mesma, byte a byte, para os três perfis
   - Ana, Helena e o administrador → o mesmo corpo; nenhum nome, setor, limite ou número de uso da pessoa aparece nele
2. IF não há sessão THEN the system SHALL responder 401 "Entre com seu e-mail e senha."; e WHEN a rota responde, com sessão ou sem, the system SHALL não gravar nada: o número de linhas de `usage_events` fica igual, também para o administrador, que não recebe `access_denied` aqui
3. The system SHALL trazer em `rotas[].motivos` as frases que `decide` devolve como motivo de cada rota, e só elas
   - `numero`: "havia CPF na mensagem", "havia CNPJ na mensagem", "havia CPF no anexo", "havia CNPJ no anexo", "havia CPF na conversa anterior", "havia CNPJ na conversa anterior"; `simples`: "pedido curto e direto"; `forte`: "nenhum dos dois"; o teste roda `decide` com um exemplo de cada um dos oito casos e falha se o motivo devolvido não estiver na rota certa da resposta, ou se a resposta trouxer um motivo que nenhum exemplo produz
4. The system SHALL dizer onde cada rota é respondida sem citar apelido de modelo nem fornecedor: `numero` com `onde` `"maquina"`, `simples` e `forte` com `onde` `"fora"`, e `responde` com o papel do modelo
   - `decide` com CPF formatado → o modelo local, que custa zero em `switch/pricing.py`, e `rotas[0].onde` é `"maquina"`; o texto inteiro da resposta não contém os valores de `LOCAL_MODEL`, `CHEAP_MODEL` e `STRONG_MODEL` nem, sem diferenciar maiúsculas, os nomes de produto e de fornecedor que esses apelidos e o gateway carregam
5. The system SHALL marcar `gasta_limite` `true` só na rota `forte`, e o teste SHALL provar isso com turnos de verdade pelo gateway falso
   - a Ana, com limite definido, faz um turno de número e um simples → `conta.gasto` não muda; faz um forte → sobe pelos tokens do turno; com o gasto igual ao limite, a forte responde 429 e a de número e a simples continuam respondendo
6. The system SHALL devolver `regra.simples_max_caracteres` igual a `SIMPLE_LIMIT` de `switch/router.py`, e cada palavra de `regra.palavras_exemplo` SHALL estar em `KEYWORDS`; `rotas[1].quando` SHALL trazer esse número e essas palavras
   - 200 caracteres, sem anexo e sem palavra de análise → `decide` devolve simples; 201 → forte; "Resuma o contrato." → forte; uma pergunta curta com anexo → não é simples; o teste falha se `SIMPLE_LIMIT` mudar e a frase não
7. The system SHALL devolver `regra.aviso_percentual` 80 e `regra.bloqueio_percentual` 100, iguais ao que o limite faz, e o passo `limite` SHALL dizer os dois números, que só a rota forte é bloqueada, que as outras duas continuam, que o bloqueio fica no registro e que nada entra na conversa
   - limite de 1.000 tokens: gasto de 799 → `account_view` em `normal`; 800 → `aviso`; 999 → `aviso` e `forte_block` devolve `None`; 1.000 → `bloqueio` e `forte_block` devolve a frase; o teste falha se um dos dois números da resposta não for o da fronteira
8. The system SHALL dizer no passo `registro` os oito dados que ficam de cada turno (quando, quem, o setor, a rota, o motivo, o modelo, os tokens e o custo), que o texto da conversa não entra, e os três casos que não viraram resposta (bloqueado por limite, entrada recusada, anexo recusado)
   - depois de um turno com uma palavra-sentinela na pergunta, no texto do anexo e na resposta, nenhuma coluna da linha de `usage_events` traz a sentinela; o conjunto de colunas de `usage_events` é o que o módulo conhece, e o teste falha se uma coluna nova aparecer sem a página saber; os três casos são os tipos de `SUMMARY_TYPES` fora `turn`
9. The system SHALL devolver em `frase_seguranca` a constante `SAFETY`, a mesma de `frase_seguranca` em `GET /api/sessao` e de `safety` em `GET /api/uso`
10. WHEN o colaborador, o gestor ou o administrador abre o menu THEN the system SHALL mostrar "Como funciona" como último item, depois de "Registros"; WHEN a pessoa clica nele, ou aperta Enter com o foco nele THEN the system SHALL abrir a página em `#/como-funciona` e marcar o item como ativo; a ordem dos outros itens não muda
11. WHEN a página abre THEN the system SHALL mostrar o título "Como funciona" e os seis passos numerados de 1 a 6, na ordem da resposta, cada um com `titulo`, `texto` e `pontos` como vieram; a tela não escreve frase de regra própria
12. The system SHALL mostrar, no passo da rota, as três rotas na ordem da resposta, cada uma com o nome, o ícone que o chat usa para ela, `quando`, os `motivos`, `responde` e `limite`; a rota forte, a que gasta o limite, é a que leva o amarelo com texto `on-accent`, e a diferença também está escrita em `limite`, não só na cor
13. The system SHALL mostrar a frase de segurança inteira, igual a `frase_seguranca`, com o título "Segurança", sem a pessoa clicar em nada e sem botão de fechar
14. WHILE a página espera a resposta the system SHALL mostrar um `Skeleton` no formato da página (o título, a lista de passos e o bloco da frase); IF a chamada falha THEN the system SHALL mostrar o erro no bloco do conteúdo, com o título da AD-043 e "Tentar de novo"; WHEN a pessoa usa "Tentar de novo" THEN the system SHALL pedir `GET /api/como-funciona` de novo e mostrar a página; o menu e o cabeçalho ficam de pé nos dois casos
15. The system SHALL desenhar os passos como uma lista ordenada (`ol` com seis `li`), para o leitor de tela anunciar "lista com 6 itens" e ler, em cada item, o título, o texto, os pontos e, no segundo, as três rotas pelo nome; nenhum texto da página é imagem ou canvas
16. WHEN a página entra THEN the system SHALL trazer cada passo com a entrada ao rolar que o front já tem (`Reveal`), uma vez; com `prefers-reduced-motion`, só a opacidade anima e nada se desloca; nenhum componente do antd é reanimado
17. WHEN a fatia é usada no browser, em 1440 px e em 390 px, no claro e no escuro, só com teclado numa das passadas THEN the system SHALL passar no Gate do `DESIGN.md` neste fluxo: a Ana entra, abre "Como funciona" pelo menu, lê os seis passos e a frase; em 1440 px as três rotas ficam lado a lado, e em 390 px empilhadas, sem rolagem horizontal; a Helena e o administrador abrem a mesma página e leem o mesmo texto; a frase é a mesma do botão "Segurança" do chat e do rodapé de "Uso"; "Registros" da Ana mostra os mesmos eventos de antes de abrir a página

## Design

Nenhuma captura veio com o pedido. A página segue o `DESIGN.md` e o que as telas do `web/` já desenham; o Gate fecha a fatia. Sem captura, o plano diz o que se vê e o que se faz; onde cada coisa fica é do build.

| Peça | Elemento focal (o que se lê em dois segundos) | Padrões compostos | Motion | Estados |
| --- | --- | --- | --- | --- |
| Os seis passos | a linha numerada de 1 a 6, da pergunta à resposta | `Timeline` do antd na vertical, com `items` de `title`, `content` e `icon`; o cabeçalho de página como em `web/src/pages/Inicio.tsx:45` (`Typography.Title` nível 2); o padrão de passos com `Timeline` do showcase (`showcase/src/pages/media-parts/Viewer.tsx`, a conferir no build) | `Reveal` no conteúdo de cada passo (`web/src/components/motion.tsx:22`), com o índice do passo; o antd não anima a entrada do `Timeline` | carregando: `Skeleton` no formato da lista; erro: `BlockError` (`web/src/pages/Uso.tsx:23`) |
| As três rotas (passo 2) | **o elemento focal da página**: três cartões, um por rota, e o da rota forte em amarelo | `Row` e `Col` com `xs={24}` e `lg={8}` (`web/src/pages/Inicio.tsx:65-67`), `Card`, a etiqueta e o ícone da rota do chat (`web/src/components/Turno.tsx:13-17`, `:32-49`); no escuro o cartão da forte é o `card-highlight-dark`, no claro os três são brancos e o amarelo fica na etiqueta da forte (`Turno.tsx:36`) | entram com o passo; nada próprio | os do bloco |
| A frase de segurança | a frase inteira, com o ícone de segurança | `Alert` `type="info"` com `showIcon`, `icon` de `SafetyCertificateOutlined`, `title` "Segurança" e a frase em `description`, como no chat (`web/src/pages/Chat.tsx:480`), sem `closable` | nenhum | os do bloco |

A página não tem estado vazio: a resposta traz sempre os seis passos, e o plano não inventa um. Não tem estado sem permissão: os três perfis a abrem. Nenhum gráfico entra, e `@ant-design/charts` segue fora do `web/`. Cor só de `token`, `palette` ou `useAccents()`; o amarelo aparece como preenchimento com texto `on-accent`, e os pares usados (`card-highlight-dark`, a etiqueta da rota forte, os `alert-info-*`) já estão no frontmatter do `DESIGN.md` e em `tests/test_design_tokens.py`. As frases da resposta (títulos, textos, pontos, `quando`, `responde`, `limite`) passam pela `humanizer` no build, sem mudar a frase de segurança, os motivos do registro nem os números. Os nomes de terceiros não aparecem (critério 4).

## Out of scope

| Excluded | Why |
| --- | --- |
| O diagrama da apresentação para a banca | o pedido: "O diagrama da apresentação para a banca é outra coisa e fica fora deste plano" |
| Números de quem abriu a página (turnos por rota do mês, o limite da pessoa) | resposta do autor em 08/12/2026: "Igual para todos (Recomendado)"; esses números já estão em "Início" e "Uso" |
| Apelido do modelo e nome do fornecedor | resposta do autor: "Só o papel (Recomendado)"; o lugar dos três modelos é a tela de modelos, a próxima da fila |
| SVG próprio, fluxograma em canvas e `@ant-design/charts` | resposta do autor: "Timeline e cartões do antd (Recomendado)"; `@ant-design/charts` seria dependência nova no `web/` |
| Exemplo que acende o caminho, passo a passo animado | resposta do autor: "Só a entrada ao rolar (Recomendado)" |
| As saídas que não viram resposta desenhadas como ramos próprios | resposta do autor: "Seis passos (Recomendado)"; o bloqueio é dito no passo do limite e as três saídas no passo do registro |
| A lista inteira das onze palavras de análise | resposta do autor: "Regra com os números (Recomendado)", com três ou quatro exemplos |
| Mudar `switch/router.py`, `switch/limits.py`, `switch/usage.py` ou o esquema de `usage_events`, inclusive para tirar os motivos e os percentuais para constantes | o pedido: a regra não se reabre e esses arquivos ficam fora do diff; o teste confere o comportamento |
| Tirar a frase do botão "Segurança" do chat ou do rodapé de "Uso" | AD-047: a frase fica onde está, e "Como funciona" também a traz |
| Experimentar uma pergunta na página e ver a rota (chamar `decide` pela tela) | capacidade nova; o chat já mostra a rota de cada pergunta |
| Teste automatizado de tela | o `web/` não tem executor de teste (item 44 do `STATE.md`); a tela se usa no browser pelo MCP `playwright` |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| P1. Passos e ordem | seis, na ordem do código: pergunta, escolha da rota, limite, modelo, registro, resposta | resposta do autor: "Seis passos (Recomendado)" | y |
| P2. Quanto da regra | cada rota com o motivo do registro, onde é respondida e se gasta o limite; a simples com "sem anexo, até 200 caracteres, sem palavra de análise" e exemplos; o limite com 80% e 100%; o que o registro guarda e que o texto não entra | resposta do autor: "Regra com os números (Recomendado)" | y |
| P3. De onde vêm o texto e a frase | `GET /api/como-funciona`, montado num módulo novo do `switch`, com a frase `SAFETY` na mesma resposta | resposta do autor: "Rota nova no switch (Recomendado)" | y |
| P4. Página por pessoa | igual para todos | resposta do autor: "Igual para todos (Recomendado)" | y |
| P5. Como o diagrama é desenhado | `Timeline` do antd na vertical e, no passo da rota, três cartões lado a lado em 1440 px e empilhados em 390 px | resposta do autor: "Timeline e cartões do antd (Recomendado)" | y |
| P6. Animação | só a entrada ao rolar, com o `Reveal` que já existe | resposta do autor: "Só a entrada ao rolar (Recomendado)" | y |
| P7. Menu | último item nos três perfis, depois de "Registros" | resposta do autor: "Último, nos três perfis (Recomendado)" | y |
| P8. Nomes dos modelos | só o papel: modelo local, na máquina; modelo barato, de fora; modelo forte, de fora | resposta do autor: "Só o papel (Recomendado)" | y |
| A1. Nomes | a rota é `GET /api/como-funciona`, o módulo `switch/jornada.py`, o teste `tests/test_jornada.py`, a página `web/src/pages/ComoFunciona.tsx`, a chave do menu `como-funciona` | seguem os nomes em português das rotas e telas que existem | n |
| A2. Palavras de exemplo | "contrato", "parecer", "relatório" e "análise" | são as que uma pessoa do Financeiro ou do Jurídico mais escreve; a lista inteira fica fora (P2) | n |
| A3. Ícone e rótulo do menu | "Como funciona", com `NodeIndexOutlined` | um caminho com nós, que não repete ícone do menu de hoje | n |
| A4. Quem escreve as frases | o `switch`; a redação final é do build, pela `humanizer`. Não mudam: `SAFETY`, os oito motivos e os números | o front não escreve frase de regra (P3) | n |
| A5. A quem a página fala | "a pessoa", em terceira pessoa, porque o administrador a lê e não pergunta no chat; o bloqueio é dito como no PRD (`:141`): quem aumenta o limite é o gestor do setor | uma página só para os três perfis (P4) | n |
| A6. A ordem do menu | continua em `web/src/routes.tsx`, sem teste automatizado, conferida no browser com os três perfis | é como os outros itens entraram; mover o menu para o `switch` é outra mudança | n |
| A7. Larguras | 1440 px e 390 px, claro e escuro | o Gate do `DESIGN.md` | y |
| A8. O ícone da rota | o mesmo do chat; se o build precisar exportar `ROTA` de `web/src/components/Turno.tsx`, o arquivo entra no diff sem mudar o que o chat e a leitura do gestor desenham | uma rota tem a mesma cara nas duas telas (AD-041) | n |
| A9. Vazio e sem permissão | a página não tem nenhum dos dois | a resposta é fixa e os três perfis entram | n |

**Open questions:** none - all resolved or logged above.

P1 a P8 foram perguntadas ao autor em 08/12/2026, em duas rodadas de quatro, cada uma com a recomendação e o motivo. As oito respostas estão na coluna Rationale, nas palavras da opção que ele escolheu. A aprovação veio depois, no mesmo dia, e está na linha `**Approved**:`. A1 a A6, A8 e A9 são escolhas do assistente; o autor aprovou o plano com elas ("vamos recomendado"), sem responder a cada uma.

## Prazo e corte

Hoje é 08/12; a tag é 12/12. É uma fatia só: uma rota sem banco, um módulo, um arquivo de teste, uma página e um item de menu. A estimativa é o build no dia 09 de manhã e a revisão com o passe de correção no começo da tarde. Sobram a tarde do dia 09, os dias 10 e 11 e a manhã do dia 12 para a tela de modelos, a vitrine, o "Uso de preparação" com a decisão do banco da demo, e a conferência final.

Se apertar: sai o `Reveal` (critério 16) e a página aparece parada; o PRD segue atendido (`:45`, `:125`). Se a fatia não fechar até o fim do dia 09, a recomendação é levar a decisão ao autor: pela regra de corte a página sai para Out e o diagrama fica na apresentação (`PRD:73`, `:75`).

## Differences from the source

None - nenhuma captura veio com o pedido; a fonte que vale é o PRD, e o plano não se afasta dele.

## Sources

- `.prd/chat-corporativo-com-switch.md:31`, `:45`, `:73`, `:74`, `:75`, `:125` - binding - a página entre as telas, o que ela traz, a fila, o corte e o que a pessoa vê; `:50-52`, `:60`, `:62`, `:63`, `:133-143`, `:158` - binding - as rotas, o limite, o registro, a frase de segurança e os estados da jornada que a página conta
- `.specs/features/como-funciona/request.md` - binding - o pedido, as seis decisões a perguntar e as restrições
- AD-009 (o bloqueio antes do gateway, 429, `blocked_by_limit`), AD-014 (a simples não gasta o limite), AD-018 (o `switch` é dono das rotas, do limite, do registro e da frase), AD-031 (sessão e o 401), AD-032 (rotas por hash e itens de menu), AD-034 (a linha `rota` antes do modelo, o turno e o evento na mesma transação), AD-035 (`account_view`, 80% e 100%), AD-041 (o turno e a etiqueta da rota num módulo só), AD-043 (o título do erro), AD-047 (a fila, e a frase que "Como funciona" traz) - binding
- Rodado nesta sessão: a leitura de `switch/router.py`, `switch/limits.py`, `switch/conversa.py`, `switch/pricing.py`, `switch/api.py`, `switch/store.py` e `switch/usage.py` nas linhas citadas, e de `web/src/routes.tsx`, `web/src/components/Shell.tsx`, `web/src/components/Turno.tsx`, `web/src/components/motion.tsx` e `web/src/pages/Chat.tsx`; os `grep` das props nos tipos instalados; `python -m pytest` (594 passando em `b2a2605`, com `data/switch.db` na mesma data e tamanho antes e depois, só `stat`); uma busca no MCP `motion`; `validate_plan.py como-funciona` (0 erros, 0 avisos). Não rodado: o browser, o Compose e qualquer pergunta a modelo. `data/switch.db` não foi aberto
- Componentes e props, conferidos nesta sessão nos tipos instalados (`web/node_modules`, `antd` 6.7.0, `@ant-design/icons` 6.3.4), ou no uso que o `web/` já faz e que o `tsc -b` aceita:
  - `Timeline` `items`: `antd/es/timeline/Timeline.d.ts:46`; item `title`: `:20`; `content`: `:21`; `icon`: `:26`; `orientation`: `:44`; `mode`: `:43`; `variant`: `:42`; a raiz `ol` e o item `li`: `antd/es/timeline/Timeline.js:19-20`. Primeiro uso do `Timeline` no `web/`
  - `Steps`, descartado: desenha `div` na raiz e em cada item (`@rc-component/steps/es/Steps.js:67-70`), sem lista para o leitor de tela
  - `Card` `title`: `antd/es/card/Card.d.ts:40`; `size`: `:55`; `styles`: `:66`; `variant`: `:67`; em uso em `web/src/pages/Chat.tsx:451`
  - `Alert` `type`: `antd/es/alert/Alert.d.ts:31`; `title`: `:48`; `description`: `:54`; `showIcon`: `:65`; `icon`: `:75`; em uso em `web/src/pages/Chat.tsx:480`
  - `Tag` `variant`: `antd/es/tag/index.d.ts:30`; `icon`: `:36`; em uso em `web/src/components/Turno.tsx:40`
  - `Row` `gutter`: `antd/es/grid/row.d.ts:12`; `Col` `xs` e `lg`: em uso em `web/src/pages/Inicio.tsx:65-67`
  - `Flex` `vertical`, `gap`, `wrap`, `align`: `antd/es/flex/interface.d.ts:8`, `:14`, `:10`, `:12`
  - `Skeleton` `active`: `antd/es/skeleton/Skeleton.d.ts:33`; `title`: `:40`; `paragraph`: `:41`; em uso em `web/src/pages/Inicio.tsx:70`
  - `Typography.Title` `level`: `antd/es/typography/Title.d.ts:5`; `Typography.Text` `type` e `strong`: `antd/es/typography/Base/index.d.ts:88`, `:96`
  - Ícones em `@ant-design/icons/es/icons/NodeIndexOutlined.d.ts` e `SafetyCertificateOutlined.d.ts`; os das rotas (`CloudServerOutlined`, `ThunderboltOutlined`, `RocketOutlined`) em uso em `web/src/components/Turno.tsx:1`
  - `BlockError`: `web/src/pages/Uso.tsx:23`; `api` e `call`: `web/src/api.ts:144`, `:172`
- Motion: nada novo. `Reveal` (`web/src/components/motion.tsx:22-29`) usa `whileInView` e `viewport={{ once: true }}` e troca a variante por `useReducedMotion`; `MotionConfig reducedMotion="user"` em `web/src/main.tsx:18`. O MCP `motion` devolveu `motion://docs/react/react-accessibility` para `useReducedMotion` e `reducedMotion`; não devolveu página própria de `whileInView`, que fica conferido pelo uso que o `web/` já faz
- `showcase/INDEX.md` (linha do visualizador com `Timeline`, `media-parts/Viewer.tsx`) - referência local, `antd` `^6.7.0`, a mesma versão do front - copia-se o padrão, não o código nem os dados. O arquivo do showcase não foi aberto nesta sessão; abre no build
- Conferido no build (08/12/2026), nos tipos instalados, o que a página usa além da lista acima: `Timeline` `className`: `antd/es/timeline/Timeline.d.ts:37`; `styles` com a chave `itemIcon`: `:40` e `antd/es/steps/index.d.ts:25`; item `key`: `Timeline.d.ts:19`. O token `dotSize` do `Timeline`: `antd/es/timeline/style/index.d.ts:22`, passado por `ConfigProvider` `theme.components` (`antd/es/config-provider/context.d.ts:102`, em uso em `web/src/components/Shell.tsx:122`). `Alert` `role`: `antd/es/alert/Alert.d.ts:67` (`"note"`, para o leitor de tela não anunciar a frase como alerta ao abrir a página). `Skeleton.Avatar` `active` e `size`: `antd/es/skeleton/Element.d.ts:23`, `:21`. `Typography.Title` `level` 3: `antd/es/typography/Title.d.ts:5`. O tom do `Timeline`: sem `color` no item, o ponto não leva classe de cor (`antd/es/timeline/useItems.js:37-45`), e o ícone de cada passo é o número desenhado pela página com `token.colorFillSecondary` e `token.colorText`; a varredura de cor azul no DOM, no escuro em 1440 px, não achou nenhum elemento, e o claro foi conferido nas capturas. A variável `--ant-cmp-steps-icon-size` no `itemIcon` iguala o ícone do último item, que o `Timeline` marca como atual (`antd/es/timeline/Timeline.js:155`). O amarelo do cartão da forte no claro não entrou: no claro o amarelo fica só na etiqueta, como no plano. O padrão do showcase aberto pelo `showcase/INDEX.md`: `showcase/src/pages/media-parts/Viewer.tsx:263-266` (`Timeline` com `items` de `content`); a página não copia o `color` "blue" dele
- Sem confirmação no plano, a conferir no build nos tipos instalados antes de usar: qualquer prop de `Timeline` além das listadas (inclusive as chaves de `classNames` e `styles` para o tamanho do ícone e da trilha), o tom do `Timeline` no tema do app (o `Color` do item cita `blue`, `antd/es/timeline/Timeline.d.ts:8`; nenhum azul padrão pode aparecer), e o par de cor do cartão da rota forte no claro, se o build puser amarelo nele
