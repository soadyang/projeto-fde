# Review

**Verdict:** Não fecha. As cinco fatias estão em `main`, de `892954d` a `a70d21c`, os 62 testes passam, e `/uso` e `/registros` em 1280×800 cumprem o plano, com uma falha: a página `/uso` do gestor não mostra o custo da máquina nem a frase de quando ele falta.

O único arquivo fora desses commits, antes desta revisão, é a linha `**Review:**` de `plan.md`. Não há pasta `captures/`. O plano registra viewport `1280x800` e nenhuma captura vinculante. A comparação abaixo é com os estados do plano, nessa medida.

Como cheguei lá: `python -m pytest` na raiz (62 passed). As telas abriram em `http://127.0.0.1:8099`, com `SWITCH_API_KEY=review-key` e `SWITCH_DB_PATH` em `C:\Users\Yang Oliveira\AppData\Local\Temp\fila-review\switch.db`. Esse banco foi criado do zero com `Store`, fora do repositório. `data/switch.db` e os processos nas portas 8000, 4000 e 3000 não foram alterados. Para ter pessoa bloqueada, pessoa acima de 80%, pessoa a 79%, setor sem teto e turnos de número e simples, gravei eventos nesse banco temporário. Os turnos da rota forte foram gravados com custo real zero, para a economia estimada denunciar se eles entrassem na conta. No fim, o formulário da página alterou só esse banco: teto do RH para 4000, bônus de 500 para Ana e limite de Bruno para 1200.

## Request

O pedido desta rodada era escrever o plano e deixar o build para outra sessão. O build que está em `main` é o plano aprovado com "aprovado." em 2026-11-29. As frases do pedido que continuam valendo para o código:

- O núcleo não foi refeito. O diff depois de `4432926` não mexe em `switch/router.py`, `switch/medicao.py`, `switch/pricing.py` nem em `.specs/features/nucleo-switch/plan.md`. Os testes do núcleo continuam passando. O que mudou em `tests/test_api.py` é `_grant`, para a rota forte de teste ter teto e limite antes de chamar o modelo.
- `python -m switch.medicao` não rodou de novo. Não há medição nova.
- O Compose não recria `#financeiro`, `#juridico` nem `#rh`. A única mudança em `docker-compose.yml` é o link no `WEBUI_BANNERS`, com a frase de segurança intacta. O teste `test_compose_shows_the_security_phrase_and_the_three_routes_setup` trava a frase e o link. Não recarreguei o container da porta 3000.
- Chave e senha não entraram no diff.
- As perguntas 1 e 2 do PRD seguem abertas no plano. `machine_monthly_usd` continua opcional e, para o administrador, a tela diz "custo da máquina não incluído" quando o valor não vem. A pergunta 3 não foi reaberta.
- A ordem dos commits é a do plano aprovado: S1 teto, limite, gestor, três perfis, contador e 80% (`892954d`); S2 bloqueio aos 100% (`c0ba438`); S3 economia (`3d8b6e7`); S4 registros (`802ad7a`); S5 bônus (`a70d21c`).

## Screens

Não havia captura para pôr ao lado. Em 1280×800, `documentElement.scrollWidth` ficou igual a `clientWidth` em `/uso` do administrador, do gestor e da colaboradora, e em `/registros` dos dois primeiros. A tabela larga rola dentro de `.table-scroll`. No gestor, a tabela de pessoas mede 1339×1064 por causa dos campos de limite e bônus. Em `/registros` do administrador, a tabela passa 5 pixels (1069×1064) e a página não.

O que a tela mostrou, no banco temporário, mês `2026-11`:

