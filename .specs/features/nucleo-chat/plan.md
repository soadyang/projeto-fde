# Núcleo do chat

**Approved**: 2026-12-03 - user: "eu concordo com os 8 recomendações que voce deu.. [...] de resto eu aprovo como conversado." A aprovação não cobre o valor em dinheiro no chat, que segue como pergunta aberta e trava só esse item da S3.
**Settled mid-build:** none
**Build:** S1 (critérios 1 a 23) no commit "S1 do núcleo". Decisões que outlivem a fatia: AD-031, AD-032, AD-033. Limites conhecidos da S1: (1) critério 20, os três blocos de "Uso" leem a mesma `GET /api/uso`; um erro de desenho fica só no bloco que quebrou, mas uma falha de rede mostra o erro nos três, com a casca de pé; (2) critério 22, a imagem do `switch` foi construída e usada (raiz, entrar, `/uso` e `/registros` com e sem sessão), mas o `docker compose up` inteiro não rodou nesta máquina, porque as portas 8000, 4000 e 11434 estão com outro Compose do autor; (3) critério 23, colaborador em 1440 px não foi aberto; os outros pares perfil x tamanho x modo foram.
S2 (critérios 24 a 47) no commit "S2 do núcleo". Decisão que outlive a fatia: AD-034. Limites conhecidos da S2: (1) critério 47, o chat foi usado no browser (1440 px claro e escuro, 390 px escuro com o painel de conversas) com o `switch` real na porta 8010 e um gateway falso que demora 1,5 s, porque o Compose desta pasta não sobe aqui (portas 8000, 4000 e 11434 com outro Compose do autor, e sem `.env`); nenhuma pergunta passou por modelo de verdade; (2) 390 px no claro não foi aberto; (3) o anexo trocado ou tirado antes de enviar fica em `attachments` até o próximo anexo da mesma conversa, que apaga o anterior; não há rota para apagá-lo; (4) uma conversa cuja primeira pergunta falhou ou foi bloqueada fica na lista como "Nova conversa".
S3 (critérios 48 a 63) no commit "S3 do núcleo". Decisão que outlive a fatia: AD-035. As frases de `switch/limits.py` passaram de "página de uso" para "página de limites", como manda a assumption, e `tests/test_limits.py` mudou junto. Limites conhecidos da S3: (1) critério 63, as telas foram usadas no browser com o `switch` real na porta 8011 e um gateway falso que demora 1,5 s e devolve 300 + 200 tokens, porque o Compose desta pasta não sobe aqui (portas 8000, 4000 e 11434 com outro Compose do autor, e sem `.env`); as "perguntas de verdade" que levaram a Ana a 80% e a 100% passaram pelo `decide` e pelo bloqueio reais, mas nenhuma pelo modelo de verdade, e os tokens são os do gateway falso; (2) usados: administrador em 1440 px claro (definir teto) e 390 px claro (teto abaixo do distribuído); gestora em 1440 px claro (distribuir, estourar a soma), 390 px escuro (apagar um limite) e 1440 px escuro; Ana no chat em 1440 px claro (40%, 80%, 120%, bloqueio, rota simples aos 100%), 1440 px escuro, 390 px claro e escuro; a colaboradora em `#/limites` vê o 403; "Uso" da Ana conferido contra a barra (2.000 tokens, US$ 0,015975, 1.500 na rota forte). Não abertos: administrador em 1440 px escuro e 390 px escuro; (3) critério 54, com o setor sem teto o colaborador sem limite recebe "Seu gestor ainda não definiu o seu limite." e não a frase do teto, porque `forte_block` olha o limite do colaborador primeiro e um limite não existe sem teto; a regra do limite não se reabre, então ficou assim e o teste afirma a frase do teto para o gestor; (4) o bônus do mês não aparece em "Limites" (Out of scope): "Teto" mostra o teto base, e "Reserva" e "Distribuído" já contam o bônus do mês, como `GET /api/uso` os devolve.
S4 (critérios 64 a 76) no commit "S4 do núcleo". Decisão que outlive a fatia: AD-036. `evals/casos.jsonl` foi escrito com a rota esperada copiada da tabela do pacote documental antes de rodar; rodado por `decide`, 18 de 22 batem e os quatro que não batem são E11, E16, E21 e E22, os marcados `falha_conhecida`; os oito casos de número caem todos na rota de número. Os textos dos casos com anexo ou mais de um turno foram escritos a partir do resumo da tabela, com o CPF e o CNPJ fictícios dela. Nenhum gráfico entrou: os cartões usam `Progress`, e `@ant-design/charts` não foi instalado. Limites conhecidos da S4: (1) critério 76, o painel foi usado no browser com o `switch` real na porta 8012 e um gateway falso que demora 1 s e devolve 300 + 200 tokens, porque o Compose desta pasta não sobe aqui (portas 8000, 4000 e 11434 com outro Compose do autor, e sem `.env`); as perguntas do registro passaram pelo `decide`, pelo limite e pela gravação reais, mas nenhuma pelo modelo de verdade, e os custos são os dos tokens do gateway falso. O MCP `playwright` estava preso a um perfil de Chrome em uso por outro processo, que não foi tocado; o browser foi dirigido por um script com o `playwright-core` 1.61.1 do cache do npm e o Chromium 1228 instalado; (2) usados: administrador em 1440 px claro e escuro e em 390 px claro e escuro; a Helena perguntou no chat e o cartão passou de "5 de 7, meta não atingida" a "6 de 7, meta atingida"; antes e depois, o custo de cada uma das sete pessoas e a contagem das que têm turno bateram com "Uso" no mesmo mês; o carregando (chamada atrasada), o erro (500 simulado) com "Tentar de novo", o tooltip de E11, a gestora e a colaboradora em `#/indicadores` (403 e menu sem o item) e um `switch` na porta 8013 sem a medição e sem os evals, em que os cartões mostram "Ainda não medido."; (3) o rótulo do número da proteção passou a "0 de 3 respondidos fora" depois da rodada no browser, para não quebrar em duas linhas; a mudança é só do texto e não foi reaberta no browser; (4) sem o arquivo da medição, os cartões de custo do conjunto, custo por turno e custo por pessoa ficam também sem baseline e sem meta, porque os três vêm do arquivo; (5) o cartão da proteção conta o registro inteiro e os outros, o mês corrente, como a assumption confirmada pede.
Compose e modelos de verdade (critérios 22, 47, 63 e 76), em 04/12/2026, numa sessão com o modelo padrão, sem mudança de código. Rodado: `docker compose up -d --build` com o `.env` do autor subiu `ollama`, `ollama-pull`, `litellm` e `switch` sem mudar arquivo versionado (LiteLLM 200 em `/health/liveliness`; `switch` servindo `web/dist` na raiz e 401 sem sessão; Ollama na RTX 4050, 25 de 29 camadas na GPU). O `qwen2.5:7b` foi copiado do volume do Compose antigo do autor, sem download. A porta 8000 estava livre na hora; quem a ocupava antes era esse Compose antigo, parado por um reinício do Docker. Os `password_hash` das oito pessoas foram apagados antes da subida, e o `switch` gravou os da `SWITCH_DEMO_PASSWORD` nova. Usado pela tela de entrada, com um script `playwright-core` 1.66 e o Chromium 1228, fora do git, que lê a senha do `.env` sem imprimi-la; a Carla Nunes perguntou, só com dado sintético. Critério 47: uma pergunta de cada rota, o PDF de texto (foi à rota forte, porque turno com anexo nunca é simples, `switch/router.py:70`), um arquivo recusado com a frase da AD-001, conversa nova e a volta à primeira, em 1440 px claro e 390 px escuro. Critério 63: o administrador mudou o teto do Jurídico de 10000 para 12000; o gestor estourou a soma (422 "A soma dos limites ficaria em 13000 e o teto do setor é 12000.") e distribuiu (Carla 5000, depois 1500); a 83% o chat mostrou o aviso de 80%; a terceira pergunta forte levou a 155%, e a seguinte voltou 429 em 269 ms, sem chamar o Gemini, com a frase de 100% e a pergunta de volta no campo; com o bloqueio a rota simples respondeu (AD-014). Critério 76: em 1440 px claro e 390 px escuro, o custo das sete pessoas e as pessoas ativas (3 de 7) de "Indicadores" iguais aos de "Uso"; "Uso", "Registros", "Limites" e a barra do chat batem entre si para a Carla, o gestor e o administrador (Carla 3.157 tokens, US$ 0,041804, 7 turnos, 2.330 na rota forte; empresa US$ 0,078436; 20 eventos no mês). Critério 22: `/uso` e `/registros` da V1 respondem 200 com sessão e 401 sem. Tempo de cada rota (a linha `rota` chegou sempre entre 98 e 212 ms; abaixo, a resposta completa): número 140,7 s com o modelo frio e 3,1 s quente; simples 1,3 s e 1,2 s; forte 15,0 s (980 tokens), 4,2 s (PDF, 268 tokens) e 19,4 s (1.082 tokens). Cinco perguntas pagas, US$ 0,041804 no total. Falhou por código, sem critério que o peça e sem correção nesta sessão: os dois provedores respondem em Markdown, e `web/src/components/Turno.tsx:89` escreve a resposta como texto (`pre-wrap`), com `**` e `-` à vista. Por configuração: a primeira pergunta de número depois de o Ollama carregar o modelo levou 140,7 s, e o Ollama descarrega o modelo depois de 5 min parado (`OLLAMA_KEEP_ALIVE` padrão), então a banca pode pegar o modelo frio. Só lido: `docker-compose.yml`, `Dockerfile`, `.env.example`, `litellm/config.yaml`, `switch/router.py`. Sem verificar: chat e "Limites" em 1440 px escuro e 390 px claro, Firefox e WebKit, leitor de tela. O banco da demo mudou: senhas novas, teto do Jurídico 12000, limite da Carla 1500, quatro anexos recusados das tentativas do script e os eventos desta sessão; a cópia de antes ficou fora do repositório.
**Mudança depois da aprovação:** em 03/12/2026 ele pediu a barra de uso no chat, os tokens de entrada e de saída e o custo em dólar e em real para colaborador e gestor (AD-030, PRD alterado no mesmo dia). Entraram os critérios 17, 35 e 49 e mudaram o 16, o 28 e o 48. Aprovada em 2026-12-03 - user: "aprovo, pode commitar e fazer o push".
**Review:** sent at be1ee2f - veredito: precisa de um passe de correção pequeno. Achados: (1) média, o turno aparece na conversa errada quando a pessoa troca de conversa durante o envio (critérios 27 e 28); (2) baixa, critério 54 escrito mais forte que o PRD e que `forte_block` (decisão do autor); (3) baixa, "Nova conversa" vazia fica na lista quando a primeira pergunta é bloqueada ou recusada; (4) baixa, a frase do 422 em "Limites" fica à vista depois de outra gravação; (5) e (6) informação: Compose e modelo de verdade não rodaram, e sobras da V1 fora do critério. Detalhe em `review.md`.
**Fix pass:** done - (1) o turno não muda mais de conversa: enquanto um turno ou um anexo espera, "Nova conversa" (no painel e no cabeçalho em 390 px) e os itens da lista ficam desabilitados (`web/src/pages/Chat.tsx`); reproduzido antes num script de browser (o turno caía na outra conversa) e passando depois; o front não tem runner de teste, então a prova é o script, fora do git; (2) critério 54 reescrito com o autor: sem teto, o gestor recebe a frase do teto e o colaborador a do limite ("Critério vira o gestor"); novo teste `test_sector_without_cap_tells_the_colaborador_about_their_own_limit`; a regra do limite não mudou; (3) com o autor ("Lista esconde conversa sem turno"), `GET /api/conversas` só lista conversa com turno (`Store.conversations`), e o front não põe mais "Nova conversa" na lista antes do primeiro turno (AD-037); `test_conversation_without_a_turn_stays_out_of_the_list` falhou antes e passa; o teste da ordem da lista mudou junto com essa afirmação; (4) em "Limites", uma gravação boa tira a frase de recusa que ficou noutra linha (`web/src/pages/Limites.tsx`); (5) a linha de Surface de `GET /api/uso` e `GET /api/registros` (S1) ganhou os códigos de status e o `validate_plan.py` passa. Ficaram como estavam os achados 5 e 6 (motivo no `review.md`). Verificado: `python -m pytest` com 194 passando, `npm run build` em `web/` passando, e Chat e Limites usados no browser em 1440 e 390 px, claro e escuro, com o `switch` real na porta 8021, uma cópia descartável do banco e um gateway falso na 4021 (1 s, 300 + 200 tokens). Nada deste passe passou por modelo de verdade nem pelo Compose; o MCP `playwright` não foi usado, o browser foi o Chromium 1228 dirigido pelo `playwright-core` do cache do npm.

