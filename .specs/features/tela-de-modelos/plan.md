# Tela de modelos

**Approved**: 2026-12-08 - user: "plano aprovado, vamos com o recomendado."
**Settled mid-build:** none
**Build:** S1 (critérios 1 a 19) construída em 08/12/2026, numa sessão do Opus 5.5, numa fatia e num commit. Feito: `switch/modelos.py` (novo, função pura sem banco: lê os apelidos de `switch/router.py`, `RATES` de `switch/pricing.py` na hora da chamada, as rotas pelo `build()` de `switch/jornada.py` e `format_usd`, `with_brl`, `rate_info` e `MACHINE_NOTICE` de `switch/usage.py`; escreve o papel, o modelo do gateway, a vigência, `responde`, `nota`, "Sem custo por uso" e o 403); `GET /api/modelos` em `switch/api.py` (401 pela `_viewer`, 403 "Só o administrador vê os modelos." sem `_deny`, sem evento); `tests/test_modelos.py` (22 testes, critérios 1 a 9); `web/src/pages/Modelos.tsx` (nova), o tipo `Modelos` e `PrecoModelo` e `api.modelos` em `web/src/api.ts`, a rota `modelos` (`ClusterOutlined`, só admin, entre `pessoas` e `inicio` no `ORDER`) em `web/src/routes.tsx` e a página em `web/src/components/Shell.tsx`. `switch/jornada.py` ficou fora do diff: as rotas vêm de `build()["rotas"]`, que já é público. Fora do diff, como o plano manda: `switch/router.py`, `switch/pricing.py`, `switch/limits.py`, `switch/usage.py`, `litellm/config.yaml`, o esquema e `tests/test_jornada.py`. Nenhum teste existente mudou. As frases novas passaram pela `humanizer`; só a `nota` mudou de redação ("Preço de tabela, o mesmo que o switch usa no custo de cada turno. Fica fixo desde a instalação: o switch não consulta o fornecedor. Esta tela é só de leitura."). No cartão, o front escreve só rótulos ("Entrada", "Saída", "estimado, cotação de", "preço desde"); o `grep` de apelidos, nomes do gateway, "US$" e "R$ " em `Modelos.tsx` não acha nada (critério 12). Uma escolha do build: o cartão amarelo fica com a borda na cor do preenchimento, e não sem borda como em "Como funciona", porque sem ela ficava 1 px desalinhado dos outros dois em 1440 px; "Como funciona" não mudou. Rodado: `python -m pytest` (632 passando, eram 610; `data/switch.db` com a mesma data e o mesmo tamanho antes e depois, só `stat`); 14 mutações numa cópia no scratchpad, e todas derrubam ao menos um teste de `tests/test_modelos.py` (sem a guarda de perfil; o 403 gravando `access_denied`; a ordem trocada; o preço fixo no módulo em vez de `RATES`; o local com "US$ 0,00"; o modelo do gateway errado; `responde` trocado; `limite` escrito à mão; a vigência em todos; sem o real; sem `cotacao`; o papel trocado; um apelido a menos; a nota sem a instalação); `npx tsc -b` e `npm run build` em `web/` (o aviso de chunk acima de 500 kB já existia). No browser, pelo MCP `playwright`, com `create_app` real servindo `web/dist` na porta 8765, banco descartável no scratchpad, senha de demonstração sintética, gateway falso e três turnos sintéticos da Ana (um por rota), parado no fim: entrada e abertura de "Modelos" só com teclado (Tab até o menu, setas, Enter; `#/modelos`, item ativo); menu do administrador Indicadores, Simulador de retorno, Pessoas, Modelos, Limites, Uso, Registros, Como funciona; 1440 px e 390 px, claro e escuro (lado a lado em 1440, empilhados em 390, `scrollWidth` igual a `clientWidth`); contraste medido no texto de cada cartão, com o menor em 6,92:1 no claro (o nome do modelo) e o texto secundário sobre o amarelo no escuro em 13,38:1, porque usa a tinta `on-accent` cheia; com `SWITCH_USD_BRL` 5.50 o real abaixo de cada preço, e sem ela só o dólar; o carregando com três cartões de `Skeleton`; o erro (500 simulado) só no bloco, com menu e cabeçalho de pé, e "Tentar de novo" refazendo a chamada; movimento reduzido com só a opacidade mudando (`transform` `none`), e sem ele os cartões subindo 16 px em escada; os apelidos dos cartões iguais aos de "Custo por modelo" de "Uso" e aos de "Registros" para um turno de cada rota, e o custo do turno forte (US$ 0,00136) batendo com o preço do cartão; "Uso" e "Registros" do administrador com o mesmo texto antes e depois de abrir "Modelos"; Helena e Ana sem o item, com "Esta tela não é do seu perfil" pelo endereço, nenhuma chamada a `/api/modelos` e a saída para "Início". Não rodado: o Compose, a porta 8000, o MCP `motion` e qualquer pergunta a modelo (o `Reveal` foi reusado como está, sem código de animação novo). Sem verificar: o Gate do `DESIGN.md` foi conferido por mim, que escrevi a tela, e não por outro leitor; leitor de tela real não foi usado. A revisão vai numa sessão nova do Opus 5.5, num subagente que não escreveu o código (AD-004).
**Review:** sent at 561f548
**Fix pass:** done - só a O1, pela decisão do autor ("O1 entra, só no teste; O2 fica."), e só no teste: `tests/test_modelos.py` ganhou `test_local_with_free_input_and_paid_output_shows_the_price`, que troca `RATES` do local para entrada 0 e saída 0,10 e confere que `preco` vem preenchido (`saida_label` "US$ 0,10") e `sem_custo` vem `null`. `switch/` e `web/` ficaram fora do diff, e nenhum teste existente perdeu asserção. Numa cópia `git archive HEAD` no scratchpad, a condição de `switch/modelos.py:39` trocada para `if entrada == 0:` derruba o teste novo (1 falha, 22 passando em `tests/test_modelos.py`); sem a mutação, 23 passam. Rodado: `python -m pytest` (633 passando, eram 632; `data/switch.db` só por `stat`, 86016 bytes e 2026-12-07 21:15:13 antes e depois), `npx tsc -b` e `npm run build` em `web/` (o aviso de chunk acima de 500 kB já existia). A O2 ficou como está. Sem browser, porque a tela não muda; nenhuma pergunta a modelo; o Compose e a porta 8000 não foram tocados.

