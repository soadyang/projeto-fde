# Revisão da sessão de 13/12/2026

Feita em 14/12/2026, numa sessão nova que não escreveu nada do que revisa, só com os arquivos e o git. Nada foi alterado no repositório além deste arquivo. Nenhum commit, nenhum push, nenhuma chamada a modelo pago, nenhum contêiner tocado.

## Veredito

As contas da pesquisa e do relatório estão certas, com uma exceção (837 pessoas é 838), mas a tag `v1.0` que a banca avalia não contém o passe de correção do custo da máquina, o painel de evals tem 7 casos de falha observada contra os 20 do checklist, e o plano `exemplo-volume` não está pronto para aprovar.

## Problemas, por gravidade

### 1. A tag `v1.0` não contém o commit do passe de correção (decisão do autor, hoje)

A tag `v1.0` aponta para `7dfa8ad`. Ela contém `b6861dc` (a primeira versão do custo da máquina) e não contém `75e0e0f` (o passe de correção, a AD-095, a medição de capacidade e o plano `exemplo-volume`). O `main` também está em `7dfa8ad`. O `75e0e0f` só existe na branch `vitrine-camadas`, local.

Rodado:

```text
git merge-base --is-ancestor b6861dc v1.0   -> está na v1.0
git merge-base --is-ancestor 75e0e0f v1.0   -> NÃO está na v1.0
git log --oneline v1.0..HEAD                -> 75e0e0f
git ls-remote --tags origin                 -> refs/tags/v1.0^{} 7dfa8ad
```

O que a banca lê hoje na `v1.0` (`git diff v1.0 HEAD`):

- `docs/05-relatorio-de-impacto.md` §1 sem a frase do servidor: só o ROI de 50,5%.
- §6 com o texto antigo: faixa de R$ 285,73 a R$ 7.077,36, o computador comprado como referência, "R$ 477,15 (US$ 84,16)" e ROI de 40,2%. São os problemas P1 a P4 do `custo-maquina/review.md`, sem correção: o teto que não é o da decisão, o centavo errado (270,81 + 206,35 = 477,16) e o computador que muda de 8 GB para 16 GB no meio do parágrafo.
- `docs/06-case.md` §7 sem o ROI com a máquina.
- `README.md` sem a medição de capacidade.
- `.specs/STATE.md` sem a AD-094 e a AD-095. O item 124 cita `e0ef080`, um hash que não existe mais (o commit virou `75e0e0f` num rebase).

A AD-095 registra que o autor decidiu trocar a referência para um servidor de datacenter e pôr o ROI de 12,7% no resultado. Essa decisão não está na versão que a banca avalia. Se o autor citar 12,7% na apresentação, o número não estará no repositório da tag.

Correção sugerida, com decisão do autor antes das 18h de 14/12 (AD-089):

- (a) Recomendado: corrigir o problema 4 (838), gerar de novo o `docs/06-case.pdf` (problema 6), rodar a suíte, avançar o `main` e mover a tag de novo. Isso contraria a letra da AD-089 ("a tag se move uma vez"), então pede um sim do autor para esse ato e um registro no STATE.
- (b) Deixar a `v1.0` como está. Nesse caso a apresentação usa os números da tag (50,5%, e 40,2% com o computador comprado) e o autor leva a AD-095 como resposta falada, sabendo que o §6 da tag tem os três defeitos acima.

### 2. Evals: 7 casos de falha observada, contra "pelo menos 20" do checklist

O aulão, página 12: "O painel de evals tem pelo menos 20 casos vindos de falhas observadas". "Entrega incompleta" está na lista de "Reprova direto".

Rodado sobre `evals/casos.jsonl` (campo `origem`):

```text
29 casos
22 "Proposto pelo autor ... não veio de falha observada"   (E01 a E22)
 4 "Falha por desenho F1/F2/F4 ..., registrada em 02/12"   (E23 a E26)
 3 "Teste manual do autor em 09/12/2026 ..."               (E27 a E29)
```

A contagem da sessão anterior (7 de 29) confere. O arquivo é o mesmo na tag. Três pontos tornam a entrega mais fraca do que o 7 sugere:

