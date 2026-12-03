# Request

Escreva o plano da troca da rota simples. Não implemente. Não abra o build nesta sessão.

Antes de escrever o plan.md, leia:
1. .prd/chat-corporativo-com-switch.md. Onde divergir, vale o PRD. Boundary e Journey não se reabrem.
2. .specs/STATE.md, em especial AD-002, AD-008, AD-012 e AD-013. AD-011, AD-012 e AD-013 podem estar só no arquivo, sem commit. A AD-013 já fechou a Pergunta Aberta #2: a resposta na máquina não serve na rota simples.
3. AGENTS.md. O método é o tlc-spec-lean. Avise antes de gravar o plan.md e espere o sim.
4. medicoes/20261129T204522561359.md, pares q01 e q02. Não rode python -m switch.medicao.
5. switch/router.py, switch/pricing.py e switch/usage.py, só para ver a rota simples e a economia estimada como estão hoje.

Decisão já tomada, não reabra:
- A rota simples sai do modelo local e passa para gemini/gemini-3.1-flash-lite.
- Ela passa a gastar o limite da pessoa.
- A economia estimada dela vira o preço do modelo forte menos o preço do modelo barato.
- A rota de número continua na máquina.
- A frase de segurança não muda.
- Não há máquina da empresa a precificar (AD-012). A página segue com "custo da máquina não incluído" enquanto machine_monthly_usd não vier informado.

Fora desta sessão: menus no Open WebUI (AD-011), recriar o Docker, uso de preparação, push, pull request, merge e deploy. Não recrie os canais #financeiro, #juridico e #rh. O valor de chave e de senha não entra no repositório nem no chat.

Toda pergunta traz uma resposta recomendada com motivo. Grave o plano só depois do sim escrito. Commit local do plano só com esse sim. Sem push.

## Referenced files

- `.prd/chat-corporativo-com-switch.md`
- `.specs/STATE.md`
- `AGENTS.md`
- `medicoes/20261129T204522561359.md`
- `switch/router.py`
- `switch/pricing.py`
- `switch/usage.py`

## Answers so far

Recebidas em 2026-11-29, antes do `plan.md`. Não são a aprovação do plano.

- Nome no turno, no registro e no custo por modelo: `cheap-gemini`, no LiteLLM apontando para `gemini/gemini-3.1-flash-lite`.
- Histórico: turnos já gravados como `local-qwen` com custo zero ficam como estão.
- Medição: o plano muda o cálculo, o extremo e o rótulo. `python -m switch.medicao` espera um sim separado.
- Proxy: o plano só edita `litellm/config.yaml`. Reiniciar o LiteLLM espera um sim separado, sem recriar o Open WebUI nem os canais.
- Limite: opção `sem-limite`. A rota simples não tem limite: responde sempre, não move o contador, e só a rota forte gasta e trava. Substitui o "passa a gastar o limite" da AD-013. Registrado na AD-014.
