# Cadastro de pessoas

**Approved**: 2026-12-07 - user: "aprovado, nosa sessao, precido do prompt."
**Settled mid-build:** 07/12/2026, na S3: o teste de formato exato da equipe (`tests/test_equipe.py:186`, critério 2 do plano `leitura-gestor`) quebra com o campo `desativada` do critério 33. Perguntado com a recomendação de acrescentar o campo à linha esperada, o autor respondeu: "Acrescentar o campo (Recomendado)". Em 08/12/2026, depois da revisão, perguntado sobre três pontos com a recomendação em cada um, o autor respondeu: "vamos seguir com seu recomendado." Ficou assim: (B3) a linha de quem está vendo em "Pessoas" fica com o botão "Desativar" desligado e a dica no ponteiro e no foco, no lugar de "não tem o botão" do critério 28; (critério 34) "a Ana marcada onde aparece" passa a "a Ana marcada em 'Uso', 'Limites', 'Conversas da equipe' e 'Pessoas'", e "Registros" e o cartão "Custo por pessoa no mês" de "Indicadores" ficam sem a marca; (M1) `tests/conftest.py` passa a apontar `SWITCH_DB_PATH` para um arquivo temporário antes de qualquer importação, como mudança à parte, fora deste plano.
**Build:** S1 (critérios 1 a 15) construída em 07/12/2026 no Opus 5.5: `switch/pessoas.py` (novo), `Store.people` e `Store.create_person`, `GET /api/pessoas` e `POST /api/pessoas` em `switch/api.py`, `tests/test_pessoas.py` (42 testes), `web/src/pages/Pessoas.tsx` e o item "Pessoas" no menu. A porta 3 é a AD-050. Rodado: `python -m pytest` (486 passando), `tsc -b`, `npm run build`, o fluxo do critério 15 no browser em 1440 e 390 px, claro e escuro. S2 (critérios 16 a 30) construída em 07/12/2026 no Opus 5.5: `users.deactivated_at` (porta 1, AD-051) e `Store.deactivate_person` numa transação só (porta 2, AD-052); `POST /api/pessoas/{email}/desativar` (AD-050 completa); a recusa da desativada em `Store.session_user`, `Store.cast`, `POST /api/entrar`, `POST /api/trocar`, `_user` do chat da V1 e nas rotas de limite e de bônus; `report` marca `desativada` e só lista a desativada no mês com turno; `switch/inicio.py` a deixa fora dos grupos; 33 testes novos em `tests/test_pessoas.py`; o botão "Desativar" em `web/src/pages/Pessoas.tsx` e `desativarPessoa` e `PessoaUso.desativada` em `web/src/api.ts` (as telas "Uso" e "Limites" não mudam). Rodado: `python -m pytest` (519 passando), `tsc -b`, `npm run build`; onze mutações das regras, cada uma derruba um teste; no browser, pelo MCP `playwright`, com o `switch` real na porta 8063, banco descartável e gateway que recusa, o fluxo do critério 30 com a Ana numa aba isolada e o administrador em outra, em 1440 px claro e em 390 px escuro (próximo clique da Ana leva à entrada com "Sua sessão terminou. Entre de novo.", a entrada dela responde "O e-mail ou a senha não conferem.", a troca não a lista, a Helena vê 8.000 de reserva em "Início" e em "Limites"); "Pessoas" também em 1440 escuro e 390 claro; a falha de rede na desativação (critério 29); a dica da linha de quem vê no ponteiro e no foco; Enter e Esc na confirmação. S3 (critérios 31 a 34) construída em 07/12/2026 no Opus 5.5: `Store.team` lê `users.deactivated_at`, e `present_team` em `switch/equipe.py` põe `desativada` em cada pessoa de `GET /api/equipe` e omite a desativada sem conversa com turno (P4, AD-041 por acréscimo); `GET /api/equipe/conversas/{id}` não mudou e segue abrindo as conversas dela; seis testes novos no fim de `tests/test_equipe.py` e a linha esperada de `tests/test_equipe.py:186` com `"desativada": False` (a resposta do autor em **Settled mid-build:**); `web/src/components/Desativada.tsx` (novo, `MarcaDesativada`, o mesmo `Tag` neutro com `StopOutlined` de "Pessoas"), usado em "Uso" (`PeopleTable`), em "Limites" (`PessoaNome`) e na lista de "Conversas da equipe"; em "Limites", a linha da desativada troca o campo de limite e os botões pela frase "Pessoa desativada não recebe limite nem bônus." (passada pela `humanizer`), sem controle desligado; `PessoaEquipe.desativada` em `web/src/api.ts`. `switch/usage.py`, `switch/router.py`, `switch/limits.py` e as rotas de limite e de bônus ficaram fora do diff. Rodado: `python -m pytest` (525 passando, eram 519), `tsc -b`, `npm run build`; três mutações de `present_team` (marca sempre falsa, desativada sem conversa listada, desativada com conversa omitida), cada uma derruba teste. No browser, pelo MCP `playwright`, com o `switch` real na porta 8063, banco descartável no scratchpad, gateway numa porta que recusa e turnos `turn` sintéticos semeados direto no banco (Ana com 3, Bruno com 1, teto do Financeiro 10.000, Ana 3.000, Bruno 2.000): o fluxo do critério 34 em 1440 px claro (o administrador cria a Elisa e desativa a Ana em "Pessoas"; "Uso" antes e depois com o Financeiro em 2.100 tokens e US$ 0,0188, a Ana marcada com 1.600 tokens e US$ 0,0136; reserva 5.000 antes e 8.000 depois em "Uso", "Limites" e "Início" da Helena; "Registros" com os mesmos 4 turnos; "Indicadores" com a Ana em US$ 0,0136 e "2 de 8" ativas; a Ana fora dos grupos de "Início"; "Conversas da equipe" com a Ana marcada e a conversa dela abrindo; "Pessoas" com 8, 1 e 6), "Limites" e "Conversas da equipe" em 1440 escuro, "Limites", "Uso" e a lista de conversas no painel em 390 escuro, "Limites", "Uso" e "Pessoas" em 390 claro, e "Uso" do administrador em 1440 escuro; os números lidos no DOM. Achado da conferência, fora do que os critérios 31 a 33 pedem: "Registros" e o cartão "Custo por pessoa no mês" de "Indicadores" mostram o nome da Ana sem a marca (as respostas deles não trazem `desativada`); fica para o revisor e o autor decidirem.
**Review:** sent at a3e4d4a. Em 08/12/2026, subagente novo no Fable 5.2: aprovado, com ressalvas, nenhum bloqueador; os 34 critérios de pé no que foi rodado (525 passando, `tsc -b`, build, os fluxos dos critérios 15, 30 e 34 no browser em 1440 e 390 px, claro e escuro; 27 mutações, 26 derrubam teste). Achados em `review.md`: M1 (média, processo) `python -m pytest` importa `switch.api`, que abre e inicializa `data/switch.db` (`switch/api.py:899`), e o "não foi tocado" das fatias não se sustenta; B1 (baixa) o teste do e-mail de pessoa desativada não desativa ninguém (`tests/test_pessoas.py:237-242`); B2 (baixa) a conversa aberta da colaboradora desativada não leva a marca (`web/src/pages/Equipe.tsx:161`); B3 (baixa) a linha de quem vê tem o botão desligado, e o critério 28 diz "não tem o botão". Ponto aberto do autor: o revisor concorda em deixar "Registros" e o cartão "Custo por pessoa no mês" sem a marca e só registrar, e pede ao autor o texto do critério 34 com as quatro telas no lugar de "marcada onde aparece". Do autor: M1, B3 e o critério 34. Do passe de correção: B1 e B2.
**Fix pass:** done - em 08/12/2026, no Opus 5.5, só B1 e B2; B3, o critério 34 e o M1 estão em **Settled mid-build:**, e as observações O1 a O7 ficaram como estão. B1: `test_email_de_pessoa_desativada_tambem_recebe_409` (`tests/test_pessoas.py:237`) desativa a Elisa antes de tentar criar outra com o mesmo e-mail. Numa cópia do `HEAD` no scratchpad, com a mutação M01 do `review.md` (`... AND deactivated_at IS NULL` na checagem de repetido de `Store.create_person`), o teste falha com `sqlite3.IntegrityError: UNIQUE constraint failed: users.email`; sem ela, passa. B2: o cabeçalho da conversa aberta em "Conversas da equipe" (`web/src/pages/Equipe.tsx`) mostra `MarcaDesativada` ao lado do nome quando a autora está desativada na lista de `GET /api/equipe` que a tela já carregou (comparando o e-mail sem diferenciar maiúsculas); `GET /api/equipe/conversas/{id}` não mudou. Rodado: `python -m pytest` com `SWITCH_DB_PATH` num arquivo do scratchpad (525 passando), `tsc -b` e o build para o scratchpad. No browser, pelo MCP `playwright`, com o `switch` real na porta 8065, banco descartável no scratchpad (teto do Financeiro 10.000, Ana e Bruno com 3.000, uma conversa de cada um com um turno de gateway falso, a Ana desativada pela rota) e gateway numa porta que recusa: a Helena abre a conversa da Ana e o cabeçalho diz "Ana Lima" com "desativada", abre a do Bruno e o cabeçalho fica sem marca, em 1440 px claro e escuro e em 390 px escuro e claro, pelo painel da lista (sem barra horizontal em 390). Nenhum modelo foi chamado; `data/switch.db`, o Compose e a porta 8000 não foram tocados.

