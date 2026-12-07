# Request - perfil-completo

Recebido em 2026-12-07, na sessão do plano do cadastro de pessoas. Texto do autor, sem alteração.

---

> aprovado, nosa sessao, precido do prompt.
> mas a criação de usuario precisa ser completa e o usuario precisa ser completo tbm, conseguir add foto, mudar cores etc. parecido com oq temos no showcase.

A primeira linha aprova o plano de `.specs/features/cadastro-pessoas/`. A segunda é o pedido desta feature.

## Respostas do autor no mesmo dia

Quatro perguntas, cada uma com a recomendação do assistente. A opção escolhida está nas palavras do botão.

| Pergunta | Resposta do autor | Recomendado era |
| --- | --- | --- |
| Como o usuário completo (foto, cores, edição) entra? | "Feature à parte (Recomendado)" | o mesmo |
| O que é a foto da pessoa? | "Os dois": avatar gerado por padrão e envio de imagem opcional | só o avatar gerado |
| O que quer dizer "mudar cores"? | "Cor do avatar (Recomendado)": a pessoa escolhe a cor do próprio avatar entre as cores da paleta | o mesmo |
| Quem edita o quê numa pessoa que já existe? | "Tudo, inclusive perfil e setor": o administrador também muda o perfil e o setor | cada um o seu perfil, sem mudar perfil nem setor |

## O que o plano desta feature tem de resolver

Não é decisão tomada; é o que as respostas acima abrem.

- O PRD não traz foto, cor nem edição de pessoa (`.prd/chat-corporativo-com-switch.md:33`). A linha nova no PRD é do autor, pela `tlc-prd`.
- O envio de imagem pede uma porta: onde o arquivo fica, o tipo e o tamanho aceitos, e a rota que o serve. Foto nos exemplos e nos testes é sintética, nunca de pessoa real.
- Mudar o setor de alguém toca a regra do limite: o que acontece com o limite, o bônus e a reserva dos dois setores, e com os turnos e as conversas já gravados no setor antigo. A regra do limite não se reabre sem uma porta com o formato literal.
- Mudar o perfil: gestor que vira colaborador, colaborador que vira administrador (e perde o chat e o setor).
- O showcase não envia foto: o avatar dele é gerado do nome (`showcase/src/components/PersonAvatar.tsx`), e o painel "Meu perfil" está em `showcase/src/components/UserPanels.tsx:40`.
- Prazo: a fila do PRD fecha sem folga até 12/12 (`.specs/features/cadastro-pessoas/plan.md`, "Prazo e corte"). O que não é do PRD entra depois da fila, ou tira um item dela por decisão do autor.