## Ordem

É o quinto dos seis itens da fila, lida de trás para frente (`.prd/chat-corporativo-com-switch.md:73`, AD-047). A tela inicial, o cadastro de pessoas, a pesquisa e "Como funciona" fecharam. Depois deste vem só a vitrine. Se não estiver funcionando no corte de 12/12/2026, a tela passa para Out com o motivo (`:75`); a vitrine sai antes dela.

## Problem

O administrador vê o apelido de cada modelo em três telas: no turno do chat de quem perguntou (`web/src/components/Turno.tsx:126`), em "Registros" (`web/src/pages/Registros.tsx:175`) e em "Custo por modelo" de "Uso" (`web/src/pages/Uso.tsx:282-297`), que soma tokens e custo do mês por apelido. Nenhuma tela diz a ele que rota cada apelido atende, que modelo está por trás do apelido, nem o preço por token que virou aquele custo. Para conferir um custo do registro ele teria de abrir `switch/pricing.py` e `litellm/config.yaml`. O PRD pede a tela de modelos, só leitura, com "os três modelos, a rota que cada um atende e o preço de cada um" (`:44`, `:123`), e ela não existe em nenhuma camada: nem rota no `switch`, nem tela, nem item de menu.

Quando isto sair: o administrador abre "Modelos" pelo menu e lê, em três cartões, cada modelo pelo papel, pelo apelido que o registro grava e pelo modelo configurado no gateway, a rota que ele atende, onde responde, se gasta o limite e o preço por 1 milhão de tokens de entrada e de saída, sem poder mudar nada.

## Levantamento

De onde sai hoje cada coisa que a tela mostra:

| O que | Onde está | O que diz |
| --- | --- | --- |
| Os três apelidos | `switch/router.py:23-25` (`LOCAL_MODEL`, `CHEAP_MODEL`, `STRONG_MODEL`) | `local-qwen`, `cheap-gemini`, `strong-gemini` |
| A rota de cada um | `switch/router.py:35-41` (`decide`) | número responde o local, simples o barato, forte o forte |
| O preço | `switch/pricing.py:3-8` (`RATES`), `:14-19` (`cost_usd`) | dólar por 1 milhão de tokens, entrada e saída: local 0 e 0; barato 0,25 e 1,50; forte 4 e 20. A vigência anotada é só a do forte, 01/12/2026, num comentário (`:3`) |
| O modelo por trás do apelido | `litellm/config.yaml:2-13` | um `model` para cada `model_name`. O `switch` não lê esse arquivo: o Compose o monta só no serviço do gateway (`docker-compose.yml:30`) |
| Onde responde e se gasta o limite | `switch/jornada.py:60-97` (`_rotas`: `onde`, `gasta_limite`, `limite`), conferidos por `tests/test_jornada.py` contra turnos de verdade | número na máquina, sem gastar; simples de fora, sem gastar; forte de fora, gastando |
| O real ao lado do dólar | `switch/usage.py:106-121` (`with_brl`), `:124-128` (`rate_info`), `switch/api.py:750-751` (`_rate`, de `SWITCH_USD_BRL`) | AD-033: todo `X_usd` em texto ganha `X_brl` e `X_brl_label`; `cotacao` é `{"usd_brl", "label"}` ou `null` |
| O formato do dólar | `switch/usage.py:75-82` (`format_usd`) | "US$ 4,00", "US$ 0,25" |
| O aviso da máquina | `switch/usage.py:23` (`MACHINE_NOTICE`) | "custo da máquina não incluído" |
| A guarda de tela do administrador | `switch/api.py:398-402`, `:421-430` (AD-036, AD-046) | 401 sem sessão; 403 com a frase da tela para gestor e colaborador, sem gravar evento |
| A tela fora do perfil, no front | `web/src/components/Shell.tsx:72`, `:215-221` | "Esta tela não é do seu perfil", com a saída |

O que outra tela já mostra disso: o apelido em texto (chat, "Registros", "Uso"); tokens e custo do mês por apelido ("Uso"); o papel de cada modelo, sem apelido nem nome ("Como funciona", AD-054). O preço de tabela, o modelo do gateway e a ligação apelido-rota não aparecem em tela nenhuma.

