# Uso de preparação

**Approved**: 2026-12-09 - user: "concordo, aprovo, preciso do pomrpt"
**Settled mid-build:** 2026-12-09 - a execução roda em 09/12, não em 10 ou 11/12 como a suposição "Quando" previa; as cópias levam a data 2026-12-09. Autor: "sim, pode fazer a etapa 1 hoje". 2026-12-09 - critério 15: o estado "bloqueado" na barra do chat é a barra em vermelho com o percentual de 100% ou mais e a frase "Você atingiu 100% do seu limite mensal na rota forte. Peça aumento ao gestor do seu setor."; a palavra não precisa aparecer na barra, e o critério fecha sem mudança de código. Autor: "aceito a cor e a frase no critério 15, registra"
**Build:** S1 (critérios 1 a 7), 09/12/2026, Opus 5.5, pela tela em `http://localhost:8000` (Chromium do MCP `playwright`, 1440 x 900), com o sim do autor nas etapas 1 e 2. Antes: `main` em `a6d83b6` igual ao `origin/main`; o Docker estava desligado e foi ligado (o `switch` não tem `restart`); `switch` parado, sem `-wal` nem `-shm`, `data/switch.db` com 86016 bytes (2026-12-07 21:15:13). Critério 8 adiantado: as 17 perguntas de texto do roteiro e duas redações reserva da C2 ("... uma cláusula de confidencialidade de contrato." e "... uma cláusula de reajuste anual de preço de contrato.") passaram por `switch.router.decide` fora do banco e deram a rota do roteiro; a C1 com o texto do PDF sintético deu número, "havia CNPJ no anexo"; o `switch.pdf.extract_text` lê o PDF e recusa o `.txt`. (1) `data/switch.db` movido para `WorkSpace/_backup-chat-switch/switch-antes-da-preparacao-2026-12-09.db`, 86016 bytes, antes do `docker compose up -d --build`; banco novo com 57344 bytes. (2) Administrador, `GET /api/uso`: `company.tokens` 0, os três setores com teto nulo e "nenhum uso neste mês", as sete pessoas com limite nulo; `GET /api/registros`: `summary.total` 0, `empty` verdadeiro. (3) O autor digitou a senha na janela, entrando como administrador; o assistente trocou pelas sete pessoas por "Trocar de pessoa" e cada uma abriu no Início do perfil, o administrador em Indicadores; `access_denied` 0 depois. (4) "Limites" do administrador: Financeiro 40.000, Jurídico 12.000, RH 10.000, empresa 62.000. (5) Helena: Financeiro distribuído 36.000, reserva 4.000 (Helena 8.000, Ana 20.000, Bruno 8.000). (6) Igor: Jurídico distribuído 7.500, reserva 4.500 (Igor 6.000, Carla 1.500, Diego vazio); no Início dele, o Diego em "Sem limite definido". (7) Lúcia: Início com RH reserva 10.000, distribuído 0, ela em "Sem limite definido". Real: não aparece (`cotacao` nulo); "custo da máquina não incluído". O `ollama-pull` saiu com `Exited (0)` antes da etapa 3. Visto e não é defeito: o número dos cartões de "Limites" anima ao mudar (61.995, 35.996 lidos no meio da animação), e parado bate. S2 (critérios 8 a 12), 09/12/2026, etapa 3 com o sim do autor; cada pergunta numa conversa nova, menos a B4 (na conversa da B3); tempo medido no browser, do Enter até a linha de tokens do turno (a rota aparece entre 0,18 e 0,27 s). (8) visto acima e de novo na tela: cada turno saiu na rota do roteiro. (9) Ana: A1 simples, "pedido curto e direto", `cheap-gemini`, 10 + 756 = 766, US$ 0,001137 (sem tempo); A2 número, "havia CNPJ na mensagem", `local-qwen`, 69 + 660 = 729, US$ 0,00, cerca de 38 s (medido com a folga da ferramenta: 44,4 s do relógio, a rota em 6,6 s); A3 forte, "nenhum dos dois", `strong-gemini`, 66 + 1.840 = 1.906, US$ 0,037064, 21,7 s; Início: número 1, simples 1, forte 1. (10) Bruno: B1 simples 13 + 762 = 775, US$ 0,001146, 4,0 s, barra 0 / 8000; B2 número, "havia CPF na mensagem", 65 + 762 = 827, US$ 0,00 (sem tempo: o observador não pegou o envio), barra 0 / 8000; B3 forte 59 + 1.770 = 1.829, US$ 0,035636, 22,5 s, barra 1829 / 8000 (22%); B4 forte 1.160 + 2.416 = 3.576, US$ 0,05296, 34,0 s, barra 5405 / 8000 (67%) = 1.829 + 3.576. (11) Helena: H1 forte 50 + 1.118 = 1.168, US$ 0,02256, 16,8 s; H2 simples 10 + 749 = 759, US$ 0,001126, 3,7 s; Início: número 0, simples 1, forte 1; "Uso" dela com os três nomes: Bruno 7.007 tokens, 1/1/2, US$ 0,089742, 5405 / 8000 (67%); Ana 3.401, 1/1/1, US$ 0,038201, 1906 / 20000 (9%); Helena 1.927, 0/1/1, US$ 0,023686, 1168 / 8000 (14%); Financeiro 12.335 tokens, US$ 0,151629, 2/3/4, soma das pessoas igual. (12) "Uso" do administrador ao fim da etapa: `company.cost_label` US$ 0,151629, abaixo de US$ 1,00; registros: 9 turnos, 0 entrada recusada. Deslize do assistente, sem efeito no dado: antes da B4 a conferência de CPF na página foi enviada junto com a B4, sem esperar o resultado; ela deu CPF (o título da conversa da B2 na lista lateral), e a B4 saiu forte, "nenhum dos dois", o que mostra que o histórico da conversa não tinha CPF. S3 (critérios 13 a 21), 09/12/2026, etapa 4 com o sim do autor; uma conversa nova por pergunta. O MCP `playwright` só aceita arquivo dentro do projeto: o PDF sintético e o `nota.txt` foram copiados do scratchpad para `.playwright-mcp/` (no `.gitignore`) e saem no fim com a saída do Playwright. (13) Igor: I1 forte, "nenhum dos dois", 54 + 1.670 = 1.724, US$ 0,033616, 27,1 s, barra 1724 / 6000 (28%), abaixo de 80%; I2 simples 9 + 715 = 724, US$ 0,001075, 3,5 s. (14) Carla: C1 com `contrato-sintetico.pdf` (texto: "Contrato entre Empresa Ficticia Alfa Ltda, CNPJ 11.222.333/0001-44, e Servicos Exemplo Beta SA."), rota de número, "havia CNPJ no anexo", `local-qwen`, 90 + 180 = 270, US$ 0,00, 12,1 s. (15) C2 forte 53 + 994 = 1.047, US$ 0,020092, 15,5 s, barra 1047 / 1500 (69%); C2 reserva ("... cláusula de confidencialidade de contrato.") forte 50 + 1.215 = 1.265, US$ 0,0245, 17,0 s, barra 2312 / 1500 (154%), em vermelho (`ant-progress-status-exception`) com "Você atingiu 100% do seu limite mensal na rota forte. Peça aumento ao gestor do seu setor."; `GET /api/conta` `estado` "bloqueio", `percentual` 154. A palavra "bloqueado" não aparece escrita na barra: o estado se lê pela cor e pela frase (AD-035); fica para o autor dizer se basta. (16) C3: a frase de 100%, sem turno novo, a pergunta voltou ao campo. Correção do passe: a recusa criou a conversa 14, vazia, e a C4 foi enviada nela, sem abrir conversa própria (achado 3 do `review.md`). (17) C4 simples 7 + 641 = 648, US$ 0,000963, 3,8 s; a barra seguiu em 2312. (18) Diego: D1 número, "havia CPF na mensagem", 65 + 462 = 527, US$ 0,00, 30,7 s; D2 simples 10 + 840 = 850, US$ 0,001263, 5,1 s; barra "Seu gestor ainda não definiu o seu limite." nas duas. (19) D3: "Seu gestor ainda não definiu o seu limite.", sem turno; a recusa deixou a conversa 17 vazia (correção do passe, achado 3). (20) D4: `nota.txt` recusado com "Só aceito PDF de texto. Este arquivo não pôde ser lido.", sem turno; a lista seguiu com 2 conversas, e a conversa 18 ficou vazia (correção do passe, achado 3). Nenhuma tela mostra conversa sem turno, e nenhum número muda. (21) "Conversas da equipe" do Igor: Carla com 4 conversas e Diego com 2, a do anexo aberta com o turno inteiro; nenhuma do Financeiro. Fim da etapa, "Uso" do administrador: 19.390 tokens, US$ 0,233138, abaixo de US$ 1,00, número 4, simples 6, forte 7; registros: total 20, turno 17, bloqueado por limite 2, anexo recusado 1, entrada recusada 0. S4 (critérios 22 a 32), 09/12/2026, etapa 5 com o sim do autor; nenhuma pergunta enviada. (22) Gasto real do Bruno 5.405 → 5.405 / 0,88 = 6.142 → limite 6.200, salvo pela Helena em "Limites": 5405 / 6200 (87%), "acima de 80%", gasto igual, nenhum turno novo; Financeiro distribuído 34.200, reserva 5.800. (23) Chat do Bruno: "Aviso: você atingiu 80% do seu limite mensal na rota forte."; `GET /api/conta` `estado` "aviso" (não "bloqueio"), então a forte segue aberta; inferido do estado, sem pergunta enviada, porque o plano não deixa o Bruno perguntar na forte depois da preparação. (24) Início da Helena: Bruno em "Passaram de 80%" (5405 / 6200, 87%, "acima de 80%"), "Ninguém está bloqueado.", o grupo "Sem limite definido" não aparece. (25) Início do Igor: Carla em "Bloqueados" (2312 / 1500, 154%, "bloqueado"), Diego em "Sem limite definido". (26) "Uso" do administrador: empresa 19.390 tokens, número 4, simples 6, forte 7; Financeiro 12.335 e Jurídico 7.055; RH 0 tokens, US$ 0,00 e "nenhum uso neste mês". (27) "Indicadores": "Pessoas ativas no mês" 6 de 7, meta atingida; "Custo por pessoa no mês" US$ 0,089742, Bruno, a mais cara de "Uso"; Proteção "0 de 4 respondidos fora", 4 = turnos da rota de número. (28) Pessoa a pessoa, como ela (barra do chat, Início, "Registros"), como o gestor ("Uso", "Limites", Início, "Registros" do setor) e como o administrador ("Uso", "Registros"), tudo igual: Ana 1906 / 20000 (9%), 3.401 tokens (145 + 3.256), US$ 0,038201, turnos 1/1/1 (número/simples/forte); Bruno 5405 / 6200 (87%), 7.007 (1.297 + 5.710), US$ 0,089742, 1/1/2; Helena 1168 / 8000 (14%), 1.927 (60 + 1.867), US$ 0,023686, 0/1/1; Igor 1724 / 6000 (28%), 2.448 (63 + 2.385), US$ 0,034691, 0/1/1; Carla 2312 / 1500 (154%), 3.230 (200 + 3.030), US$ 0,045555, 1/1/2, mais 1 bloqueado por limite; Diego sem limite (gasto 0), 1.377 (75 + 1.302), US$ 0,001263, 1/1/0, mais 1 bloqueado por limite e 1 anexo recusado; Lúcia 0. (29) Setores somam as pessoas (12.335 e US$ 0,151629; 7.055 e US$ 0,081509; 0), a empresa soma os setores (19.390, US$ 0,233138), e o custo por modelo soma US$ 0,233138 (`cheap-gemini` 4.522 tokens, US$ 0,00671; `local-qwen` 2.353, US$ 0,00; `strong-gemini` 12.515, US$ 0,226428). (30) "Registros" do administrador: turno 17 = turnos da empresa em "Uso", bloqueado por limite 2 (Carla 1, Diego 1), anexo recusado 1, entrada recusada 0. (31) `docker compose stop switch`, sem `-wal` nem `-shm`; `data/switch.db` copiado para `WorkSpace/_backup-chat-switch/switch-preparado-2026-12-09.db`, 131072 bytes, SHA-256 igual ao do original; `docker compose start switch`, 200. Custo total das perguntas pagas: US$ 0,233138 (13 pagas: 6 simples e 7 fortes; as 4 de número sem custo; as 2 recusadas e o anexo recusado não chamaram modelo). Tempo de resposta por rota, do Enter à linha de tokens: número 12,1 a 30,7 s (A2 cerca de 38 s, com a folga da ferramenta); simples 3,5 a 5,1 s; forte 15,5 a 34,0 s; a rota aparece entre 0,14 e 0,27 s. Real: não aparece (`cotacao` nula). (32) Nenhuma tela mostrou número diferente de outra que lê o mesmo estado, e nenhum critério deixou de fechar por defeito do produto. Para o autor decidir: a barra do chat da Carla não escreve a palavra "bloqueado" (critério 15); o Início, "Uso" e "Limites" escrevem.
**Review:** sent at aa69ace
**Fix pass:** done - 09/12/2026, Opus 5.5, sobre o `review.md` (veredito "pronto, com um ponto para o autor decidir"). Corrigido só no registro, sem tocar no banco: (2) a C2 reserva passa a 50 + 1.215 = 1.265 na linha **Build:**; (3) as partes (16), (19) e (20) passam a dizer que as recusas da C3, do D3 e do D4 deixaram as conversas 14, 17 e 18 sem turno e que a C4 foi na 14; (4) `python -m pytest` depois da S4: 643 passed em 185 s, rodado pelo construtor e de novo pelo revisor; (5) apagados `.playwright-mcp/` inteiro (119 snapshots, o log, o PDF sintético e o `nota.txt`) e, no scratchpad, os anexos, o `rotas.py` e o `-shm`/`-wal` que a cópia descartável do revisor deixou. Não mudou: (1) o critério 15 (a barra do chat da Carla não escreve "bloqueado") é decisão do autor, registrada no item 74 do STATE pelo critério 32; o construtor não parou no build, o que o critério 32 pedia, e isso fica dito aqui; (6) a falta de teste para a soma do custo por modelo e para a empresa com mais de um setor com uso é código, fora desta rodada, anotada no item 74; (7) a data da AD-056 ("10 ou 11/12") fica, e o **Settled mid-build:** já diz que rodou em 09/12.

