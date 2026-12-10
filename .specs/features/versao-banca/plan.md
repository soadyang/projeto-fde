# Versão da banca

**Approved**: 2026-12-09 - user: "plano aprovado, tudo salvo? preciso do prompt para a sessão do Opus"
**Settled mid-build:** 10/12/2026, cotação (critério 9): o autor indicou a fonte, "https://br.investing.com/currencies/usd-brl"; o valor lido nessa página foi 5,6696, fechamento de 09/12/2026. Valor único em todo documento e no `.env`: R$ 5,6696 por dólar, USD/BRL de fechamento em 09/12/2026, Investing.com. 10/12/2026, S5 (critério 33): à pergunta para gravar `SWITCH_USD_BRL=5.6696` no `.env` e recriar só o `switch` no Compose, o autor respondeu "Sim, pode fazer (Recomendado)". 10/12/2026, depois do passe de correção: à pergunta para reconstruir a imagem do Compose com o front atual, o autor respondeu "sim, pode reconstruir a imagem do Compose".
**Review:** sent at 2c0c410
**Fix pass:** done - CHANGELOG com o que S5 a S12 mudaram (achado 1); item 81 no STATE (achado 2); em `docs/02`, as linhas do ponto de empate da escolha do autor e da rota simples e a da passagem 2 por rota (achado 3); no relatório, os três valores só em dólar passaram a real com o dólar ao lado (achado 4); em "Uso", a frase do aviso com a cor e o ícone da faixa, como no Início (achado 5); `docs/03` com o menu em grupos (achado 8); a palavra da origem saiu do item 80 do STATE (achado 9, a parte escrita neste build); `Select` do mês no Sources (achado 10); a marca "desativada" na segunda linha da lista da equipe (achado 11a). Ficam, com o motivo no item 81: baseline e meta de Indicadores em dólar (6), a cotação de duas casas na tela (7), as referências à origem que já estavam no pedido, no plano e no STATE antes de 796ff89 e o "FDE" (9, do autor) e "5405 / 6200" na barra do chat (11b).

Plano de 09/12/2026, sessão do Fable 5.2 (AD-004). O build, a revisão por subagente novo e o passe de correção rodam no Opus 5.5.

## Ordem

Três rodadas, pela resposta 1b do autor. Este plano constrói a R1 e a R2. A R3 e o bloco C dependem de uma sessão `tlc-prd` do autor em 10/12 e ganham plano próprio.

| Rodada | O quê | Quando | Onde está |
| --- | --- | --- | --- |
| R1 | O que a banca lê e confere: relatório de impacto, README, entregas, case, casos de avaliação, câmbio, e as leituras erradas dos testes de 09/12 | 10/12 e manhã de 11/12 | S1 a S6 deste plano |
| R2 | O visual que não toca o PRD: real em destaque, menu, (i), lista do gestor, registros, chat e uso | 11/12 | S7 a S12 deste plano |
| R3 | Perfil com foto e edição, séries por dia, semana, mês e ano com gráficos, banco de exemplo, primeiro acesso, cargo, e o bloco C (nomes de rota, ranking de temas, SSO e recuperação de senha como vitrine, gestão de modelos, "Trocar de pessoa" só para o administrador) | depois da `tlc-prd` de 10/12 | plano próprio, a escrever |

## Problem

A banca de 15/12/2026 avalia a tag de 12/12/2026 e abre o README antes de o autor falar (analise-banca.md, seção 1.1). Hoje o que ela lê descreve um projeto mais atrasado do que o que existe, e não traz a conta que separa "entregou um sistema" de "entregou um resultado" (analise-banca.md, seção 1.2).

- O README manda entrar por um cabeçalho e por `user_email`, que saíram na AD-031 (`README.md:69-71`), lista três das sete variáveis do `.env.example` (`README.md:57-67`) e diz que a interface "está sendo refeita" (`README.md:36-40`). Quem segue o "Como rodar" não entra no app.
- As seis entregas estão num arquivo só (`docs/Chat corporativo com switch · pacote documental.md`), com os 22 casos de avaliação marcados "A rodar" (`:165-186`), o uso de preparação de 02/12 (`:339-357`) e "Dono do processo: A definir" (`:23`). Não existem `docs/05-relatorio-de-impacto.md`, `CHANGELOG.md` nem `data/amostra-sintetica.csv`.
- O relatório de impacto (`pacote:235-276`) mostra o ponto de empate e não chega a ROI, payback, cenários de adoção nem decisão pedida. O case (`pacote:278-367`) não tem premissa, janela de medição, meta de adoção, meta de ROI nem "o que deu trabalho".
- Os 22 casos de `evals/casos.jsonl` foram propostos pelo autor; nenhum traz categoria, gravidade, origem ou critério, e o "Registro de falhas observadas" está vazio (`pacote:231-233`).
- Todo custo sai só em dólar, porque `SWITCH_USD_BRL` está vazia (`.env.example:19`, `docker-compose.yml:50`).
- Nos testes de 09/12 o autor leu errado quatro pontos da tela: o "acima de 80%" cinza em "Uso" (captura `Usuario_Bruno_Dias_img04.png`) contra o âmbar do Início (`img01`) e do chat (`img03`); a etiqueta "gestor" ao lado da de estado em "Limites"; a soma "1160 + 2416 = 3576" sem dizer o que é cada parcela e o motivo "nenhum dos dois" sem explicação (`img05`); e a barra do chat, lida como "o contador só pega a rota forte" (`img03`).
- O autor achou a interface pobre diante do material de referência: dez itens de menu para o administrador, lateral que não recolhe, nenhuma ajuda por tela, a equipe do gestor numa página só de rolagem, o registro sem busca.
- Três `.docx` de teste estão soltos em `docs/`, fora do `.gitignore`; um `git add .` os levaria.

Quem paga: o autor, na nota da dimensão de adoção, impacto e negócio, e na demonstração de quatro minutos, em que um rótulo lido errado custa tempo de fala.

Quando isto fechar: quem abre o repositório na tag lê em duas telas o que é e quanto custa, roda pelo "Como rodar" sem ajuda, encontra cada entrega no arquivo que a lista de entrega nomeia, com os números de hoje, e lê o ROI em três cenários com cada premissa escrita. Na demonstração, o custo aparece em real, o limite tem a mesma cor em toda tela, cada número diz o que mede, e o menu tem cinco itens ou menos por perfil.

## Levantamento

Lido no código, nos documentos e no showcase em 09/12/2026. Rodado: só `python -m pytest` (645 passed). Custo: P até cerca de uma hora, M meio dia, G um dia ou mais ou toca banco ou contrato.

### Bloco A, o que pesa na banca