## Problem

O `switch` decide a rota, aplica o limite e grava o registro, e a suíte prova isso (95 testes passam em 03/12/2026). Mas ninguém consegue usar: o chat que existia era de um produto de terceiros que saiu do projeto (AD-026), e a pasta do front não existe. O que sobrou identifica a pessoa por um cabeçalho ou por um e-mail na query, sem senha (`switch/api.py:327-350`, `switch/session.py:25-35`). O banco não tem conversa: são cinco tabelas, nenhuma guarda pergunta ou resposta (`switch/store.py:533-578`). A rota só aparece no rodapé, junto com a resposta (`switch/api.py:305`, `450-460`). Não existe painel de indicadores nem a pasta `evals/`.

Quem paga é o autor na banca de 15/12/2026. O PRD diz, em Going wrong: "08/12/2026 chega e o chat novo ainda não responde nas três rotas". Nesse caso a fila inteira sai de uma vez.

Quando isto estiver pronto, uma pessoa do elenco entra com e-mail e senha, abre o próprio chat, vê a rota e o motivo antes de a resposta chegar, vê o total dela contra o limite, e é avisada aos 80% e parada aos 100% na rota forte. O gestor distribui o limite e o administrador define o teto. Cada perfil vê o uso no seu alcance. O administrador abre o painel com os cinco indicadores, cada um com baseline, meta e valor medido.

## Levantamento

Como foi conferido. **Rodado** em 03/12/2026: `python -m pytest` (95 passam, 2 avisos de depreciação); `switch.router.decide` sobre os 22 casos E01 a E22 do pacote documental; uma consulta de contagem em `data/switch.db`, só leitura; a leitura dos totais de `medicoes/20261130T081633329158.json`. **Lido**, linha a linha: `switch/api.py`, `store.py`, `router.py`, `limits.py`, `usage.py`, `auth.py`, `session.py`, `gateway.py`, `pricing.py`, `breakeven.py`, `medicao.py`, `pdf.py`, `docker-compose.yml`, `Dockerfile`, `litellm/config.yaml`. **Não lido**: o corpo de cada teste e o `switch/page.py` além dos títulos. A ligação entre um estado e o teste que o cobre não foi conferida teste a teste.

Toda tela falta: a pasta do front não existe. A coluna "Tela" diz só o que a tela precisa mostrar.

| Estado da jornada (PRD) | O que o switch entrega hoje | Falta na API | Falta no banco | Tela |
| --- | --- | --- | --- | --- |
| Alguém abre o produto e entra com e-mail e senha | Nada. A pessoa vem do cabeçalho `X-OpenWebUI-User-Email` no chat (`api.py:327-332`) e de cookie do Open WebUI, cabeçalho `x-user-email` ou `user_email` nas outras rotas (`session.py:25-35`, `api.py:340-350`) | entrar, sair, sessão | senha em `users` (`store.py:540-547` não tem), tabela de sessão | entrada |
| E-mail ou senha errados | Nada | recusa 401 com a frase do PRD | o mesmo | a recusa na entrada |
| Na demonstração, quem está dentro troca de pessoa | Nada. O elenco de oito está em `store.py:23-32` | lista do elenco, troca | o mesmo | lista com perfil e setor |
| Pessoa entra e cai na tela do perfil | Nada | sessão devolve o perfil | nada | menu por perfil |
| Colaborador ou gestor abre o próprio chat, com as suas conversas | Nada. O histórico vinha inteiro do cliente a cada pedido (`api.py:106-110`) | listar, criar e abrir conversa | conversa e turno com texto | lista, conversa, campo |
| Primeira vez, sem conversas; conversa nova; volta a uma antiga | Nada | o mesmo | o mesmo | vazio, conversa vazia, turnos antigos |
| Administrador tenta perguntar | `allowed` nega o administrador (`auth.py:1-4`) e o chat grava `access_denied` e responde 403 (`api.py:98-104`) | a mesma recusa nas rotas de conversa | nada | menu sem chat |
| Pessoa tenta abrir o que não é dela | Uso e registro já saem cortados pelo perfil (`usage.py:336-348`). O 403 de limite de outro setor não grava evento (`api.py:196-197`) | recusa e `access_denied` na conversa alheia | nada | a recusa |
| Pessoa envia uma pergunta e vê a rota antes da resposta | `decide` é função pura (`router.py:35-41`). A rota sai junto com a resposta, mesmo com `stream` (um pedaço só, `api.py:483-498`) | resposta em duas partes: rota, depois resposta | nada | etiqueta de rota enquanto espera |
| CPF ou CNPJ formatado na mensagem, no anexo ou em turno anterior: rota de número | Regra pronta (`router.py:4-5`, `44-58`), modelo local. Não gasta: o gasto soma só a rota forte (`store.py:379-386`) | o histórico tem de vir do banco, não do cliente | turnos da conversa | rota, motivo, tokens no turno |
| Pedido curto e direto: rota simples | Pronta (`router.py:70-76`), `cheap-gemini`, sem bloqueio (`api.py:123`) | nada além do envio novo | nada | o mesmo |
| Qualquer outra: rota forte, gasta o limite | Pronta (`router.py:41`), `strong-gemini` | o mesmo | nada | o total sobe |
| CPF ou CNPJ sem pontuação | Não casa com a regra (`router.py:4-5`) | nada | nada | rota simples ou forte |
| Pessoa anexa um PDF de texto | Extração pronta (`pdf.py:12-24`). O texto fica num cache em memória por e-mail e é achado dentro da mensagem (`api.py:43-61`, `111-112`, `144-160`), como o Open WebUI mandava. Anexo nunca é rota simples (`router.py:71-72`) | anexo ligado à conversa | texto e nome do anexo no turno | nome do arquivo |
| Arquivo que não é PDF de texto | Recusa 422 com a frase e evento `attachment_rejected` (`api.py:151-157`, `pdf.py:5`) | a mesma recusa na rota nova | nada | a frase |
| 80% do limite | Aviso pronto (`limits.py:9`, `114-123`), colado como texto no rodapé (`api.py:301-305`) | aviso como campo | nada | aviso no chat |
| 100% do limite | Bloqueio antes do modelo, 429, evento `blocked_by_limit`, nada no histórico (`limits.py:100-111`, `api.py:123-134`) | o mesmo na rota nova | nada | a mensagem |
| Colaborador sem limite; setor sem teto | Prontos (`limits.py:101-106`, `usage.py:192`) | o mesmo | nada | as duas frases |
| Gestor distribui o limite | Pronto: `PUT /api/pessoas/{email}/limite` (`api.py:186-203`), `set_limit` (`store.py:209-259`), soma contra o teto (`limits.py:64-87`), resumo teto, distribuído e reserva (`store.py:516-530`) | só a identidade por sessão | nada | teto, distribuído, reserva |
| Administrador define o teto e não baixa abaixo do distribuído | Pronto: `PUT /api/setores/{slug}/teto` (`api.py:171-184`), `set_cap` (`store.py:187-207`), `assert_cap_fits` (`limits.py:54-61`) | só a identidade por sessão | nada | teto por setor |
| Virada do mês | Cada evento leva o `month_key` (`store.py:160-173`) e a conta lê o mês (`store.py:348-392`) | nada | nada | consumo em zero |
| Colaborador olha o próprio uso, sem dinheiro | Pronto (`usage.py:361-406`) | só a identidade | nada | tokens, limite, turnos por rota |
| Gestor abre o uso do setor; administrador, o da empresa | Pronto (`usage.py:130-263`, `336-358`) | só a identidade | nada | por pessoa, por setor, por modelo |
| Setor sem uso; custo da máquina não informado | Prontos (`usage.py:22-23`, `193`, `242-245`) | nada | nada | "nenhum uso neste mês", "custo da máquina não incluído" |
| Um turno é registrado, sem texto | Pronto (`store.py:146-185`, `548-562`, `api.py:290-300`) | nada | o texto fica fora de `usage_events` | motivo e tokens no turno |
| Administrador abre o painel de indicadores | Nada de API. Os dados existem: custo por pessoa (`usage.py:155-178`), as duas passagens (`medicoes/20261130T081633329158.json`), `decide` | indicadores | nada; falta o arquivo `evals/casos.jsonl` | cinco cartões e a proteção |
| Indicador sem valor medido | Nada | "Ainda não medido." | nada | a frase |
| As duas passagens, o ponto de empate, o julgamento | Medidos e versionados (`medicao.py:100-159`, `breakeven.py:12-50`, `medicoes/`). Não mudam | nada | nada | só os números do painel |

