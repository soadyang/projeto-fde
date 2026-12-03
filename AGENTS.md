# AGENTS.md

Decisões já tomadas para este repositório. O método de construir uma feature é o `tlc-spec-lean`. Este arquivo não repete o método e não reabre o que ele já conduz.

## Precedência

1. `.prd/chat-corporativo-com-switch.md` — o que o produto é. Onde outro documento divergir, vale o PRD.
2. `.specs/STATE.md` — decisão tomada no meio do caminho que a feature seguinte tem de seguir.
3. Este arquivo — base, GitHub e o que está instalado.
4. `tlc-spec-lean` — como a feature é planejada, fatiada, commitada e revisada.

Pergunta de produto não reabre o que o PRD já fechou. Boundary e Journey não se reabrem aqui.

## O que o spec-lean conduz

Plano aprovado por escrito, fatia vertical, commit da fatia, um revisor que não escreveu o código, um passe de correção. Os arquivos da rodada são `request.md`, `plan.md`, `review.md` e `.specs/STATE.md`. O chat não substitui esses arquivos.

Uma mudança de até três arquivos, sem porta sem volta, pode pular o `plan.md`. O revisor ainda roda.

`git push`, pull request, merge, deploy e escrita em dado de produção só com um sim explícito para aquele ato. Plano aprovado autoriza editar e commitar localmente.

## Base

O chat é o Open WebUI, na interface dele. O gateway é o LiteLLM. O modelo da máquina sobe no Ollama. A regra das três rotas é deste projeto e fica na frente do LiteLLM.

Sem RAG. A demo roda na máquina local, no computador pessoal do autor. Não há máquina da empresa a precificar, nem preço de tabela para os 200 colaboradores. Sem `machine_monthly_usd`, a página de uso mostra "custo da máquina não incluído".

## GitHub

O remoto é GitHub. Branch, push, pull request e merge esperam um sim para aquele ato.

Havendo um pull request, a skill `the-judge` revisa o diff. Ela olha o PR. O revisor do spec-lean olha a feature contra o plano. Uma não substitui a outra.

Segredo não entra no repositório nem no chat. Nome de variável sim. Valor não.

## Testes

A regra que muda resultado mora numa camada que o teste alcança. O teste afirma o critério, não o que o código aconteceu de fazer. Tela se usa no browser, no tamanho da captura, antes de a fatia ficar pronta.

Comando de teste: `python -m pytest` na raiz do repositório. Lint e build não têm comando nesta fatia.

## Ainda vazio

Camadas e injeção de dependência. O formato da página de uso ficou na fatia do núcleo: `GET /uso` e `GET /api/uso`, administrador por `X-User-Email` ou `user_email`. A decisão vigente do frontend está em `.specs/STATE.md`, AD-017.

## Skills deste repositório

A skill entra quando a situação dela chega. Ninguém precisa nomeá-la. Só vale skill instalada neste repositório.

| Situação | Skill |
|---|---|
| Feature a construir | `tlc-spec-lean` |
| A feature não cabe num plano e em fatias | `tlc-spec-driven` |
| O PRD precisa ser escrito ou alterado | `tlc-prd` |
| Código dentro da fatia | `ponytail` |
| Frase que a pessoa vê na tela, ou texto que a banca lê | `humanizer` |
| Pull request no GitHub | `the-judge` |
| O trabalho precisa de um diagrama | `diagram-design` |
| Decisão fraca, termo solto, ou fato fora do repositório | `the-fool`, `the-jury`, `grilling`, `grill-with-docs`, `research`, `domain-modeling` |

`humanizer` não reescreve o PRD. `the-fool` e `the-jury` entram numa decisão fraca, não como passo final de toda fatia.
