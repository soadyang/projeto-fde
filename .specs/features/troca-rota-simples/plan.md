# Troca da rota simples

**Approved**: 2026-11-29 - user: "aprovo"
**Settled mid-build:** none
**Review:** ainda não enviado
**Fix pass:** ainda não feito

## Problem

Hoje um pedido curto e direto responde na máquina, com `local-qwen`, e o custo gravado é zero. A economia estimada dessa rota é o preço inteiro do modelo forte. Em `medicoes/20261129T204522561359.md`, q01 e q02, essa resposta inverte quem emite a nota de débito e o efeito no saldo. A referência forte descreve a nota de débito como cobrança de quem vende. A banca de 15/12/2026 veria, na rota simples, uma resposta que você já recusou, e uma economia que trata essa rota como gratuita.

Quando esta troca entrar, o pedido curto e direto responde em `cheap-gemini`. O contador e o bloqueio continuam só na rota forte: sem teto, sem limite ou aos 100%, a rota simples segue respondendo. A economia de um turno novo é o preço do forte menos o custo gravado do barato. Turnos já gravados ficam como estão. A frase de segurança e o aviso "custo da máquina não incluído" ficam os mesmos.

## Shape

Reutiliza o Open WebUI, o LiteLLM, o Ollama, `switch.router`, `switch.pricing`, `switch.api`, `switch.store`, `switch.limits`, `switch.usage`, `switch.page`, `switch.medicao` e `switch.breakeven`. A regra que muda o resultado mora nesses módulos, no alcance de `python -m pytest`.

1. A pergunta entra em `POST /v1/chat/completions` e `switch.api` (exists) chama `switch.router` (exists).
2. Na rota simples, `switch.gateway` (exists) chama `cheap-gemini` no `litellm` (exists), com o modelo declarado em `litellm/config.yaml` (exists). `switch.pricing` (exists) calcula o custo e `switch.store` (exists) grava o turno. O limite não é consultado.
3. Na rota de número, o mesmo caminho chama `local-qwen` (exists), grava custo zero e não soma tokens ao limite.
4. Na rota forte, `switch.limits` (exists) aplica o bloqueio de hoje. Liberada, chama `strong-gemini`. Bloqueada, responde 429, grava `blocked_by_limit` sem texto e não chama o `litellm` (exists).
5. `switch.usage` (exists) lê os turnos e `switch.page` (exists) mostra a economia, o custo por modelo e a frase da máquina.
6. `switch.medicao` (exists) passa o custo por token da rota simples para `switch.breakeven` (exists). O comando não roda nesta feature.
7. out: o rodapé do turno e a página `/uso`.