## Ordem

É o segundo dos seis itens que faltam da fila, lida de trás para frente (`.prd/chat-corporativo-com-switch.md:73`, AD-047). A tela inicial fechou em 07/12. Depois deste vêm a pesquisa, "Como funciona", a tela de modelos e a vitrine. Se sair no corte, o PRD diz o que fica: o elenco fixo.

## Problem

O elenco é uma tupla no código (`switch/store.py:24-33`), inserida na subida. Ninguém cria uma pessoa pelo produto, e ninguém sai: a tabela `users` não tem estado, então quem tem senha entra para sempre, e o limite que o gestor deu a ela fica preso no distribuído do setor. O administrador, que é quem responde pela empresa, não tem tela nem rota para isso. A conferência contra o PRD de 07/12 dá zero a J05 e a J06 (`.specs/evaluations/p0-p1-prd-inteiro-20261207T212016Z.md:112-113`) e deixa J02.I2, "pessoa desativada não entra", sem atender (`:444`, `:446`).

Quando isto sair: o administrador abre "Pessoas", cria alguém com perfil e setor, e o gestor do setor a encontra sem limite para definir. Quando desativa alguém, ela não entra mais, a sessão aberta dela cai no próximo clique, o limite dela volta para a reserva do setor, e os turnos dela seguem no registro e no custo do mês, com a pessoa marcada como desativada.

## Levantamento

O que o `switch` já tem, lido nesta sessão:

| Peça | Onde | O que faz hoje | O que falta para o PRD |
| --- | --- | --- | --- |
| Semente do elenco | `switch/store.py:24-33`, `:79-88` | `INSERT OR IGNORE` das oito pessoas a cada subida; limite nasce `NULL` (AD-009) | nada muda; a pessoa criada entra pela mesma tabela |
| Tabela `users` | `switch/store.py:869-876` | `email UNIQUE`, `role` com CHECK dos três perfis, `sector_id`, `monthly_limit_tokens`, `password_hash` | um estado de desativada (porta 1) |
| Senha | `switch/store.py:139-148`, `switch/api.py:116` | na subida, quem está sem senha recebe a de `SWITCH_DEMO_PASSWORD` (AD-031) | a senha da pessoa criada (P1) |
| Entrada | `switch/api.py:201-211`, `Store.login_row` | 401 "O e-mail ou a senha não conferem." para e-mail ou senha errados, com o mesmo custo de scrypt | recusar a desativada com a mesma frase (PRD:115) |
| Sessão | `Store.session_user` (`switch/store.py:175-187`), `_viewer` (`switch/api.py:585-589`) | lê a pessoa só do cookie; 401 "Entre com seu e-mail e senha." | a sessão da desativada deixar de valer |
| Sessão no front | `web/src/App.tsx:8`, `:16`; `web/src/api.ts:163` | qualquer 401 leva à entrada com "Sua sessão terminou. Entre de novo." | nada; já serve à desativada |
| Troca de pessoa | `Store.cast` (`switch/store.py:195-198`), `switch/api.py:225-241`, `web/src/components/CastDrawer.tsx` | lista todos os `users` e abre sessão de qualquer um | já mostra a pessoa criada; falta tirar a desativada |
| Limite e bônus | `switch/api.py:440-475`, `Store.set_limit`, `Store.add_user_bonus` | o gestor define limite e bônus de quem tem o `sector_id` dele | já serve à pessoa criada; falta recusar a desativada |
| Reserva | `month_distributed` e `base_distributed` (`switch/limits.py:27-37`), `_sector_summary` (`switch/store.py:845-859`), `report` (`switch/usage.py:236-271`) | quem tem limite `NULL` não entra no distribuído, nem o bônus dela | nada: limite `NULL` na desativação devolve tudo (porta 2) |
| "Uso", "Limites", "Início", "Indicadores" | `report` (`switch/usage.py:227-257`), `switch/inicio.py:52-84`, `switch/indicators.py:135`, `:286-297` | todos leem a lista `people` de `report` | a regra de quando a desativada aparece (P3) |
| Registro e custo | `Store.snapshot` (`switch/store.py:517-533`), `report` | os totais do setor e da empresa saem dos eventos, não das pessoas | nada: a linha da pessoa não é apagada, e os eventos ficam |
| Chat da V1 | `_user` (`switch/api.py:577-582`), `/v1/chat/completions`, `/process` | reconhece a pessoa pelo cabeçalho, com a chave | recusar a desativada também ali |
| Conversas da equipe | `Store.team` (`switch/store.py:593-621`), AD-041 | lista os colaboradores do setor e as conversas deles | o que acontece com as da desativada (P4) |

