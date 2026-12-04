# Review: nucleo-chat

Revisor: subagente novo, que não escreveu o código. Base `11761f1`, HEAD `be1ee2f`, mais o `plan.md` não commitado (só a linha `**Review:**`). Data: 2026-12-03.

## Veredito

**Precisa do passe de correção, pequeno.** O pedido foi atendido: levantamento, `plan.md` com `request.md`, quatro fatias verticais com `## Design` e `## Sources`, portas sem volta, assumptions e o corte até 08/12, e as quatro fatias construídas, testadas e commitadas. A regra das rotas, do limite, do registro e da frase de segurança não mudou (`switch/router.py` fora do diff; `SAFETY` igual). No browser, os três perfis entram, perguntam, veem a rota antes da resposta, batem o limite e leem uso e indicadores com os números iguais entre telas. Um defeito de tela quebra "conversas separadas" na vista (achado 1). O critério 54 não é cumprido como está escrito (achado 2). O resto são limites já declarados ou miudezas.

## Como foi conferido

- **Rodado:** `python -m pytest` na raiz: 192 passed, 2 avisos. `npx tsc -b` em `web/`: saída 0. O `npm run build` não foi rodado, para não reescrever o `web/dist` que o app em 8021 serve; o `web/dist` (22:29) é mais novo que o último commit em `web/src` (22:25).
- **Mutações (numa cópia de `switch/` e `tests/` no scratchpad, fora do repositório):** 15 mudanças de regra, cada uma contra os testes do núcleo. Todas derrubaram pelo menos um teste. Detalhe em "Regras e testes".
- **Browser:** Chromium 1228 dirigido por script com `playwright-core` 1.61.1 do cache do npm (o MCP `playwright` não foi usado). Para não mexer nos dados do app em 8021, subi uma cópia minha do `switch` em **127.0.0.1:8031** com uma **cópia descartável do banco** (`scratchpad/me/switch.db`, copiada de `scratchpad/rev/switch.db`), o mesmo gateway falso em 4021, `SWITCH_DEMO=1`, `SWITCH_DEMO_PASSWORD=demo-revisao`, `SWITCH_USD_BRL=5.50`; e outra em **8032** sem `SWITCH_DEMO`, com outra cópia (`scratchpad/me/off.db`). As duas foram paradas no fim. O app em 8021 só recebeu leituras de `GET /` e `GET /api/sessao`.
- **Estados que os dados não têm, por stub no browser (`page.route`):** erro do modelo depois da linha da rota (ndjson com `rota` e `erro`), `GET /api/uso` atrasado 3 s (Skeleton) e `GET /api/conta` com 500 (erro do bloco).
- **Capturas:** a pasta `.specs/features/nucleo-chat/captures/` não existe e o `request.md` diz "Nenhuma captura veio junto". Não há captura a comparar; as telas foram julgadas contra o PRD, os critérios e o `## Design` do plano. Imagens da revisão em `C:\Users\YANGOL~1\AppData\Local\Temp\claude\s\838840117223\scratchpad\me\shots\` (fora do repositório).
- **Não verificado aqui:** `docker compose up` (critério 22) e qualquer pergunta a modelo de verdade (critérios 47, 63, 76 "com o Compose no ar"): as portas 8000, 4000 e 11434 são de outro Compose e não há `.env`. O estado "servidor fora do ar" da entrada não foi aberto.

## Pedido, frase por frase

1. "leia .specs/STATE.md ... o PRD ... e o DESIGN.md": o plano cita AD-014, AD-022, AD-026, AD-029 e o `DESIGN.md` em Sources e no Design. Feito.
2. "Nesta sessão eu quero só o plano, sem código": o plano foi escrito e aprovado (`**Approved**: 2026-12-03`), e o código veio depois, em sessões com aprovação registrada. Feito.
3. "Levantamento. Uma tabela ... arquivo:linha ... Diga o que foi rodado e o que só foi lido": `plan.md:21-62`, com "Rodado" e "Lido" separados e o que não foi lido dito. Conferi por amostra: `api.py:116-120` (ramo `### Task:` na versão base) e `router.py:4-5` batem com o código de `11761f1`. Feito.
4. "O plan.md do núcleo em .specs/features/, com request.md junto": `.specs/features/nucleo-chat/plan.md` e `request.md`. Feito.
5. "O núcleo é: entrada com senha e atalho de troca ..., chat individual nas três rotas com conversas separadas, rota visível antes da resposta, limite na rota forte, uso, e painel de indicadores com as metas do PRD": todos construídos e usados no browser (ver abaixo). Exceção na vista: achado 1.
6. "Fatias verticais ... terminam usadas no browser": S1 a S4, cada uma com `switch`, teste e tela. Feito.
7. "O atalho '### Task:' em switch/api.py entra na fatia do chat": critério 36, S2; o ramo saiu de `api.py` e as duas rotas tratam o prefixo como pergunta comum (`tests/test_conversas.py:390`, `tests/test_api.py:357`). Feito.
8. "Os evals (E11, E16, E21 e E22 não batem com o roteador) entram na fatia dos indicadores": `evals/casos.jsonl` na S4; o painel mostra "18 de 22 (81,8%)" e "meta não atingida"; o teste exige que o conjunto que falha seja exatamente o marcado `falha_conhecida`. Feito.
9. "inclua as seções '## Design' e '## Sources' ... props do antd conferidas": `plan.md:308-321` e `390-446`, com a conferência refeita em `web/node_modules` a cada fatia. Feito. O Design previa contagem até o valor nos indicadores e o Bullet do `@ant-design/charts`; nenhum dos dois entrou, e o plano diz por quê (`plan.md:439`, linha S4 do Build).
10. "Liste as portas sem volta e as perguntas de produto ... com a sua recomendação e o motivo": Landing com dez portas e alternativa rejeitada; Assumptions com padrão, motivo e confirmação. Feito.
11. "a regra das rotas, do limite, do registro e da frase de segurança não se reabre": `switch/router.py` não está no diff; `SAFETY` igual; em `limits.py` só mudou "página de uso" para "página de limites" em duas frases, assumption confirmada. Feito.
12. "Os itens da fila da regra de corte ficam fora": não há tela de bônus, registro, pesquisa, cadastro, simulador, modelos, "Como funciona" nem vitrine. Feito.
13. "Revisão em 08/12 e tag v1.0 em 12/12: se o núcleo não couber até 08/12, diga onde cortar": `plan.md:362-384`. Feito.
14. "Pare quando o plano estiver escrito e espere a minha aprovação": aprovação registrada antes do build. Feito.