Do que a tela precisa e não existe no `switch`: o papel de cada modelo numa frase, o modelo do gateway e a data de vigência. `switch/pricing.py`, `switch/router.py` e `litellm/config.yaml` não entram no diff; o módulo novo escreve esses três e o teste os confere contra `decide`, `RATES`, `cost_usd` e o arquivo do gateway (critérios 3 a 6). A vigência só existe num comentário e não tem contra o que ser conferida: o teste garante só que ela aparece no forte e em mais nenhum (critério 8).

## Shape

Reusa `RATES`, `cost_usd`, `decide`, as rotas de `switch/jornada.py`, `format_usd`, `with_brl`, `rate_info` e `MACHINE_NOTICE` como estão, a guarda de tela do administrador, o 403 do `Shell`, o `Reveal`, o `BlockError` e o `ROTA` do front; nenhuma tabela, coluna ou dependência entra. O que a tela mostra (quais modelos, em que ordem, a rota de cada um, o preço e o rótulo dele, o "Sem custo por uso", o real, a nota e a vigência) sai de `switch/modelos.py`, uma função pura sem banco que o `pytest` alcança; o front não calcula, não formata número, não ordena e não escreve nome de modelo: desenha os três cartões como vieram.

1. O administrador clica em "Modelos" no menu -> `web/src/routes.tsx` (exists) leva a `#/modelos`, e `web/src/components/Shell.tsx` (exists) desenha a página
2. `web/src/pages/Modelos.tsx` (new) pede `GET /api/modelos`
3. `switch/api.py` (exists) confere a sessão com `_viewer` (exists) e o perfil: só o administrador passa
4. `switch/modelos.py` (new) monta os três modelos lendo os apelidos de `switch/router.py` (exists), o preço de `switch/pricing.py` (exists), a rota, o lugar e o limite de `switch/jornada.py` (exists), e põe o real pela cotação com `switch/usage.py` (exists); não lê o banco nem o arquivo do gateway
5. out: a resposta do contrato da seção Surface (door 1); a página mostra os três cartões e a nota

