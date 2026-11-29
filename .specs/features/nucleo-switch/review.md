# Review

Não fecha. Os commits `1d9ce22`, `d07a266` e `3d2de55` entregam as fatias S1, S2 e S3 do plano. `python -m pytest` passou, 41 testes. A página `/uso` em 1280×800 mostra o novembro que está no banco e, pelo controle de mês, um outubro vazio. Quatro coisas ficam fora do que o pedido e o plano pedem: um PDF curto sem palavra-chave cai na rota simples quando o cache do anexo expira, um pedido curto com "compareço" cai na rota forte, o histórico compartilhado do setor não está no repositório, e o teste que deveria travar a medição fora de `usage_events` não olha esse banco. O conjunto ainda mede "Reescreva o documento..." como rota de número.

## Request

**"Começa o plano da primeira fatia no spec-lean."** O plano está em `.specs/features/nucleo-switch/plan.md`, aprovado em 2026-11-29 com "eu aprovo o plano". Os três commits constroem as fatias S1, S2 e S3 desse plano.

**"Lê o PRD e o AGENTS.md."** O núcleo do PRD está no código: três rotas, duas passagens, ponto de empate, frase de segurança e a página do administrador com tokens e custo por pessoa e por setor. Limite, bônus, página do gestor, economia estimada e tela própria de registro ficaram de fora, como o plano marca em Out of scope e como a regra de corte do PRD separa a fila. O stack segue o `AGENTS.md`: Open WebUI, LiteLLM, Ollama, switch na frente, demo local, sem base de RAG (`BYPASS_EMBEDDING_AND_RETRIEVAL`), chave só em variável (`.env.example` com valor vazio).

Arquivos citados no pedido:

- `docs/diagramas/jornada-da-mensagem.html` descreve as três rotas e o registro sem texto, que o switch faz, e a raia de limite, que o plano deixou na fila.
- `docs/pesquisa-modelo-pago.md` fixa US$ 4 / US$ 20 por milhão a partir de 01/12/2026. `switch/pricing.py` usa essa tabela para `strong-gemini`.

## Screen

`.specs/features/nucleo-switch/captures/` não tem arquivo. O plano diz que não havia captura vinculante e marca o viewport 1280×800. Abri `http://127.0.0.1:8765/uso` nesse tamanho.

O banco real tem 3 turnos, todos de Ana Lima no Financeiro, em 2026-11 (367, 375 e 675 tokens, custo 0). Não gravei turno e não apaguei linha. O `init()` do processo chegou a abrir esse banco; a contagem continuou 3.

Novembro, página servida pelo banco: a frase de segurança é a do PRD, caractere por caractere, em três linhas que terminam por volta de x=754 dentro dos 1280. Empresa: 1417 tokens, US$ 0,00, número 1, simples 2, forte 0, "A empresa não tem teto.", "custo da máquina não incluído". Setores: Financeiro com uso, Jurídico e RH com 0 tokens, US$ 0,00 e "nenhum uso neste mês". Pessoas do Financeiro: Ana Lima 1417, Bruno Dias 0, Helena Prado 0. Modelo: `local-qwen`, 1417 tokens, 3 turnos. Registros: os três turnos, com motivo e tokens, sem texto de pergunta.

Troquei o mês no controle. O browser chamou `GET /api/uso?month=2026-10&user_email=admin@empresa.ficticia`. A empresa foi a 0 tokens e US$ 0,00, os três setores ficaram com "nenhum uso neste mês", modelos e registros ficaram vazios, e a frase de segurança permaneceu. A URL passou a `month=2026-10`.

`/uso?user_email=ana@empresa.ficticia` e `/api/uso` sem identificação responderam 403, `{"detail":"Só o administrador vê o uso da empresa."}`, sem 1417 e sem a frase.

O mês com custo pago, entrada recusada e anexo recusado não existe no banco. Substituí `fetch` no browser, sem gravar no SQLite, e o painel mostrou 800 tokens, US$ 0,006, "Máquina no mês: US$ 400,00", RH com "nenhum uso neste mês", e registros "turno / forte", "entrada recusada" e "anexo recusado".

Corte horizontal: em 1280×800, `documentElement.scrollWidth` e `clientWidth` ficaram iguais (1265). Uma célula de 400 caracteres levou a tabela de registros a 4450 px de scroll interno, com a página ainda em 1265. O critério 13, nesse viewport, segura.

Não subi o Docker. A frase no chat está em `WEBUI_BANNERS` no compose, no formato que a documentação do Open WebUI descreve, e o loader externo está em `PUT {EXTERNAL_DOCUMENT_LOADER_URL}/process`, que é o contrato documentado.

## Rules

Para cada critério, o teste e o que acontece se a regra estiver errada.

