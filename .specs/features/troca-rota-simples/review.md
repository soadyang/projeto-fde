# Review

**Verdict:** Fecha no comportamento. Os três commits depois de `8d02d38` fazem o que o pedido, já com a resposta `sem-limite`, e o plano pedem. `python -m pytest` na raiz passou 70. O único furo é o teste do critério 8: não falharia se `gemini/gemini-3.1-flash-lite` estivesse na entrada errada. Em `litellm/config.yaml` o par está certo.

Commits: `66cef46` (S1, critérios 1–8), `e48d4b7` (S2, critérios 9–13), `5b25737` (S3, critérios 14–17). Antes desta revisão, a única mudança fora desses commits é a linha `**Review:** sent at 5b25737` em `plan.md`. Não há pasta `captures/`. O plano não marca viewport.

Como cheguei lá: li o pedido frase a frase, o plano e o diff `8d02d38..HEAD`. Rodei `python -m pytest -p no:cacheprovider`. A página `/uso` do repositório foi gerada com `create_app` num banco temporário, fora do repositório, e aberta em `http://127.0.0.1:8765` a 1280×900. Esse banco e o servidor temporário foram apagados no fim. `data/switch.db` foi só lido (`mode=ro`). Não enviei pergunta ao switch da porta 8000, não reiniciei o LiteLLM e não recriei container.

## Request

O pedido desta rodada era escrever o plano e não implementar naquela sessão. O que está em `main` é o plano aprovado com "aprovo" em 2026-11-29. As frases que continuam valendo para o código:

- A rota simples sai de `local-qwen` e o proxy declara `gemini/gemini-3.1-flash-lite`, no nome `cheap-gemini`. `switch/router.py` devolve `cheap-gemini` em `pedido curto e direto`. `litellm/config.yaml` tem `model_name: cheap-gemini` com `model: gemini/gemini-3.1-flash-lite` e `api_key: os.environ/GEMINI_API_KEY`.
- "Ela passa a gastar o limite da pessoa" não vale mais. A resposta no mesmo `request.md` troca isso pela opção `sem-limite`, e o plano registra a AD-014. O código consulta o limite só quando `decision.route == "forte"` (`switch/api.py`). Sem teto, sem limite ou aos 100%, a rota simples responde 200 e o gasto forte não se move.
- A economia do turno novo é o preço do forte menos o custo gravado. `_estimate` em `switch/usage.py` já fazia essa conta e não entrou no diff. O turno novo grava o custo de `cheap-gemini`, então a diferença muda. Turno antigo com custo zero continua valendo o preço inteiro do forte.
- A rota de número segue em `local-qwen`, custo `0.000000`.
- A frase de segurança não mudou. Não há diff nela. No banco temporário, o texto da página é o da constante, caractere por caractere.
- Sem `machine_monthly_usd`, a página segue com "custo da máquina não incluído" e sem saldo. Vi isso nos quatro meses do banco temporário.
- `python -m switch.medicao` não rodou. `medicoes/20261129T204522561359.md` continua com "Resposta na máquina" e não está no diff. O código do relatório novo usa "Resposta na rota simples:".
- O diff do proxy é só `litellm/config.yaml`. Não há mudança em `docker-compose.yml`, canais, menu do Open WebUI, uso de preparação, push, pull request, merge ou deploy. Não há valor de chave no diff.
- O banco vivo continua com os quatro turnos de antes: dois `simples` / `local-qwen` e dois `numero` / `local-qwen`. Nada foi regravado.

O switch e o LiteLLM que estão no ar são anteriores a esses commits. O container `projetofde-switch-1` está de pé há 13 horas; `projetofde-litellm-1`, há 11. O S1 é de 2026-11-29 22:34. Dentro do switch, `switch.router` não tem `CHEAP_MODEL` e `decide` de um pedido curto devolve `simples` / `local-qwen`. `GET /uso` nesse processo responde 404, e o `api.py` de lá não contém "uso". O arquivo montado em `/app/config.yaml` já tem `cheap-gemini`, mas `GET /v1/models` do LiteLLM lista só `local-qwen` e `strong-gemini`. O plano deixa recriar o Docker e reiniciar o LiteLLM para um sim separado. Isso não é defeito dos commits.

## Screen

Não havia captura para pôr ao lado, nem viewport no plano. Abri a página gerada pelo código do repositório a 1280×900. O Open WebUI em `http://127.0.0.1:3000/` mostrou a tela de login. Não entrei. O aviso de segurança fica depois do login, e uma pergunta ao vivo gravaria `usage_events` no banco da porta 8000. O rodapé está nos testes, com gateway falso.