| Item | Existe hoje | Falta | Custo |
| --- | --- | --- | --- |
| A1 Relatório de impacto em uma página | `pacote:235-276`. Medição em `medicoes/20261130T081633329158.json` (passagens US$ 0,492972 e US$ 0,188126; 20 chamadas; turno médio 827,35). Custo por turno US$ 0,0094 no conjunto e US$ 0,0137 no uso de preparação (17 turnos, US$ 0,233138, STATE item 74). `switch/simulador.py` calcula um cenário por vez | Documento nas oito linhas (analise-banca.md, seção 1.6). Teste que refaz a conta. API, banco e tela: nada | M |
| A2 README nas nove seções | Dez seções em outra ordem (`README.md:9-107`) | Documento reescrito; teste das variáveis | M |
| A3 Entregas em `docs/01` a `docs/06`, `CHANGELOG.md`, amostra | Um arquivo só (`pacote:15-425`); `data/*` ignorado com exceção do conjunto (`.gitignore:7-8`); `docs/*.pdf` ignorado (`.gitignore:27`) | Sete arquivos de `docs/`, números de hoje, checklist e business case alinhados, duas exceções no `.gitignore` | M a G |
| A4 Case no cartão de oito campos | `pacote:278-367` | Seis campos novos | P a M |
| A5 Casos de avaliação com origem | 22 linhas com `id`, `turnos`, `falha_conhecida`. `switch/indicators.py:78-95` ignora campo a mais; uma linha malformada zera o cartão. `tests/test_indicadores.py:228-262` fixa E01 a E22, "18 de 22 (81,8%)" e "8 de 8". `Dockerfile:15` copia `evals/` | Quatro campos, casos novos, testes de contagem, imagem reconstruída | M |
| A6 Câmbio | `switch/api.py:759-760` lê `SWITCH_USD_BRL` a cada pedido; onze arquivos de teste cobrem | Valor no `.env` local, container recriado | P, com um sim próprio |
| A7 `docs/*.docx` no `.gitignore` | Três arquivos soltos | Uma linha | P |

### Bloco B, os pedidos dos testes de 09/12

| Item | Existe hoje | Falta | Custo | Rodada |
| --- | --- | --- | --- | --- |
| a1 "acima de 80%" cinza em "Uso" | `web/src/pages/Uso.tsx:475-492` sem cor de estado; `Inicio.tsx:203-223` e `BarraUso.tsx:32-58` com `token.colorWarning` | Tela, e a faixa vinda da API | P | R1 |
| a2 Etiqueta "gestor" | `web/src/pages/Limites.tsx:177-196`: duas pílulas neutras lado a lado | Tela | P | R1 |
| a3 Coluna Tokens | `switch/usage.py:328` monta "1160 + 2416 = 3576"; os três números já vêm separados (`web/src/api.ts:337-339`); `Turno.tsx:129` repete no chat | Tela | P | R1 |
| a4 "nenhum dos dois" | Frase do PRD (linha 158), de `switch/router.py:41`; `switch/jornada.py:76-89` tem o "quando" de cada rota | API, tela, teste | M | R1 |
| a5 Barra do chat | `BarraUso.tsx:37-43`; frases em `jornada.py:125,132` | Tela | P | R1 |
| d1 Menu recolhível e redimensionável | `web/src/components/Shell.tsx:112-124`: `Sider` fixo de 264 px | Tela | M | R2 |
| d5 Abas e menos itens | Roteador por hash sem grupo (`web/src/routes.tsx:8-49`) | Tela | M | R2 |
| d6 O (i) explicativo | Dicas pontuais; `/api/como-funciona` sem texto por tela | API, tela, teste | M | R2 |
| d7 Lista de pessoas do gestor | `web/src/pages/Equipe.tsx:22-82`: tudo aberto, sem busca | Tela | M | R2 |
| d3 Logs | `web/src/pages/Registros.tsx`: dois filtros, mês corrente; a API aceita `month`, `event_type` e `route` | Busca por pessoa e modelo na API, mês e detalhe na tela. Gráfico: R3 | M | R2 |
| d8 Chat: tokens e histórico | `/api/conversas` devolve id, título e data | Tokens da conversa na tela; tokens e prévia do histórico na API | M | R2 |
| d9 "Uso" com mês e rotas em cor | `/api/uso` aceita `month`; a tela não manda | Tela. Dia, semana e ano: R3 | P a M | R2 |
| d2 Perfil completo | Nada; pedido em `.specs/features/perfil-completo/request.md` | PRD, banco, contrato, envio de arquivo | G | R3 |
| d4 Indicadores com séries e gráficos | Nenhum endpoint dá série; `@ant-design/charts` não está no `web/package.json` | PRD (linha 101), consulta, contrato, dependência | G | R3 |
| d10 Primeiro acesso pendente, cargo | Nenhum campo; não há troca de senha | PRD, banco | G | R3 |

### Bloco C, os pedidos que mexem em regra

| Item | Onde esbarra | Caminho |
| --- | --- | --- |
| Renomear as rotas | Termo do PRD (linha 50), do registro gravado e de cerca de dez arquivos de teste; "Sensível" promete mais que a frase de segurança | `tlc-prd` em 10/12, R3 |
| Ranking de temas por pessoa | Exige ler o texto das conversas (AD-022); Out do PRD (linha 101) | `tlc-prd` em 10/12, R3 |
| SSO, Google, recuperação de senha | Integração externa | Vitrine: o controle aparece e não conecta. Conexão de verdade é do time de TI, fora deste repositório |
| Administrador trocar modelos, modelo por pessoa | Out do PRD (linha 84) | `tlc-prd` em 10/12, R3 |
| "Trocar de pessoa" só para o administrador | PRD (linha 116); a demonstração depende do atalho | `tlc-prd` em 10/12, R3 |

## Decisões do autor em 09/12/2026

Cada linha é a pergunta feita, a recomendação e a resposta, nas palavras do autor.

| # | Pergunta | Recomendado | Resposta |
| --- | --- | --- | --- |
| 1 | O que entra antes da tag? | A + (a), e três de (d) se sobrar | "tudo" |
| 1b | Como "tudo" se divide? | 3 rodadas, PRD em paralelo | "3 rodadas, PRD em paralelo (Recomendado)" |
| 2 | Produto ou serviço, e como se cobra? | Produto: implantação + mensalidade | "Produto: implantação + mensalidade (Recomendado)" |
| 3 | Quais premissas do ROI? | Conjunto recomendado | "conjunto recomendado, podemos criar mais usuarios com dados mokados para dar mais visao de uso e mais economia com a quantidade de uso." |
| 3b | Como atender o pedido de mais visão de uso? | Fora das telas de uso | "acho que ter os dados faz sentido, ate para termos visualmente os kpis anual, mensal, semanal etc. a empresa é ficticia, entao nao tem problema dados ficiticios, mas eles precisam ser completo e abordar diversas situações." |
| 3c | Onde moram os dados fictícios? | Dois bancos, exemplo rotulado | "Dois bancos, exemplo rotulado (Recomendado)" |
| 4 | Dono, handover e assinatura? | Papéis da empresa fictícia + runbook | "Papéis da empresa fictícia + runbook (Recomendado)" |
| 5 | Casos de avaliação? | 4 campos + casos das falhas reais | "4 campos + casos das falhas reais (Recomendado)" |
| 6 | Estrutura das entregas? | Dividir, sem renomear código | "Dividir, sem renomear código (Recomendado)" |
| 7 | Qual cotação? | O autor informa no build, com fonte e data | "Eu informo no build, com fonte e data (Recomendado)" |
| 8 | O que fazer com o bloco C? | Fora da tag; decisão depois da banca | "vamos fazer tudo, claro que estamos falando de muita coisa ficticia, entao conexoes google sso é só o botao para exemplificar. entre outros casos" |
| 9 | Qual desenho de menu? | Grupos + abas | "Grupos + abas (Recomendado)" |
| 10 | Qual escala de cor do limite? | Neutro, âmbar aos 80%, vermelho no bloqueio | "Como você escreveu, com azul" |
| 11 | Real ou dólar na frente? | Real em destaque, dólar ao lado | "Real em destaque, dólar ao lado (Recomendado)" |
| 12 | O que vai na amostra sintética? | As 20 perguntas com rota, tokens e custo medidos | "As 20 perguntas com rota, tokens e custo medidos (Recomendado)" |

