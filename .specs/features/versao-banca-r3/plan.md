# Versão da banca, R3a: vitrines, atalho e a pessoa sem regra nova

**Approved**: 2026-12-10 - user: "aprovo os três planos como estão, recomendado."
**Settled mid-build:** 2026-12-10 - user: "Mudar só essas linhas (Recomendado)": `tests/test_modelos.py:101` ganha a chave `controles` (critério 7) e `tests/test_equipe.py:187` ganha `cargo` e `avatar` na pessoa (critérios 12 e 20); o resto dos dois testes fica igual. 2026-12-10 - user: "Regra para a classe (Recomendado)": quando um teste compara o objeto inteiro e quebra só porque o objeto ganhou uma chave nova que um critério pede (`cargo`, `avatar`, `primeiro_acesso_pendente`, `controles`, `person_swap`), acrescenta-se só essa chave, com o valor do critério; qualquer outra quebra para o build. Linhas mudadas por essa regra: `tests/test_equipe.py:533` (`cargo`, critério 12); `tests/test_equipe.py:187` e `:533`, `tests/test_pessoas.py:27` e `:167`, `tests/test_session.py:75` e `:256` (`avatar`, critério 20; nas duas linhas de `test_pessoas.py`, também `cargo` e `primeiro_acesso_pendente`, critérios 12 e 14, previstos na seção Testes). 2026-12-10 - user: "Trocar só as duas linhas (Recomendado)": na S4, `tests/test_session.py:77` e `:87` passam a afirmar `demo` falso para a colaboradora que entrou com senha (critério 32); o resto do teste fica igual
**Review:** sent at 16519b3
**Fix pass:** done - em 390 px o cabeçalho deixa de mostrar a etiqueta do perfil, e o nome da pessoa volta a caber inteiro (achado 1, conferido no browser no claro e no escuro); o Settled mid-build nomeia `cargo` e `primeiro_acesso_pendente` em `tests/test_pessoas.py` (achado 3); o Sources troca `GoogleOutlined` pelo que o código usa (achado 6). Ficam: a largura da tabela de Registros com trocas (achado 4, é o rolar dentro do cartão de hoje) e o ícone genérico da lista "Sem limite definido" do Início do gestor (achado 5, fora do critério 24). O lint não rodou: o front não tem script de lint (achado 2)

Plano de 10/12/2026, sessão do Fable 5.2 (AD-004). O autor respondeu vinte perguntas, uma por vez, e cada resposta entrou na tabela abaixo no turno em que chegou. O build, a revisão por subagente novo e o passe de correção rodam no Opus 5.5.

## Ordem

A R3 se divide em três rodadas, cortadas pela fila de corte do PRD (linha 79): o que sai primeiro se constrói por último. Cada rodada tem plano, build e revisão próprios.

| Rodada | O quê | Itens da fila (do último ao primeiro a sair) | Onde está |
| --- | --- | --- | --- |
| R3a | Sem regra nova: botões de vitrine da entrada e da tela de modelos, cargo, "primeiro acesso pendente", avatar gerado, cor do avatar, edição do nome, atalho "Trocar de pessoa" só para quem entrou como administrador | 9, 8, 7, 6 | este plano |
| R3b | Tempo e dados: séries em "Uso" e em "Indicadores", produto com dados de exemplo, gráfico do registro, ranking por rota e motivo | 5, 4, 3 | `.specs/features/versao-banca-r3b/plan.md`, a escrever |
| R3c | Pessoa com regra: troca de setor e de perfil com as conversas por setor de origem, envio de imagem do avatar | 2, 1 | `.specs/features/versao-banca-r3c/plan.md`, a escrever |

## Decisões do autor em 10/12/2026

Cada linha é a pergunta feita, a recomendação e a resposta, nas palavras do autor. Valem para as três rodadas; a coluna "Rodada" diz onde a resposta pesa.