- E23 a E26 são limites do desenho, declarados em 02/12 antes de qualquer uso. Uma banca rigorosa pode não aceitar como "observada".
- E27 a E29 são dúvidas do autor num teste manual em que a rota estava certa. Nenhuma é falha do switch.
- `docs/04-painel-de-evals.md:101-104` lista E11, E16, E21 e E22 no "Registro de falhas observadas" (03/12), mas a `origem` desses quatro no `casos.jsonl` e a linha 22 do mesmo documento dizem que não vieram de falha observada. O documento se contradiz. Pela leitura mais favorável são 11 casos, ainda abaixo de 20.

A decisão registrada em `custo-maquina/request.md:11` ("só as falhas registradas, vamos tentar chegar no minimo 10") não virou rodada: não há pasta de feature, nem caso novo.

Outro ponto do mesmo indicador: a meta de qualidade é 90% e o medido é 86,2% (README:38). O texto diz isso, mas a banca vai ver uma meta não atingida. E o painel avalia só a rota; nenhum caso avalia a resposta.

Correção sugerida: não inventar falha. Levantar as falhas que já estão registradas com data no STATE, nos `review.md` e nas medições e transformá-las em caso, cada uma com a origem escrita. Uma candidata que vi no STATE: a resposta local que inverteu a nota de débito em q01 e q02 (AD-013, 29/11). As pastas `validacao-externa` e `achados-banca` podem ter outras; não as li. Resolver a contradição das linhas 101 a 104 escolhendo uma das duas leituras. Na banca, dizer o número de frente. Se entrar, depende da mesma decisão sobre a tag do problema 1.

### 3. Prazo do aulão: tudo o que a tag tem depois de 10/12 entrou depois de 12/12

O aulão, página 11: "Tag v1.0 criada e case em docs/" em 12/12, e "A banca avalia a tag v1.0. O que entrar no repositório depois de 12/12 não conta."

Rodado:

```text
git log -1 --before="2026-12-13 00:00 -0300" v1.0   -> e40c976, 10/12/2026 23:10
git rev-list --count e40c976..v1.0                  -> 52 commits (51 em 13/12, 1 em 14/12)
git diff --shortstat e40c976 v1.0                   -> 83 arquivos, 6.216 linhas a mais
tag v1.0: criada em c79970b (13/12, 19:24), movida para 7dfa8ad em 14/12 08:59
```

Não há commit em 11 nem em 12/12. A tag nasceu em 13/12 e foi movida em 14/12, com push forçado. A decisão é do autor e está registrada (AD-061: "quando eu avisar"; AD-089). O risco é a banca aplicar a regra do slide: nesse caso o que vale é `e40c976`. Conferi que `e40c976` já tem as seis entregas, o `evals/casos.jsonl` com 29 casos, a amostra, o `.env.example`, o `CHANGELOG.md` e o README nas nove seções.

Correção sugerida: nada a mudar no repositório. Levar a resposta pronta: a tag é de 14/12, o `CHANGELOG.md` diz isso, e o estado de 10/12 é `e40c976`. Se houver como perguntar à organização se o prazo de 12/12 vale, perguntar antes da banca. Não consegui verificar se o prazo foi relaxado.

### 4. "837 pessoas" está errado: são 838 (só no `75e0e0f`, fora da tag)

`docs/05-relatorio-de-impacto.md:57` e a AD-095 dizem "a partir de 837 pessoas". A conta:

```text
economia por turno de número, no modelo forte, média das 6 da amostra: US$ 0,006965333
por pessoa no mês: 220 × 6/20 × 0,006965333 = US$ 0,459712
385,17 ÷ 0,459712 = 837,85
837 pessoas economizam US$ 384,78  (menos que 385,17)
838 pessoas economizam US$ 385,24  (a primeira que paga)
```

A causa está no teste, `tests/test_relatorio_impacto.py:133`: `int(-(-maquina_usd // por_pessoa))`. Esse idioma de teto funciona com inteiro. Com `Decimal`, `//` trunca para zero (`Decimal(-7) // 2` dá `-3`), então o resultado é o piso. O teste hoje exige o número errado: trocar o texto para 838 faz o teste falhar (rodado, na tabela de mutações abaixo).

