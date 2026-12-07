# Request - cadastro-pessoas

Recebido em 2026-12-07. Texto do autor, sem alteração.

---

/tlc-spec-lean

Plano curto do próximo item da fila: o cadastro de pessoas (PRD:33, PRD:118, PRD:119; critérios J05 e J06 da baseline, e J02.I2, "pessoa desativada não entra"). Rode no modelo forte (Fable 5.2), pela AD-004: é plano, não execução. Se a sessão abriu no Opus 5.5, avise antes de começar.

Antes de tudo, leia o .specs/STATE.md (em especial AD-004, AD-035, AD-040, AD-041, AD-047, AD-048, AD-049 e os itens 42 a 44 da "Próxima sessão"), o CLAUDE.md, o PRD em .prd/chat-corporativo-com-switch.md, o Gate do DESIGN.md, o relatório .specs/evaluations/p0-p1-prd-inteiro-20261207T212016Z.md (J05, J06 e a seção "Lacunas contra o PRD") e a observação O4 de .specs/features/tela-inicial/review.md (um gestor cuja resposta venha com `setor` nulo veria o carregando para sempre em "Início"). O main está em b82660e, igual ao GitHub, com a árvore limpa.

O que o plano entrega: request.md e plan.md em .specs/features/cadastro-pessoas/, com o levantamento do que o switch já tem (a semente do elenco em switch/store.py, a entrada com senha, a sessão, a troca de pessoa, as rotas de limite e de bônus) contra o que o PRD pede:
- o administrador cria uma pessoa, com perfil e setor e sem limite definido; ela aparece na lista, e o gestor do setor a vê para definir o limite;
- o administrador desativa uma pessoa; ela não entra mais, o limite dela volta para a reserva do setor, os turnos dela continuam no registro e no custo do mês, e ela aparece marcada como desativada.
Diga o que acontece com a sessão aberta de quem é desativado, com a troca de pessoa e com "Início", "Uso", "Limites" e "Indicadores" depois de criar e de desativar. Como é feature com tela, o plano traz as seções Design e Sources.

Restrições:
- Não construa nada nesta sessão. O build é noutra sessão, no Opus 5.5, depois da minha aprovação por escrito.
- Não faça pergunta paga a modelo. Não toque em data/switch.db, no Compose nem na porta 8000.
- A regra das rotas, do limite, do registro e da frase de segurança não se reabre. Se o cadastro pedir uma mudança no banco ou num desses módulos, ela é uma porta sem volta do plano, com o formato literal e a alternativa recusada.
- Dado de pessoa nos exemplos e nos testes é sintético (os nomes e e-mails do elenco fictício, ou novos do mesmo tipo).
- Toda pergunta para mim vem com a sua recomendação e o motivo (AD-004).
- Diga no plano quanto do prazo até 12/12 esta feature consome e o que isso deixa para a pesquisa, "Como funciona", a tela de modelos, a vitrine e o "Uso de preparação".

Saída: request.md, plan.md e um item novo na "Próxima sessão" do STATE.md. Commit e push seguem a AD-040, com a mensagem em pt-BR passada pela humanizer e a procura dos nomes da origem no stage. Nada de tag, pull request ou deploy sem um sim para aquele ato.

Ao terminar, diga os próximos passos: o que depende de mim, o que vem em seguida e em qual modelo.

---

## Mensagens seguintes do autor, em 07/12/2026, sem alteração

Depois das sete perguntas e do pedido de confirmação das premissas:

> concordo com o recomendado.
> qual proximo passo?

Depois do pedido de aprovação do plano:

> aprovado, nosa sessao, precido do prompt.
> mas a criação de usuario precisa ser completa e o usuario precisa ser completo tbm, conseguir add foto, mudar cores etc. parecido com oq temos no showcase.

Perguntado como o usuário completo entra (dentro deste plano, à parte, ou só o barato agora), o autor escolheu:

> Feature à parte (Recomendado)

O plano do cadastro vale como está. O pedido do usuário completo e as outras três respostas estão em `.specs/features/perfil-completo/request.md`.