No banco temporário, administrador:

- Setembro de 2026, turno simples novo de 500+200 a `0.000425` e um turno forte de custo zero no mesmo mês: "Rota simples: US$ 0,005575 estimado", "Rota de número: US$ 0,00 estimado", "Total bruto: US$ 0,005575 estimado", "custo da máquina não incluído". Não há "Saldo estimado". O forte não entrou na soma.
- Outubro, turno simples antigo com custo zero: "Rota simples: US$ 0,006 estimado".
- Agosto, turno de número de 1000+500 com custo zero: "Rota de número: US$ 0,014 estimado".
- Novembro, as duas linhas na tabela Modelos: `cheap-gemini`, 700 tokens, `US$ 0,000425`, 1 turno; `local-qwen`, 700 tokens, `US$ 0,00`, 1 turno.
- A frase de segurança, lida do parágrafo da página, é a do plano inteira.

Ana, colaboradora, no mesmo novembro: "1400 tokens no mês", "Seu gestor ainda não definiu o seu limite.", as duas linhas de turno com `cheap-gemini` e `local-qwen`, sem `US$` e sem "estimado". A coluna de custo não está na tabela dela.

## Rules

1. Rota simples. `test_short_direct_request_is_simples` falharia se "Qual a diferença entre nota de débito e crédito?" não fosse `simples` / `cheap-gemini` / "pedido curto e direto". `test_keyword_and_long_message_and_attachment_are_forte` falharia se a mesma frase com anexo fosse `simples`, ou se "Revise este contrato..." não fosse `forte` / `strong-gemini`. `test_formatted_cpf_in_the_message_is_numero` falharia se "Confira o CPF 123.456.789-00" não fosse `numero` / `local-qwen`.

2. Rodapé e custo gravado. `test_simple_route_records_the_cheap_rate` falharia se o corpo não tivesse "Rota: simples", "Motivo: pedido curto e direto" e "Modelo: cheap-gemini", se `model_id` não fosse `cheap-gemini`, ou se o custo gravado não fosse `0.000425` para 500+200 e `0.000000` para 0+0. O custo gravado e `cost_usd("cheap-gemini", ...)` são os dois comparados a esse literal: se divergirem, o teste falha. `test_stream_carries_the_same_footer` falharia se o stream perdesse "Modelo: cheap-gemini".

3. Limite parado. `test_strong_route_stops_without_a_cap_or_a_limit` falharia se "Qual o prazo de emissão?" não fosse 200 com `cheap-gemini` para Ana sem limite e para Helena em setor sem teto, se o gasto deixasse de ser 0, ou se o simples gravasse `blocked_by_limit`. `test_strong_route_blocks_at_one_hundred_percent` falharia se, com Ana em 1050/1000, o simples não fosse 200, se `spent_strong_tokens` deixasse de ser 1050, se o percentual deixasse de ser 105, ou se "Revise este contrato" já estourado não fosse 429 com "Você atingiu 100% do seu limite mensal na rota forte. Peça aumento ao gestor do seu setor."

4. Número. `test_number_route_is_answered_once_and_stored_without_the_text` falharia se a chamada não fosse `local-qwen` ou se o custo gravado não fosse `0.000000`. O teste do critério 3 falharia se esse turno movesse o gasto forte.

5. `### Task:`. `test_interface_task_is_not_a_turn` falharia se o modelo não fosse `local-qwen`, se o corpo tivesse "Rota:", ou se nascesse um turno.

6. Frases. `test_limit_phrases_stay_character_for_character` falharia se alguma das sete frases mudasse na constante. Os testes de HTTP comparam o 429 com essas constantes e o rodapé com "Limite do mês (rota forte): ". Mudar o texto da constante falha o primeiro. Servir outra frase falha o segundo. A página continua com a forma antiga, minúscula, "o administrador ainda não definiu o teto do setor", que já era `NO_CAP_PAGE`. A frase do critério, com O maiúsculo e ponto, é a do 429.

7. Falha do modelo. `test_gateway_failure_is_502_without_a_turn` falharia se o status não fosse 502, se o detalhe não fosse "Não foi possível obter resposta do modelo agora. Tente novamente.", se a chamada não fosse `cheap-gemini`, ou se um turno fosse gravado.