1. CPF ou CNPJ formatado na mensagem, no anexo ou num turno anterior escolhe `numero`, `local-qwen`, um motivo e uma chamada. `test_formatted_cpf_in_the_message_is_numero`, `test_formatted_cnpj_in_the_message_is_numero`, `test_cnpj_only_in_the_attachment_names_the_attachment`, `test_cpf_in_an_earlier_turn_stays_on_numero`, `test_placeholder_cpf_format_is_numero` e `test_unformatted_digits_do_not_take_the_number_route` quebram se esses casos mudarem de rota, modelo ou motivo. `test_number_route_is_answered_once_and_stored_without_the_text` e `test_earlier_turn_keeps_the_number_route` quebram se a API chamar o modelo duas vezes, ignorar o histórico ou gravar o CPF. CPF só no anexo e CNPJ só no histórico estão no código e no conjunto (q09). Nenhum teste nomeia esses dois ramos: a suíte continuaria verde se só um deles sumisse, desde que outro caso ainda produzisse `numero`.

2. Pedido curto e direto, sem anexo, até 200 caracteres e sem as palavras do plano, escolhe `simples`. `test_short_direct_request_is_simples` quebra se a frase de 48 caracteres deixar de ser `simples`. `test_keyword_and_long_message_and_attachment_are_forte` quebra se "contrato", 201 caracteres, ou a pergunta curta com o PDF "Contrato..." deixarem de ser `forte`. Esse teste do PDF usa o cache acabado de encher e um texto que contém "contrato". Ele continua verde quando o cache não casa e o PDF não tem palavra-chave (problema 1). "Como compareço à reunião?" não aparece em teste nenhum (problema 2). Das palavras do plano, o teste isolado é "contrato". "parecer" ou "relatório" podem sair da lista e a suíte continua verde.

3. O resto escolhe `forte`, `strong-gemini`, motivo "nenhum dos dois". Os asserts de `forte` e `strong-gemini` nos testes do critério 2 quebram se esses exemplos forem para o modelo local.

4. A resposta é 200 no formato OpenAI, com e sem stream, com rodapé de rota, motivo, modelo e tokens, e um `turn` sem o texto. O custo é 0 no local e o preço oficial no forte. `test_number_route_is_answered_once_and_stored_without_the_text` quebra se o rodapé, o total, o conjunto de colunas ou o custo 0 mudarem, ou se o CPF ou a resposta entrarem na linha. `test_stream_carries_the_same_footer` quebra se o stream perder o rodapé. `test_strong_route_uses_the_official_price` e `test_official_gemini_table_on_real_tokens` quebram se 500 de entrada e 200 de saída deixarem de custar 0,006. Uma coluna de texto a mais quebra `set(columns) == COLUMNS`.

5. Pessoa sem permissão no setor, ou o administrador, recebe 403 antes do modelo, com `access_denied` e sem texto. O gestor no próprio setor recebe 200. `test_denied_sector_and_admin_stop_before_the_model` quebra se o modelo for chamado nas recusas, se o status deixar de ser 403, se o texto da pergunta aparecer no banco, ou se o gestor do Financeiro deixar de receber 200. O teste não lê o `sector_id` da recusa. O código grava o setor do modelo pedido.

6. Arquivo que não é PDF de texto recebe 422 com a frase combinada, `attachment_rejected` e sem o conteúdo. PDF com texto recebe 200 e `page_content`. `test_text_pdf_is_extracted_and_other_files_are_refused` quebra se XLSX, PNG, PDF vazio ou PDF com `Content-Type: text/plain` deixarem de ser 422, se a frase mudar, se o conteúdo entrar no banco, ou se o PDF com texto deixar de devolver `page_content`.

7. Com o compose, a pessoa vê a frase e consegue mandar uma pergunta de cada rota no Open WebUI, com rota e tokens no histórico do setor. `test_compose_shows_the_security_phrase_and_the_three_routes_setup` quebra se a frase sumir do `docker-compose.yml` ou se faltar uma das flags e o modelo `ollama_chat/qwen2.5:7b` / `gemini/gemini-4-carbon`. A frase está em `WEBUI_BANNERS`, que é a variável documentada. O teste continua verde se o nome da variável mudar e a frase continuar no arquivo. Também continua verde sem os canais `#financeiro`, `#juridico` e `#rh` (problema 3). Não liguei os containers.

8. Falha do LiteLLM responde 502 com a frase combinada, sem turno. `test_gateway_failure_is_502_without_a_turn` quebra se o status, a frase ou a gravação mudarem. `test_network_error_becomes_gateway_error` quebra se um `ConnectError` deixar de virar `GatewayError`.