- Administrador em `/uso`: empresa sem teto, "custo da máquina não incluído", economia `US$ 0,0064` / `US$ 0,014` / `US$ 0,0204`, Financeiro `Teto 10000 · distribuído 3000 · reserva 7000`, Jurídico e RH. Ana `1050 / 1000 (105%) bloqueado`, Bruno `850 / 1000 (85%) acima de 80%`, Helena `790 / 1000 (79%)` sem a marca de 80%. RH com "o administrador ainda não definiu o teto do setor". Com `machine_monthly_usd=100` no HTML, a página do administrador troca o aviso pela linha "Máquina no mês" e pelo saldo; conferi o HTML servido.
- Gestor financeiro: só Financeiro, sem Jurídico, Igor ou RH, com formulário de limite e de bônus. Economia do setor `US$ 0,006` e `US$ 0,014`, que é só o turno simples e o de número de Ana. Os três turnos fortes do setor, com custo zero, somariam cerca de `US$ 0,01076` se entrassem na conta. Não entram.
- Ana, mesmo com `machine_monthly_usd=100`: `1050 / 1000 tokens (105%)`, "bloqueado", o aviso dos 80%, os próprios turnos, nenhum `US$`.
- Carla, lida no HTML do mesmo servidor: "Seu gestor ainda não definiu o seu limite."
- Lúcia, gestora do RH sem teto, no mesmo HTML: "o administrador ainda não definiu o teto do setor", e também sem a frase da máquina.
- `/registros` do administrador: colunas Quando, Quem, Setor, Tipo, Rota, Motivo, Modelo, Tokens, Custo, do mais novo ao mais antigo, sem texto de pergunta. Filtrar "bloqueado por limite" deixou uma linha e pôs `event_type=blocked_by_limit` na URL. Filtrar rota número deixou o turno de Ana e pôs `route=numero` na URL.
- `/registros` de Ana: as mesmas colunas sem Custo, só as linhas dela, sem `US$`.

Os formulários, no banco temporário: teto 2000 no Financeiro mostrou "Já estão distribuídos 3000 tokens neste setor." e o teto seguiu 10000. Salvar teto 4000 no RH passou a linha para `Teto 4000 · distribuído 0 · reserva 4000`. Bônus de 500 para Ana levou a reserva de 7000 para 6500 e o limite dela para `1050 / 1500 (70%)`. Salvar limite 1200 para Bruno levou a reserva para 6300 e a linha dele para `850 / 1200 (70%)`.

O rodapé do chat não foi aberto no Open WebUI. Uma pergunta forte ao vivo chamaria o modelo na porta 4000. O rodapé está coberto pelo pytest, com gateway falso.

## Problem

A página `/uso` do gestor omite o custo mensal da máquina. O critério 12 pede, para administrador e gestor, os valores estimados por rota e a frase "custo da máquina não incluído" quando `machine_monthly_usd` não vem, e, quando vem, o custo da máquina e o saldo.

O JSON do gestor está certo. `GET /api/uso?user_email=gestor.financeiro@empresa.ficticia&month=2026-11` devolve `machine_notice` "custo da máquina não incluído" e `estimated_net_usd` nulo. Com `machine_monthly_usd=100`, devolve `machine_label` "US$ 100,00" e `estimated_net_label` "-US$ 99,98 estimado".

O HTML não. Em `switch/page.py`, `_machine` só é chamado dentro do bloco `company` (`render_painel`, por volta das linhas 31–45). `present` em `switch/usage.py` tira `company` do gestor. A seção de economia imprime as rotas e, se houver, o saldo. Não imprime a linha da máquina. O JavaScript de `renderPainel` repete o mesmo recorte. No browser, a página da Helena sem o parâmetro mostra as três linhas estimadas e não mostra a frase. Com `machine_monthly_usd=100`, mostra "Saldo estimado: -US$ 99,98 estimado" e não mostra "Máquina no mês". A página da Lúcia tem o mesmo buraco.

`test_estimate_splits_simple_and_number_and_skips_the_strong_route` olha a frase e a linha da máquina só no HTML do administrador. Para o gestor, olha `estimated_gross_label` no JSON. O teste continua passando com a página do gestor assim.

## Rules and tests

1. Migração. `test_migration_keeps_the_four_real_events` falharia se os 4 eventos sumissem, se teto ou limite do elenco não nascessem `NULL`, se entrasse coluna de texto, se `blocked_by_limit` fosse recusado ou se `event_type='outro'` passasse. O schema antigo do teste é montado na hora, com as colunas do núcleo, e a migração real do arquivo `data/switch.db` não é o que o teste executa. O arquivo vivo só é lido, para conferir que segue com 4 linhas.

2. Teto. `test_cap_cannot_fall_below_what_is_already_distributed` falharia se 5000 fosse aceito, se o 422 não citasse 6000, se 6000 não deixasse reserva 0, se o gestor recebesse 200, ou se teto negativo passasse.

