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
