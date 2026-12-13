# Revisão: previa-sem-limite

Revisor: subagente novo do Opus 5.5, que não escreveu o código. Spec: `request.md` (não há `plan.md`). Trabalho revisado: `5df4535` e `b514bab`, depois de `3e61c84`. Nada ficou sem commit. `355b6f0` e `c3f54f9` (`docs/visao-plataforma.md`) são de outra frente e ficam fora desta revisão.

## Veredito

**Construído como o pedido decidiu, mas a decisão parte de uma premissa falsa. Pede uma decisão do autor antes do tag.** O código faz o que as duas decisões dizem, o teste prende as duas e pega as mutações, e a suíte passa. Só que, no caso que a rodada trata (sem limite e com bônus futuro), a reserva do setor antigo não muda nada na mudança de setor. A frase que saiu ("nada volta para a reserva") era a verdadeira. A frase que ficou ("O bônus de N tokens de meses seguintes também volta para a reserva") é a falsa (A1). A contradição sumiu, mas a prévia agora afirma uma coisa que não acontece.

## O que foi rodado

- `python -m pytest` na raiz, com `SWITCH_DB_PATH` num arquivo do scratchpad: **1087 passed** em 5min44s.
- Mutação numa cópia por `git archive` de `HEAD`, fora do repositório, rodando `test_previa_sem_limite.py`, `test_bonus_mudanca_setor.py`, `test_mudanca_setor.py` e `test_bonus_futuro_devolvido.py` (39 testes na base). As cinco mutações foram pegas:

  | Mutação em `_frases` | Teste que falha |
  | --- | --- |
  | M1: sempre "nada volta" (é o código de antes) | `..._with_a_later_bonus_the_preview_does_not_say_nothing_returns` |
  | M2: sempre "o limite não volta" | `..._without_a_later_bonus_nothing_returns` |
  | M3: condição pelo bônus do mês (`bonus > 0`) em vez do futuro | `..._with_a_later_bonus_...` |
  | M4: `bonus_futuro >= 0` | `..._without_a_later_bonus_...` |
  | M5: uma frase a mais logo depois da do limite | os dois |

- Sondagem na mesma cópia, com um teste temporário que foi apagado depois. Bruno, limite 1.000 e bônus de 400 em 2026-12 (mês seguinte no relógio da suíte), e depois o limite tirado. `_sector_summary` do Financeiro em 2026-12:
  - com limite: distribuído 1.400, reserva 8.600;
  - sem limite, antes de mudar de setor: distribuído 0, reserva 10.000;
  - depois de mudar para o Jurídico: distribuído 0, reserva 10.000.
  - A prévia diz "o limite não volta para a reserva" e "O bônus de 400 tokens de meses seguintes também volta para a reserva do Financeiro". O `PUT` devolve `bonus_futuro_devolvido: 400`.
- Browser (MCP `playwright`) contra o meu `uvicorn switch.api:app` na porta 8053, com banco descartável no scratchpad e senha sintética. O estado foi montado pela API nesse banco, sem stub. Não toquei nas portas 8000/8001, no `data/switch.db` nem no `.env`. Servidor parado no fim.
  - 1440 px: o administrador abre "Usuários", "Editar Diego Paz" e escolhe Financeiro. Diego está sem limite e tem bônus de 300 em 2027-01. "O que acontece ao salvar" lista "Diego Paz não tinha limite definido no Jurídico: o limite não volta para a reserva." e, logo depois, "O bônus de 300 tokens de meses seguintes também volta para a reserva do Jurídico.". Ao salvar: "Diego Paz agora está no Financeiro, sem limite definido. Não havia limite. O bônus de 300 tokens de meses seguintes voltou para a reserva do Jurídico." No banco descartável, o bônus foi apagado e o limite continua nulo.
  - 390 px: Ana, sem limite e com 250 em 2027-02, do Financeiro para o Jurídico. Mesmas duas frases, legíveis no Drawer. Captura em `.playwright-mcp/previa-ana-390-escuro.png`. **Não cobriu o escuro.** `emulateMedia` não troca o tema, que vem do botão do app (`localStorage`, `web/src/theme/theme-context.tsx:14`). A mudança é só de texto, sem tela nova.
  - Carla (sem limite e sem bônus), conferida só pela API: `GET /api/pessoas/carla@.../mudanca?setor=financeiro` traz "Carla Nunes não tinha limite definido no Jurídico: nada volta para a reserva." e nenhuma frase de "meses seguintes".
