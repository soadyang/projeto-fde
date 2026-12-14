# Revisão: revisao-3-8-10

Revisor: subagente novo, que não escreveu a mudança. Base `e5aca93`, revisado até `3fbf22d` (S1 a S4), mais o que não está commitado (`plan.md` com a linha `**Review:**`, `.mcp.json`, `web/.vite-dev-tmp.mjs` e `.specs/evaluations/revisao-sessao-20261213.md`).

## Veredito

**Aprovado com um achado alto para corrigir antes de refazer o banco do 8001.** Os 32 critérios estão cumpridos e provados com a data que a suíte fixa (30/11/2026) e no banco de 14/12/2026 que roda no 8011/8013. O README, o contrato, o STATE e o CHANGELOG dizem o que o pedido mandou. Mas o gerador novo quebra a subida do produto de exemplo em vários dias do começo do mês (achado 1). A versão de antes (`e5aca93`) não quebrava, e nenhum teste gera em outra data, então a suíte não pega isso. Hoje (14/12) e amanhã (15/12, a banca) a geração funciona. O resto são achados médios e baixos.

## O que foi rodado

Arquivos temporários em `C:\Users\Yang Oliveira\AppData\Local\Temp\claude\s\848477220816\scratchpad\rev\`. Nenhum contêiner, `data/` ou `data-exemplo/` foi tocado. O banco do 8011/8013 foi lido só em modo `ro`. No navegador, a única ação além de leitura foi o "Trocar de pessoa", que no exemplo não grava nada (AD-069).

- `python -m pytest` na raiz, com `SWITCH_DB_PATH` num arquivo temporário: 1249 passed, 2 warnings (de dependência), em 8 min 51 s.
- `switch.exemplo.gerar` desta branch em bancos temporários, com 25 datas entre 01/08/2026 e 01/02/2027 (`datas.py`). A mesma coisa com o `switch/` de `e5aca93`, extraído por `git archive` (`old/`).
- `check.py`: os critérios 1 a 9 e 19, recalculados por SQL sobre o banco de 14/12 do 8011 e sobre bancos gerados em 04/12/2026 e 01/02/2027. A janela de "meses completos" vai junto com a data.
- Playwright no app compilado (8013), em 1440 × 900, com a administradora e com a troca para Paulo Teixeira (RH), Sabrina Matos (Jurídico) e Larissa Duarte (Financeiro). O tempo de cada tela foi medido com recarga completa da página.
- `git rev-parse "v1.0^{commit}"`, `git log main`, `git cat-file -p v1.0`.

## Critérios, um a um

| # | Resultado | Prova |
| --- | --- | --- |
| 1 | ok | teste `test_turns_in_three_routes_in_23_of_24_months`; banco de 14/12: 23 meses com turno, a partir de 2025-01 |
| 2 | ok | teste; banco de 14/12: US$ 121,3, 117,2 e 126,6 em set., out. e nov. |
| 3 | ok | teste; banco de 14/12: 12,7 a 13,1 turnos por pessoa por dia útil, forte em 58 a 59%, 3.687 a 3.699 tokens de entrada e 1.095 a 1.096 de saída por turno forte |
| 4 | ok | teste; banco de 14/12: 2,58× nos 24 meses e 1,55× nos 12 da visão "Mês" |
| 5 | ok | teste; banco de 14/12: 1,4% no fim de semana, nenhum dia útil vazio |
| 6 | ok | teste parametrizado nos 22 meses completos; banco de 14/12 sem falha |
| 7 | ok | o teste refaz `decide` e `cost_usd` para cada um dos mais de 50 mil turnos |
| 8 | ok em 30/11 e 14/12; **falha em outras datas** | ver achado 1 |
| 9 | ok | teste pela API `/api/uso`; banco de 14/12: só Beatriz (112%) e Marcelo (88%) passam de 80% |
| 10 | ok | `test_two_generations_on_the_same_day_have_the_same_rows` e `test_forty_fictitious_people_in_five_sectors` |
| 11 | ok | teste pela API nas quatro visões |
| 12 | ok | teste pela API em três meses; no navegador, dez. e nov. batem: 2.518 turnos e US$ 53,687891; 5.943 turnos e US$ 126,571443 em Uso, Registros e Indicadores |
| 13 | ok | no navegador, Paulo Teixeira em "Uso": 0 tokens, "Nenhum uso neste período.", economia vazia com ícone e próximo passo |
| 14 | ok | `test_the_measured_product_opens_its_own_bank` |
| 15 | ok | geração de 6,8 a 9,5 s por data; um `exemplo.gerar(` no `conftest.py` e um em `test_exemplo.py` |
| 16 | ok, com folga pequena | no 8013, recarga completa: Uso 1,7 a 1,8 s, Registros 1,1 a 1,7 s, Indicadores 1,7 a 1,8 s (os números incluem os 500 ms de rede ociosa que o Playwright espera). Trocar Registros para um mês completo (nov., out.): 1,65 a 1,68 s. Ver achado 4 |
| 17 | ok | `test_no_document_says_the_example_has_12_months` |
| 18 | ok | teste; Jurídico sobre contrato responde sobre contrato |
| 19 | ok | dois testes; banco de 14/12: no máximo 27 conversas por pessoa no mês |
| 20 | ok | o teste refaz `decide` para cada turno com anexo e cobre os dois casos do exemplo do plano |
| 21 | ok | teste de CPF, CNPJ e nomes do elenco medido |
| 22 | ok | no navegador, Sabrina Matos busca "contrato": "209 conversas encontradas" |
| 23 | ok | no navegador, Larissa Duarte abre "Pela política em anexo...": a pergunta, a resposta, a rota e o anexo `politica-reembolso.pdf` |
| 24 | ok | no 8013, a lista de Larissa (375 conversas) termina de carregar em 1,1 a 1,5 s com recarga; `/api/conversas` responde em 56 a 143 ms |
| 25 | ok | teste (403, "Dados de exemplo: só leitura."); no navegador o campo e o botão ficam desligados com a mesma frase |
| 26 | ok | teste confere as cinco linhas, na ordem, e a frase com os três valores e "mesma medição de 30/11/2026" |
| 27 | ok | teste confere o parágrafo e a linha "Custo por turno, apoio do custo do conjunto" |
| 28 | ok | teste confere a linha da entrega 3 e o começo de "Como funciona" |
| 29 | ok | `conferir_contrato` tira do relatório a faixa, o servidor, o ROI e o payback; quatro testes de mutação provam que um número trocado à mão falha. Confirmei os valores também em `docs/pesquisa-custo-maquina.md` |
| 30 | ok no texto, **com um fato errado** | AD-098 existe com as palavras do autor; ver achado 2 |
| 31 | ok | itens 128 e 129 |
| 32 | ok | primeira linha depois do título de `exemplo-volume/plan.md` |

### Os testes falhariam se a regra estivesse errada?

Sim, em quase todos, porque leem o banco gerado ou a API, e não o código do gerador. Os critérios 2 a 6 recalculam do banco. O 7 e o 20 refazem `decide` e `cost_usd` turno a turno. O 9 lê o percentual da API e confere o teto com uma conta independente. O 12 compara as três rotas da API. O 26 a 29 têm testes de mutação. Três ressalvas:

- Tudo roda com uma data só, 30/11/2026. Uma regra que vale nessa data e quebra em outra passa (achado 1).
- Os critérios 13, 16, 22, 23 e 24 são de tela. Os testes chegam só até a API (o de 24 mede o `TestClient`, sem o navegador). Conferi no navegador, acima.
- O critério 15 ("copiar o arquivo para cada teste") é conferido contando `exemplo.gerar(` no texto dos testes. Uma geração por outro caminho, como `preparar` num arquivo ausente, não entra na conta. Hoje isso acontece em dois testes de `test_exemplo.py` que provam a subida, o que está certo, mas a contagem não os vê.

## Achados

1. **Alta. A geração quebra no começo de muitos meses, e a subida do 8001 cai junto.** Onde: `switch/exemplo.py:505-506` (`uteis_atuais[0]` e `uteis_atuais[-1]`) e `switch/exemplo.py:523-524` (`forte_no_mes[ids[BLOQUEADA]]` e `forte_no_mes[ids[ACIMA_80]]`). O gerador antigo montava à mão o mês corrente da bloqueada e da acima de 80%, e usava `dias_atuais` (sempre com pelo menos um dia). O novo depende do sorteio e de haver dia útil no mês.
   Prova (`datas.py`, mesma semente, banco temporário):
   - `KeyError` em 01/12, 02/12 e 03/12/2026 e em 01/01, 04/01, 05/01 e 06/01/2027: a bloqueada ou a acima de 80% ainda não tem turno forte no mês.
   - `IndexError` em 01/08/2026 (sábado) e 01/11/2026 (domingo): o mês ainda não tem dia útil.
   - O gerador de `e5aca93` passa em todas essas datas.
   - Em 01/02/2027 (segunda) a geração passa, mas Hugo Freitas só tem turno no Comercial no mês. `meio_do_mes` dá 1, e os dois turnos forçados caem no setor anterior. O critério 8 ("a troca de setor com turnos no Comercial e em Operações") falha. O gerador antigo escolhia o setor de cada turno explicitamente.

   Efeito: `preparar` roda na subida com a data do dia. Num desses dias, com o `data-exemplo/exemplo.db` apagado para refazer o banco, o contêiner 8001 não sobe. Hoje (14/12) e 15/12 passam. Correção sugerida: garantir um turno forte da bloqueada e da acima de 80% no mês corrente, como antes; usar `dias_atuais` quando não há dia útil; dar à troca de setor o setor de cada turno direto. Acrescentar um teste que gera em datas difíceis (dia 1 no fim de semana, dia 1 numa segunda, dias 2 e 3) e confere as situações do critério 8.

2. **Média. A AD-098 diz que a tag está em `d75e9ad`, e ela está em `352a296`.** Onde: `.specs/STATE.md`, AD-098 ("até lá, a tag em `d75e9ad`"). Prova: `git rev-parse "v1.0^{commit}"` dá `352a296` ("v1.0: a entrada nova no CHANGELOG e o registro do avanço do main", 14/12 às 14:00, no `main`). Essa versão é anterior ao plano desta rodada (14:34). O commit `352a296` não está na `vitrine-camadas`: o `main` tem quatro commits (`9973963`, `72f0257`, `5c8a636`, `352a296`, a rodada da entrada) que esta branch não tem. Correção: trocar o hash na AD-098 e, se o autor quiser, registrar no STATE que a `vitrine-camadas` precisa receber o `main` antes do fechamento. O `CHANGELOG.md` dos dois lados mudou, e o conflito é provável.

3. **Média. As decisões tomadas no build não chegaram ao STATE.** Onde: `.specs/STATE.md`. O `CLAUDE.md` põe no STATE "decisão tomada no meio do caminho que a feature seguinte tem de seguir". Ficaram só no `plan.md`:
   - o índice `turns_conversation` existe só no banco de exemplo, e não no `Store`;
   - o tempo das telas se mede no app compilado, e não no servidor de desenvolvimento;
   - o volume fica em US$ 110 a 127 por mês, e não perto de US$ 150;
   - o README tem cinco indicadores, e o custo por turno fica fora da tabela.

   A AD-094 continua dizendo "cerca de US$ 150 por mês completo". Uma rodada seguinte que mexa no `Store`, no README ou no volume não vai achar essas decisões no STATE. Correção: uma AD que detalhe a AD-094 com essas quatro decisões.

4. **Baixa. Pouca folga no limite de 2 s, e o critério 16 só cobre o mês corrente.** Onde: `/api/registros?month=2026-11` devolve 4,3 MB (5.943 eventos) e leva 0,7 a 0,8 s no servidor. `/api/uso?month=2026-11` devolve 3,4 MB e leva 0,7 s. A tela "Registros" de um mês completo fecha em cerca de 1,65 s no 8013. No primeiro clique com o mouse medi 2,8 a 3,2 s, com o servidor frio; repetido pelo teclado, 1,65 s. O pedido diz "Registros do mês [...] abrem em até 2 s", e no 15/12 o mês corrente tem só metade do volume. Numa máquina mais lenta, ou no contêiner, um mês completo pode passar de 2 s. Não reprova o critério, que fala do mês corrente. Vale medir uma vez no 8001 de verdade depois de refazer o banco.

5. **Baixa. O volume ficou abaixo do que o pedido descreve, por decisão registrada.** O pedido diz "cerca de US$ 150 por mês" e "uns 3 mil tokens de entrada e 800 de saída por turno forte". O banco de 14/12 dá US$ 117 a 127, com 3.690 de entrada e 1.095 de saída por turno forte. Tudo está dentro das faixas do plano (critérios 2 e 3), e a queda do volume foi decidida pelo autor no build. Fica anotado porque a saída por turno forte passou do "uns 800" em uns 37%.

6. **Baixa. As conversas são perguntas soltas do setor.** `_perguntas` sorteia cada turno de forma independente. Uma conversa pode começar em "Monte um relatório curto do fechamento" e seguir com "Qual o prazo para lançar uma nota fiscal de fornecedor no mês?" (vista no navegador, conversa de Larissa Duarte de 14/12). O título é a primeira pergunta, e a mesma pergunta se repete em várias conversas da mesma pessoa. Atende os critérios 18 e 19. Na tela, conversa por conversa, fica menos plausível do que o pedido sugere ("conversas longas com perguntas e respostas de cada setor"). É decisão de produto: aceitar assim ou encadear os turnos por tema.

7. **Informativo. Há turno com horário no futuro do dia da geração.** No banco de 14/12, o último turno é das 17:16, e o arquivo foi gravado às 15:52. `_momentos` sorteia a hora sem olhar o relógio. O gerador antigo já fazia isso (e a `deactivated_at` às 19:00 também), então não é regressão. Na banca, um turno "mais tarde que agora" pode aparecer em "Registros" do dia.

8. **Informativo. Sobras na árvore.** `web/.vite-dev-tmp.mjs` (não rastreado) é o lançador do servidor de desenvolvimento usado no build e não deve entrar num commit. O `.mcp.json` modificado não faz parte desta rodada. As capturas de tela desta revisão ficaram em `.playwright-mcp/` (no `.gitignore`), arquivos `rev-*.png`. A pasta `captures/` citada no pedido de revisão não existe, e o plano não tem seção `## Design` nem cita captura. Não houve captura para comparar; a tela não mudou nesta rodada, e a conferência foi funcional.