```mermaid
flowchart TD
    API["switch.api (exists)"] -->|1| RTR["switch.router (exists)"]
    RTR -->|2 simples| GW["switch.gateway (exists)"]
    CFG["litellm/config.yaml (exists)"] -->|2 declara cheap-gemini| LL["litellm (exists)"]
    GW -->|2 e 3| LL
    GW -->|2| PRC["switch.pricing (exists)"]
    PRC -->|2 grava turno| DB["switch.store (exists)"]
    RTR -->|3 numero local-qwen| GW
    RTR -->|4 forte| LIM["switch.limits (exists)"]
    LIM -->|4 libera| GW
    LIM -->|4 bloqueia 429| DB
    USG["switch.usage (exists)"] -->|5| PG["switch.page (exists)"]
    USG -->|5 lê| DB
    MED["switch.medicao (exists)"] -->|6| BRK["switch.breakeven (exists)"]
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | Rota simples era resposta na máquina, custo zero, fora do limite. Passa a ser resposta de `cheap-gemini`, com custo do modelo barato, e continua fora do limite. Quem decide hoje: `switch.router`, `switch.pricing`, `switch.api`, `switch.store.account` e `switch.usage`. |
| stored data | Nada a migrar. Turno antigo `simples` / `local-qwen` / custo zero permanece. |
| readers | Rodapé do turno, `/uso`, `/api/uso`, `/registros`, `/api/registros` e o relatório que `switch.medicao` gera na próxima execução. |

```mermaid
erDiagram
    USER ||--o{ USAGE_EVENT : "records"
```

New: nothing - no new entity. One-way constraints: the cheap-gemini rate written into the cost of a new simple turn (door 1).

## Surface

None - nothing consumed outside. `POST /v1/chat/completions` continua 200 na rota simples, 429 só na rota forte, 401 sem credencial, 403 sem entrada no setor e 422 para pergunta vazia ou anexo recusado. Quem chama continua sendo o Open WebUI com `SWITCH_API_KEY`.

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| Preço do modelo barato gravado no turno novo | Em `switch/pricing.py`, `RATES["cheap-gemini"] = (Decimal("0.25"), Decimal("1.50"))`, dólares por milhão de tokens, entrada e saída, só texto | Confiar no header `x-litellm-response-cost`: a nota em `docs/pesquisa-modelo-pago.md` já registrou que um id Gemini pode faltar no mapa interno do LiteLLM e devolver custo zero |

- Nothing else in this change is hard to reverse

## Criteria

### S1: Pedido curto responde em cheap-gemini e o limite não se move (P1)

A pessoa manda um pedido curto e direto, vê `cheap-gemini` no turno, e o contador da rota forte fica no mesmo número.

**Acceptance Criteria**

1. WHEN a mensagem não tem CPF nem CNPJ formatado, não tem anexo, tem no máximo 200 caracteres e não tem palavra da lista atual THEN `switch.router` SHALL escolher a rota `simples`, o motivo `pedido curto e direto` e o modelo `cheap-gemini`
   - `Qual a diferença entre nota de débito e crédito?` → `simples`, `cheap-gemini`; a mesma frase com anexo PDF → `forte`, `strong-gemini`; `Confira o CPF 123.456.789-00` → `numero`, `local-qwen`; texto com `contrato` → `forte`, `strong-gemini`
2. WHEN `POST /v1/chat/completions` responde a rota simples THEN o rodapé SHALL conter `Rota: simples`, `Motivo: pedido curto e direto` e `Modelo: cheap-gemini`, e o turno gravado SHALL ter `model_id` `cheap-gemini` e `cost_usd` igual a `cost_usd("cheap-gemini", prompt_tokens, completion_tokens)`
   - 500 de entrada e 200 de saída → `0.000425`; 0 e 0 → `0.000000`
3. WHILE a pessoa está sem limite, o setor está sem teto, ou o gasto da rota forte já está em 100% ou mais, WHEN ela manda um pedido da rota simples THEN `POST /v1/chat/completions` SHALL responder 200 com `cheap-gemini`, SHALL NOT gravar `blocked_by_limit` e o gasto da rota forte SHALL permanecer o mesmo
   - Ana em `1050 / 1000` manda `Qual o prazo de emissão?` → 200, gasto segue `1050`; Ana sem limite manda a mesma frase → 200; Helena em setor sem teto manda a mesma frase → 200; Ana em `1050 / 1000` manda `Revise este contrato` → 429 `Você atingiu 100% do seu limite mensal na rota forte. Peça aumento ao gestor do seu setor.`
4. WHEN a pergunta cai na rota de número THEN o sistema SHALL chamar `local-qwen`, gravar custo `0.000000` e deixar o gasto da rota forte inalterado
   - `Confira o CPF 123.456.789-00` → 200, `numero`, `local-qwen`
5. WHEN a pergunta começa com `### Task:` THEN o sistema SHALL chamar `local-qwen` e SHALL NOT gravar turno
6. The system SHALL manter estas frases, caractere por caractere: `Limite do mês (rota forte): `, `Aviso: você atingiu 80% do seu limite mensal na rota forte.`, `Você atingiu 100% do seu limite mensal na rota forte. Peça aumento ao gestor do seu setor.`, `Você atingiu 100% do seu limite mensal na rota forte. Ajuste seu limite ou use a reserva na página de uso.`, `Defina seu limite na página de uso antes de usar a rota forte.`, `Seu gestor ainda não definiu o seu limite.`, `O administrador ainda não definiu o teto do setor.`
7. WHEN o LiteLLM falha na chamada de `cheap-gemini` THEN `POST /v1/chat/completions` SHALL responder 502 com `Não foi possível obter resposta do modelo agora. Tente novamente.` e SHALL NOT gravar turno
8. WHEN o proxy lê `litellm/config.yaml` THEN o arquivo SHALL declarar `model_name: cheap-gemini` com `model: gemini/gemini-3.1-flash-lite` e `api_key: os.environ/GEMINI_API_KEY`, sem valor de chave no arquivo

### S2: A página mostra a diferença no turno novo e o preço inteiro no turno antigo (P1)

Gestor e administrador abrem `/uso` e veem a economia da rota simples com a palavra `estimado`. O colaborador continua sem valor em dinheiro.

**Acceptance Criteria**

9. WHEN `switch.usage` monta a economia THEN cada turno `simples` ou `numero` SHALL entrar como `cost_usd("strong-gemini", prompt_tokens, completion_tokens)` menos o `cost_usd` gravado, o turno `forte` SHALL ficar de fora, e o rótulo SHALL acabar com `estimado`
   - turno novo `simples`, 500 + 200, custo gravado `0.000425` → `US$ 0,005575 estimado`; turno antigo `simples`, 500 + 200, custo gravado `0` → `US$ 0,006 estimado`; turno `numero`, 1000 + 500, custo `0` → `US$ 0,014 estimado`
10. WHEN `machine_monthly_usd` não vem informado THEN `/uso` e `/api/uso` SHALL mostrar `custo da máquina não incluído` e SHALL NOT preencher saldo estimado
11. The system SHALL manter a frase de segurança: `Quando a pergunta, o anexo ou a conversa anterior trazem um CPF ou CNPJ formatado, a resposta é dada na máquina e o texto não sai da empresa. Fora desse caso não há garantia: a pergunta pode ser respondida por um modelo de fora, mesmo que traga outro dado sensível.`
12. WHEN o leitor é colaborador THEN `/api/uso` e `/api/registros` SHALL omitir `cost_usd` e `cost_label`, e o percentual do limite SHALL usar só os tokens da rota forte
13. WHEN o leitor é gestor ou administrador e existe um turno novo `cheap-gemini` THEN a lista de modelos SHALL incluir `cheap-gemini` com o custo gravado, e um turno antigo `local-qwen` SHALL continuar nessa linha

### S3: O relatório ganha o extremo da rota simples (P1)

O cálculo do ponto de empate e o texto do relatório passam a nomear o uso todo na rota simples. O comando não roda e o arquivo de 29/11 permanece.

**Acceptance Criteria**

14. WHEN `switch.breakeven` recebe o custo por token da rota simples THEN os cenários SHALL ser `100% na rota forte`, `100% na rota simples` e `escolha do autor`, nessa ordem
   - custo por token `0.000001`, turno médio `1000`, licença `20` a `30`, máquina omitida → `100% na rota simples: 20.000.000 a 30.000.000 tokens por pessoa no mês, cerca de 20.000 a 30.000 turnos.` e a linha segue com `custo da máquina não incluído`
15. WHEN `switch.medicao` mede a passagem B THEN o custo da rota simples SHALL ser a soma de `cost_usd("cheap-gemini", ...)` dos turnos simples, e o custo por token desse extremo SHALL ser esse custo dividido pelos tokens desses turnos
   - um turno simples de 500 + 200 na passagem B → custo da rota `0.000425`, não `0`
16. WHEN `switch.medicao` renderiza o relatório THEN a resposta da rota simples SHALL aparecer na linha `Resposta na rota simples:` e a rota de número SHALL continuar fora da qualidade
17. IF a rota simples da passagem B não tem tokens THEN o extremo `100% na rota simples` SHALL dizer `o custo medido por token é zero`

## Out of scope

| Excluded | Why |
| --- | --- |
| Rodar `python -m switch.medicao` | Gasta a chave paga. Espera um sim separado. O arquivo `medicoes/20261129T204522561359.md` não é reescrito |
| Reiniciar o LiteLLM, recriar o Docker ou os canais `#financeiro`, `#juridico` e `#rh` | O plano só edita `litellm/config.yaml`. O restart espera um sim separado |
| Menus no Open WebUI | AD-011, sessão posterior |
| Uso de preparação | Fora desta feature |
| Push, pull request, merge e deploy | Cada um espera um sim |
| Regravar `usage_events` antigos | Resposta desta rodada: manter |
| Mudar a regra dos 200 caracteres, das palavras ou do anexo | A troca é o modelo que responde, não quem cai na rota |
| Frase de segurança | Pedido e AD-014 |
| Preço mensal da máquina | AD-012. Sem `machine_monthly_usd`, a página segue com `custo da máquina não incluído` |
| Valor de chave ou senha | Não entra no repositório nem no chat |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Nome visível | `cheap-gemini` | Opção escolhida nesta rodada. O id do provedor fica no config, como `strong-gemini` | y |
| Preço de texto | US$ 0,25 entrada e US$ 1,50 saída por milhão | Tabela já gravada em `docs/pesquisa-modelo-pago.md`, a mesma nota da AD-002. Áudio a US$ 0,50 não entra: o produto só tem texto e PDF de texto | y |
| Histórico | não migra | Opção escolhida: turno antigo com custo zero continua valendo o preço inteiro do forte | y |
| Limite | só a rota forte | Opção `sem-limite`, AD-014. Substitui o "passa a gastar o limite" da AD-013 | y |
| Medição e proxy | código e config, sem executar e sem reiniciar | Opções escolhidas nesta rodada | y |
| Rótulo do relatório novo | `Resposta na rota simples:` | O rótulo atual, `Resposta na máquina`, deixaria de ser verdadeiro. O par com `Referência forte:` permanece | y |

**Open questions:** none - all resolved or logged above.

## Differences from the source

| Source shows | Product shows | Confirmed |
| --- | --- | --- |
| A rota simples no modelo barato passa a gastar o limite e para junto com a rota paga | A rota simples responde sempre, não move o contador, e só a rota forte gasta e trava | y - AD-014 |
| Aos 100%, sem limite ou sem teto, seguem as rotas respondidas na máquina | A rota simples segue nesses três estados, em `cheap-gemini`, fora da máquina. A rota de número segue em `local-qwen` | y - AD-014 |
| A medição de 29/11 mostra a resposta da rota simples vinda da máquina | O turno novo mostra `cheap-gemini`. O arquivo `medicoes/20261129T204522561359.md` não é reescrito | y - AD-014 |

## Sources

- `.prd/chat-corporativo-com-switch.md` - binding - Journey da rota simples, do limite e da frase de segurança
- `medicoes/20261129T204522561359.md` - binding - q01 e q02, evidência do julgamento já fechado
- `.specs/STATE.md` AD-012 e AD-014 - binding - máquina sem preço e a rota simples fora do limite