```mermaid
sequenceDiagram
    participant M as routes.tsx e Shell.tsx
    participant T as Modelos.tsx
    participant A as switch/api.py
    participant O as switch/modelos.py
    participant R as router.py, pricing.py e jornada.py
    participant U as switch/usage.py
    M->>T: 1. #/modelos
    T->>A: 2. GET /api/modelos
    A->>A: 3. _viewer e perfil: só o administrador
    A->>O: 4. build(cotação)
    O->>R: 4. lê apelidos, RATES e as rotas
    O->>U: 4. format_usd, with_brl, rate_info
    O-->>A: modelos, unidade, nota, aviso_maquina, cotacao
    A-->>T: 5. 200
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | "Modelo" era só o apelido gravado no registro. Na tela nova ele ganha três nomes lado a lado: o papel ("Modelo forte"), o apelido (`strong-gemini`) e o modelo do gateway. O apelido continua sendo o que o registro, "Uso" e o chat mostram; nada nessas telas muda |
| stored data | nada: a rota não lê nem grava no banco |
| readers | só a página nova. "Uso", "Registros", "Indicadores", "Simulador de retorno", "Como funciona" e o chat não leem nada novo. "Como funciona" segue sem apelido e sem nome (AD-054), e `tests/test_jornada.py` continua valendo como está |

Fora do diff: `switch/router.py`, `switch/pricing.py`, `switch/limits.py`, `switch/usage.py`, `litellm/config.yaml` e o esquema. `switch/jornada.py` só entra se o build precisar expor as rotas que hoje são internas, sem mudar o que `GET /api/como-funciona` devolve. `web/src/routes.tsx`, `web/src/components/Shell.tsx` e `web/src/api.ts` entram: um item de menu, uma página e um tipo.

Data: none - a rota devolve texto e números fixos do código, mais a cotação informada na instalação; nenhuma entidade guardada é lida ou escrita.

New: nothing - read only.

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `GET /api/modelos` | nada | `{"modelos": [<modelo>], "unidade", "nota", "aviso_maquina", "cotacao"}` | `200`; `401` e `403` com `{"detail"}` | só o administrador; sem sessão 401 "Entre com seu e-mail e senha."; gestor e colaborador 403 "Só o administrador vê os modelos.", sem evento no registro |

`<modelo>` é `{"id", "papel", "modelo", "rota", "rota_nome", "onde", "responde", "gasta_limite", "limite", "preco", "sem_custo", "vigencia"}`, três, nesta ordem de `rota`: `"numero"`, `"simples"`, `"forte"`. `id` é o apelido que o registro grava; `papel` é "Modelo local", "Modelo barato" ou "Modelo forte"; `modelo` é o modelo configurado no gateway, em texto; `rota_nome` é "Rota de número", "Rota simples" ou "Rota forte"; `onde` é `"maquina"` ou `"fora"`; `responde` é a frase que diz onde ele responde; `gasta_limite` é booleano e `limite` é a frase que o acompanha; `vigencia` é a data desde quando o preço vale, ou `null`.

`preco` é `null` no modelo que não tem custo por token, e então `sem_custo` é "Sem custo por uso". Nos outros, `sem_custo` é `null` e `preco` é `{"entrada_usd", "entrada_label", "saida_usd", "saida_label"}`: o valor em texto com seis casas ("4.000000") e o rótulo pronto ("US$ 4,00"). Com cotação informada, `preco` ganha `entrada_brl`, `entrada_brl_label`, `saida_brl` e `saida_brl_label`, pela regra da AD-033.

`unidade` é "por 1 milhão de tokens". `nota` é a frase sobre a origem do preço. `aviso_maquina` é "custo da máquina não incluído". `cotacao` é `{"usd_brl", "label"}` ou `null`.

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. O contrato de `GET /api/modelos` | o formato da seção Surface, com os nomes de campo em português como em `GET /api/como-funciona`, o preço já formatado pelo `switch` e o real pela regra `X_usd` -> `X_brl` e `X_brl_label` da AD-033 | Tabela fixa no front: o preço e a rota passariam a existir fora do alcance do `pytest`, e mudar `RATES` deixaria a tela errada sem teste nenhum cair (o `web/` não tem executor de teste). Pôr os preços dentro de `GET /api/uso`: essa resposta é do mês e do perfil, e ganharia um bloco fixo que só o administrador lê. Ler `litellm/config.yaml` em tempo de execução: o serviço do `switch` não recebe esse arquivo, e montá-lo mexeria no Compose |

- Nada mais nesta mudança é difícil de desfazer: nenhuma tabela, coluna ou dependência nova, no `switch` ou no `web/`.
- A porta vira AD no `STATE.md` na fatia que a constrói, junto com a resposta P1 (o nome do modelo do gateway aparece em texto nesta tela).

## Criteria

Pessoas dos exemplos, todas do elenco fictício: o administrador, Helena (gestora do Financeiro) e Ana Lima (colaboradora do Financeiro). Nenhum modelo é chamado: a rota não pergunta nada a modelo, e onde o teste precisa de um turno o gateway é falso, como em `tests/test_conversas.py`. As cotações dos exemplos são números de teste, postos por `monkeypatch` em `SWITCH_USD_BRL`.

### S1: O administrador abre "Modelos" e lê os três modelos, a rota e o preço de cada um (P1)

O administrador clica em "Modelos", no menu, e lê três cartões: o modelo local, o barato e o forte, cada um com a rota que atende, onde responde, se gasta o limite e o preço.

**Acceptance Criteria**

1. WHEN o administrador envia `GET /api/modelos` THEN the system SHALL responder 200 com o formato da seção Surface: três `modelos` na ordem de `rota` `numero`, `simples`, `forte`, mais `unidade`, `nota`, `aviso_maquina` e `cotacao`
   - a resposta é a mesma em duas chamadas seguidas e não depende do mês, do banco nem de quem é o administrador; nenhum nome de pessoa, setor ou número de uso aparece nela
2. IF não há sessão THEN the system SHALL responder 401 "Entre com seu e-mail e senha."; IF quem pede é gestor ou colaborador THEN the system SHALL responder 403 "Só o administrador vê os modelos."; e nos três casos, como no 200, the system SHALL não gravar nada: o número de linhas de `usage_events` fica igual
   - Helena → 403; Ana → 403; o corpo do 403 traz só `detail`, sem modelo nem preço; nenhum `access_denied` novo (como a AD-036)
3. The system SHALL trazer um modelo para cada apelido de `RATES`, e só eles, com a rota que `decide` dá a cada um
   - o conjunto dos `id` é igual às chaves de `RATES` e a `{LOCAL_MODEL, CHEAP_MODEL, STRONG_MODEL}`; `decide` com um CPF formatado devolve o `id` do modelo de `rota` `numero`, com "Bom dia." o de `simples`, e com uma pergunta de 201 caracteres o de `forte`; o teste falha se um apelido novo entrar em `RATES` sem a tela saber
4. The system SHALL mostrar o preço que cobra: `preco.entrada_usd` e `preco.saida_usd` de cada modelo são os de `RATES`, e são os que `cost_usd` aplica
   - para o barato e o forte, `cost_usd(id, 1_000_000, 0)` é igual a `entrada_usd` e `cost_usd(id, 0, 1_000_000)` é igual a `saida_usd`; forte → "4.000000" e "US$ 4,00" de entrada, "20.000000" e "US$ 20,00" de saída; barato → "0.250000" e "US$ 0,25", "1.500000" e "US$ 1,50"; o teste falha se `RATES` mudar e a resposta não
5. IF os dois preços de um modelo em `RATES` são zero THEN the system SHALL devolver `preco` `null` e `sem_custo` "Sem custo por uso"; nos outros modelos `sem_custo` é `null`; e `aviso_maquina` SHALL ser `MACHINE_NOTICE`, "custo da máquina não incluído"
   - o local → `preco` `null`, e nenhum "US$ 0,00" nem "R$ 0,00" em todo o corpo; o teste, com `RATES` do local trocado para um preço acima de zero, vê o `preco` aparecer e o `sem_custo` sumir
6. The system SHALL trazer em `papel` "Modelo local", "Modelo barato" e "Modelo forte", nessa ordem, e em `modelo` o modelo que `litellm/config.yaml` configura para o apelido
   - para cada `id`, o `model` do `model_name` igual a ele em `litellm/config.yaml` termina com `/` mais o `modelo` da resposta; o teste lê o arquivo do repositório e falha se o gateway trocar de modelo e a tela não
7. The system SHALL trazer, em cada modelo, `rota_nome`, `onde`, `gasta_limite` e `limite` iguais aos da rota de mesmo `id` em `GET /api/como-funciona`, e `responde` SHALL concordar com `onde`
   - local → `"maquina"`, `gasta_limite` falso; barato → `"fora"`, falso; forte → `"fora"`, verdadeiro; `responde` diz "na máquina" (e não "de fora") quando `onde` é `"maquina"`, e "de fora" (e não "na máquina") quando é `"fora"`
8. The system SHALL devolver `unidade` "por 1 milhão de tokens", uma `nota` que diz que o preço é o de tabela usado no cálculo do custo de cada turno, que ele é fixado na instalação e não é buscado no fornecedor, e que a tela é só leitura, e `vigencia` "01/12/2026" no modelo forte e `null` nos outros dois
9. WHERE uma cotação do dólar foi informada, the system SHALL pôr em cada `preco` os campos `entrada_brl`, `entrada_brl_label`, `saida_brl` e `saida_brl_label`, calculados por ela, e devolver `cotacao` com `usd_brl` e `label`; IF a cotação está vazia, inválida ou não é positiva THEN the system SHALL devolver `cotacao` `null` e nenhum campo `_brl`
   - `SWITCH_USD_BRL` "5.50": forte → `entrada_brl_label` "R$ 22,00" e `saida_brl_label` "R$ 110,00"; barato → "R$ 1,375" e "R$ 8,25"; `cotacao.label` "R$ 5,50"; o local continua sem `preco` e sem campo `_brl`; `SWITCH_USD_BRL` vazio, "abc" ou "0" → só o dólar
10. WHEN o administrador abre o menu THEN the system SHALL mostrar "Modelos" depois de "Pessoas" e antes de "Limites"; WHEN ele clica no item, ou aperta Enter com o foco nele THEN the system SHALL abrir a página em `#/modelos` e marcar o item como ativo; a ordem dos outros itens não muda, e o menu do gestor e o do colaborador não ganham o item
11. IF o gestor ou o colaborador abre `#/modelos` pelo endereço THEN the system SHALL mostrar a tela "Esta tela não é do seu perfil" que o `Shell` já tem, com a saída dela, sem pedir `GET /api/modelos`
12. WHEN a página abre THEN the system SHALL mostrar o título "Modelos" e três cartões, na ordem da resposta, cada um com `papel`, o apelido `id`, `modelo`, a rota pelo `rota_nome` com o ícone que o chat usa para ela, `responde` e `limite`; a tela não escreve nome de modelo, preço nem frase de regra: o arquivo da página não contém nenhum dos apelidos nem dos nomes do gateway
13. The system SHALL mostrar, no cartão do barato e no do forte, o preço de entrada e o de saída com os rótulos da resposta, cada um identificado como "Entrada" ou "Saída", e a `unidade` escrita junto; WHERE há `cotacao`, SHALL mostrar abaixo de cada preço "`<X_brl_label>` estimado, cotação de `<cotacao.label>`"; sem `cotacao`, só o dólar; o cartão do forte SHALL mostrar a `vigencia`
14. The system SHALL mostrar, no cartão do local, `sem_custo` no lugar do preço e `aviso_maquina` junto dele, sem valor em dólar nem em real
15. The system SHALL marcar o cartão do modelo cuja rota gasta o limite com o amarelo e texto `on-accent`, como o cartão da rota forte de "Como funciona"; a diferença também está escrita em `limite`, não só na cor
16. The system SHALL mostrar a `nota` inteira, sem a pessoa clicar em nada e sem botão de fechar; a página não tem botão, campo nem ação que mude modelo, rota ou preço
17. WHILE a página espera a resposta the system SHALL mostrar um `Skeleton` no formato da página (o título e três cartões); IF a chamada falha THEN the system SHALL mostrar o erro no bloco do conteúdo, com o título da AD-043 e "Tentar de novo"; WHEN o administrador usa "Tentar de novo" THEN the system SHALL pedir `GET /api/modelos` de novo e mostrar a página; o menu e o cabeçalho ficam de pé nos dois casos
18. WHEN a página entra THEN the system SHALL trazer cada cartão com a entrada ao rolar que o front já tem (`Reveal`), uma vez; com `prefers-reduced-motion`, só a opacidade anima e nada se desloca; nenhum componente do antd é reanimado
19. WHEN a fatia é usada no browser, em 1440 px e em 390 px, no claro e no escuro, só com teclado numa das passadas THEN the system SHALL passar no Gate do `DESIGN.md` neste fluxo: o administrador entra, abre "Modelos" pelo menu e lê os três cartões e a nota; em 1440 px os três ficam lado a lado, e em 390 px empilhados, sem rolagem horizontal; com cotação informada o real aparece, e sem ela só o dólar; o apelido de cada cartão é o mesmo que "Custo por modelo" de "Uso" e "Registros" mostram para um turno da rota daquele cartão; a Helena e a Ana não têm o item no menu e, pelo endereço, veem a tela do critério 11; "Uso" e "Registros" do administrador mostram os mesmos números de antes de abrir a página