3. Limite no próprio setor. `test_gestor_distributes_limits_inside_the_reserve` falharia se a reserva não fechasse com o teto, se 3001 para Bruno fosse gravado, se Igor, o administrador ou Bruno recebessem 200, se `null` não devolvesse a reserva, ou se um setor sem teto aceitasse limite. A frase de setor sem teto vem da constante `NO_CAP`: mudar o texto só nela não falha o teste. Trocar a frase de um papel pela de outro falha, porque cada papel tem a sua constante.

4. Rota forte sem teto ou sem limite. `test_strong_route_stops_without_a_cap_or_a_limit` falharia se o status não fosse 429, se o LiteLLM fosse chamado, se "contrato" fosse gravado, se número ou simples não respondessem 200, ou se Ana, Helena sem teto e Helena sem limite recebessem a mesma frase. As três frases são as constantes de `switch/limits.py`. Reescrever as três no mesmo lugar não falha o teste. Hoje elas são as do plano: "Seu gestor ainda não definiu o seu limite.", "O administrador ainda não definiu o teto do setor." e "Defina seu limite na página de uso antes de usar a rota forte."

5. Contador e aviso aos 80%. `test_only_the_strong_route_spends_the_limit_and_eighty_warns` falharia se o turno simples gastasse limite, se 799/1000 mostrasse aviso, ou se 800/1000 saísse sem o contador literal e sem `WARNING`. O formato do contador está escrito no teste. O texto do aviso é a constante `WARNING`, igual à frase do plano. O caso de 79% usa `stream: true` e o de 80% usa `stream: false`; os dois passam por `footer()`. O teste não falharia se só o fluxo com `stream: true` perdesse o aviso aos 80%. Também não há asserção de "sem limite definido" nem de "setor sem teto" no rodapé. Essas duas frases estão em `usage_counter`.

6. Virada do mês. `test_next_month_starts_at_zero_and_keeps_the_limit` falharia se dezembro ainda mostrasse 900, se o limite deixasse de ser 1000, ou se o percentual não fosse 0. Novembro continua 900 e 90%.

7. Três perfis em `/uso`. `test_each_profile_sees_only_its_own_usage` falharia se o gestor visse Jurídico, RH ou Igor, se o JSON ou o HTML da Ana tivesse `US$`, `cost_usd` ou `cost_label`, se faltasse o e-mail e a resposta não fosse 403, ou se, depois de gravar teto e limite pela API, a página não mostrasse os números novos. O teste grava pela API e só então lê o HTML. Um botão desligado passaria. No browser, Salvar teto, Salvar limite e Dar bônus atualizaram a tela. O teste não mede 1280×800. A página, nessa medida, não corta na horizontal.

8. Bloqueio aos 100%. `test_strong_route_blocks_at_one_hundred_percent` falharia se o turno que sai de 950 para 1050 fosse barrado, se o seguinte não fosse 429, se o gateway fosse chamado de novo, se "MARCA-BLOQUEIO" ou "contrato" entrasse no banco, ou se a Helena recebesse a frase da colaboradora. `test_a_zero_limit_blocks_the_first_strong_question` falharia se limite 0 deixasse a primeira pergunta forte passar. Isso também pega uma comparação `>` no lugar de `>=`. O aviso no turno que chega a 105% não é assertado. `usage_counter` liga o aviso em `pct >= 80`.

9. Número e simples com a rota forte bloqueada. O mesmo teste do critério 8 pede 200 em "Confira o CPF 123.456.789-00" e em "Qual o prazo de emissão?", e o gasto forte segue 1050. Falharia se essas rotas bloqueassem ou se gastassem o limite.

10. Percentual e estado na página. `test_usage_page_names_eighty_and_blocked` falharia se o HTML do administrador não tivesse "1050 / 1000 (105%) bloqueado" e "850 / 1000 (85%) acima de 80%", ou se 79% ganhasse "acima de 80%". A asserção do gestor só exige as palavras "bloqueado" e "acima de 80%" em algum lugar da página. A da Ana exige 105% e bloqueado. A do Bruno, no JSON, exige percentual 85 e estado "acima de 80%".