9. O administrador vê a frase, os totais, setor, pessoa, modelo e os registros, sem texto de conversa. `test_admin_sees_ana_turns_and_rh_stays_empty` quebra se os 800 tokens, US$ 0,006, a frase, o RH vazio ou a ausência do administrador na lista mudarem, ou se um campo de texto entrar no JSON. A página de novembro no browser confere com os 3 turnos do banco (1417 tokens).

10. Setor sem turno no mês mostra 0, US$ 0,00 e "nenhum uso neste mês". O mesmo teste quebra se Jurídico ou RH, no mês sem turno deles, ganharem número ou perderem a frase. No browser, Jurídico e RH em novembro e os três setores em outubro mostram isso.

11. Sem valor da máquina, a página mostra "custo da máquina não incluído". O mesmo teste quebra se a frase sumir quando o parâmetro vem vazio. `test_month_filter_changes_every_figure` quebra se `machine_monthly_usd=400` ainda mostrar a frase de ausência. O browser mostrou a frase no novembro real.

12. Colaborador, gestor ou pedido sem administrador recebe 403, sem os números. `test_other_profiles_cannot_read_usage` quebra se algum desses casos devolver 200 ou o corpo com 800, "0,006", a frase ou "Financeiro". No browser, Ana e o pedido sem e-mail deram 403 sem 1417.

13. O filtro de mês chama `GET /api/uso?month=` e atualiza totais, tabelas e registros, sem corte horizontal em 1280×800. `test_month_filter_changes_every_figure` quebra se a API ignorar o mês: novembro 800, outubro 50 no seed, 2020-01 tudo zero. Esse teste não executa o JavaScript. Ele continuaria verde se o `change` do input sumisse e o HTML ainda contivesse a string `fetch("/api/uso?"`. No browser o `change` chamou a API e o painel trocou 1417 por 0. O corte horizontal, medido, não aconteceu.

14. Os números saem só de `usage_events`. Setor com uso vem antes do vazio, com empate por nome. Pessoa ordena por tokens, com empate por nome. `test_used_sectors_sort_by_name_and_ahead_of_empty_ones` quebra se o setor vazio vier na frente ou se o empate alfabético entre Jurídico e RH inverter. `test_tied_people_sort_by_name_not_by_email` quebra se o empate de tokens seguir o e-mail, ou se 90 tokens deixar de vir na frente de 40. `test_admin_sees_ana_turns_and_rh_stays_empty` quebra se a recusa semeada com 9999 tokens entrar no total da empresa: o total esperado é 800.

15. `data/conjunto_medicao.json` tem 20 perguntas, ao menos 3 conversas de mais de um turno, as três rotas e um contrato sem CPF nem CNPJ. `test_dataset_covers_twenty_questions_three_routes_and_a_contract` quebra se a contagem, o número de conversas multi-turno, o conjunto de rotas ou o contrato sem número falharem. Rodei o classificador no arquivo: simples q01, q02, q06, q11, q12, q13; número q03, q04, q08, q09, q10, q19, q20; forte q05, q07, q14, q15, q16, q17, q18. O contrato sem número é q07. O teste continua verde com q20 na rota de número (problema 4), porque as outras perguntas ainda cobrem as três rotas.

16. As duas passagens gravam json e md, com o custo lado a lado, o par de respostas só da rota simples, e a rota de número fora da qualidade. `test_two_passes_price_the_switch_and_pair_only_the_simple_route` quebra se a passagem A não for toda `strong-gemini`, se a B não seguir o modelo da rota, se um id `numero` entrar em `quality`, se um id `simples` faltar, se o custo divergir de 100+50 tokens no preço oficial, ou se o markdown da qualidade trouxer o CPF ou o CNPJ de exemplo.

17. A medição não grava em `usage_events`. `test_measurement_does_not_write_usage_events` abre outro arquivo, em `tmp_path / "data" / "switch.db"`, grava um turno lá e conta de novo depois do comando. `switch/medicao.py` não importa o store e não recebe esse caminho. Se a medição passasse a gravar em `data/switch.db`, o teste continuaria verde (problema 5). O código de hoje não abre o banco.

18. O ponto de empate mostra o extremo 100% forte, a mistura "escolha do autor", a faixa em tokens e turnos, e a máquina descontada por pessoa. Se a máquina sozinha passa da licença, a frase aparece, sem divisão por zero e sem token negativo. Sem máquina, a frase e a parcela 0. `test_breakeven_for_the_table_price_and_a_machine` quebra se US$ 400 / 200 deixar de dar US$ 2, saldo US$ 18, 1.800.000 tokens e 1.800 turnos. `test_machine_above_the_license_does_not_divide` quebra se US$ 5.000 gerar token na licença de US$ 20 ou se a frase de excesso sumir. `test_omitted_machine_is_named_and_counted_as_zero` quebra se a parcela deixar de ser 0 ou se a frase sumir. O teste da medição ainda confere que o custo por token do extremo forte é o custo medido da passagem A dividido pelos tokens dela.