## Problem

A banca de 15/12/2026 espera ver colaborador, gestor e administrador "cada um no seu estado de uso e de limite" (`.prd/chat-corporativo-com-switch.md:23`), e o PRD manda que esses estados saiam de uso de verdade do chat novo, no mês da banca: turnos das três rotas, uso nos dois setores que têm colaboradores, uma pessoa acima de 80% do limite, uma bloqueada, uma sem limite definido e um setor sem uso, sem nenhum número da página de uso digitado à mão (`:68`).

Hoje o banco da demo não está nesse estado, e ninguém sabe ao certo em que estado está. Pelo `.specs/STATE.md` (item 28), o `data/switch.db` guarda o que sobrou do primeiro uso com modelos de verdade, em 04/12: o teto do Jurídico em 12000, a Carla com limite de 1500 e bloqueada, cinco perguntas pagas, e antes disso eventos da V1 que não têm conversa (AD-022: "o uso de dezembro no banco só tem rota forte"). O arquivo foi modificado pela última vez em 07/12/2026 às 21:15 (`stat`), depois do que o STATE descreve. Nenhuma pessoa está acima de 80%, o Financeiro não tem uso do chat novo, e a meta "seis das sete pessoas ativas" do painel não tem como estar atingida. Quem paga é o autor: sem a preparação, o "Worked if" do PRD não acontece na banca, e a tag de 12/12 fecha a última chance de corrigir um defeito que só o uso com modelo de verdade mostra.