Correção sugerida: `math.ceil(maquina_usd / por_pessoa)` no teste, "838" no relatório e na AD-095. E dizer o que o número significa para esta empresa, que hoje fica implícito: 838 é mais que as 200 pessoas, então nesta empresa a rota de número não se paga em tokens. Com 200 pessoas ela economiza US$ 91,94 por mês e o servidor custa US$ 385,17. A frase direta ("a rota de número custa cerca de US$ 293 por mês a mais do que economiza; é o preço da proteção") é mais clara para a banca do que a escala.

### 5. O ROI de 12,7% é honesto, mas tem quatro pontos fracos na defesa

Pôr na mesma frase o ROI sem máquina (50,5%) e com máquina (12,7%) é a escolha certa: esconder o segundo seria pior, e o teste refaz os dois. A conta bate (rodada: US$ 385,17 somados à sustentação dão ROI de 12,7% e payback no 9º mês). O que a banca pode atacar:

- A escolha da máquina. A T4 reservada no Brasil é a única opção em São Paulo abaixo do teto de US$ 579,84. Das 13 linhas de servidor da tabela-resumo, 6 passam do teto. A mesma T4 sob demanda em São Paulo (US$ 652,62) dá ROI de −4,0% e payback no 15º mês (rodado). O relatório dá o teto, mas não diz que metade da faixa o ultrapassa. Sugestão: uma frase, "sob demanda em São Paulo o ROI já é negativo".
- A capacidade. O 12,7% supõe que uma T4 atende a rota de número de 200 pessoas. A pesquisa diz, nas linhas 169 e 213, que não afirma isso. O número do resultado depende de uma premissa que a própria nota não sustenta. Sugestão: escrever "se uma T4 bastar, não medido" junto do 12,7%.
- A adoção mínima. Com a T4, a troca só se paga com 105 pessoas (52,5%), não 73 (36,5%) (rodado). O §5 e o case continuam dizendo 73. O cenário base fica 15 pessoas acima do mínimo. Com a T4 e o turno mais caro do §7 juntos, o ROI cai para 4,9% e o payback vai para o 11º mês (rodado).
- A promessa de segurança. O README diz "instalado na infraestrutura da empresa" e "respondida na máquina, sem sair da empresa". O número do resultado vem de uma máquina alugada na nuvem de um provedor. A pergunta "então o CPF vai para o provedor da nuvem?" é previsível. A AD-095 rebaixou o computador comprado a "máquina da demonstração" e nenhum servidor próprio foi precificado (pesquisa, linha 124). Sugestão: dizer que o preço de nuvem é só a referência de custo de uma GPU de servidor, e que o equivalente em máquina própria não foi levantado.

"Teto da máquina" e "a economia da rota de número paga o servidor" não se contradizem: o primeiro é o custo mensal que zera o ROI da troca inteira (conferido: com US$ 579,84 o ROI dá 0,0% e o payback cai no 12º mês), o segundo compara só os tokens da rota de número com o servidor. Mas as duas frases estão coladas no mesmo item do §6, sem dizer que respondem a perguntas diferentes. Quem lê rápido vê "cabe até US$ 579,84" e logo depois "só se paga com 837 pessoas".

### 6. O `docs/06-case.pdf` não acompanha o `docs/06-case.md` do `75e0e0f`

Rodado com `pypdf`: o PDF não contém "12,7" nem "385,17"; contém "50,5". Na tag isso está coerente, porque o `06-case.md` da tag também não tem a frase. Se o `75e0e0f` entrar na tag, o PDF, que é a entrega 6 pelo aulão (página 8), fica diferente do `.md`. O `request.md` já avisa ("precisa ser gerado de novo pelo autor"). Nenhum teste liga os dois: `tests/test_entregas.py:101` só confere que o arquivo começa com `%PDF-`.

### 7. A medição de capacidade não tem artefato, e a nota se contradiz sobre a fila