Três achados que mudam o plano:

- **Evals.** Rodados contra o roteador, 18 dos 22 casos caem na rota esperada (81,8%, abaixo da meta de 90%). E11 espera simples e dá forte: "relatório" é palavra-chave (`router.py:12`). E16, E21 e E22 esperam forte e dão simples: têm menos de 200 caracteres e nenhuma palavra-chave (`router.py:22`, `70-76`). Os oito casos de número, E01 a E08, caem todos na rota de número. Os textos dos casos com anexo ou mais de um turno foram montados por mim a partir do resumo da tabela; o arquivo definitivo nasce na S4.
- **Atalho `### Task:`.** Uma mensagem que começa com esse prefixo vai ao modelo local sem `decide` e sem registro (`api.py:116-120`).
- **Uso de dezembro.** No banco local, dezembro tem 5 turnos, todos na rota forte, 1 bloqueio e 2 entradas recusadas. Fica para a preparação da demo (AD-029), fora deste plano.

## Shape

Reaproveita `decide`, `forte_block`, `usage_counter`, `Store.account`, `Store.add_event`, `report` e `extract_text` como estão; o chat novo é outra porta para as mesmas funções. As regras que mudam resultado (rota, limite, quem pode ver, contagem dos indicadores) rodam no pacote `switch`, que o `python -m pytest` alcança; o front só mostra o que a API devolve.

Caminho de uma pergunta:

1. `web/` (door 5) manda `POST /api/conversas/{id}/turnos` com a mensagem, o `anexo_id` se houver, e o cookie da sessão -> `switch.api` (exists)
2. `switch.api` (exists) acha a pessoa pela sessão em `Store` (exists), tabela `sessions` (door 2); confere que a conversa é dela, senão grava `access_denied` e responde 403
3. `Store` (exists) devolve os turnos anteriores daquela conversa (door 1); `switch.router.decide` (exists) recebe a mensagem, o texto do anexo e esse histórico e devolve a rota
4. na rota forte, `Store.account` e `switch.limits.forte_block` (exists) decidem o bloqueio: 429 e evento `blocked_by_limit`, sem turno
5. `switch.api` (exists) escreve a primeira linha da resposta, com rota, motivo e modelo (door 7), antes de chamar o modelo
6. `switch.gateway.LiteLLMGateway.complete` (exists) responde
7. `Store` grava o evento `turn` em `usage_events` (exists), sem texto, e o turno com o texto na tabela nova (door 1), os dois ou nenhum; `switch.limits.usage_counter` (exists) dá o total contra o limite
8. `switch.api` (exists) escreve a segunda linha: resposta, tokens e a conta
9. out: `web/` mostra o turno; `GET /api/uso` (exists) e `switch.indicators` (new) leem os mesmos eventos no pedido seguinte

```mermaid
sequenceDiagram
    participant W as web/ (door 5)
    participant A as switch.api
    participant S as Store
    participant R as switch.router.decide
    participant L as switch.limits.forte_block
    participant U as switch.limits.usage_counter
    participant G as switch.gateway.LiteLLMGateway.complete
    W->>A: 1. POST turnos (mensagem, anexo_id, cookie)
    A->>S: 2. sessão e dono da conversa
    S-->>A: 3. turnos anteriores
    A->>R: 3. mensagem, anexo, histórico
    R-->>A: rota, motivo, modelo
    A->>L: 4. bloqueio na rota forte
    A-->>W: 5. linha 1: rota e motivo
    A->>G: 6. pergunta
    G-->>A: resposta e tokens
    A->>S: 7. evento sem texto + turno com texto
    A->>U: 7. total contra o limite
    A-->>W: 8. linha 2: resposta, tokens, conta
    W->>A: 9. GET /api/uso, GET /api/indicadores
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | "Quem pergunta" era o e-mail que o cliente mandava; passa a ser a pessoa da sessão. Quem se apoia nisso hoje: `_user` e `_identity` em `switch/api.py:327-350` e `resolve` em `switch/session.py:25-35` |
| domain | "Conversa anterior" era a lista de mensagens que o cliente mandava; passa a ser os turnos gravados da conversa em que a pessoa está. Quem se apoia: `split_messages` (`api.py:420-429`) e o terceiro argumento de `decide` |
| stored data | Nada a migrar. `users` ganha uma coluna nula de senha; entram quatro tabelas vazias. `usage_events` não muda e os eventos antigos ficam sem conversa |
| readers | `GET /api/uso` e `GET /api/registros` passam a devolver ao colaborador o custo dos próprios turnos; hoje `switch/usage.py:322-326` e `384-386` tiram esse campo. Os testes que afirmam "colaborador sem dinheiro" mudam com a afirmação (AD-030) |
| readers | `GET /api/uso`, `GET /api/registros`, `PUT` de teto e de limite e os dois `POST` de bônus passam a pedir sessão. As páginas da V1 em `/uso` e `/registros` (`switch/page.py`) continuam de pé e passam a abrir só com sessão |
| tests | `tests/test_session.py` (6), `tests/test_menu.py` (3) e `tests/test_cors.py` (1) provam o cookie do Open WebUI, o e-mail na query e o CORS para a origem dele. Essas afirmações deixam de valer e os testes são reescritos com elas. Os outros arquivos que mandam `user_email` (`test_usage`, `test_limits`, `test_bonus`, `test_estimate`, `test_registros`) trocam só o modo de dizer quem pergunta; o que cada um afirma fica igual |
| removed | O ramo `### Task:` (`api.py:116-120`). `CORSMiddleware` com `OPENWEBUI_PUBLIC_URL` e a consulta a `OPENWEBUI_BASE_URL` (`session.py`), sem uso depois da sessão própria |

```mermaid
erDiagram
    users ||--o{ sessions : "abre"
    users ||--o{ conversations : "tem"
    conversations ||--o{ turns : "guarda"
    conversations ||--o{ attachments : "recebe"
    turns ||--|| usage_events : "aponta para"
    users ||--o{ usage_events : "gera"
    sectors ||--o{ users : "reúne"
```

New: `sessions`, `conversations`, `turns`, `attachments`; a coluna `users.password_hash`; a relação de `turns` com `usage_events`. One-way constraints: `sessions.token_hash` único (door 2); `turns.usage_event_id` único e não nulo (door 1); `usage_events` continua sem texto (door 1).