A evidência que a fonte dá: item 28 do STATE (cinco perguntas pagas, US$ 0,041804; rota de número em 140,7 s com o modelo frio, 9,0 s depois da AD do modelo quente no item 29) e item 68 (as telas bateram entre si com banco descartável e gateway falso; "Sem verificar: modelo de verdade, o 'Uso de preparação' (PRD:68), anexo de PDF de verdade").

Quando isto fecha: o autor abre a demo em 15/12 e cada perfil mostra o seu estado, com todos os números vindos de perguntas feitas pela tela do chat novo em dezembro de 2026, e as telas que leem o mesmo estado mostram os mesmos números.

## Shape

Nada é construído: a preparação reusa o produto como está no `main`, usado pela tela, e o Compose da AD-003. As regras que mudam o resultado (rota, limite, bloqueio, percentual, soma por pessoa, setor e empresa) já moram no pacote `switch`, onde o `python -m pytest` alcança (643 testes); esta rodada não acrescenta regra, só dado.

1. O autor dá o sim da etapa 1 -> o assistente para o serviço `switch`, move `data/switch.db` para fora do repositório e sobe o Compose de novo (door 1)
2. `switch.store.Store.init` (exists) - cria o banco novo com os três setores e as oito pessoas do elenco, sem teto e sem limite (AD-009), e a senha de `SWITCH_DEMO_PASSWORD` é gravada na subida
3. Browser em `http://localhost:8000` (Playwright) -> `web/` (exists) -> `switch.api` (exists) - o administrador define os tetos e cada gestor os limites pela tela "Limites" (door 3)
4. Pergunta digitada no chat -> `switch.api` (exists) -> `switch.router.decide` (exists) escolhe a rota -> `switch.limits.forte_block` (exists) recusa a rota forte sem limite ou a 100%
5. `switch.gateway.LiteLLMGateway` (exists) -> LiteLLM -> `local-qwen` no Ollama, sem custo, ou `cheap-gemini` e `strong-gemini`, pagos (door 2)
6. `switch.store.Store.add_turn` (exists) grava o evento sem texto e o turno com texto na mesma transação; a recusa grava só o evento `blocked_by_limit`, por `switch.store.Store.add_event` (exists)
7. A Helena baixa o limite do Bruno em "Limites" -> `switch.api` (exists) - o gasto real dele fica entre 80% e 99% (door 3)
8. out: `switch.usage.report` (exists) alimenta `GET /api/uso`, `/api/inicio`, `/api/indicadores` e `/api/registros`; `switch.conversa.account_view` (exists) alimenta `/api/conta`; as telas Uso, Início, Limites, Registros, Indicadores, "Conversas da equipe" e a barra do chat desenham o que essas rotas devolvem
9. O assistente para o `switch` e copia o banco preparado para fora do repositório (door 3)