- `docs/pesquisa-custo-maquina.md:173-181` apresenta como "Fato, medido" os 15,2 tokens/s, as medianas e os lotes. Não há script nem saída bruta no repositório (`git grep` de "226,7" e "119,6" só acha a própria nota; `medicoes/` só tem 29/11 e 30/11). Refiz a medição em 14/12/2026, com o sim do autor; o resultado está em "Medição de capacidade refeita", abaixo.
- A linha 167 diz que o Ollama, por padrão, responde um pedido por vez e enfileira o resto (o FAQ, relido hoje, diz "other backends default to 1"). A linha 181 diz que ele "atendeu os pedidos simultâneos em paralelo" e que "o limite é a GPU, não a fila". O `docker-compose.yml` não define `OLLAMA_NUM_PARALLEL`. Na medição refeita, a linha 181 não se confirma: os pedidos simultâneos foram atendidos um por vez. Cada resposta foi gerada a cerca de 15 tokens/s, e a soma dos tempos de geração dá o tempo do lote (5 juntos: 65,8 s de geração, lote de 66,7 s). Vale a linha 167, e a "fila do Ollama" do README e da AD-095 está certa. A linha 181 precisa ser corrigida.
- A aritmética da estimativa confere: 200 × 220 × 30% = 13.200; 60 por hora; 317 ÷ 15,2 = 20,9 s; ocupação de 34,8%. O README diz "uma resposta leva uns 15 s" (a mediana, 14,7 s) e a pesquisa usa 21 s (a média). Os dois estão certos, mas o README não diz que é a mediana, e o intervalo medido vai de 2,6 s a 66,4 s.
- O que o README conclui ("numa empresa, a rota de número precisa de um servidor com GPU e de um servidor de inferência") se apoia no pico (10 perguntas em quase 4 minutos), não na média, que é de 35% de ocupação. Está sustentado, desde que seja dito assim.

Correção sugerida: guardar o script e a saída em `medicoes/`, com dado sintético; corrigir a linha 181 da pesquisa (é fila, não paralelo); trocar as medianas da tabela pelas da medição guardada; e no README trocar "uma resposta leva uns 15 s" por uma faixa.

#### Medição de capacidade refeita (14/12/2026)

Rodado nesta revisão, com o sim do autor: subi só o contêiner `chatcorporativocomswitch-ollama-1`, que estava parado, medi e o parei de novo. Mesmo método da nota: `/api/chat` do Ollama direto, `qwen2.5:7b`, as seis perguntas da rota de número de `data/conjunto_medicao.json`, com as mensagens montadas por `switch.medicao._messages` (as perguntas anteriores da conversa como histórico). Nada foi gravado no repositório. O script, a saída e o log estão no scratchpad desta sessão (`capacidade.py`, `capacidade-20261214.json`, `capacidade-20261214.log`), que pode ser apagado: quem for guardar em `medicoes/` precisa copiar ou rodar de novo.

| Item | Pesquisa (13/12) | Refeito (14/12) |
| --- | --- | --- |
| Ollama e modelo | 0.40.19, Q4_K_M | 0.40.19, Q4_K_M: confere |
| Tamanho carregado e parte na GPU | 5,15 GB, 4,2 GB na GPU | 5.152.041.860 bytes, 4.199.263.764 na GPU (82%): confere |
| Um por vez, 12 respostas | média de 317 tokens; mediana de 14,7 s; de 2,6 s a 66,4 s; 15,2 tokens/s | média de 368 tokens; mediana de 19,7 s; média de 24,7 s; de 5,8 s a 77,6 s; 14,9 tokens/s |
| 5 ao mesmo tempo | 1.792 tokens; mediana de 110,9 s; lote em 119,6 s; 15,0 tokens/s | 991 tokens; mediana de 46,5 s; lote em 66,7 s; 14,9 tokens/s |
| 10 ao mesmo tempo | 3.303 tokens; mediana de 112,5 s; lote em 226,7 s; 14,6 tokens/s | 3.273 tokens; mediana de 83,9 s; lote em 215,3 s; 15,2 tokens/s |
| Ler a pergunta e o histórico | de 0,1 s a 1,2 s | de 0,06 s a 0,44 s |

