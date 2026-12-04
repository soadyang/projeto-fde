# Request

Recebido em 2026-12-03. Texto do usuário, sem alteração. Nenhuma captura veio junto.

---

Plano curto da leitura das conversas pelo gestor, com o tlc-spec-lean. Nesta sessão, só o plano, sem código.

Antes de tudo, leia .specs/STATE.md inteiro (em especial AD-004, AD-022, AD-034, AD-039 e o item 12 da "Próxima sessão"), o PRD em .prd/chat-corporativo-com-switch.md e o DESIGN.md. A economia estimada está fechada nos commits 70419b8 e 2673efd.

[Sua resposta sobre o critério 12 da economia estimada, se já tiver: "reescrever como recomendado" ou outra.]
[Push: "pode enviar 70419b8 e 2673efd" ou "ainda não".]

Restrições: a regra das rotas, do limite, do registro e da frase de segurança não se reabre. O Compose desta pasta não sobe aqui; no build, o switch real sobe noutra porta com um gateway falso. Pare com o plano escrito e espere a minha aprovação.

---

Nota da sessão (não é texto do usuário): as duas linhas entre colchetes chegaram como estavam no modelo do pedido, sem resposta preenchida. Elas não foram lidas como resposta: o critério 12 da economia estimada continua sem decisão, e nenhum push foi autorizado.

---

# Pedido da revisão do plano

Recebido em 2026-12-03, numa sessão nova. Texto do usuário, sem alteração. Nenhuma captura veio junto.

---

Revisão do plano da leitura das conversas pelo gestor, com o tlc-spec-lean. Nesta sessão, só a revisão do plano, sem código.

Antes de tudo, leia .specs/STATE.md inteiro (em especial AD-004, AD-022, AD-034, AD-037, AD-039 e o item 13 da "Próxima sessão"), o PRD em .prd/chat-corporativo-com-switch.md, o DESIGN.md e os arquivos da rodada: .specs/features/leitura-gestor/request.md e plan.md. Como referência do que o chat já entrega, .specs/features/nucleo-chat/plan.md. O main está em fe79f99, igual ao GitHub.

O plano foi escrito e aprovado numa sessão com o modelo de desenvolvimento, contra a AD-004 (2). Esta sessão é a revisão com o modelo forte, como foi feita na economia estimada (item 10 do STATE).

O que conferir:
1. Cada arquivo:linha do Levantamento, do Shape, do Design e do Sources contra o código atual. Diga o que foi rodado e o que só foi lido.
2. Cada frase do request.md e cada linha do PRD sobre a leitura pelo gestor (Boundary, Out, Journey e Open question 1) caem num critério, num Out of scope ou numa pergunta.
3. Os critérios: um requisito cada, valor concreto, um teste imaginável, a regra numa camada que python -m pytest alcança.
4. As duas portas (rotas e campos da leitura; campo aviso em GET /api/conversas) e as alternativas recusadas.
5. As premissas A1 a A4, ainda sem confirmação.
6. O prazo: revisão em 08/12, tag em 12/12.

P1 a P4 já foram respondidas ("P1 a P4: recomendado") e não se reabrem. Toda pergunta nova de produto vem com a sua recomendação e o motivo (AD-004).

Restrições: a regra das rotas, do limite, do registro e da frase de segurança não se reabre. O Compose desta pasta não sobe aqui; no build, o switch real sobe noutra porta com um gateway falso.

Se a revisão mudar o plano, rode o validate_plan.py, registre a revisão no plan.md e no STATE, e pare: o plano volta para a minha aprovação por escrito. Se não mudar nada, diga isso e indique o próximo passo e o modelo dele.

---

# Pedido do build da S1

Recebido em 2026-12-04, numa sessão nova. Texto do usuário, sem alteração. Nenhuma captura veio junto.

---

Build da S1 da leitura das conversas pelo gestor, com o tlc-spec-lean. Nesta sessão, só a S1 (critérios 1 a 22). A S2 e o revisor ficam para depois.

Antes de tocar no código, leia .specs/STATE.md inteiro (em especial AD-004, AD-034, AD-037, AD-038, AD-039, AD-040 e o item 14 da "Próxima sessão"), o CLAUDE.md, o Gate do DESIGN.md e os arquivos da rodada: .specs/features/leitura-gestor/request.md e plan.md. O plano foi revisado e aprovado em 04/12/2026. O main está em 5dd95c3, igual ao GitHub. Trabalhe do que está escrito nesses arquivos.

