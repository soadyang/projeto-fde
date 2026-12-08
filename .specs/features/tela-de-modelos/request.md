# Pedido: a tela de modelos

Recebido em 08/12/2026, do autor, por escrito no chat. Nenhuma captura veio junto. Texto como chegou:

---

/tlc-spec-lean

Plano curto da tela de modelos, a próxima da fila (AD-047). Rode no Fable 5.2, pela AD-004: este modelo fica só para o plano, e o build, a revisão e o passe de correção vão para o Opus 5.5. Se a sessão abriu em outro modelo, avise antes de começar. O main está em f90f8de, igual ao GitHub, com a árvore limpa. "Como funciona" está fechada (item 59 da "Próxima sessão").

Leia antes: o .specs/STATE.md (AD-004, AD-033, AD-040, AD-047, AD-054 e os itens 56 a 59 da "Próxima sessão"), o CLAUDE.md, o PRD (.prd/chat-corporativo-com-switch.md: a tela de modelos na linha 44, a jornada na linha 123, a fila na 73, a regra de corte na 75 e o que está fora nas 84 e 92) e a referência plan.md da skill. Use como modelo de plano curto o .specs/features/como-funciona/plan.md. Siga o que está escrito, não a memória de outra sessão.

O que o PRD pede: "o administrador vê os três modelos, a rota que cada um atende e o preço de cada um. Só leitura." Trocar de fornecedor pela tela e escolher modelo por pessoa ficam fora (PRD:84).

O que eu espero do plano:
- O pedido entra primeiro, palavra por palavra, em .specs/features/tela-de-modelos/request.md.
- Levantamento no código antes de perguntar: de onde saem hoje os três modelos, a rota de cada um e o preço (switch/router.py, switch/pricing.py com RATES, a cotação do real da AD-033, litellm/config.yaml) e o que outra tela já mostra disso. A regra que decide o que a tela mostra fica numa camada que o pytest alcança, em função pura no switch, como em switch/jornada.py, e não escrita no front.
- Cada decisão de produto vai para mim antes de o plano ser apresentado, cada uma com a sua recomendação. Entre elas: se a tela mostra o nome do modelo, o fornecedor, os dois ou só o papel (a AD-054 proibiu nomes em "Como funciona"; aqui o PRD pede "os modelos"); o preço em dólar, em real ou nos dois, e por qual unidade de tokens; se ela traz algum número de uso ou só a tabela; se o modelo local aparece como custo zero e como isso aparece; e o lugar no menu do administrador.
- Se couber em uma fatia, uma fatia. As portas de mão única (rota nova, contrato da resposta) aparecem no plano e viram AD na fatia que as constrói.
- Tela segue o CLAUDE.md: seções ## Design (elemento focal, padrões do showcase com arquivo:linha, motion, estados de carregando, vazio e erro) e ## Sources (cada componente e prop conferidos nos tipos instalados de web/node_modules/antd ou no MCP antd). Sem gráfico se o dado não pedir.
- Prazo: o corte é 12/12/2026 (AD-047). Diga quanto a feature ocupa e o que sai se apertar. A vitrine é a última da fila.

Rode validate_plan.py tela-de-modelos e python -m pytest (eram 610; data/switch.db só por stat). Não toque em data/switch.db, no Compose nem na porta 8000. Nenhuma chamada a modelo. Nenhum código: só request.md, plan.md e o STATE.md.

Registro: um item novo na "Próxima sessão" do STATE.md com o que foi feito, o que foi rodado e o que está aberto. Commit do request.md, do plan.md e do STATE, com a mensagem em pt-BR passada pela humanizer e o git status e a procura dos nomes da origem no stage antes; depois, o push pela AD-040. A linha **Approved**: fica em branco até eu aprovar por escrito.

Ao terminar, diga os próximos passos: o que depende de mim, o que vem em seguida e em qual modelo.