## Design

Nenhuma captura veio com o pedido. A página segue o `DESIGN.md` e o que as telas do `web/` já desenham; o Gate fecha a fatia. Sem captura, o plano diz o que se vê e o que se faz; onde cada coisa fica dentro do cartão é do build.

| Peça | Elemento focal (o que se lê em dois segundos) | Padrões compostos | Motion | Estados |
| --- | --- | --- | --- | --- |
| Os três cartões | **o elemento focal da página**: três cartões lado a lado, um por modelo, com o preço em número grande e o do forte em amarelo | `Row` e `Col` com `xs={24}` e `lg={8}` (`web/src/pages/ComoFunciona.tsx:93-99`); o cartão com destaque amarelo no escuro e etiqueta amarela no claro (`web/src/pages/ComoFunciona.tsx:104-116`, que copia `showcase/src/components/StatCard.tsx:27-41`); a etiqueta e o ícone da rota do chat (`web/src/components/Turno.tsx:13-17`, `web/src/pages/ComoFunciona.tsx:119-121`); o dólar com o real abaixo (`web/src/pages/Uso.tsx:94-106`); o apelido em `Typography.Text code` (`web/src/pages/Uso.tsx:293`); o cabeçalho como em `web/src/pages/ComoFunciona.tsx:31-33` | `Reveal` em cada cartão, com o índice dele (`web/src/components/motion.tsx:22`); o antd não anima a entrada do `Card` | carregando: `Skeleton` no formato dos três cartões; erro: `BlockError` (`web/src/pages/Uso.tsx:23`) |
| A nota de origem | a frase inteira, com o ícone de informação | `Alert` `type="info"` com `showIcon`, `icon` de `InfoCircleOutlined`, `role="note"` e a nota em `description`, sem `closable` (`web/src/pages/ComoFunciona.tsx:85`) | nenhum | os do bloco |

