# Request

Escreva o plano da fila do Projeto FDE. Não implemente. Não refaça S1, S2 nem S3. Não edite .specs/features/nucleo-switch/plan.md. O build deste plano fica para outra sessão.

Antes de escrever o plan.md, leia:
1. .prd/chat-corporativo-com-switch.md. Onde divergir, vale o PRD. Boundary e Journey não se reabrem.
2. .specs/STATE.md, em especial a AD-007. A AD-006 registra o 429; o que vale agora é a AD-007.
3. AGENTS.md. O método é o tlc-spec-lean.
4. .specs/features/nucleo-switch/plan.md e review.md, só para ver o que o núcleo já fechou.
5. medicoes/20261129T204522561359.md. Não rode python -m switch.medicao de novo.

O que já está em main, até 9037233:
- Núcleo pronto: três rotas, duas passagens, ponto de empate, frase de segurança e página de uso do administrador.
- Passagem A, tudo no modelo forte: US$ 0,471712. Passagem B, pelo switch: US$ 0,168036. Pares da rota simples: q01, q02, q06, q11, q12, q13. Fora da qualidade: q03, q04, q08, q09, q10, q19.
- gemini/gemini-4-carbon respondeu HTTP 200 no nível pago (AD-002). O modelo não muda.
- Compose local no ar. Canais #financeiro, #juridico e #rh já existem nesta máquina, um grupo por setor. Não recrie.
- O valor de chave e de senha não entra no repositório nem no chat.

Perguntas 1 e 2 do PRD continuam abertas: valor mensal da máquina com a fonte, e se a resposta da rota simples na máquina serve. A pergunta 3 já está fechada pela AD-001 no núcleo. Não reabra.

A fila, do primeiro ao último a sair, está no PRD: bônus; registro em tela própria; perfil de gestor; economia estimada; bloqueio aos 100%. Em 04/12 o núcleo tem de estar pronto. Em 09/12, o que não funciona para quem usa sai nessa ordem.

Recomendação de recorte, para você apresentar com o motivo e esperar o sim antes de gravar o plan.md: limite por pessoa, teto do setor, aviso aos 80% e contador, com o gestor no próprio setor. Motivo: o núcleo não tem limite, e a demonstração precisa de colaborador, gestor e administrador cada um no seu estado. Bônus, tela própria de registro, economia estimada e bloqueio aos 100% entram na ordem de corte, não como primeira fatia.

Toda pergunta traz uma resposta recomendada com motivo. Siga o tlc-spec-lean. Consulte o MCP user-agent-skills quando a situação da skill chegar. Git: commit local do plano só depois do sim escrito. Sem push, sem pull request, sem merge, sem force push, sem deploy.

## Referenced files

- `.prd/chat-corporativo-com-switch.md`
- `.specs/STATE.md`
- `AGENTS.md`
- `.specs/features/nucleo-switch/plan.md`
- `.specs/features/nucleo-switch/review.md`
- `medicoes/20261129T204522561359.md`
- `docs/diagramas/jornada-da-mensagem.html`
