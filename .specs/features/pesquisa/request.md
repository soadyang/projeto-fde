# Pedido: a pesquisa nas próprias conversas

Recebido em 08/12/2026, do autor, por escrito no chat. Nenhuma captura veio junto. Texto como chegou:

---

/tlc-spec-lean

Plano curto de "a pesquisa nas próprias conversas" (.specs/features/pesquisa/). Rode no Fable 5.2, pela AD-004: é plano. Se a sessão abriu no Opus 5.5, avise antes de começar. O main está em d3cc19b, igual ao GitHub, com a árvore limpa.

Leia o .specs/STATE.md (AD-004, AD-040, AD-047 e os itens 49 e 50 da "Próxima sessão", mais as AD que tocarem conversas, chat e registro), o CLAUDE.md, e no PRD as linhas 31, 43, 73 a 75 e 124. Leia o plan.md de uma feature recente com tela (cadastro-pessoas) como modelo de formato.

O pedido, pelo PRD: a pessoa procura um texto só nas próprias conversas e abre a conversa encontrada; a resposta são as conversas em que o texto aparece, ou "nada encontrado".

O que o plano precisa decidir, cada ponto como pergunta para mim com a sua recomendação e o motivo, antes de apresentar o plano:
- onde a pesquisa fica na tela (no chat, em tela própria, ou nos dois) e o que cada resultado mostra (título, trecho, data);
- em que texto ela procura (mensagens da pessoa, respostas do modelo, títulos) e como compara (maiúsculas, acentos, trecho parcial);
- quem pode pesquisar o quê: só as próprias conversas, para todos os perfis; o gestor não pesquisa as conversas da equipe por aqui;
- se a pesquisa grava algum evento no registro. A regra das rotas, do limite, do registro e da frase de segurança não se reabre.