## Uso no browser

| Perfil | Tamanho e modo | O que foi feito | Resultado |
| --- | --- | --- | --- |
| Ana (colaboradora, 103% do limite na cópia) | 1440 claro | senha errada; entrar; perguntar "Qual o prazo?"; Shift+Enter; CPF formatado; pergunta longa na mesma conversa; pergunta forte em conversa nova; `.txt`; PDF com CNPJ; "Segurança"; voltar à conversa antiga; "Uso" | recusa com "O e-mail ou a senha não conferem." e e-mail mantido; cai em `#/chat`; "Rota simples · pedido curto e direto" à vista antes da resposta; CPF vai à rota de número e a pergunta seguinte, sem número, fica na de número ("havia CPF na conversa anterior"); forte bloqueada com a frase do PRD e a pergunta volta ao campo; `.txt` recusado com a frase do PRD; PDF com CNPJ dá "havia CNPJ no anexo"; frase de segurança igual à do `switch`; total do mês no chat (3.316 + 1.268 = 4.584 tokens, US$ 0,018199) igual ao de "Uso" |
| Helena (gestora, 94%) | 1440 claro; 390 escuro | troca de pessoa pela lista; "Limites": pedir 99999 para a Ana; salvar 1000 para o Bruno; "Uso"; `#/indicadores`; erro do modelo (stub) e "Tentar de novo"; Skeleton de "Uso" (stub); erro do bloco da conta (stub); lista de conversas no painel em 390 px | lista com perfil e setor; 422 "A soma dos limites ficaria em 101999 e o teto do setor é 10000." junto do campo e o valor volta a 2500; reserva e distribuído mudam; 403 com saída para "Chat"; o erro fica no lugar do turno, a pergunta no campo, e a nova tentativa responde; Skeleton no formato dos blocos; só o bloco da barra mostra o erro |
| Lúcia (gestora, setor sem teto) | 1440 claro | chat e rota forte; "Limites" | barra com "O administrador ainda não definiu o teto do setor."; 429 com a mesma frase; "Limites" mostra "o administrador ainda não definiu o teto do setor" |
| Administrador | 1440 claro e escuro; 390 escuro | entrar; `#/chat`; "Uso"; "Limites" com teto abaixo do distribuído e teto novo no RH | abre em "Indicadores"; 403 no chat e menu sem "Chat"; "Uso" com empresa, setores, "nenhum uso neste mês", "custo da máquina não incluído" e a frase; 422 "Já estão distribuídos 5500 tokens neste setor." e o valor volta; RH ganha teto 8000 |
| Carla, demo desligada (8032) | 1440 claro | entrar; modo escuro e recarregar; Sair | sem "Trocar de pessoa"; o modo escuro fica salvo; Sair volta à entrada |
| Sessão apagada | 1440 claro | apagar o cookie e clicar no menu; e recarregar | "Sua sessão terminou. Entre de novo." nos dois casos |