- Não há captura de referência para esta rodada. O pedido não tem tela nova, então não houve captura para comparar.

## O pedido, frase a frase

| Pedido / decisão | Construído | Evidência |
| --- | --- | --- |
| "corrige o O1 como você recomendou": trocar "nada volta" por "o limite não volta" quando há bônus futuro | Sim | `switch/mudanca.py:171-173`; API e browser acima |
| "com teste" | Sim | `tests/test_previa_sem_limite.py`. Falha no código antigo (M1) |
| Com bônus futuro e sem limite, a frase fica "{nome} não tinha limite definido {no setor}: o limite não volta para a reserva." | Sim, texto exato | o teste 1 compara a frase inteira |
| "A frase do bônus futuro que vem depois não muda." | Sim | o teste 1 compara `FUTURO` inteiro e a posição dela logo depois |
| Sem bônus futuro e sem limite, a frase antiga fica | Sim | o teste 2; Carla pela API |
| "porque nesse caso é verdade" | Verdade, mas também era verdade com bônus futuro (A1) | sondagem acima |
| Sem `plan.md`, um arquivo de código e um de teste | Sim | `git diff --stat 3e61c84..HEAD` |

## Achados

### A1 (alto, decisão do autor): a frase que ficou é a falsa

`month_distributed` (`switch/limits.py:33-39`) pula quem tem `base is None`. O limite é uma coluna só (`users.monthly_limit_tokens`), que vale para todos os meses (`_pairs`, `switch/store.py:1227`). Então, para quem não tem limite, o bônus de mês seguinte não ocupa a reserva do setor. Apagar esse bônus na mudança de setor (`switch/store.py:392-398`) não devolve nada. A sondagem mostra isso: reserva de 10.000 antes e depois da mudança.

Por isso:

- "Diego Paz não tinha limite definido no Jurídico: nada volta para a reserva." era a frase **verdadeira**.
- "O bônus de 300 tokens de meses seguintes também volta para a reserva do Jurídico." (prévia), "O bônus de 300 tokens de meses seguintes voltou para a reserva do Jurídico." (aviso depois de salvar) e `bonus_futuro_devolvido: 300` são os **falsos**. Vêm de `devolve_futuro` (`switch/mudanca.py:135`), que não olha o limite, e de `_frases:181-184`.

A rodada resolveu a contradição trocando a frase certa e manteve a errada, como a decisão do autor pedia ("A frase do bônus futuro que vem depois não muda"). A decisão partiu da leitura do O1 de que o bônus futuro volta. Como o texto é decisão do autor, deixo a escolha com ele:

- (a) Recomendado: com `limite is None`, `devolve_futuro = 0`. A frase de "meses seguintes" sai da prévia e do aviso, e "nada volta para a reserva" fica nos dois casos. Isso desfaz o código desta rodada e reabre o critério 8 a 15 da `pendencias-pre-tag` (AD-083) só para quem não tem limite. Precisa de teste que afirme a reserva antes e depois, não só a frase.
- (b) Manter como está e registrar que a frase é imprecisa para quem não tem limite.

Os testes desta rodada e os da `pendencias-pre-tag` afirmam a frase, não o efeito na reserva. Por isso nenhum deles pega A1.

### O1 (baixo): STATE.md sem a rodada

`.specs/STATE.md` não ganhou o item desta rodada. O item 109 ainda lista o O1 como "decisão pendente do autor", e o item 110 também. A linha **Fix pass:** do `request.md` está vazia, o que é esperado até o passe de correção.

### O2 (informativo): imagens do Compose

As imagens das portas 8000/8001 foram reconstruídas sobre `f85637d` (STATE item 110) e não têm `5df4535`. Se a demo da banca deve mostrar a frase nova (ou a de A1), elas precisam ser reconstruídas, com o sim do autor.

### O3 (fora do pedido, anterior): bônus do mês corrente sem limite

Com o limite tirado depois de um bônus do mês corrente, a prévia não fala desse bônus. Ele também é apagado na mudança e, pelo mesmo motivo de A1, também não ocupava a reserva. "Nada volta" continua certo nesse caso. Registro só para o caso de o autor mexer em A1.