As respostas 1, 8 e 10 contrariam a recomendação; o risco de cada uma está em "Prazo e corte" e em "Differences from the source".

## Shape

Reusa o que já calcula e já escreve frase: `switch.indicators.load_medicao` para os números do relatório, `switch.jornada` para toda frase de regra que a tela mostra, `switch.limits` para o estado do limite, `usage.with_brl` para o real, e o `Shell` e as telas de `web/` como estão, reagrupadas. Toda regra que muda o que a pessoa vê (a faixa de cor do limite, a busca do registro, a soma de tokens da conversa, a conta do ROI escrita no documento) roda no `switch` ou num teste do `pytest`; o front só desenha.

1. A cotação do autor entra no `.env` local, fora do git -> `switch/api.py` (exists) a lê a cada pedido e põe o real ao lado de cada custo.
2. `switch/indicators.py` (exists) lê o arquivo da medição -> `tests/test_relatorio_impacto.py` (new) refaz a cascata e o ROI e compara com os números escritos em `docs/05-relatorio-de-impacto.md` (door 3).
3. `evals/casos.jsonl` (door 2) -> `switch/indicators.py` (exists), que ignora os campos novos -> `switch/api.py` (exists) -> `web/src/pages/Indicadores.tsx` (exists) mostra o placar novo.
4. Pedido da tela -> `switch/api.py` (exists) -> `switch/limits.py` (exists) calcula a faixa do limite (door 1) -> `web/src/components/BarraUso.tsx` (exists), `web/src/pages/Inicio.tsx` (exists), `web/src/pages/Uso.tsx` (exists) e `web/src/pages/Limites.tsx` (exists) pintam pela faixa.
5. Turno ou registro -> `switch/jornada.py` (exists) dá a explicação do motivo e a ajuda de cada tela (door 4) -> `web/src/components/Turno.tsx` (exists), `web/src/pages/Registros.tsx` (exists) e `web/src/components/Ajuda.tsx` (new).
6. Busca do registro e histórico do chat -> `switch/api.py` (exists) -> `switch/store.py` (exists) filtra por pessoa e modelo, soma os tokens da conversa e pega a primeira pergunta (door 4) -> `web/src/pages/Registros.tsx` (exists) e `web/src/pages/Chat.tsx` (exists).
7. `web/src/routes.tsx` (exists) agrupa as chaves em itens com abas (door 5) -> `web/src/components/Shell.tsx` (exists) recolhe e redimensiona a lateral (door 6).
8. out: `docs/05-relatorio-de-impacto.md` (door 3) e os demais arquivos da porta 3, lidos pela banca no GitHub.

