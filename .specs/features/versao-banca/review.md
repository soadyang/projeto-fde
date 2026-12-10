# Revisão: versão da banca (R1 e R2, S1 a S12)

Revisão de 10/12/2026, subagente novo do Opus 5.5, sobre os commits `796ff89..2c0c410` e o `plan.md` com a linha **Review** ainda sem commit. Nada no código, no banco ou no git foi alterado por esta revisão.

## Veredito

**Aprovado com correções.** Os 72 critérios do plano estão implementados e nenhum bloqueia a tag. Achei três problemas que pedem o passe de correção, os itens 1 a 3: os três são de documento ou de registro, nenhum de código. Os itens 4 a 12 são menores e ficam a critério do autor.

## O que foi rodado

- `python -m pytest` na raiz: **751 passed**, 2 warnings, em 188 s.
- `npm run typecheck` em `web/`: passou, sem erro. Não rodei `npm run build`, para não reescrever o `web/dist` que a cópia de pé serve.
- Browser (MCP `playwright`) na cópia de `http://127.0.0.1:8001`, com banco descartável, `SWITCH_USD_BRL=5.6696`. Usei 1440×900 e 390×844, nos modos claro e escuro, como Bruno (87%, alta), Carla (154%, bloqueio), Ana, Helena (gestora do Financeiro), o gestor do Jurídico e o administrador. A troca de pessoa foi feita pelo `POST /api/trocar` da demo.
- Os estados que o banco não tem foram simulados no browser com `page.route`. Nada foi gravado:
  - faixa "media" (60%) no chat, em `GET /api/conta`;
  - equipe com 30 pessoas, uma delas desativada, e equipe vazia, em `GET /api/equipe`;
  - um turno novo no chat, em `POST /api/conversas/{id}/turnos`, porque o gateway não responde nesta cópia;
  - cotação ausente, com os campos `_brl` tirados de `indicadores`, `simulador`, `modelos`, `uso` e `registros`;
  - falha de `GET /api/como-funciona` (500).
- Critérios 1 a 32: um segundo subagente refez as contas e mutou cópias de `docs/05`, `README.md`, `data/amostra-sintetica.csv` e `evals/casos.jsonl` na pasta temporária da sessão, para ver se cada teste falha. Os resultados estão abaixo.
- Capturas: a pasta `.specs/features/versao-banca/captures/` não existe. O plano cita as capturas de 09/12 fora do repositório (`Usuario_Bruno_Dias_img01` a `img06`), como "evidência do estado de hoje, não como desenho de destino". Comparei `img03` (chat), `img04` (Uso) e `img05` (Registros) com a tela de hoje no mesmo estado, o do Bruno a 87%. Os quatro pontos lidos errado em 09/12 mudaram:
  - Uso: "acima de 80%" agora é etiqueta vermelha com `WarningOutlined`, e a barra é vermelha.
  - Chat: barra, etiqueta e nota "Só a rota forte gasta este limite…".
  - Registros: "entrada 1.160 · saída 2.416 · total 3.576", e "nenhum dos dois" sublinhado, com a dica no mouse e no foco.
  - Limites: "gestor" aparece como texto secundário com ícone, sem pílula.

## Problemas

### 1. O CHANGELOG não traz o que a R2 mudou (critério 26, parcial). Médio

A entrada de 10/12 do `CHANGELOG.md` lista só S1 a S4. As fatias S5 a S12, commitadas no mesmo dia, ficam de fora: o real na tela, a cor do limite, o menu em grupos que recolhe, o (i), a busca na equipe e no registro, o mês e os tokens da conversa. O resumo da `v1.0` também não cita nenhuma delas. A banca lê esse arquivo para saber o que mudou até a tag.

Evidência: `CHANGELOG.md`, seção "10/12/2026".

### 2. O STATE não registra S4 a S12. Médio, de processo

O único item novo do `.specs/STATE.md` no intervalo é o 80, do commit `4f9f4dd`, e ele cobre só S1 a S3. O CLAUDE.md, em "Fim da sessão", pede que o que mudou fique escrito no `plan.md`, no `review.md` ou no STATE. O que mais faz falta lá:

- o sim do S5;
- os hashes do `data/switch.db`;
- os campos de API acrescentados no build;
- o que ficou para a R3.

O sim do S5 e os hashes estão só na mensagem do commit `7a34a51` e no **Settled mid-build** do plano. Os campos de API estão só na tabela Surface do plano.

