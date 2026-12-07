# Os bônus

**Approved**: 2026-12-04 - user: "concordo, aprovado."
**Settled mid-build:** 2026-12-07, depois da revisão (achado B1) - user: "sim, troque a frase e faça o passe de correção": a frase da confirmação de "Zerar limite" no critério 29 passa a dizer que a rota forte para "a não ser que haja bônus neste mês", porque quem tem bônus no mês continua com ela (critério 28, caso forte)
**Build:** S1 (critérios 1 a 18) no commit "S1 dos bônus". Decisão que sai da fatia: AD-045 (porta 1, a parte da pessoa; a do setor entra na S2, critério 19). No `switch`, só `switch/usage.py`: `report` põe `bonus_tokens` em cada `sectors[].people[]`, com o número que `Store.snapshot` já somava; o `person` do colaborador não o recebe (`_colaborador` lista as chaves). Nenhuma regra mudou, e `switch/store.py`, `switch/limits.py`, `switch/api.py`, `switch/router.py` e `switch/page.py` ficaram fora do diff. `tests/test_bonus_tela.py` tem 12 testes para os critérios 1 a 7, com os exemplos do plano (os 5 de `bonus_tokens` falharam antes da mudança, com `KeyError`; os 7 de regra que já existia passaram antes e depois). Nenhum teste existente mudou: a suíte tem 273 passando. No front: `web/src/api.ts` (`bonus_tokens` em `PessoaUso`, `api.darBonus` sem `month`, e o `effective_limit_tokens` que a resposta do `PUT` de limite já trazia); `web/src/pages/Limites.tsx` (`Estado`, `BonusDoMes`, `BotaoBonus`, `DialogoBonus`, a coluna "Bônus" na tabela e o botão na lista de 390 px, a frase da reserva em zero, e a releitura de `GET /api/uso` sem o carregando depois de gravar um bônus ou um limite); `web/src/index.css` (classe `dica-foco`, o contorno de foco da `rota-tag` para o invólucro do botão desligado). "Bloqueado" é um `Tag` `solid` sem cor e "acima de 80%" um `outlined`, os dois com ícone. O aviso de sucesso sai de `App.useApp().message`. `tsc -b` e o build do `web/` passam. Usado no browser com o `switch` real na 8040, banco descartável no scratchpad e gateway falso (600 tokens por resposta), por um script Playwright próprio: a Ana bloqueada por três perguntas pelo chat; a Helena com a dica de "Dar bônus" do Bruno no ponteiro e no foco; o diálogo com nome, mês, reserva e a frase; o botão desligado vazio, com 0 e com -5; a recusa de 1001 com "A reserva do setor é 1000." e a reserva igual; Cancelar e Esc devolvendo o foco ao botão; o bônus de 500 pelo clique (reserva 1000 para 500, "Bônus do mês 500 · Limite do mês 1.500", "acima de 80%" no lugar de "bloqueado"); o segundo bônus de 500 pelo teclado em 390 px escuro (Tab, Enter, digitar, Enter), a reserva em zero com a frase e os três botões desligados; a Ana de volta à rota forte com a barra em 1800 / 2000 e "Uso" com o mesmo número; o carregando e o erro por stub; 1440 e 390, claro e escuro, sem rolagem lateral: 56 conferências, nenhuma falhou. Contraste medido: "bloqueado" 21:1 nos dois modos. Diferente do critério 18: "Uso" do gestor não mostra a reserva, então "Limites" foi conferida contra "Uso" da Helena pela linha da Ana (limite do mês, gasto e estado, "1800 / 2000 (90%) acima de 80%"). Sem verificar: Firefox, WebKit, leitor de tela, modelo de verdade e o Compose; nenhuma pergunta paga (P6). Visto e deixado: com o foco parado no invólucro do botão desligado, a dica cobre o botão da linha de cima até o foco sair; o `InputNumber` com `precision={0}` lê "1.000" como 1, como o campo de limite de hoje. S2 (critérios 19 a 27) no commit "S2 dos bônus". A porta 1 fecha: `report` põe `bonus_tokens` em cada `sectors[]`, com o número que `Store.snapshot` já somava (AD-045). No `switch`, de novo só `switch/usage.py`, uma linha; nenhuma regra mudou. `tests/test_bonus_tela.py` ganhou 6 testes para os critérios 19, 20 e 26 (os 4 de `bonus_tokens` do setor falharam antes da mudança, 3 com `KeyError` e 1 por um erro de ordem no próprio teste, corrigido antes do commit; os 2 de regra que já existia passaram antes e depois). Nenhum teste existente mudou: a suíte tem 279 passando. No front: `web/src/api.ts` (`bonus_tokens` em `SetorUso`, `api.subirTetoDoMes` sem `month`); `web/src/pages/Limites.tsx`: o `BotaoBonus` e o `DialogoBonus` da S1 viraram `BotaoComDica` e `DialogoTokens`, que a pessoa e o setor usam; `BonusDoMes` recebe o rótulo ("Limite do mês" ou "Teto do mês"); o `Resumo` mostra `effective_cap_tokens` e, com bônus de setor, "Teto do mês" e a linha "Bônus do mês N · Teto de todo mês M"; o administrador ganhou a coluna "Teto do mês" com "Subir teto do mês" (desligado sem teto, com a dica no ponteiro e no foco), o diálogo, o aviso "Teto de <setor> neste mês: N tokens." e a releitura de `GET /api/uso` sem o carregando. O resumo da empresa continua somado no front, como antes da feature (`Admin`), agora com o teto do mês e o bônus. `tsc -b` e o build do `web/` passam. Usado no browser com o `switch` real na 8040, banco descartável e gateway falso, por um script Playwright próprio: a Helena com a reserva em zero e "Dar bônus" desligado antes; o Jurídico sem teto com a dica no ponteiro, no foco e no toque em 390; o diálogo com o setor, o mês, o teto de todo mês e a frase; o botão desligado vazio, com 0 e com -5; a recusa por stub (pela tela, setor sem teto e zero não chegam à API) com a frase junto do campo e a tela igual; Cancelar e Esc devolvendo o foco; 1500 pelo clique (teto do mês 11.500, reserva 1.500) e 500 pelo teclado em 390 escuro (12.000, reserva 2.000); o teto 9999 recusado com "Já estão distribuídos 10000 tokens neste setor." junto do campo; a Helena com a reserva 2.000 dando 1.500 à Ana, que antes não cabia; teto menos distribuído igual à reserva no resumo da empresa e no do setor, em todos os modos; "Limites" conferida contra o `/uso` da V1 ("Teto 12000 · distribuído 11500 · reserva 500") e contra "Uso" da Helena (a linha da Ana com "/ 2500"); o carregando e o erro por stub; a releitura que falha depois de gravar, com a tela nos números da resposta e o aviso; 1440 e 390, claro e escuro, sem rolagem lateral: 76 conferências, nenhuma falhou. O script da S1 rodou de novo, sem falha (56). Sem verificar: Firefox, WebKit, leitor de tela, modelo de verdade e o Compose; nenhuma pergunta paga (P6). Visto e deixado: se a releitura falha depois de subir o teto, a linha "Bônus do mês" fica com o número de antes até a próxima leitura, porque a resposta do `POST` não traz o bônus somado e o front não soma. S3 (critérios 28 a 33) no commit "S3 dos bônus". O `switch` não mudou: a regra do limite 0 já existia (`percent` dá 100 com limite 0 e `forte_block` bloqueia com gasto >= limite, `switch/limits.py`), como o plano previa. `tests/test_bonus_tela.py` ganhou 3 testes para o critério 28, com os exemplos do plano: o zerar com gasto 400 (reserva de 1000 para 2000, `GET /api/conta` com `limite` 0, `gasto` 400, `percentual` 100, `estado` "bloqueio", a pergunta na rota forte com 429 e a frase de 100%, nenhuma linha nova em `usage_events` no `PUT` nem na conta); o caso forte do bônus de 500 que fica (`effective_limit_tokens` 500, `percentual` 80, "aviso", a rota forte responde); e o bônus de 300 para quem tem limite 0 (200) e para quem está sem limite (422 "Esta pessoa ainda não tem limite definido."). Os 3 passaram antes de qualquer mudança; para provar que mordem, a regra foi quebrada duas vezes à mão (`spent >= limit and limit > 0`; `percent` devolvendo 0 com limite 0) e o primeiro teste falhou nas duas, voltando a passar com o código original. Nenhum teste existente mudou: a suíte tem 282 passando. No front, só `web/src/pages/Limites.tsx`: `BotaoComDica` aceita `confirmar` (um `Popconfirm` com o rótulo do botão no confirmar, só quando o botão está ligado) e `onOpen` passou a ser opcional; a frase de recusa, que estava escrita no `TokenField` e no `DialogoTokens`, virou `FraseRecusa`, usada nos dois e na linha; o gestor ganhou "Zerar limite" ao lado de "Dar bônus", desligado com limite 0 ou sem limite, que grava pelo `salvar` de hoje (`PUT` com 0, a linha e o resumo pela resposta, depois a releitura de `GET /api/uso` sem o carregando); a recusa fica junto da linha da pessoa e o limite fica como estava, porque `salvar` só muda a tela depois da resposta. A coluna "Bônus" passou a se chamar "Ações", porque tem os dois botões. `tsc -b` e o build do `web/` passam; o `web/` não tem lint. Usado no browser com o `switch` real na 8040, banco descartável e gateway falso (600 tokens por resposta), por um script Playwright próprio: a Ana gastando 600 por uma pergunta feita pelo chat; o Bruno sem limite com "Zerar limite" desligado; a confirmação com "Zerar o limite de Ana Lima?", a frase e os dois botões; Cancelar e Esc sem nenhum `PUT` e a linha igual; a falha por stub com a frase só na linha da Ana e o limite e a reserva iguais; o zerar pelo clique (`PUT` com `monthly_limit_tokens` 0, reserva 1.000 para 2.000, distribuído 9.000 para 8.000, limite 0 e "bloqueado" na linha, "Zerar limite" desligado e "Dar bônus" ligado); o `/uso` da V1 com "reserva 2000" e "Uso" da Helena com a linha da Ana "600 / 0 (100%) bloqueado"; a Ana no chat com a barra em "600 / 0", a pergunta recusada com a frase de 100% e o gasto igual; um bônus de 1.000 da Helena reabrindo a rota (barra "600 / 1000", a rota forte respondeu, barra "1200 / 1000"); o Bruno com limite 500 zerado pelo teclado em 390 escuro (foco no botão, Enter, Tab até "Zerar limite", Enter; reserva 500 para 1.000, "bloqueado" com gasto 0); o Esc pelo teclado em 390 escuro, 1440 escuro e 390 claro; 1440 e 390, claro e escuro, sem rolagem lateral: 52 conferências, nenhuma falhou. Os scripts da S1 (56) e da S2 (76) rodaram de novo, cada um com o banco limpo, sem falha. O carregando e o erro da tela não mudaram e foram conferidos pelo script da S1. Sem verificar: Firefox, WebKit, leitor de tela, modelo de verdade e o Compose; nenhuma pergunta paga (P6). Visto e deixado: depois de zerar, o botão que abriu a confirmação fica desligado e o foco do teclado sai dele para o corpo da página; quem tem limite 0 e gasto 0 aparece "bloqueado", que é a regra de hoje (0 >= 0).
**Review:** sent at e8ef1f0
**Fix pass:** done - review em `review.md` (um achado médio, quatro baixos). Corrigido só em `web/src/pages/Limites.tsx`. M1: o campo do diálogo de "Dar bônus" e "Subir teto do mês" virou um `Input` de texto com `inputMode="numeric"`, lido por `tokensDoTexto`: só dígitos, ou milhar com ponto como a tela escreve ("1.000" vai como 1000); vírgula, decimal, sinal ou letra deixam o botão desligado ("1,5", "1.5", "1.50", "10.00", "-5", "abc", "1e3"), em vez de virar outro número. B1: a frase da confirmação de "Zerar limite" diz "a não ser que haja bônus neste mês", com o critério 29 mudado no plano pela resposta do autor (linha `**Settled mid-build:**`). B2: a recusa de "Zerar limite" some quando outra gravação da tela dá certo, pela mesma `versao` do campo de limite. B3: o campo do diálogo fica só leitura enquanto envia, e não desligado, e volta a receber o foco depois de uma recusa. Ficaram: B4 (a linha do bônus do setor com o número de antes quando a releitura falha), porque corrigir pede o front somar tokens, o que o plano não deixa; o foco que vai ao corpo da página quando o botão que o tinha fica desligado (depois de um bônus que zera a reserva ou de zerar um limite); a ordem do Tab dentro do `Popconfirm`, que é a do antd; e o campo de limite da linha, que continua `InputNumber` e lê "1.000" como 1, porque se regrava e o achado foi sobre o diálogo. A regra do `switch` e os testes não mudaram: 282 passando; `tsc -b` e o build passam. Usado no browser com o `switch` real na 8040, banco descartável e gateway falso, por um script Playwright próprio: as 13 entradas do campo; a recusa por stub pelo teclado com o foco no campo; "1.000" pelo teclado com o `POST` levando `{"tokens": 1000}` sem `month`; a frase nova; a recusa da Ana saindo depois de salvar o limite da Helena; o diálogo do administrador em 390 escuro com "1,5" desligado e "2.000" levando 2000: 32 conferências, nenhuma falhou. Os scripts da S1 (56), da S2 (76) e da S3 (52, com a frase nova) rodaram de novo, cada um com o banco limpo, sem falha. Sem verificar: Firefox, WebKit, leitor de tela, modelo de verdade e o Compose; nenhuma pergunta paga.