| # | Pergunta | Recomendado | Resposta | Rodada |
| --- | --- | --- | --- | --- |
| 1 | Como a R3 se divide em rodadas? | 3 rodadas pela fila | "3 rodadas pela fila (Recomendado)" | todas |
| 2 | Esta sessão escreve os planos das três rodadas ou só o da R3a? | Os três planos agora, cada um aprovado à parte e com o próprio prompt de build | "Os três planos agora (Recomendado)" | todas |
| 3 | A troca de pessoa pelo atalho vira evento no registro? | Não vira evento: o registro continua com os quatro tipos de hoje | "Vira um tipo novo de evento": cada troca grava "troca de pessoa", com quem entrou, quem passou a ser visto e quando, sem texto. Contraria a recomendação. Reabre "o que o registro guarda" (PRD, linha 67): pede emenda no PRD, um quinto tipo no filtro, na contagem e no gráfico do registro, e nos documentos da banca | R3a, R3b |
| 4 | O evento novo contradiz a linha 67 do PRD, e o PRD vence o plano. Como a emenda entra? | Emenda curta agora, pela `tlc-prd`, com o texto exato mostrado e gravado só com o sim do autor | "Emenda curta agora, pela tlc-prd (Recomendado)" | R3a |
| 5 | Gravo no PRD a emenda com este texto (cada troca vira evento, inclusive a volta; só o administrador vê o evento; ele não conta como uso, limite nem pessoa ativa)? | Sim, gravar assim | "Sim, gravar assim (Recomendado)". Gravado no PRD em 10/12/2026: Status, a linha do Registro em In, a linha do atalho na Journey e a linha Unchanged | R3a, R3b |
| 6 | Na tela de entrada, como ficam os botões "Entrar com SSO", "Entrar com Google" e "Esqueci minha senha"? | Desligados, com a explicação ao passar o mouse ou focar | "sso e google com botao, mas eles nao fazem nada. ja o lembrar senha precisa estar funcionando." Contraria a recomendação: SSO e Google aparecem como botões normais e o clique não faz nada. O que "lembrar senha funcionando" quer dizer está na pergunta 7 | R3a |
| 7 | O que é "lembrar senha funcionando"? | Caixa "Lembrar meu e-mail" funcionando, e "Esqueci minha senha" sem ação | "mudei de ideia, deixa o lembrar senha apenas com o visual com os campos etc. mas sem ação nenhuma.,". A recuperação de senha aparece com os campos e não faz nada: nenhum e-mail sai e nada é gravado | R3a |
| 8 | "Esqueci minha senha" abre o passo de recuperação (campo de e-mail, "Enviar link", "Voltar para a entrada") e enviar não faz nada. Gravo a emenda no PRD? | Sim | "Sim, é isso, pode gravar (Recomendado)". Gravado no PRD em 10/12/2026: Status, "Vitrine na entrada" em In e a linha dos botões na Journey, que virou duas | R3a |
| 9 | Como é o avatar gerado a partir do nome, e quais cores a pessoa escolhe? | Ilustrado, gerado do e-mail da pessoa, sem foto e sem serviço de fora; a cor escolhida é o fundo, entre amarelo, laranja, âmbar, ardósia e preto; quem não escolheu recebe uma das cinco pelo próprio e-mail | "Ilustrado, como no showcase (Recomendado)" | R3a, R3c |
| 10 | Quem aparece como "primeiro acesso pendente", se o banco não guarda hoje a primeira entrada? | Pendente só quem não tem rastro: a marca some quando a pessoa entra com e-mail e senha; quem já tem evento no registro não é pendente; nenhuma linha antiga é alterada; ser escolhida pelo atalho não conta como primeiro acesso | "Pendente só quem não tem rastro (Recomendado)" | R3a |
| 11 | Na R3a, o que cada um edita numa pessoa que já existe? | O administrador edita nome e cargo de qualquer pessoa, inclusive desativada; o e-mail não muda nunca; cada pessoa, inclusive o administrador, abre "Meu perfil" pelo cartão dela no menu e escolhe só a cor do próprio avatar | "Admin: nome e cargo. Pessoa: só a cor (Recomendado)" | R3a |
| 12 | Como o produto com dados de exemplo é aberto? | Um segundo `switch` no Compose, na porta 8001, com banco só dele; só de leitura: entrar, trocar de pessoa e ver as telas funcionam, e perguntar no chat, criar pessoa e mudar limite são recusados com "dados de exemplo: só leitura" | "Segundo endereço, só de leitura (Recomendado)" | R3b |
| 13 | De onde vêm os dados fictícios, e de que tamanho? | Um gerador do próprio `switch`, de semente fixa, cria o banco de exemplo quando o segundo endereço sobe e o arquivo ainda não existe: 40 pessoas fictícias em 5 setores, e-mails em `@empresa.ficticia`, 12 meses até o mês corrente, as três rotas, e as situações (bloqueada, acima de 80%, sem limite, desativada, primeiro acesso pendente, quem mudou de setor, setor sem uso, mês sem uso, bônus, anexo recusado, entrada recusada); custos pela tabela de preços de verdade; conversas com frases fictícias curtas | "Gerador fixo: 40 pessoas, 12 meses (Recomendado)" | R3b |
| 14 | Nas séries no tempo, o que cada período mostra? | Uma barra por período, janela fixa. "Dia": cada dia do mês escolhido no seletor de mês. "Semana": as 12 semanas até a corrente, de segunda a domingo. "Mês": os 12 meses até o corrente. "Ano": um por ano com uso. Em "Uso", barras empilhadas por rota, com alternância entre tokens e custo; abre em "Dia". Período sem uso na janela fica sem barra; janela inteira sem uso mostra "nenhum uso neste período" | "Uma barra por período, janela fixa (Recomendado)" | R3b |
| 15 | Em "Indicadores", o que é "o custo por pessoa ao longo do tempo"? | Duas linhas por período: o custo médio de quem usou (custo do período dividido pelas pessoas com ao menos um turno nele) e o custo da pessoa mais cara do período; a meta como linha de referência só na visão por mês. Ao lado, as pessoas ativas por período, em colunas, com a meta 6 de 7 também só por mês. Mesmos períodos e janelas de "Uso" | "Média e a mais cara, com a meta (Recomendado)" | R3b |
| 16 | Onde fica o ranking por rota e motivo, e como se ordena? | Uma terceira aba em "Uso" (Resumo, Registros, Ranking), do mês escolhido. Cada pessoa numa linha, com a posição, o total de turnos, os turnos por rota e, ao abrir a linha, a contagem por motivo. Ordem: mais turnos primeiro; empate pelo nome. Conta só turnos respondidos. O colaborador vê só a própria linha, sem posição | "Aba 'Ranking' em Uso, por total de turnos (Recomendado)" | R3b |
| 17 | A porta do envio de imagem: onde o arquivo fica, o que é aceito e quem vê? | O arquivo fica numa pasta `avatares` ao lado do banco, fora do git; o banco guarda só que a pessoa tem imagem. PNG, JPEG e WebP, conferidos pelo conteúdo, até 1 MB; SVG e GIF não. Só a própria pessoa envia, troca e remove, em "Meu perfil"; o administrador não envia por ninguém e pode remover a imagem de uma pessoa em Usuários. Servida só a quem tem sessão. Recusa não vira evento no registro. O produto de exemplo não aceita envio | "Pasta ao lado do banco, 1 MB, quem tem sessão vê (Recomendado)" | R3c |
| 18 | As conversas que alguém escreveu enquanto era gestor passam a ser lidas pelo gestor novo quando essa pessoa vira colaborador? | Não: o gestor lê as conversas que nasceram no setor dele e foram escritas por quem era colaborador naquele momento. Cada conversa passa a guardar o perfil de quem a criou; nas que já existem, o dado é preenchido uma vez, na subida, com o perfil que a pessoa tem hoje, sem tocar turno, registro nem custo | "Não: continuam só dela (Recomendado)" | R3c |
| 19 | "Há um gestor por setor" vale também na criação de pessoa? | Vale em tudo: criar um gestor, promover um colaborador ou mover um gestor para um setor que já tem gestor ativo é recusado, com o nome de quem já é gestor. Gestor desativado não conta. O teste do cadastro que cria o segundo gestor no RH muda junto | "Vale em tudo (Recomendado)" | R3c |
| 20 | Depois que uma pessoa muda de setor, onde ela aparece no "Uso" do mês? | Nos dois setores: no antigo, com os turnos e o custo feitos lá, a marca "mudou de setor" e sem limite, e a soma das pessoas continua igual ao total do setor; no novo, com os turnos feitos lá e o limite novo, e a barra do limite conta o consumo do mês inteiro na rota forte, dos dois setores. No mês seguinte ela some da lista do antigo | "Nos dois setores, marcada no antigo (Recomendado)" | R3c |
| 21 | No produto de exemplo, o que "Indicadores" e "Simulador" mostram, se três cartões e o custo por turno vêm da medição de 30/11? | Só o que sai do banco de exemplo: "Indicadores" mostra as séries, o custo por pessoa, as pessoas ativas e a proteção, sem baseline nem meta; no lugar dos três cartões da medição, a nota "O que foi medido está no produto da demonstração."; o "Simulador" não aparece no menu do exemplo; o produto medido não muda | "Só o que sai do banco de exemplo (Recomendado)" | R3b |

As respostas 3 e 6 contrariam a recomendação; o risco da 3 está em "Prazo e corte". As respostas 5 e 8 emendaram o PRD no mesmo turno, pela `tlc-prd`.

## Problem

O PRD de 10/12/2026 descreve um produto que o código ainda não é. Lido no código em 10/12, sem rodar nada:

- A tela de entrada tem só e-mail, senha e "Entrar" (`web/src/pages/Entrada.tsx:58-68`). O PRD pede os botões "Entrar com SSO" e "Entrar com Google" e o passo de recuperação de senha, só visuais.
- A tela de modelos diz "só de leitura" e não mostra para onde cresce (`switch/modelos.py:18-22`, `web/src/pages/Modelos.tsx:46-63`). O PRD pede "Trocar modelo" e "Modelo por pessoa" marcados "Em breve".
- A pessoa é nome, e-mail, perfil e setor (`switch/store.py:972`). Não há cargo, e o administrador não edita quem já existe: só cria e desativa (`switch/api.py:484-513`).
- Ninguém sabe quem nunca entrou: `users` não guarda a primeira entrada, e as sessões são apagadas na saída (`switch/store.py:1011`, `switch/api.py:225-230`).
- A pessoa aparece só como texto, ou com um ícone genérico igual para todos (`web/src/components/CastDrawer.tsx:74`, `web/src/components/Shell.tsx:233-243`, `web/src/pages/Equipe.tsx:71`).
- O atalho "Trocar de pessoa" vale para qualquer sessão (`switch/api.py:720-723`, sem checagem de perfil). Uma colaboradora troca para a gestora e lê as conversas da equipe. A sessão guarda só a pessoa vista (`switch/store.py:161`), então depois da troca nem o `switch` sabe quem entrou. E a troca não deixa rastro: por ela o administrador vê conversas, e o registro não mostra isso.

Quem paga: o autor, na demonstração. O atalho aberto a todos contradiz o que ele vai dizer sobre quem lê conversa, e a banca vê uma lista de pessoas sem rosto ao lado de um material de referência que tem.

Quando isto fechar: quem abre a entrada vê os caminhos de SSO, Google e recuperação de senha, e nenhum conecta. O administrador edita o nome e o cargo de uma pessoa e vê quem ainda não entrou. Cada pessoa tem um avatar desenhado, o mesmo em toda tela, e escolhe a cor dele. Só quem entrou como administrador troca de pessoa; a tela diz quem entrou e quem está sendo visto, e cada troca fica no registro.

## Shape

Reusa o cadastro (`switch/pessoas.py`, `Store`), a sessão (`switch/session.py`), o registro (`switch/usage.py`, `present_registros`), o `Shell`, o `CastDrawer` e as telas de `web/` como estão; nenhuma tela nova de menu. Toda regra que muda o que a pessoa vê (quem pode trocar, quem é pendente, a cor padrão do avatar, o que entra no registro e para quem, a validação de nome e cargo) roda no `switch`, onde o `pytest` alcança; o front desenha o avatar a partir da semente e da cor que a API devolve.

1. Pessoa abre a entrada -> `web/src/pages/Entrada.tsx` (exists) mostra os dois botões e o passo de recuperação; nada sai do navegador.
2. `POST /api/entrar` -> `switch/api.py` (exists) -> `switch/store.py` (exists) grava a primeira entrada da pessoa (door 1), uma vez.
3. Administrador abre "Modelos" -> `switch/api.py` (exists) -> `switch/modelos.py` (exists) devolve `controles` (door 8) -> `web/src/pages/Modelos.tsx` (exists) mostra os dois controles "Em breve".
4. Administrador cria ou edita -> `switch/api.py` (exists) -> `switch/pessoas.py` (exists) valida nome e cargo (door 6) -> `switch/store.py` (exists) grava (door 1) -> `web/src/pages/Pessoas.tsx` (exists) mostra cargo, pendente e avatar.
5. Qualquer lista de pessoas -> `switch/api.py` (exists) -> `switch/avatar.py` (new) dá semente, cor e imagem nula (doors 4 e 5) -> `web/src/components/PessoaAvatar.tsx` (new) desenha.
6. Pessoa abre "Meu perfil" -> `web/src/components/MeuPerfil.tsx` (new) -> `PUT /api/perfil/cor` em `switch/api.py` (exists) -> `switch/store.py` (exists) grava a cor (door 1).
7. Administrador troca de pessoa -> `switch/api.py` (exists) confere quem entrou -> `switch/store.py` (exists) abre a sessão com a origem (door 2) e grava a troca (door 3) -> `web/src/components/Shell.tsx` (exists) mostra a faixa de quem entrou (door 7) e `web/src/components/CastDrawer.tsx` (exists) segue à vista.
8. Administrador abre "Registros" -> `switch/api.py` (exists) -> `switch/usage.py` (exists) junta as trocas aos eventos, só para ele -> `web/src/pages/Registros.tsx` (exists).
9. out: os documentos da banca (`README.md`, `docs/01-ontologia.md`, `docs/03-sistema.md`, `docs/glossario-e-decisoes.md`, `CHANGELOG.md`) dizem o que mudou.