Indicadores contra Uso, no mesmo mês, antes da minha pergunta da Helena: custo de cada pessoa (Helena US$ 0,018808, Ana US$ 0,018199, as outras US$ 0,00) e "2 de 7" ativas batem com "Uso". Os números da medição batem com o PRD (US$ 0,492972, 0,246486, 0,188126; US$ 0,0246, 0,0123, 0,0094; 827 tokens).

## Achados

### 1. Turno aparece na conversa errada quando a pessoa troca de conversa durante o envio (critérios 27 e 28) — média

`web/src/pages/Chat.tsx:274-299`: `enviar` acrescenta o turno a `aberta`, seja qual for a conversa aberta quando a resposta chega (`setAberta((atual) => ... [...atual.data.turnos, feito.turno])`). O contador `pedido`, que `abrir` usa para descartar resposta atrasada, não é olhado em `enviar`, e a lista de conversas não fica desabilitada enquanto um turno espera (`Lista` não recebe `ocupado`). O `pendente` também não é ligado à conversa.

Reproduzido em 1440 claro (cópia 8031): a Ana envia "Pergunta-MARCA enviada na conversa Resuma" na conversa "Resuma" e, 250 ms depois, clica em "Qual o prazo?". Quando a resposta chega, o turno da MARCA aparece no fim de "Qual o prazo?", com "havia CNPJ na conversa anterior", que é o motivo da outra conversa. No banco está certo: recarregando e abrindo "Qual o prazo?", a MARCA não está lá. A tela mostra uma conversa herdando o turno de outra, que é o que o critério 27 e o PRD ("uma conversa não afeta a outra") proíbem de ver.
Evidência: `scratchpad\me\shots\troca-durante-envio.png`; script `scratchpad\me\s8.cjs`.

### 2. Critério 54 não é cumprido como está escrito — baixa (decisão do autor)

O critério diz que, sem teto no setor, a rota forte responde 429 com "O administrador ainda não definiu o teto do setor." **a todos do setor**. `switch/limits.py:100-103` (`forte_block`) olha primeiro o colaborador sem limite e devolve "Seu gestor ainda não definiu o seu limite.". Como um limite não pode existir sem teto, todo colaborador de setor sem teto recebe a frase do limite, nunca a do teto. O teste (`tests/test_conta.py:239`) só afirma o caso do gestor, por isso não pega. O build já declara isto (linha S3, limite 3) e a regra do limite não se reabre. O PRD só exige que o gestor veja a frase do teto (Journey, "Setor sem teto definido"), então o critério está mais forte que o PRD. Falta registrar a escolha: ou o critério 54 muda para "o gestor", ou a ordem de `forte_block` muda, que é reabrir a regra. Decisão do autor.