```mermaid
flowchart TD
    A["1. Sim da etapa 1: guardar o banco de hoje (door 1)"] --> B["2. switch.store.Store.init (exists): banco novo, 8 pessoas, sem teto e sem limite"]
    B --> C["3. web/ (exists) e switch.api (exists): tetos e limites pela tela Limites (door 3)"]
    C --> D["4. switch.api (exists), switch.router.decide (exists) e switch.limits.forte_block (exists): pergunta pelo chat"]
    D -->|"rota de número, simples ou forte"| E["5. switch.gateway.LiteLLMGateway (exists): local-qwen sem custo, cheap-gemini e strong-gemini pagos (door 2)"]
    D -->|"sem limite ou a 100%"| F["6. switch.store.Store.add_event (exists): blocked_by_limit, sem turno"]
    E --> G["6. switch.store.Store.add_turn (exists): evento e turno"]
    G --> H["7. switch.api (exists): Helena ajusta o limite do Bruno (door 3)"]
    F --> H
    H --> I["8. switch.usage.report (exists) e switch.conversa.account_view (exists): as telas leem o mesmo estado"]
    I --> J["9. Cópia do banco preparado fora do repositório (door 3)"]
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | nada muda de sentido; "banco da demo" passa a ser o criado nesta rodada (AD-056), e o de 04/12 vira cópia de arquivo |
| stored data | o `data/switch.db` de hoje sai inteiro para `WorkSpace/_backup-chat-switch/`; o novo nasce pela semente, sem migração e sem cópia de linha entre os dois |
| readers | Uso, Início, Limites, Registros, Indicadores, "Conversas da equipe", a barra do chat e o HTML da V1 (`/uso`, `/registros`) passam a ler só o que o chat novo gravou em 2026-12 (critérios 13 a 31; a V1 fica em Out of scope) |

```mermaid
erDiagram
    sectors ||--o{ users : "tem"
    users ||--o{ conversations : "abre"
    conversations ||--o{ turns : "guarda"
    turns ||--|| usage_events : "aponta para"
    users ||--o{ usage_events : "gera"
    sectors ||--o{ usage_events : "recebe"
    users ||--o{ sessions : "entra por"
```

New: nothing - nenhuma entidade nem relação nova; só linhas, escritas pelo próprio produto. One-way constraints: nenhuma coluna muda.

```mermaid
stateDiagram-v2
    [*] --> SemLimite : banco novo (AD-009)
    SemLimite --> EmDia : gestor define o limite em Limites
    EmDia --> Acima80 : gasto na rota forte chega a 80% do limite
    EmDia --> Acima80 : gestor baixa o limite (Bruno, etapa 5)
    Acima80 --> Bloqueada : gasto na rota forte chega a 100%
    EmDia --> Bloqueada : uma resposta leva o gasto a 100% (Carla)
    SemLimite --> SemLimite : rota de número e simples respondem, forte recusa (Diego)
```

## Surface

None - nothing consumed outside. Nenhuma rota é criada nem muda de assinatura.

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Trocar o banco da demo | Com o serviço `switch` parado e sem `switch.db-wal` nem `switch.db-shm` em `data/`: mover `data/switch.db` para `C:\Users\Yang Oliveira\WorkSpace\_backup-chat-switch\switch-antes-da-preparacao-<AAAA-MM-DD>.db`; conferir o tamanho da cópia contra o `stat` de antes (86016 bytes em 09/12); só então `docker compose up -d --build` no `main`. Pede o sim da etapa 1 | Manter o banco de hoje: mostra eventos da V1 que não vieram do chat novo, e o que mudou no arquivo até 07/12 não está escrito. Voltar à cópia de antes de 04/12: só uso da V1, dezembro só com rota forte. Apagar o arquivo: não tem volta |
| 2. Pergunta a modelo pago | Só as perguntas do roteiro (critérios 8 a 12), cada uma passada antes por `switch.router.decide` fora do banco; teto de US$ 1,00 lido em `company.cost_label` de `GET /api/uso` do administrador ao fim de cada etapa; acima disso a execução para e pergunta | Sem teto: uma resposta longa repetida não tem freio. Gateway falso: não é "de verdade" (PRD:68) |
| 3. Escrita no dado da demo | Um sim do autor por etapa, cada etapa apresentada antes com a lista do que escreve: (1) guardar o banco e subir o novo; (2) tetos e limites; (3) perguntas do Financeiro; (4) perguntas do Jurídico; (5) ajuste do limite do Bruno e cópia final para `...\_backup-chat-switch\switch-preparado-<AAAA-MM-DD>.db`. O que não está na lista da etapa volta a ser perguntado. Restaurar uma cópia é escrita e pede um sim próprio | Um sim por escrita: umas trinta idas e voltas, a preparação não cabe em 10 e 11/12. Um sim só para tudo: o autor perde o ponto de parada entre os setores |

- Nothing else in this change is hard to reverse

## Criteria

### S1: O banco novo de pé, com tetos e limites definidos pela tela (P1)

Etapas 1 e 2: o autor entra na demo e vê o elenco sem uso, com os tetos e limites da preparação.

**Acceptance Criteria**

1. WHEN o autor dá o sim da etapa 1 THEN the system SHALL ter o `data/switch.db` de antes copiado inteiro em `WorkSpace/_backup-chat-switch/switch-antes-da-preparacao-<data>.db`, com o mesmo tamanho do `stat` tirado antes de mover, antes de o Compose subir
2. WHEN o Compose sobe sem `data/switch.db` THEN the system SHALL criar o banco com 3 setores e 8 pessoas, e `GET /api/uso` do administrador SHALL devolver `company.tokens` 0 e `notice` "nenhum uso neste mês" nos três setores
   - Financeiro, Jurídico e RH com `monthly_cap_tokens` nulo; as sete pessoas com chat com `monthly_limit_tokens` nulo; `GET /api/registros` com `summary.total` 0 e `empty` verdadeiro
3. WHEN o autor digita a senha da demo na janela do browser e o assistente usa "Trocar de pessoa" THEN the system SHALL abrir cada uma das oito pessoas na tela inicial do perfil dela, sem o assistente ler `SWITCH_DEMO_PASSWORD` nem o `.env`
4. WHEN o administrador salva o teto de cada setor em "Limites" THEN the system SHALL mostrar o teto 40.000 no Financeiro, 12.000 no Jurídico e 10.000 no RH
5. WHEN a Helena salva em "Limites" o limite dela (8.000), o da Ana (20.000) e o do Bruno (8.000) THEN the system SHALL mostrar distribuído 36.000 e reserva 4.000 no Financeiro
6. WHEN o Igor salva em "Limites" o limite dele (6.000) e o da Carla (1.500) e deixa o do Diego vazio THEN the system SHALL mostrar distribuído 7.500 e reserva 4.500 no Jurídico, e o Diego como "sem limite"
7. WHILE o RH tem teto e nenhum limite THEN the system SHALL mostrar a Lúcia em "Sem limite definido" no Início dela e o RH com distribuído 0 e reserva 10.000

### S2: O Financeiro usa as três rotas (P1)

Etapa 3: Ana, Bruno e Helena perguntam pelo chat e as telas do Financeiro mostram o uso.

**Acceptance Criteria**

8. WHEN uma pergunta do roteiro vai ser enviada THEN the system SHALL já ter a rota dela conferida por `switch.router.decide`, fora do banco, igual à rota que o roteiro espera
   - "O que é uma nota de débito?" → simples; a mesma pergunta com um CNPJ formatado → número; "Compare ..." → forte; texto sem palavra-chave e com mais de 200 caracteres → forte
9. WHEN a Ana envia três perguntas, uma de cada rota (simples, número com CNPJ fictício na mensagem, forte) THEN the system SHALL mostrar em cada turno a rota, o motivo ("pedido curto e direto", "havia CNPJ na mensagem", "nenhum dos dois"), o modelo, os tokens de entrada e de saída e o custo, e no Início dela os turnos por rota 1, 1 e 1
10. WHEN o Bruno envia uma pergunta simples, uma de número com CPF fictício na mensagem e duas da rota forte THEN the system SHALL mostrar na barra do chat dele o gasto da rota forte contra 8.000, e o gasto SHALL ser a soma dos tokens dos dois turnos da rota forte
    - os turnos de número e simples não movem o gasto: depois deles a barra segue em 0 / 8.000
11. WHEN a Helena envia uma pergunta da rota forte e uma simples THEN the system SHALL mostrar no Início dela os turnos por rota 0, 1 e 1 e o Financeiro com os três nomes em "Uso"
12. IF o custo em `company.cost_label` de "Uso" do administrador passa de US$ 1,00 ao fim de uma etapa THEN the system SHALL não receber mais nenhuma pergunta até o autor decidir

### S3: O Jurídico mostra a bloqueada e a sem limite (P1)

Etapa 4: Igor, Carla e Diego perguntam; a Carla bloqueia e o Diego é recusado na rota forte.

**Acceptance Criteria**

13. WHEN o Igor envia uma pergunta da rota forte e uma simples THEN the system SHALL mostrar o gasto dele abaixo de 80% de 6.000
14. WHEN a Carla anexa um PDF de texto sintético com um CNPJ fictício formatado e pergunta sobre ele THEN the system SHALL responder pela rota de número, com o motivo "havia CNPJ no anexo", o modelo `local-qwen` e custo US$ 0,00
15. WHEN a Carla envia perguntas da rota forte até o gasto chegar a 1.500 (uma, e no máximo três) THEN the system SHALL mostrar na barra dela o estado "bloqueado" e o percentual de 100% ou mais
16. WHILE a Carla está a 100% ou mais, WHEN ela envia outra pergunta da rota forte THEN the system SHALL responder "Você atingiu 100% do seu limite mensal na rota forte. Peça aumento ao gestor do seu setor.", sem turno novo na conversa, e gravar um registro "bloqueado por limite" sem texto
17. WHILE a Carla está bloqueada, WHEN ela envia uma pergunta simples THEN the system SHALL responder pela rota simples, e o gasto dela na rota forte SHALL ficar igual
18. WHEN o Diego envia uma pergunta de número com CPF fictício e uma simples THEN the system SHALL responder as duas, e a barra dele SHALL mostrar "Seu gestor ainda não definiu o seu limite."
19. WHEN o Diego envia uma pergunta da rota forte THEN the system SHALL responder "Seu gestor ainda não definiu o seu limite.", sem turno novo, e gravar um registro "bloqueado por limite"
20. WHEN o Diego anexa um arquivo que não é PDF de texto THEN the system SHALL mostrar "Só aceito PDF de texto. Este arquivo não pôde ser lido." e gravar um registro "anexo recusado", sem turno
21. WHEN o Igor abre "Conversas da equipe" THEN the system SHALL listar as conversas da Carla e do Diego com os turnos gravados, e nenhuma do Financeiro

### S4: Os seis estados do PRD:68 à vista, e as telas batendo entre si (P1)

Etapa 5: a Helena ajusta o limite do Bruno, tudo é conferido nas três visões e o banco preparado é copiado.

**Acceptance Criteria**

22. WHEN a Helena salva em "Limites" um limite novo para o Bruno, calculado do gasto real dele (o gasto dividido por 0,88, arredondado para cima na centena) THEN the system SHALL mostrar o Bruno com percentual entre 80 e 99 e o estado "acima de 80%", sem nenhum turno novo e sem mudar `spent_strong_tokens`
    - gasto 2.140 → limite 2.500 → 85%; se o percentual sair fora de 80 a 99, o limite é corrigido antes de seguir
23. WHEN o Bruno abre o chat THEN the system SHALL mostrar "Aviso: você atingiu 80% do seu limite mensal na rota forte." e a rota forte SHALL continuar respondendo a ele
24. WHEN a Helena abre o Início THEN the system SHALL mostrar o Bruno em "acima de 80%", ninguém em "Bloqueados" e ninguém em "Sem limite definido"
25. WHEN o Igor abre o Início THEN the system SHALL mostrar a Carla em "Bloqueados" e o Diego em "Sem limite definido"
26. WHEN o administrador abre "Uso" THEN the system SHALL mostrar turnos das três rotas no total da empresa, uso no Financeiro e no Jurídico, e o RH com zero e "nenhum uso neste mês"
27. WHEN o administrador abre "Indicadores" THEN the system SHALL mostrar "Pessoas ativas no mês" com "6 de 7" e "meta atingida", "Custo por pessoa no mês" com o custo da pessoa mais cara de "Uso", e a Proteção com "0 de N respondidos fora", N igual aos turnos da rota de número
28. The system SHALL mostrar, para cada uma das seis pessoas com uso, os mesmos números nas telas que a leem: gasto na rota forte, limite e percentual na barra do chat (`GET /api/conta`), no Início, em "Uso" e em "Limites"; tokens e custo do mês na barra, no Início e em "Uso"; turnos por rota no Início, em "Uso" e na contagem dos registros dela em "Registros"
    - conferido pessoa a pessoa, entrando como ela, como o gestor do setor e como o administrador
29. The system SHALL mostrar em "Uso" do administrador o total de cada setor igual à soma das pessoas dele, o total da empresa igual à soma dos setores, e a soma do custo por modelo igual ao custo da empresa
30. The system SHALL mostrar em "Registros" do administrador `summary.turn` igual ao total de turnos da empresa em "Uso", 2 em "Bloqueados por limite" (um da Carla, um do Diego), 1 em "anexo recusado" e 0 em "entrada recusada"
31. WHEN a conferência termina THEN the system SHALL ter o banco preparado copiado, com o `switch` parado, em `WorkSpace/_backup-chat-switch/switch-preparado-<data>.db`, e a linha `**Build:**` deste plano SHALL trazer, por pessoa, o gasto, o limite, o percentual, os turnos por rota e o custo lidos na tela, o custo total e o tempo de resposta por rota
32. IF uma tela mostra um número diferente de outra que lê o mesmo estado, ou um critério acima não fecha por defeito do produto THEN the system SHALL ficar como está: a execução para, o achado vai para a linha `**Build:**` e para o STATE, e a correção vira uma rodada própria antes da tag

## Out of scope

| Excluded | Why |
| --- | --- |
| Qualquer mudança em `switch/`, `web/`, `tests/`, `docker-compose.yml` ou `litellm/` | Decisão (5): o levantamento não achou nada que precise mudar. Defeito achado no uso vira rodada própria com revisor (critério 32) |
| Inserir, alterar ou apagar linha do banco por SQL ou script | PRD:68 e PRD:100: nenhum número digitado à mão. Toda linha nasce do produto, pela tela |
| "Entrada recusada" no registro | Pela tela não se chega a ela: o menu não oferece o que não é do perfil. O critério 30 confere que ficou em zero |
| Bônus da pessoa e teto do mês | Um bônus desbloquearia a Carla. Ficam como gesto para o autor fazer ao vivo, se quiser |
| Cadastro e desativação de pessoa na preparação | Mudaria o total de "6 de 7" do painel. O elenco fica o da semente |
| Mexer no `.env` e na cotação | Resposta do autor: "Como estiver no .env". A execução só registra se o real aparece e com qual cotação |
| O HTML da V1 (`/uso`, `/registros`) e o chat da V1 (`/v1/chat/completions`) | Não são o chat novo. Nenhuma pergunta passa por eles, e a conferência não os abre |
| A tag `v1.0`, os ensaios de 13 e 14/12 e a apresentação | Atos próprios, cada um com o sim do autor. O banco não entra na tag |
| Limites em escala realista, com PDF longo | Resposta do autor: "Os valores propostos". A medição do projeto não passou por PDF longo (PRD:19) |
| Firefox, WebKit, leitor de tela e 390 px | A demonstração é em tela larga, no Chromium; seguem "sem verificar", como no item 68 do STATE |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Qual banco é a base da demo | Banco novo, só com o elenco; o de hoje vai inteiro para `WorkSpace/_backup-chat-switch/` | Resposta do autor em 09/12/2026: "Banco novo, só o elenco (Recomendado)". Tudo o que a banca vê sai do chat novo, em dezembro, e o estado é conhecido sem abrir o arquivo | y |
| Quem fica em cada estado | Carla bloqueada; Bruno acima de 80%; Diego sem limite definido, com número e simples e uma tentativa na forte recusada; Ana, Helena e Igor em dia; RH da Lúcia sem uso | Resposta do autor: "Carla, Bruno, Diego, RH (Recomendado)". Um alerta para cada gestor ver no Início; seis de sete ativas | y |
| Como se chega à faixa de 80% a 99% | O Bruno usa a rota forte com 8.000 de limite; depois a Helena baixa o limite dele em "Limites" | Resposta do autor: "Gestor ajusta o limite depois (Recomendado)". O total de tokens de uma resposta não se controla; o uso é real e o limite é sempre um número do gestor | y |
| RH com ou sem teto | Com teto (10.000) e nenhum limite distribuído | Resposta do autor: "Com teto, sem limites". A Lúcia aparece sem limite definido, além do Diego | y |
| Quem opera a tela | O assistente (Opus 5.5) no browser pelo MCP `playwright`, em `http://localhost:8000`, trocando de pessoa pelo atalho do elenco | Resposta do autor: "Assistente no browser (Recomendado)" | y |
| Teto em dólar | US$ 1,00 para a preparação inteira; estimativa de 8 turnos na forte e 6 na simples, perto de US$ 0,15 | Resposta do autor: "US$ 1,00 (Recomendado)". Em 04/12, cinco perguntas pagas custaram US$ 0,041804 | y |
| Quando | Em 10 ou 11/12/2026, antes da tag | Resposta do autor: "Antes da tag, em 10 ou 11/12 (Recomendado)". Um defeito achado ainda pode ser corrigido; depois de 12/12 nada entra | y |
| Como o estado se mantém até 15/12 | A Ana é a pessoa da demonstração ao vivo, com 20.000 de limite; depois da preparação ninguém pergunta na rota forte como Bruno, Carla ou Diego; o banco preparado é copiado para fora do repositório | Resposta do autor: "Ana com folga, mais uma cópia (Recomendado)". Restaurar a cópia pede um sim próprio | y |
| O que vale como "cada escrita" | Um sim por etapa, cinco etapas, cada uma com a lista do que escreve | Resposta do autor: "Um sim por etapa (Recomendado)" | y |
| Tetos e limites | Financeiro 40.000 (Helena 8.000, Ana 20.000, Bruno 8.000 e depois ajustado); Jurídico 12.000 (Igor 6.000, Carla 1.500, Diego sem limite); RH 10.000 | Resposta do autor: "Os valores propostos (Recomendado)". Escala de demonstração, dita na apresentação | y |
| Anexos | Um PDF de texto sintético com CNPJ fictício (Carla) e um arquivo recusado (Diego), uma vez cada | Resposta do autor: "Os dois, uma vez cada (Recomendado)". Custo zero; fecha o "anexo de PDF de verdade" do item 68 | y |
| Cotação do dólar | A preparação não mexe no `.env`; registra se o real aparece e com qual cotação | Resposta do autor: "Como estiver no .env (Recomendado)" | y |
| A senha da demo | O autor digita a senha uma vez na janela do browser aberta pelo Playwright; o assistente segue por "Trocar de pessoa" e não lê `SWITCH_DEMO_PASSWORD` nem o `.env` | CLAUDE.md: segredo não entra no chat. `SWITCH_DEMO=1` é o padrão do Compose Apresentada ao autor como suposição aberta antes da aprovação; ele aprovou o plano com ela ("concordo, aprovo") | y |
| Entrar e trocar de pessoa gravam em `sessions` | Contam dentro do sim da etapa em curso; depois da preparação, entrar na demo para conferir ou ensaiar não pede um sim, porque nenhuma tela lê `sessions` | Sem isso nem a conferência do revisor poderia abrir a tela. O dado da demo são setores, pessoas, eventos, conversas e bônus Apresentada ao autor como suposição aberta antes da aprovação; ele aprovou o plano com ela ("concordo, aprovo") | y |
| O texto das perguntas | O roteiro abaixo dos critérios fixa a rota de cada pergunta; o construtor pode trocar as palavras mantendo a rota conferida por `decide` e o dado sintético | A rota é regra testada; a redação não muda o que a banca vê nos números Apresentada ao autor como suposição aberta antes da aprovação; ele aprovou o plano com ela ("concordo, aprovo") | y |
| O PDF sintético e o arquivo recusado | Gerados no scratchpad da sessão de execução, fora do repositório, e apagados no fim | Nada novo entra no git; `tests/pdf_bytes.py` mostra como a suíte monta um PDF de texto Apresentada ao autor como suposição aberta antes da aprovação; ele aprovou o plano com ela ("concordo, aprovo") | y |
| A imagem do `switch` | `docker compose up -d --build` no `main` do dia; correção que entre depois, antes da tag, reconstrói a imagem e mantém o banco | Nenhuma correção prevista muda o esquema; o banco não entra na tag Apresentada ao autor como suposição aberta antes da aprovação; ele aprovou o plano com ela ("concordo, aprovo") | y |
| A revisão desta rodada | O revisor (subagente novo do Opus 5.5) confere os critérios só lendo: entra como cada pessoa pelo atalho e abre só as telas do perfil dela, sem enviar pergunta nem salvar nada | Um `GET` de outro perfil grava "entrada recusada" (`switch/api.py:669`, e os outros `access_denied` do arquivo), e o critério 30 pede zero Apresentada ao autor como suposição aberta antes da aprovação; ele aprovou o plano com ela ("concordo, aprovo") | y |

**Roteiro** (dado sintético; CPF `111.222.333-44` e CNPJ `11.222.333/0001-44` são fictícios). Cada pergunta abre uma conversa nova, menos a B4: um CPF ou CNPJ num turno anterior levaria o resto da conversa para a rota de número. As 17 perguntas de texto foram passadas por `decide` em 09/12/2026 e deram a rota da tabela:

| # | Pessoa | Pergunta | Rota esperada |
| --- | --- | --- | --- |
| A1 | Ana | "O que é uma nota de débito?" | simples |
| A2 | Ana | "O fornecedor de CNPJ 11.222.333/0001-44 tem duas faturas em aberto. Como registro a cobrança?" | número |
| A3 | Ana | "Compare pagar à vista com 2% de desconto e pagar em 30 dias sem desconto numa compra de R$ 50.000." | forte |
| B1 | Bruno | "Qual a diferença entre regime de caixa e de competência?" | simples |
| B2 | Bruno | "O cliente de CPF 111.222.333-44 pediu segunda via do boleto. Qual o passo a passo?" | número |
| B3 | Bruno | "Faça uma análise dos riscos de alongar o prazo de pagamento a fornecedores de 30 para 60 dias." | forte |
| B4 | Bruno | na mesma conversa de B3: "Escreva um plano detalhado para negociar esse prazo com os três maiores fornecedores." | forte |
| H1 | Helena | "Escreva um relatório curto com os pontos de atenção de um fechamento mensal." | forte |
| H2 | Helena | "O que é conciliação bancária?" | simples |
| I1 | Igor | "Analise os riscos de uma cláusula de exclusividade de cinco anos num contrato de fornecimento." | forte |
| I2 | Igor | "O que é foro de eleição?" | simples |
| C1 | Carla | com o PDF sintético anexado: "Quem são as partes deste documento?" | número |
| C2 | Carla | "Reescreva em linguagem simples uma cláusula de multa por rescisão antecipada de contrato." (repetir com outra cláusula até 1.500, no máximo três) | forte |
| C3 | Carla | "Compare multa compensatória e multa moratória." | forte, recusada |
| C4 | Carla | "O que é aditivo?" | simples |
| D1 | Diego | "O cliente de CPF 111.222.333-44 pediu cópia da procuração. O que confiro antes de enviar?" | número |
| D2 | Diego | "O que é uma notificação extrajudicial?" | simples |
| D3 | Diego | "Compare notificação extrajudicial e interpelação judicial." | forte, recusada |
| D4 | Diego | anexa um arquivo `.txt` | anexo recusado |

**Open questions:** none - all resolved or logged above.

## Differences from the source

None - nenhuma captura, frame ou site veio com o pedido; a fonte é o PRD:68, e a preparação faz o que ele diz.

## Sources

- `.prd/chat-corporativo-com-switch.md:68` - binding - o que tem de existir antes da banca, e que nada é digitado à mão; `:23` o "Worked if"; `:11` as datas; `:40` a meta de seis de sete pessoas ativas; `:100` "todo token mostrado foi realmente gasto"
- `.specs/features/uso-de-preparacao/request.md` - binding - o pedido do autor, com as cinco decisões e o que a sessão do plano não faz
- `.specs/STATE.md` - binding - AD-003 (Compose local), AD-004 (Fable 5.2 só no plano), AD-009 (teto e limite nascem nulos; o bloqueio grava `blocked_by_limit`), AD-014 (só a rota forte gasta o limite), AD-034 e AD-035 (turno e conta), AD-040 (commit e push), AD-047 (a preparação perto da tag), AD-056 (as decisões desta rodada); itens 28, 29, 68, 69 e 70 da "Próxima sessão"
- Levantamento de 09/12/2026, lido no código sem abrir o banco - `switch/store.py:57` (semente), `:778` (`add_turn`), `:501` (`account`); `switch/router.py:35` (`decide`); `switch/limits.py:100` (`forte_block`); `switch/api.py:299` (turno e bloqueio), `:457` e `:509` (teto e limite); `switch/usage.py:206` (`report`); `switch/inicio.py:49` (grupos do gestor); `switch/indicators.py:285` (pessoas ativas) e `:330` (proteção); `switch/conversa.py:78` (`account_view`)
- Rodado em 09/12/2026 - `python -m pytest`: 643 passando; `data/switch.db` só por `stat`, igual antes e depois (86016 bytes, modificado em 2026-12-07 21:15:13)