## Ordem

É o quarto item da fila a sair, lida de trás para frente (`.prd/chat-corporativo-com-switch.md:73`): a economia estimada, a leitura pelo gestor e o registro em tela própria estão fechados. Se sair no corte, o PRD não diz o que fica no lugar; fica o que o núcleo já tem, o limite e o teto em "Limites", e quem está bloqueado só volta à rota forte com o gestor subindo o limite de todo mês.

## Problem

O bônus existe no `switch` e ninguém consegue dá-lo pela interface nova. As duas rotas estão de pé e testadas (`switch/api.py:424-454`, `tests/test_bonus.py:71-171`), as duas tabelas existem (`switch/store.py:892-906`), e o limite efetivo com o bônus já é o que bloqueia e o que a barra do chat mostra (`switch/store.py:426-470`, `switch/conversa.py:78-102`). O `web/` não tem chamada nem controle para elas: a busca por "bonus" em `web/src` não acha nada, e "Limites" só grava o limite e o teto de todo mês (`web/src/pages/Limites.tsx:184-193`, `:269-274`; `web/src/api.ts:176-178`). Quem quer dar um bônus precisa abrir `/uso`, o HTML da V1 (`switch/page.py:199-221`), fora do menu e com outro visual.

Quem paga é o gestor na demonstração. A Journey promete que ele dá bônus a uma pessoa bloqueada e ela volta a ter a rota forte naquele mês (`:145`), que com a reserva zerada ele não consegue (`:146`), e que o administrador sobe o teto do mês e a reserva cresce (`:147`). Hoje, na interface nova, a única saída para uma pessoa bloqueada é subir o limite dela para sempre. A tela também não ajuda a escolher: a lista do gestor mostra o gasto e o limite, e não diz quem passou de 80% nem quem está bloqueado, embora `GET /api/uso` já devolva `state` (`switch/usage.py:249-253`). E quando houver um bônus de setor, "Limites" mostra o teto de todo mês ao lado de uma reserva que já conta o bônus (`Limites.tsx:103-105`), e a conta não fecha na tela. O PRD não traz outra evidência.

