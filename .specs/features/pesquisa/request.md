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