```mermaid
stateDiagram-v2
    [*] --> Enviando : pessoa envia
    Enviando --> RotaAVista : linha 1 chega
    Enviando --> Bloqueado : 429 por limite
    Enviando --> Recusado : 403 ou 422
    RotaAVista --> Respondido : linha 2 com a resposta
    RotaAVista --> Falhou : linha 2 com erro do modelo
    Falhou --> Enviando : tentar de novo
    Bloqueado --> [*]
    Recusado --> [*]
    Respondido --> [*]
```

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `POST /api/entrar` | `email`, `senha` | `pessoa` (email, nome, perfil, setor), `demo`; cookie `switch_sessao` | `200`, `401` | anyone |
| `POST /api/sair` | cookie | nada; apaga a sessão e o cookie | `204` | anyone |
| `GET /api/sessao` | cookie | `pessoa`, `demo`, `frase_seguranca` | `200`, `401` | quem tem sessão; os outros, 401 |
| `GET /api/elenco` | cookie | lista de email, nome, perfil, setor | `200`, `401`, `404` com a demo desligada | quem tem sessão, com a demo ligada |
| `POST /api/trocar` | `email` | o mesmo de `entrar` | `200`, `401`, `404` com a demo desligada ou pessoa inexistente | quem tem sessão, com a demo ligada |
| `GET /api/conversas` | cookie | conversas da pessoa: id, título, última atividade | `200`, `401`, `403` | colaborador e gestor; administrador, 403 |
| `POST /api/conversas` | cookie | `id` | `201`, `401`, `403` | colaborador e gestor; administrador, 403 |
| `GET /api/conversas/{id}` | cookie | título e turnos: pergunta, nome do anexo, resposta, rota, motivo, modelo, tokens | `200`, `401`, `403`, `404` | só quem criou; outra pessoa, 403 |
| `PUT /api/conversas/{id}/anexo` | bytes do arquivo, `Content-Type`, `X-Filename` | `anexo_id`, `nome` | `200`, `401`, `403`, `404`, `422` | só quem criou; outra pessoa, 403 |
| `POST /api/conversas/{id}/turnos` | `mensagem`, `anexo_id` opcional | `application/x-ndjson`: linha `rota`, depois linha `resposta` ou `erro` | `200`, `401`, `403`, `404`, `422`, `429` | só quem criou; outra pessoa, 403 |
| `GET /api/conta` | cookie | limite, gasto na rota forte, percentual, estado, aviso, mensagem; total do mês em tokens de entrada, de saída e custo | `200`, `401`, `403` | colaborador e gestor; administrador, 403 |
| `GET /api/indicadores` | cookie, `month` opcional | os cinco indicadores e a proteção | `200`, `401`, `403`, `422` | administrador; os outros, 403 |
| `GET /api/uso`, `GET /api/registros`, `PUT /api/setores/{slug}/teto`, `PUT /api/pessoas/{email}/limite`, `POST /api/pessoas/{email}/bonus`, `POST /api/setores/{slug}/bonus` | deixam de aceitar `user_email` e `X-User-Email`; pedem o cookie | sem mudança | os de hoje, mais `401` sem sessão | os de hoje |
| `GET /api/uso`, `GET /api/registros` (S1) | cookie | mais `cotacao` e, com ela, `X_brl` e `X_brl_label` ao lado de cada `X_usd` (AD-033); o colaborador recebe `cost_usd`, `cost_label` em `person` e nos eventos dele | `200`, `401`, `422` com mês ou filtro inválido | colaborador, gestor e administrador, cada um no próprio escopo |
| `GET /` e arquivos do front (S1) | nada | `web/dist`; `index.html` com `Cache-Control: no-cache` (AD-032) | `200`, `404` sem build | anyone |

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Conversa e turno no banco | `conversations(id INTEGER PRIMARY KEY, user_id NOT NULL REFERENCES users(id), sector_id REFERENCES sectors(id), title TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL)`; `turns(id INTEGER PRIMARY KEY, conversation_id NOT NULL REFERENCES conversations(id), created_at TEXT NOT NULL, question TEXT NOT NULL, attachment_name TEXT, attachment_text TEXT, answer TEXT NOT NULL, usage_event_id INTEGER NOT NULL UNIQUE REFERENCES usage_events(id))`. O anexo enviado e ainda não usado espera em `attachments(id INTEGER PRIMARY KEY, conversation_id NOT NULL REFERENCES conversations(id), name TEXT NOT NULL, text TEXT NOT NULL, created_at TEXT NOT NULL)` até o turno que o usa | Pôr `conversation_id` e o texto em `usage_events`: o registro passaria a carregar texto, o que o PRD proíbe, e o `CHECK` da tabela obrigaria a recriá-la (`store.py:88-102`) |
| 2. Sessão própria | Token de `secrets.token_urlsafe(32)`; no banco só o SHA-256 dele: `sessions(token_hash TEXT PRIMARY KEY, user_id NOT NULL REFERENCES users(id), created_at TEXT NOT NULL, expires_at TEXT NOT NULL)`. Cookie `switch_sessao`, `HttpOnly`, `SameSite=Lax`, `Path=/`, 12 horas | JWT: pede biblioteca nova ou criptografia escrita à mão, e não dá para invalidar na troca de pessoa nem no sair |
| 3. Senha | `users.password_hash TEXT` nulo, no formato `scrypt$<n>$<r>$<p>$<sal em hex>$<hash em hex>`, feito com `hashlib.scrypt` e sal por pessoa | `bcrypt` ou `argon2`: dependência nova para oito pessoas fictícias |
| 4. Identidade só pela sessão | Toda rota `/api/*` lê a pessoa do cookie `switch_sessao`. `user_email` na query e `X-User-Email` deixam de valer | Manter o e-mail na query como reserva: qualquer um se passa por outro, e "tenta abrir o que não é dela" não teria como ser recusado |
| 5. Pasta e dependências do front | `web/`, Vite + TypeScript, com as versões exatas que estão instaladas no showcase: `antd` 6.7.0, `@ant-design/icons` 6.3.4, `@ant-design/charts` 2.6.7, `motion` 13.4.4, `react` e `react-dom` 19.3.0, `vite` 8.3.1, `typescript` 5.9.3. Rotas por hash, copiando o padrão de `showcase/src/routes.tsx`. Sem biblioteca de rota, de estado, de markdown ou de chat | `@ant-design/x` (Bubble, Sender, Conversations): fora da stack fixada no `CLAUDE.md`, sem tipos instalados para conferir contra o antd 6.7.0 e o React 19.3, e é uma dependência a mais para auditar antes de 08/12 |
| 6. Quem serve o front | O `switch` serve `web/dist` em `/` (arquivos estáticos do FastAPI); o `Dockerfile` ganha um estágio de build do front. Em desenvolvimento o Vite repassa `/api` para a porta 8000. Mesma origem, sem CORS | Um serviço `nginx` separado: outra origem, cookie entre origens e CORS de volta |
| 7. Resposta do turno em duas linhas | `application/x-ndjson`. Linha 1: `{"tipo":"rota","rota":"forte","motivo":"nenhum dos dois","modelo":"strong-gemini"}`, escrita antes da chamada ao modelo. Linha 2: `{"tipo":"resposta","turno":{...},"conta":{...}}` ou `{"tipo":"erro","detalhe":"..."}` | Duas chamadas (prever a rota, depois perguntar): as duas decisões podem divergir se o histórico mudar no meio. SSE: o `EventSource` do browser não faz POST |
| 8. Arquivo dos evals | `evals/casos.jsonl`, uma linha por caso: `{"id":"E04","turnos":[{"pergunta":"...","anexo":null,"rota_esperada":"numero"}],"falha_conhecida":false}` | Os casos dentro do teste em Python: o painel não teria o que ler, e a banca não acharia o arquivo que o material do curso pede |
| 10. Arquivos que o painel lê (S4, AD-036) | `GET /api/indicadores` lê `SWITCH_MEDICAO` (padrão `medicoes/20261130T081633329158.json`) e `SWITCH_EVALS` (padrão `evals/casos.jsonl`); a imagem do `switch` leva os dois (`.dockerignore` deixa passar só esse relatório de `medicoes/`). Arquivo ausente ou malformado deixa o cartão sem valor medido | Copiar os números da medição para o código: o teste não teria contra o que conferir, e o número seria digitado |
| 9. Variáveis da demo | `SWITCH_DEMO=1` liga o atalho de troca. `SWITCH_DEMO_PASSWORD` dá a senha do elenco na primeira subida. `SWITCH_USD_BRL` dá a cotação do dólar em reais, com ponto ou vírgula (AD-030). Só os nomes entram no `.env.example` | Senha fixa no código: segredo no repositório |

- Nada mais nesta mudança é difícil de reverter. `/v1/chat/completions`, `/v1/models` e `/process` ficam como estão, só sem o ramo `### Task:`.

## Criteria

### S1: Entrar e ver o próprio uso (P1)

Uma pessoa do elenco entra com senha, vê o uso no alcance do perfil dela e, na demo, troca de pessoa sem digitar a senha.

**Acceptance Criteria**

1. WHEN alguém abre `/` sem sessão THEN o sistema SHALL mostrar a tela de entrada, fora do menu, com os campos "E-mail" e "Senha" e o botão "Entrar"
2. WHEN a pessoa envia e-mail e senha corretos THEN `POST /api/entrar` SHALL responder 200, criar a sessão e mandar o cookie `switch_sessao` com `HttpOnly` e `SameSite=Lax`, e a tela SHALL abrir o primeiro item do menu do perfil dela
3. IF o e-mail não existe ou a senha não confere THEN `POST /api/entrar` SHALL responder 401 com "O e-mail ou a senha não conferem." e a tela SHALL mostrar essa frase sem limpar o e-mail
   - senha errada → 401; e-mail inexistente → 401 com a mesma frase; e-mail certo em maiúsculas e senha certa → 200; pessoa sem senha gravada → 401
4. The system SHALL guardar só o hash da senha (door 3) e só o SHA-256 do token da sessão (door 2)
   - o valor de `SWITCH_DEMO_PASSWORD` não aparece em nenhuma coluna do banco; o token do cookie não aparece em `sessions`
5. WHEN o `switch` sobe com `SWITCH_DEMO_PASSWORD` definida THEN cada pessoa do elenco ainda sem senha SHALL receber o hash dela; IF a variável não está definida THEN ninguém SHALL entrar por senha
6. WHEN o browser manda o cookie de uma sessão viva THEN `GET /api/sessao` SHALL responder 200 com a pessoa, `demo` e a frase de segurança; IF não há cookie, ou a sessão passou de 12 horas, ou foi encerrada, THEN SHALL responder 401
7. The system SHALL identificar quem pede em `/api/uso`, `/api/registros`, teto, limite e bônus só pela sessão
   - sessão da colaboradora e `?user_email=admin@empresa.ficticia` → a resposta é a da colaboradora; sem sessão e com `X-User-Email` → 401
8. WHEN a pessoa usa "Sair" no cabeçalho THEN `POST /api/sair` SHALL apagar a sessão e o cookie, a tela SHALL voltar à entrada, e o cookie antigo SHALL receber 401
9. IF qualquer chamada da tela recebe 401 THEN a tela SHALL voltar à entrada com "Sua sessão terminou. Entre de novo."
10. WHILE `SWITCH_DEMO=1`, WHEN quem está dentro usa "Trocar de pessoa" no cabeçalho THEN a tela SHALL listar as oito pessoas do elenco com nome, perfil e setor; WHEN escolhe uma THEN `POST /api/trocar` SHALL encerrar a sessão anterior, abrir a da pessoa escolhida sem pedir senha, e a tela SHALL abrir o primeiro item do menu dela
11. IF `SWITCH_DEMO` não está ligada THEN `GET /api/elenco` e `POST /api/trocar` SHALL responder 404 e o controle "Trocar de pessoa" SHALL não aparecer
    - demo desligada e sessão válida → 404; demo ligada e sem sessão → 401