O que se confirma: a vazão somada de cerca de 15 tokens por segundo nos três testes, o tamanho do modelo e a parte que cabe na GPU, e o lote de 10 em quase 4 minutos (215 s). O que não se reproduz: as medianas. Elas dependem do tamanho das respostas, que muda a cada rodada (a mesma pergunta q19 deu 845 e 1.097 tokens), e da ordem na fila. A frase do README "uma resposta leva uns 15 s" fica otimista diante de uma mediana de 19,7 s e de uma média de 24,7 s; uma faixa ("de 5 s a mais de 1 minuto, 20 s na mediana") é mais segura. Com a média refeita, a estimativa de ocupação da nota passa de 35% para 41% da hora (60 × 24,7 s), sem mudar a conclusão.

### 8. O plano `exemplo-volume` não está pronto para aprovar

Lido contra o `request.md`, a AD-069, a AD-070, a AD-094 e o código (`switch/exemplo.py`, `switch/meses.py`, `switch/series.py`, `switch/store.py`).

- A premissa de entrada já venceu. A linha 123 do plano diz que ele "entra na v1.0 só se ficar pronta antes da tag; se não, a banca usa o exemplo de hoje". A tag foi movida em 14/12 às 08:59. Pelo próprio plano, ele está fora da v1.0, a menos que o autor decida mover a tag outra vez (a mesma decisão do problema 1). A demonstração na máquina do autor com código posterior à tag mostraria à banca um exemplo que o clone da tag não gera.
- Volume, perguntas por dia e custo não fecham. Rodei o gerador de hoje num banco temporário (`gerar` com 13/12/2026): 1.030 turnos, 32 pessoas com uso, custo médio de US$ 0,0048 por turno (forte US$ 0,0182; simples US$ 0,0002; número zero). Com "cerca de 10 perguntas por pessoa ativa por dia útil" (linha 124): 32 × 10 × 22 = 7.040 turnos, cerca de US$ 34 por mês. O critério 2 exige de US$ 100 a 250. Para chegar a US$ 150 com a mistura e os tokens de hoje seriam uns 31 mil turnos por mês, 44 por pessoa por dia. O plano não diz qual das três coisas muda: perguntas por dia, tokens por turno ou a fração de turnos na rota forte. O build vai descobrir isso no meio.
- O seletor de 12 meses esconde metade do que se gera. `switch/meses.py:4` (`QUANTOS = 12`) e a AD-070: "Dia", "Semana" e "Mês" mostram só os 12 meses recentes. Os 12 antigos aparecem como uma barra a mais em "Ano" (2025). O critério 3 mede a curva de adoção entre os três primeiros e os três últimos meses dos 24, e nada garante crescimento dentro dos 12 meses que a tela "Mês" mostra. O pedido é "conseguir ver os gráficos". Falta um critério sobre os 12 meses visíveis.
- O mês vazio fica invisível. O autor respondeu "Vazio no 1º dos 24 meses". Esse mês nunca aparece no seletor; o plano admite isso em "Out of scope". Vale confirmar com o autor que ele sabe que não vai ver o mês vazio em tela nenhuma.
- "Registros" e a lista de conversas não têm critério. `_registros` (`switch/api.py:1082`) devolve todos os eventos do mês num JSON só, sem limite: de 7 mil a 31 mil linhas por mês, conforme o item acima. `Store.conversations` (`switch/store.py:838`) também não tem limite: com 2 a 8 turnos por conversa e umas 200 perguntas por mês, cada pessoa ativa fica com algumas centenas a mais de mil conversas na lateral, o contrário do que a linha 129 pretende. As duas coisas estão em "Assumptions" como não confirmadas. Deviam ser critério com número (tempo de resposta e tamanho) ou um teto de volume decidido antes do build. Não medi no browser: o volume não existe.
- Tempo da suíte e da geração. Hoje a geração leva 0,09 s para 1.030 turnos (rodado). Na mesma proporção, 100 mil turnos levam cerca de 9 s e 430 mil, cerca de 38 s, acima dos 30 s da linha 128. A fixture `banco` de `tests/test_exemplo.py:60` gera a cada teste, e cinco arquivos de teste usam o gerador (41 testes só nos dois `test_exemplo*`). Sem a troca para uma geração por sessão, a suíte de 6 minutos pode dobrar. Isso está só como suposição não confirmada; devia ser critério.
- A data dos critérios está errada. A linha 68 diz que os números valem para "13/12/2026, como o teste fixa `HOJE`". Os testes fixam `HOJE = date(2026, 11, 30)` (`tests/test_exemplo.py:21`, `tests/test_exemplo_entrar.py:16`). Com 30/11, a janela vai de 2024-12 a 2026-11, e os exemplos dos critérios 1 e 10 ("2025-01 sem turno", "Ano mostra 2025 e 2026") não valem.
- Critérios não testáveis como escritos: o 8 ("mais uma reserva", sem dizer quanto) e o 10 ("barras em todos os períodos com uso" não diz por qual resposta da API se confere). O 16 ("nenhuma palavra dos nomes do elenco medido") é testável, mas vai barrar palavras comuns se algum nome do elenco coincidir com uma.
- Faltam na lista de documentos a mudar: o docstring de `switch/exemplo.py:3` e os testes que afirmam 12 meses.

