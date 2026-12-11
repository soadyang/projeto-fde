# Versão da banca, R3c: a pessoa muda de setor e de perfil, e envia a própria imagem

**Approved**: 2026-12-10 - user: "aprovo os três planos como estão, recomendado."
**Settled mid-build:** 10/12/2026, S2 - `tests/test_cargo.py:316` quebrou com a coluna `conversations.author_role` (compara `SELECT *` das conversas antes e depois da subida). Pergunta: comparar as colunas antigas, usar tabela à parte ou parar. Autor: "Comparar as colunas antigas (Recomendado)". A comparação de `conversations` passa a usar as colunas que o teste conhecia; `turns` e `usage_events` seguem inteiras. 10/12/2026, S5 - o aviso fixo da lista de conversas ("O gestor do seu setor pode ler estas conversas.", fixado em `tests/test_equipe.py:445`) deixa de valer para as conversas antigas depois de uma mudança. Pergunta: trocar o aviso ou manter. Autor: "Trocar o aviso (Recomendado)". O texto passa a "O gestor do setor pode ler as conversas que você escreve como colaborador.", e o teste afirma o texto novo.
**Review:** sent at 016fad4
**Fix pass:** done - P1: o "Uso" e o Início do colaborador que mudou de setor somam as linhas dos dois setores (`scope_snapshot`, `_colaborador` e `inicio._turnos`) e batem com Registros e Ranking, com teste novo em `tests/test_mudanca_setor.py`; P2: teste de que `ler_corpo` para no teto (`tests/test_imagem.py`); P3: voltar de Administrador ao perfil de antes devolve o setor ao campo em "Editar pessoa"; P4: com o setor sem gestor, a prévia diz "As conversas novas vão para o próximo gestor do …", com teste em `tests/test_mudanca_perfil.py`. Ficou como está: o Ranking do administrador põe todos os turnos de quem mudou no setor do turno mais recente (regra de antes da R3c, em `switch/ranking.py`); a "Equipe" mais alta que a janela no exemplo, anterior à R3c, vai para o STATE.

Plano de 10/12/2026, sessão do Fable 5.2 (AD-004). É a terceira das três rodadas da R3 (a tabela "Ordem" e as respostas do autor estão em `.specs/features/versao-banca-r3/plan.md`). Constrói-se depois da R3a e da R3b; pela fila de corte do PRD, é a primeira a sair. O build, a revisão por subagente novo e o passe de correção rodam no Opus 5.5.

## Problem

O PRD de 10/12/2026 diz o que acontece quando uma pessoa muda de setor ou de perfil, e o produto não deixa mudar. Lido no código em 10/12, sem rodar nada:

- Não há rota que mude o setor ou o perfil de quem já existe (`switch/api.py:478-554`: listar, criar, desativar, limite e bônus). Para mover alguém, o administrador desativa a pessoa e cria outra, e o histórico fica em duas pessoas.
- O gestor lê uma conversa só quando duas coisas batem: o setor atual da pessoa e o setor gravado na conversa (`switch/store.py:714-719`, `:726-738`). O PRD pede outra regra: a conversa fica no setor em que nasceu. Hoje, se a pessoa mudasse de setor, as conversas antigas não apareceriam para nenhum gestor; `tests/test_equipe.py:153` e `:318` afirmam exatamente isso.
- A conversa guarda o setor em que nasceu (`conversations.sector_id`, gravado em `switch/api.py:270`) e não guarda o perfil de quem a criou. Sem ele, não dá para manter fechadas as conversas que alguém escreveu como gestor.
- A lista de pessoas de cada setor em "Uso" sai do setor atual da pessoa, e o custo do setor sai do setor gravado no evento (`switch/usage.py:224-246`). Com uma pessoa movida, a soma das pessoas deixaria de dar o total do setor.
- "Um gestor por setor" não é regra do código: o cadastro aceita um segundo gestor (`tests/test_pessoas.py:307` cria um no RH).
- Ninguém envia imagem. O único envio de arquivo é o PDF do chat, sem limite de tamanho (`switch/api.py:286-302`, `switch/pdf.py:12-24`), e a única pasta gravável é a do banco (`docker-compose.yml:52-53`).

Quem paga: o administrador, que não consegue acompanhar uma mudança de equipe sem perder o histórico, e o autor, que tem no PRD sete linhas de Journey sem tela que as cumpra.

Quando isto fechar: o administrador muda uma pessoa de setor ou de perfil numa tela que diz, antes de salvar, o que volta para a reserva e o que acontece com as conversas. O gestor antigo continua lendo as conversas que nasceram no setor dele, o novo lê só as novas, e a pessoa lê as antigas sem perguntar nelas. "Uso" continua fechando a conta dos dois setores. E cada pessoa troca o avatar gerado por uma imagem dela, até 1 MB, vista só por quem tem sessão.

## Shape

Reusa a rota de edição e o painel "Editar pessoa" da R3a, a transação da desativação (`Store.deactivate_person`, que já devolve o limite à reserva), a validação de `switch/pessoas.py`, o envio por corpo bruto do anexo (`switch/api.py:286-302`) e o `avatar` da R3a, que já traz o campo `imagem`. Toda regra que muda o que a pessoa vê (o que a mudança devolve à reserva, quem pode virar gestor, o último administrador, quem lê qual conversa, qual conversa aceita pergunta, quem aparece em cada setor de "Uso", o tipo e o tamanho da imagem) roda no `switch`, onde o `pytest` alcança; o front mostra as consequências que a API escreve.