Criar e desativar não existem em lugar nenhum: nem rota, nem método do `Store`, nem tela.

A O4 da revisão da tela inicial (`.specs/features/tela-inicial/review.md:98`): um gestor cuja resposta de `GET /api/inicio` venha com `setor` nulo veria o carregando para sempre. `build` só devolve `setor` nulo para o gestor quando ele não tem setor. O cadastro fecha isso na origem: gestor e colaborador sem setor são recusados na criação (critério 4), e um teste confere que o gestor criado recebe `setor` preenchido (critério 8). `web/src/pages/Inicio.tsx` não muda.

## Shape

Reusa a tabela `users`, a sessão da AD-031, as rotas de limite e a lista `people` de `report`, que "Uso", "Limites", "Início" e "Indicadores" já leem; nenhum número é calculado de novo. As regras (o que é uma pessoa válida, quem pode desativar quem, quando a desativada aparece em cada lista, a ordem da lista) rodam em `switch/pessoas.py`, no `Store` e em `report`, onde o `pytest` alcança; o front só desenha o que a resposta traz.

1. O administrador envia nome, e-mail, perfil e setor -> `switch/api.py` (exists) confere sessão e perfil
2. `switch/pessoas.py` (new) valida e normaliza a entrada, com a frase e o campo de cada recusa
3. `Store` (exists) insere em `users`, com limite `NULL` e a senha de P1; e-mail repetido não entra
4. O administrador desativa -> `switch/api.py` (exists) -> `Store` (exists), numa transação só: grava `deactivated_at` (door 1), zera o limite para `NULL` e apaga as sessões da pessoa (door 2)
5. `Store` (exists), nos métodos que acham a pessoa pela sessão, pela entrada, pelo elenco e pelo e-mail, passa a saber quem está desativada; `switch/api.py` (exists) a recusa na entrada, na sessão, na troca e no chat da V1
6. `report` em `switch/usage.py` (exists) marca `desativada` em cada pessoa e só lista a desativada no mês em que ela tem turno; `switch/inicio.py` (exists) a deixa fora dos grupos do gestor
7. out: a lista de `GET /api/pessoas` (door 3) na tela "Pessoas" (new), e a marca nas telas que leem `people`