O que está bom: o desenho reaproveita o gerador, não toca no banco medido, mantém as situações da AD-069 (critério 7), e os critérios 2, 4, 5, 6, 9, 11 e 13 são testáveis pelo banco gerado. A AD-094 bate com as respostas do autor.

### 9. Lacunas do teste do custo da máquina

Rodado: script descartável que troca um trecho do relatório do `75e0e0f` e chama `conferir`.

| Mutação | Resultado |
| --- | --- |
| ROI com o servidor 12,7% → 12,8% | pega |
| Payback 9º → 10º | pega |
| R$ do servidor errado, US$ certo | pega |
| Servidor trocado por outro da tabela (US$ 383,98) sem refazer o ROI | pega |
| Servidor fora da tabela (US$ 400,00) | pega |
| Teto + 1 centavo | pega |
| Máximo da faixa trocado | pega |
| Mínimo da faixa = computador comprado | pega |
| Frase do cenário de 30%: negativo → positivo | pega |
| "hipótese" tirada do resultado | pega |
| Escala 837 → 836 | pega |
| Escala 837 → 838, o valor certo | pega, e não devia (problema 4) |
| "hipótese" tirada do §6 | **passa** |
| "T4 reservada por 1 ano no Brasil" → "L4 sob demanda nos EUA" | **passa** |
| "ligado o mês inteiro" → "em horário comercial" | **passa** |
| Teto "no cenário de 60%" → "de 80%" | **passa** |
| Data da pesquisa trocada | **passa** |

Regra por regra: o ROI e o payback com o servidor, o teto, a faixa ligada à tabela da pesquisa e a frase do cenário de 30% falhariam com o número errado. A escala falha com o número certo. O teste não confere a descrição do servidor (só o valor em dólar), a palavra "hipótese" no §6, nem o cenário do teto. E nenhum teste lê os números do custo da máquina em `docs/06-case.md`: o case repete R$ 2.183,76, 12,7% e o 9º mês sem ligação com o relatório.

### 10. Processo

- A rodada `custo-maquina` passou de três arquivos sem `plan.md` (o `request.md` registra). Problema concreto que isso causou: sem critério escrito, a primeira entrega calculou um teto que não era o da decisão (P1 do `review.md`), e o passe de correção virou uma segunda construção (escala, capacidade, case, README, AD-095, 10 arquivos) que nenhum revisor viu. O `review.md` cobre só `b6861dc`. O erro dos 837 nasceu nesse trecho sem revisão.
- O `75e0e0f` mistura duas rodadas: o passe de correção do custo da máquina e o plano `exemplo-volume` com a AD-094.
- O aulão (página 8) pede `src/` para a entrega 3. O repositório usa `switch/` e `web/`, e a seção Equipe aponta a entrega 3 para `docs/03-sistema.md` "e este repositório". Baixo, mas quem procurar `src/` não acha.
- O aulão (página 7) pede de três a cinco indicadores. O README tem seis.
- `docs/02-contrato-de-sucesso.md:19,26` segue dizendo "Não há preço de máquina da empresa", sem citar a faixa da AD-095. Não está errado; fica atrás do relatório.