```mermaid
flowchart TD
    API["switch/api.py (exists)"]
    IND["switch/indicators.py (exists)"]
    LIM["switch/limits.py (exists)"]
    JOR["switch/jornada.py (exists)"]
    STO["switch/store.py (exists)"]
    TST["tests/test_relatorio_impacto.py (new)"]
    D5["docs/05-relatorio-de-impacto.md (door 3)"]
    EV["evals/casos.jsonl (door 2)"]
    PI["web/src/pages/Indicadores.tsx (exists)"]
    BU["web/src/components/BarraUso.tsx (exists)"]
    IN["web/src/pages/Inicio.tsx (exists)"]
    US["web/src/pages/Uso.tsx (exists)"]
    LI["web/src/pages/Limites.tsx (exists)"]
    TU["web/src/components/Turno.tsx (exists)"]
    RE["web/src/pages/Registros.tsx (exists)"]
    AJ["web/src/components/Ajuda.tsx (new)"]
    CH["web/src/pages/Chat.tsx (exists)"]
    RT["web/src/routes.tsx (exists)"]
    SH["web/src/components/Shell.tsx (exists)"]
    IND -->|2. medição| TST
    TST -->|2. confere| D5
    EV -->|3. casos| IND
    IND -->|3. placar| API
    API -->|3. placar| PI
    API -->|4. faixa| LIM
    LIM -->|4. faixa| BU
    LIM -->|4. faixa| IN
    LIM -->|4. faixa| US
    LIM -->|4. faixa| LI
    API -->|5. motivo e ajuda| JOR
    JOR -->|5. dica| TU
    JOR -->|5. dica| RE
    JOR -->|5. ajuda| AJ
    API -->|6. busca e soma| STO
    STO -->|6. recorte| RE
    STO -->|6. tokens e prévia| CH
    RT -->|7. grupos e abas| SH
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | "acima de 80%" era um estado de aviso em âmbar; passa a ser a faixa alta, em vermelho. Quem ramifica nele hoje: `switch/limits.py:90-97`, `switch/conversa.py:91`, `Inicio.tsx:203`, `BarraUso.tsx:32`, `Uso.tsx:475`, `Limites.tsx:177`. O texto do estado e as frases de 80% e de 100% não mudam |
| domain | O custo em destaque era o dólar; com cotação informada passa a ser o real. A API não muda (AD-033); muda a ordem em sete telas |
| stored data | Nada a migrar. `evals/casos.jsonl` ganha campos e linhas; o `data/switch.db` não ganha coluna nem linha por este plano |
| readers | `Indicadores.tsx` mostra o placar novo dos casos; `switch/page.py` (HTML da V1) lê `tokens_label` e continua igual; `tests/test_indicadores.py` fixa a contagem e muda junto com o critério 27 |
| readers | Os documentos e o README citam o placar dos casos e o uso de preparação: critérios 12, 20 e 28 |

```mermaid
erDiagram
    users ||--o{ usage_events : "gera"
    users ||--o{ conversations : "tem"
    conversations ||--o{ turns : "tem"
    turns ||--|| usage_events : "aponta"
```

New: nothing - read only. Nenhuma tabela, coluna ou índice novo; as consultas novas leem `turns`, `usage_events` e `conversations`.

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `GET /api/conta` | nada novo | acrescenta `faixa` e `nota` (a frase do critério 43, de `switch/jornada.py`; acrescentada no build da S6) | `200`, `401` | colaborador e gestor; sem sessão, 401 |
| `GET /api/inicio` | nada novo | acrescenta `faixa` em cada pessoa com limite e no bloco do próprio limite | `200`, `401` | quem tem sessão |
| `GET /api/uso` | nada novo | acrescenta `faixa` em `person` e em cada linha de pessoa; `meses` (os 12 meses até o corrente, `{valor, label}`) e `mes_titulo` ("Dezembro de 2026, mês corrente" ou "Novembro de 2026"), acrescentados no build da S11 para o critério 66 não montar data no front | `200`, `401`, `422` | quem tem sessão, no próprio alcance |
| `GET /api/registros` | acrescenta `pessoa` e `modelo`, opcionais | acrescenta `motivo_dica` em cada evento de turno; `pessoa` e `modelo` em uso, `meses` e `mes_titulo` como em `GET /api/uso` (build da S11); `empty` continua sendo do mês no alcance, antes da busca | `200`, `401`, `422` | quem tem sessão, no próprio alcance; o colaborador que manda `pessoa` de outra pessoa recebe a lista vazia |
| `GET /api/conversas` | nada novo | acrescenta `tokens_total` e `previa` em cada conversa; `tokens_total_label` ("3.576 tokens") e, na linha 2 do envio, a `conversa` com os mesmos campos (build da S12) | `200`, `401`, `403` | colaborador e gestor, só as próprias; o administrador recebe 403 como hoje |
| `GET /api/conversas/{id}` | nada novo | acrescenta `motivo_dica` e `tokens_label` ("entrada 1.160 · saída 2.416 · total 3.576", acrescentado no build da S6) em cada turno, também na linha 2 do envio; `esta_conversa` na conversa e na linha 2 (build da S12) | `200`, `401`, `404` | a dona da conversa; outra pessoa recebe a recusa de hoje |
| `GET /api/como-funciona` | nada novo | acrescenta `ajuda` | `200`, `401` | quem tem sessão |
| `GET /api/equipe` | acrescenta `pessoa`, opcional: trecho do nome ou do e-mail, sem diferenciar maiúsculas (acrescentado no build da S10, para a busca do critério 59 rodar no `switch`, como a do registro) | acrescenta `conversas_label` em cada pessoa ("nenhuma conversa", "1 conversa", "3 conversas"), para a tela não contar; `vazio` continua sendo da equipe inteira | `200`, `401`, `403` | o gestor, só o próprio setor |

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. A faixa do limite | `faixa`: `"baixa"` (abaixo de 50%), `"media"` (50% a 79%), `"alta"` (80% a 99%), `"bloqueio"` (100% ou mais), `null` sem limite definido; calculada em `switch/limits.py` sobre o mesmo percentual inteiro que a tela mostra | O front comparar `percent` com 50 e 80: a regra ficaria fora do alcance do `pytest`, em quatro telas |
| 2. A linha de `evals/casos.jsonl` | `{"id": "E23", "categoria": "rota de número" \| "rota simples" \| "rota forte" \| "fronteira" \| "fora da garantia", "gravidade": "grave" \| "media" \| "leve", "origem": "<de onde veio, com a data>", "criterio": "<como se decide que passou>", "turnos": [{"pergunta", "anexo", "rota_esperada"}], "falha_conhecida": bool}`; E01 a E22 mantêm `id`, `turnos` e `falha_conhecida` | Um segundo arquivo só com as falhas observadas: o painel não leria o que o documento diz (resposta 5) |
| 3. Os nomes que a banca confere | `docs/01-ontologia.md`, `docs/02-contrato-de-sucesso.md`, `docs/03-sistema.md`, `docs/04-painel-de-evals.md`, `docs/05-relatorio-de-impacto.md`, `docs/06-case.md`, `docs/06-case.pdf`, `docs/glossario-e-decisoes.md`, `CHANGELOG.md`, `data/amostra-sintetica.csv` com o cabeçalho `id,conversa,pergunta,tem_anexo,rota,modelo,tokens_entrada,tokens_saida,custo_usd` | Mover `switch/` e `web/` para `src/`: toca Dockerfile, Compose, `pyproject.toml`, CI e todo import a dois dias da tag (resposta 6) |
| 4. Os campos novos da API | `motivo_dica`: texto ou `null`; `pessoa`: trecho do nome ou do e-mail, sem diferenciar maiúsculas; `modelo`: apelido exato (`local-qwen`, `cheap-gemini`, `strong-gemini`), outro valor dá 422; `tokens_total`: inteiro; `previa`: os primeiros 140 caracteres da primeira pergunta; `ajuda`: `{"<chave da rota>": {"titulo", "texto"}}` para cada chave de `web/src/routes.tsx` | Frases de ajuda escritas no front: a tela passaria a escrever regra, contra a AD-054 |
| 5. Grupos e abas no endereço | As chaves de rota de hoje continuam válidas e abrem o item do grupo na aba certa: `#/registros` abre "Uso" na aba Registros, `#/simulador` abre "Indicadores" na aba Simulador, `#/pessoas`, `#/limites` e `#/modelos` abrem "Configurações" (ou "Equipe", para o gestor em `#/limites`), `#/skills` e `#/mcp` abrem "Catálogo". `pessoa.inicio` da API não muda | Chaves novas por grupo: quebraria `pessoa.inicio` (AD-048) e os endereços já usados nos ensaios |
| 6. A lateral lembrada | `localStorage`: `switch.menu.recolhido` (`"1"` ou ausente) e `switch.menu.largura` (inteiro em px, de 220 a 360) | Guardar no `switch`: é preferência do navegador, não da pessoa, e pediria coluna no banco |
| 7. As cores da faixa | No frontmatter do `DESIGN.md`: `light-limit-low`, `light-limit-mid`, `light-limit-high`, `dark-limit-low`, `dark-limit-mid`, `dark-limit-high`, cada uma com par de texto e de fundo que passa em `tests/test_design_tokens.py`; `limit-low` é um azul do projeto, que não é o `colorPrimary` nem o `colorInfo` do antd | Usar `colorInfo` do antd: é o azul padrão que o `DESIGN.md` exclui |

- Nothing else in this change is hard to reverse

## Criteria

### S1: O relatório de impacto em uma página, com o ROI em três cenários (P1)

Quem abre `docs/05-relatorio-de-impacto.md` lê em dois minutos quanto a troca rende, quanto custa e que decisão se pede.

**Acceptance Criteria**

1. The repository SHALL trazer `docs/05-relatorio-de-impacto.md` com oito blocos, nesta ordem: resultado em uma frase; indicadores com baseline, meta e medido; do anunciado ao realizado; investimento e custo de operar; ROI e payback em três cenários; o que não está na conta; riscos e métrica de proteção; decisão pedida.
2. The relatório SHALL caber em uma página: no máximo 70 linhas de markdown, contando tabelas.
3. The relatório SHALL separar o medido do projetado: é medido o custo por turno de US$ 0,0094 (US$ 0,188126 em 20 turnos, medição de 30/11/2026) e o do uso de preparação (US$ 0,233138 em 17 turnos, 09/12/2026); cada premissa abaixo aparece com a palavra "hipótese".
   - 200 pessoas; licença de US$ 20; 220 turnos por pessoa no mês; adoção de 30%, 60% e 80%; baseline de 10%; captura de 80%; implantação de US$ 6.000 uma vez; sustentação de US$ 400 por mês; janela de 12 meses; adoção constante desde o primeiro mês
4. The relatório SHALL calcular, por cenário: realizado = pessoas que adotam × licença × (1 − baseline) × captura; custo de operar = pessoas que adotam × turnos × custo por turno + sustentação; ROI em 12 meses = (realizado − implantação − operar) ÷ (implantação + operar); payback = primeiro mês em que o acumulado de (realizado − operar) cobre a implantação.
   - 60% de adoção → ROI de 50,5%, payback no 6º mês; 30% → ROI de −15,6%, payback no 18º mês, fora da janela; 80% → ROI de 87,2%, payback no 4º mês
5. The relatório SHALL mostrar, ao lado do realizado, o ganho anunciado (pessoas que adotam × licença, sem baseline nem captura) com a frase de que esse número não é o do ROI.
6. The relatório SHALL declarar fora da conta, com o motivo de cada um: o custo da máquina da rota de número, as horas economizadas, o tempo do gestor e a economia dos 200 colaboradores como resultado medido.
7. The relatório SHALL trazer o ponto de empate como métrica de proteção: 1.054.137 tokens por pessoa no mês, todo o uso na rota forte, licença de US$ 20, com o limite por pessoa e o teto por setor como o mecanismo que o garante.
8. The relatório SHALL fechar com a decisão pedida e a condição: seguir para um piloto de um setor, medindo o uso por pessoa e parando se ele passar do ponto de empate.
9. WHERE o autor informou a cotação THEN the relatório SHALL escrever cada valor em real primeiro e em dólar ao lado, com a cotação, a fonte e a data; IF a cotação ainda não foi informada THEN the build SHALL parar a S1 e pedir o valor ao autor.
10. IF um número de ROI, payback, realizado ou custo de operar escrito no relatório diferir da conta refeita a partir das premissas do próprio relatório e do arquivo da medição THEN `python -m pytest` SHALL falhar.
    - relatório com ROI base de 51% escrito à mão → falha; premissa de captura trocada para 100% sem refazer a tabela → falha
11. The `.gitignore` SHALL ignorar `docs/*.docx`, e `git status` SHALL deixar de listar os três documentos de teste.

### S2: O README nas nove seções, com um "Como rodar" que entra no app (P1)

Quem lê a primeira tela do README sabe o que é, para quem e como se cobra; quem segue "Como rodar" chega à tela de entrada e entra.

**Acceptance Criteria**

12. The README SHALL ter nove seções nesta ordem: em uma frase; dor e problema; o que resolve e o que não resolve; indicadores; como funciona; como rodar; falhas conhecidas e limites; handover; equipe.
13. The primeira linha de texto do README SHALL dizer que é um produto, para quem, e a cobrança: implantação uma vez e sustentação mensal, com os tokens pagos pela empresa ao provedor.
14. The seção de indicadores SHALL listar cinco indicadores, cada um com tipo, baseline, meta e medido: custo por pessoa no mês (resultado), rotas certas nos casos de avaliação (qualidade), custo por turno em real e em dólar (operação), pessoas ativas no mês (adoção) e turnos com CPF ou CNPJ formatado respondidos fora (proteção), com os mesmos valores de `GET /api/indicadores` no banco preparado em 09/12.
15. The seção "Como rodar" SHALL listar as sete variáveis do `.env.example`, dizer que sem `SWITCH_DEMO_PASSWORD` ninguém entra, dar o endereço local do `switch`, na porta 8000, os oito e-mails do elenco com perfil e setor, e o comando único `docker compose up --build`.
16. IF uma variável do `.env.example` não aparece no README, ou o README cita `X-OpenWebUI-User-Email` ou `user_email` como forma de entrar THEN `python -m pytest` SHALL falhar.
17. The seção "o que não resolve" SHALL dizer em uma frase que a mudança é de governo do custo e do dado com CPF ou CNPJ, não de produtividade, e listar o que fica fora.
18. The seção de falhas conhecidas SHALL trazer F1 a F5, o placar dos casos de avaliação com os que falham e a causa, e o que não foi verificado (Firefox, WebKit, leitor de tela).
19. The seção de handover SHALL dizer quem opera (o Administrador, como papel da empresa fictícia), o rito mensal, três alertas com limite, dono e primeira ação, o que falta para uma empresa real, e o risco de só o autor manter hoje; the seção de equipe SHALL nomear o dono de cada uma das seis entregas.

### S3: As entregas nos arquivos que a lista nomeia, com os números de hoje (P1)

Quem confere o repositório pela lista de entrega acha cada arquivo, e nenhum deles diz "a rodar", "a medir" ou "a definir".

**Acceptance Criteria**

20. The repository SHALL trazer os arquivos da porta 3, e `docs/Chat corporativo com switch · pacote documental.md` SHALL sair, sem perder seção: ontologia, contrato, painel de evals, relatório de impacto, case, glossário e registro de decisão.
21. IF um arquivo de `docs/01` a `docs/06`, o README, o business case ou o checklist contém "A rodar", "[a medir]", "[a julgar]", "[a preencher]", "(a preencher)", "A definir" ou "[a definir]" THEN `python -m pytest` SHALL falhar.
22. The `docs/06-case.md` SHALL ter os oito campos, nesta ordem: business case; desafio; premissa; stack e quem participou; janela de medição; meta de adoção com a base de cálculo; meta de ROI com cada premissa; o que deu trabalho.
23. The case, o contrato e o checklist SHALL trazer o uso de preparação de 09/12/2026 (19.390 tokens, US$ 0,233138, 17 turnos, 6 de 7 pessoas ativas, os seis estados do item 74 do STATE) no lugar da leitura de 02/12.
24. The `docs/06-case.pdf` SHALL existir, exportado de `docs/06-case.md` sem dependência nova no repositório, e o `.gitignore` SHALL abrir exceção só para ele e para `data/amostra-sintetica.csv`.
25. The `data/amostra-sintetica.csv` SHALL ter 20 linhas, q01 a q20, com o cabeçalho da porta 3; IF a rota, os tokens ou o custo de uma linha diferirem da passagem pelo switch em `medicoes/20261130T081633329158.json` THEN `python -m pytest` SHALL falhar.
26. The `CHANGELOG.md` SHALL listar, por data, o que mudou de 25/11 a 12/12/2026, com a entrada `v1.0` no topo.
27. IF um arquivo versionado por este plano cita curso, professor, aluno, empresa de terceiros ou o nome da origem THEN the build SHALL parar antes do commit; a referência às aulas é só "analise-banca.md, seção X", e só em `.specs/`.

### S4: Os casos de avaliação dizem de onde vieram (P1)

O administrador abre "Indicadores" e o placar conta também as falhas que o uso de verdade mostrou.

**Acceptance Criteria**

28. The `evals/casos.jsonl` SHALL trazer, em toda linha, `categoria`, `gravidade`, `origem` e `criterio` no formato da porta 2, e E01 a E22 SHALL manter `id`, `turnos` e `falha_conhecida`.
29. The arquivo SHALL ganhar casos de E23 em diante só de falha observada, cada um com a origem e a data: as falhas por desenho F1, F2 e F4 de `docs/04-painel-de-evals.md`, as redações do uso de preparação de 09/12 que não caíram na rota do roteiro, e as dúvidas de rota dos testes de 09/12.
    - CPF sem pontuação numa pergunta curta → `rota_esperada` "simples", categoria "fora da garantia", gravidade "grave", sem falha conhecida: o caso afirma o que o desenho faz e a frase de segurança declara
30. IF uma linha não tem um dos quatro campos, tem `gravidade` ou `categoria` fora da porta 2, ou repete um `id` THEN `python -m pytest` SHALL falhar.
31. WHEN o administrador abre "Indicadores" THEN o cartão "Rotas certas" SHALL mostrar acertos e total calculados do arquivo novo, e os testes que fixavam "18 de 22" e os ids E01 a E22 SHALL afirmar a contagem nova, com os casos que erram iguais aos de falha conhecida.
32. The `docs/04-painel-de-evals.md` SHALL trazer o resultado de cada caso (rota obtida, passou ou não), o placar igual ao da tela, e o registro de falhas observadas preenchido com data, caso, o que falhou, causa, correção e reteste.

### S5: O real aparece no app de pé (P1)

A pessoa da demonstração vê cada custo em real e em dólar, e o placar novo dos casos.

**Acceptance Criteria**

33. WHEN o autor dá o sim para aquele ato THEN the build SHALL gravar `SWITCH_USD_BRL` no `.env` local e recriar só o serviço `switch` com a imagem reconstruída, sem remover volume; IF o sim não vier THEN a S5 SHALL ficar aberta e as fatias seguintes SHALL ser usadas num `switch` fora do Compose, com banco temporário.
34. The tamanho e o SHA-256 de `data/switch.db` SHALL ser anotados antes e depois, e a cópia `switch-preparado-2026-12-09.db` SHALL continuar intacta em `WorkSpace/_backup-chat-switch/`.
35. WHEN a Ana, a Helena e o administrador abrem "Uso" e "Registros" no browser THEN cada custo SHALL aparecer em real e em dólar, com a cotação informada, e os totais das duas telas SHALL bater entre si pessoa a pessoa.

### S6: O limite tem a mesma cor em toda tela, e cada número diz o que mede (P1)

Quem olha o Bruno em 87% vê vermelho no Início, no chat, em "Uso" e em "Limites", e lê em "Registros" o que é cada parcela dos tokens.

**Acceptance Criteria**

36. The `switch` SHALL devolver `faixa` (porta 1) em `GET /api/conta`, `GET /api/inicio` e `GET /api/uso`.
    - 49% → "baixa"; 50% → "media"; 79% → "media"; 80% → "alta"; 99% → "alta"; 100% → "bloqueio"; 154% → "bloqueio"; sem limite definido → `null`
37. WHEN a pessoa abre o Início, o chat, "Uso" ou "Limites" THEN a barra e a etiqueta do limite SHALL usar a cor da faixa (azul, laranja, vermelho) tirada dos tokens da porta 7, a mesma nas quatro telas, nos modos claro e escuro.
38. WHILE a faixa é "bloqueio" the tela SHALL mostrar o ícone `StopOutlined` e a palavra "bloqueado"; WHILE a faixa é "alta" SHALL mostrar `WarningOutlined` e "acima de 80%".
39. WHEN o gestor abre "Limites" THEN o perfil "gestor" SHALL aparecer como texto secundário com ícone, sem pílula, e só o estado do limite SHALL ser etiqueta.
40. WHEN a pessoa abre "Registros" ou um turno do chat THEN os tokens SHALL aparecer como "entrada 1.160 · saída 2.416 · total 3.576".
41. The `switch` SHALL devolver `motivo_dica` em cada evento de turno de `GET /api/registros` e em cada turno de `GET /api/conversas/{id}`, tirada de `switch/jornada.py`; o motivo gravado e a frase do PRD não mudam.
    - "nenhum dos dois" → "Não havia CPF ou CNPJ formatado e o pedido não era curto e direto: a pergunta foi para o modelo forte."; evento "bloqueado por limite" → `null`
42. WHEN a pessoa passa o mouse ou foca o motivo em "Registros" ou no chat THEN a tela SHALL mostrar `motivo_dica`.
43. WHEN a pessoa abre o chat THEN a barra SHALL dizer, junto do rótulo, que só a rota forte gasta o limite e que as rotas de número e simples continuam respondendo.

### S7: O real em destaque (P2)

Com a cotação informada, o número grande de cada custo é o real.

**Acceptance Criteria**

44. WHERE a cotação foi informada THEN chat, "Uso", "Registros", "Indicadores", "Simulador", "Modelos" e "Limites" SHALL mostrar o real como valor em destaque, com "estimado" e a cotação, e o dólar ao lado em texto secundário.
45. IF a cotação não foi informada THEN as sete telas SHALL mostrar só o dólar, como hoje, sem nenhum valor em real.
46. The front SHALL não calcular nem formatar dinheiro: todo valor vem dos campos `_brl_label` e `_label` da API (AD-033).

### S8: O menu com cinco itens, que recolhe e muda de largura (P2)

Cada perfil vê no máximo cinco itens, com abas dentro da tela, e ajusta a lateral.

**Acceptance Criteria**

47. WHEN o administrador entra THEN o menu SHALL ter cinco itens: Indicadores (abas Painel e Simulador), Uso (Resumo e Registros), Configurações (Usuários, Limites e Modelos), Como funciona, Catálogo (Skills e MCP).
48. WHEN o gestor entra THEN o menu SHALL ter cinco itens: Início, Chat, Equipe (Conversas e Limites), Uso (Resumo e Registros), Catálogo; WHEN o colaborador entra THEN SHALL ter quatro: Início, Chat, Uso, Catálogo.
49. WHEN o gestor ou o colaborador abre o Início THEN "Como funciona" SHALL aparecer recolhido no fim da tela e abrir no lugar, com o mesmo conteúdo da página.
50. WHEN a pessoa abre um endereço antigo da porta 5 THEN a tela SHALL abrir o item do grupo na aba certa; IF a aba não é do perfil THEN SHALL mostrar o 403 de hoje.
51. WHEN a pessoa troca de aba THEN o endereço SHALL mudar, e "voltar" do navegador SHALL voltar à aba anterior.
52. WHEN a pessoa usa o botão "Recolher menu" THEN a lateral SHALL ficar só com os ícones, cada um com o nome em dica, e o botão SHALL passar a "Expandir menu"; WHEN ela recarrega a página THEN a lateral SHALL voltar como estava (porta 6).
53. WHEN a pessoa arrasta a borda da lateral, ou usa as setas com a borda em foco THEN a largura SHALL mudar entre 220 e 360 px e ser lembrada.
54. WHILE a janela tem 390 px the lateral SHALL abrir e fechar por cima do conteúdo, como hoje, sem alça de largura.

### S9: O (i) de cada tela (P2)

Em toda tela, um (i) ao lado do título diz para que ela serve.

**Acceptance Criteria**

55. The `switch` SHALL devolver `ajuda` em `GET /api/como-funciona` (porta 4), com uma entrada para cada chave de rota; IF uma chave de `web/src/routes.tsx` não tem entrada THEN `python -m pytest` SHALL falhar.
56. WHEN a pessoa passa o mouse, foca ou toca o (i) ao lado do título de uma tela THEN a tela SHALL mostrar o texto de `ajuda` daquela chave; IF a ajuda não carregou THEN o (i) SHALL não aparecer, e a tela segue de pé.
57. The (i) SHALL ser alcançável por Tab, abrir com foco e fechar com Esc.

### S10: A equipe do gestor numa lista com busca (P2)

O gestor com trinta pessoas acha uma delas digitando o nome e abre as conversas dela com um clique.

**Acceptance Criteria**

58. WHEN o gestor abre "Equipe", aba Conversas THEN a tela SHALL mostrar a lista de pessoas do setor, cada uma com o nome, o número de conversas e a marca de desativada, e nenhuma conversa aberta.
59. WHEN o gestor digita no campo de busca THEN a lista SHALL mostrar só as pessoas cujo nome ou e-mail contém o texto, sem diferenciar maiúsculas; IF nenhuma contém THEN SHALL mostrar o vazio com o texto digitado e o botão de limpar.
60. WHEN o gestor escolhe uma pessoa THEN as conversas dela SHALL aparecer ao lado, e escolher uma conversa SHALL abrir os turnos como hoje; a pessoa escolhida SHALL ficar marcada na lista.
61. WHILE a lista tem mais de dez pessoas the lista SHALL rolar dentro do próprio bloco, com o campo de busca à vista.
62. IF o setor não tem colaboradores THEN a tela SHALL mostrar "Nenhuma conversa na equipe.", como hoje.

### S11: O registro com busca, mês e detalhe (P2)

Quem abre "Registros" acha os eventos de uma pessoa ou de um modelo, num mês que escolhe.

**Acceptance Criteria**

63. WHEN `GET /api/registros` recebe `pessoa` THEN the `switch` SHALL devolver só os eventos de quem tem esse trecho no nome ou no e-mail, dentro do alcance de quem pergunta, e as contagens por tipo SHALL contar o mesmo recorte.
    - gestor do Financeiro com `pessoa=carla` → lista vazia; colaborador com `pessoa` de um colega → lista vazia; `pessoa=ANA` → os eventos da Ana
64. WHEN `GET /api/registros` recebe `modelo` THEN SHALL devolver só os eventos daquele apelido; IF o valor não é um dos três apelidos THEN SHALL responder 422 com "Modelo desconhecido.".
65. WHEN o gestor ou o administrador digita na busca de "Registros" THEN a tabela SHALL mostrar o recorte da API; the colaborador SHALL não ver o campo de pessoa.
66. WHEN a pessoa escolhe outro mês em "Registros" ou em "Uso" THEN a tela SHALL pedir aquele mês e trocar o subtítulo "mês corrente" pelo nome do mês; IF o mês não tem evento THEN SHALL mostrar o vazio de hoje.
67. WHEN a pessoa escolhe uma linha de "Registros" THEN um painel lateral SHALL mostrar quando, quem, setor, tipo, rota, motivo com a dica, modelo, tokens de entrada, de saída e total, e o custo; nenhum texto de conversa.

### S12: O chat conta os tokens da conversa, e "Uso" pinta as rotas (P2)

A pessoa vê quanto a conversa aberta já gastou e reconhece cada conversa no histórico.

**Acceptance Criteria**

68. The `switch` SHALL devolver `tokens_total` e `previa` em cada conversa de `GET /api/conversas` (porta 4).
    - conversa com turnos de 827 e 775 tokens → `tokens_total` 1602; primeira pergunta de 300 caracteres → `previa` com 140
69. WHEN a pessoa abre uma conversa THEN uma linha abaixo do campo de pergunta SHALL mostrar "Esta conversa: entrada X · saída Y tokens", somados dos turnos, e SHALL subir a cada turno novo.
70. WHEN a pessoa olha o histórico THEN cada conversa SHALL mostrar o dia da semana abreviado, a data, a hora e o total de tokens.
    - 09/12/2026 10:44 com 3.576 tokens → "qua, 09/12, 10:44 · 3.576 tokens"
71. WHEN a pessoa passa o mouse ou foca uma conversa do histórico THEN a tela SHALL mostrar a `previa`.
72. WHEN a pessoa abre "Uso" THEN os turnos por rota SHALL aparecer com o ícone e a cor de cada rota, os mesmos do chat.

## Design

Vale para S6 a S12. O Gate do `DESIGN.md` decide se cada tela está pronta; a tela é usada no browser em 1440 px e em 390 px, claro e escuro.

| Tela | Elemento focal | Padrões do showcase compostos | Motion | Estados |
| --- | --- | --- | --- | --- |
| Limite (Início, chat, Uso, Limites) | O percentual, na cor da faixa | `showcase/src/pages/Indicators.tsx:49-100` (cartão com `Progress` e estado) | nenhum novo | sem limite, baixa, média, alta, bloqueio |
| Shell e menu | O item ativo, na pílula amarela | `showcase/src/components/AppSidebar.tsx:67-75` (largura lembrada), `:78-99` (itens), `:101-145` (`Sider` recolhível e alça), `:174-201` (botão e cartão recolhido); CSS `.nav-resize` em `showcase/src/index.css:71-80` | a pílula desliza com `layoutId`, como hoje; a largura não anima ao arrastar; com `prefers-reduced-motion` o recolher não anima | expandido, recolhido, celular |
| Telas com abas | A aba ativa | `showcase/src/pages/Users.tsx:724-729` | a troca de aba é do antd | aba sem permissão: 403 de hoje |
| Ajuda (i) | O texto da dica | `showcase/src/pages/Summaries.tsx:23-35` | do antd | sem ajuda: o (i) não aparece |
| Equipe | A pessoa escolhida | `showcase/src/pages/Employees.tsx:570-739` (busca e lista) | `Reveal` de hoje na entrada | carregando em `Skeleton` de lista, vazio, erro por bloco, busca sem resultado |
| Registros | A linha escolhida, no painel | `showcase/src/pages/Logs.tsx:339-388` (painel de detalhe), `:576` (campo de consulta) | do antd | carregando, vazio do mês, erro por bloco, busca sem resultado |
| Chat | A linha "Esta conversa" | sem padrão no showcase; segue `web/src/components/BarraUso.tsx` | nenhum novo | conversa nova: a linha não aparece |

Nada do showcase é importado; `showcase/src/data.ts` e `showcase/src/mocks/` não são copiados. Os desvios do showcase que o `DESIGN.md` lista (sobretítulo em caixa alta, número de 32 px) não entram.

## Out of scope

| Excluded | Why |
| --- | --- |
| Perfil com foto, cor e edição; cargo | Não está no PRD; R3, depois da `tlc-prd` |
| Séries por dia, semana, mês e ano, gráficos e `@ant-design/charts` | "Evolução no tempo" está no Out do PRD (linha 101); R3 |
| Banco de exemplo com dado sintético | Muda o PRD (linhas 68 e 100) e a AD-056; R3, pela resposta 3c |
| Primeiro acesso pendente e troca de senha | Não há campo nem fluxo; R3 |
| Bloco C inteiro | Cada item muda o PRD ou é vitrine a desenhar; R3, pela resposta 8 |
| Conexão de verdade com SSO, Google ou e-mail | Integração externa é do time de TI; aqui só vitrine, na R3 |
| Renomear `switch/` e `web/` para `src/` | Resposta 6 |
| Trocar a frase "nenhum dos dois" | É do PRD (linha 158) e do registro gravado; entra só a dica |
| Volume em gráfico, fluxo ao vivo e modo terminal de `Logs.tsx` | Dependência de gráficos; R3 |
| Lint e build do front no CI | Fora do pedido |
| Slides, formulário de registro e roteiro do ensaio | Fora do repositório; 13 e 14/12 |
| Evals de qualidade da resposta (C-002) e observabilidade (C-001) | Depois da banca (analise-banca.md, seção 4.3) |
| Firefox, WebKit e leitor de tela | Não verificados; ditos no README |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Corte e rodadas | R1 e R2 neste plano; R3 com plano próprio | Respostas 1 e 1b | y |
| Posicionamento e preço | Produto; implantação de US$ 6.000 e sustentação de US$ 400 por mês; tokens pagos pela empresa | Respostas 2 e 3 | y |
| Premissas do ROI | As do critério 3 | Resposta 3 | y |
| Dono e handover | Papel da empresa fictícia, runbook, assinatura do autor | Resposta 4 | y |
| Casos de avaliação | Quatro campos e casos novos de falha observada | Resposta 5 | y |
| Estrutura de `docs/` | Porta 3 | Resposta 6 | y |
| Cotação | Informada pelo autor no build | Resposta 7 | y |
| Menu | Grupos e abas | Resposta 9 | y |
| Cor do limite | Azul, laranja aos 50%, vermelho aos 80% | Resposta 10 | y |
| Real e dólar | Real em destaque | Resposta 11 | y |
| Amostra sintética | As 20 perguntas com o medido | Resposta 12 | y |
| Adoção sem rampa no ROI | Constante desde o primeiro mês, dito como hipótese | Uma rampa pede mais três premissas sem fonte | n |
| Quem exporta o PDF do case | O build, pela impressão do Chromium do MCP `playwright` sobre o markdown renderizado; se não der, o autor exporta | Sem dependência nova | n |
| Onde a assinatura entra | O autor assina o PDF antes da tag | Resposta 6 | n |
| Bloqueio na faixa vermelha | Mesma cor dos 80%, distinto pelo ícone e pela palavra | Consequência da resposta 10 | n |
| "Botões no topo" dos testes | Entram só o botão de recolher e o (i) | O pedido não nomeia outro botão | n |
| Largura da lateral | 220 a 360 px, 264 de início | A de hoje é 264 | n |
| Revisão | Uma, por subagente novo do Opus 5.5, ao fim da S12 ou às 18h de 11/12, o que vier primeiro, sobre o que estiver commitado | AD-004; a tag é no dia seguinte | n |

**Open questions:** none - all resolved or logged above.

## Prazo e corte

- 10/12: S1 antes do hotseat, depois S2 e S3. O autor passa a cotação no começo da S1 e roda a `tlc-prd` em paralelo.
- 11/12: S4, S5 (com o sim), S6, e então S7 a S12 na ordem. Revisão e passe de correção no fim do dia.
- 12/12: a tag, com o sim do autor para esse ato. Pela regra de corte do PRD (linha 75), sai o que não estiver funcionando para a pessoa a quem serve, da S12 para trás; S1 a S6 não saem.
- Cada fatia fecha com `python -m pytest`, `npm run typecheck` e `npm run build` em `web/` passando, o commit e o push (AD-040). Fatia com tela é usada no browser antes de fechar.
- Os documentos de S1, S2 e S3 passam pela `humanizer` antes do commit, sem mudar número, critério ou decisão.

Risco dito ao autor: a R2 mexe na navegação e na cor do limite na véspera da tag, depois de a demonstração ter sido preparada e conferida em 09/12. A R3 e o bloco C somam itens G e dependem de uma sessão de PRD; o provável é que parte deles não feche até 12/12 e saia pela regra de corte.

## Differences from the source

| Source shows | Product shows | Confirmed |
| --- | --- | --- |
| `DESIGN.md` e AD-025: nenhum azul; vermelho só em erro e bloqueio; aviso em âmbar | Faixa do limite em azul, laranja e vermelho a partir de 80% | y - AD-057 |
| AD-033: o dólar como valor e o real ao lado | Real em destaque e dólar ao lado, com cotação informada | y - AD-058 |
| `docs/Usuario Bruno Dias.docx`: "Troca de pessoa, só deveria estar visível para o ADMIN" | O atalho continua para todos nesta rodada | y - AD-060 |
| `docs/admin.docx`: gráficos mensal e anual, rankings, editar modelos | Não entram nesta rodada | y - AD-060 |

## Sources

- `.specs/features/versao-banca/request.md` - binding - o pedido
- `C:\Users\Yang Oliveira\WorkSpace\_aulas-transcricao\analise-banca.md` (fora do repositório) - binding - os critérios, seções 1 a 4
- `docs/Usuario Bruno Dias.docx`, `docs/Já em gestors.docx`, `docs/admin.docx` (fora do git) - binding - os pedidos dos testes de 09/12
- `WorkSpace\_aulas-transcricao\testes-0912\Usuario_Bruno_Dias_img01.png` a `img06.png` (fora do repositório) - binding como evidência do estado de hoje, não como desenho de destino

Componentes e props, conferidos em 09/12/2026 nos tipos instalados de `web/node_modules/antd/es` (antd 6.7.0):

| Componente e prop | Onde foi confirmado |
| --- | --- |
| `Layout.Sider`: `collapsible`, `collapsed`, `onCollapse`, `trigger`, `width`, `collapsedWidth`, `breakpoint` | `layout/Sider.d.ts:23-32` |
| `Menu`: `items` | `menu/menu.d.ts:70`; já em uso em `web/src/components/Shell.tsx:137` |
| `Tabs`: `items`, `activeKey`, `onChange` | `tabs/index.d.ts:68`; `@rc-component/tabs/es/Tabs.d.ts:12-23` |
| `Tooltip`: `title`, `placement` | `tooltip/index.d.ts:60,85`; já em uso em `web/src/components/Turno.tsx:39` |
| `Tooltip`: `open`, `onOpenChange` (S9) e `trigger` | `tooltip/index.d.ts:37,39`; `trigger` vem de `@rc-component/tooltip/lib/Tooltip.d.ts:10` por `tooltip/index.d.ts:33`; conferidos em 10/12/2026 |
| `Tooltip`: `mouseEnterDelay` (S12, prévia do histórico) | `@rc-component/tooltip/lib/Tooltip.d.ts:4` (`Pick<TriggerProps, … 'mouseEnterDelay' …>`) por `tooltip/index.d.ts:33`; conferido em 10/12/2026 |
| `Popover`: `title`, `content` | `popover/index.d.ts:18-19` |
| `Drawer`: `title`, `size`, `onClose` | `drawer/DrawerPanel.d.ts:46,49,61`; `open` já em uso em `web/src/components/CastDrawer.tsx` |
| `Tag`: `color`, `variant`, `icon` | `tag/index.d.ts:29-30`; já em uso em `web/src/pages/Inicio.tsx:203-207` |
| `Progress`: `percent`, `strokeColor` | `progress/progress.d.ts:41-42,60` |
| `Input`: `allowClear`, `prefix` | `@rc-component/input/es/interface.d.ts:30`; `prefix` já em uso na busca do chat |
| `DatePicker`: `picker="month"` | `@rc-component/picker/lib/interface.d.ts:235` |
| `Select`: `value`, `onChange`, `options`, `disabled` (S11, o mês de "Uso" e de "Registros", no lugar do `DatePicker`: a lista de meses e o rótulo vêm do `switch`, em `meses` e `mes_titulo`, e o front não faz conta de data) | `@rc-component/select/lib/Select.d.ts:108,121,124`; `select/index.d.ts:64`; conferido em 10/12/2026 |
| `Collapse`: `activeKey`, `onChange` | `collapse/Collapse.d.ts:25,35`; `items` conferido em 10/12/2026 em `collapse/Collapse.d.ts:24` e usado na S8 |
| `Segmented`: `options` | `segmented/index.d.ts:37` |
| Ícones `StopOutlined`, `WarningOutlined`, `RocketOutlined` | já em uso em `web/src/pages/Limites.tsx:177-185` e `web/src/components/BarraUso.tsx:37` |
| `InfoCircleOutlined`, `MenuFoldOutlined`, `MenuUnfoldOutlined`, `SafetyCertificateOutlined` | conferidos em 10/12/2026 em `web/node_modules/@ant-design/icons/lib/icons/*.d.ts` |
| `AppstoreOutlined`, `SettingOutlined` (S8), `ArrowLeftOutlined` e `SearchOutlined` (S10) | `AppstoreOutlined`, `SettingOutlined` e `ArrowLeftOutlined` conferidos em 10/12/2026 em `web/node_modules/@ant-design/icons/lib/icons/*.d.ts`; `SearchOutlined` já em uso em `web/src/pages/Chat.tsx` |

`motion` 13.4.4: só o `layoutId` já em uso em `web/src/components/Shell.tsx:95`. Nenhum gráfico nesta rodada.
