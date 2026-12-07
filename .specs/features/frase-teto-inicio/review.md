# Revisão: a frase do limite da gestora de setor sem teto, em "Início"

**Data:** 2026-12-07
**Revisor:** subagente novo no Fable 5.2, que não escreveu o código
**Alcance:** nenhum commit depois de `fddbbb4`; o trabalho é o que está sem commit: `web/src/pages/Inicio.tsx` (3 linhas trocadas, 1 comentário) e a pasta `.specs/features/frase-teto-inicio/`. Não há `plan.md` (mudança de um arquivo); a especificação é o `request.md`.
**Veredito:** aprovado. O pedido e as três decisões de produto estão atendidos no que foi rodado, e nenhum defeito de comportamento foi achado. Há 1 lacuna de teste de gravidade baixa (P1) e 3 observações (O1 a O3).

## Como foi conferido

**Rodado**

- `git status` e `git diff`: só `web/src/pages/Inicio.tsx` alterado; `switch/`, `tests/`, `Uso.tsx`, `Limites.tsx`, `Chat.tsx` e `BarraUso.tsx` fora do diff.
- `python -m pytest` na raiz: 444 passed. `npx tsc -b` em `web/`: saída 0.
- `web/dist/assets/index-C-9pGMmN.js` contém "Seu limite depende do teto do setor." e é mais novo (20:14:47) que o `Inicio.tsx` (20:09:54).
- O `switch` real na porta 8064, com `serve_review.py`, banco descartável no scratchpad, `SWITCH_DEMO=1` e gateway que recusa qualquer chamada. O teto do RH (3000) e o limite da Lúcia (1000) foram gravados pelas rotas reais (`PUT /api/setores/rh/teto` como administrador, `PUT /api/pessoas/{email}/limite` como Lúcia). Nenhum turno foi gravado, nenhuma pergunta foi feita a modelo e nenhum stub de resposta foi usado.
- A tela no Playwright MCP: entrada com e-mail e senha como Lúcia pelo formulário; as trocas de pessoa seguintes por `POST /api/trocar` com a sessão do browser, e recarga da página.
  - Lúcia, setor sem teto, em 1440x900 e 390x844, claro e escuro (4 combinações): o cartão "Reserva do RH" mostra "o administrador ainda não definiu o teto do setor" e o cartão "Seu limite na rota forte" mostra "Seu limite depende do teto do setor.", com `data-estado="sem_limite"`, em uma linha (28 px de altura) nas duas larguras, sem rolagem horizontal. Texto `rgb(20,20,20)` sobre branco no claro e `rgb(244,244,242)` sobre grafite no escuro; o amarelo fica só no cartão da reserva.
  - Helena (gestora do Financeiro, também sem teto): a mesma frase nova.
  - Ana (colaboradora de setor sem teto): "Seu gestor ainda não definiu o seu limite.", como antes.
  - Lúcia depois do teto de 3000 no RH: a reserva mostra os números e o cartão do limite volta à frase do `switch`, "Defina seu limite na página de limites antes de usar a rota forte.". Depois do limite de 1000: "0%" e "0 / 1000 tokens (0%)". Helena, ainda sem teto, continua com a frase nova.
  - Com a Lúcia sem teto, as outras telas: a faixa do chat mostra "O administrador ainda não definiu o teto do setor."; "Uso" e "Limites" mostram "o administrador ainda não definiu o teto do setor". Nenhuma mostra a frase nova.
  - `GET /api/inicio` e `GET /api/conta` em cada um dos cinco estados acima (Lúcia sem teto, Helena, Ana, Lúcia com teto, Lúcia com limite): `conta` igual campo a campo (tirado o `cotacao`); para a Lúcia sem teto, `conta.mensagem` continua "O administrador ainda não definiu o teto do setor.".

**Só lido:** `request.md`, `web/src/pages/Inicio.tsx` inteiro, `switch/limits.py`, `switch/inicio.py`, `account_view` em `switch/conversa.py:78-102`, `switch/usage.py:272`, as rotas de teto e limite em `switch/api.py`, `tests/test_inicio.py:205-215` e `:377-381`, a observação O3 de `.specs/features/tela-inicial/review.md`.

**Sem verificar:** `npm run build` não foi rodado, para não reescrever o `web/dist` que o servidor da revisão servia (o `tsc -b` passou e o bundle já traz a frase). Na captura de página inteira em 390 os dois últimos cartões ("Sem limite definido" e "Suas perguntas no mês") não apareceram; não rolei a página para confirmar que é a entrada ao rolar, e esses cartões estão fora do diff. Leitor de tela, razão de contraste calculada e `prefers-reduced-motion` não foram conferidos; o texto novo usa o mesmo `Typography.Text` e as mesmas cores do texto que substitui. O gestor com `setor` nulo e o gestor com `aviso_teto` e conta com percentual não existem no `switch` (O1) e não foram forçados por stub.

