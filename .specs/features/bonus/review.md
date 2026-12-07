# Review: os bônus

Revisão de `bfa46bd..e8ef1f0` (S1 em `9247600`, S2 em `8804583`, S3 em `e8ef1f0`) mais o que estava sem commit (só a linha `**Review:**` do `plan.md`). Revisor: subagente novo, modelo forte (AD-004). Nenhum código foi alterado, nada foi commitado, `data/switch.db`, o Compose e o Vite da 5173 não foram tocados, e nenhuma pergunta paga foi feita.

## Verdict

**Falta um passe de correção: um achado médio na tela, quatro baixos.** A regra e os testes estão certos e firmes, e os 33 critérios passam no que foi usado, menos o 12 num caso.

- O pedido, frase por frase: o plano saiu com `request.md` e `plan.md`, levantamento, fatias, porta e perguntas com recomendação; a pergunta do botão por pessoa virou a P7 e a S3; "zerar o consumo" ficou fora, e a tela não tem controle para isso. A aprovação está na linha `**Approved**`.
- Regra: no `switch` só entraram duas linhas em `switch/usage.py` (`bonus_tokens` na pessoa e no setor). 19 mutantes meus da regra caíram todos em `tests/test_bonus_tela.py` (tabela abaixo).
- Tela: usada no browser em 1440 e 390 px, claro e escuro, pelo clique, pelo teclado e pelo toque. Os critérios 8 a 11, 13 a 17, 21 a 26 e 29 a 32 passam.
- O critério 12 falha num caso, e junto dele mora o achado médio: o campo do diálogo lê "1.000" como 1 e "1,5" como 15, num ato que não se desfaz.
- Nenhuma captura veio com o pedido, então não houve comparação com captura; a tela foi conferida contra os critérios e o Gate do `DESIGN.md`.

## Como foi conferido

**Rodado:** `python -m pytest` na raiz, 282 passed; `npx tsc -b` e `npm run build` em `web/`, sem erro. Mutação da regra numa cópia descartável de `switch/` e `tests/` fora do repositório (apagada no fim). Browser: Playwright próprio, com o `switch` real na 8040, banco descartável (recriado na subida) e gateway falso de 600 tokens por resposta. O estado veio de uso pela interface (perguntas da Ana e do Bruno pelo chat, bônus, teto e zerar pela tela) e de três `PUT` de preparação pela API no banco descartável. Recusas que a tela não deixa chegar à API, a falha do `PUT`, o carregando, o erro e a releitura que falha foram por stub no browser. Scripts e capturas ficaram na pasta temporária da sessão, fora do repositório. O servidor da 8040 foi parado.

**Só lido:** `web/src/pages/Limites.tsx`, `web/src/api.ts`, `web/src/index.css`, `switch/usage.py`, `switch/limits.py`, `switch/store.py`, `switch/api.py`, `switch/conversa.py`, o PRD, o `STATE.md` e o Gate.

**Sem verificar:** Firefox, WebKit, leitor de tela, o Compose e o modelo de verdade. O `web/` não tem executor de teste: o que é só da tela (botão desligado, `POST` sem `month`, foco) tem prova só no browser.

### Cada regra e o teste dela

Mutante aplicado na cópia; "cai" quer dizer que `tests/test_bonus_tela.py` falhou com ele.

| Critério | Mutante | Resultado |
| --- | --- | --- |
| 1 | `bonus_tokens` da pessoa sempre 0 | cai (6 testes) |
| 2 | mês padrão do bônus fixo em outro mês | cai (8) |
| 3 | `GET /api/conta` ignora o bônus | cai (5) |
| 3 | bloqueio com `>` no lugar de `>=` | cai (1, o caso de 1050 / 1050) |
| 4 | frase do 403 trocada | cai |
| 4 | gestor de outro setor passa | cai |
| 4 e 5 | reserva não é conferida | cai (2) |
| 6 | bônus da conta somado sem o mês | cai (o teste do relógio em dezembro) |
| 7 | limite novo ignora os bônus do mês | cai |
| 19 | `bonus_tokens` do setor sempre 0 | cai (3) |
| 20 | frase do 403 do setor trocada | cai |
| 20 | setor sem teto aceita bônus | cai |
| 26 | teto abaixo dos limites passa | cai |
| 28 | `percent` 0 com limite 0 | cai |
| 28 | limite 0 não bloqueia | cai |
| 28 | bônus recusado para limite 0 | cai |
| 28 | zerar apaga os bônus do mês | cai |
| 28 | limite 0 gravado como sem limite | cai (3) |