19. Dataset ruim ou `employees <= 0` sai com código 2. Falha no meio sai com código 1, com o id da pergunta e a passagem. `test_bad_dataset_and_employees_exit_2` quebra se arquivo ausente, JSON quebrado ou `--employees` 0 e -1 deixarem de sair com 2 e a mensagem no stderr. `test_gateway_failure_names_the_pass_and_the_question` quebra se a terceira chamada, ao falhar, sair com 0, sem "p1" e "passagem B", ou gravar arquivo. O outro teste, com falha na primeira chamada do conjunto real, quebra se o stderr perder "q01" ou "passagem A".

## Problems

### 1. PDF curto sem palavra-chave vai para a rota simples quando o cache não casa

O critério 2 diz que pergunta curta com PDF anexo, sem CPF nem CNPJ, é `forte`.

`PUT /process` guarda o texto em memória por 120 segundos, por e-mail (`CACHE_TTL` em `switch/api.py`). O chat só trata o arquivo como anexo se esse texto aparecer inteiro na mensagem e o prazo não tiver passado (`AttachmentCache.match`). Fora isso, a pergunta e o texto do PDF viram uma mensagem só. Com até 200 caracteres e sem uma palavra da lista, `switch.router.decide` escolhe `simples` e `local-qwen`.

Reproduzi com `TestClient` e um banco temporário, fora de `data/switch.db`. Extraí "Prestacao de servicos entre as partes por doze meses.", esvaziei o cache (o mesmo efeito do prazo de 120 segundos) e mandei "Qual o prazo?" mais esse texto. Juntos, 68 caracteres. A resposta foi rota simples, motivo "pedido curto e direto", modelo `local-qwen`. Com o cache cheio, a mesma mensagem foi rota forte, `strong-gemini`.

`test_text_pdf_is_extracted_and_other_files_are_refused` não pega esse caso: o PDF de teste contém "Contrato" e o cache está cheio.

### 2. "Compareço" cai na rota forte

A lista do plano é de palavras. `switch/router.py` procura cada uma como trecho. "compare" está dentro de "compareço".

`decide("Como compareço à reunião?", None, [])` devolve `forte`, "nenhum dos dois", `strong-gemini`. O mesmo vale para "Como compareco a reuniao?". É um pedido curto, sem anexo e sem CPF. Nenhum teste usa essa frase, então a suíte continua verde.

### 3. O histórico compartilhado do setor não foi construído

A porta 3 do plano é três modelos e três canais, `#financeiro`, `#juridico` e `#rh`, com acesso por grupo. O critério 7 pede a resposta com rota e tokens no histórico do setor. O PRD diz que quem tem entrada no setor lê as conversas dele.

O switch expõe `setor-financeiro`, `setor-juridico` e `setor-rh`. Procurei canal, grupo e `#financeiro` no repositório: a ocorrência de produto está no plano. Não há script, compose nem seed que crie os canais ou os grupos. Duas pessoas do mesmo setor não passam a ver o mesmo histórico pelo que foi entregue. O teste do compose não cita canal, então continuaria verde.

### 4. "Reescreva o documento..." entra na medição como rota de número

q19 e q20 estão na mesma conversa `avulsas` em `data/conjunto_medicao.json`. q19 traz um CPF. q20 é "Reescreva o documento em linguagem simples.", que sozinha cairia em `forte` pela palavra do plano. Com o histórico, o classificador devolve `numero`, "havia CPF na conversa anterior". A passagem B mede essa pergunta no modelo local, custo zero, e ela fica fora do par de qualidade. O ponto "escolha do autor" usa essa mistura. O teste do conjunto só exige que as três rotas apareçam em algum lugar, então continua verde.

### 5. O teste do critério 17 não olha o banco que a regra nomeia

O critério 17 diz que `usage_events` em `data/switch.db` fica igual depois de `python -m switch.medicao`, inclusive se a chamada falhar no meio.

`test_measurement_does_not_write_usage_events` abre outro arquivo, em `tmp_path / "data" / "switch.db"`, grava um turno lá e conta de novo depois do comando. `switch/medicao.py` não importa o store e não recebe esse caminho. Gravar em `data/switch.db` deixaria o teste verde. O comando, hoje, não escreve nesse banco: a proteção é o código, não o teste.

### 6. Mensagem que começa com "### Task:" não passa pelas rotas nem pelo registro

`switch/api.py` manda esse prefixo para `local-qwen` com `record=None`. Não há rodapé e não há `turn`. O compose desliga a geração de título do Open WebUI. Uma pergunta de pessoa que comece com esse prefixo segue o mesmo atalho. `test_interface_task_is_not_a_turn` exige esse desvio: se a rota e o registro voltassem a valer para o prefixo, o teste quebraria.