### 3. Conversa vazia "Nova conversa" fica na lista quando a primeira pergunta é bloqueada ou recusada — baixa

`Chat.tsx:262-269`: a conversa é criada no banco antes do envio. Quando a primeira pergunta volta 429 (ou o anexo é recusado), a conversa fica na lista como "Nova conversa", sem turno. Visto com a Ana a 103%: uma pergunta forte em conversa nova deixou uma conversa vazia na lista. Declarado no Build (S2, limite 4); fica aqui porque aparece logo na demonstração do bloqueio, que o PRD pede na banca.

### 4. A frase do 422 fica no campo depois de outra gravação na mesma tela — baixa

Em "Limites" (gestora e administrador), depois do 422, salvar com sucesso outra linha deixa a frase de erro da linha anterior à vista até recarregar. Visto com a Helena (erro na Ana, depois "Salvar" no Bruno) e com o administrador. Cosmético; o valor anterior volta certo.

### 5. Não verificado neste ambiente (critérios 22, 47, 63 e 76) — informação

O `docker compose up` e as perguntas a modelo de verdade não rodaram, aqui nem no build. As telas foram usadas com o `switch` real e um gateway falso (300 + 200 tokens, 1 s). Continua pendente para o autor, com o `.env` e as portas livres, como o STATE já diz.

### 6. Sobras fora do critério — informação

- `switch/session.py:14` (`public_url`, lê `OPENWEBUI_PUBLIC_URL`) e o `AttachmentCache` com `/v1/chat/completions` e `/process`, que ainda identificam a pessoa pelo cabeçalho `X-OpenWebUI-User-Email` com a chave. O plano os mantém até um plano curto depois de 08/12 (Out of scope); fica anotado.
- A tabela `sessions` não apaga sessões vencidas; só a do `sair` e a da troca. Sem efeito na demo.
- O 403 de limite ou teto de outro setor não grava `access_denied`, enquanto o PRD ("o uso e as conversas de outro setor ... o registro guarda 'entrada recusada'") pede. Nenhum critério do núcleo cobre isso; o levantamento (`plan.md:36`) já anotava.

## Regras e testes

Cada linha: a regra, o teste que a afirma, e se ele cai quando a regra está errada. "Mutação" quer dizer que a mudança foi feita numa cópia fora do repositório e os testes do núcleo foram rodados.