Vazio: a página não tem; a resposta traz sempre os três modelos, e o plano não inventa um. Sem permissão: a tela do `Shell` (`web/src/components/Shell.tsx:215-221`), critério 11. Nenhum gráfico entra: são seis números, e `@ant-design/charts` segue fora do `web/`. Cor só de `token`, `palette` ou `useAccents()`; o amarelo aparece como preenchimento com texto `on-accent`, e os pares usados (`card-highlight-dark`, a etiqueta da rota forte, os `alert-info-*`) já estão no frontmatter do `DESIGN.md` (`:124`, `:143`, `:155`) e em `tests/test_design_tokens.py`. O número do preço usa a classe `tabular`. O nome do modelo do gateway aparece só em texto, vindo da resposta; nenhum logotipo, cor ou ícone de terceiro entra. As frases novas (`responde`, `nota`, "Sem custo por uso", o 403) passam pela `humanizer` no build, sem mudar `MACHINE_NOTICE`, os números nem os nomes.

## Out of scope

| Excluded | Why |
| --- | --- |
| Trocar de fornecedor ou de modelo pela tela, e escolher modelo por pessoa | PRD `:84`: "os três modelos são os medidos, e quem usa o modelo forte é quem tem limite"; a tela é só leitura (`:44`) |
| Editar preço, rota ou cotação pela tela | PRD `:44`, "Só leitura"; a cotação é informada por quem instala (`:102`) |
| Tokens, turnos e custo do mês por modelo | resposta do autor em 08/12/2026: "Mais onde responde e o limite (Recomendado)", sem número de uso; "Custo por modelo" de "Uso" já os mostra |
| Custo de um turno médio em cada modelo | a mesma resposta; é conta nova, e o custo por turno medido está em "Indicadores" e no "Simulador de retorno" |
| O nome do fornecedor em campo próprio, logotipo ou marca | resposta do autor: "Papel, apelido e modelo (Recomendado)"; `CLAUDE.md`: nunca logotipo ou marca de terceiros |
| O preço por mil tokens | resposta do autor: "Por 1 milhão, entrada e saída (Recomendado)" |
| "US$ 0,00" no modelo local | resposta do autor: "'Sem custo por uso' e o aviso (Recomendado)" |
| Tabela do antd e gráfico de barras do preço | resposta do autor: "Três cartões, um por modelo (Recomendado)"; `@ant-design/charts` seria dependência nova no `web/` |
| O custo mensal da máquina e o saldo nesta tela | ficam em "Uso" (PRD `:59`); aqui só o aviso de que o preço por token não o inclui |
| Mostrar apelido ou nome de modelo em "Como funciona" | AD-054 segue valendo; `tests/test_jornada.py` não muda |
| Mudar `switch/pricing.py`, `switch/router.py` ou `litellm/config.yaml`, inclusive para levar a vigência ou o papel para lá | o que já foi medido e testado na V1 fica; o módulo novo escreve o que mostra e o teste confere contra eles |
| O item "Modelos" para gestor e colaborador | PRD `:44`: quem vê é o administrador |
| Teste automatizado de tela e da ordem do menu | o `web/` não tem executor de teste (item 44 do `STATE.md`); a tela se usa no browser pelo MCP `playwright` |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| P1. Como cada modelo é identificado | o papel, o apelido que o registro grava e o modelo configurado no gateway, em texto, sem logotipo | resposta do autor em 08/12/2026: "Papel, apelido e modelo (Recomendado)" | y |
| P2. Unidade do preço | dólar por 1 milhão de tokens, entrada e saída separadas; o real estimado ao lado quando há cotação (AD-033, PRD `:155`) | resposta do autor: "Por 1 milhão, entrada e saída (Recomendado)" | y |
| P3. O que a tela traz além de modelo, rota e preço | onde o modelo responde (na máquina ou de fora) e se a rota dele gasta o limite; nenhum número de uso | resposta do autor: "Mais onde responde e o limite (Recomendado)" | y |
| P4. O preço do modelo local | "Sem custo por uso" no lugar do preço, com "custo da máquina não incluído" | resposta do autor: "'Sem custo por uso' e o aviso (Recomendado)" | y |
| P5. Menu | "Modelos" depois de "Pessoas", só no menu do administrador | resposta do autor: "Depois de Pessoas (Recomendado)" | y |
| P6. Desenho | três cartões, um por modelo, lado a lado em 1440 px e empilhados em 390 px, com o forte em amarelo; sem tabela e sem gráfico | resposta do autor: "Três cartões, um por modelo (Recomendado)" | y |
| P7. Origem do preço | uma nota fixa: preço de tabela, fixado na instalação, não buscado no fornecedor, tela só de leitura; a data de 01/12/2026 só no forte | resposta do autor: "Uma nota fixa na tela (Recomendado)" | y |
| A1. Nomes | a rota é `GET /api/modelos`, o módulo `switch/modelos.py`, o teste `tests/test_modelos.py`, a página `web/src/pages/Modelos.tsx`, a chave do menu `modelos` | seguem os nomes em português das rotas e telas que existem | n |
| A2. O que é "o modelo configurado no gateway" | a parte do `model` de `litellm/config.yaml` depois da barra, sem o prefixo do provedor que o gateway usa para rotear | o autor escolheu modelo sem fornecedor (P1); o prefixo é dado do gateway, não nome do modelo | n |
| A3. Ordem dos cartões | a das rotas: número, simples, forte (local, barato, forte) | é a ordem de `decide` e a de "Como funciona"; o preço cresce no mesmo sentido | n |
| A4. Ícone e rótulo do menu | "Modelos", com `ClusterOutlined` | não repete ícone do menu de hoje; o tipo existe nos ícones instalados | n |
| A5. O 403 | "Só o administrador vê os modelos.", sem evento no registro | a mesma forma das outras telas do administrador (AD-036, AD-046) | n |
| A6. O aviso da máquina | aparece sempre no cartão do local, com ou sem `SWITCH_MACHINE_MONTHLY_USD` | o preço por token nunca inclui a máquina; o custo mensal dela, quando informado, é assunto de "Uso" | n |
| A7. A vigência | "01/12/2026" escrita no módulo novo, só no forte | é a única data que o código traz (`switch/pricing.py:3`), e `pricing.py` não entra no diff | n |
| A8. Quem escreve as frases | o `switch`; a redação final de `responde`, `nota` e do 403 é do build, pela `humanizer`. Não mudam: `MACHINE_NOTICE`, os números, os apelidos e os nomes dos modelos | o front não escreve frase de regra | n |
| A9. Animação | só a entrada ao rolar, com o `Reveal` que já existe | é o que as outras telas fazem, e o que o autor escolheu em "Como funciona" | n |
| A10. Larguras | 1440 px e 390 px, claro e escuro | o Gate do `DESIGN.md` | y |
| A11. Vazio | a página não tem estado vazio | a resposta traz sempre três modelos | n |

