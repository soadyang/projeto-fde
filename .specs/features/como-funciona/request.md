# Pedido: a página "Como funciona"

Recebido em 08/12/2026, do autor, por escrito no chat. Nenhuma captura veio junto. Texto como chegou:

---

/tlc-spec-lean

Plano curto de "Como funciona" (.specs/features/como-funciona/). Rode no Fable 5.2, pela AD-004: é plano. Se a sessão abriu no Opus 5.5, avise antes de começar. O main está em b2a2605, igual ao GitHub, com a árvore limpa.

Leia o .specs/STATE.md (AD-004, AD-018, AD-040, AD-047 e o item 55 da "Próxima sessão", mais as AD que tocarem rotas, limite, registro, menu e a frase de segurança), o CLAUDE.md, e no PRD as linhas 31, 45, 73 a 75 e 125. Leia o plan.md da pesquisa (.specs/features/pesquisa/) como modelo de formato de uma feature recente com tela.

O pedido, pelo PRD: uma página aberta a todos os perfis, com o diagrama da jornada de uma mensagem e a frase de segurança. Quem abre "Como funciona" vê a jornada de uma mensagem: o diagrama e a frase.

O que o plano precisa decidir, cada ponto como pergunta para mim com a sua recomendação e o motivo, antes de apresentar o plano:
- o que o diagrama conta: quais passos (pergunta, escolha da rota, limite, modelo, registro, resposta), em que ordem, e quanto da regra ele mostra (o motivo de cada rota, o que acontece quando o limite acaba, o que o registro guarda e o que não guarda). Cada passo do plano aponta o arquivo:linha do switch que faz aquilo; o diagrama descreve o que o código faz hoje, não o que o PRD imaginou;
- como o diagrama é desenhado: componente do antd (Steps, Timeline ou similar), SVG próprio com os tokens do tema, ou @ant-design/charts. Diga qual cumpre o Gate do DESIGN.md em 1440 e 390 px, no claro e no escuro, e o que o leitor de tela lê;
- se há animação (entrada ao rolar, passo a passo) ou nada, sabendo que motion só entra onde o antd não anima e que prefers-reduced-motion vale;
- de onde vem a frase de segurança: hoje o switch a manda em frase_seguranca da sessão (switch/api.py:229); a página não copia o texto. E se a página mostra algo da pessoa (as rotas que ela usou, o limite dela) ou é igual para todos;
- onde a página entra no menu de cada perfil (colaborador, gestor, administrador) e em que posição; web/src/routes.tsx entra no diff desta vez;
- se os nomes dos modelos e dos fornecedores aparecem na página, dado o CLAUDE.md: nunca logotipo ou marca de terceiros.

Restrições:
- A regra das rotas, do limite, do registro e da frase de segurança não se reabre. switch/router.py, switch/limits.py, switch/usage.py e o esquema de usage_events ficam fora do diff. Se o plano precisar de dado novo do switch, a regra mora numa camada que os testes alcançam, com teste que falha se ela estiver errada; diga no plano o que o teste prova.
- Nenhuma chamada a modelo, nenhuma dependência nova sem me perguntar. Não toque em data/switch.db, no Compose nem na porta 8000. Dado de pessoa é sintético.
- Frase nova na tela passa pela humanizer. O texto do diagrama é frase de tela.
- Na seção Sources, cada componente e prop do antd confirmados nos tipos instalados do front (web/node_modules/antd/es/<componente>/*.d.ts), e o que for de motion pelo MCP motion.
- O diagrama da apresentação para a banca é outra coisa e fica fora deste plano.

Prazo: a tag é 12/12/2026, e depois desta a fila ainda tem a tela de modelos e a vitrine (AD-047). O plano deve caber em uma ou duas fatias.

Saída: request.md com este pedido, plan.md com as respostas, as seções Design e Sources e o validate_plan.py passando, e um item novo na "Próxima sessão" do STATE.md. Pare para a minha aprovação antes de qualquer código. Commit e push seguem a AD-040, com a mensagem em pt-BR passada pela humanizer e a procura dos nomes da origem no stage.

Ao terminar, diga os próximos passos: o que depende de mim, o que vem em seguida e em qual modelo.