Quando isto estiver pronto, o gestor abre "Limites", vê quem está bloqueado, dá um bônus que vale só no mês e vê a reserva diminuir; a pessoa volta a perguntar na rota forte com o limite maior. O administrador sobe o teto de um setor só naquele mês, e o gestor vê a reserva maior. Na virada do mês os dois somem sozinhos.

## Levantamento

**Rodado em 04/12/2026:** `python -m pytest` na raiz: 261 passed, 2 avisos. `git log`: `main` e `origin/main` em `2d52814`. `grep` de "bonus" em `switch/`, `web/src` e `tests/`; `grep` das props nos tipos instalados em `web/node_modules/antd/es` (`antd` 6.7.0) e dos ícones em `@ant-design/icons/es/icons/`.
**Só lido:** os arquivos citados abaixo, o PRD, o `CLAUDE.md`, o `STATE.md` inteiro, a S3 do plano do núcleo (critérios 48 a 63) e o Gate do `DESIGN.md`. Nada foi aberto no browser. Nenhuma pergunta foi feita a modelo, de verdade ou falso. O Compose não foi tocado.

| PRD pede | O que já existe (conferido no código) | O que falta |
| --- | --- | --- |
| Bônus da pessoa, dado pelo gestor, sai da reserva, vale só no mês (`:61`, `:145`) | `POST /api/pessoas/{email}/bonus` com `{"tokens", "month"}`; só o gestor do setor (403 para os outros, 404 pessoa que não existe); recusa sem teto, sem limite base, acima da reserva e com zero ou menos (`switch/api.py:424-440`, `switch/store.py:339-395`; `tests/test_bonus.py:71-132`). `month` ausente vira o mês corrente (`switch/usage.py:39-42`) | o controle na tela; a chamada em `web/src/api.ts` |
| A pessoa bloqueada volta a ter a rota forte (`:145`) | o bloqueio lê o limite efetivo, base mais bônus do mês (`store.py:426-470`; `switch/limits.py:100-111`); provado só pelo chat da V1, `/v1/chat/completions` (`test_bonus.py:80-101`) | a prova pelo chat novo (`POST /api/conversas/{id}/turnos`) e por `GET /api/conta` |
| A pessoa vê o limite maior naquele mês (`:145`) | `GET /api/conta` devolve `limite` efetivo e a barra do chat o mostra (`conversa.py:84-100`); "Uso" do colaborador mostra `effective_limit_tokens` (`web/src/pages/Uso.tsx:458-488`) | nada na regra; conferir no browser |
| O gestor vê a reserva menor (`:145`) | a resposta do bônus traz `effective_limit_tokens` e `sector` com `reserve_tokens` (`store.py:389-395`); `GET /api/uso` traz `reserve_tokens`, `distributed_tokens` e `effective_cap_tokens` já com os bônus (`usage.py:258-269`) | a tela mostrar o que volta |
| Reserva zerada: o gestor não consegue dar bônus (`:146`) | 422 "A reserva do setor é 0." (`store.py:364-367`; `test_bonus.py:115-117`) | a tela dizer isso antes do clique, com o próximo passo |
| Bônus do setor: o administrador sobe o teto daquele mês, a diferença entra na reserva (`:61`, `:147`) | `POST /api/setores/{slug}/bonus`; só o administrador (403), 404, 422 sem teto e com zero ou menos (`api.py:442-454`, `store.py:397-424`; `test_bonus.py:135-158`) | o controle na tela; a chamada em `web/src/api.ts` |
| Limites e bônus somados nunca passam do teto (`:60`) | `assert_limit_fits` e `assert_cap_fits` conferem cada mês que tem bônus (`limits.py:54-87`, `store.py:265-337`) | nada na regra; um teste com o exemplo do critério 7 |
| Virada do mês: os bônus acabam, limites e tetos continuam (`:149`) | o bônus é lido pelo `month_key` (AD-009); provado pedindo outro mês por parâmetro (`test_bonus.py:159-171`) | a prova pelo relógio, em `GET /api/conta` |
| Quanto do limite e do teto é bônus | `snapshot` soma `bonus_tokens` por pessoa e por setor (`store.py:534-561`) e `report` só o usa para a conta (`usage.py:237-239`, `:259-260`); o número não sai na resposta | `bonus_tokens` em `GET /api/uso` (porta 1) |
| Quem passou de 80% e quem está bloqueado | `state` e `percent_label` por pessoa em `GET /api/uso` (`usage.py:249-253`); "Limites" não os mostra (`Limites.tsx:237-249`) | a tela mostrar `state` |

Banco: nada muda. As duas tabelas só recebem linhas novas (`CHECK (tokens > 0)`, `store.py:896`, `:904`): um bônus dado não se apaga nem se reduz, e nenhuma rota faz isso. Nenhuma regra de rota, de limite, de registro ou da frase de segurança muda.

Visto e deixado como está: as duas rotas aceitam `month` de qualquer mês, passado ou futuro; um `month` que não é texto não foi testado (o `parse_month` chama `.strip()`); os 403 das duas rotas não gravam `access_denied`, como os 403 de limite e de teto (item 8 do `STATE.md`). Estão em Out of scope.

