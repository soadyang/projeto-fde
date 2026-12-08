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