11. Economia por rota. `test_estimate_splits_simple_and_number_and_skips_the_strong_route` falharia se os rótulos não fossem `US$ 0,006 estimado`, `US$ 0,014 estimado` e `US$ 0,02 estimado`. O turno forte do teste custa `0.006`, o mesmo preço de 500+200 no `strong-gemini`, então a diferença é zero. Incluir a rota forte na soma não falharia esse teste. `test_estimate_subtracts_the_real_cost` falharia se o custo real `0.001` não fosse descontado, porque o resultado esperado é `US$ 0,005 estimado`. No código, `_estimate` só soma `simples` e `numero`. A página da Helena, com fortes de custo zero, ficou em `US$ 0,006` e `US$ 0,014`.

12. Custo da máquina e saldo. Para o administrador, o teste falharia se a frase sumisse, se o saldo `-US$ 99,98 estimado` não aparecesse, ou se a linha "Máquina no mês: US$ 100,00" faltasse. Para o gestor, não falharia. É o problema acima. Sem o parâmetro, o JSON do administrador deixa `estimated_net_usd` nulo. Isso o teste trava.

13. Colaborador sem economia. O mesmo teste falharia se, com `machine_monthly_usd=100`, o JSON ou o HTML da Ana contivesse "estimado", `US$`, `estimated_net_usd` ou "Saldo". No browser, a página dela com esse parâmetro não tem dinheiro.

14. Tela de registros. `test_records_are_newest_first_and_keep_a_tie_on_id` falharia se o mais novo não viesse primeiro, se o empate de horário não ficasse com o `id` maior na frente, se o rótulo não fosse "bloqueado por limite", ou se faltassem o link `#back-uso` e `overflow-x: auto`. O teste exige "Quando", "Quem" e "Custo". Não exige, sozinho, Setor, Tipo, Rota, Motivo, Modelo e Tokens. Essas colunas estão no HTML e apareceram no browser.

15. Filtros. `test_filters_keep_one_kind_and_reject_junk` falharia se `event_type=blocked_by_limit` devolvesse outro tipo, se `route=forte` misturasse rotas, ou se mês, tipo ou rota inválidos não fossem 422. O teste não executa o JavaScript. No browser, mudar tipo e rota atualizou a lista e a URL.

16. Alcance do registro. `test_each_profile_sees_only_its_records` falharia se o texto da pergunta fosse parar na resposta, se Igor aparecesse para a Helena, se a Ana recebesse `cost_usd`, `cost_label` ou `US$`, ou se a página sem e-mail não fosse 403. O administrador recebe `cost_usd`. O link `/registros?` está no HTML de `/uso`.

17. Bônus da pessoa. `test_person_bonus_comes_from_the_reserve_and_reopens_the_route` falharia se o limite efetivo não fosse 1500, se a reserva não fosse 500, se a página não mostrasse esses números, ou se a pergunta forte seguinte não fosse 200. O mês vai explícito no JSON. O padrão "mês atual" quando o campo falta está em `parse_month` e não tem teste próprio.

18. Recusa do bônus. `test_bonus_is_refused_without_reserve_or_a_base_limit` falharia se setor sem teto, pessoa sem limite, reserva 0 ou reserva 200 com pedido de 201 respondessem 200, se o detalhe não citasse 0 ou 200, se administrador, colaborador ou gestor de outro setor não recebessem 403, ou se `tokens` 0 passasse. A reserva lida de novo continua 200, e ela é a soma dos bônus gravados: um bônus gravado à toa mudaria a reserva e o teste falharia.

19. Bônus de teto do mês. `test_admin_raises_the_month_cap_and_bonuses_expire` falharia se, sem teto base, a resposta não fosse 422, se a Helena recebesse 200, se o teto efetivo não fosse 12000 com reserva 2000, ou se a página do administrador não mostrasse `Teto 12000 · distribuído 10000 · reserva 2000`. "A empresa não tem teto." está no teste do critério 7.

20. Bônus expira. O mesmo teste lê novembro com teto 12000 e limite efetivo 1500, e dezembro com gasto 0, limite 1000 e teto 10000. Falharia se o bônus fosse apagado, porque novembro quebraria, e falharia se dezembro ainda somasse o bônus.