Restrições: a regra que filtra e ordena mora numa camada que os testes alcançam, com teste que falha se ela estiver errada. Sem RAG e sem chamada a modelo: a pesquisa é texto no banco. Não toque em data/switch.db, no Compose nem na porta 8000; a suíte já roda num banco temporário (item 50). Dado de pessoa é sintético. Não faça pergunta paga a modelo. Na seção Sources, cada componente e prop do antd confirmados nos tipos instalados do front (web/node_modules/antd/es/<componente>/*.d.ts).

Prazo: a tag é 12/12/2026, e a fila ainda tem "Como funciona", a tela de modelos e a vitrine depois desta (AD-047). O plano deve caber em uma ou duas fatias.

Saída: request.md com este pedido, plan.md com as respostas, as seções Design e Sources e o validate_plan.py passando, e um item novo na "Próxima sessão" do STATE.md. Pare para a minha aprovação antes de qualquer código. Commit e push seguem a AD-040, com a mensagem em pt-BR passada pela humanizer e a procura dos nomes da origem no stage.

Ao terminar, diga os próximos passos: o que depende de mim, o que vem em seguida e em qual modelo.

---

## Pedido do build da S1

Recebido em 08/12/2026, do autor, por escrito no chat. Texto como chegou:

---

/tlc-spec-lean

Build da S1 de "a pesquisa nas próprias conversas" (.specs/features/pesquisa/). Rode no Opus 5.5, pela AD-004: é execução. Se a sessão abriu no Fable 5.2, avise antes de começar. O main está em 4cc0fb4, igual ao GitHub, com a árvore limpa.

Leia o .specs/STATE.md (AD-004, AD-031, AD-034, AD-037, AD-040, AD-042, AD-043, AD-047 e o item 51 da "Próxima sessão"), o CLAUDE.md, o request.md e o plan.md da feature inteiros. O plano está aprovado em 08/12/2026. Trabalhe do que está escrito nele, não de memória.

Construa só a S1, critérios 1 a 21, de ponta a ponta:
- switch/pesquisa.py (novo): a regra como função pura (normalizar, comparar, agrupar por conversa, escolher o trecho, ordenar, cortar em 50), com as frases de recusa;
- um método só de leitura no Store que devolve os turnos das conversas da pessoa, com o título e o updated_at de cada conversa;
- POST /api/pesquisa em switch/api.py, com a guarda _chatter e o contrato da seção Surface (porta 1);
- tests/test_pesquisa.py: cada critério de 1 a 12 com os exemplos do plano, inclusive o caso forte de cada um. O teste afirma o critério, não o que o código faz. Rode mutações das regras numa cópia no scratchpad e diga quais derrubam teste;
- o campo de pesquisa e os resultados em web/src/pages/Chat.tsx, com api.pesquisar e os tipos em web/src/api.ts, e os estados dos critérios 13 a 20.

Na S1 a conversa encontrada abre como pela lista, no fim. Rolar até o turno, o destaque e refazer a pesquisa depois de um turno novo são da S2: não construa agora.

Restrições:
- A regra que filtra e ordena fica no switch. O front não filtra, não ordena, não corta trecho e não acha o termo: desenha antes, achado e depois como vieram.
- O texto pesquisado vai no corpo do POST, nunca no endereço, e não é gravado em lugar nenhum. A pesquisa não cria evento nem mexe em updated_at (critério 12).
- switch/router.py, switch/limits.py, switch/usage.py, o esquema de usage_events, a frase de segurança e web/src/routes.tsx ficam fora do diff. Nenhuma tabela, coluna, índice ou dependência nova.
- Não toque em data/switch.db, no Compose nem na porta 8000. A suíte já roda num banco temporário. Para o browser, suba o switch real noutra porta, com banco descartável no scratchpad e um gateway que recusa; os turnos de exemplo entram direto no banco, com texto sintético. Não faça pergunta paga a modelo.
- Componente e prop do antd só depois de conferidos nos tipos instalados (web/node_modules/antd/es/<componente>/*.d.ts). Os já conferidos estão na seção Sources; o que usar a mais entra lá com arquivo:linha. Confira no browser a cor da marca do Typography.Text mark no claro e no escuro: se não for a do tema ou o par ficar abaixo de 4,5:1, o par entra no frontmatter do DESIGN.md e em tests/test_design_tokens.py, pelo ConfigProvider, sem hex no componente.
- As frases da tela passam pela humanizer, sem mudar "Nada encontrado.", que é do PRD.

Pronto quando: python -m pytest, tsc -b e npm run build passam, e o fluxo do critério 21 foi usado no browser pelo MCP playwright, em 1440 px e 390 px, no claro e no escuro, com uma passada só de teclado, e passa no Gate do DESIGN.md. Diga o que foi rodado e o que só foi lido.

Ao fechar: a linha **Build:** no plan.md com o que foi construído e rodado; a porta 1 como AD nova no STATE.md; um item novo na "Próxima sessão". Commit da fatia com a S1 e os critérios 1 a 21 na mensagem, em pt-BR e passada pela humanizer, depois de git status e da procura dos nomes da origem no stage; push pela AD-040. Pare depois da S1: a S2 é outra sessão.

Se algo do plano não fechar com o código, ou se um teste existente quebrar, pare e pergunte com a recomendação, e escreva a resposta na linha **Settled mid-build:**.

Ao terminar, diga os próximos passos: o que depende de mim, o que vem em seguida e em qual modelo.

---

## Pedido do build da S2

Recebido em 08/12/2026, do autor, por escrito no chat. Texto como chegou:

---

/tlc-spec-lean

Build da S2 de "a pesquisa nas próprias conversas" (.specs/features/pesquisa/). Rode no Opus 5.5, pela AD-004: é execução. Se a sessão abriu no Fable 5.2, avise antes de começar. O main está em a70cb6c, igual ao GitHub, com a árvore limpa.

Leia o .specs/STATE.md (AD-004, AD-034, AD-040, AD-041, AD-043, AD-047, AD-053 e o item 52 da "Próxima sessão"), o CLAUDE.md, o request.md e o plan.md da feature inteiros, inclusive as linhas **Settled mid-build:** e **Build:** da S1. O plano está aprovado em 08/12/2026. Trabalhe do que está escrito nele e no código da S1, não de memória.

Construa só a S2, critérios 22 a 26, de ponta a ponta:
- ao abrir um resultado com trecho.turno_id, a conversa rola até aquele turno, no lugar de rolar para o fim, e o turno ganha um destaque breve; resultado com onde "titulo" abre no fim, como pela lista (critério 22);
- abrir um resultado da conversa que já está aberta rola até o turno, sem pedir a conversa de novo (critério 23);
- quando um turno novo é gravado com texto no campo de pesquisa, a pesquisa se refaz com o mesmo texto, e a conversa aberta fica no fim, no turno novo (critério 24); a guarda da S1 contra resposta atrasada continua valendo;
- abrir pela lista, sem pesquisa, continua abrindo no fim (critério 25).

Onde mexer, pelo plano: web/src/pages/Chat.tsx (hoje o useLayoutEffect rola sempre para o fim) e o bloco do turno em web/src/components/Turno.tsx (Entra e TurnoView, AD-041), que precisa de um ponto de rolagem por turno. "Conversas da equipe" usa o mesmo módulo e tem de continuar igual; confira no browser. A S2 não deve precisar de mudança no switch. Se precisar, pare e pergunte antes.

Animação:
- O destaque é um fundo de token que some, feito com motion. O antd não anima isso.
- Antes de escrever, use a skill motion e confirme a API pelo MCP motion. O que usar entra na seção Sources do plano com a fonte.
- Com prefers-reduced-motion, o turno fica à vista sem rolagem animada e o destaque aparece e some sem transição, por useReducedMotion como em web/src/components/motion.tsx:23. O MotionConfig reducedMotion="user" de web/src/main.tsx não alcança o scrollIntoView nem o transform escrito como texto.
- Nunca framer-motion. Não reanime componente do antd.

Restrições:
- A regra que filtra, ordena e escolhe o turno continua no switch. O front usa o trecho.turno_id que veio e não procura o termo.
- O texto pesquisado vai só no corpo do POST e não é gravado. Refazer a pesquisa não cria evento nem mexe em updated_at.
- switch/router.py, switch/limits.py, switch/usage.py, o esquema de usage_events, a frase de segurança e web/src/routes.tsx ficam fora do diff. Nenhuma tabela, coluna, índice ou dependência nova.
- Não toque em data/switch.db, no Compose nem na porta 8000. Para o browser, suba o switch real noutra porta, com banco descartável no scratchpad e um gateway que recusa. As conversas de exemplo, inclusive uma de 12 turnos com o texto só no turno 2, entram direto no banco com texto sintético. Não faça pergunta paga a modelo.
- O critério 24 pede um turno gravado com resposta. Com o gateway que recusa não há turno novo, então suba o switch com um gateway falso local que responde texto fixo, como os testes fazem (SpyGateway em tests/test_conversas.py), sem chamar modelo nenhum. Diga como fez.
- Componente e prop do antd só depois de conferidos nos tipos instalados (web/node_modules/antd/es/<componente>/*.d.ts). O que usar a mais entra em Sources com arquivo:linha.
- Frase nova na tela passa pela humanizer.
- Fora do escopo, salvo se eu decidir antes: a lista de conversas que perde o foco ao abrir pelo teclado e o "Clear" do pt_BR nos outros campos (item 52).

Pronto quando: python -m pytest, tsc -b e npm run build passam, e o fluxo do critério 26 foi usado no browser pelo MCP playwright, em 1440 px e 390 px, no claro e no escuro, e uma vez com movimento reduzido (browser_emulate_media), e passa no Gate do DESIGN.md. O fluxo: a Ana pesquisa um texto que está no segundo turno de uma conversa longa, abre o resultado e lê o turno sem rolar; envia uma pergunta nova com o mesmo texto e vê "em 2 turnos" no resultado. Confira no DOM que o turno 2 está à vista e o 12 não, e que o resultado de título abre no fim. Diga o que foi rodado e o que só foi lido.

Ao fechar:
- acrescente a S2 na linha **Build:** do plan.md, com o que foi construído e rodado;
- se uma escolha sua valer para outras telas (o ponto de rolagem no Turno.tsx, por exemplo), registre-a por acréscimo na AD-041 ou numa AD nova;
- acrescente um item novo na "Próxima sessão" do STATE.md;
- faça o commit da fatia com a S2 e os critérios 22 a 26 na mensagem, em pt-BR e passada pela humanizer, depois de git status e da procura dos nomes da origem no stage;
- faça o push pela AD-040.

Pare depois da S2. O revisor é outra sessão.

Se algo do plano não fechar com o código, ou se um teste existente quebrar, pare e pergunte com a recomendação, e escreva a resposta na linha **Settled mid-build:**.

Ao terminar, diga os próximos passos: o que depende de mim, o que vem em seguida e em qual modelo.

## Pedido do passe de correção

Passe de correção de "a pesquisa nas próprias conversas" (.specs/features/pesquisa/). Rode no Opus 5.5, pela AD-004: é execução. Se a sessão abriu no Fable 5.2, avise antes de começar. O main está em 0f6c252, igual ao GitHub, com a árvore limpa.

Leia o .specs/STATE.md (AD-004, AD-040, AD-041, AD-053 e o item 54 da "Próxima sessão"), o CLAUDE.md, a referência references/review.md da skill ("Fix once") e, da feature, o request.md, o plan.md e o review.md inteiros. Trabalhe do que está escrito, não de memória.

Decisão do autor sobre o review.md: corrigir só o O4. O1, O2 e O3 ficam como estão e não entram no diff.

O4: o campo vai para "carregando" já na primeira tecla, antes da pausa de 300 ms (A5) acabar, e a lista pisca para o Skeleton a cada tecla. O critério 18 pede o Skeleton enquanto a pesquisa espera a resposta. Depois da correção:
- durante a pausa, a lista continua mostrando o que mostrava;
- o Skeleton aparece quando o pedido sai, pela pausa ou pelo Enter, e fica até a resposta ou o erro;
- a guarda contra resposta atrasada (critério 19), o "Tentar de novo" do erro, a pesquisa refeita depois de um turno gravado (critério 24) e o role="status" continuam como estão;
- limpar o campo ou ficar abaixo de 2 caracteres volta à lista, como hoje.

Restrições:
- Só web/src/pages/Chat.tsx deve mudar. Se precisar de outro arquivo, ou de mudança no switch, pare e pergunte com a recomendação.
- A regra que filtra, ordena e corta continua no switch. O texto vai só no corpo do POST e não é gravado.
- switch/router.py, switch/limits.py, switch/usage.py, o esquema de usage_events, a frase de segurança e web/src/routes.tsx ficam fora do diff. Nenhuma dependência nova. Nenhuma frase nova na tela.
- Não toque em data/switch.db, no Compose nem na porta 8000. Para o browser, suba o switch real com create_app noutra porta, com banco descartável no scratchpad, SWITCH_DEMO_PASSWORD sintética e o gateway falso de texto fixo (como o SpyGateway de tests/test_conversas.py). Conversas de exemplo entram pelo Store, com texto sintético. Nenhuma pergunta a modelo. Pare o servidor ao terminar.

Pronto quando: python -m pytest, npx tsc -b e npm run build passam, e no browser, pelo MCP playwright, em 1440 px no claro e em 390 px no escuro, você conferiu no DOM, digitando tecla a tecla, que o Skeleton não aparece durante a pausa e aparece com o pedido em andamento (atrase a resposta com page.route para ver), e que os critérios 19 e 24 seguem valendo. Diga o que foi rodado e o que só foi lido.

Ao fechar:
- escreva a linha **Fix pass:** do plan.md: "done - <o que mudou>", dizendo que O1, O2 e O3 ficaram por decisão do autor;
- um item novo na "Próxima sessão" do STATE.md;
- commit em pt-BR passado pela humanizer, depois de git status e da procura dos nomes da origem no stage, com a árvore limpa (inclusive o que o browser deixou); push pela AD-040.

Ao terminar, diga os próximos passos: o que depende de mim, o que vem em seguida e em qual modelo.