## Shape

Reusa as duas rotas de bônus, as regras de `switch/limits.py` e `switch/store.py` e, no front, a tela "Limites" com `Resumo`, `Linhas`, `PessoaNome`, `TokenField` e `BlockError`, sem tela nova e sem segunda forma de mostrar reserva, teto ou erro. As regras que mudam resultado (quem pode dar, quanto cabe na reserva, o limite e o teto do mês, o estado da pessoa, a virada) rodam em `switch.limits`, `switch.store` e `switch.usage`, que `python -m pytest` alcança; o front manda o número, mostra o que a API devolve e não soma nem compara tokens.

1. O gestor, em "Limites", usa "Dar bônus" na linha de uma pessoa -> `web/src/pages/Limites.tsx` (exists) abre o diálogo e chama `POST /api/pessoas/{email}/bonus` sem `month`
2. `switch.api.post_person_bonus` (exists) - lê a sessão, confere perfil e setor, valida o corpo
3. `switch.store.Store.add_user_bonus` (exists) - confere teto, limite base e reserva do mês numa transação, persiste em `user_month_bonuses`
4. out: `effective_limit_tokens` e o resumo do setor; a tela relê `GET /api/uso` -> `switch.usage.report` (exists), que passa a devolver `bonus_tokens` por pessoa e por setor (door 1)
5. A pessoa pergunta no chat -> `switch.store.Store.account` (exists) soma o bônus do mês ao limite; `switch.limits.forte_block` (exists) deixa a rota forte responder
6. O administrador, em "Limites", usa "Subir teto do mês" -> `switch.api.post_sector_bonus` (exists) -> `switch.store.Store.add_sector_bonus` (exists), persiste em `sector_month_bonuses`; a tela relê `GET /api/uso`
7. O gestor, em "Limites", usa "Zerar limite" na linha de uma pessoa e confirma -> `switch.api.put_limit` (exists) -> `switch.store.Store.set_limit` (exists) grava o limite 0 e devolve o resumo do setor; a tela relê `GET /api/uso`