**Open questions:** none - all resolved or logged above.

P1 a P7 foram perguntadas ao autor em 08/12/2026, em duas rodadas, cada uma com a recomendação e o motivo. As sete respostas estão na coluna Rationale, nas palavras da opção que ele escolheu. A aprovação veio depois, no mesmo dia, e está na linha `**Approved**:`. A1 a A9 e A11 são escolhas do assistente; o autor aprovou o plano com elas ("vamos com o recomendado"), sem responder a cada uma.

## Prazo e corte

Hoje é 08/12; o corte e a tag são 12/12 (AD-047). É uma fatia só: uma rota sem banco, um módulo, um arquivo de teste, uma página e um item de menu, menor que "Como funciona", que fechou num dia com build, revisão e passe de correção. A estimativa é o build no dia 09 de manhã e a revisão com o passe de correção no começo da tarde, tudo no Opus 5.5. Sobram a tarde do dia 09, os dias 10 e 11 e a manhã do dia 12 para a vitrine, o "Uso de preparação" com a decisão do banco da demo, e a conferência final.

Se apertar, saem nesta ordem, sem tirar nada do que o PRD pede (`:44`, `:123`): o `Reveal` (critério 18), e a página aparece parada; a vigência (a parte dela nos critérios 8 e 13); o modelo do gateway (critério 6), ficando o papel e o apelido. Se a fatia não fechar até o fim do dia 09, a recomendação é levar a decisão ao autor. Pela regra de corte, a vitrine sai antes desta tela (`:73`); se as duas disputarem o mesmo dia, a tela de modelos tem a preferência.

## Differences from the source

None - nenhuma captura veio com o pedido; a fonte que vale é o PRD, e o plano não se afasta dele.

## Sources