12. The system SHALL montar o menu pelo perfil: colaborador vê "Chat" e "Uso"; gestor vê "Chat", "Limites" e "Uso"; administrador vê "Indicadores", "Limites" e "Uso". Cada item entra na fatia que constrói a tela dele
13. IF a pessoa digita no endereço a rota de uma tela que não é do perfil dela THEN a tela SHALL mostrar o estado sem permissão, com o motivo e um botão para a primeira tela permitida
14. WHEN o administrador abre "Uso" THEN a tela SHALL mostrar, do mês corrente, o total da empresa em tokens e em custo, cada setor com tokens, custo e turnos por rota, cada pessoa do setor com tokens, custo e percentual do limite, o custo por modelo e a frase "custo da máquina não incluído"
15. WHEN o gestor abre "Uso" THEN a tela SHALL mostrar só o setor dele, por pessoa e no total, sem o bloco da empresa
16. WHEN o colaborador abre "Uso" THEN a tela SHALL mostrar os tokens dele, o limite, o percentual, os turnos por rota e o custo dele no mês, e SHALL NOT mostrar tokens nem custo de outra pessoa, do setor ou da empresa
17. WHEN `SWITCH_USD_BRL` está definida com um número maior que zero THEN todo custo que a API devolve em dólar SHALL vir acompanhado do valor em real, calculado no `switch` por essa cotação, e a tela SHALL mostrá-lo com a palavra "estimado" e a cotação usada; IF a variável não está definida ou não é um número maior que zero THEN a API SHALL devolver só o dólar e a tela SHALL NOT mostrar valor em real
    - cotação 5,50 e custo US$ 0,009400 → "R$ 0,0517 estimado, cotação de R$ 5,50"; variável ausente → só "US$ 0,0094"; variável "abc" ou "0" → só dólar
18. IF um setor não tem turno no mês THEN a tela SHALL mostrar zero e "nenhum uso neste mês"
19. The "Uso" screen SHALL mostrar, no pé, a frase de segurança como `GET /api/uso` a devolve, caractere por caractere
20. WHILE os dados do uso carregam the tela SHALL mostrar um `Skeleton` no formato dos blocos; IF um bloco falha THEN só ele SHALL mostrar "Não foi possível carregar. Tentar de novo", com o botão, e o resto SHALL continuar de pé
21. WHEN a pessoa usa o controle de claro e escuro no cabeçalho THEN a tela SHALL trocar de modo e guardar a escolha no navegador; na primeira visita SHALL abrir no claro
22. WHEN `docker compose up` termina THEN a porta 8000 do `switch` SHALL servir o front construído na raiz, e `/uso` e `/registros` da V1 SHALL continuar respondendo para quem tem sessão
23. The entrada and the "Uso" screens SHALL ser usadas no browser em 1440 px e em 390 px, no claro e no escuro, pelos três perfis

### S2: Perguntar nas três rotas, em conversas separadas (P1)

Colaborador e gestor conversam no próprio chat, veem a rota antes da resposta, e cada conversa guarda só os próprios turnos.

**Acceptance Criteria**

24. WHEN colaborador ou gestor entra THEN a tela SHALL abrir o "Chat" com a lista das conversas dele, da mais recente para a mais antiga, e o campo de pergunta
25. IF o administrador chama qualquer rota de `/api/conversas` THEN o sistema SHALL responder 403 com "O administrador não pergunta no chat.", gravar `access_denied` e o menu dele SHALL NOT trazer "Chat"
26. WHILE a pessoa não tem conversa the tela SHALL mostrar um ícone, "Nenhuma conversa ainda. Escreva a primeira pergunta." e o campo ativo; WHEN ela envia THEN a conversa SHALL nascer com essa pergunta
27. WHEN a pessoa usa "Nova conversa" THEN a tela SHALL abrir uma conversa vazia que não herda nada das outras
    - conversa A tem um CPF formatado no primeiro turno; na conversa B, nova, "Qual o prazo?" → rota simples
28. WHEN a pessoa abre uma conversa antiga THEN a tela SHALL mostrar os turnos dela em ordem, cada um com a pergunta, o nome do anexo se houve, a resposta, a rota, o motivo, o modelo, os tokens como "entrada + saída = total" e o custo do turno
29. The system SHALL montar a "conversa anterior" a partir dos turnos gravados daquela conversa, e o corpo do pedido SHALL levar só `mensagem` e `anexo_id`
    - turno 1 com CPF formatado; a pessoa sai, entra de novo, abre a conversa e envia "Qual o prazo?" → rota de número, "havia CPF na conversa anterior"
30. WHEN a pessoa envia uma pergunta THEN o sistema SHALL escrever a linha com rota, motivo e modelo antes de chamar o modelo, e a tela SHALL mostrar a rota e o motivo enquanto a resposta não chega
    - no teste, a primeira linha sai com zero chamadas feitas ao gateway
31. WHEN a mensagem, o texto do anexo ou um turno anterior da conversa traz CPF ou CNPJ formatado THEN o turno SHALL sair na rota de número, pelo `local-qwen`, e o total da pessoa contra o limite SHALL NOT subir
    - "Confira o CPF 123.456.789-09" → número, "havia CPF na mensagem"; "Confira o CPF 12345678909" → simples
32. WHEN o pedido é curto e direto, sem esse número e sem anexo THEN o turno SHALL sair na rota simples, pelo `cheap-gemini`, e o total contra o limite SHALL NOT subir
33. WHEN a pergunta não cai nas duas anteriores THEN o turno SHALL sair na rota forte, pelo `strong-gemini`, e o total contra o limite SHALL subir pelos tokens do turno
34. WHEN um turno é respondido THEN o sistema SHALL gravar um evento `turn` com quando, quem, setor, rota, motivo, modelo, tokens e custo, sem texto, e um turno com o texto apontando para esse evento; os dois ou nenhum
35. WHEN a resposta de um turno chega THEN a tela SHALL mostrar no turno os tokens de entrada, os de saída e o custo, iguais aos do evento gravado
    - turno na rota de número → custo US$ 0,00; turno na rota forte com 1000 tokens de entrada e 500 de saída → US$ 0,014
36. WHEN a mensagem começa com `### Task:` THEN o sistema SHALL tratá-la como qualquer outra: `decide`, modelo da rota e evento `turn`, na rota nova e em `/v1/chat/completions`
    - "### Task:\nGere um título curto" → rota simples e um evento a mais
37. WHEN a pessoa anexa um PDF de texto THEN `PUT /api/conversas/{id}/anexo` SHALL devolver o `anexo_id`, a tela SHALL mostrar o nome do arquivo na pergunta, com um controle para tirar antes de enviar, e o texto SHALL valer para a rota daquele turno e, depois, como conversa anterior
    - PDF sem número e "Qual o prazo?" → rota forte; PDF com CNPJ formatado e "Resuma" → número, "havia CNPJ no anexo"
38. IF o arquivo não é PDF de texto THEN o sistema SHALL responder 422 com "Só aceito PDF de texto. Este arquivo não pôde ser lido.", gravar `attachment_rejected` com quem, setor e quando, e nada SHALL entrar na conversa; a tela SHALL mostrar a frase junto do campo
    - `.txt` → 422; PDF sem texto extraível → 422; `Content-Type` de PDF com bytes que não começam por `%PDF` → 422
39. IF a mensagem está vazia e não há anexo THEN o sistema SHALL responder 422 com "Envie uma pergunta." e o botão "Enviar" SHALL ficar desabilitado
40. IF a pessoa pede uma conversa que é de outra pessoa (abrir, anexar ou perguntar) THEN o sistema SHALL responder 403 com "Esta conversa não é sua.", gravar `access_denied` com quem e quando, sem texto, e SHALL NOT criar turno; IF a conversa não existe THEN SHALL responder 404
    - gestor pede a conversa de um colaborador do próprio setor → 403 e um evento
41. IF o modelo falha depois da linha da rota THEN a segunda linha SHALL ser o erro "Não foi possível obter resposta do modelo agora. Tente novamente.", nada SHALL ser gravado, e a tela SHALL manter a pergunta no campo e mostrar o erro no lugar do turno, com "Tentar de novo"
42. WHEN a pessoa aperta Enter no campo THEN a pergunta SHALL ser enviada; Shift+Enter SHALL quebrar a linha; WHILE um turno espera resposta o campo e o botão SHALL ficar desabilitados
43. WHEN a pessoa usa "Segurança" no chat THEN a tela SHALL mostrar a frase de segurança como `GET /api/sessao` a devolve, caractere por caractere
44. The chat SHALL mostrar a resposta como texto, preservando as quebras de linha
45. WHILE a conversa é mais alta que a janela the lista de turnos SHALL rolar e o campo SHALL ficar à vista; em 390 px a lista de conversas SHALL abrir por um botão, num painel sobre a conversa
46. WHILE a lista de conversas ou a conversa carrega the bloco SHALL mostrar um `Skeleton` no formato dele; IF um dos dois falha THEN só ele SHALL mostrar o erro com "Tentar de novo"
47. The chat SHALL ser usado no browser, com o Compose no ar, em 1440 px e em 390 px, no claro e no escuro: uma pergunta de cada rota, um PDF de texto, um arquivo recusado, uma conversa nova e a volta a uma antiga

### S3: Limite na rota forte (P1)

A pessoa vê o total contra o limite, é avisada aos 80% e parada aos 100%; o gestor distribui o limite e o administrador define o teto.

**Acceptance Criteria**

48. WHILE a pessoa está no chat the tela SHALL mostrar uma barra de uso com o total dela na rota forte contra o limite, preenchida até o percentual e com o texto "gasto / limite tokens (percentual%)", atualizada depois de cada turno sem recarregar; a barra SHALL mudar para o estado de aviso a partir de 80% e para o de bloqueio em 100%
    - limite 1000: gasto 250 → barra em 25%; 800 → 80% em aviso; 1000 ou mais → cheia, em bloqueio; sem limite definido → sem barra, só a frase do critério 53