### 3. Números do antigo relatório de impacto se perderam na divisão (critério 20, parcial). Médio-baixo

As sete seções do pacote documental sobreviveram, mas três dados da seção "Relatório de impacto" do arquivo removido não estão em nenhum `docs/0*.md`, no glossário nem no README:

- o ponto de empate da rota simples (13.616.747 a 20.425.121 tokens);
- a faixa "escolha do autor" (1.759.140 a 2.638.710 tokens);
- o custo da passagem 2 por rota (forte US$ 0,181916, simples US$ 0,00621).

O `docs/02:34` traz só a faixa da rota forte. O critério pede "sem perder seção". A seção existe, mas parte do conteúdo ficou para trás.

### 4. No relatório, três valores saem só em dólar (critério 9). Baixo

O critério 9 pede cada valor em real primeiro e em dólar ao lado. Três ficam só em dólar: "Licença … US$ 20,00" (`docs/05:40`), "licença de US$ 20" (`:64`) e o "US$ 0,233138 em 17 turnos" (`:14`). O teste do critério 10 não alcança esses três, nem os reais da tabela de indicadores (bloco 2). O critério 10 não pede isso. Mesmo assim, um real errado ali passaria sem o pytest avisar: o subagente mutou um deles e o teste passou.

### 5. Em "Uso", a frase do aviso de 80% não segue a cor da faixa. Baixo

No Início e no chat, "Aviso: você atingiu 80%…" sai em vermelho, com ícone. Em "Uso", a mesma frase sai em preto, sem ícone (`web/src/pages/Uso.tsx:519`). O critério 37 fala de barra e etiqueta, e essas batem nas quatro telas. Mas o motivo do critério foi justamente a leitura diferente entre Início, chat e Uso em 09/12. Capturas: `.playwright-mcp/rv-bruno-uso-light.png` e `rv-bruno-inicio-light.png`, fora do git.

### 6. Em "Indicadores", baseline e meta ficam só em dólar. Baixo

O valor em destaque de cada cartão está em real, e cumpre o critério 44. As linhas "Baseline" e "Meta" logo abaixo continuam só em dólar: "US$ 0,492972", "até US$ 0,0123", "US$ 20 a 30". O README escreve essas metas em real (R$ 0,13975 e R$ 0,069872). Quem compara as duas telas na demonstração lê duas moedas para o mesmo indicador.

### 7. A cotação aparece com duas precisões. Baixo

A tela escreve "cotação de R$ 5,67". Os documentos e o `.env` usam 5,6696. A conta usa o valor inteiro, então o número não muda. Só que quem confere tela contra documento vê dois valores.

### 8. `docs/03-sistema.md` descreve o menu de antes da S8. Baixo

As linhas 18 a 24 listam as telas por perfil sem os grupos e as abas do menu novo.

### 9. Referências à origem dentro de `.specs/` (critério 27). Baixo, decisão do autor

Nenhum arquivo de produto (docs, README, código, CHANGELOG) cita a origem. Em `.specs/`, versionado, aparecem:

- "sem referência ao [nome da origem]" (`.specs/STATE.md:160`, item 80, novo neste intervalo);
- o caminho da pasta de origem e uma expressão que a nomeia (`plan.md:456,458` e `STATE.md:153-154`, já presentes antes de `796ff89`).

O critério só permite "analise-banca.md, seção X". "FDE" aparece em `docs/02:12,76`, em `docs/06:30` e no badge do README. É nome de papel e já existia antes; só vira problema se identificar a origem.

### 10. Escolhas do build que o plano não previa. Baixo

O mês de "Uso" e de "Registros" usa `Select`, com a lista vinda do `switch` (`web/src/components/Mes.tsx`). O plano previa `DatePicker picker="month"`. A troca é defensável, porque tira a conta de data do front, e o Surface registra `meses` e `mes_titulo`. Mas a tabela Sources não registra `Select`, que já era usado nos filtros de Tipo e Rota.

### 11. Detalhes visuais. Baixo

- Na lista da equipe, a etiqueta "desativada" corta o nome ("Pessoa Test…"), visto com a resposta simulada de 30 pessoas.
- A barra do chat escreve "5405 / 6200 tokens (87%)", sem ponto de milhar. "Uso" escreve "5.405 / 6.200". O texto vem de `conta.texto` e já era assim em `img03`.

### 12. O que o pedido nomeia e esta entrega não traz. Informativo