```mermaid
sequenceDiagram
    participant T as Tela "Pessoas"
    participant A as switch/api.py
    participant P as switch/pessoas.py
    participant S as Store
    participant R as switch/usage.py
    participant I as switch/inicio.py
    T->>A: 1. POST /api/pessoas
    A->>P: 2. valida nome, e-mail, perfil, setor
    P-->>A: entrada normalizada, ou frase e campo
    A->>S: 3. insere em users, limite NULL
    A-->>T: 201 com a pessoa
    T->>A: 4. POST /api/pessoas/{email}/desativar
    A->>S: 4. deactivated_at, limite NULL, sessões apagadas
    A-->>T: 200 com a pessoa e o limite devolvido
    Note over S: 5. sessão, entrada, troca e V1 recusam a desativada
    R->>S: 6. lê users com deactivated_at
    R->>I: 6. people, e a desativada fora dos grupos do gestor
    R-->>T: 7. people com "desativada"
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | "Elenco" era as oito pessoas da semente; passa a ser quem pode entrar: a semente mais as criadas, menos as desativadas. Quem lê: `Store.cast`, `GET /api/elenco`, `CastDrawer`. "Ativa" já tem dono: o indicador "Pessoas ativas no mês" (quem tem turno, `switch/indicators.py:286`). O cadastro não usa essa palavra: a pessoa "pode entrar" ou está "desativada". |
| stored data | `users` ganha `deactivated_at`, `NULL` em todas as linhas que existem; nada a preencher. A coluna entra pelo `_ensure_column` na próxima subida, inclusive no banco da demo, sem ação nesta sessão. Na desativação o limite da pessoa vira `NULL` e o valor anterior se perde. As linhas de `user_month_bonuses` dela ficam, sem contar no distribuído. |
| readers | `GET /api/uso` (telas "Uso" e "Limites"): critérios 25, 30 e 31. `GET /api/inicio`: critério 26. `GET /api/indicadores`: critérios 10, 22 e 27. `GET /api/registros`: critério 22. `GET /api/equipe`: critério 32. `GET /api/elenco` e `POST /api/trocar`: critérios 9 e 20. `GET /api/conta` e o chat: só quem entra os lê, e a desativada não entra. |

Dos módulos que não se reabrem: `switch/router.py`, `switch/limits.py`, a frase de segurança e o esquema de `usage_events` ficam fora do diff. `switch/usage.py` muda só em `report`, no laço que monta `people` (a marca e a omissão do critério 25); nenhuma soma, percentual ou total muda, e o critério 22 prova isso. Nas rotas de limite e de bônus entra uma recusa antes da regra (critério 24); a regra em si não muda.

```mermaid
erDiagram
    SECTORS ||--o{ USERS : "tem"
    USERS ||--o{ SESSIONS : "abre"
    USERS ||--o{ USAGE_EVENTS : "gera"
    USERS ||--o{ USER_MONTH_BONUSES : "recebe"
    USERS ||--o{ CONVERSATIONS : "escreve"
```

New: nenhuma entidade nem relação; `USERS` ganha `deactivated_at` (door 1). One-way constraints: `deactivated_at` `NULL` quer dizer que a pessoa pode entrar (door 1); o limite da desativada é `NULL` (door 2).

```mermaid
stateDiagram-v2
    [*] --> SemLimite : administrador cria (ou semente)
    SemLimite --> ComLimite : gestor define o limite
    ComLimite --> SemLimite : gestor tira o limite
    SemLimite --> Desativada : administrador desativa
    ComLimite --> Desativada : administrador desativa, limite volta à reserva
    Desativada --> [*]
```

Não há volta de `Desativada` (P2). O administrador nasce e fica sem limite, e também pode ser desativado por outro administrador.

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `GET /api/pessoas` | nada | `{"pessoas": [<pessoa>], "setores": [{"slug", "nome"}], "resumo": {"podem_entrar", "desativadas", "sem_limite"}}` | `200`, `401`, `403` | só o administrador; sem sessão 401 "Entre com seu e-mail e senha."; outro perfil 403 "Só o administrador cadastra pessoas." |
| `POST /api/pessoas` | `{"nome", "email", "perfil", "setor"}` (`setor` é o slug, ou `null` para o administrador) | `<pessoa>` | `201`, `401`, `403`, `409` e `422` com `{"detail", "campo"}` | o mesmo |
| `POST /api/pessoas/{email}/desativar` | nada | `<pessoa>` mais `"limite_devolvido"` (tokens do limite e do bônus do mês corrente que voltaram; `0` se não havia) | `200`, `401`, `403`, `404`, `422` | o mesmo |

`<pessoa>` é `{"email", "nome", "perfil", "setor", "setor_slug", "limite", "desativada", "desativada_em", "voce"}`: `limite` é o limite base em tokens ou `null`; `desativada_em` é a data e hora ou `null`; `voce` diz se é quem está vendo.

Mudam de assinatura, só por acréscimo: cada pessoa de `people` em `GET /api/uso` ganha `"desativada": bool` (AD-039), e cada pessoa de `GET /api/equipe` ganha `"desativada": bool` (AD-041). `PUT /api/pessoas/{email}/limite` e `POST /api/pessoas/{email}/bonus` ganham um 422 "Esta pessoa está desativada."

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Estado de desativada no banco | `_ensure_column(con, "users", "deactivated_at", "deactivated_at TEXT")`, e a mesma coluna no `CREATE TABLE users` de `_SCHEMA`. `NULL`: pode entrar. Preenchida: `datetime.now().astimezone().isoformat(timespec="seconds")` do momento da desativação. | `active INTEGER NOT NULL DEFAULT 1`: não guarda quando foi, e a data pediria uma segunda coluna depois. Apagar a linha: o PRD recusa (`:83`), porque o custo do mês mudaria. Um tipo novo em `usage_events` para "pessoa desativada": mexe no CHECK do registro, que não se reabre. |
| 2. A desativação devolve o limite zerando-o | Numa transação `Store.immediate()`: `UPDATE users SET deactivated_at = ?, monthly_limit_tokens = NULL WHERE id = ? AND deactivated_at IS NULL`, depois `DELETE FROM sessions WHERE user_id = ?`. As linhas de `user_month_bonuses` ficam. | Manter o limite gravado e tirar a desativada da conta do distribuído: muda `_distribution`, `report` e os testes de `switch/limits.py`, a regra do limite que não se reabre, e um leitor esquecido prende a reserva. Com `NULL`, `month_distributed` e `base_distributed` já a ignoram, com o bônus junto, em todos os meses. O custo: o limite anterior não se recupera, o que só pesaria se houvesse reativar (P2). |
| 3. O contrato de `GET /api/pessoas`, `POST /api/pessoas` e `POST /api/pessoas/{email}/desativar` | o formato da seção Surface, com os nomes de campo em português como em `_pessoa` (`switch/api.py:637-645`) e o erro `{"detail", "campo"}` do simulador (`switch/api.py:411`) | `PUT /api/pessoas/{email}` com `{"desativada": true}`: abre a porta para editar nome, perfil e setor e para reativar, que o PRD não pede. `DELETE /api/pessoas/{email}`: o verbo diz apagar, e a pessoa não é apagada. |

- Nada mais nesta mudança é difícil de desfazer. Nenhuma dependência nova no `switch` nem no `web/`.
- As três portas viram AD no `STATE.md` na fatia que as constrói.

## Criteria

Pessoas dos exemplos, todas fictícias: as do elenco, mais "Elisa Rocha" (`elisa@empresa.ficticia`, colaboradora do Financeiro) e "Marcos Teles" (`marcos@empresa.ficticia`, gestor do RH), criadas nos testes e no browser.

### S1: O administrador cria uma pessoa, e o gestor do setor a encontra sem limite (P1)

O administrador abre "Pessoas", cria a Elisa, e a Helena a vê em "Limites" e em "Início" para definir o limite.

**Acceptance Criteria**

1. WHEN o administrador pede `GET /api/pessoas` THEN the system SHALL responder 200 com todas as linhas de `users` no formato de `<pessoa>`: primeiro quem pode entrar, por nome sem diferenciar maiúsculas e depois por e-mail; depois as desativadas, na mesma ordem; `setores` com os três setores por nome; e `resumo` com `podem_entrar`, `desativadas` e `sem_limite` (quem pode entrar, não é administrador e tem limite `NULL`)
   - banco novo → 8 pessoas, `resumo` `{"podem_entrar": 8, "desativadas": 0, "sem_limite": 7}`; a linha do administrador traz `"voce": true`, `"setor": null`, `"limite": null`
2. IF quem chama `GET /api/pessoas`, `POST /api/pessoas` ou `POST /api/pessoas/{email}/desativar` não é administrador THEN the system SHALL responder 403 "Só o administrador cadastra pessoas." sem gravar nada, nem evento (como `GET /api/indicadores`, AD-036); sem sessão, 401 "Entre com seu e-mail e senha."
   - Helena → 403; Ana → 403; sem cookie → 401; Helena em `POST` com corpo válido → 403 e `users` com as mesmas 8 linhas
3. WHEN o administrador envia `POST /api/pessoas` com nome, e-mail, perfil e setor válidos THEN the system SHALL responder 201 com a `<pessoa>`, gravada com o nome sem espaços nas pontas, o e-mail sem espaços e em minúsculas, o perfil, o setor, `limite` `null` e `desativada` `false`
   - `{"nome": " Elisa Rocha ", "email": "Elisa@Empresa.Ficticia", "perfil": "colaborador", "setor": "financeiro"}` → 201, `nome` "Elisa Rocha", `email` "elisa@empresa.ficticia", `setor` "Financeiro"; `{"perfil": "admin", "setor": null}` → 201 sem setor
4. IF a entrada de `POST /api/pessoas` é inválida THEN the system SHALL responder 422 com `{"detail", "campo"}` e não criar ninguém
   - nome vazio ou só espaços → "Informe o nome.", `nome`; nome com mais de 80 caracteres → "O nome tem até 80 caracteres.", `nome`; e-mail sem `@`, com espaço, sem ponto no domínio ou com mais de 254 caracteres → "Informe um e-mail válido.", `email`; perfil fora de `admin`, `gestor`, `colaborador` → "Escolha um perfil.", `perfil`; gestor ou colaborador sem setor → "Escolha o setor.", `setor`; setor que não existe → "Este setor não existe.", `setor`; administrador com setor → "O administrador não tem setor.", `setor`; corpo que não é objeto → "Informe o nome.", `nome`
5. IF o e-mail já é de alguém, sem diferenciar maiúsculas, esteja a pessoa desativada ou não THEN the system SHALL responder 409 com `{"detail": "Já existe uma pessoa com este e-mail.", "campo": "email"}` e não criar ninguém
   - `ANA@empresa.ficticia` → 409; o e-mail de uma pessoa desativada → 409
6. WHEN uma pessoa é criada com `SWITCH_DEMO_PASSWORD` definida THEN the system SHALL deixá-la entrar por `POST /api/entrar` com essa senha na mesma subida, sem reiniciar; sem a variável, a entrada dela responde 401 "O e-mail ou a senha não conferem." (AD-031)
7. WHEN um gestor ou colaborador é criado THEN the system SHALL mostrá-lo ao gestor do setor em `people` de `GET /api/uso` com `monthly_limit_tokens` `null`, e em `setor.sem_limite` de `GET /api/inicio`, com a reserva do setor igual à de antes; e `PUT /api/pessoas/{email}/limite` do gestor do setor SHALL funcionar para ele como para o elenco
   - Financeiro com teto 10.000, Ana 3.000 e Bruno 2.000 → reserva 5.000 antes e depois de criar a Elisa; Helena define 1.000 para a Elisa → reserva 4.000; Igor (Jurídico) não a vê e recebe 403 no `PUT`
8. WHEN um gestor é criado THEN `GET /api/inicio` com a sessão dele SHALL trazer `setor` preenchido com o setor dele (a O4 da tela inicial)
   - Marcos, gestor do RH → `setor.slug` "rh"
9. WHEN uma pessoa é criada THEN `GET /api/elenco` SHALL listá-la, e `POST /api/trocar` com o e-mail dela SHALL abrir a sessão dela com `inicio` do perfil (AD-048)
10. WHEN um gestor ou colaborador é criado THEN o indicador "Pessoas ativas no mês" de `GET /api/indicadores` SHALL contar uma pessoa a mais no total, sem mudar a meta de 6
    - banco novo com a Elisa criada → `total` 8, `meta` "6 de 8"; criar um administrador não muda o total
11. WHEN o administrador abre o menu THEN the system SHALL mostrar o item "Pessoas" (P6), e a tela SHALL mostrar o resumo (quantas podem entrar, quantas estão desativadas, quantas estão sem limite definido) e a lista com nome, e-mail, perfil, setor e estado de cada pessoa; colaborador e gestor não têm o item, e o endereço `#/pessoas` mostra a eles a recusa que a casca já mostra para tela de outro perfil (`web/src/components/Shell.tsx:70`)
12. WHEN o administrador usa "Nova pessoa" THEN the system SHALL abrir um formulário com Nome, E-mail, Perfil e Setor, em que o perfil "Administrador" deixa o Setor sem escolha; e WHEN ele envia um formulário válido THEN the system SHALL fechar o formulário, dizer que a pessoa foi criada sem limite definido e que o gestor do setor define o limite, e mostrar a pessoa na lista sem recarregar a página
13. IF `POST /api/pessoas` responde 422 ou 409 THEN a tela SHALL mostrar a frase de `detail` junto do campo de `campo`, com o formulário aberto e o que foi digitado no lugar
14. WHILE `GET /api/pessoas` carrega the system SHALL mostrar um `Skeleton` no formato da tela; IF a chamada falha THEN the system SHALL mostrar o erro no bloco, com o título da AD-043 e "Tentar de novo"; IF `POST /api/pessoas` falha por rede THEN o formulário SHALL ficar aberto com o aviso e o que foi digitado
15. WHEN a fatia é usada no browser, em 1440 px e em 390 px, no claro e no escuro THEN the system SHALL passar no Gate do `DESIGN.md` neste fluxo: o administrador cria a Elisa; troca para a Helena; ela vê a Elisa sem limite em "Início" e em "Limites", define o limite, e a reserva cai o mesmo valor nas duas telas; a Elisa entra e vê o próprio limite em "Início"

### S2: O administrador desativa uma pessoa: ela não entra, o limite volta, os turnos ficam (P1)

O administrador desativa a Ana. A sessão dela cai, a reserva do Financeiro sobe, e o custo do mês não muda.

**Acceptance Criteria**

16. WHEN o administrador envia `POST /api/pessoas/{email}/desativar` para quem pode entrar THEN the system SHALL, numa transação só, gravar `deactivated_at`, pôr `monthly_limit_tokens` em `NULL` e apagar as sessões da pessoa, e responder 200 com a `<pessoa>` (`desativada` `true`, `desativada_em` preenchida, `limite` `null`) e `limite_devolvido`
    - Ana com limite 3.000 e bônus de 500 no mês → `limite_devolvido` 3.500; Bruno com 2.000 e sem bônus → 2.000; pessoa sem limite → 0; administrador → 0
17. WHEN uma pessoa com limite é desativada THEN a reserva do setor em `GET /api/uso` SHALL subir o limite dela mais o bônus dela, em cada mês em que ela tinha bônus, e o distribuído SHALL cair o mesmo valor
    - Financeiro com teto 10.000, Ana 3.000 mais bônus 500, Bruno 2.000: reserva 4.500 → 8.000 depois de desativar a Ana; pessoa sem limite → a reserva não muda; setor sem teto → `reserve_tokens` segue `null`; mês seguinte, sem bônus → reserva 8.000
18. IF uma pessoa desativada tenta entrar por `POST /api/entrar` com a senha certa THEN the system SHALL responder 401 "O e-mail ou a senha não conferem.", com o mesmo corpo da senha errada, sem cookie e sem evento (PRD:115)
19. IF chega uma chamada com o cookie de uma sessão aberta antes da desativação THEN the system SHALL responder 401 "Entre com seu e-mail e senha." em toda rota `/api/*`, `/uso` e `/registros`; isso vale por dois mecanismos, cada um com teste: as sessões são apagadas na desativação, e `Store.session_user` não devolve pessoa desativada
    - Ana com sessão aberta, desativada, pede `GET /api/conta` → 401; uma linha de `sessions` da Ana inserida depois da desativação → 401 também
20. WHILE uma pessoa está desativada the system SHALL deixá-la fora de `GET /api/elenco`, e `POST /api/trocar` com o e-mail dela SHALL responder 404 "Esta pessoa não existe.", mantendo a sessão de quem pediu
21. IF uma pessoa desativada é o `x-openwebui-user-email` de `/v1/chat/completions` ou de `/process` THEN the system SHALL responder 401 "Não reconheço este usuário.", sem chamar o gateway e sem gravar evento
22. WHEN uma pessoa com turnos no mês é desativada THEN `GET /api/registros` (do administrador e do gestor do setor) SHALL devolver os mesmos eventos de antes, com o nome dela; `tokens` e `cost_usd` do setor e da empresa em `GET /api/uso` SHALL ser idênticos aos de antes; e o cartão "Custo por pessoa no mês" SHALL seguir listando-a com o mesmo custo
    - Ana com 2 turnos na rota forte e 1 na simples: `summary`, `company` e a linha `financeiro` iguais antes e depois, byte a byte nos campos de tokens e de custo
23. IF o administrador tenta desativar a si mesmo THEN the system SHALL responder 422 "Você não pode desativar a própria conta." sem mudar nada; e-mail que não existe → 404 "Esta pessoa não existe."; pessoa já desativada → 200 com o estado atual, `limite_devolvido` 0 e a `desativada_em` da primeira vez
    - com isso sempre sobra um administrador que pode entrar: quem desativa é um, e não desativa a si mesmo
24. IF o gestor envia `PUT /api/pessoas/{email}/limite` ou `POST /api/pessoas/{email}/bonus` para uma pessoa desativada do setor dele THEN the system SHALL responder 422 "Esta pessoa está desativada." sem gravar nada, e a reserva SHALL ficar igual
25. The system SHALL montar `people` de `report` assim: quem pode entrar aparece sempre, com `"desativada": false`; a desativada aparece só no mês em que tem ao menos um evento `turn` naquele setor, com `"desativada": true`; sem turno no mês ela não aparece (P3)
    - Ana desativada com turnos em dezembro → em `people` de dezembro, fora de `people` de janeiro; Bruno desativado sem turno em dezembro → fora de dezembro; a soma de `cost_usd` das pessoas listadas segue igual ao `cost_usd` do setor
26. WHILE uma pessoa está desativada `GET /api/inicio` do gestor do setor SHALL deixá-la fora de `acima_80`, `bloqueados` e `sem_limite` e fora da contagem `em_dia`, tenha ela turno no mês ou não
27. The system SHALL contar no total de "Pessoas ativas no mês" as pessoas que `report` lista (critério 25): a desativada sem turno no mês sai do total, e a desativada com turno conta no total e entre as ativas
    - elenco de 7 com chat, Bruno desativado sem turno → `total` 6; Ana desativada com turno → `total` 7 e ela entre as ativas
28. WHEN o administrador usa "Desativar" na linha de uma pessoa THEN the system SHALL pedir confirmação dizendo o que acontece (ela não entra mais, o limite volta para a reserva do setor, os turnos continuam no registro e no custo do mês, e não há como reativar); WHEN ele confirma THEN a linha SHALL passar a mostrar "desativada" com a data, ir para o fim da lista, perder o botão, o resumo SHALL se atualizar, e a tela SHALL dizer quantos tokens voltaram para a reserva de qual setor; a linha de quem está vendo não tem o botão e diz por quê
29. IF a desativação falha (rede, 422, 404) THEN a tela SHALL mostrar a frase e deixar a linha como estava
30. WHEN a fatia é usada no browser, em 1440 px e em 390 px, no claro e no escuro THEN the system SHALL passar no Gate neste fluxo: com a Ana dentro numa aba, o administrador a desativa em outra; o próximo clique da Ana mostra a entrada com "Sua sessão terminou. Entre de novo."; ela digita e-mail e senha e lê "O e-mail ou a senha não conferem."; a troca de pessoa não a lista; a Helena vê a reserva maior em "Início" e em "Limites", com o mesmo número

### S3: A marca de desativada nas telas que já existem (P2)

Quem olha "Uso", "Limites" e as conversas da equipe sabe que aquela pessoa foi desativada.

**Acceptance Criteria**

31. WHILE uma linha de `people` traz `desativada` `true` a tela "Uso" do administrador e a do gestor SHALL mostrar "desativada" junto do nome, com ícone e texto, e os tokens e o custo dela como os de qualquer pessoa
32. WHILE uma linha de `people` traz `desativada` `true` a tela "Limites" do gestor SHALL mostrar a pessoa com a marca "desativada", sem o campo de limite e sem o botão de bônus
33. WHEN o gestor pede `GET /api/equipe` THEN the system SHALL trazer `desativada` em cada pessoa; a colaboradora desativada com conversa segue na lista, marcada, e as conversas dela seguem abrindo em `GET /api/equipe/conversas/{id}`; a desativada sem conversa não aparece (P4)
34. WHEN a fatia é usada no browser, em 1440 px e em 390 px, no claro e no escuro THEN depois de criar a Elisa e de desativar a Ana, "Uso", "Limites", "Início", "Indicadores", "Registros" e "Pessoas" SHALL bater entre si: a mesma reserva do Financeiro nas telas que a mostram, o mesmo custo do setor em "Uso" antes e depois, a Ana marcada em "Uso", "Limites", "Conversas da equipe" e "Pessoas" e ausente dos grupos de "Início"

## Design

Nenhuma captura veio com o pedido. A tela segue o `DESIGN.md` e as telas que o `web/` já tem; o Gate fecha cada fatia. Sem captura, o plano diz o que se vê e o que se faz; onde cada coisa fica é do build.

| Peça | Elemento focal (o que se lê em dois segundos) | Padrões compostos | Motion | Estados |
| --- | --- | --- | --- | --- |
| Resumo (S1) | quantas pessoas podem entrar; é o cartão amarelo no escuro. Ao lado, as desativadas e as sem limite definido | os três números de "Limites" (`web/src/pages/Limites.tsx:82-128`, `Numero` e `Resumo`) com `CountUp` | `Reveal` na entrada e `CountUp` nos números (`web/src/components/motion.tsx:22`, `:58`); nada novo | carregando no formato do bloco; erro no bloco |
| Lista (S1, S2) | o nome e o estado de cada pessoa | `Table` no largo e `Linhas` no estreito, como "Limites" (`Limites.tsx:162-170`, `:436`, `:454`); nome com perfil e setor embaixo, como `PessoaNome` (`:186`); listagem de pessoas do showcase (`showcase/src/pages/Employees.tsx:561-571`) | o mesmo `Reveal` no bloco; as linhas não animam uma a uma | a lista nunca é vazia, porque quem a vê está nela; a desativada em texto secundário, com `Tag` de ícone e texto |
| Nova pessoa (S1) | o formulário, com o botão "Criar pessoa" | `Drawer` com `size` e `destroyOnHidden` (`web/src/components/CastDrawer.tsx:43`) e `Form` `layout="vertical"` (`showcase/src/pages/Employees.tsx:105`, `:275-328`) | o do antd; nada do `motion` | erro por campo (critério 13); enviando, com o botão em `loading`; falha de rede com `Alert` no topo |
| Desativar (S2) | a frase da confirmação | `Popconfirm` com `title`, `description` e `okText`, como o `BotaoComDica` de "Limites" (`Limites.tsx:224-236`) e o "Desativar" do showcase (`Employees.tsx:751`); `message.success` de `App.useApp()` (`Limites.tsx:345`, `:370`) | o do antd | a linha de quem vê sem botão, com a dica; falha com `message.error` |
| Marca nas outras telas (S3) | a palavra "desativada" junto do nome | o `Tag` de estado de "Limites" (`Limites.tsx:176`) | nenhum | só a marca; nenhum número muda |
| Cabeçalho | o título "Pessoas" e o botão "Nova pessoa", primário | título e ação alinhados pela base (`DESIGN.md`, "Cabeçalho da página"); `PageTitle` de "Limites" (`Limites.tsx:132`) | nenhum | sem permissão: a recusa da casca |

"Desativada" é estado de sistema (AD-025): `Tag` neutro com `StopOutlined` e texto, sem vermelho na linha. O botão de confirmar a desativação é o único vermelho da tela (`okButtonProps={{ danger: true }}`). Nenhum gráfico entra. Nenhum par de cor novo é esperado; se o build precisar de um, ele entra no frontmatter do `DESIGN.md` e em `tests/test_design_tokens.py`. As frases da tela passam pela `humanizer` no build, sem mudar o sentido das que os critérios fixam.

## Out of scope

| Excluded | Why |
| --- | --- |
| Foto, cor do avatar e edição de uma pessoa que já existe (o "usuário completo") | feature à parte, `.specs/features/perfil-completo/`, com plano próprio depois deste; resposta do autor em 07/12/2026: "Feature à parte (Recomendado)" |
| Reativar uma pessoa | o PRD pede criar e desativar (`:33`, `:119`); a confirmação diz que não há volta (P2) |
| Editar nome, e-mail, perfil ou setor; mudar alguém de setor | o PRD não pede; os turnos gravam o setor do momento, e mudar de setor pediria uma regra para o limite |
| Criar, renomear ou apagar setor | os três setores são do cenário (`PRD:55`) |
| Apagar uma pessoa | PRD:83 |
| Trocar ou redefinir senha, e senha escolhida pela pessoa | a entrada com senha já está feita (AD-031); a senha da criada segue P1 |
| Registro de quem criou e de quem desativou | pediria um tipo novo em `usage_events`, e o registro não se reabre; o quando fica em `deactivated_at` |
| Aviso de setor sem gestor depois de desativar o gestor | o administrador cria outro gestor no mesmo setor; o aviso seria uma tela nova de pendências |
| Busca, filtro, ordenação pelo usuário e paginação na lista | o cenário tem oito pessoas, e os 200 existem só no simulador (`PRD:55`) |
| Mudar `web/src/pages/Inicio.tsx` pela O4 | o gestor sem setor deixa de poder existir (critérios 4 e 8) |
| Tirar o chat da V1 (`/v1/chat/completions`, `/process`, `switch/page.py`) | pendência da AD-026, com plano próprio; aqui ele só recusa a desativada (critério 21) |
| Teste automatizado de tela | o `web/` não tem executor de teste (item 44 do `STATE.md`); a tela se usa no browser pelo MCP `playwright` |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| A1. 403 de quem não é administrador | sem evento `access_denied` | é o padrão das telas só do administrador (`GET /api/indicadores`, AD-036; simulador); o PRD:132 lista a conversa, o uso e as conversas de outro setor | y |
| A2. A desativada e o custo de scrypt | a senha é conferida antes de olhar o estado, então a demora não diz se a pessoa existe nem se está desativada | o mesmo cuidado da AD-031 | y |
| A3. Turno em andamento na hora da desativação | a resposta que já começou termina e é gravada; a chamada seguinte recebe 401 | a sessão é conferida no começo de cada chamada; cortar no meio deixaria um evento sem turno | y |
| A4. Mais de um administrador | pode; cada um desativa os outros, nunca a si mesmo | o critério 23 garante que sobra um | y |
| A5. E-mail | guardado em minúsculas; a validação é de formato, sem domínio obrigatório | as buscas já comparam com `lower()` (`switch/store.py:132`, `:153`) | y |
| A6. `limite_devolvido` | limite base mais o bônus do mês corrente | é o número que a reserva do mês sobe, o que a tela diz ao administrador | y |
| A7. Larguras | 1440 px e 390 px, claro e escuro | o Gate do `DESIGN.md` | y |
| A8. A semente e a pessoa desativada | `INSERT OR IGNORE` não a recria nem a reativa na subida | a linha continua na tabela com o mesmo e-mail | y |
| P1. Senha da pessoa criada | a de `SWITCH_DEMO_PASSWORD`, gravada na criação, como o elenco | é o que a subida seguinte faria (`seed_passwords`), nenhuma senha passa pela tela, e a entrada funciona na hora | y |
| P2. Reativar | não existe; a confirmação da desativação diz isso, e o e-mail da desativada fica ocupado | o PRD pede criar e desativar, e a porta 2 não guarda o limite antigo | y |
| P3. A desativada em "Uso" e em "Limites" | só no mês em que tem turno, marcada (critério 25) | a linha dela explica o custo do setor naquele mês; sem turno é ruído | y |
| P4. Conversas da colaboradora desativada | o gestor do setor segue lendo, com a marca (critério 33) | ele já podia ler, e o texto não é apagado | y |
| P5. Perfis que o administrador cria | os três; um setor pode ter mais de um gestor | sem isso, desativar um gestor deixa o setor sem quem defina limite | y |
| P6. Nome e lugar no menu | "Pessoas", só para o administrador, depois de "Simulador de retorno" e antes de "Limites" | é a palavra do PRD, ao lado do passo seguinte de quem cria alguém | y |
| P7. Troca de pessoa | lista a pessoa criada e omite a desativada (critérios 9 e 20) | o atalho é para entrar como alguém, e a desativada não entra | y |

**Open questions:** none - all resolved or logged above.

P1 a P7 foram perguntadas ao autor em 07/12/2026, cada uma com a recomendação, junto do pedido de confirmação de A1 a A8. Resposta do autor, no mesmo dia: "concordo com o recomendado." As sete ficaram no recomendado e as oito premissas estão confirmadas. Essa resposta não é a aprovação do plano: a linha `**Approved**:` segue em branco.

## Prazo e corte

Hoje é 07/12, noite; a tag é 12/12. A tela inicial fechou hoje, um dia antes do que o plano dela previa. Sobram quatro dias cheios (08 a 11) e a manhã do dia 12.

Estimativa, pelo ritmo que o `STATE.md` registra (a tela inicial foi do build ao passe de correção num dia, com duas fatias e nenhuma porta no banco): esta feature ocupa o dia 08/12 e a manhã de 09/12. S1 e S2 no dia 08, S3, revisão e passe de correção na manhã do dia 09. É cerca de um dia e meio dos quatro e meio. Pesa mais que a tela inicial porque mexe no banco, na sessão e em cinco leitores.

O que isso deixa, de 09/12 à tarde até 12/12 de manhã, três dias:

| Item | Estimativa | Dia |
| --- | --- | --- |
| Pesquisa nas próprias conversas (rota, regra e tela) | um dia | 09 à tarde e 10 de manhã |
| "Como funciona" (o diagrama e a frase de segurança) | meio dia | 10 à tarde |
| Tela de modelos (só leitura) e vitrine (duas telas estáticas) | meio dia as duas | 11 de manhã |
| "Uso de preparação" e a decisão do banco da demo (AD-047, item 28 (c)) | meio dia, com perguntas pagas e o Compose | 11 à tarde |
| Conferência final contra o PRD e a tag | a manhã | 12 |

Fecha sem folga. Qualquer item que estoure meio dia empurra o último da lista, e pela regra de corte (`PRD:75`, AD-047) saem primeiro a vitrine e depois a tela de modelos. O "Uso de preparação" não sai: é do PRD e é o que põe número nas telas.

Se apertar dentro desta feature: sai a S3 primeiro. Sem ela, a desativada com turno no mês aparece em "Uso" e em "Limites" sem a marca, e o servidor recusa o limite dela com a frase do critério 24. Se a S2 não fechar até o meio-dia de 09/12, a recomendação é levar a decisão ao autor: pelo PRD o cadastro sai inteiro e fica o elenco fixo, e a S1 sozinha (criar sem desativar) atende J05 mas deixa J06 e J02.I2 abertos.

## Differences from the source

None - nenhuma captura veio com o pedido; a fonte que vale é o PRD, e o plano não se afasta dele.

## Sources

- `.prd/chat-corporativo-com-switch.md:33`, `:55`, `:73`, `:75`, `:83`, `:115`, `:116`, `:118`, `:119` - binding - o que o cadastro faz, o elenco como ponto de partida, a fila, o corte, o que fica fora e a frase da entrada
- `.specs/evaluations/p0-p1-prd-inteiro-20261207T212016Z.md:112-113`, `:403`, `:444`, `:446`, `:459-473` - binding - J05, J06, J02.I2 e os testes que faltam
- `.specs/features/tela-inicial/review.md:98` - binding - a O4
- AD-009 (limite nasce `NULL`), AD-025 (cor só em estado), AD-031 (sessão e senha), AD-036 (403 sem evento nas telas do administrador), AD-039 (`people` em `GET /api/uso`), AD-041 (`GET /api/equipe`), AD-043 (título do erro), AD-047 (a fila), AD-048 e AD-049 (`inicio` e `GET /api/inicio`) - binding
- Rodado nesta sessão: `python -m pytest` (444 passando em `b82660e`); os `grep` das props nos tipos instalados. Não rodado: o browser, o Compose e qualquer pergunta a modelo
- Componentes e props, conferidos nesta sessão nos tipos instalados (`web/node_modules`, `antd` 6.7.0, `@ant-design/icons` 6.3.4), ou no uso que o `web/` já faz e que o `tsc -b` aceita:
  - `Drawer` `open`, `onClose`, `title`, `size` e `destroyOnHidden`: em uso em `web/src/components/CastDrawer.tsx:43`; `title`, `footer`, `extra` e `size` em `antd/es/drawer/DrawerPanel.d.ts:46-49`
  - `Form` `layout`, `form`, `disabled` e `requiredMark`: `antd/es/form/Form.d.ts:44`, `:49`, `:52`, `:54`; `onFinish`: `@rc-component/form/es/Form.d.ts:15`
  - `Form.Item` `name` e `rules`: `@rc-component/form/es/Field.d.ts:48`, `:23`; `label`, `extra` e `help`: `antd/es/form/FormItemInput.d.ts:19`, `:15`, `:17`; `validateStatus`: `antd/es/form/FormItem/index.d.ts:30`
  - `Input` `maxLength` e `allowClear`: `@rc-component/input/es/interface.d.ts:62`, `:30`; `Input` já em uso em `web/src/pages/Limites.tsx:2`
  - `Select` `options`: `@rc-component/select/es/Select.d.ts:108`; `disabled`: `antd/es/select/index.d.ts:64`
  - `Popconfirm` `title`, `description`, `onConfirm`, `okText`, `cancelText` e `okButtonProps`: `antd/es/popconfirm/index.d.ts:18`, `:19`, `:21`, `:23`, `:25`, `:26`; em uso em `web/src/pages/Limites.tsx:234`
  - `Table` `dataSource`, `columns`, `pagination`, `locale` e `scroll`: `antd/es/table/InternalTable.d.ts:47`, `:49`, `:50`, `:54`, `:59`; `rowKey`: `@rc-component/table/es/Table.d.ts:51`
  - `Empty` `image` e `description`: `antd/es/empty/index.d.ts:28-29`
  - `Tag`, `Alert` (`title`, `action`), `Skeleton`, `Button`, `Card`, `Row`, `Col`, `Flex`, `Typography`, `Tooltip` e `App.useApp().message`: já usados em `web/src/pages/Limites.tsx:2`, `:345` e `web/src/components/CastDrawer.tsx:2`, `:46-57`, sem prop nova; o erro de bloco é o `BlockError` de `web/src/pages/Uso.tsx:22`
  - Ícones em `@ant-design/icons/es/icons/*.d.ts`: `IdcardOutlined` (menu), `UserAddOutlined` ("Nova pessoa"), `StopOutlined` (desativar e a marca), `UserOutlined`
- `showcase/src/pages/Employees.tsx:105`, `:275-328`, `:561-571`, `:751` - referência local, `antd` `^6.7.0`, a mesma versão do front - o padrão de lista de pessoas, de formulário em `Drawer` e de confirmação; copia-se o padrão, não o código nem os dados
- Conferidos no build da S1 nos tipos instalados: `Select` `placeholder` (`@rc-component/select/es/BaseSelect/index.d.ts:73`) e `value`/`onChange` (`@rc-component/select/es/Select.d.ts:121`, `:124`), ligados pelo `Form.Item`; `Form.useForm` e `Form.useWatch` (`antd/es/form/index.d.ts:14`, `:16`); `form.setFields` (`@rc-component/form/es/interface.d.ts:202`, `FieldData` com `errors` em `:11`); `form.focusField` (`antd/es/form/hooks/useForm.d.ts:5`); `Form` `onValuesChange` (`@rc-component/form/es/interface.d.ts:155`) e `name` (`@rc-component/form/es/Form.d.ts:11`); `Drawer` `footer` (`antd/es/drawer/DrawerPanel.d.ts:47`) e `size` em texto (`@rc-component/drawer/es/DrawerPopup.d.ts:29`); `Button` `htmlType` (`antd/es/button/Button.d.ts:51`) e o atributo `form` de HTML (`:48`); `IdcardOutlined` e `UserAddOutlined` em `@ant-design/icons/es/icons/`. Achados no browser: sem `rules`, o `Form` não tira a recusa posta por `setFields` quando o campo muda (a tela a limpa em `onValuesChange`); o botão do rodapé do `Drawer` fica fora do `<form>`, e o Enter só envia com `htmlType="submit"` e `form="nova-pessoa"`.
- Conferidos no build da S2 nos tipos instalados: `Popconfirm` `okButtonProps` (`antd/es/popconfirm/index.d.ts:26`) com `Button` `danger` (`antd/es/button/Button.d.ts:39`); `Popconfirm` e `Tooltip` `placement` (`antd/es/tooltip/index.d.ts:60`, `TooltipPlacement` em `:20`, herdado por `PopconfirmProps extends AbstractTooltipProps` em `antd/es/popconfirm/index.d.ts:17`); `Tooltip` `trigger` (`antd/es/tooltip/index.d.ts:10` via `@rc-component/tooltip`), como em `web/src/pages/Limites.tsx:242`. Achados no browser: sem `placement="topRight"`, o balão da confirmação e a dica encostavam na borda direita e abriam uma barra horizontal em 1440 px; em 390 px o texto da confirmação ficou em 280 px para não encostar na borda esquerda.
- Conferidos no build da S3 nos tipos instalados: `Tag` `variant` (`antd/es/tag/index.d.ts:30`) e `icon` (`:36`); `StopOutlined` em `@ant-design/icons/es/icons/StopOutlined.d.ts`. Nenhuma prop nova além dessas: `Typography.Text` `type` e `InfoCircleOutlined` já estavam em uso em `web/src/pages/Limites.tsx`.
- Sem confirmação no plano, a conferir no build nos tipos instalados antes de usar: `Select` `placeholder` e `value`/`onChange` dentro de `Form.Item`; `Form.useWatch` para o perfil que tira o setor; `form.setFields` para pôr a frase do servidor no campo; e qualquer prop de `Table` além das listadas