Um vigésimo mutante, o limiar de "acima de 80%" em `limit_state` (o `state` que o critério 8 mostra), passa em `test_bonus_tela.py` e cai em 17 testes da suíte antiga. A regra está coberta, fora do arquivo novo. Nenhum teste existente mudou no diff.

### O que o browser mostrou

- S1: Ana bloqueada por duas perguntas pelo chat (barra "1200 / 1000 tokens (120%)", a terceira recusada com a frase de 100%). Helena: "bloqueado" na linha da Ana; Bruno com "Dar bônus" desligado e a dica "Defina o limite antes de dar o bônus." no ponteiro, no foco e no toque; diálogo com "Dar bônus a Ana Lima", "Mês: Dezembro de 2026 · Reserva do setor: 1.000 tokens", a frase e os dois botões; botão desligado vazio, com 0 e com -5; 1001 recusado com "A reserva do setor é 1000." junto do campo e o resumo igual; Esc e Cancelar fecham sem `POST` e devolvem o foco a "Dar bônus a Ana Lima"; 500 pelo clique manda `{"tokens":500}`, sem `month`, mostra "Bônus de 500 tokens para Ana Lima.", reserva 1.000 para 500, distribuído 9.000 para 9.500, linha com "Bônus do mês 500 · Limite do mês 1.500" e "acima de 80%". "Uso" da Helena: "1200 / 1500 (80%) acima de 80%". Ana: barra "1200 / 1500 tokens (80%)", a rota forte respondeu, e "Uso" dela com "1.800 / 1.500". Em 390 escuro pelo teclado, 3.000 de bônus zeram a reserva: a frase do critério 14 aparece e os três "Dar bônus" ficam desligados.
- S2: Jurídico e RH com "Subir teto do mês" desligado e a dica no ponteiro, no foco e no toque; diálogo com o setor, o mês, "Teto de todo mês: 10.000 tokens" e a frase; desligado vazio, com 0 e com -5; recusa por stub junto do campo, tela igual; Esc e Cancelar devolvem o foco; 2000 manda `{"tokens":2000}`, mostra "Teto de Financeiro neste mês: 12.000 tokens.", e o resumo fica "Reserva 2.500 · Teto do mês 12.000 · Distribuído 9.500", com "Bônus do mês 2.000 · Teto de todo mês 10.000" (12.000 - 9.500 = 2.500, na empresa e no setor); teto de todo mês 8999 com 9000 distribuídos recusado com "Já estão distribuídos 9000 tokens neste setor." junto do campo. O `/uso` da V1: "Teto 12500 · distribuído 11500 · reserva 1000", igual a "Limites" naquele momento.
- S3: confirmação com "Zerar o limite de Ana Lima?", a frase e "Cancelar" / "Zerar limite"; Cancelar e Esc sem `PUT`; falha por stub com a frase só na linha da Ana, campo em 1000 e resumo igual; Bruno com limite 500 e gasto 600 zerado pelo teclado em 390 escuro: `PUT` com `{"monthly_limit_tokens":0}`, reserva 500 para 1.000, "bloqueado", "Zerar limite" desligado, "Dar bônus" ligado; "Uso" da Helena "600 / 0 (100%) bloqueado"; Bruno no chat com "600 / 0 tokens (100%)", a pergunta recusada e o gasto igual; bônus de 1.000 reabre ("600 / 1000", respondeu, "1200 / 1000").
- Carregando (2 `Skeleton`), erro por bloco com "Tentar de novo" (que recarrega) em 1440 claro e 390 escuro. Colaborador em `#/limites`: "Esta tela não é do seu perfil", com "Ir para Chat". Sem rolagem lateral em nenhum dos quatro modos, nem com a confirmação aberta em 390 px. Único erro de console: os 422 e 429 esperados.

## Findings

### Médio

**M1. O campo do diálogo lê "1.000" como 1 e "1,5" como 15, e o bônus não se desfaz (critério 12).**
`web/src/pages/Limites.tsx:272` (`valid`) e `:302-318` (o `InputNumber` com `precision={0}`, sem leitura de pt-BR). O mesmo `DialogoTokens` serve "Dar bônus" e "Subir teto do mês".