**Capturas:** nenhuma veio com o pedido, e não há pasta de capturas. A comparação foi contra o texto do `request.md`. As minhas capturas (`rev-*.png`), o snapshot e o log de console em `.playwright-mcp/` foram apagados. O servidor da 8064 foi parado e o banco descartável apagado. `data/switch.db`, o Compose e a porta 8000 não foram tocados. Nada foi alterado no código nem commitado.

## Pedido, frase a frase

| Pedido | Onde está | Conferido |
| --- | --- | --- |
| Trocar a frase do cartão do limite por "Seu limite depende do teto do setor." | `Inicio.tsx:182` | rodado: texto exato na tela, com o ponto final |
| Só para o gestor | `Inicio.tsx:85`, `semTeto={gestor && !!setor?.aviso_teto}` | rodado: Lúcia e Helena mudam, Ana não |
| Só quando o setor não tem teto (`setor.aviso_teto` não nulo) | `Inicio.tsx:85` | rodado: com o teto de 3000 a Lúcia volta à frase do `switch`; Helena, sem teto, segue com a nova |
| O colaborador e o gestor de setor com teto continuam como estão | ramo `conta.mensagem` de `Inicio.tsx:182` e o resto de `Limite` sem mudança | rodado: Ana, Lúcia com teto sem limite, Lúcia com limite |
| A frase não aparece mais duas vezes lado a lado | cartões da reserva e do limite | rodado nas 4 combinações de largura e tema |
| Sem mexer na regra | `switch/` fora do diff | rodado: `git diff`, pytest 444 |
| Sem mexer no texto de "Uso", "Limites" e da faixa do chat | arquivos fora do diff | rodado: as três telas com a Lúcia sem teto |
| `conta` continua igual a `GET /api/conta` | a troca é só na tela; `switch/inicio.py` fora do diff | rodado nos cinco estados; `tests/test_inicio.py:215` afirma a igualdade |
| Só em "Início" | `Inicio.tsx` | rodado |
| Mudança de um arquivo, `web/src/pages/Inicio.tsx` | `git status` | rodado |

## Regras e os testes delas

| Regra | Teste | Falharia se a regra estivesse errada? |
| --- | --- | --- |
| A frase nova aparece para o gestor com `aviso_teto` não nulo, e só para ele | nenhum | Não. O front não tem executor de teste (`web/package.json` só tem `dev`, `build`, `typecheck`, `preview`). Tirar o `gestor &&`, inverter a condição ou errar a frase não derruba nada. Ver P1. |
| `conta` de "Início" é a de `GET /api/conta` | `tests/test_inicio.py:205-215` | Sim: compara o objeto inteiro. Se alguém trocasse a frase no `switch` em vez de na tela, falharia. |
| `aviso_teto` é a frase de `cap_notice` no setor sem teto e nulo no setor com teto | `tests/test_inicio.py:377-381`, `:340` e `:355` | Sim: afirma o texto exato e o `None`. É a entrada da condição da tela. |
| Os textos do `switch` não mudam | `tests/test_limits.py:282-283`, `tests/test_conta.py:248` | Sim: texto exato. |

## Problemas

- **P1 (baixa). A regra da troca não tem teste.** A condição `gestor && !!setor?.aviso_teto` e a frase moram em `Inicio.tsx:85` e `:182`, numa camada que nenhum teste alcança. O `CLAUDE.md` pede que "a regra que muda resultado more numa camada que o teste alcança". Evidência: `grep` por "depende do teto" acha a frase só em `Inicio.tsx`; não há arquivo de teste em `web/`. O que segura hoje é o uso no browser (o do build e o desta revisão). O pedido fixou a mudança em um arquivo e manteve `conta` igual a `GET /api/conta`, então levar a frase para o `switch` contraria o pedido; fechar a lacuna pede um teste de tela, que o repositório ainda não tem. Decisão do autor: aceitar como está ou abrir isso junto com o primeiro teste de front.

## Observações

- **O1. A condição no código é a do pedido mais "conta sem limite" (só lido).** A frase nova só sai no ramo `conta.estado === "sem_limite" || conta.percentual === null` (`Inicio.tsx:178`). No `switch` os dois andam juntos: `aviso_teto` não é nulo quando `monthly_cap_tokens` do setor é nulo (`usage.py:272`), e com o teto nulo `account_view` devolve sempre `sem_limite` (`conversa.py:87-88`). As duas leituras vêm da mesma coluna. Não há estado alcançável em que o gestor tenha `aviso_teto` e percentual.
- **O2. O build está sem commit.** O `request.md` registra "Review: sent at fddbbb4, com o build sem commit". O `CLAUDE.md` descreve o commit da fatia antes da revisão. Não muda o veredito; o commit fica para depois desta revisão, com `request.md` e `review.md` juntos.
- **O3. Número da reserva lido no meio da animação.** Na leitura automática 0,9 s depois da carga a reserva apareceu como "2.999" e "1.999" para um teto de 3000: é o `CountUp` ainda contando, fora do diff. Não conferi o valor final na tela; `GET /api/inicio` não foi comparado nesse campo.
