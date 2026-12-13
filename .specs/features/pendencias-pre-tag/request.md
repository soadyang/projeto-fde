# Pedido: pendências antes da tag

Pedido do autor, em 13/12/2026, como veio:

```
Ler o .specs/STATE.md (item 106) e o review.md de .specs/features/validacao-externa/.
Finalizar as pendências, nesta ordem:
1. P1 e P4: me perguntar cada uma, com a recomendação.
   Recomendação P1: com a cotação informada, decidir o "igual" pelos valores em real, sem mexer no "R$ 11,73".
   Recomendação P4: a mensagem de sucesso da mudança de setor cita o bônus dos meses seguintes, como a prévia.
   O que mudar código vai por uma rodada curta do tlc-spec-lean, com teste.
2. Me perguntar se o conserto dos testes que abrem o data/switch.db sem SWITCH_DB_PATH entra antes da tag.
3. Se P1 ou P4 mudarem texto citado no case, reimprimir o docs/06-case.pdf antes da minha assinatura.
4. A tag v1.0 por último, só com o meu sim.
Não abrir o data/switch.db nem o .env.
```

## Respostas do autor (13/12/2026)

- P1: "Decidir em real (Recommended)". Com a cotação informada, abaixo, igual e acima comparam os valores em real. Sem cotação, segue em dólar. O "R$ 11,73" não muda.
- P4: "Citar o bônus futuro (Recommended)". O aviso de sucesso da mudança de setor cita o bônus dos meses seguintes que voltou, como a prévia. O `limite_devolvido` não muda.
- Conserto dos testes sem `SWITCH_DB_PATH`: "Sim, antes da tag (Recommended)".

## Conferido depois da resposta

- Testes sem `SWITCH_DB_PATH`: a proteção já existe desde `5558f14` (08/12/2026). O `tests/conftest.py` troca a variável por um arquivo temporário antes de qualquer import de `switch.api`, e o `tests/test_banco_da_suite.py` confere isso. Rodado em 13/12/2026: `env -u SWITCH_DB_PATH python -m pytest tests/test_banco_da_suite.py` deu 2 passed, e o tamanho e o mtime de `data/switch.db` não mudaram (só metadados, o arquivo não foi aberto). O que o item 106 descreveu foi o lançador ad hoc da porta 8050, fora do pytest, que importou `switch.api` sem a variável. Ali o padrão `data/switch.db` é o comportamento de produção. Não há código a mudar. O STATE corrige o item 106.
- Texto citado no case: o `docs/06-case.md` não tem a frase do Simulador nem o aviso de sucesso do setor (procurados "igual", "voltaram", "reserva", "bônus" e "11,73"). P1 e P4 não pedem reimprimir o PDF. Isso volta a ser conferido depois do build.

## Pedido do plano (13/12/2026)

Pedido do autor para a sessão do plano, como veio:

```
Ler o .specs/STATE.md (itens 106 e 107) e o .specs/features/pendencias-pre-tag/request.md.
Também o review.md de .specs/features/validacao-externa/ (achados P1 e P4).

Escrever o plan.md de pendencias-pre-tag pelo tlc-spec-lean. Só o plano: o build fica para uma sessão do Opus 5.5.

As decisões de produto já foram tomadas e estão no request.md:
- P1: com a cotação informada, abaixo, igual e acima comparam os valores em real. Sem cotação, segue em dólar. "R$ 11,73" não muda.
  O caso forte é US$ 0,62 com 3 perguntas por dia, que dá R$ 3,52 dos dois lados ("no ponto").
  US$ 0,21 com 1 pergunta passa a "abaixo" (R$ 1,17 contra R$ 1,19).
  O teste test_at_the_break_even_the_real_sentence_says_equal (tests/test_simulador_real.py) muda junto com a afirmação dele. Isso precisa estar escrito no plano.
  Decidir no plano: com cotação, a frase em dólar (frase) segue a decisão em dólar, e situacao e frase_real seguem a decisão em real. Hoje o Simulador.tsx usa situacao na Tag e mostra frase_real ?? frase.
- P4: o aviso de sucesso da mudança de setor (salva() em web/src/pages/Pessoas.tsx) cita o bônus dos meses seguintes que voltou, como a prévia (switch/mudanca.py, _frases).
  limite_devolvido não muda (critério 18 da validacao-externa).
  O número tem de vir da API, onde o teste alcança: Decisao em switch/mudanca.py e PUT /api/pessoas/{email} em switch/api.py. O front não tem script de teste.
  O campo novo na resposta é uma porta para o Landing.
- O conserto da suíte sem SWITCH_DB_PATH fica fora: ele já existe (5558f14).

Se surgir alguma decisão de produto nova, me perguntar com a recomendação antes de mostrar o plano.
Rodar validate_plan.py, mostrar o plano e esperar minha aprovação por escrito.
Com a aprovação, commitar e dar push do plan.md e de um item novo no STATE (AD-040).
Não abrir o data/switch.db nem o .env.
```