49. WHILE a pessoa está no chat the tela SHALL mostrar, junto da barra, o total dela no mês em todas as rotas: tokens de entrada, tokens de saída e custo, atualizados depois de cada turno, e iguais aos que "Uso" mostra para a mesma pessoa no mesmo mês
50. The system SHALL devolver em `GET /api/conta` o mesmo gasto na rota forte que `GET /api/uso` devolve para a mesma pessoa no mesmo mês
51. WHEN o gasto chega a 80% do limite THEN a tela SHALL mostrar "Aviso: você atingiu 80% do seu limite mensal na rota forte." e nada SHALL ser bloqueado
    - limite 1000: gasto 799 → sem aviso; 800 → aviso; 999 → aviso e a rota forte responde
52. IF o gasto chegou a 100% do limite e a pergunta cai na rota forte THEN o sistema SHALL responder 429 com a mensagem de `forte_block`, gravar `blocked_by_limit` sem texto, e nada SHALL entrar na conversa; a tela SHALL mostrar a mensagem e manter a pergunta no campo
    - aos 100%, "Qual o prazo?" → rota simples, respondida; aos 100%, pergunta com CPF formatado → rota de número, respondida
53. WHILE o colaborador não tem limite definido the chat SHALL mostrar "Seu gestor ainda não definiu o seu limite." no lugar do total, e a rota forte SHALL responder 429 com a mesma frase
54. WHILE o setor não tem teto the rota forte SHALL responder 429 ao gestor com "O administrador ainda não definiu o teto do setor." e ao colaborador com "Seu gestor ainda não definiu o seu limite.", e o gestor SHALL ver em "Limites" "o administrador ainda não definiu o teto do setor"
55. WHEN o gestor abre "Limites" THEN a tela SHALL mostrar o teto do setor, o que está distribuído e a reserva, e uma linha por pessoa do setor, ele incluído, com o limite em tokens inteiros e o gasto
56. WHEN o gestor muda o limite de uma pessoa e usa "Salvar" THEN `PUT /api/pessoas/{email}/limite` SHALL gravar, e a tela SHALL mostrar o teto, o distribuído e a reserva que a resposta devolve
57. IF a soma dos limites passaria do teto THEN o sistema SHALL responder 422 e a tela SHALL mostrar a frase da resposta junto do campo e voltar o valor anterior
    - teto 10000, outros somam 7000: pedir 3000 → grava e a reserva vai a 0; pedir 3001 → 422 "A soma dos limites ficaria em 10001 e o teto do setor é 10000."
58. WHEN o gestor apaga o limite de uma pessoa e salva THEN ela SHALL ficar sem limite definido e o valor SHALL voltar para a reserva
59. WHEN o administrador abre "Limites" THEN a tela SHALL mostrar cada setor com o teto e o distribuído; WHEN ele muda o teto e usa "Salvar" THEN `PUT /api/setores/{slug}/teto` SHALL gravar
60. IF o administrador pede um teto menor que o distribuído THEN o sistema SHALL responder 422 e a tela SHALL mostrar "Já estão distribuídos N tokens neste setor."
61. IF o colaborador abre a rota de "Limites" THEN a tela SHALL mostrar o estado sem permissão, e `PUT` de limite ou de teto por ele SHALL responder 403
62. WHEN o mês vira THEN o total da pessoa SHALL voltar a zero e o limite e o teto SHALL continuar
    - 900 tokens na rota forte em novembro, relógio em dezembro → "0 / 1000 tokens (0%)"
63. The "Limites" screen and the contador do chat SHALL ser usados no browser em 1440 px e em 390 px, no claro e no escuro: definir um teto, distribuir, estourar a soma, chegar a 80% e a 100% com perguntas de verdade

### S4: Painel de indicadores (P1)

O administrador abre o painel e vê cada indicador com baseline, meta e valor medido, sem número inventado.

**Acceptance Criteria**

64. WHEN o administrador entra THEN a tela SHALL abrir "Indicadores"; IF outro perfil chama `GET /api/indicadores` THEN o sistema SHALL responder 403 e o menu dele SHALL NOT trazer o item
65. The panel SHALL mostrar um cartão por indicador com baseline, meta, valor medido e o estado "meta atingida" ou "meta não atingida", e a frase "As metas foram fixadas em 02/12/2026, depois da medição de 30/11/2026."
66. The "Custo do conjunto pelo switch" card SHALL mostrar baseline US$ 0,492972, meta US$ 0,246486 e medido US$ 0,188126, e um teste SHALL conferir esses três valores contra `medicoes/20261130T081633329158.json`
67. The "Custo por turno" card SHALL mostrar baseline US$ 0,0246, meta US$ 0,0123, medido US$ 0,0094 e o turno médio de 827 tokens, conferidos pelo mesmo teste
68. The "Custo por pessoa no mês" card SHALL mostrar baseline "US$ 20 a 30, licença a preço de tabela", meta "até US$ 10" e, como medido, o custo de cada uma das sete pessoas com chat no mês, com a mais cara em destaque
    - a mais cara com US$ 10,00 → meta atingida; com US$ 10,01 → meta não atingida; nenhum turno no mês → "Ainda não medido."
69. The "Pessoas ativas no mês" card SHALL mostrar baseline 0, meta "6 de 7" e, como medido, quantas pessoas com chat têm ao menos um evento `turn` no mês
    - seis pessoas com turno → meta atingida; cinco → não atingida; uma pessoa só com `blocked_by_limit` não conta; o administrador nunca conta
70. The "Rotas certas nos casos de avaliação" card SHALL mostrar a meta "90% dos casos na rota esperada, e todos os casos com CPF ou CNPJ formatado na rota de número" e, como medido, quantos dos 22 casos de `evals/casos.jsonl` tiveram todos os turnos na rota esperada ao passar por `decide`, e quantos dos casos de número caíram na rota de número
71. The repository SHALL ter `evals/casos.jsonl` com os casos E01 a E22 do pacote documental e um teste que passa cada turno por `decide`
    - E01 a E08 → todos os turnos com número na rota de número; o conjunto dos casos que não batem é exatamente o dos marcados `falha_conhecida`
72. IF `evals/casos.jsonl` não pode ser lido THEN o cartão SHALL mostrar "Ainda não medido."
73. The "Proteção" card SHALL mostrar a meta "nenhum turno com CPF ou CNPJ formatado respondido por modelo de fora", quantos turnos da rota de número no registro foram respondidos por modelo diferente do `local-qwen`, e quantos turnos com CPF ou CNPJ formatado ficaram na máquina
74. IF um indicador não tem valor medido THEN o cartão SHALL mostrar "Ainda não medido." e SHALL NOT mostrar número
75. WHILE os indicadores carregam the tela SHALL mostrar um `Skeleton` no formato dos cartões; IF a chamada falha THEN a tela SHALL mostrar o erro no bloco com "Tentar de novo"
76. The panel SHALL ser usado no browser em 1440 px e em 390 px, no claro e no escuro, e os números de custo por pessoa e de pessoas ativas SHALL bater com os da tela "Uso" no mesmo mês

## Design

Nenhuma captura veio com o pedido. As telas seguem o `DESIGN.md` e copiam padrões do showcase, que tem o `antd` 6.7.0 instalado, a mesma versão fixada para o `web/`. O Gate do `DESIGN.md` fecha cada tela.

| Tela | Elemento focal (o que se lê em dois segundos) | Padrões do showcase copiados | Motion | Estados |
| --- | --- | --- | --- | --- |
| Entrada | O cartão do formulário sobre fundo preto, com o nome do produto | `showcase/src/pages/Login.tsx:94` (passo de entrada), `:164-193` (campos de e-mail e senha), `:151` (aviso de estado); tela fora do menu em `showcase/src/routes.tsx:38` | O cartão sobe 8 px e aparece em 0,3 s (`showcase/src/components/motion.tsx:24`) | Enviando (botão em `loading`), credencial errada, servidor fora do ar |
| Casca | Quem está dentro, com perfil e setor, e o item ativo na pílula amarela | `showcase/src/App.tsx:82-85` (Layout), `:151-152` (troca de tela), `:160` (sem permissão); `showcase/src/components/AppSidebar.tsx:50-51` (pílula com `layoutId`), `:59`; `showcase/src/components/ViewAsDrawer.tsx:20-24` (painel da troca de pessoa); `showcase/src/main.tsx:20-28` (provedores) | Entrada de rota; pílula do menu com mola sem quique. O Drawer fica com a animação do antd | Sem permissão (403 com saída), sessão encerrada |
| Uso | Administrador e gestor: tokens e custo do mês. Colaborador: o percentual do limite | `showcase/src/components/StatCard.tsx:17-32` (cartão focal amarelo no escuro), `showcase/src/pages/DataDetails.tsx:186-195` (tabela com linha expandida), `showcase/src/pages/Summaries.tsx:52-70` (colunas com `useChartTheme`), `showcase/src/components/PageHeader.tsx:5` | Entrada ao rolar (`motion.tsx:15`), contagem até o valor (`motion.tsx:54`) | Carregando, mês sem uso, erro por bloco |
| Chat | O turno em andamento: a etiqueta da rota com o motivo, e ao lado o total contra o limite | O showcase não tem padrão de chat. A tela é composta de peças confirmadas em Sources: lista em `Listy` com a linha de `showcase/src/components/PageHeader.tsx:44-65`, estados vazios de `showcase/src/pages/feedback-parts/States.tsx:57-87`, esqueletos de `showcase/src/pages/feedback-parts/Loading.tsx:112` | O turno novo sobe 8 px; a etiqueta da rota aparece antes da resposta; itens da lista com `AnimatePresence` | Sem conversas, carregando, esperando resposta (rota à vista e esqueleto), erro do modelo, bloqueado, sem limite, sem teto, aviso de 80%, anexo recusado |
| Limites | A reserva do setor, ao lado do teto e do distribuído | `showcase/src/pages/Items.tsx:65` (número editado na linha), `StatCard.tsx:27` | Entrada ao rolar; contagem até o valor quando a reserva muda | Carregando, setor sem teto, soma estourada (frase do servidor no campo), salvando, sem permissão |
| Indicadores | O cartão "Custo do conjunto pelo switch": US$ 0,188126 contra US$ 0,492972 no modelo forte | `showcase/src/pages/Indicators.tsx:49-80` (cartão com meta, estado e barra), `showcase/src/pages/Roi.tsx:321` (Bullet de meta contra realizado), `StatCard.tsx:17-32` | Entrada ao rolar com 60 ms por cartão; contagem até o valor | Carregando, "Ainda não medido.", erro no bloco |