## O que conferi e está certo

Rodado:

- `python -m pytest tests/test_relatorio_impacto.py tests/test_readme.py tests/test_casos.py`: 35 passando, 0,23 s.
- Suíte inteira (`python -m pytest`), no `75e0e0f`: 1146 passando, 2 avisos de depreciação, 5min09s.
- Todas as contas em `Decimal`, num script no scratchpad:
  - Aluguel: as 9 linhas de hora × 730 e × 220 e as conversões por R$ 5,6696 batem com a tabela. A pesquisa converte o dólar exato, não o arredondado.
  - Reserva: 2.709 ÷ 12 = US$ 225,75 (R$ 1.279,91); 4.622 ÷ 12 = US$ 385,17. O real da reserva no Brasil é R$ 2.183,74 pelo valor exato e R$ 2.183,76 pelo arredondado; a nota diz qual usa.
  - Compra: 8.047,61 ÷ 36 = R$ 223,54; 9.749,00 ÷ 36 = R$ 270,81; energia de R$ 206,35 (730 h) e R$ 62,19 (220 h); totais de R$ 429,89, 285,73, 477,16 e 332,99, e os dólares deles.
  - Tarifa: 19,86 bi ÷ 22.590 GWh = R$ 0,879; 24,34 bi ÷ 28.159 GWh = R$ 0,864; 1,131 ÷ 0,879 = 1,287.
  - ROI: custo por turno de US$ 0,0094; os três cenários (−15,6% e 18º mês; 50,5% e 6º mês; 87,2% e 4º mês); líquido de US$ 6.958,08 (R$ 39.449,53); adoção mínima de 73 pessoas; turno mais caro com 37,0% e 7º mês.
  - Com a máquina: 12,7% e 9º mês com US$ 385,17; teto de US$ 579,84 (R$ 3.287,46), que dá ROI de 0,0% e payback no 12º mês; 40,2% e 7º mês com US$ 84,16 (o número da tag).
- Fontes reabertas em 14/12/2026:
  - Azure Retail Prices API, `Standard_NC4as_T4_v3`: `eastus` US$ 0,526 por hora, reserva de US$ 2.709 (1 ano) e US$ 5.198 (3 anos); `brazilsouth` US$ 0,894, US$ 4.622 e US$ 8.930. A reserva vem com `unitOfMeasure` "1 Hour", como a nota diz. Igual à pesquisa.
  - AWS, o arquivo público de preço (publicação de 11/12/2026): `g4dn.xlarge` 0,526 e 0,894; `g6.xlarge` 0,8048 e 1,368; `g5.xlarge` 1,006 e 1,71; `g6f.xlarge` 0,2375 e 0,40371; 4 vCPU e 16 GiB. Igual à pesquisa.
  - RunPod: L4 de 24 GB a US$ 0,69 por hora (Secure) e US$ 0,44 (Community); reserva só por contato com vendas. Igual.
  - Hetzner GEX45: RTX PRO 4000 Blackwell SFF, 24 GB, € 214,00 por mês, € 209,00 de instalação, € 0,3429 por hora, HEL1. Igual.
  - Loja, produtos 1046452 e 1021363: R$ 8.047,61 e R$ 9.749,00 à vista, com os parcelados da nota. No primeiro, os "8 GB" aparecem só no resumo automático da página, não na ficha técnica: a nota trata como 8 GB e avisa.
  - FAQ do Ollama: `OLLAMA_NUM_PARALLEL` "other backends default to 1" e fila de 512. Igual à citação (ver o problema 7 para o que a medição mostra).
  - Google Cloud, no navegador (a leitura automática voltou sem a tabela): `g2-standard-4` a US$ 0,706832276, 0,558397485 (CUD de 1 ano) e 0,402894397 (3 anos), com Iowa selecionada; T4 a US$ 0,35 e US$ 0,22 por GPU, e a página diz que a GPU se soma ao custo da instância. Igual.
  - ANEEL, `samp-2026.parquet` (gerado em 15/11/2026), baixado para o scratchpad e somado com o filtro da nota (Comercial, CATIVO, Regular, janeiro a setembro): B3 com 22.590 GWh e R$ 19,864 bilhões de receita de energia e bandeiras, R$ 0,8793 por kWh; todos os subgrupos com 28.159 GWh e R$ 24,337 bilhões (energia, bandeiras, demanda e ultrapassagem), R$ 0,8643 por kWh. Outubro tem 26 distribuidoras, como a nota diz; setembro tem 102 das 103, o que a nota não diz. Igual.
  - O acréscimo de tributos, que a nota marca como "não reproduzido", se reproduz no mesmo arquivo: somando ICMS (R$ 4,508 bilhões), COFINS (R$ 0,963 bilhão) e PIS/PASEP (R$ 0,207 bilhão) à receita do B3, dá R$ 25,542 bilhões ÷ 22.590 GWh = R$ 1,1307 por kWh. Em todos os subgrupos, R$ 1,1083. A nota pode trocar a ressalva pela conta.
  - NVIDIA: comunicado de 15/04/2025 com US$ 429, US$ 379 e US$ 299; página do produto com 180 W, 600 W de potência de sistema e "Starting at $XXX.XX". Igual.
  - Placar do llama.cpp (aberto em 01/08/2025, Llama 2 7B Q4_0, sem flash attention): 90,94; 63,86; 46,38; 43,72 e 131,66 tokens/s. Igual.