## Pedido do build (13/12/2026)

Pedido do autor para a sessão do build, como veio:

```
Ler o CLAUDE.md, o .specs/STATE.md (itens 106 a 108 e as AD ativas) e os arquivos da rodada em .specs/features/pendencias-pre-tag/: request.md e plan.md, que está aprovado.

Fazer o build do plano pelo tlc-spec-lean, fase Build, depois Review.

Ordem:
1. S1 (critérios 1 a 7): com a cotação, situacao e frase_real do Simulador comparam os centavos de real. A frase em dólar segue a decisão em dólar.
   Primeiro escrever os testes novos e ver que falham. O test_at_the_break_even_the_real_sentence_says_equal (tests/test_simulador_real.py) muda de afirmação e de nome junto com a regra (critério 6). É o único teste existente que pode mudar. Se outro teste quebrar, parar e me perguntar.
2. S2 (critérios 8 a 15): Decisao.devolve_futuro e bonus_futuro_devolvido no PUT /api/pessoas/{email}, com o mesmo número da prévia. Depois a frase nova no salva() de web/src/pages/Pessoas.tsx e os tipos em web/src/api.ts. limite_devolvido e a desativação não mudam.
   Os testes novos também vêm antes do código e falham sem ele.
3. As duas portas do Landing viram AD no STATE na fatia que as constrói: o campo novo e a situacao em real com a cotação.

Cada fatia só fecha com tudo isto passando:
- python -m pytest com SWITCH_DB_PATH apontando para um arquivo temporário
- npm run typecheck e npm run build em web/
- a tela usada no browser pelo Playwright MCP, numa porta de teste (8050 ou outra livre), com banco temporário e dado sintético. Na S1, com SWITCH_USD_BRL=5.6696. Em 1440 e 390 px, claro e escuro: clicar, digitar e salvar, não basta a captura do primeiro paint.
Depois, commit da fatia com push no main (AD-040). A mensagem vai em pt-BR, passada pela humanizer, e cita a fatia e os critérios. Antes do commit: git status e procurar os nomes da origem no stage.

Depois das duas fatias:
- Escrever "**Review:** sent at <hash>" no plan.md e mandar a revisão a um subagente novo do Opus 5.5, com o request.md, o plan.md e o prompt fixo de references/review.md. O veredito vai em review.md.
- Fazer um passe de correção. Escrever "**Fix pass:**" no plan.md, commitar e dar push.
- Conferir se o docs/06-case.md cita algum texto que mudou. Se citar, me avisar antes de reimprimir o PDF.
- Registrar um item novo no STATE com o que foi rodado, o que não foi e os próximos passos. Commit e push.

Não fazer:
- abrir o data/switch.db ou o .env
- tocar nas portas 8000/8001 ou nos contêineres
- criar a tag v1.0
- abrir pull request
Esses atos são meus. Se surgir uma decisão de produto que o plano não resolve, me perguntar com a recomendação antes de seguir.
```