| Regra | Teste | Cai se a regra estiver errada? |
| --- | --- | --- |
| Linha da rota antes do modelo (30) | `test_conversas.py:224` | Sim. Mutação: gateway chamado antes da linha 1 → falha |
| Conversa anterior vem do banco, inclusive o anexo (29, 37) | `test_conversas.py:196`, `:211`, `:403` | Sim. Mutação: histórico sem o texto do anexo → falha |
| Conversa nova não herda (27) | `test_conversas.py:185` | Sim, pelo leitor: um histórico global daria rota de número e o teste espera simples |
| Três rotas e o contador (31 a 33) | `test_conversas.py:252`, `:268`, `:280` | Sim, pelo leitor: modelo, motivo, gasto e custo afirmados por valor |
| Evento sem texto e turno com texto, os dois ou nenhum (34) | `test_conversas.py:316`, `:338` | Sim. Mutação: `ROLLBACK` trocado por `COMMIT` → falha |
| Conversa alheia: 403 e `access_denied` (40) | `test_conversas.py:492` | Sim. Mutação: sem o evento → falha |
| Administrador fora do chat (25) | `test_conversas.py:113`, `test_conta.py:181` | Sim, pelo leitor: cinco rotas, cinco eventos |
| `### Task:` é pergunta comum (36) | `test_conversas.py:390`, `test_api.py:357` | Sim, pelo leitor |
| Bloqueio na rota forte, `blocked_by_limit` (52, 53) | `test_conta.py:191`, `test_conversas.py:301` | Sim. Mutação: sem o evento → falha |
| Aviso a partir de 80% (48, 51) | `test_conta.py:93` (parametrizado 250 a 1300) | Sim. Mutação: 81% → falha |
| Setor sem teto (54) | `test_conta.py:239` | Só para o gestor; ver achado 2 |
| Soma acima do teto, teto abaixo do distribuído (57, 60) | `test_conta.py:271`, `:297` | Sim, pelo leitor: frase e valor exatos |
| Virada do mês (62) | `test_conta.py:326` | Sim, pelo leitor: relógio em dezembro |
| Conta igual a "Uso" (49, 50) | `test_conta.py:136` | Sim, pelo leitor: tokens, entrada, saída e custo |
| Real ao lado do dólar (17) | `test_cotacao.py:45`, `:68`, `test_conta.py:157` | Sim. Mutação: real 1% maior → falha |
| Sessão de 12 h, só hash no banco (4, 6) | `test_session.py:61`, `:132`, `:165` | Sim. Mutações: 13 h → falha; token em claro em `sessions` → falha |
| Identidade só pela sessão (7) | `test_session.py:188` | Sim, pelo leitor: e-mail na query e no cabeçalho ignorados, 401 sem cookie |
| Troca encerra a sessão anterior (10) | `test_session.py:241` | Sim. Mutação: sem `close_session` → falha |
| Demo desligada: 404 (11) | `test_session.py:277` | Sim, pelo leitor |
| Pessoas ativas, meta 6 de 7 (69) | `test_indicadores.py:196`, `:205` | Sim. Mutação: meta 5 → falha |
| Custo por pessoa, meta US$ 10 (68) | `test_indicadores.py:155`, `:170` | Sim. Mutação: meta 0,6 da licença → falha |
| Rotas certas, 90% e todos os de número (70, 71) | `test_indicadores.py:249`, `:256`, `:264` | Sim. Mutação: meta 80% → falha |
| Proteção, modelo diferente de `local-qwen` (73) | `test_indicadores.py:285`, `:295` | Sim. Mutação: conta o local como fora → falha |
| Números da medição (66, 67) | `test_indicadores.py:118`, `:130` | Sim, pelo leitor: lê o JSON e compara com os literais do PRD |

O teste da tela não existe: os critérios de tela (1, 9, 13, 20, 26, 41, 42, 45, 46, 75) só foram provados no browser, pelo build e por esta revisão.

## Passe de correção

Feito em 03/12/2026, um passe só. O detalhe está na linha **Fix pass:** do `plan.md`.

| Achado | Desfecho |
| --- | --- |
| 1. Turno na conversa errada | Corrigido. A lista e o "Nova conversa" ficam desabilitados enquanto um turno ou anexo espera; o botão "Nova conversa" do cabeçalho em 390 px tinha o mesmo defeito e entrou junto. Reproduzido por script de browser antes e passando depois |
| 2. Critério 54 | Decisão do autor: o critério passou a dizer que o gestor recebe a frase do teto e o colaborador a do limite. Teste novo para o colaborador. `forte_block` não mudou |
| 3. Conversa vazia na lista | Decisão do autor (AD-037): a lista só mostra conversa com turno. Teste novo no `switch`; o front deixou de inserir "Nova conversa" na lista antes do primeiro turno |
| 4. Frase do 422 em "Limites" | Corrigido. Uma gravação boa em qualquer linha tira a frase de recusa das outras |
| 5. Compose e modelo de verdade | Sem correção: não dá para rodar aqui (portas 8000, 4000 e 11434 com outro Compose do autor, sem `.env`). Continua com o autor |
| 6. Sobras fora do critério | Sem correção: nenhum critério do núcleo cobre. A identidade pelo cabeçalho em `/v1/chat/completions` e `/process` e o `public_url` ficam para o plano curto depois de 08/12 (Out of scope do plano). Sessões vencidas que não são apagadas e o 403 de limite ou teto de outro setor sem `access_denied` (que o PRD pede) vão para o autor decidir num plano próprio |