```mermaid
sequenceDiagram
    participant W as web Limites.tsx
    participant A as switch.api
    participant S as switch.store.Store
    participant U as switch.usage.report
    participant C as web Chat (BarraUso)
    participant L as switch.limits.forte_block
    W->>A: 1. POST /api/pessoas/{email}/bonus {tokens}
    A->>A: 2. sessão, perfil, setor, corpo
    A->>S: 3. add_user_bonus (teto, limite, reserva)
    S-->>W: 4. effective_limit_tokens, sector
    W->>U: 4. GET /api/uso (bonus_tokens, state, reserve_tokens)
    C->>S: 5. GET /api/conta e o turno: limite = base + bônus do mês
    S->>L: 5. cap, limit, spent
    L-->>C: 5. responde ou 429
    W->>A: 6. POST /api/setores/{slug}/bonus {tokens}
    A->>S: 6. add_sector_bonus
    W->>A: 7. PUT /api/pessoas/{email}/limite {monthly_limit_tokens: 0}
    A->>S: 7. set_limit
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | nada: "bônus" continua o da AD-009, vale para o `month_key` e não mexe no limite nem no teto de todo mês |
| stored data | nada a migrar; as tabelas e as colunas ficam como estão |
| `GET /api/uso` | cada `sectors[]` e cada `sectors[].people[]` ganha `bonus_tokens`; os campos de hoje ficam iguais (door 1; a parte da pessoa é a AD-045) |
| `web/src/index.css` | a classe `dica-foco`, o contorno de foco do invólucro que abre a dica de um botão desligado (AD-045) |
| readers | "Limites" passa a mostrar `bonus_tokens`, `effective_limit_tokens`, `effective_cap_tokens` e `state` (critérios 8 e 21); "Uso" (`web/src/pages/Uso.tsx`) e o `/uso` da V1 (`switch/page.py`) ignoram a chave nova (critério 4); "Indicadores" lê o mesmo `report` e não usa limite |
| "Limites", resumo | "Teto" passa a ser o teto do mês quando há bônus de setor; sem bônus, o número é o de hoje (critério 21) |

```mermaid
erDiagram
    sectors ||--o{ users : "tem"
    sectors ||--o{ sector_month_bonuses : "recebe no mês"
    users ||--o{ user_month_bonuses : "recebe no mês"
    sectors ||--o{ user_month_bonuses : "cede da reserva"
    users ||--o{ usage_events : "gera"
```

New: nothing - as duas tabelas já existem e só ganham linhas.

```mermaid
stateDiagram-v2
    [*] --> SemLimite
    SemLimite --> Normal : gestor define o limite
    Normal --> Aviso : gasto chega a 80% do limite do mês
    Aviso --> Bloqueado : gasto chega a 100%
    Bloqueado --> Aviso : bônus leva o gasto para 80% a 99%
    Bloqueado --> Normal : bônus leva o gasto para menos de 80%
    Bloqueado --> Bloqueado : bônus menor que o que falta
    Normal --> Bloqueado : gestor zera o limite (limite 0, sem bônus no mês)
    Aviso --> Bloqueado : gestor zera o limite
    Aviso --> Normal : bônus
    Normal --> Normal : virada do mês (gasto zera, bônus acaba)
    Aviso --> Normal : virada do mês
    Bloqueado --> Normal : virada do mês
```

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `GET /api/uso` (muda) | sessão; `month` e `machine_monthly_usd` opcionais, como hoje | o de hoje, mais `bonus_tokens` em cada `sectors[]` e em cada `sectors[].people[]` | como hoje: `200`; `401` sem sessão; `422` mês ou máquina inválidos | administrador e gestor recebem os setores do próprio alcance; o colaborador recebe `person`, sem `bonus_tokens` |

`POST /api/pessoas/{email}/bonus` e `POST /api/setores/{slug}/bonus` não mudam de assinatura.

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. O bônus do mês em `GET /api/uso` | `sectors[]`: `{"monthly_cap_tokens": 10000, "bonus_tokens": 2000, "effective_cap_tokens": 12000, "distributed_tokens": 10500, "reserve_tokens": 1500, ...}`; `sectors[].people[]`: `{"monthly_limit_tokens": 1000, "bonus_tokens": 500, "effective_limit_tokens": 1500, "spent_strong_tokens": 1050, "percent": 70, "state": null, ...}`; `bonus_tokens` é a soma dos bônus do `month` pedido, inteiro, 0 quando não há, também para quem não tem limite ou teto; tipos `PessoaUso` e `SetorUso` de `web/src/api.ts` | o front calcular `effective - base`: a conta ficaria fora do que os testes alcançam e não existe quando a base é nula. Uma rota só para os bônus: duas chamadas sobre o mesmo mês, que podem discordar se um bônus entra entre uma e outra |

- Nothing else in this change is hard to reverse. O que já é sem volta e não muda: um bônus gravado não se apaga (as tabelas só somam).

## Criteria

### S1: O gestor dá bônus a uma pessoa do setor (P1)

A Helena abre "Limites", vê a Ana bloqueada, dá 500 tokens de bônus e vê a reserva cair 500. A Ana volta ao chat e a rota forte responde.

**Acceptance Criteria**

1. WHEN o administrador ou o gestor chama `GET /api/uso` THEN cada `sectors[].people[]` SHALL trazer `bonus_tokens`, a soma dos bônus da pessoa no mês pedido, e 0 quando não há
   - Ana com limite 1000 e um bônus de 500 em 2026-11: `month=2026-11` -> `bonus_tokens` 500, `monthly_limit_tokens` 1000, `effective_limit_tokens` 1500; `month=2026-12` -> 0, 1000, 1000
   - o caso forte: dois bônus no mesmo mês, 300 e 200 -> 500; pessoa sem limite e sem bônus -> `bonus_tokens` 0 e `effective_limit_tokens` nulo
2. WHEN o gestor chama `POST /api/pessoas/{email}/bonus` sem `month` THEN o `switch` SHALL gravar o bônus no mês corrente
   - relógio em 2026-11, corpo `{"tokens": 500}` -> resposta com `month` "2026-11"
3. WHEN uma pessoa bloqueada recebe um bônus THEN `GET /api/conta` SHALL trazer `limite` igual ao limite mais os bônus do mês, com `percentual`, `estado` e `mensagem` refeitos, e a pergunta seguinte na rota forte por `POST /api/conversas/{id}/turnos` SHALL seguir o mesmo estado
   - Ana com limite 1000 e gasto 1050: antes -> 429 e um `blocked_by_limit`; bônus de 500 -> `limite` 1500, `percentual` 70, `estado` "normal", `mensagem` nula, a pergunta responde 200 pelo modelo forte e nenhum `blocked_by_limit` novo é gravado
   - o caso forte: bônus de 50 -> `limite` 1050, `percentual` 100, `estado` "bloqueio", a pergunta responde 429; bônus de 100 -> `limite` 1100, `percentual` 95, `estado` "aviso", a pergunta responde 200
4. The `switch` SHALL manter nas duas rotas de bônus e em `GET /api/uso` os campos, as frases e os códigos de hoje: `tests/test_bonus.py`, `tests/test_conta.py`, `tests/test_usage.py`, `tests/test_limits.py` e os testes do `/uso` da V1 passam sem mudança
   - `POST` de bônus pelo administrador, por um colaborador ou pelo gestor de outro setor -> 403 "Só o gestor do setor dá o bônus."; setor sem teto -> 422 "O administrador ainda não definiu o teto do setor."; pessoa sem limite -> 422 "Esta pessoa ainda não tem limite definido."; acima da reserva -> 422 "A reserva do setor é N."; zero ou menos -> 422 "Informe um bônus maior que zero."
5. WHEN um bônus é dado ou recusado THEN o `switch` SHALL não gravar nada em `usage_events`: o número de linhas fica igual antes e depois
6. WHEN o mês vira THEN `GET /api/conta` e `GET /api/uso` do mês novo SHALL trazer o limite de todo mês e `bonus_tokens` 0, e o mês anterior, pedido por `month`, SHALL continuar com o bônus
   - relógio em 2026-11, Ana com limite 1000 e bônus de 500; relógio em 2026-12 -> `conta.limite` 1000, `gasto` 0; `GET /api/uso?month=2026-11` -> `effective_limit_tokens` 1500
7. IF um limite novo, somado aos limites e aos bônus do mês, passa do teto do mês THEN `PUT /api/pessoas/{email}/limite` SHALL responder 422 com a soma e o teto, e nada SHALL ser gravado
   - teto 10000, Helena 8000, Ana 1000 com bônus de 500 (reserva 500): Bruno com 501 -> 422 "A soma dos limites ficaria em 10001 e o teto do setor é 10000."; Bruno com 500 -> 200, `reserve_tokens` 0
8. WHEN o gestor abre "Limites" THEN cada linha SHALL mostrar, além do que mostra hoje, o estado que vem em `state` ("acima de 80%" ou "bloqueado"), e, WHILE `bonus_tokens` é maior que zero, "Bônus do mês" com o valor e "Limite do mês" com `effective_limit_tokens`
9. WHEN o gestor usa "Dar bônus" na linha de uma pessoa THEN a tela SHALL abrir um diálogo com o nome da pessoa, o mês corrente por extenso, a reserva do setor, um campo de tokens inteiros, a frase "O bônus vale só neste mês, sai da reserva do setor e não pode ser desfeito." e os botões "Dar bônus" e "Cancelar" (P2)
10. WHEN o gestor informa um valor e usa "Dar bônus" no diálogo THEN a tela SHALL chamar `POST /api/pessoas/{email}/bonus` com `tokens` e sem `month`, fechar o diálogo, mostrar "Bônus de N tokens para <nome>." e mostrar a reserva, o distribuído e, na linha da pessoa, o bônus do mês, o limite do mês e o estado que `GET /api/uso` devolve em seguida
    - Ana bloqueada com 1050 de 1000, reserva 1000, bônus de 500 -> reserva 500, distribuído 500 a mais, linha da Ana com "Bônus do mês" 500, "Limite do mês" 1500 e sem "bloqueado"
11. IF a API recusa o bônus THEN o diálogo SHALL ficar aberto com a frase da resposta junto do campo, e a reserva e as linhas SHALL ficar como estavam
    - reserva 200, pedido de 201 -> "A reserva do setor é 200."
12. WHILE o campo do diálogo está vazio, com zero ou com um valor que não é inteiro positivo THEN o botão "Dar bônus" do diálogo SHALL ficar desligado
13. WHEN o gestor usa "Cancelar" ou Esc THEN o diálogo SHALL fechar sem chamar a API, e o foco SHALL voltar ao botão da linha
14. WHILE a reserva do setor é zero THEN "Dar bônus" SHALL ficar desligado em todas as linhas e a tela SHALL mostrar "A reserva do setor está em zero. Para dar bônus, reduza o limite de outra pessoa ou peça ao administrador para subir o teto do mês."
15. WHILE a pessoa não tem limite definido, ou o setor não tem teto, THEN "Dar bônus" SHALL ficar desligado na linha, com a explicação "Defina o limite antes de dar o bônus." alcançável pelo ponteiro e pelo teclado
16. WHEN a pessoa que recebeu o bônus abre o chat THEN a barra SHALL mostrar o gasto contra o limite do mês, sem a mensagem de bloqueio quando o gasto fica abaixo dele, e "Uso" SHALL mostrar o mesmo limite
17. WHILE a janela tem 390 px THEN "Limites" SHALL não rolar de lado, e "Dar bônus", o diálogo e o estado de cada pessoa SHALL ser alcançáveis pelo toque e pelo teclado
18. WHEN a fatia fecha THEN "Limites" e o chat SHALL ter sido usados no browser com o `switch` real noutra porta, banco descartável e um gateway falso, em 1440 e 390 px, claro e escuro: a Ana bloqueada por perguntas feitas pela interface; a Helena dando o bônus pelo clique e pelo teclado; a Ana perguntando de novo na rota forte; a recusa acima da reserva; a reserva em zero; a pessoa sem limite; o carregando e o erro por stub; a reserva de "Limites" conferida contra "Uso" da Helena; e o Gate do `DESIGN.md`

### S2: O administrador sobe o teto do mês de um setor (P1)

O administrador abre "Limites", sobe o teto do Financeiro em 2000 tokens só neste mês, e a Helena vê a reserva 2000 maior.

**Acceptance Criteria**

19. WHEN o administrador ou o gestor chama `GET /api/uso` THEN cada `sectors[]` SHALL trazer `bonus_tokens`, a soma dos bônus do setor no mês pedido, e 0 quando não há
    - Financeiro com teto 10000 e um bônus de 2000 em 2026-11: `month=2026-11` -> `bonus_tokens` 2000, `monthly_cap_tokens` 10000, `effective_cap_tokens` 12000; `month=2026-12` -> 0, 10000, 10000
    - o caso forte: setor sem teto -> `bonus_tokens` 0, `effective_cap_tokens` e `reserve_tokens` nulos
20. The `switch` SHALL manter em `POST /api/setores/{slug}/bonus` as frases e os códigos de hoje, sem gravar nada em `usage_events`
    - gestor ou colaborador -> 403 "Só o administrador sobe o teto do mês."; setor que não existe -> 404; setor sem teto -> 422 "O administrador ainda não definiu o teto do setor."; zero ou menos -> 422 "Informe um bônus maior que zero."
21. WHEN o administrador ou o gestor abre "Limites" THEN o resumo SHALL mostrar como teto o teto do mês (`effective_cap_tokens`), de modo que teto menos distribuído é a reserva mostrada; WHILE `bonus_tokens` do setor é maior que zero THEN a tela SHALL mostrar também "Bônus do mês" com o valor e o teto de todo mês
    - Financeiro com teto 10000, bônus 2000 e 10500 distribuídos -> teto do mês 12000, distribuído 10500, reserva 1500; sem bônus -> os números de hoje
22. WHEN o administrador usa "Subir teto do mês" na linha de um setor THEN a tela SHALL abrir um diálogo com o nome do setor, o mês corrente por extenso, o teto de todo mês, um campo de tokens inteiros, a frase "O teto sobe só neste mês e a diferença entra na reserva do setor. Não pode ser desfeito." e os botões "Subir teto do mês" e "Cancelar"; os critérios 12 e 13 valem para este diálogo
23. WHEN o administrador informa um valor e confirma THEN a tela SHALL chamar `POST /api/setores/{slug}/bonus` com `tokens` e sem `month`, fechar o diálogo, mostrar "Teto de <setor> neste mês: N tokens." com o teto do mês que a API devolve, e mostrar o teto do mês, o bônus e a reserva que `GET /api/uso` devolve em seguida
24. IF a API recusa THEN o diálogo SHALL ficar aberto com a frase da resposta junto do campo, e a tela SHALL ficar como estava
25. WHILE o setor não tem teto THEN "Subir teto do mês" SHALL ficar desligado na linha, com a explicação "Defina o teto antes de subir o teto do mês." alcançável pelo ponteiro e pelo teclado
26. IF o administrador pede um teto de todo mês menor que o que está distribuído nos limites THEN a tela SHALL continuar mostrando a frase da API junto do campo, como hoje
    - teto 10000, limites somando 10000, bônus de setor 2000: teto 9999 -> 422 "Já estão distribuídos 10000 tokens neste setor."
27. WHEN a fatia fecha THEN "Limites" SHALL ter sido usada no browser como na S1, em 1440 e 390 px, claro e escuro: o administrador subindo o teto do mês pelo clique e pelo teclado; a Helena vendo a reserva maior e dando um bônus que antes não cabia; a recusa no setor sem teto; o resumo da empresa e o de cada setor fechando a conta do critério 21; "Limites" conferida contra "Uso"; e o Gate do `DESIGN.md`

### S3: O gestor zera o limite de uma pessoa (P2)

A Helena usa "Zerar limite" na linha do Bruno, confirma, e os tokens do limite dele voltam à reserva. O Bruno continua com o gasto do mês e fica sem a rota forte até receber um bônus ou um limite novo.

**Acceptance Criteria**

28. WHEN o gestor grava o limite 0 para uma pessoa do setor THEN o `switch` SHALL devolver o valor à reserva, manter o gasto do mês e os bônus do mês dela, e tratar a pessoa como quem atingiu o limite, sem apagar nem gravar nada em `usage_events`
    - teto 10000, Helena 8000, Ana com limite 1000 e gasto 400: `PUT` com 0 -> `monthly_limit_tokens` 0, `reserve_tokens` de 1000 para 2000; `GET /api/conta` da Ana -> `limite` 0, `gasto` 400, `percentual` 100, `estado` "bloqueio"; a pergunta na rota forte -> 429 "Você atingiu 100% do seu limite mensal na rota forte. Peça aumento ao gestor do seu setor."
    - o caso forte: a Ana com um bônus de 500 no mês -> depois de zerar, `effective_limit_tokens` 500, `limite` 500, `percentual` 80, `estado` "aviso", a rota forte responde; um bônus de 300 para quem tem limite 0 -> 200, `effective_limit_tokens` 300; o mesmo bônus para quem está sem limite definido -> 422 "Esta pessoa ainda não tem limite definido."
29. WHEN o gestor usa "Zerar limite" na linha de uma pessoa THEN a tela SHALL abrir uma confirmação com "Zerar o limite de <nome>?", a frase "O valor volta à reserva do setor e a rota forte para de responder a ela, a não ser que haja bônus neste mês. O gasto do mês não muda." e os botões "Zerar limite" e "Cancelar"
30. WHEN o gestor confirma THEN a tela SHALL chamar `PUT /api/pessoas/{email}/limite` com `monthly_limit_tokens` 0 e mostrar o limite 0 na linha, a reserva e o distribuído que a resposta devolve, e o estado da pessoa que `GET /api/uso` devolve em seguida; "Dar bônus" SHALL continuar ligado nessa linha enquanto houver reserva
31. WHEN o gestor usa "Cancelar" ou Esc na confirmação THEN a tela SHALL não chamar a API e a linha SHALL ficar como estava
32. WHILE o limite da pessoa é 0 ou não está definido THEN "Zerar limite" SHALL ficar desligado na linha; IF a chamada falha THEN a tela SHALL mostrar a frase da resposta junto da linha e o limite SHALL ficar como estava
33. WHEN a fatia fecha THEN "Zerar limite" SHALL ter sido usado no browser como na S1, em 1440 e 390 px, claro e escuro, pelo clique e pelo teclado: zerar o limite de uma pessoa com gasto; a reserva maior em "Limites" e igual em "Uso"; a pessoa no chat com a rota forte parada e o gasto igual ao de antes; um bônus dado a ela em seguida reabrindo a rota; o cancelar; e o Gate do `DESIGN.md`

## Design

Nenhuma captura veio com o pedido. A tela segue o `DESIGN.md` e a "Limites" que o `web/` já tem; o Gate do `DESIGN.md` fecha as duas fatias.

| Peça | Elemento focal (o que se lê em dois segundos) | Padrões compostos | Motion | Estados |
| --- | --- | --- | --- | --- |
| "Limites" do gestor (S1) | continua a reserva do setor, o maior número da tela e o cartão amarelo no escuro (`web/src/pages/Limites.tsx:91-115`): é ela que diz se dá para dar bônus | `Resumo` e `Numero` (`Limites.tsx:77-115`); linha de pessoa em tabela e em lista de 390 px (`Limites.tsx:147-158`, `:214-251`); etiqueta em pílula (`Limites.tsx:166`); frase de recusa junto do campo (`Limites.tsx:67-71`) | o `CountUp` da reserva roda de novo quando o número muda (`web/src/components/motion.tsx:58`); nada novo; o diálogo fica com a animação do antd | carregando e erro de hoje; reserva em zero com o próximo passo; pessoa sem limite; setor sem teto; recusa da API no diálogo |
| "Limites" do administrador (S2) | a reserva da empresa, como hoje | os mesmos; a linha do setor ganha o teto do mês e o bônus | o mesmo | setor sem teto; recusa da API no diálogo |
| "Zerar limite" (S3) | o botão na linha da pessoa, ao lado de "Dar bônus"; a reserva segue como o número focal | `Popconfirm` do antd sobre um `Button`; a linha de pessoa de hoje | nenhum; o `Popconfirm` fica com a animação do antd | desligado com limite 0 ou sem limite; enviando; falha junto da linha |
| Diálogo do bônus (S1 e S2) | o campo de tokens e a frase de que não se desfaz | `Modal` do antd com um `InputNumber`, o mesmo campo de `TokenField` (`Limites.tsx:47-62`) | nenhum | botão desligado sem valor válido; enviando; recusa |

O estado da pessoa é um `Tag` em tom de categoria; "bloqueado" não usa vermelho como decoração, e o vermelho fica para a frase de recusa, que é erro de sistema (AD-025). Os ícones saem de `@ant-design/icons` (`GiftOutlined` para o bônus da pessoa, `RiseOutlined` para o teto do mês). As frases dos critérios 9, 10, 14, 15, 22, 23 e 25 são as da tela; "Dar bônus" e "Subir teto do mês" são os rótulos da V1 (`switch/page.py:200`, `:221`).

## Out of scope

| Excluded | Why |
| --- | --- |
| Desfazer, reduzir ou apagar um bônus | capacidade nova, com rota e regra novas, e as tabelas só aceitam valor positivo; o PRD diz o que o gestor faz quando falta reserva: tira de outra pessoa ou pede ao administrador (`:146`) (P2) |
| Zerar o consumo de uma pessoa | o gasto é a soma dos turnos da rota forte em `usage_events` (`switch/store.py:457-464`); zerá-lo seria apagar ou esconder registro, e a regra do registro não se reabre. Dito pelo autor em 04/12/2026: "zerar o consumo não entra, porque o gasto vem do registro" |
| Pedido de bônus dentro do produto | o PRD deixa fora (`:95`) |
| Bônus para outro mês pela tela | "Limites", "Uso" e "Registros" só mostram o mês corrente; a API continua aceitando `month`, que a V1 usa (P4) |
| Histórico dos bônus dados (quem deu, quando) | capacidade nova; as tabelas guardam o valor e a data, não quem deu |
| Bônus no registro | o registro guarda o que o PRD lista (`:62`), e essa regra não se reabre |
| `access_denied` no 403 das rotas de bônus | é regra do registro; está aberto no item 8 do `STATE.md` para os quatro `PUT` e `POST` de limite, e não se resolve só aqui |
| `month` que não é texto no corpo do bônus | a tela nova não manda `month`; o comportamento não foi testado nesta sessão e fica anotado para uma correção com teste à parte |
| A tela inicial do gestor com "quem passou de 80% e quem está bloqueado" | é outro item da fila (`:73`); aqui o estado aparece só na linha de "Limites" |
| Tirar os controles de bônus do `/uso` da V1 | o `CLAUDE.md` manda tirar o HTML da V1 numa tarefa à parte, quando as telas novas cobrirem o que ele mostra |
| Dizer à pessoa, no chat, quanto do limite é bônus | o PRD pede o limite maior (`:145`); a conta do chat tem formato fechado na AD-035 (P3) |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| A1. Rótulos | "Dar bônus", "Subir teto do mês", "Bônus do mês", "Limite do mês", "Teto do mês" | os dois primeiros são os da V1; os outros dizem o prazo no próprio nome, para não confundir com o limite e o teto de todo mês - user, 04/12/2026: "concordo, aprovado." | y |
| A2. Depois de um bônus | a tela relê `GET /api/uso`, sem o carregando da página, e mostra o que voltou | a resposta do `POST` não traz o estado nem o percentual da pessoa, e o front não calcula - user, 04/12/2026: "concordo, aprovado." | y |
| A3. Quem perde o limite tendo bônus | fica como hoje: sem limite definido, a rota forte para; se o gestor definir o limite de novo no mesmo mês, o bônus volta a contar | é o que `effective` e `month_distributed` fazem (`switch/limits.py:33-45`); mudar pede regra nova - user, 04/12/2026: "concordo, aprovado." | y |
| A4. Passo do campo | inteiro, mínimo 1, passo de 1000 como o campo de limite | é o `TokenField` de hoje (`Limites.tsx:47-51`) - user, 04/12/2026: "concordo, aprovado." | y |
| A5. Banco da demo | o build usa banco descartável; `data/switch.db` não é tocado, e o que entra nele para a banca é o "Uso de preparação" do PRD (`:68`), feito pela interface | um bônus não se desfaz, e a decisão sobre o banco da demo está aberta no item 28 do `STATE.md` - user, 04/12/2026: "concordo, aprovado." | y |
| P1. Onde ficam os controles | dentro de "Limites", na linha da pessoa e na linha do setor, sem item novo no menu | a reserva já está ali, e é ela que decide se o bônus cabe - user, 04/12/2026: "concordo, aprovado." | y |
| P2. Bônus que não se desfaz | fica assim, e o diálogo diz "não pode ser desfeito" antes de gravar (critérios 9 e 22) | desfazer pede rota, regra e teste novos, e as tabelas só aceitam valor positivo - user, 04/12/2026: "concordo, aprovado." | y |
| P3. O que a pessoa vê | só o limite maior, na barra do chat e em "Uso"; o valor do bônus não aparece para ela | é o que o PRD diz (`:145`), e a conta do chat tem formato fechado na AD-035 - user, 04/12/2026: "concordo, aprovado." | y |
| P4. Mês do bônus pela tela | só o mês corrente; a tela não manda `month` | as telas novas só mostram o mês corrente - user, 04/12/2026: "concordo, aprovado." | y |
| P5. Bônus do gestor para si mesmo | pode, como já define o próprio limite | é o que a API faz hoje; a reserva é a mesma e o teto segura a soma - user, 04/12/2026: "concordo, aprovado." | y |
| P6. Pergunta paga no fim da S1 | uma pergunta só, com dado sintético, e só depois de um sim do autor dado na hora, junto com a decisão sobre o banco da demo; sem esse sim, a S1 fecha com o gateway falso | ela grava um bônus de dezembro no banco da demo, que não se desfaz. O "concordo" aceita a recomendação, que já pede o sim na hora; ele não é esse sim - user, 04/12/2026: "concordo, aprovado." | y |
| P7. Botão por pessoa com `Popconfirm` | "Zerar limite" com `Popconfirm` (S3, critérios 28 a 33); "Dar bônus" continua no diálogo dos critérios 9 a 13, sem `Popconfirm` depois dele | o bônus precisa de um número e o `Popconfirm` só confirma; o diálogo já é a confirmação. Zerar o consumo fica fora, nas palavras do autor - user, 04/12/2026: "concordo, aprovado." | y |

**Open questions:** none - P1 a P7 respondidas pelo autor em 04/12/2026 ("concordo, aprovado.") e A1 a A5 confirmadas na mesma resposta, registradas acima.

## Prazo e corte

Cabe até 08/12. A regra já existe e tem teste; o que entra é um campo na resposta de `GET /api/uso`, os testes dos critérios 1 a 7, 19, 20 e 28, e três controles numa tela que existe. Estimativa: S1 um dia com o uso no browser, S2 meio dia, S3 umas duas horas (a rota já aceita 0; entram um teste e um botão), revisão e passe de correção no meio dia seguinte. Se apertar, sai primeiro a S3, porque o gestor já consegue digitar 0 no campo de limite, e depois a S2: o bônus da pessoa sozinho já mostra o bloqueio sendo desfeito, e o administrador ainda sobe o teto de todo mês. Cortar a feature inteira depois do build é reverter os commits; as rotas e o `/uso` da V1 continuam de pé nos dois casos.

## Differences from the source

None - nenhuma fonte visual veio com o pedido; o PRD é a fonte, e o plano segue o que ele diz.

## Sources

- `.prd/chat-corporativo-com-switch.md:60-61`, `:73`, `:95`, `:145-149` - binding - o que é o bônus, quem dá, de onde sai, quando acaba e o lugar na fila
- AD-009 (bônus por `month_key`, bloqueio antes do gateway), AD-014 (só a rota forte gasta e trava), AD-035 (a conta do chat e a tela "Limites"), AD-038 e AD-044 (o que a tela mostra vem decidido da API), AD-025 (vermelho só em erro de sistema) - binding
- `.specs/features/nucleo-chat/plan.md`, S3, critérios 48 a 63 - binding - o limite na rota forte e a tela "Limites" sobre a qual esta feature constrói
- Componentes e props, conferidos nesta sessão nos tipos instalados (`web/node_modules`, antd 6.7.0, `@ant-design/icons` 6.3.4):
  - `Modal` `open`, `confirmLoading`, `title`, `onOk`, `onCancel`, `okText`, `cancelText`, `okButtonProps`, `destroyOnHidden`: `antd/es/modal/interface.d.ts:48`, `:50`, `:52`, `:54`, `:56`, `:65`, `:69`, `:77`, `:84` (`destroyOnClose`, `:80`, é o nome antigo e não entra)
  - `InputNumber` `status`: `antd/es/input-number/index.d.ts:65`; `min`, `precision`, `onPressEnter`: `@rc-component/input-number/lib/InputNumber.d.ts:22`, `:44`, `:50`; já em uso em `web/src/pages/Limites.tsx:47-62`
  - `Tag` `variant`: `antd/es/tag/index.d.ts:30`; uso em `Limites.tsx:166`
  - `Popconfirm` `title`, `description`, `onConfirm`, `okText`, `cancelText`, `okButtonProps`: `antd/es/popconfirm/index.d.ts:18`, `:19`, `:21`, `:23`, `:25`, `:26`
  - `Tooltip` `title`: `antd/es/tooltip/index.d.ts:85`
  - `Button`, `Card`, `Table`, `Flex`, `Typography`, `Skeleton`, `Empty`, `Grid.useBreakpoint`: já usados em `Limites.tsx`, sem prop nova
  - Ícones: `GiftOutlined`, `RiseOutlined` em `@ant-design/icons/es/icons/*.d.ts`
- Sem confirmação nesta sessão, a conferir no build antes de usar: o aviso de sucesso dos critérios 10 e 23 (`message` do antd por `App.useApp` ou `message.useMessage`; o `web/` ainda não usa nenhum dos dois) e um botão desligado dentro de `Tooltip` recebendo foco do teclado (critérios 15 e 25)
  - Conferido no build da S1: `App.useApp()` devolve `message: MessageInstance` (`antd/es/app/context.d.ts:10-11`), e o `<App>` do antd já envolve o app (`web/src/main.tsx:16`); `Modal` `focusable.focusTriggerAfterClose` (`antd/es/modal/interface.d.ts:114`, `antd/es/drawer/useFocusable.d.ts:2-4`; `focusTriggerAfterClose` solto está obsoleto, `:112`); `Tag` `variant` `'filled' | 'solid' | 'outlined'` (`antd/es/tag/index.d.ts:30`); ícones `StopOutlined`, `WarningOutlined`, `InfoCircleOutlined`. Um botão desligado não recebe foco: quem recebe é um `span` com `tabIndex={0}` em volta, com `Tooltip` `trigger={["hover", "focus"]}` como a `RotaTag` (`web/src/components/Turno.tsx:39-40`); o botão fica com `pointerEvents: "none"` para o ponteiro chegar ao invólucro
  - Conferido no passe de correção: `Input` `status` (`antd/es/input/Input.d.ts:35`), a ref `InputRef` com `focus` (`:2`, `:10`, `:75`), `onPressEnter` (`@rc-component/input/lib/interface.d.ts:78`) e os atributos nativos `readOnly` e `inputMode` pelo `InputHTMLAttributes` que as props estendem
  - Conferido no build da S3: o `Popconfirm` aceita uma promessa no `onConfirm` (o confirmar é um `ActionButton` com `actionFn: onConfirm`, `antd/es/popconfirm/PurePanel.js:67-76`, que espera a promessa com o carregando, `antd/es/_util/ActionButton.js:47-51`), embora o tipo diga `void` (`antd/es/popconfirm/index.d.ts:21`); o Esc fecha pelo `onEsc` do `@rc-component/trigger` (`es/index.js:232`), usado no browser; ícone `ClearOutlined` em `@ant-design/icons/es/icons/ClearOutlined.d.ts`