1. Administrador escolhe setor ou perfil em "Editar pessoa" -> `web/src/pages/Pessoas.tsx` (exists) pede a prévia -> `switch/api.py` (exists) -> `switch/mudanca.py` (new) decide se pode e escreve as consequências (door 2).
2. Administrador confirma -> `switch/api.py` (exists) -> `switch/mudanca.py` (new) -> `switch/store.py` (exists) muda setor e perfil, zera o limite e tira o bônus do mês, numa transação (doors 3 e 4).
3. Pessoa abre o chat -> `switch/api.py` (exists) -> `switch/conversa.py` (exists) marca só para leitura a conversa que nasceu noutro setor ou noutro perfil (door 5) -> `web/src/pages/Chat.tsx` (exists) mostra o aviso e desliga o campo.
4. Gestor abre "Equipe" -> `switch/api.py` (exists) -> `switch/store.py` (exists) escolhe as conversas pelo setor e pelo perfil gravados nelas (door 1) -> `switch/equipe.py` (exists) -> `web/src/pages/Equipe.tsx` (exists).
5. Qualquer perfil abre "Uso" -> `switch/usage.py` (exists) põe em cada setor quem tem evento nele no mês (door 6) -> `web/src/pages/Uso.tsx` (exists); `switch/indicators.py` (exists) conta cada pessoa uma vez.
6. Pessoa envia a imagem em "Meu perfil" -> `web/src/components/MeuPerfil.tsx` (exists, da R3a) -> `switch/api.py` (exists) -> `switch/imagem.py` (new) confere tipo e tamanho e grava o arquivo (door 7) -> `switch/avatar.py` (exists, da R3a) passa a devolver `imagem`.
7. out: `web/src/components/PessoaAvatar.tsx` (exists, da R3a) mostra a imagem no lugar do desenho, e os documentos da banca dizem a regra nova.