```mermaid
flowchart TD
    EN["web/src/pages/Entrada.tsx (exists)"]
    API["switch/api.py (exists)"]
    STO["switch/store.py (exists)"]
    MOD["switch/modelos.py (exists)"]
    PES["switch/pessoas.py (exists)"]
    AVA["switch/avatar.py (new)"]
    USA["switch/usage.py (exists)"]
    PM["web/src/pages/Modelos.tsx (exists)"]
    PP["web/src/pages/Pessoas.tsx (exists)"]
    PA["web/src/components/PessoaAvatar.tsx (new)"]
    MP["web/src/components/MeuPerfil.tsx (new)"]
    SH["web/src/components/Shell.tsx (exists)"]
    CD["web/src/components/CastDrawer.tsx (exists)"]
    RE["web/src/pages/Registros.tsx (exists)"]
    EN -->|2. entrar| API
    API -->|2. primeira entrada| STO
    API -->|3. controles| MOD
    MOD -->|3. Em breve| PM
    API -->|4. nome e cargo| PES
    PES -->|4. grava| STO
    STO -->|4. lista| PP
    API -->|5. semente e cor| AVA
    AVA -->|5. desenha| PA
    MP -->|6. cor| API
    API -->|7. origem e troca| STO
    STO -->|7. quem entrou| SH
    SH -->|7. atalho| CD
    API -->|8. trocas| USA
    USA -->|8. só o administrador| RE
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | `demo` na sessão queria dizer "`SWITCH_DEMO` ligado"; passa a querer dizer "`SWITCH_DEMO` ligado e quem entrou é administrador". Quem ramifica nele hoje: `switch/api.py:720-723` (`_demo_only`), `switch/api.py:235,739`, `web/src/components/Shell.tsx:287-293,339` |
| domain | "Sessão" era uma pessoa; passa a ser a pessoa vista e, quando houve troca, quem entrou. Quem lê hoje: `switch/store.py:161-192`, `web/src/App.tsx:40-41` (a casca remonta pelo e-mail da pessoa vista, e continua assim) |
| domain | O registro tinha quatro tipos de evento; para o administrador passa a ter cinco, com "troca de pessoa". Quem ramifica nos tipos hoje: `switch/usage.py:39-44,426-431,442,462-489`, `web/src/pages/Registros.tsx:65-70,79-140,383-443` |
| stored data | Colunas novas e nulas em `users` e `sessions`, e uma tabela nova; nada a preencher. `usage_events`, `turns` e `conversations` não ganham coluna nem linha alterada, e `usage_events` não é reconstruída. No banco medido, o arquivo muda de tamanho e de hash na primeira subida com a imagem nova, só pelo esquema; reconstruir a imagem do Compose continua pedindo um sim próprio |
| readers | `web/src/pages/Pessoas.tsx`, `Equipe.tsx`, `Limites.tsx`, `Uso.tsx`, `Indicadores.tsx`, `Registros.tsx`, `Shell.tsx` e `CastDrawer.tsx` passam a mostrar o avatar (critério 24); `switch/page.py` (HTML da V1) lê só o relatório de uso e não muda; `tests/test_session.py:242` e `tests/test_inicio.py:107-122` afirmam o atalho para todos e mudam com o critério 33 |
| readers | Os documentos que descrevem a entrada, o cadastro, o atalho e o registro: critérios 46 a 49 |

```mermaid
erDiagram
    users ||--o{ sessions : "abre"
    users ||--o{ person_swaps : "entrou"
    users ||--o{ person_swaps : "foi vista"
    users ||--o{ usage_events : "gera"
```

New: `person_swaps`, ligada duas vezes a `users` (quem entrou e quem passou a ser visto); em `sessions`, a ligação opcional com quem entrou. One-way constraints: `person_swaps.actor_user_id` e `target_user_id` não nulos (door 3); `sessions.origin_user_id` nulo quando não houve troca (door 2); as três colunas novas de `users` nulas (door 1).

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `POST /api/entrar` | nada novo | `pessoa` ganha `cargo` e `avatar`; `entrou_como` é `null`; `demo` segue a regra nova | `200`, `401` | anyone |
| `GET /api/sessao` | nada novo | `pessoa` ganha `cargo` e `avatar`; acrescenta `entrou_como`; `demo` segue a regra nova | `200`, `401` | quem tem sessão; sem sessão, 401 |
| `GET /api/elenco` | nada novo | cada pessoa ganha `cargo` e `avatar` | `200`, `401`, `403`, `404` | só quem entrou como administrador, mesmo vendo outra pessoa; gestor e colaborador recebem 403; sem `SWITCH_DEMO`, 404 para todos |
| `POST /api/trocar` | `email`, como hoje | a `Sessao` nova, com `entrou_como` | `200`, `401`, `403`, `404` | o mesmo de `GET /api/elenco`; pessoa desativada ou inexistente dá 404, como hoje |
| `GET /api/modelos` | nada novo | acrescenta `controles` | `200`, `401`, `403` | o administrador; os outros recebem o 403 de hoje |
| `GET /api/pessoas` | nada novo | cada pessoa ganha `cargo`, `primeiro_acesso_pendente` e `avatar` | `200`, `401`, `403` | o administrador; os outros recebem o 403 de hoje |
| `POST /api/pessoas` | acrescenta `cargo`, opcional | a pessoa criada, com `cargo` e `avatar` | `201`, `401`, `403`, `409`, `422` | o administrador; os outros recebem o 403 de hoje |
| `PUT /api/pessoas/{email}` | `nome` e `cargo`, cada um opcional; campo ausente não muda | a pessoa, como em `GET /api/pessoas` | `200`, `401`, `403`, `404`, `422` | o administrador; os outros recebem 403, sem evento, como nas outras rotas de pessoas |
| `PUT /api/perfil/cor` | `cor` | a `pessoa` da sessão, com o `avatar` novo | `200`, `401`, `422` | quem tem sessão, para a pessoa que a sessão vê; sem sessão, 401 |
| `GET /api/registros` | `event_type` aceita `person_swap` | para o administrador, as trocas na lista e `summary.person_swap`; cada pessoa citada ganha `avatar` | `200`, `401`, `422` | quem tem sessão, no próprio alcance; gestor e colaborador nunca recebem troca |
| `GET /api/equipe`, `GET /api/uso`, `GET /api/indicadores`, a lista de limites do setor | nada novo | cada pessoa ganha `avatar`; em `GET /api/equipe` e na lista de limites, também `cargo` | `200`, `401`, `403` | como hoje, cada um no próprio alcance |

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Três colunas em `users` | `job_title TEXT` nula, `avatar_color TEXT` nula, `first_login_at TEXT` nula, criadas por `_ensure_column` na subida, como `password_hash` e `deactivated_at` | Deduzir a primeira entrada da tabela `sessions`: a sessão é apagada na saída, na troca e na desativação, e a marca voltaria |
| 2. A origem da sessão | `sessions.origin_user_id INTEGER` nula: `NULL` quando a pessoa entrou com senha, e o `id` de quem entrou quando a sessão nasceu do atalho; uma troca feita de dentro de outra troca copia a origem | Guardar a origem num segundo cookie: o front poderia forjar quem entrou, e a regra sairia do alcance do `pytest` |
| 3. A troca no registro | Tabela `person_swaps(id INTEGER PRIMARY KEY, created_at TEXT NOT NULL, month_key TEXT NOT NULL, actor_user_id INTEGER NOT NULL, target_user_id INTEGER NOT NULL)`; na API o tipo é `person_swap` e o rótulo é "troca de pessoa"; o evento sai com `visto: {nome, email}` e sem setor, rota, motivo, modelo, tokens e custo | Um valor novo no `CHECK` de `usage_events.event_type`: o SQLite só troca um `CHECK` reconstruindo a tabela (`_widen_events`, `switch/store.py:91-105`), e isso reescreve o registro já gravado no banco medido |
| 4. O avatar na API | Em toda pessoa que a API devolve: `avatar: {"semente": "<e-mail>", "cor": "<nome da porta 5>", "imagem": null}`; `imagem` fica `null` até a R3c | A cor e o desenho decididos no front: a cor padrão viraria regra fora do `pytest`, e a R3c mudaria o contrato de novo para pôr a imagem |
| 5. Os nomes das cores | `"amarelo"`, `"laranja"`, `"ambar"`, `"ardosia"`, `"preto"`, nessa ordem; no front, cada nome aponta para um token que já existe (`accent`, `accent-2`, `light-tone-amber`, `light-tone-slate`, `sidebar`) | Gravar o hex: a paleta mudaria e o banco guardaria a cor velha |
| 6. A edição da pessoa | `PUT /api/pessoas/{email}` com corpo parcial; nesta rodada aceita `nome` (1 a 80 caracteres, aparado) e `cargo` (até 60, aparado, vazio vira `null`); a R3c acrescenta `perfil` e `setor` à mesma rota; `email` no corpo dá 422 "O e-mail não muda." com `campo: "email"` | Uma rota por campo: a R3c teria de mudar perfil e setor juntos em duas chamadas, sem transação |
| 7. Quem entrou, na sessão | `Sessao` ganha `entrou_como: {"nome", "email"} \| null`; `null` quando a pessoa vista é quem entrou | Trocar o significado de `pessoa` para "quem entrou": toda tela lê `pessoa` como a pessoa vista |
| 8. Os controles da tela de modelos | `controles: [{"rotulo": "Trocar modelo", "marca": "Em breve"}, {"rotulo": "Modelo por pessoa", "marca": "Em breve"}]` | Rótulos escritos no front: a tela passaria a escrever frase de produto, contra a AD-054 |

- Nothing else in this change is hard to reverse

## Criteria

### S1: A entrada e a tela de modelos mostram para onde o produto cresce (P1)

Quem abre a entrada vê os caminhos de SSO, Google e recuperação de senha, e o administrador vê dois controles "Em breve" em "Modelos"; nenhum deles faz nada.

**Acceptance Criteria**

1. WHEN alguém abre a tela de entrada THEN the tela SHALL mostrar, abaixo do botão "Entrar", um divisor com "ou", os botões "Entrar com SSO" e "Entrar com Google" e o link "Esqueci minha senha".
2. WHEN alguém usa "Entrar com SSO" ou "Entrar com Google" THEN the tela SHALL continuar igual e nenhum pedido SHALL sair do navegador; os dois botões SHALL ter hover e foco visíveis.
3. WHEN alguém usa "Esqueci minha senha" THEN the cartão SHALL trocar para o passo "Recuperar senha", com o campo "E-mail", o botão "Enviar link" e o link "Voltar para a entrada", e o e-mail já digitado na entrada SHALL vir preenchido.
4. WHEN alguém usa "Enviar link" THEN the tela SHALL continuar igual: nenhum pedido sai do navegador, nenhuma mensagem de envio aparece e o campo continua com o que foi digitado.
5. WHEN alguém usa "Voltar para a entrada" THEN the cartão SHALL voltar ao passo de entrar, com o e-mail mantido e a senha vazia.
6. The `switch` SHALL não ganhar rota de SSO, de Google nem de recuperação de senha, e a tela de entrada SHALL não gravar nada no navegador por esses controles.
7. The `switch` SHALL devolver `controles` em `GET /api/modelos`, no formato e na ordem da porta 8.
8. WHEN o administrador abre "Modelos" THEN the tela SHALL mostrar "Trocar modelo" e "Modelo por pessoa" desligados, cada um com a etiqueta "Em breve", e a nota "Esta tela é só de leitura." SHALL continuar.

### S2: O cargo e quem ainda não entrou (P1)

O administrador escreve o cargo de uma pessoa e vê, na lista, quem nunca entrou.

**Acceptance Criteria**

9. WHEN `POST /api/pessoas` recebe `cargo` THEN the `switch` SHALL gravá-lo aparado; IF ele passa de 60 caracteres THEN SHALL responder 422 com "O cargo tem no máximo 60 caracteres." e `campo: "cargo"`.
   - "  Analista fiscal  " → "Analista fiscal"; 60 caracteres → aceito; 61 → 422; só espaços → sem cargo; campo ausente → sem cargo
10. WHEN o administrador manda `PUT /api/pessoas/{email}` com `cargo` THEN the `switch` SHALL trocar só o cargo e devolver a pessoa; IF a pessoa não existe THEN SHALL responder 404; IF quem chama não é administrador THEN SHALL responder 403 sem gravar evento.
    - pessoa desativada → aceito; `cargo: ""` numa pessoa com cargo → fica sem cargo; corpo `{}` → 200 e nada muda
11. The cargo SHALL não mudar perfil, limite, uso nem registro: `GET /api/uso` e `GET /api/registros` SHALL responder igual antes e depois de uma troca de cargo.
12. The `switch` SHALL devolver `cargo` (texto ou `null`) na pessoa de `GET /api/sessao`, `POST /api/entrar`, `GET /api/elenco`, `GET /api/pessoas`, `GET /api/equipe` e na lista de limites do setor.
13. WHEN a pessoa entra com e-mail e senha pela primeira vez THEN the `switch` SHALL gravar o momento em `first_login_at`; WHEN ela entra de novo THEN o valor SHALL continuar o mesmo.
14. The `switch` SHALL devolver `primeiro_acesso_pendente` verdadeiro em `GET /api/pessoas` só para a pessoa ativa que nunca entrou com senha, não tem evento no registro e não tem sessão aberta por senha.
    - criada agora → verdadeiro; criada e entrou uma vez → falso; pessoa com turno gravado antes de a coluna existir, sem entrar depois → falso; escolhida pelo atalho, sem nunca ter entrado e sem evento → verdadeiro; desativada que nunca entrou → falso; pessoa com sessão aberta antes de a coluna existir → falso
15. WHEN o `switch` sobe sobre um banco do esquema de hoje THEN as colunas da porta 1 SHALL nascer nulas e nenhuma linha de `usage_events`, `turns` ou `conversations` SHALL mudar.
16. WHEN o administrador abre "Usuários" THEN cada pessoa SHALL mostrar o cargo abaixo do nome, quando houver, e a etiqueta "primeiro acesso pendente", com o ícone `ClockCircleOutlined`, quando `primeiro_acesso_pendente` for verdadeiro.
17. WHEN o administrador usa "Editar" na linha de uma pessoa THEN um painel lateral "Editar pessoa" SHALL abrir com o campo "Cargo (opcional)" e, só para leitura, o e-mail, o perfil e o setor; WHEN ele usa "Salvar" THEN a lista SHALL mostrar o cargo novo e a mensagem "Pessoa atualizada."; IF o `switch` recusa THEN o erro SHALL aparecer no campo que ele aponta e o painel continua aberto.
18. WHEN o administrador usa "Nova pessoa" THEN o formulário SHALL ter o campo "Cargo (opcional)", e a pessoa criada SHALL aparecer na lista com o cargo e com "primeiro acesso pendente".
19. WHEN o gestor abre "Equipe" ou "Limites", ou o administrador abre a lista do atalho THEN cada pessoa SHALL mostrar o cargo junto do nome, quando houver.

### S3: Cada pessoa tem um rosto e escolhe a cor dele (P2)

Toda lista mostra o avatar desenhado da pessoa, a pessoa escolhe a cor em "Meu perfil", e o administrador corrige um nome.

**Acceptance Criteria**

20. The `switch` SHALL devolver `avatar` (porta 4) em toda pessoa de `GET /api/sessao`, `POST /api/entrar`, `GET /api/elenco`, `GET /api/pessoas`, `GET /api/equipe`, `GET /api/uso`, `GET /api/indicadores`, `GET /api/registros` e na lista de limites do setor.
21. WHILE a pessoa não escolheu cor the `switch` SHALL devolver uma das cinco cores da porta 5, calculada do e-mail dela.
    - o mesmo e-mail, duas chamadas → a mesma cor; qualquer e-mail → uma cor da lista; e-mail em maiúsculas → a mesma cor do e-mail em minúsculas
22. WHEN `PUT /api/perfil/cor` recebe uma cor da porta 5 THEN the `switch` SHALL gravá-la e devolver a pessoa com o `avatar` novo; IF a cor não está na lista THEN SHALL responder 422 com "Cor desconhecida."
    - `"laranja"` → 200; `"azul"` → 422; `"#FFD60A"` → 422; sem sessão → 401
23. WHEN `PUT /api/pessoas/{email}` recebe `nome` THEN the `switch` SHALL gravá-lo aparado; IF ele fica vazio ou passa de 80 caracteres THEN SHALL responder 422 com `campo: "nome"`; IF o corpo traz `email` THEN SHALL responder 422 com "O e-mail não muda." e `campo: "email"`.
    - nome novo → `GET /api/uso` e `GET /api/registros` do mês corrente e de meses anteriores mostram o nome novo; `"   "` → 422; 81 caracteres → 422
24. WHEN a pessoa aparece no cartão e no cabeçalho do menu, em "Usuários", "Equipe", "Limites", "Uso", "Indicadores", "Registros" ou na lista do atalho THEN the tela SHALL mostrar o avatar desenhado a partir de `avatar.semente`, com o fundo de `avatar.cor`, igual em todas essas telas para a mesma pessoa.
25. WHEN a pessoa usa o próprio cartão no menu THEN um painel lateral "Meu perfil" SHALL abrir com o avatar grande, o nome, o e-mail, o cargo, o perfil e o setor, só para leitura, e as cinco cores para escolher.
26. WHEN a pessoa escolhe uma cor em "Meu perfil" THEN o avatar do painel e o do menu SHALL trocar de fundo, e a cor SHALL continuar depois de recarregar a página; IF o `switch` recusa ou não responde THEN o avatar SHALL voltar à cor anterior e o painel SHALL mostrar o erro.
27. The cinco cores de "Meu perfil" SHALL ter nome lido por leitor de tela ("Amarelo", "Laranja", "Âmbar", "Ardósia", "Preto"), ser alcançáveis por Tab e escolhidas pelas setas, e a cor em uso SHALL estar marcada.
28. WHEN o administrador abre "Editar pessoa" THEN o painel SHALL ter também o campo "Nome"; WHEN ele salva um nome novo THEN a lista SHALL mostrá-lo, e, se a pessoa editada é ele mesmo, o menu também.
29. The cores do desenho do avatar SHALL ficar em `web/src/theme/`, nenhuma no componente, e o `DESIGN.md` SHALL ganhar a descrição do avatar e das cinco cores de fundo.

### S4: Só quem entrou como administrador troca de pessoa, e a troca fica no registro (P2)

O administrador passa a ver o produto como outra pessoa, a tela diz quem entrou, e gestor e colaborador não têm o atalho.

**Acceptance Criteria**

30. WHEN quem entrou como administrador manda `POST /api/trocar` THEN the `switch` SHALL abrir a sessão da pessoa escolhida com a origem da porta 2, e `GET /api/sessao` SHALL devolver `pessoa` como a pessoa vista, `entrou_como` com o nome e o e-mail do administrador e `demo` verdadeiro.
31. WHEN o administrador, vendo outra pessoa, escolhe a si mesmo THEN the sessão SHALL voltar a ser a dele, com `entrou_como` nulo.
32. WHILE `SWITCH_DEMO` está ligado e quem entrou é gestor ou colaborador the `switch` SHALL devolver `demo` falso em `GET /api/sessao` e em `POST /api/entrar`.
33. IF quem entrou como gestor ou colaborador chama `GET /api/elenco` ou `POST /api/trocar` THEN the `switch` SHALL responder 403 com "Só quem entrou como administrador troca de pessoa.", sem trocar de sessão e sem gravar nada.
    - a colaboradora que entrou com senha → 403; o administrador vendo como a colaboradora → 200; o administrador vendo como a colaboradora troca para a gestora → 200, e a origem continua sendo o administrador; sem `SWITCH_DEMO` → 404 para todos; sem sessão → 401
34. WHEN uma troca dá certo, inclusive a volta THEN the `switch` SHALL gravar uma linha em `person_swaps` (porta 3) com quem entrou, quem passou a ser visto e o momento; IF a troca é recusada THEN nada SHALL ser gravado.
    - administrador → Ana → Helena → administrador: três linhas, todas com o administrador como quem entrou
35. WHEN o administrador pede `GET /api/registros` THEN as trocas do mês SHALL vir na lista, por ordem de momento junto dos outros eventos, com o tipo "troca de pessoa", quem entrou, `visto` e sem setor, rota, motivo, modelo, tokens e custo; `summary` SHALL trazer `person_swap`; `event_type=person_swap` SHALL devolver só as trocas; `pessoa` SHALL casar com quem entrou ou com quem foi visto.
36. IF um gestor ou um colaborador pede `GET /api/registros` THEN nenhuma troca SHALL vir na lista nem nas contagens, mesmo com `event_type=person_swap`, e mesmo quando a pessoa vista foi ele.
    - o administrador vendo como a gestora pede os registros → nenhuma troca, porque o alcance é o da pessoa vista
37. The troca SHALL não contar como uso: `GET /api/uso`, `GET /api/indicadores` e `GET /api/conta` SHALL responder igual antes e depois de três trocas, e a troca não muda `first_login_at` de ninguém.
38. WHEN o `switch` sobe sobre um banco do esquema de hoje THEN `person_swaps` e `sessions.origin_user_id` SHALL nascer, e a tabela `usage_events` SHALL continuar com o mesmo SQL de criação e as mesmas linhas.
39. IF o administrador que entrou é desativado THEN as sessões que ele abriu pelo atalho SHALL deixar de valer, e o pedido seguinte SHALL responder 401.
40. WHEN quem entrou como gestor ou colaborador abre o produto THEN o menu SHALL não mostrar "Trocar de pessoa".
41. WHILE o administrador vê outra pessoa the tela SHALL mostrar, em toda rota, uma faixa com "Você entrou como <nome do administrador> e está vendo como <nome da pessoa>." e o botão "Voltar para <nome do administrador>", e o atalho "Trocar de pessoa" SHALL continuar no cabeçalho.
42. WHEN o administrador usa "Voltar para <nome>" THEN a tela SHALL abrir o início dele, sem a faixa.
43. WHEN o administrador abre a lista do atalho THEN cada pessoa SHALL aparecer com o avatar, o cargo, o perfil e o setor, e ele mesmo SHALL estar na lista para voltar.
44. WHEN o administrador abre "Registros" THEN a tela SHALL mostrar a contagem "trocas de pessoa", a opção "troca de pessoa" no filtro de tipo, e cada troca como uma linha com quem entrou e quem passou a ser visto; o painel de detalhe da linha SHALL mostrar quando, quem entrou e quem passou a ser visto, e nada de rota, tokens ou custo; the gestor e o colaborador SHALL não ver a contagem nem a opção.
45. The `switch` SHALL dizer, na ajuda de "Registros" e no texto do registro de `GET /api/como-funciona`, que a troca de pessoa pelo atalho da demonstração fica registrada e que só o administrador a vê.

### S5: Os documentos dizem o que mudou (P2)

Quem lê o README e as entregas encontra a entrada, o cadastro, o atalho e o registro como eles são depois desta rodada.

**Acceptance Criteria**

46. The `README.md`, `docs/03-sistema.md` e `docs/glossario-e-decisoes.md` SHALL dizer que o atalho "Trocar de pessoa" aparece só para quem entrou como administrador, que a demonstração começa pela entrada do administrador e que cada troca fica no registro, vista só por ele; the comentário de `SWITCH_DEMO` em `.env.example` e em `docker-compose.yml` SHALL dizer o mesmo.
47. The `docs/01-ontologia.md` e `docs/03-sistema.md` SHALL descrever a pessoa com cargo e avatar, a marca "primeiro acesso pendente", a edição de nome e cargo pelo administrador e o registro com a troca de pessoa.
48. The `README.md` e `docs/03-sistema.md` SHALL dizer que SSO, Google e a recuperação de senha aparecem na entrada só como vitrine e não conectam a nada, e que "Trocar modelo" e "Modelo por pessoa" aparecem como "Em breve".
49. The `CHANGELOG.md` SHALL ganhar a entrada desta rodada, por data, e `python -m pytest` SHALL continuar passando nos testes de documento (`tests/test_readme.py`, `tests/test_entregas.py`).
50. IF `docs/06-case.md` precisa mudar para continuar verdadeiro THEN o build SHALL imprimir `docs/06-case.pdf` de novo pelo caminho do item 89 do STATE e avisar o autor de que a assinatura vale para a versão nova.
51. IF um arquivo versionado por este plano cita empresa, cliente ou projeto de terceiros, ou a origem do material de referência THEN the build SHALL parar antes do commit.

## Design

Vale para S1 a S4. O Gate do `DESIGN.md` decide se cada tela está pronta; a tela é usada no browser em 1440 px e em 390 px, claro e escuro, sobre uma cópia temporária do banco.

| Tela | Elemento focal | Padrões do showcase compostos | Motion | Estados |
| --- | --- | --- | --- | --- |
| Entrada | O botão "Entrar", que continua o único primário | `showcase/src/pages/Login.tsx:194-201` (link de recuperação), `:207-224` (divisor e botões) | nenhum novo; a troca entre entrar e recuperar não anima | entrar, erro de entrada (de hoje), recuperar |
| Modelos | Os três cartões de hoje; os controles ficam abaixo, em segundo plano | sem padrão no showcase; segue `web/src/pages/Skills.tsx` (a marca "Em breve" da vitrine) | nenhum novo | carregando e erro de hoje |
| Usuários | A lista, com o avatar e a etiqueta de estado | `showcase/src/pages/Users.tsx:74-93` (coluna com avatar, nome e e-mail), `showcase/src/pages/Login.tsx:251-254` (etiqueta de pendente) | `Reveal` de hoje | carregando em `Skeleton` com avatar, erro por bloco, painel de edição com erro no campo |
| Avatar | O rosto, com o fundo na cor da pessoa | `showcase/src/components/PersonAvatar.tsx:8-46` (hash da semente, SVG local, sem foto), `showcase/src/theme/accents.ts:47-60` (cores do desenho no tema) | nenhum | com cor escolhida, com cor padrão |
| Meu perfil | O avatar grande | `showcase/src/components/UserPanels.tsx:40-67` (painel, capa e avatar sobreposto), `showcase/src/pages/Employees.tsx:313` (`Radio.Group` em botões) | o do `Drawer` do antd | lendo, salvando a cor, erro com volta à cor anterior |
| Faixa de quem entrou | A frase "Você entrou como … e está vendo como …" | `showcase/src/pages/feedback-parts/Alerts.tsx:122-130` (`Alert` em faixa), `showcase/src/components/ViewAsDrawer.tsx:17-51` (trocar o perfil de demonstração) | nenhum | sem troca: a faixa não aparece |
| Registros | A linha da troca, com os dois avatares | segue `web/src/pages/Registros.tsx:286-346` e o painel de `:192-234` | do antd | os de hoje; o tipo novo no vazio do filtro |

No escuro, o cartão focal amarelo de "Usuários" e de "Registros" continua sendo o de hoje. O amarelo como fundo do avatar leva o desenho em `on-accent`. Nada do showcase é importado; `showcase/src/data.ts` e `showcase/src/mocks/` não são copiados. O sobretítulo em caixa alta do showcase não entra.

## Out of scope

| Excluded | Why |
| --- | --- |
| Troca de perfil e de setor, e a regra das conversas | R3c (`.specs/features/versao-banca-r3c/plan.md`) |
| Envio de imagem do avatar | R3c; aqui `avatar.imagem` é sempre `null` |
| Séries no tempo, gráfico do registro, ranking, produto com dados de exemplo | R3b (`.specs/features/versao-banca-r3b/plan.md`) |
| A troca de pessoa no gráfico do registro | O gráfico é da R3b, que conta os cinco tipos |
| Conexão de verdade com SSO, Google ou e-mail | Integração externa é do time de tecnologia da empresa (AD-064) |
| Troca de senha, senha provisória, "lembrar-me" | Out do PRD (linha 92); a resposta 7 deixou a recuperação só visual |
| A pessoa editar o próprio nome; o administrador editar o e-mail | Resposta 11 |
| O gestor ou a pessoa vista verem a troca no registro | Resposta 5: só o administrador vê |
| Trocar modelo e modelo por pessoa funcionando | Out do PRD (linha 91) |
| Reconstruir a imagem do Compose e subir no app de pé | Pede um sim próprio do autor, depois do passe de correção |
| A tag `v1.0` | O autor avisa (AD-061) |
| Firefox, WebKit e leitor de tela | Não verificados, como nas rodadas anteriores |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Divisão e alcance | Três rodadas pela fila; os três planos nesta sessão | Respostas 1 e 2 | y |
| A troca no registro | Tipo novo, cada troca e a volta, só o administrador vê, fora do uso | Respostas 3 e 5 | y |
| Entrada | SSO e Google como botões normais sem efeito; recuperação só visual | Respostas 6, 7 e 8 | y |
| Avatar e cores | Ilustrado, gerado do e-mail; cinco cores de fundo | Resposta 9 | y |
| Primeiro acesso pendente | Só quem não tem rastro; o atalho não conta | Resposta 10 | y |
| Quem edita o quê | Administrador: nome e cargo; pessoa: só a cor; e-mail fixo | Resposta 11 | y |
| Tamanho do cargo | Até 60 caracteres | O PRD diz "texto livre"; 60 cabe numa linha da lista em 390 px | y |
| Recusa do atalho a gestor e colaborador | 403 sem evento "entrada recusada" | É como as outras rotas só do administrador respondem hoje (`switch/api.py:712-717`) | y |
| Sessão aberta conta como já ter entrado | Quem tem sessão por senha aberta antes de a coluna existir não é pendente | Sem isso o administrador se veria como pendente até sair e entrar | y |
| A faixa de quem entrou | Entra, com "Voltar para <nome>" | O PRD pede o atalho à vista para voltar; a faixa diz de quem é a tela, e sem ela a banca não sabe quem está sendo visto | y |
| Perguntar vendo outra pessoa | Continua como hoje: a pergunta é da pessoa vista e gasta o limite dela | O PRD diz que quem entrou como administrador "vê o que a pessoa escolhida vê"; a AD-056 já pede para não perguntar na rota forte como Bruno, Carla ou Diego | y |
| Mudar a cor vendo outra pessoa | Muda a cor da pessoa vista | A sessão é a dela; uma regra à parte só para a cor custaria mais do que vale | y |
| Onde "Meu perfil" abre | No cartão da pessoa no menu e no avatar do cabeçalho | É onde o showcase abre | y |
| Rótulos do passo de recuperação | "Recuperar senha", "E-mail", "Enviar link", "Voltar para a entrada" | Os que o autor aprovou na resposta 8 | y |
| Revisão | Uma, por subagente novo do Opus 5.5, ao fim da S5 | AD-004 | y |

**Open questions:** none - all resolved or logged above.

## Testes

Os que existem e mudam, cada um com o critério que o faz mudar. Nenhum muda para a suíte passar: muda porque a afirmação deixou de ser a do PRD.

| Teste | Afirma hoje | Passa a afirmar | Critério |
| --- | --- | --- | --- |
| `tests/test_session.py:242` `test_demo_lists_the_cast_and_swaps_without_a_password` | A colaboradora lista o elenco e troca para a gestora | O administrador lista e troca; a colaboradora recebe 403 | 33 |
| `tests/test_inicio.py:107-113` `test_swapping_brings_the_home_screen_of_the_chosen_person` | A colaboradora troca para cada pessoa | O administrador troca para cada pessoa | 30, 33 |
| `tests/test_inicio.py:116-122` `test_cast_brings_each_person_home_from_their_profile_not_the_viewer` | Administrador, colaboradora e gestora chamam `GET /api/elenco` | Só o administrador chama; as outras duas recebem 403 | 33 |
| Os testes que fixam as chaves de `summary` em `GET /api/registros` para o administrador | Quatro tipos | Cinco, com `person_swap`; para gestor e colaborador continuam quatro | 35, 36 |
| Os testes que fixam as chaves da pessoa em `GET /api/sessao`, `GET /api/elenco` e `GET /api/pessoas` | As chaves de hoje | Com `cargo`, `avatar` e, em pessoas, `primeiro_acesso_pendente` | 12, 14, 20 |

Não mudam: `tests/test_session.py:272` e `:278` (sem sessão e sem `SWITCH_DEMO`), `tests/test_pessoas.py:315` e `:557` (já é o administrador quem troca), os testes de `tests/test_equipe.py` (a leitura do gestor é da R3c) e `tests/test_ajuda.py` (nenhuma chave de rota nova).

Novos, no `pytest`: a validação de cargo e de nome (9, 10, 23); a primeira entrada e a marca de pendente, com os seis exemplos (13, 14); a subida sobre um banco do esquema antigo (15, 38); a cor padrão e a escolha (21, 22); a origem da sessão, a recusa e a volta (30 a 33); a troca gravada, o alcance no registro e o uso intacto (34 a 37); o administrador de origem desativado (39); `controles` (7); os textos de ajuda (45). O front não tem executor de teste: os critérios de tela se provam no browser.

## Prazo e corte

- Ordem de construção: S1, S2, S3, S4, S5. É o inverso da fila de corte do PRD: se a tag vier antes do fim, o que falta é o que sairia primeiro.
- Cada fatia fecha com `python -m pytest`, `npm run typecheck` e `npm run build` em `web/` passando, o commit e o push no `main` (AD-040). Fatia com tela é usada no browser antes de fechar, sobre uma cópia temporária do banco, com a senha de teste.
- O `data/switch.db` não é aberto para escrita pelo build. O esquema novo só chega ao banco medido quando a imagem do Compose for reconstruída, com o sim do autor para esse ato; antes e depois, o tamanho e o SHA-256 são anotados, e a cópia `switch-preparado-2026-12-09.db` continua intacta.
- As frases de tela e os documentos da S5 passam pela `humanizer` antes do commit, sem mudar número, critério ou decisão.

Risco dito ao autor: a S4 mexe na sessão e no atalho de que a demonstração depende, a cinco dias da banca. O roteiro dos ensaios passa a começar pela entrada do administrador. A resposta 3 acrescenta um tipo ao registro; ele mora numa tabela própria, e a tabela do registro medido não é tocada.

## Differences from the source

None - nenhuma captura veio com o pedido. O PRD foi emendado nas respostas 5 e 8 e o plano o segue.

## Sources

- `.specs/features/versao-banca-r3/request.md` - o pedido
- `.prd/chat-corporativo-com-switch.md`, com as emendas de 10/12/2026 - o que o produto é
- `.specs/features/perfil-completo/request.md` - a origem dos itens de pessoa
- `showcase/` - non-binding - user: "parecido com oq temos no showcase" - o padrão do avatar, do painel "Meu perfil" e dos botões da entrada

Componentes e props, conferidos em 10/12/2026 nos tipos instalados de `web/node_modules/antd/es` (antd 6.7.0) e `web/node_modules/@ant-design/icons` (6.3.4):

| Componente e prop | Onde foi confirmado |
| --- | --- |
| `Avatar`: `src`, `size`, `icon`, `style`, `alt`, `shape` | `avatar/Avatar.d.ts:5,6,9,14,15,20`; já em uso em `web/src/components/CastDrawer.tsx:74` |
| `Radio.Group`: `options`, `value`, `onChange`, `optionType` | `radio/interface.d.ts:27,28,36`; `options` em `checkbox/Group.d.ts:21` |
| `Drawer`: `open`, `onClose`, `title`, `size`, `extra`, `destroyOnHidden` | `drawer/Drawer.d.ts:17,19,26`; `drawer/DrawerPanel.d.ts:46,48,61`; já em uso em `web/src/pages/Pessoas.tsx:309-325` |
| `Form`: `layout`, `form`, `initialValues`, `onFinish`; `Form.Item`: `name`, `label` | `form/Form.d.ts:44`; `@rc-component/form/lib/Form.d.ts:6,7,15`; `@rc-component/form/lib/Field.d.ts:48`; `form/FormItemLabel.d.ts:12` |
| `Input`: `maxLength`, `showCount` | `@rc-component/input/lib/interface.d.ts:62,80`; `placeholder` vem de `InputHTMLAttributes`, pela herança em `:74` |
| `Divider`: `plain`, `orientation` | `divider/index.d.ts:23,39` |
| `Button`: `type`, `icon`, `disabled`, `loading`, `block`, `htmlType` | `button/Button.d.ts:21,24,30,31,40,51` |
| `Alert`: `title`, `type`, `showIcon`, `banner`, `action` | `alert/Alert.d.ts:31,48,65,74,80`; `message` está `@deprecated` em `:52` e não é usado |
| `Tag`: `color`, `variant`, `icon` | `tag/index.d.ts:29,30,36` |
| `Tooltip`: `title` | `tooltip/index.d.ts:85` |
| `Table`: `columns`, `dataSource`, `rowKey`, `pagination` | `table/InternalTable.d.ts:47,49,50`; `@rc-component/table/lib/Table.d.ts:51`; já em uso em `web/src/pages/Pessoas.tsx:221-232` |
| `Skeleton`: `active`, `avatar`, `paragraph`, `title` | `skeleton/Skeleton.d.ts:33,39,40,41` |
| `Descriptions`: `items`, `column` | `descriptions/index.d.ts:53,66` |
| `Select`: `options`, `value`, `onChange`, `disabled` | `@rc-component/select/lib/Select.d.ts:108,121,124`; `select/index.d.ts:64` |
| Ícones `ClockCircleOutlined`, `EditOutlined`, `KeyOutlined`, `SwapOutlined`, `IdcardOutlined`, `BgColorsOutlined`, `LoginOutlined` | os `.d.ts` existem em `web/node_modules/@ant-design/icons/lib/icons/` |

`motion` 13.4.4: só o `Reveal` e o `layoutId` já em uso. Nenhum gráfico nesta rodada. O avatar é um SVG montado no front, sem biblioteca nova.