Três regras do `DESIGN.md` que pesam aqui: o amarelo é preenchimento com texto preto e não vira texto sobre superfície clara; verde e vermelho só marcam "meta atingida" e "meta não atingida", nunca série de gráfico; o sobretítulo em caixa alta do `SectionTitle` do showcase não é copiado.

## Out of scope

| Excluded | Why |
| --- | --- |
| Vitrine, tela de modelos, "Como funciona", pesquisa, cadastro de pessoas, simulador de retorno, bônus em tela, registro em tela própria, leitura das conversas pelo gestor, economia estimada na página de uso | São a fila da regra de corte. Cada um ganha um plano curto depois (AD-029) |
| Tela inicial do colaborador e do gestor | Fila. Os dois abrem no chat, como o PRD prevê para o corte |
| Pessoa desativada não entra | Depende do cadastro de pessoas, que é fila. Não existe hoje como desativar |
| Bônus do setor ("teto daquele mês") na tela de limites | Fila. O núcleo traz o teto base; as rotas de bônus continuam na API, sem tela |
| Uso de preparação de dezembro | AD-029: entra na preparação da demo, com o chat pronto |
| Tirar `/v1/chat/completions`, `/v1/models`, `/process` e o `switch/page.py` | Ninguém mais consome as três rotas, mas elas carregam os testes da regra medida. Saem num plano curto depois de 08/12, junto com o HTML da V1, quando as telas novas estiverem provadas no browser |
| Resposta do modelo chegando palavra por palavra | O gateway espera a resposta inteira (`switch/gateway.py:3`). O PRD pede a rota antes da resposta, e isso a linha 1 entrega |
| Reler o texto das conversas para o indicador de proteção | O PRD manda contar do registro |
| Seletor de mês em "Uso" e em "Indicadores" | O PRD põe evolução no tempo em Out. As telas mostram o mês corrente |
| Buscar a cotação do dólar num serviço de fora | AD-030: a cotação é informada em `SWITCH_USD_BRL`. Uma conexão externa pode entrar depois, por quem cuida da infraestrutura, no mesmo ponto |
| Mudar `decide`, as palavras-chave ou o limite de 200 caracteres | A regra das rotas não se reabre |
| Trocar o visual do showcase ou instalar algo nele | `CLAUDE.md`: o showcase é referência |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Senha do elenco | Uma senha só para as oito pessoas, lida de `SWITCH_DEMO_PASSWORD` na primeira subida | O elenco é fictício e a troca de pessoa já existe; oito senhas não protegem nada a mais e atrasam o ensaio || y - user, 03/12/2026: "eu concordo com os 8 recomendações que voce deu" |
| Atalho de troca de pessoa | Atrás de `SWITCH_DEMO=1`, ligado no Compose da demo e desligado por padrão no código | O PRD diz "para a demonstração". Sem a variável, o produto não tem uma porta que troca de pessoa sem senha || y - user, 03/12/2026: "eu concordo com os 8 recomendações que voce deu" |
| Uso para os três perfis nesta rodada | Sim: administrador, gestor e colaborador | A regra de corte cita só o do administrador, mas a API já corta por perfil (`usage.py:336-358`); a diferença é esconder blocos || y - user, 03/12/2026: "eu concordo com os 8 recomendações que voce deu" |
| Onde a frase de segurança aparece | No chat, pelo controle "Segurança", e no pé de "Uso" | A frase é do núcleo e a página "Como funciona" é da fila || y - user, 03/12/2026: "eu concordo com os 8 recomendações que voce deu" |
| Aviso de que o gestor lê as conversas | Não entra agora. Entra no plano da leitura pelo gestor | Se a leitura for cortada em 12/12, o aviso diria algo que o produto não faz || y - user, 03/12/2026: "eu concordo com os 8 recomendações que voce deu" |
| Frases de limite que citam "página de uso" (`limits.py:8`, `14-17`) | Passam a dizer "página de limites" | O controle do limite sai da página de uso da V1 e vai para "Limites"; a regra não muda, só o nome da tela || y - user, 03/12/2026: "eu concordo com os 8 recomendações que voce deu" |
| Casos de avaliação que não batem (E11, E16, E21, E22) | Ficam com a rota esperada escrita antes de rodar, marcados `falha_conhecida`. O painel mostra 18 de 22 (81,8%) e "meta não atingida" | Reescrever o esperado pelo que o roteador faz daria 100% por construção. A banca reserva dois minutos para falhas, e estas são reais e explicáveis || y - user, 03/12/2026: "eu concordo com os 8 recomendações que voce deu" |
| Número em destaque em "Custo por pessoa no mês" | O da pessoa mais cara | A meta é um teto por pessoa; a mais cara é quem decide se ela foi atingida | y - user, 03/12/2026: "A pessoa mais cara (Recommended)" |
| Período do indicador de proteção | O registro inteiro, não só o mês | "Nenhum turno" é uma garantia, não um número do mês | y - user, 03/12/2026: "O registro inteiro (Recommended)" |
| Título da conversa | Os 60 primeiros caracteres da primeira pergunta | A pessoa reconhece a conversa sem ter de dar nome | n |
| Duração da sessão | 12 horas | Cobre um dia de ensaio e a banca sem pedir senha no meio | n |
| Um anexo por pergunta | Um | O PRD fala em "um PDF de texto" | n |
| Custo em dinheiro para quem usa | Colaborador e gestor veem o próprio custo no chat e em "Uso", em dólar e, com cotação informada, em real | AD-030 | y - user, 03/12/2026: "custo em dolar para o gestor e para os usuarios sim. para eles saberem o custo deles e usar conciente." e "pode usar a cotação informada na variável" |
| Formato do valor em real | Mesma regra do dólar: seis casas no cálculo, zeros finais cortados, no mínimo duas casas | Um turno custa frações de centavo; arredondar a centavos mostraria R$ 0,00 em quase todos | y - user, 03/12/2026: "o real com mais de duas casas serve" |
| Texto da resposta | Texto puro com quebras de linha, sem markdown | Markdown pede biblioteca nova; decide-se com a S2 no browser || y - user, 03/12/2026: "eu concordo com os 8 recomendações que voce deu" |

**Open questions:** none - all resolved or logged above. As oito perguntas de 03/12/2026 estão em Assumptions com a frase do autor, e o valor em dinheiro virou a AD-030.

## Prazo e corte

Hoje é 03/12/2026. A revisão é em 08/12 e a tag em 12/12.

| Dia | Fatia |
| --- | --- |
| 04/12 | S1 |
| 05 e 06/12 | S2 |
| 07/12 | S3 |
| 08/12 | Revisão do autor com S1 a S3 no ar. O chat responde nas três rotas, que é a condição do PRD |
| 09 e 10/12 | S4 |
| 11/12 | Revisor do spec-lean e o passe de correção |
| 12/12 | Tag |

O núcleo inteiro não cabe até 08/12. Cabe o que o PRD cobra nessa data: o chat novo nas três rotas, com a rota, o contador, o aviso e o bloqueio. O painel de indicadores fica para 09 e 10/12, ainda dentro do núcleo e antes da tag.

Se uma fatia atrasar, corta-se nesta ordem:

1. A entrada com senha vira a escolha de uma pessoa do elenco. O próprio PRD prevê isso na fila. Poupa o hash, a variável da senha e o formulário; a sessão continua.
2. "Uso" fica só para o administrador, que é o que a regra de corte chama de núcleo.
3. A S4 perde o gráfico e fica com os cartões.

O que este calendário custa: sobra pouco ou nada para a fila antes de 12/12. Os itens dela saem pela regra de corte, na ordem do PRD, e a decisão é do autor.

## Differences from the source

None - nenhuma captura ou tela de referência veio com o pedido; o PRD e o `DESIGN.md` são as fontes.

## Sources

- `.specs/features/nucleo-chat/request.md` - binding - o pedido, palavra por palavra
- `.prd/chat-corporativo-com-switch.md` - binding - a jornada, os indicadores, as frases que a pessoa vê e a regra de corte
- `.specs/STATE.md` - binding - AD-009, AD-012, AD-014, AD-022, AD-025, AD-026, AD-029
- `DESIGN.md` - binding - tokens, estados de bloco e o Gate
- `docs/Chat corporativo com switch · pacote documental.md`, linhas 163-186 - binding - os 22 casos E01 a E22
- `medicoes/20261130T081633329158.json` - binding - os números dos indicadores de custo do conjunto e de custo por turno

Componentes e props. Conferidos nos tipos instalados em `showcase/node_modules/antd/es/` (antd 6.7.0, a versão fixada para o `web/` na door 5). O MCP `antd` não foi consultado: os tipos instalados são a prova que o `CLAUDE.md` pede. Na S1, com o `web/` instalado, a conferência se repete em `web/node_modules`.