- Contagem dos evals: 29 casos, 7 com origem em falha observada, 4 com `falha_conhecida`. Placar de 25 de 29 conforme o README e o painel.
- Regras do projeto e da organização:
  - Termos da origem (`git grep` com a lista do `CLAUDE.local.md`) nos arquivos versionados: nada nos commits `b6861dc` e `75e0e0f`. Os quatro achados no repositório são de antes e não são nome de empresa: o nome de uma fonte num plano antigo e num índice de fontes de uma skill, e a citação da lista num `review.md`.
  - Segredo: só o `.env.example`, com as variáveis vazias. Nenhum padrão de chave nos arquivos versionados. O `.mcp.json` modificado e não commitado referencia a chave por variável de ambiente, sem valor.
  - Dado pessoal: e-mails no domínio `empresa.ficticia` e de exemplo; CPF e CNPJ fictícios. O e-mail pessoal do autor aparece 8 vezes em arquivos versionados, por escolha dele.
  - Hospedagem externa: a pesquisa nomeia provedores só como referência de preço, diz na linha 5 e na 209 que não recomenda provedor nem lugar, e o relatório e o case não citam nome de provedor. Dentro da regra.
- Aulão, página 8: `README.md`, `docs/01`, `02`, `04`, `05`, `06-case.pdf`, `evals/casos.jsonl`, `data/amostra-sintetica.csv`, `.env.example` e `CHANGELOG.md` existem na tag. O README segue a ordem das nove seções, e a primeira frase declara "Produto". A seção Equipe dá dono a cada entrega. Cada indicador tem baseline, meta e medido.
- Dados, segurança, ROI e governança: presentes. Amostra sintética de 20 linhas; falhas F1 a F5 declaradas e o indicador de proteção (0 de 4); ROI em três cenários com teste; handover com rito mensal, alertas e dono. O ponto fraco é evals (problema 2).

Só lido, não rodado: o `docker-compose.yml` e o código de `switch/` citado acima. O PRD não foi lido nesta revisão; a precedência dele foi conferida só pelo que o STATE e o `CLAUDE.md` citam.

## O que não consegui verificar

- Se o sistema sobe "seguindo a seção Como rodar, sem ajuda": não rodei o Compose.
- O desempenho de "Registros" e da lista de conversas com o volume do plano: o volume não existe.
- Se a organização da certificação mantém o prazo de 12/12 do slide.
- As telas no browser: nenhuma tela mudou nas duas rodadas revisadas.