- `.prd/chat-corporativo-com-switch.md:31`, `:44`, `:73`, `:75`, `:84`, `:92`, `:123` - binding - a tela entre as telas, o que ela traz, a fila, o corte, o que fica fora e o que o administrador vê; `:50`, `:53`, `:57`, `:59`, `:102`, `:155`, `:156`, `:161` - binding - as rotas e o modelo de cada uma, o custo em dólar e em real, a cotação informada na instalação e a rota de número sem custo por uso
- `.specs/features/tela-de-modelos/request.md` - binding - o pedido, as decisões a perguntar e as restrições
- AD-018 (o `switch` é dono das rotas, do limite, do uso e do registro), AD-031 (sessão e o 401), AD-032 (rotas por hash e itens de menu), AD-033 (o real ao lado do dólar), AD-036 e AD-046 (tela só do administrador, 403 sem evento), AD-043 (o título do erro), AD-047 (a fila e o corte), AD-054 (as rotas de `switch/jornada.py`; "Como funciona" sem nomes) - binding
- Rodado nesta sessão: a leitura de `switch/router.py`, `switch/pricing.py`, `switch/jornada.py` e `litellm/config.yaml` inteiros, e de `switch/api.py`, `switch/usage.py`, `switch/simulador.py`, `docker-compose.yml`, `tests/test_jornada.py`, `web/src/routes.tsx`, `web/src/components/Shell.tsx`, `web/src/components/Turno.tsx`, `web/src/pages/ComoFunciona.tsx` e `web/src/pages/Uso.tsx` nas linhas citadas; os `grep` das props nos tipos instalados; `python -m pytest`; `validate_plan.py tela-de-modelos`. Não rodado: o browser, o Compose e qualquer pergunta a modelo. `data/switch.db` não foi aberto, só `stat`
- Componentes e props, conferidos nesta sessão nos tipos instalados (`web/node_modules`, `antd` 6.7.0, `@ant-design/icons` 6.3.4), ou no uso que o `web/` já faz e que o `tsc -b` aceita:
  - `Card` `title`: `antd/es/card/Card.d.ts:40`; `extra`: `:41`; `size`: `:55`; `styles`: `:66`; `variant`: `:67`; em uso em `web/src/pages/ComoFunciona.tsx:113-117`
  - `Alert` `type`: `antd/es/alert/Alert.d.ts:31`; `title`: `:48`; `description`: `:54`; `showIcon`: `:65`; `role`: `:67`; `icon`: `:75`; em uso em `web/src/pages/ComoFunciona.tsx:85`
  - `Tag` `variant`: `antd/es/tag/index.d.ts:30`; `icon`: `:36`; em uso em `web/src/pages/ComoFunciona.tsx:119`
  - `Row` `gutter`: `antd/es/grid/row.d.ts:12`; `Col` `xs` e `lg`: em uso em `web/src/pages/ComoFunciona.tsx:95` e `web/src/pages/Inicio.tsx:67` (o `grep` de `xs?` em `antd/es/grid/col.d.ts` não achou a linha; fica conferido pelo uso)
  - `Flex` `vertical`, `wrap`, `align`, `gap`: `antd/es/flex/interface.d.ts:8`, `:10`, `:12`, `:14`
  - `Skeleton` `active`: `antd/es/skeleton/Skeleton.d.ts:33`; `title`: `:40`; `paragraph`: `:41`
  - `Typography.Title` `level`: `antd/es/typography/Title.d.ts:5`; `Typography.Text` `type`, `code` e `strong`: `antd/es/typography/Base/index.d.ts:88`, `:92`, `:96`
  - Ícones: `@ant-design/icons/es/icons/ClusterOutlined.d.ts` (primeiro uso no `web/`) e `InfoCircleOutlined.d.ts` (em uso em `web/src/pages/Simulador.tsx:7`); os das rotas vêm de `ROTA`, exportado de `web/src/components/Turno.tsx:13`
  - `BlockError`: `web/src/pages/Uso.tsx:23`; a tela fora do perfil: `web/src/components/Shell.tsx:215-221`; `api` e `call`: `web/src/api.ts:188`
- Motion: nada novo. `Reveal` (`web/src/components/motion.tsx:22`) já é usado em `web/src/pages/ComoFunciona.tsx:64` e `:84`, com `prefers-reduced-motion` conferido no browser na revisão de "Como funciona"; o MCP `motion` não foi consultado nesta sessão
- `showcase/INDEX.md` (linha "Card de estatística reutilizável", `components/StatCard.tsx`) e `showcase/src/components/StatCard.tsx:27-41` - referência local, `antd` `^6.7.0`, a mesma versão do front - copia-se o padrão do cartão focal, não o código nem os dados
- Conferidos no build, nos tipos instalados (`web/node_modules`, `antd` 6.7.0), para o `Skeleton` no formato dos cartões e o preço em duas colunas: `Skeleton.Button` e `Skeleton.Input` (`antd/es/skeleton/Skeleton.d.ts:50`, `:52`), `size` (`antd/es/skeleton/Button.d.ts:8`, `antd/es/skeleton/Input.d.ts:8`), `active` (`antd/es/skeleton/Element.d.ts:23`); `Col` `span` (`antd/es/grid/col.d.ts:8`). `Statistic` e `Descriptions` não entraram. O contraste do texto secundário sobre o cartão amarelo no escuro foi medido no browser: 13,38:1
- Sem confirmação no plano, a conferir no build nos tipos instalados antes de usar: `Statistic`, se o build quiser desenhar o preço com ele (ainda não é usado no `web/`); `Descriptions` ou qualquer outro componente além dos listados; e o contraste do texto secundário sobre o cartão amarelo no escuro, com o par já testado de `card-highlight-dark`