| Componente | Props usadas | Onde foi confirmado |
| --- | --- | --- |
| `ConfigProvider` | `theme`, `locale` | `config-provider/index.d.ts:40`, `:61`; uso em `showcase/src/main.tsx:20` |
| `App` | `useApp` | `app/index.d.ts:6` |
| `Layout.Sider` | `collapsed`, `width`, `collapsedWidth`, `breakpoint`, `trigger`, `onBreakpoint` | `layout/Sider.d.ts:24-34` |
| `Menu` | `theme`, `items`, `selectedKeys`, `mode`, `onClick` | `menu/menu.d.ts:61`, `:70`; `@rc-component/menu/lib/Menu.d.ts:18`, `:27`, `:48` |
| `Grid.useBreakpoint` | sem props | `grid/hooks/useBreakpoint.d.ts:3` |
| `Form`, `Form.Item` | `layout`, `form`, `disabled`, `requiredMark`, `onFinish`; `name`, `rules`, `validateStatus` | `form/Form.d.ts:44-54`; `@rc-component/form/lib/Form.d.ts:15`; `@rc-component/form/lib/Field.d.ts:23`, `:48`; `form/FormItem/index.d.ts:30` |
| `Input`, `Input.Password` | `prefix`, `status`, `variant`; `visibilityToggle` | `input/Input.d.ts:35`, `:70`; `input/Password.d.ts:11` |
| `Input.TextArea` | `autoSize`, `onPressEnter` | `@rc-component/input/lib/interface.d.ts:120-121` |
| `InputNumber` | `min`, `max`, `step`, `status`, `suffix` | `@rc-component/input-number/lib/InputNumber.d.ts:22-24`; `input-number/index.d.ts:60`, `:65` |
| `Button` | `type`, `variant`, `color`, `icon`, `shape`, `loading`, `danger`, `block`, `disabled`, `htmlType` | `button/Button.d.ts:21-51` |
| `Alert` | `type`, `title`, `description`, `showIcon`, `action` | `alert/Alert.d.ts:31`, `:48`, `:54`, `:65`, `:80` |
| `Tag` | `color`, `variant`, `icon` | `tag/index.d.ts:29-36` |
| `Progress` | `percent`, `format`, `status`, `showInfo`, `strokeColor`, `railColor`, `size` | `progress/progress.d.ts:54-72` |
| `Statistic` | `value`, `prefix`, `suffix`, `groupSeparator`, `decimalSeparator`, `precision`, `styles` | `statistic/Statistic.d.ts:29-42`; `statistic/utils.d.ts:7-9` |
| `Card` | `title`, `loading`, `hoverable`, `size`, `styles`, `variant` | `card/Card.d.ts:40-67` |
| `Table` | `dataSource`, `columns`, `pagination`, `loading`, `size`, `locale`, `scroll`, `rowKey` | `table/InternalTable.d.ts:47-59`; `@rc-component/table/lib/Table.d.ts:51` |
| `Descriptions` | `items`, `column`, `size`, `bordered` | `descriptions/index.d.ts:42-66` |
| `Skeleton` | `active`, `loading`, `avatar`, `title`, `paragraph` | `skeleton/Skeleton.d.ts:33-41` |
| `Empty` | `image`, `description`, `children` | `empty/index.d.ts:28-30` |
| `Result` | `status`, `title`, `subTitle`, `extra`, `icon` | `result/index.d.ts:37-41` |
| `Drawer` | `open`, `onClose`, `size`, `title`, `extra`, `destroyOnHidden` | `drawer/Drawer.d.ts:17`; `drawer/DrawerPanel.d.ts:46-61`; uso em `showcase/src/components/ViewAsDrawer.tsx:24` |
| `Upload` | `accept`, `beforeUpload`, `customRequest`, `maxCount`, `showUploadList`, `fileList`, `onRemove`, `disabled` | `upload/interface.d.ts:94-130` |
| `Tooltip` | `title`, `placement` | `tooltip/index.d.ts:60`, `:85` |
| `Dropdown` | `menu`, `trigger`, `placement` | `dropdown/dropdown.d.ts:34-60` |
| `Avatar` | `size`, `shape`, `icon` | `avatar/Avatar.d.ts:5-14` |
| `Flex` | `vertical`, `gap`, `align`, `justify`, `wrap` | `flex/interface.d.ts:8-14` |
| `Typography.Text`, `Paragraph`, `Title` | `type`, `strong`, `ellipsis` | `typography/Base/index.d.ts:88-96` |
| `Segmented` | `options`, `value`, `onChange`, `block` | `segmented/index.d.ts:37-39`; `@rc-component/segmented/lib/index.d.ts:22-23` |
| `Listy` | `rowHoverable`, `styles`; `itemRender` | `listy/index.d.ts:10-16`; `itemRender` só pelo uso em `showcase/src/components/PageHeader.tsx:44` |

Na S1 a conferência foi refeita em `web/node_modules/antd/es/` (6.7.0): `Alert` `title`/`description`/`showIcon`/`action` (`alert/Alert.d.ts:48-80`), `Drawer` `size`/`destroyOnHidden` (`drawer/Drawer.d.ts:17`, `:26`), `Card` `styles`/`variant` (`card/Card.d.ts:66-67`), `Progress` `percent`/`status`/`showInfo`/`strokeColor`/`railColor` (`progress/progress.d.ts:54-63`), `Layout.Sider` (`layout/Sider.d.ts:24-34`), `Result` (`result/index.d.ts:38-41`), `Table` `dataSource`/`columns`/`pagination`/`size` (`table/InternalTable.d.ts:47-52`), `Tag` `variant` (`tag/index.d.ts:30`), `Flex` (`flex/interface.d.ts:8-14`), e `Row` `gutter` (`grid/row.d.ts:12`), que entrou na S1 e não estava na lista; `Col` com `xs`/`lg` passou no `tsc -b`. `Listy`, `Upload`, `InputNumber`, `Segmented`, `Statistic` e `Dropdown` não entraram na S1.

Na S2 a conferência foi refeita em `web/node_modules/antd/es/` (6.7.0): `Drawer` `placement`/`size` (`drawer/Drawer.d.ts:17`, `:39`), `Tag` `closable`/`closeIcon`/`onClose` (`tag/index.d.ts:32-34`), `Upload` `beforeUpload`/`showUploadList`/`disabled` (`upload/interface.d.ts:100-117`), `Input.TextArea` `autoSize` (`@rc-component/input/lib/interface.d.ts:120`), `Button` `variant`/`color`/`block`/`loading` (`button/Button.d.ts:22-40`), `Empty` `image`/`description` (`empty/index.d.ts:28-29`), `Alert` `title`/`closable` (`alert/Alert.d.ts:38`, `:48`); `Skeleton.Button` passou no `tsc -b`. `Listy` não entrou: a lista de conversas é feita de `Button` `variant="filled"`, porque o `Menu` claro pinta o item escolhido de amarelo como texto. O `motion` foi conferido pela skill `motion` (`best-practices/index.md`: `transform` em vez de `x`/`y`, sem quique).

Na S3 a conferência foi refeita em `web/node_modules/antd/es/` (6.7.0) para o que entrou: `InputNumber` `value`/`min`/`step`/`controls`/`precision`/`onChange` (`@rc-component/input-number/lib/InputNumber.d.ts:18-48`) e `status` (`input-number/index.d.ts:65`), com `placeholder`, `aria-label` e `onPressEnter` herdados de `React.InputHTMLAttributes` (`@rc-component/input-number/lib/InputNumber.d.ts:11`); `Progress` `percent`/`status`/`strokeColor`/`size` (`progress/progress.d.ts:54-72`); `Card` `extra`/`title` (`card/Card.d.ts:41`); `Typography.Text` `type` (`typography/Base/index.d.ts:88`) com `warning` e `danger`; o token `colorWarning` (`theme/interface/maps/colors.d.ts:310`). `Statistic` não entrou: os números de "Limites" usam o `CountUp` já existente. Em 390 px a tabela de "Limites" vira uma lista feita de `Flex`, para o campo não ficar atrás da rolagem lateral. O `motion` foi conferido pela skill `motion` (`best-practices/react.md`): a S3 só reusa `Reveal` e `CountUp`, e o `MotionConfig reducedMotion="user"` de `main.tsx` cobre o movimento reduzido; nenhuma animação nova.

Na S4 a conferência foi refeita em `web/node_modules/antd/es/` (6.7.0) para o que entrou e não estava na lista: `Tooltip` `title`/`placement` (`tooltip/index.d.ts:60`, `:85`); `Descriptions` `items`/`column`/`size` (`descriptions/index.d.ts:46`, `:53`, `:66`) e `styles.label`/`styles.content` (`descriptions/index.d.ts:10-16`, no tipo semântico); `Tag` `color`/`icon` (`tag/index.d.ts:29`, `:36`); `Card` `extra`, `Progress` e `Skeleton` como na S1 e na S3. O `tsc -b` passou. O `motion` foi conferido pela skill `motion` (`best-practices/index.md`: `transform`, não `x`/`y`): a S4 só reusa `Reveal`, 60 ms por cartão, e o `MotionConfig reducedMotion="user"` de `main.tsx`; nenhuma animação nova. O Design previa contagem até o valor nos cartões; não entrou, porque o número medido chega como rótulo pronto do `switch` (AD-036) e contar no front seria formatar número na tela.

Ainda sem confirmação nos tipos, a conferir na fatia antes de usar:

- `Listy`: `items` e `rowKey` vêm de `@rc-component/listy`, que não abri.
- `@ant-design/charts` 2.6.7: `Column` (`data`, `xField`, `yField`, `colorField`, `theme`, `scale`) e `Bullet` (`data`, `theme`, `color`, `legend`) foram vistos em uso em `showcase/src/pages/Summaries.tsx:70` e `showcase/src/pages/Roi.tsx:321`, não nos tipos.
- `motion` 13.4.4: `AnimatePresence`, `layoutId` e `MotionConfig reducedMotion="user"` foram vistos em uso em `showcase/src/App.tsx:151`, `showcase/src/components/AppSidebar.tsx:51` e `showcase/src/main.tsx:23`. O MCP `motion` não foi consultado.
- `Popover`, `Badge` e `Modal` não entram no plano. Se a fatia precisar de um deles, a prop é conferida antes.