O pedido (B) inclui "perfil" e "Indicadores mais ricos". O (C) traz nomes de rota, ranking de temas, SSO e recuperação de senha, e gestão de modelos. Pelas respostas 1b e 8 do autor, todos foram para a R3, que "ganha plano próprio" depois da `tlc-prd`. Esse plano ainda não existe em `.specs/features/`, e a tag é em 12/12. Isso não é defeito desta rodada, mas o pedido não sai inteiro na tag se a R3 não fechar.

## Critérios, um a um

Legenda: **ok** quando atendido e conferido, **parcial** quando atendido em parte, com o problema citado. Onde o critério nomeia uma regra, digo se o teste falharia com a regra errada.

| # | Resultado | Evidência |
| --- | --- | --- |
| 1, 2 | ok | Oito blocos na ordem; 70 linhas exatas, o limite |
| 3 | ok | Medido e "hipótese" separados (`docs/05:14,31-45`) |
| 4 | ok | Refeito à mão: 60% → 50,50% no 6º mês; 30% → −15,63% no 18º; 80% → 87,18% no 4º. Os reais com 5,6696 batem centavo a centavo |
| 5 a 8 | ok | `docs/05:47-53`, `:57-60`, `:64`, `:70` |
| 9 | parcial | Problema 4 |
| 10 | ok, o teste pega | ROI de 51% à mão, captura de 100%, payback trocado, cotação trocada, implantação de 7.000: todos falham. Não pega o real do bloco 2 |
| 11 | ok | Os três `.docx` aparecem como ignorados |
| 12, 13, 17 a 19 | ok | `README.md` |
| 14 | ok | Igual a `GET /api/indicadores` nesta cópia: 25 de 29, 6 de 7, R$ 0,053328 e R$ 0,508801. Não é o banco preparado de 09/12, mas bate com o STATE, item 74 |
| 15 | ok | Sete variáveis, porta 8000, oito e-mails, `docker compose up --build` |
| 16 | ok, o teste pega | Tirar uma variável, ou citar `user_email` ou `X-OpenWebUI-User-Email`: falha |
| 20 | parcial | Problema 3 |
| 21 | ok, o teste pega | Marcador injetado em cada um dos nove arquivos: acusado |
| 22, 23 | ok | Oito campos na ordem; os números de 09/12 no case, no contrato e no checklist |
| 24 | ok | PDF exportado pelo Chromium (Skia/PDF); só as duas exceções novas no `.gitignore` |
| 25 | ok, o teste pega | Custo, tokens ou rota trocados numa linha da amostra: falha |
| 26 | parcial | Problema 1 |
| 27 | ok no produto | Ressalvas em `.specs/`: problema 9 |
| 28, 29 | ok | E23 a E29 com origem e data; E23 é o CPF sem pontuação, simples, grave, `falha_conhecida` false |
| 30 | ok, o teste pega | Sem `gravidade`, id repetido, categoria fora da lista, "média" com acento: acusados |
| 31 | ok | Tela: "25 de 29 (86,2%)", "9 de 9", E01 a E29. O teste exige que os casos que erram sejam exatamente os de falha conhecida |
| 32 | ok | `run_casos` dá a mesma rota de cada linha de `docs/04:26-54`. Nenhum teste prende o placar escrito ao calculado (o critério não pede) |
| 33, 34 | ok, só lido | Commit `7a34a51`: o sim do autor no plano, banco igual antes e depois (131072 bytes, SHA-256 `de4890ba…8d0c`). O Compose e o `data/switch.db` não foram abertos nesta revisão, como pedido |
| 35 | ok | Na cópia, custo por pessoa de `GET /api/uso` = soma dos eventos de `GET /api/registros` para as sete pessoas, como admin. Nas telas, real e dólar com "estimado" e a cotação |
| 36 | ok, o teste pega | `tests/test_faixa.py:61-86`: 49, 50, 79, 80, 99, 100 e 154 pela API, em conta, início e uso. Mudar um limiar quebra |
| 37 | ok | Bruno (alta), Carla (bloqueio), Helena e Ana (baixa) e a faixa média simulada: mesma cor no Início, no chat, em Uso (próprio e lista do gestor) e em Limites, claro e escuro. No cartão amarelo do escuro, os tons do claro |
| 38 | ok | `StopOutlined` com "bloqueado"; `WarningOutlined` com "acima de 80%" |
| 39 | ok | Helena em Limites: "gestor" com ícone, sem pílula |
| 40 | ok, o teste pega | `test_faixa.py:108-124`, no registro, no turno aberto e na linha 2 do envio |
| 41 | ok, o teste pega | `test_faixa.py:128-156`: a dica de cada motivo gravado, `null` no bloqueio, o motivo sem mudança |
| 42 | ok | Dica no mouse em Registros e no chat; o motivo é focável (`tabIndex=0`) |
| 43 | ok | Nota na barra; `test_faixa.py:160` |
| 44 | ok | Real em destaque no chat, em Uso, em Registros, em Indicadores, no Simulador e em Modelos. "Limites" não mostra dinheiro, então o critério não se aplica lá. Ressalva: problema 6 |
| 45 | ok | Sem cotação (simulado): 0 "R$" nas cinco telas, só dólar |
| 46 | ok | O front só formata contagem de token; nenhum cálculo de dinheiro em `web/src` |
| 47, 48 | ok | Admin, gestor e colaborador com 5, 5 e 4 itens, na ordem e com as abas pedidas |
| 49 | ok | "Como funciona" recolhido no fim do Início do gestor, abre no lugar |
| 50 | ok | `#/simulador`, `#/modelos`, `#/limites` (admin em Configurações, gestor em Equipe) e `#/mcp` abrem no grupo e na aba certos; `#/inicio` do admin dá o 403 |
| 51 | ok | Trocar a aba muda o endereço; "voltar" volta à aba anterior |
| 52 | ok | Recolhida com 80 px, o nome em dica ("Uso"), o botão vira "Expandir menu", e continua recolhida depois de recarregar |
| 53 | ok | Setas: de 360 a 220 px. Arrastar: 300 px, lembrado depois de recarregar |
| 54 | ok | Com 390 px, a lateral é `fixed` por cima, sem alça e sem botão de recolher, e fecha ao navegar |
| 55 | ok, o teste pega | `tests/test_ajuda.py` lê o `RouteKey` de `routes.tsx`; uma chave sem ajuda falha |
| 56 | ok | (i) nas 14 telas do admin e do gestor. Com `/api/como-funciona` em 500, nenhum (i) aparece e a tela segue de pé. O toque abre com 390 px |
| 57 | ok | O Tab chega ao (i), que abre com o foco e fecha com Esc |
| 58 a 60 | ok | Lista com nome, "3 conversas" e "desativada"; "BRUNO" acha o Bruno; "xyz" dá o vazio com o texto e "Limpar a busca"; a pessoa escolhida fica marcada e as conversas abrem ao lado. `tests/test_equipe_busca.py` cobre a regra no `switch` |
| 61 | ok | 30 pessoas (simulado): a lista rola dentro do bloco, com a busca à vista |
| 62 | ok | Equipe vazia (simulado): "Nenhuma conversa na equipe." |
| 63, 64 | ok, o teste pega | API: o gestor do Financeiro com `pessoa=carla` recebe 0; a Ana com `pessoa=bruno` recebe 0; `ANA` devolve só a Ana; `modelo=gpt` dá 422 "Modelo desconhecido.". `tests/test_registros_busca.py` cobre recorte, contagens e alcance |
| 65 | ok | Admin: "ANA" dá 3 linhas e as contagens recortadas. O colaborador não vê o campo de pessoa |
| 66 | ok | Novembro e outubro: o subtítulo muda e o vazio do mês aparece |
| 67 | ok | Painel com quando, quem, setor, tipo, rota, motivo com a dica, modelo, tokens e custo; nenhum texto de conversa |
| 68 | ok, o teste pega | `tests/test_conversa_tokens.py:63-90` (1602, prévia de 140) |
| 69 | ok | "Esta conversa: entrada 1.219 · saída 4.186 tokens" ao abrir. Com o turno simulado, a linha troca pelo valor da linha 2. A soma no `switch` está em `test_conversa_tokens.py:109-120` |
| 70 | ok | "qua, 09/12, 10:44 · 5.405 tokens" |
| 71 | ok | A prévia aparece no mouse |
| 72 | ok | Em Uso: número, simples e forte com ícone, e a forte em amarelo, como no chat |

## O que não foi verificado

- A passagem dos documentos pela `humanizer`. Não dá para conferir.
- O app no Compose, na porta 8000, e o `data/switch.db` real. Ficaram fora, como pedido. O critério 34 foi lido no commit.
- Um turno de verdade pelo gateway. Nesta cópia ele não responde; o turno foi simulado.
- Firefox, WebKit e leitor de tela.
- `npm run build`, para não mexer no `web/dist` que a cópia serve.