8. Config. `test_compose_shows_the_security_phrase_and_the_three_routes_setup` falharia se faltasse `model_name: cheap-gemini` ou `model: gemini/gemini-3.1-flash-lite`, ou se uma linha `api_key` não fosse `os.environ/GEMINI_API_KEY`. Não falharia se esses dois trechos estivessem em entradas trocadas: as asserções são substrings soltas. No arquivo, os dois estão no mesmo item, nas linhas do `model_name: cheap-gemini`.

9. Economia. `test_recorded_cost_sets_the_savings_and_models_keep_their_lines` falharia se o turno novo não fosse "US$ 0,005575 estimado", se o antigo não fosse "US$ 0,006 estimado", se o de número não fosse "US$ 0,014 estimado", ou se o forte de setembro entrasse no total. Os três rótulos terminam em "estimado". A página temporária mostrou os mesmos três textos.

10. Máquina ausente. `test_estimate_splits_simple_and_number_and_skips_the_strong_route` falharia se `machine_notice` mudasse, se "Saldo estimado" aparecesse no HTML antes do `<script>`, ou se `estimated_net_usd` viesse preenchido. Nas quatro páginas temporárias a frase estava lá e o saldo não.

11. Segurança. Em `tests/test_usage.py`, `body["safety"] == SAFETY` e `html.count(SAFETY) == 1` falhariam se a frase mudasse ou sumisse da página. `test_compose_shows_the_security_phrase_and_the_three_routes_setup` falharia se o banner do Compose mudasse. O parágrafo lido no browser é essa frase, inteira.

12. Colaborador. `test_each_profile_sees_only_its_own_usage` falharia se `/api/uso` ou `/uso` da Ana contivesse `US$`, `cost_usd` ou `cost_label`. `test_registros` falharia se `/api/registros` ou a página dela contivesse `cost_usd` ou `cost_label`. `test_strong_route_blocks_at_one_hundred_percent` falharia se o percentual deixasse de ser 105 depois de um turno simples de 100 tokens. A página temporária da Ana não tem `US$` nem "estimado".

13. Linhas de modelo. O teste do critério 9, para `admin@empresa.ficticia` e `gestor.financeiro@empresa.ficticia`, falharia se faltasse `cheap-gemini` com custo `0.000425` e um turno simples, ou `local-qwen` com custo `0.000000` e um turno simples. As asserções de HTML são substrings; quem falha se o custo trocar de modelo é o JSON. Na página, a tabela lia `cheap-gemini` / `US$ 0,000425` e `local-qwen` / `US$ 0,00`.

14. Extremo. `test_simple_extreme_sits_between_strong_and_author` falharia se a ordem não fosse "100% na rota forte", "100% na rota simples", "escolha do autor", se a frase dos 20.000.000 a 30.000.000 tokens mudasse, ou se faltasse "custo da máquina não incluído". O texto renderizado põe o aviso numa linha própria, antes dos cenários. A linha do extremo segue com "Na licença de US$ 20,00, o saldo pago por uso é US$ 20,00." A frase pedida está no texto.

15. Custo da passagem B. `test_pass_b_prices_one_simple_turn_at_the_cheap_rate` falharia se o custo da rota simples não fosse `0.000425`, se os tokens não fossem 700, ou se o custo por token do extremo não fosse esse custo dividido por 700. Zero, preço do forte, ou dividir por todos os tokens da passagem falhariam.

16. Rótulo. `test_report_labels_the_simple_answer_and_leaves_number_out` falharia se a linha não fosse "Resposta na rota simples:" mais a resposta, se "Resposta na máquina" continuasse no relatório novo, ou se a pergunta de número `n1` caísse na seção de qualidade.

17. Sem tokens simples. `test_simple_extreme_says_zero_without_simple_tokens` falharia se, com só um turno forte, a linha "100% na rota simples:" não contivesse "o custo medido por token é zero".

## Problems

O teste do critério 8 não amarra o par. Em `tests/test_compose.py`, `test_compose_shows_the_security_phrase_and_the_three_routes_setup` exige que o arquivo contenha `model_name: cheap-gemini` e, à parte, `model: gemini/gemini-3.1-flash-lite`. Um config com o flash-lite na entrada de `strong-gemini` e o carbon na de `cheap-gemini` continuaria passando. O `litellm/config.yaml` do repositório não está assim: os dois ficam no mesmo item, com `api_key: os.environ/GEMINI_API_KEY`.
