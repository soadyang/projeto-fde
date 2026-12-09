# Review: teste-soma-uso

**Revisado:** commits 4febb4c e 9386884 (depois de f968407), árvore limpa no início e no fim.
**Revisor:** subagente novo, Opus 5.5, que não escreveu o teste. Não abriu o app, não subiu o Compose, não tocou na porta 8000 nem em data/switch.db.

## Veredito

Aprovado. O pedido está implementado e os dois testes pegam erro na soma por modelo e na soma por setor. Nenhum problema que peça correção.

## O que foi rodado

- `python -m pytest` na raiz: **645 passed** (643 antes + 2 novos). A suíte usa o banco temporário do `tests/conftest.py`.
- Mutações numa cópia descartável fora da árvore (`git archive HEAD switch tests pyproject.toml` no scratchpad da sessão), cada uma aplicada a `switch/usage.py` da cópia, rodando só os dois testes novos:

| Mutação | Resultado |
| --- | --- |
| M1 modelo pula o último evento do grupo | falha `test_models_add_up_to_the_company_cost` |
| M2 modelo perde a última casa do custo | falha `test_models_add_up_to_the_company_cost` |
| M3 modelo deixa local-qwen de fora | falha `test_models_add_up_to_the_company_cost` |
| M4 modelo agrupa todo evento, não só turno | falha `test_models_add_up_to_the_company_cost` |
| M5 empresa soma só o primeiro setor | falham os dois |
| M6 empresa pula um evento | falham os dois |
| M7 empresa perde a última casa do custo (trunca em 5) | falham os dois |
| M8 setor pula o último evento | falha `test_company_is_the_sum_of_two_used_sectors` |
| M9 empresa não conta turno forte | falham os dois |
| M10 setor conta simples como numero | falha `test_company_is_the_sum_of_two_used_sectors` |

  Com o arquivo restaurado na cópia, `tests/test_usage.py` inteiro: 11 passed. `git status` do repositório continuou limpo; `switch/` sem mudança.

## Pedido, frase a frase

- **(1) soma de `models[].cost_usd` igual a `company.cost_usd`**: `test_models_add_up_to_the_company_cost` afirma cada modelo à mão (cheap-gemini 0.001504, local-qwen 0.000000, strong-gemini 0.032700), a empresa à mão (0.034204) e a igualdade da soma. Atendido.
- **(2) empresa = soma dos setores com mais de um setor com uso, em tokens, custo e turnos por rota**: `test_company_is_the_sum_of_two_used_sectors` afirma financeiro (2352, 0.014402, 1/2/1) e jurídico (4277, 0.019802, 1/1/2) à mão, a empresa à mão (6629, 0.034204, 2/3/3) e as três somas, rota por rota. Atendido.
- **Dois setores com uso, mais de um modelo com custo diferente de zero, um local-qwen a custo zero, turnos nas três rotas**: sim (financeiro e jurídico; cheap-gemini e strong-gemini; três turnos local-qwen; numero, simples e forte nos dois setores).
- **Valores esperados escritos à mão a partir do dado sintético**: conferi cada custo contra `switch/pricing.py` (cheap-gemini 0,25/1,50; strong-gemini 4/20 por milhão): 401/201 -> 0,00040175 -> 0.000402; 801/601 -> 0,00110175 -> 0.001102; 1000/500 -> 0.014; 2000/350 -> 0.015; 300/125 -> 0.0037. Somas de tokens e turnos conferidas à mão. Batem.
- **Fora da soma**: o dado inclui um `access_denied` com custo 12,5 no RH, um `blocked_by_limit` na rota forte e um turno de outubro. Os valores à mão só passam se os três ficarem de fora (M4 prova o primeiro).
- **Só testes, sem mudar switch/, web/, docker-compose.yml, litellm/**: o diff desde f968407 toca só `tests/test_usage.py` e o `request.md`. Atendido.
- **request.md com o prompt inteiro e as linhas Review/Fix pass**: presente; `**Review:** sent at 4febb4c` aponta o commit certo; `**Fix pass:** pendente` é o esperado neste momento.
- **Contagem da suíte**: 645.
- **Nomes da origem**: a procura do `CLAUDE.local.md` no diff desde f968407 não achou nada.

## Observações (não pedem correção)

1. O dado grava o custo de cada turno já arredondado em 6 casas, então o arredondamento por evento de `_money` não é exercitado. Como `_money` quantiza cada evento antes de qualquer balde, modelos, setores e empresa somam os mesmos valores e não podem divergir por arredondamento; o teste não perde nada do critério.
2. Ainda depois desta revisão, pelo pedido: `**Fix pass:**`, o item novo da "Próxima sessão" no `.specs/STATE.md` (o que foi feito, a suíte, as mutações e o que fica aberto) e o commit com push pela AD-040. Não é falha do build; fica para quem conduz a rodada.