```mermaid
flowchart TD
    PP["web/src/pages/Pessoas.tsx (exists)"]
    API["switch/api.py (exists)"]
    MUD["switch/mudanca.py (new)"]
    STO["switch/store.py (exists)"]
    CON["switch/conversa.py (exists)"]
    EQU["switch/equipe.py (exists)"]
    USA["switch/usage.py (exists)"]
    IND["switch/indicators.py (exists)"]
    IMG["switch/imagem.py (new)"]
    AVA["switch/avatar.py (exists)"]
    CH["web/src/pages/Chat.tsx (exists)"]
    EQ["web/src/pages/Equipe.tsx (exists)"]
    US["web/src/pages/Uso.tsx (exists)"]
    MP["web/src/components/MeuPerfil.tsx (exists)"]
    PA["web/src/components/PessoaAvatar.tsx (exists)"]
    PP -->|1. prévia| API
    API -->|1. pode e consequências| MUD
    MUD -->|2. transação| STO
    API -->|3. só leitura| CON
    CON -->|3. aviso| CH
    STO -->|4. conversas do setor| EQU
    EQU -->|4. lista| EQ
    API -->|5. quem tem evento| USA
    USA -->|5. pessoas por setor| US
    USA -->|5. uma vez por pessoa| IND
    MP -->|6. envia| API
    API -->|6. confere e grava| IMG
    IMG -->|6. imagem| AVA
    AVA -->|7. mostra| PA
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | "As conversas da equipe" eram as conversas de quem é colaborador do setor hoje; passam a ser as que nasceram no setor, escritas por quem era colaborador naquele momento. Quem ramifica nisso hoje: `switch/store.py:696-738` (`team`, `team_author`), `switch/equipe.py:30-49`, `web/src/pages/Equipe.tsx` |
| domain | "A conversa é sua" queria dizer que você lê e continua; passa a haver a conversa que é sua e só se lê. Quem ramifica hoje: `switch/api.py:700-709` (`_own`), `switch/api.py:307` (o envio da pergunta), `web/src/pages/Chat.tsx` |
| domain | "As pessoas do setor" em "Uso" eram as que estão no setor hoje; passam a ser também as que têm evento gravado nele no mês. Quem ramifica hoje: `switch/usage.py:241-255`, `switch/indicators.py:141`, `web/src/pages/Uso.tsx:237-298` |
| domain | "Gestor" era um perfil sem limite de quantidade; passa a ser no máximo um ativo por setor. Quem cria gestor hoje: `switch/pessoas.py:30-57` |
| stored data | `conversations` ganha uma coluna, preenchida uma vez na subida, nas conversas que já existem, com o perfil que a pessoa tem hoje (resposta 18). É a única escrita em linhas antigas do banco medido; turnos, registro e custo não mudam. `users` ganha duas colunas nulas. O bônus do mês de quem muda de setor ou vira administrador é apagado de `user_month_bonuses` |
| readers | `Equipe.tsx`, `Chat.tsx`, `Uso.tsx`, `Indicadores.tsx`, `Limites.tsx`, o Início do gestor e a pesquisa leem o que muda: critérios 9 a 22; `switch/page.py` (HTML da V1) lê o relatório de uso e passa a receber a pessoa que saiu, com a marca; os documentos que descrevem a leitura do gestor e o cadastro: critérios 47 a 50 |

```mermaid
erDiagram
    sectors ||--o{ users : "tem"
    sectors ||--o{ conversations : "onde nasceu"
    users ||--o{ conversations : "escreveu"
    users ||--o{ user_month_bonuses : "recebeu"
    users ||--o{ usage_events : "gera"
    sectors ||--o{ usage_events : "onde foi"
```

New: nenhuma tabela. Em `conversations`, o perfil de quem a criou; em `users`, a imagem enviada. One-way constraints: `conversations.author_role` preenchida em toda conversa depois da subida (door 1); no máximo um gestor ativo por setor, garantido na transação da escrita (door 4).

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `GET /api/pessoas/{email}/mudanca` | `perfil`, `setor` | a prévia da porta 2 | `200`, `401`, `403`, `404`, `422` | o administrador; os outros recebem 403, sem evento, como nas outras rotas de pessoas |
| `PUT /api/pessoas/{email}` | acrescenta `perfil` e `setor`, opcionais | a pessoa, e `limite_devolvido` quando houve devolução | `200`, `401`, `403`, `404`, `422` | o administrador; os outros recebem 403 |
| `POST /api/pessoas` | nada novo | a recusa nova quando o setor já tem gestor | `201`, `401`, `403`, `409`, `422` | o administrador, como hoje |
| `GET /api/pessoas` | nada novo | acrescenta `setores_sem_gestor` | `200`, `401`, `403` | o administrador, como hoje |
| `GET /api/conversas`, `GET /api/conversas/{id}` | nada novo | cada conversa ganha `somente_leitura` e `aviso` (porta 5) | `200`, `401`, `403`, `404` | a dona da conversa, como hoje |
| `POST /api/conversas/{id}/turnos`, `PUT /api/conversas/{id}/anexo` | nada novo | a recusa da porta 5 numa conversa só para leitura | `200`, `401`, `403`, `404`, `409`, `422` | a dona da conversa; quem não é a dona continua no 403 de hoje, com "entrada recusada" |
| `GET /api/equipe`, `GET /api/equipe/conversas/{id}` | nada novo | as conversas pela regra da porta 1; cada pessoa ganha `situacao` | `200`, `401`, `403`, `404` | o gestor, só as conversas nascidas no setor dele; os outros recebem a recusa de hoje, com o evento de hoje |
| `GET /api/uso` | nada novo | cada pessoa de um setor ganha `mudou_de_setor` (porta 6) | `200`, `401`, `422` | quem tem sessão, no próprio alcance |
| `PUT /api/perfil/imagem` | o arquivo no corpo, com `Content-Type` | a `pessoa` da sessão, com `avatar.imagem` | `200`, `401`, `403`, `413`, `422` | quem entrou com senha, para si; a sessão nascida do atalho recebe 403 |
| `DELETE /api/perfil/imagem` | nada | a `pessoa` da sessão, com `avatar.imagem` nulo | `200`, `401`, `403` | quem entrou com senha, para si; a sessão nascida do atalho recebe 403 |
| `DELETE /api/pessoas/{email}/imagem` | nada | a pessoa, com `avatar.imagem` nulo | `200`, `401`, `403`, `404` | o administrador; os outros recebem 403 |
| `GET /api/avatares/{id}` | `v`, opcional | os bytes da imagem, com o tipo gravado | `200`, `401`, `404` | quem tem sessão; sem sessão, 401 |

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. O perfil de quem criou a conversa | `conversations.author_role TEXT`, com `'gestor'` ou `'colaborador'`, gravado na criação. Na subida, toda conversa com o campo nulo recebe o perfil que a pessoa tem naquele momento, uma vez; conversa de quem hoje é administrador recebe `'colaborador'`. O gestor lê a conversa quando `sector_id` é o setor dele, `author_role` é `'colaborador'`, a conversa não é dele e tem ao menos um turno | Decidir pelo perfil atual da pessoa: quem deixa de ser gestor teria as conversas antigas abertas ao sucessor (resposta 18) |
| 2. A prévia da mudança | `{"permitida": bool, "recusa": {"detail", "campo"} \| null, "consequencias": ["<frase>", ...]}`, escrita por `switch/mudanca.py`; `PUT /api/pessoas/{email}` aplica a mesma decisão e responde 422 com a mesma `recusa` | Frases de consequência no front: a regra do limite e das conversas seria escrita duas vezes, e a tela poderia prometer o que o `switch` não faz |
| 3. O que a mudança de setor grava | Numa transação: `users.sector_id` novo, `users.monthly_limit_tokens = NULL`, as linhas do mês corrente da pessoa em `user_month_bonuses` apagadas. `usage_events`, `turns` e `conversations` não mudam. As sessões da pessoa continuam | Manter o bônus e filtrar pelo setor: a pessoa que voltasse ao setor antigo no mesmo mês teria o bônus de volta sem ninguém dar |
| 4. Um gestor ativo por setor | A checagem e a escrita na mesma transação de `Store`, com o banco travado para escrita desde o começo dela; a recusa é 422 `{"detail": "O setor <nome> já tem gestor: <nome da pessoa>.", "campo": "perfil"}`, igual ao criar, promover e mover | Um índice único no banco: os bancos de teste e o gerador de exemplo criam pessoas em ordens que o índice recusaria no meio, e desativar não libera um índice simples |
| 5. A conversa só para leitura | Uma conversa aceita pergunta e anexo só enquanto `sector_id` e `author_role` dela são o setor e o perfil atuais da dona. Fora disso: `somente_leitura: true`, `aviso` com a frase de `switch/jornada.py`, e `POST …/turnos` e `PUT …/anexo` respondem 409 com a mesma frase, sem chamar modelo, sem turno e sem evento | Copiar a conversa para o setor novo: o gestor novo leria o que nasceu no setor antigo, contra a AD-062 |
| 6. Quem aparece em cada setor de "Uso" | A lista de pessoas de um setor no mês é a união de quem está nele hoje com quem tem evento gravado nele no mês; quem está na lista só pelo evento vem com `mudou_de_setor: true`, sem limite e sem percentual, e conta só os eventos daquele setor. A barra do limite da pessoa conta a rota forte do mês inteiro, em todos os setores | Mover os eventos do mês com a pessoa: muda o custo de dois setores depois do fato, contra o PRD (resposta 20) |
| 7. A imagem do avatar | Arquivo em `<pasta do banco>/avatares/<id da pessoa>.<png\|jpg\|webp>`, com o nome feito só do `id`; `users.avatar_image TEXT` nula (a extensão) e `users.avatar_image_at TEXT` nula; `avatar.imagem` é `"/api/avatares/<id>?v=<avatar_image_at>"` ou `null`. Aceita PNG, JPEG e WebP pelos primeiros bytes do arquivo, até 1.048.576 bytes, com o corpo lido até esse teto e não além. Servida com o tipo gravado, `X-Content-Type-Options: nosniff` e `Cache-Control: private` | A imagem dentro do banco: o banco medido cresceria a cada envio (resposta 17). Aceitar SVG: é um documento que roda script no navegador de quem olha |
| 8. A mudança na rota de edição | `PUT /api/pessoas/{email}` aceita `perfil` (`"admin"`, `"gestor"`, `"colaborador"`) e `setor` (o slug) junto de `nome` e `cargo`, e aplica tudo numa transação; `perfil: "admin"` ignora `setor`; sair de administrador sem `setor` dá 422 com `campo: "setor"` | Duas rotas, uma para setor e outra para perfil: a mudança de administrador para colaborador precisa das duas coisas de uma vez |

- Nothing else in this change is hard to reverse
- Decidido no build da S1 (AD-075): a porta 6 conta quem tem turno gravado no setor no mês, a mesma regra da desativada; um evento de recusa sozinho não põe a pessoa na lista. A linha vem com `mudou_de_setor`, sem limite, percentual nem faixa, e Limites, o Início do gestor e a página HTML da V1 a pulam. Rejeitado: contar qualquer evento, que poria na lista do setor antigo, com zero turnos, quem só teve uma entrada recusada

## Criteria

### S1: O administrador muda uma pessoa de setor (P1)

A pessoa passa para o setor novo sem limite, o que ela tinha volta para a reserva do setor antigo, e "Uso" continua fechando a conta dos dois setores.

**Acceptance Criteria**

1. WHEN o administrador manda `PUT /api/pessoas/{email}` com um `setor` diferente do atual THEN the `switch` SHALL gravar a porta 3 numa transação e devolver a pessoa no setor novo, sem limite definido, com `limite_devolvido` igual ao limite mais o bônus do mês que ela tinha.
   - Bruno com limite 6.200 e bônus de 1.000 no mês → `limite_devolvido` 7.200, e a reserva do Financeiro sobe 7.200; pessoa sem limite → `limite_devolvido` 0; o mesmo setor de hoje → 200 e nada muda; setor que não existe → 422 com `campo: "setor"`
2. WHEN a pessoa que mudou recebe um limite no setor novo THEN o limite SHALL valer sem o bônus do setor antigo.
   - bônus de 1.000 no Financeiro, mudança para o Jurídico, limite de 3.000 lá → o limite do mês é 3.000, não 4.000; volta ao Financeiro no mesmo mês → chega sem limite e sem bônus
3. The consumo do mês SHALL acompanhar a pessoa: a barra do limite dela conta a rota forte do mês em todos os setores.
   - 1.906 tokens na rota forte no Financeiro, mudança, limite de 5.000 no Jurídico → 1.906 / 5.000 (38%), faixa "baixa"; 1.906 gastos e limite novo de 1.500 → bloqueada no Jurídico
4. The turnos e os eventos já gravados SHALL continuar no setor em que foram gravados: o custo, os tokens e os turnos por rota do setor antigo e o registro do gestor antigo são os mesmos antes e depois da mudança.
5. The `GET /api/uso` SHALL listar em cada setor, no mês, quem está nele e quem tem evento gravado nele (porta 6), e a soma das pessoas de um setor SHALL ser igual ao total do setor em tokens, custo e turnos por rota.
   - Ana com 5 turnos no Financeiro muda para o Jurídico e faz 2 lá → no Financeiro, Ana com 5 turnos, `mudou_de_setor` verdadeiro e sem limite; no Jurídico, Ana com 2 turnos e o limite novo; no mês seguinte, Ana só no Jurídico
6. The `GET /api/indicadores` SHALL contar cada pessoa uma vez: quem tem turnos em dois setores é uma pessoa ativa, e o custo dela no mês é a soma dos dois.
7. IF a pessoa é gestora e o setor de destino já tem gestor ativo THEN the `switch` SHALL recusar com a frase da porta 4; WHEN a mudança é aceita THEN o setor de origem SHALL ficar sem gestor, e os limites já dados nele continuam valendo.
8. IF a pessoa está desativada THEN the `switch` SHALL responder 422 com "Pessoa desativada não muda de setor nem de perfil."; the nome e o cargo dela SHALL continuar editáveis.
9. WHEN `GET /api/pessoas/{email}/mudanca` recebe `setor` THEN the `switch` SHALL devolver a prévia da porta 2 sem gravar nada, com uma frase para cada consequência: o que volta à reserva, que ela chega sem limite, que os turnos do mês ficam no custo do setor antigo, e com quem ficam as conversas.
   - Ana, limite 20.000, do Financeiro para o Jurídico → `permitida` verdadeiro e a frase "O limite de 20.000 tokens volta para a reserva do Financeiro."; destino com gestor, para uma gestora → `permitida` falso e a `recusa`
10. WHEN o administrador escolhe outro setor em "Editar pessoa" THEN o painel SHALL mostrar as consequências da prévia antes do botão "Salvar"; IF a prévia vem recusada THEN o painel SHALL mostrar a recusa no campo e desligar "Salvar".
11. WHEN o administrador salva a mudança THEN a lista SHALL mostrar a pessoa no setor novo, "sem limite definido", e a mensagem com o que voltou à reserva.
12. WHEN o gestor do setor novo abre "Limites" THEN a pessoa SHALL estar na lista, sem limite; WHEN o gestor do setor antigo abre "Limites" THEN ela não SHALL estar, e a reserva SHALL estar maior.
13. WHEN o gestor ou o administrador abre "Uso" THEN a pessoa que saiu SHALL aparecer na lista do setor antigo com a etiqueta "mudou de setor", sem barra de limite.

### S2: Cada conversa fica no setor em que nasceu (P1)

O gestor antigo continua lendo as conversas antigas, o novo lê só as novas, e a pessoa lê as antigas sem perguntar nelas.

**Acceptance Criteria**

14. WHEN a pessoa cria uma conversa THEN the `switch` SHALL gravar nela o setor e o perfil da pessoa naquele momento (porta 1).
15. WHEN o `switch` sobe sobre um banco em que as conversas não têm `author_role` THEN SHALL preencher cada uma com o perfil atual da dona, uma vez, sem mudar nenhum outro campo de `conversations` e nenhuma linha de `turns` ou de `usage_events`; WHEN ele sobe de novo THEN nada SHALL mudar.
    - conversa da gestora → `'gestor'`; conversa de colaborador → `'colaborador'`; `updated_at` igual antes e depois
16. The gestor SHALL ler, em `GET /api/equipe` e em `GET /api/equipe/conversas/{id}`, as conversas da porta 1 e nenhuma outra.
    - Ana muda do Financeiro para o Jurídico: Helena lê as conversas antigas da Ana e não lê as novas; Igor lê as novas e recebe 403, com "entrada recusada", nas antigas
    - Helena deixa de ser gestora e vira colaboradora; Lúcia passa a gestora do Financeiro: Lúcia não lê as conversas que Helena escreveu como gestora, e lê as que Helena cria depois
    - Bruno vira administrador: Helena continua lendo as conversas dele
    - Ana é promovida a gestora do próprio setor: ninguém mais lê as conversas antigas dela
17. The `GET /api/equipe` SHALL listar, além dos colaboradores do setor, quem tem conversa legível nele e já não é colaborador dali, com `situacao` "mudou de setor", "agora é gestor", "agora é administrador" ou "desativada".
18. WHILE o setor ou o perfil atuais da dona diferem dos gravados na conversa the `switch` SHALL devolver a conversa com `somente_leitura` verdadeiro e o `aviso`, e SHALL responder 409 com a mesma frase a `POST …/turnos` e a `PUT …/anexo`, sem chamar modelo, sem gravar turno e sem gravar evento.
    - Ana, que mudou de setor, pergunta numa conversa antiga → 409, e o limite dela não muda; pergunta numa conversa nova → respondida, e o turno entra no setor novo
    - Helena, que virou colaboradora no mesmo setor, pergunta numa conversa que criou como gestora → 409
    - quem volta ao setor e ao perfil de origem → a conversa antiga aceita pergunta de novo
19. WHEN a pessoa cria uma conversa depois da mudança THEN ela SHALL nascer no setor novo, e os turnos dela SHALL entrar no registro e no custo do setor novo.
20. The pesquisa da pessoa SHALL continuar achando texto nas conversas só para leitura, e abrir a conversa encontrada.
21. WHEN a pessoa abre uma conversa só para leitura THEN a tela SHALL mostrar os turnos, o `aviso` acima do campo ("Esta conversa é do setor <nome>, em que você estava. Ela fica só para leitura.", ou a frase do perfil), o campo de pergunta desligado e o botão "Nova conversa".
22. WHEN a pessoa olha o histórico do chat THEN cada conversa só para leitura SHALL trazer uma marca "só leitura" ao lado da data.
23. WHEN o gestor abre "Equipe" THEN quem saiu do setor e deixou conversa legível SHALL aparecer na lista com a `situacao` ao lado do nome, e as conversas dela SHALL abrir como as outras.

### S3: O administrador muda o perfil de uma pessoa (P2)

Gestor vira colaborador, colaborador vira gestor de um setor sem gestor, alguém vira administrador ou deixa de ser, e o último administrador não sai.

**Acceptance Criteria**

24. WHEN o administrador muda um gestor para colaborador THEN the pessoa SHALL continuar no setor, com o limite e as conversas, e SHALL perder "Equipe" e "Limites": `GET /api/equipe` e a rota de limite respondem a ela a recusa de quem não é gestor, e o menu dela vem sem essas telas.
25. WHEN um setor fica sem gestor ativo THEN `GET /api/pessoas` SHALL trazê-lo em `setores_sem_gestor`, os limites já dados nele SHALL continuar valendo no chat, e ninguém SHALL conseguir mudar limite ou dar bônus nele até haver gestor.
26. IF o administrador muda um colaborador para gestor, ou cria um gestor, num setor que já tem gestor ativo THEN the `switch` SHALL recusar com a frase da porta 4; IF o gestor do setor está desativado THEN a mudança SHALL ser aceita.
    - RH com a Lúcia ativa: criar um gestor no RH → 422 "O setor RH já tem gestor: Lúcia …."; Lúcia desativada → aceito; dois pedidos ao mesmo tempo para o mesmo setor vazio → um aceito e um recusado
27. WHEN o administrador muda alguém para administrador THEN the pessoa SHALL ficar sem setor, sem limite e sem o bônus do mês, com `limite_devolvido` no retorno; os turnos dela continuam no registro e no custo do setor; as conversas dela continuam com o gestor do setor em que nasceram; o menu dela vem sem o chat, e as rotas do chat respondem a ela a recusa de hoje para o administrador.
28. WHEN o administrador muda um administrador para gestor ou colaborador THEN `setor` SHALL ser obrigatório e a pessoa SHALL chegar sem limite definido; IF ela é o último administrador ativo THEN the `switch` SHALL responder 422 com "É o último administrador ativo." e `campo: "perfil"`.
    - dois administradores ativos, um rebaixa o outro → aceito; um deles se rebaixa → aceito, e o pedido seguinte dele já vem como o perfil novo; um administrador ativo e um desativado → recusado
29. WHEN `perfil` e `setor` vêm juntos THEN the `switch` SHALL aplicar os dois na mesma transação ou nenhum.
30. WHEN o perfil de uma pessoa muda THEN as sessões dela SHALL continuar, e o pedido seguinte SHALL ser respondido pelo perfil novo; the atalho de troca de pessoa SHALL seguir o perfil atual de quem entrou.
31. WHEN `GET /api/pessoas/{email}/mudanca` recebe `perfil` THEN the prévia SHALL trazer uma frase para cada consequência: o que a pessoa perde ou ganha de tela, o que volta à reserva, se o setor fica sem gestor, e com quem ficam as conversas.
32. WHEN o administrador escolhe outro perfil em "Editar pessoa" THEN o painel SHALL mostrar as consequências antes de "Salvar", pedir o setor quando a pessoa deixa de ser administradora, e mostrar a recusa no campo quando houver.
33. WHEN o administrador abre "Usuários" e há setor sem gestor THEN a tela SHALL mostrar um aviso com o nome de cada setor sem gestor e o próximo passo ("escolha uma pessoa do setor e mude o perfil para gestor").
34. WHEN a pessoa que mudou de perfil recarrega o produto THEN o menu e a tela inicial SHALL ser os do perfil novo; IF ela está numa tela que o perfil novo não tem THEN SHALL ver o 403 de hoje, com a saída para o início.
35. WHEN o administrador usa "Nova pessoa" e escolhe gestor num setor que já tem gestor THEN o formulário SHALL mostrar a recusa no campo do perfil.

### S4: A pessoa envia a própria imagem (P2)

Em "Meu perfil", a pessoa troca o avatar desenhado por uma imagem dela, e pode voltar ao desenho.

**Acceptance Criteria**

36. WHEN a pessoa manda `PUT /api/perfil/imagem` com um PNG, um JPEG ou um WebP de até 1.048.576 bytes THEN the `switch` SHALL gravar o arquivo da porta 7, apagar a imagem anterior dela e devolver a pessoa com `avatar.imagem` preenchido.
    - PNG de 1.048.576 bytes → aceito; de 1.048.577 → 413 "A imagem passa de 1 MB."; segundo envio, agora JPEG → só o arquivo JPEG fica na pasta
37. IF o conteúdo não começa como PNG, JPEG ou WebP THEN the `switch` SHALL responder 422 com "Só aceito imagem PNG, JPEG ou WebP.", sem gravar arquivo e sem gravar evento no registro.
    - SVG → 422; GIF → 422; PDF com `Content-Type: image/png` → 422; arquivo vazio → 422; PNG com `Content-Type: text/plain` → aceito, porque vale o conteúdo
38. The nome do arquivo gravado SHALL sair só do `id` da pessoa e do tipo conferido, nunca do nome nem do cabeçalho enviados.
39. IF a sessão nasceu do atalho de troca de pessoa THEN `PUT` e `DELETE /api/perfil/imagem` SHALL responder 403 com "Só a própria pessoa envia a imagem dela."
40. WHEN a pessoa manda `DELETE /api/perfil/imagem`, ou o administrador manda `DELETE /api/pessoas/{email}/imagem` THEN the arquivo SHALL ser apagado e `avatar.imagem` SHALL voltar a `null`; IF quem chama a segunda rota não é administrador THEN SHALL responder 403.
41. WHEN alguém com sessão pede `GET /api/avatares/{id}` THEN the `switch` SHALL devolver os bytes com o tipo gravado e os cabeçalhos da porta 7; IF não há sessão THEN 401; IF a pessoa não tem imagem THEN 404.
42. WHEN a pessoa abre "Meu perfil" THEN o painel SHALL ter "Enviar imagem", com a frase "PNG, JPEG ou WebP, até 1 MB", e, quando há imagem, "Remover imagem".
43. WHEN a pessoa escolhe um arquivo aceito THEN o avatar do painel e o do menu SHALL passar a mostrar a imagem, recortada no círculo, e ela SHALL continuar depois de recarregar; WHILE o envio corre the botão SHALL mostrar que está enviando.
44. IF o arquivo é recusado THEN o painel SHALL mostrar a frase do `switch` e o avatar SHALL continuar como estava.
45. WHEN a pessoa tem imagem THEN toda tela que mostra o avatar dela SHALL mostrar a imagem; WHEN ela remove THEN SHALL voltar o desenho, com a cor escolhida; IF a imagem não carrega THEN a tela SHALL mostrar o desenho.
46. WHEN o administrador abre "Editar pessoa" de quem tem imagem THEN o painel SHALL ter "Remover imagem", com confirmação, e não SHALL ter envio.

### S5: Os documentos dizem a regra nova (P2)

Quem lê as entregas encontra a leitura do gestor, o cadastro e o perfil como ficaram.

**Acceptance Criteria**

47. The `docs/01-ontologia.md`, `docs/02-contrato-de-sucesso.md`, `docs/03-sistema.md` e `docs/glossario-e-decisoes.md` SHALL dizer que cada conversa fica no setor em que nasceu, que o gestor lê as que nasceram no setor dele escritas por colaborador, e que depois de mudar de setor ou de perfil a pessoa lê as antigas sem perguntar nelas.
48. The `README.md`, `docs/01-ontologia.md` e `docs/03-sistema.md` SHALL dizer que o administrador muda o setor e o perfil de uma pessoa, o que volta à reserva, que há um gestor por setor e que o último administrador não muda de perfil.
49. The `README.md` e `docs/03-sistema.md` SHALL dizer que a pessoa pode enviar uma imagem de até 1 MB no lugar do avatar gerado, onde o arquivo fica e quem o vê; the ajuda de "Usuários" e de "Equipe" e o aviso fixo do chat em `switch/jornada.py` e `switch/equipe.py` SHALL seguir a regra nova.
50. The `CHANGELOG.md` SHALL ganhar a entrada desta rodada; `python -m pytest` SHALL continuar passando nos testes de documento; IF `docs/06-case.md` muda THEN the build SHALL imprimir `docs/06-case.pdf` de novo pelo caminho do item 89 do STATE e avisar o autor de que a assinatura vale para a versão nova.
51. IF um arquivo versionado por este plano cita empresa, cliente ou projeto de terceiros, ou a origem do material de referência, ou traz imagem de pessoa real THEN the build SHALL parar antes do commit.

## Design

Vale para S1 a S4. O Gate do `DESIGN.md` decide se cada tela está pronta; a tela é usada no browser em 1440 px e em 390 px, claro e escuro, sobre uma cópia temporária do banco. A imagem usada no browser é gerada pelo próprio build (uma forma geométrica), nunca foto.

| Tela | Elemento focal | Padrões do showcase compostos | Motion | Estados |
| --- | --- | --- | --- | --- |
| "Editar pessoa" com setor e perfil | A lista de consequências, acima de "Salvar" | `showcase/src/pages/Employees.tsx:219-335` (edição em painel com `Form`), `showcase/src/pages/media-parts/Viewer.tsx` (confirmação dentro do painel já aberto, com `Alert` e `action`) | o do `Drawer` do antd | sem mudança, prévia carregando, permitida com consequências, recusada |
| "Usuários" com setor sem gestor | O aviso com o setor e o próximo passo | `showcase/src/pages/Monitoring.tsx:66-105` (aviso no topo da página) | nenhum novo | sem aviso, com um ou mais setores |
| Chat, conversa só para leitura | O aviso acima do campo desligado | sem padrão no showcase; segue o aviso fixo de hoje em `web/src/pages/Chat.tsx` | nenhum novo | conversa normal, só leitura por setor, só leitura por perfil |
| "Equipe" com quem saiu | A pessoa escolhida, como hoje | `showcase/src/pages/Employees.tsx:570-739` (lista com busca), a marca de `web/src/components/Desativada.tsx` | `Reveal` de hoje | os de hoje, mais a `situacao` |
| "Uso" com quem mudou | O total do setor, como hoje | segue `web/src/pages/Uso.tsx:237-298` | nenhum novo | os de hoje, mais a etiqueta "mudou de setor" |
| "Meu perfil" com imagem | O avatar grande, agora com a imagem | `showcase/src/pages/curation-parts/SubmitFlow.tsx` (`Upload` com `customRequest`), `showcase/src/pages/Employees.tsx:204-207` (`Upload` com `beforeUpload`) | nenhum novo | sem imagem, enviando, com imagem, recusada, imagem que não carrega |

Nada do showcase é importado; `showcase/src/data.ts` e `showcase/src/mocks/` não são copiados.

## Out of scope

| Excluded | Why |
| --- | --- |
| A mudança de setor ou de perfil como evento no registro | O registro guarda turnos, o que não virou resposta e a troca de pessoa; criar e desativar pessoa também não entram nele |
| Dois gestores num setor, ou um gestor de dois setores | Há um gestor por setor (PRD, Journey; resposta 19) |
| Reativar uma pessoa desativada | Fora do PRD |
| Recortar, girar ou reduzir a imagem no servidor, e tirar os metadados dela | Pediria uma biblioteca de imagem nova; a imagem é mostrada recortada no círculo pelo navegador |
| SVG, GIF e imagem acima de 1 MB | Resposta 17 |
| O administrador enviar imagem por outra pessoa | Resposta 17 |
| Envio de imagem no produto de exemplo | Resposta 17; o exemplo é só de leitura |
| A recusa da imagem como "anexo recusado" no registro | Resposta 17; "anexo recusado" é do PDF do chat |
| Mover turnos, eventos ou conversas de setor | PRD: ficam onde foram gravados |
| Matriz de permissões, perfil novo | Out do PRD (linha 100): os perfis são três e fixos |
| Reconstruir a imagem do Compose e subir no app de pé | Pede um sim próprio do autor; é quando o banco medido recebe a coluna e o preenchimento da porta 1 |
| Firefox, WebKit e leitor de tela | Não verificados, como nas rodadas anteriores |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| A porta da imagem | Pasta ao lado do banco, PNG, JPEG e WebP, 1 MB, quem tem sessão vê, só a pessoa envia, o administrador remove | Resposta 17 | y |
| Conversas de quem foi gestor | Continuam só dela; a conversa guarda o perfil de quem a criou, preenchido uma vez nas que já existem | Resposta 18 | y |
| Um gestor por setor | Vale ao criar, promover e mover; gestor desativado não conta | Resposta 19 | y |
| Quem saiu, em "Uso" | Nos dois setores, marcada no antigo | Resposta 20 | y |
| Conversa de outro perfil, no mesmo setor | Também fica só para leitura: quem deixa de ser gestor não continua, como colaborador, uma conversa que o gestor novo não lê | Sem isso a resposta 18 abriria um caminho para conversa de colaborador que ninguém lê; o PRD diz que ela "fica com as conversas", e ela as lê | y |
| Conversa de quem hoje é administrador, no preenchimento | Recebe `'colaborador'` | O banco medido não tem conversa de administrador; se houver noutro banco, o padrão é o que mantém a leitura do gestor | y |
| Pessoa desativada | Não muda de setor nem de perfil; nome e cargo sim | A desativação já devolveu o limite; mover quem não entra não muda nada para ninguém | y |
| O bônus do mês na mudança | As linhas do mês são apagadas | "O limite e o bônus dela voltam para a reserva" (PRD); manter a linha faria o bônus voltar sozinho | y |
| As sessões na mudança | Continuam; o perfil e o setor são lidos a cada pedido | É como o `switch` já lê perfil e setor (`switch/store.py:176-192`) | y |
| Metadados da imagem | Ficam no arquivo como vieram; a imagem só é servida a quem tem sessão | Tirar metadados pede biblioteca nova; a tela diz para não enviar foto com dado que a pessoa não quer mostrar | y |
| Estouro de tamanho | 413 para tamanho e 422 para tipo | São recusas diferentes para quem envia | y |
| Revisão | Uma, por subagente novo do Opus 5.5, ao fim da S5 | AD-004 | y |

**Open questions:** none - all resolved or logged above.

## Testes

Os que existem e mudam, cada um com o critério que o faz mudar. Nenhum muda para a suíte passar: muda porque a regra do PRD mudou em 10/12/2026 (AD-062).

| Teste | Afirma hoje | Passa a afirmar | Critério |
| --- | --- | --- | --- |
| `tests/test_equipe.py:153` `test_a_conversation_recorded_in_another_sector_appears_for_nobody` | A conversa da Ana gravada no Jurídico não aparece para Helena nem para Igor | Aparece para Igor, o gestor do setor em que foi gravada, e não para Helena | 16 |
| `tests/test_equipe.py:211` `test_vazio_ignores_a_conversation_recorded_in_another_sector` | O vazio ignora a conversa gravada noutro setor | Para o gestor do setor gravado, a equipe deixa de estar vazia | 16, 17 |
| `tests/test_equipe.py:318` `test_a_conversation_recorded_in_another_sector_is_refused_to_both_managers` | Os dois gestores recebem 403 | Igor lê; Helena recebe 403 com "entrada recusada" | 16 |
| `tests/test_equipe.py:136` `test_only_collaborators_conversations_with_a_turn_recorded_in_the_sector_appear` | Só conversas de quem é colaborador do setor | Só conversas nascidas no setor, escritas por quem era colaborador | 16 |
| `tests/test_pessoas.py:307` `test_gestor_criado_recebe_o_setor_em_inicio` | Cria um segundo gestor no RH | Cria o gestor num setor sem gestor ativo, e um teste novo afirma a recusa | 26 |
| `tests/test_usage.py`, o teste de que os turnos por pessoa somam o total do setor | A soma com as pessoas de hoje | A mesma soma com uma pessoa que mudou de setor no mês | 5 |
| Os testes que fixam as chaves de uma conversa em `GET /api/conversas` e de uma pessoa em `GET /api/equipe` e `GET /api/uso` | As chaves de hoje | Com `somente_leitura`, `aviso`, `situacao` e `mudou_de_setor` | 17, 18, 5 |

Não mudam: os outros testes de `tests/test_equipe.py` (quem não é gestor, o próprio gestor, as rotas do chat recusando o gestor em `:380`, os desativados), os de limite e de bônus, os da desativação, os do registro e os das três rotas.

Novos, no `pytest`: a mudança de setor com limite, bônus e reserva, e a volta no mesmo mês (1, 2); o consumo que acompanha a pessoa (3); o registro e o custo do setor antigo intactos (4); "Uso" e "Indicadores" com quem mudou (5, 6); a prévia sem gravar (9, 31); o preenchimento de `author_role` sobre um banco antigo, duas subidas (15); os quatro exemplos da leitura (16); a conversa só para leitura e a volta (18); o gestor único, inclusive os dois pedidos ao mesmo tempo (26); o último administrador (28); perfil e setor juntos, tudo ou nada (29); a imagem por tipo e por tamanho, com bytes feitos no teste (36, 37); o nome do arquivo (38); a sessão do atalho recusada (39); a remoção e a rota que serve (40, 41). O front não tem executor de teste: os critérios de tela se provam no browser.

## Prazo e corte

- Ordem de construção: S1, S2, S3, S4, S5. Pela fila de corte, o envio de imagem (S4) é o primeiro a sair, e a troca de perfil e de setor com a regra das conversas (S1 a S3) é o segundo. S1 e S2 saem juntas ou ficam juntas: mudar de setor sem a regra das conversas deixaria as conversas antigas sem leitor.
- Esta rodada começa depois do passe de correção da R3b. Ela depende da R3a: a rota de edição, o painel "Editar pessoa", "Meu perfil" e o `avatar`.
- Cada fatia fecha com `python -m pytest`, `npm run typecheck` e `npm run build` em `web/` passando, o commit e o push no `main` (AD-040). Fatia com tela é usada no browser antes de fechar, sobre uma cópia temporária do banco.
- O `data/switch.db` não é aberto para escrita pelo build. A coluna e o preenchimento da porta 1 só chegam ao banco medido quando a imagem do Compose for reconstruída, com o sim do autor; antes e depois, o tamanho e o SHA-256 são anotados, e a cópia `switch-preparado-2026-12-09.db` continua intacta.
- As frases de tela e os documentos da S5 passam pela `humanizer` antes do commit, sem mudar número, critério ou decisão.

Risco dito ao autor: é a rodada que mais mexe em regra. Ela troca a regra da leitura das conversas, que está de pé e conferida desde 09/12, e sete testes existentes mudam de afirmação. No banco medido ela faz a única escrita em linha antiga das três rodadas (o perfil de quem criou cada conversa). Se a tag vier antes de ela fechar inteira, sai pela fila, e o produto fica como a R3b deixar.

## Differences from the source

None - nenhuma captura veio com o pedido. O plano segue o PRD de 10/12/2026.

## Sources

- `.specs/features/versao-banca-r3c/request.md` e `.specs/features/versao-banca-r3/request.md` - o pedido
- `.specs/features/perfil-completo/request.md` - a origem dos itens de pessoa
- `.prd/chat-corporativo-com-switch.md`, com as emendas de 10/12/2026 - o que o produto é
- `.specs/features/versao-banca-r3/plan.md` - as respostas do autor e as portas da R3a (a rota de edição, o avatar, a origem da sessão)
- `showcase/` - non-binding - user: "parecido com oq temos no showcase" - o padrão da edição em painel e do envio de arquivo

Componentes e props, conferidos em 10/12/2026 nos tipos instalados de `web/node_modules/antd/es` (antd 6.7.0):

| Componente e prop | Onde foi confirmado |
| --- | --- |
| `Upload`: `accept`, `beforeUpload`, `customRequest`, `maxCount`, `showUploadList`, `disabled`, `onChange` | `upload/interface.d.ts:100,102,103,104,117,119,130` |
| `Avatar`: `src`, `size`, `alt` | `avatar/Avatar.d.ts:6,9,20` |
| `Select`: `options`, `value`, `onChange`, `disabled` | `@rc-component/select/lib/Select.d.ts:108,121,124`; `select/index.d.ts:64`; já em uso em `web/src/pages/Pessoas.tsx:335-340` |
| `Alert`: `title`, `type`, `showIcon`, `description`, `action` | `alert/Alert.d.ts:31,48,54,65,80` |
| `Popconfirm`: `title`, `description`, `onConfirm`, `okText`, `cancelText` | `popconfirm/index.d.ts:18,19,21,23,25`; já em uso em `web/src/pages/Pessoas.tsx:158-170` |
| `Drawer`: `open`, `onClose`, `title`, `size`, `destroyOnHidden` | `drawer/Drawer.d.ts:17,19,26`; `drawer/DrawerPanel.d.ts:46,61` |
| `Form.Item`: `name`, `label` | `@rc-component/form/lib/Field.d.ts:48`; `form/FormItemLabel.d.ts:12` |
| `Button`: `icon`, `disabled`, `loading` | `button/Button.d.ts:24,30,31` |
| `Tag`: `color`, `variant`, `icon` | `tag/index.d.ts:29,30,36` |
| `Skeleton`: `active`, `paragraph` | `skeleton/Skeleton.d.ts:33,41` |
| `Result`: `status`, `title`, `subTitle`, `extra` | `result/index.d.ts:38,39,40,41` |
| Ícones `UploadOutlined`, `DeleteOutlined`, `CameraOutlined`, `TeamOutlined`, `LockOutlined`, `SwapOutlined` | os `.d.ts` existem em `web/node_modules/@ant-design/icons/lib/icons/` |

`motion` 13.4.4: só o `Reveal` já em uso. Nenhum gráfico e nenhuma dependência nova nesta rodada: o envio é o corpo bruto do pedido, como o do anexo, e a conferência do tipo é pelos primeiros bytes.