1. Escopo. O gestor lê as conversas da equipe: GET /api/equipe e GET /api/equipe/conversas/{id}, nos nomes e campos da porta 1 do plano, com o campo vazio, e a tela "Conversas da equipe" em #/equipe. O aviso no chat (S2, critérios 23 a 26) não entra agora. O banco não muda.

2. Regra no switch, com teste. Quem lê o quê, a ordem da lista e o vazio rodam no switch, cobertos por python -m pytest, num arquivo de teste novo. A ordem das conferências nas duas rotas é: sessão (401), perfil (403 do colaborador e do administrador, exista o id ou não), id (404 só para o gestor), equipe (403). Cada 403 grava um access_denied sem texto; o 401 e o 404 não gravam nada. Cada critério de 1 a 11 tem um teste que cai se a regra estiver errada, com os exemplos do plano, inclusive o caso forte da A1: uma conversa com conversations.sector_id de outro setor, gravada direto no banco. A leitura não grava nada (critério 11). As frases dos critérios são as que os testes afirmam; não as reescreva. Nenhum teste existente muda, e tests/test_conversas.py:507-530 continua passando como está: se algum quebrar, pare e me pergunte.

3. Tela. web/src/pages/Equipe.tsx, a rota em web/src/routes.tsx (perfis: gestor, logo depois de "Chat", ícone TeamOutlined), a página no Shell e os tipos Equipe, PessoaEquipe e ConversaEquipe em web/src/api.ts. O TurnoView e o ConversaSkeleton saem do Chat.tsx para um módulo compartilhado, com o que eles usam; o chat continua desenhando o mesmo. Na leitura, a dica da rota fala de quem perguntou (critério 15). A tela chega sem conversa aberta (critério 16), mostra o vazio pelo campo vazio da API (critério 17), tem Skeleton por bloco e erro por bloco, e em 390 px a lista abre num Drawer que fecha ao escolher uma conversa. Sem campo de pergunta, sem anexo e sem "Nova conversa". Antes de usar uma prop do antd, confira nos tipos instalados em web/node_modules/antd/es; o Sources do plano já lista as conferidas. Componente do antd, ícone de @ant-design/icons, cor do token, animação só com motion e só a que o plano cita.

4. Uso no browser (critério 22). O Compose desta pasta não sobe aqui. Suba o switch real noutra porta, com o web/ buildado, SWITCH_DEMO=1, SWITCH_DEMO_PASSWORD e um gateway falso, como nas fatias anteriores. Use a tela de verdade, clicando: Helena em 1440 e 390 px, claro e escuro, chegando sem conversa aberta e abrindo conversas da Ana e do Bruno; a dica da rota forte num turno; Lúcia no vazio; Ana e o administrador em #/equipe, conferindo que "Registros" não ganha entrada recusada por isso; o erro e o carregando por stub; e "Uso" e "Registros" da Helena antes e depois da leitura. Passe o Gate do DESIGN.md. Saída do Playwright não entra no git.

5. Fechar a fatia. python -m pytest, tsc -b e o build do web/ passando. Escreva a linha **Build:** no plan.md com o que foi feito, o que foi rodado, o que só foi lido e o que ficou sem verificar. A porta 1 vira a próxima AD livre no STATE.md, e a "Próxima sessão" ganha o item da S1. Faça o commit da S1 em pt-BR, com a fatia e os critérios no texto, passado pela humanizer, autor contato.yang@gmail.com, depois de git status e de procurar no stage os nomes da origem. Commit e push não esperam o meu sim (AD-040): com tudo passando, envie ao main do GitHub e diga o que enviou.

Restrições: a regra das rotas, do limite, do registro e da frase de segurança não se reabre. switch/router.py e switch/limits.py ficam fora do diff. As rotas de escrita das conversas ficam como estão. Mudança cirúrgica: nada de melhorar código vizinho; o que achar de errado fora do escopo, relate no fim. Decisão de produto que o plano não cobre: pare e pergunte, com a sua recomendação e o motivo (AD-004).

Ao terminar, diga os próximos passos: o que depende de mim, o que vem em seguida (a S2, depois o revisor do spec-lean sobre a feature inteira e o passe de correção) e em qual modelo.