- No browser, diálogo da Ana: digitado "1.000", o botão "Dar bônus" fica ligado e o `POST` sai com `{"tokens":1}`. Digitado "1,5", o botão fica ligado e o `POST` sai com `{"tokens":15}`. Os dois `POST` foram interceptados por stub, nada foi gravado. "1.5" e "1.500" desligam o botão; "1 000" liga (não medi o que manda).
- O critério 12 pede o botão desligado para "um valor que não é inteiro positivo"; "1,5" passa.
- O próprio diálogo escreve "Reserva do setor: 1.000 tokens" e a linha escreve "Limite do mês 1.500": a tela ensina o formato que o campo lê errado. O aviso de sucesso diria "Bônus de 1 tokens para Ana Lima." depois de gravado, e as tabelas de bônus só somam.
- A linha `**Build:**` já anota "lê '1.000' como 1, como o campo de limite de hoje". A diferença é que o limite se regrava, e o bônus e o teto do mês não. O dano de um erro é pequeno (um bônus de 1 token e outro em seguida), mas é o fluxo que a demonstração mostra.
- Não há teste que pegue: o `web/` não tem executor.

### Baixo

**B1. A confirmação de "Zerar limite" diz que a rota forte para, e para quem tem bônus no mês ela continua.**
`web/src/pages/Limites.tsx:388`. A frase é a do critério 29, palavra por palavra, e o caso é o "caso forte" do critério 28: os dois não combinam. No browser: Ana com limite 1000, bônus de 3.500 no mês e gasto 1.800; confirmei "Zerar limite"; a linha ficou com limite 0, "Bônus do mês 3.500 · Limite do mês 3.500" e sem "bloqueado"; no chat a barra mostrou "1800 / 3500 tokens (51%)" e a rota forte respondeu ("2400 / 3500"). A regra está certa; a frase promete outra coisa. É decisão do autor: mudar a frase do critério 29 ou aceitar.

**B2. A recusa de "Zerar limite" fica na linha depois de outra gravação que deu certo.**
`web/src/pages/Limites.tsx:366-374`: `recusaZerar` só some no próximo "Zerar limite". No browser: falha por stub na linha da Ana ("recusa de teste"); depois salvei o limite do Bruno, com sucesso, e a frase continuou na linha da Ana. A recusa do `TokenField` some nesse caso, pela `versao` (`:35`). O critério 32 passa; é incoerência entre as duas recusas da mesma tela.

**B3. Pelo teclado, o foco cai fora do diálogo depois de uma recusa da API.**
`web/src/pages/Limites.tsx:310` (`disabled={sending}` no campo que tem o foco). No browser, 390 e 1440 escuro: Enter com 9999, a frase "A reserva do setor é 3000." aparece e `document.activeElement` é o `body`; o Tab seguinte vai a "Cancelar", depois "Dar bônus", e só depois de "Fechar" volta ao campo. O critério 13 (Cancelar e Esc) passa. Dois vizinhos do mesmo tipo: depois de um bônus que zera a reserva, o foco vai ao `body` porque o botão da linha desliga (o Build anota o caso de "Zerar limite"); e com a confirmação aberta pelo teclado, o Tab passa pelos controles das linhas de baixo antes de chegar a "Cancelar" e "Zerar limite" (três paradas na lista de três pessoas), que é o comportamento do `Popconfirm` do antd.

**B4. Se a releitura falha depois de subir o teto, a linha do bônus fica com o número de antes.**
`web/src/pages/Limites.tsx:503-511`. No browser, administrador em 390 escuro, `GET /api/uso` com stub de erro depois do `POST` de 500: avisos "Teto de Financeiro neste mês: 12.500 tokens." e "Não foi possível atualizar a tela agora."; o resumo mostra "Teto do mês 12.500" e a linha de baixo "Bônus do mês 2.000 · Teto de todo mês 10.000" (o certo é 2.500). O Build já anota. Corrige-se sozinho na próxima leitura.

### Notas, sem pedido de correção

- O critério 18 pede a reserva de "Limites" conferida contra "Uso" da Helena. "Uso" do gestor não mostra a reserva; o Build diz isso e conferiu pela linha da Ana, e eu conferi a reserva contra o `/uso` da V1. A diferença está só na linha `**Build:**`; `**Settled mid-build:**` segue "none". O mesmo vale para a coluna "Bônus", que virou "Ações".
- Quem tem limite 0 e gasto 0 aparece "bloqueado" (visto com o Bruno). É a regra (0 >= 0), e o Build anota.
- Gate do `DESIGN.md`: tema, cor (nenhum hex ou `rgb()` novo no diff), ícones só de `@ant-design/icons`, texto em pt-BR sem emoji, carregando, erro por bloco, sem permissão, claro e escuro e os dois tamanhos passam. "Bloqueado" mede branco sobre preto no claro e preto sobre branco a 95% no escuro. "Interação" passa com a ressalva do B3. Nenhuma animação nova.
- Regras do repositório: nenhum termo de origem no diff nem nas três mensagens de commit; nenhuma saída do Playwright no git; `tests/` só ganhou o arquivo novo.
