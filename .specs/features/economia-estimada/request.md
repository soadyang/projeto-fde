# Request

Recebido em 2026-12-03. Texto do usuário, sem alteração. Nenhuma captura veio junto.

---

Plano curto do primeiro item da fila da regra de corte, com o tlc-spec-lean. Nesta sessão, só o plano, sem código.

Antes de tudo, leia:
- .specs/STATE.md inteiro, em especial AD-004, AD-014, AD-022, AD-029 a AD-037 e a seção "Próxima sessão" (item 8);
- o PRD em .prd/chat-corporativo-com-switch.md, em especial a regra de corte;
- o DESIGN.md;
- .specs/features/nucleo-chat/plan.md e review.md, como referência do que o núcleo já entrega.

O núcleo está fechado e no GitHub, com o main em 29eb01d.

1. Ordem. A fila do PRD está escrita do primeiro ao último a sair. Por isso o build começa pelo fim, pelo que é o último a sair: a economia estimada na página de uso, depois a leitura das conversas pelo gestor, depois o registro em tela própria. Confirme essa ordem no PRD. Se discordar, diga por quê antes de planejar.

2. O plano. Escreva o .specs/features/<feature>/plan.md do item escolhido, com o request.md junto (este texto, sem alteração). Inclua:
   - um levantamento curto: o que o switch e o web/ já entregam para o item (arquivo:linha, conferido no código) e o que falta em API, banco e tela, dizendo o que foi rodado e o que só foi lido;
   - critérios EARS, as portas sem volta e as fatias verticais, cada fatia com a mudança no switch, o teste e a tela, usada no browser;
   - as seções "## Design" e "## Sources" que o CLAUDE.md pede, com cada prop do antd conferida nos tipos instalados em web/node_modules/antd ou no MCP antd.

3. Perguntas. Toda pergunta de produto que o PRD não responde vem antes do plano, cada uma com a sua recomendação e o motivo (AD-004).

4. Prazo. Revisão em 08/12, tag v1.0 em 12/12. Diga se o item cabe até 08/12. Se não couber, diga onde cortar.

Restrições: a regra das rotas, do limite, do registro e da frase de segurança não se reabre, e decide e as palavras-chave não mudam. O Compose desta pasta não sobe aqui: as portas 8000, 4000 e 11434 estão com outro Compose meu e não há .env. No build, o switch real sobe noutra porta com um gateway falso, como no núcleo.

Ao terminar, rode o validate_plan.py. Pare quando o plano estiver escrito e espere a minha aprovação por escrito antes de construir.

---

## Revisão do plano

Recebido em 2026-12-03, numa sessão nova. Texto do usuário, sem alteração.

---

Revisão do plano da economia estimada, com o tlc-spec-lean. Nesta sessão, só o plano, sem código.

O plano foi escrito em 03/12/2026 por outra sessão e está no main em a036b48. Ainda não foi aprovado. Quero uma revisão crítica dele antes de responder às perguntas.

Antes de tudo, leia:
- .specs/features/economia-estimada/request.md e plan.md, inteiros;
- .specs/STATE.md inteiro, em especial AD-004, AD-012, AD-014, AD-030, AD-033, AD-035 e o item 9 da "Próxima sessão";
- o PRD em .prd/chat-corporativo-com-switch.md, em especial as linhas 58-59, 73, 152-154 e 159;
- o DESIGN.md (Components, Estados de bloco, Gate).

1. Confira o levantamento no código. Cada arquivo:linha do plan.md tem de bater com o código de hoje (switch/usage.py, switch/api.py, switch/page.py, web/src/pages/Uso.tsx, web/src/api.ts, tests/test_estimate.py). Diga o que você rodou e o que só leu. Rode python -m pytest na raiz.

2. Revise o plano contra o PRD e o request.md, frase por frase. Aponte:
   - frase do PRD ou do pedido que não cai em nenhum critério, nem no Out of scope, nem numa pergunta;
   - critério sem valor concreto ou sem um teste possível;
   - exemplo de critério com a conta errada (confira os valores com switch/pricing.py);
   - porta sem volta que falta ou que não é porta;
   - pergunta de produto que o plano não fez, ou que fez e o PRD já responde.

3. Perguntas. As três do plano (P1 custo da máquina, P2 economia por rota nas linhas, P3 administrador vê a economia por pessoa) e as novas que você achar vêm para mim antes de qualquer mudança. Cada uma com a sua recomendação e o motivo (AD-004). Se discordar de uma recomendação do plano, diga por quê.

4. Depois das minhas respostas, grave-as no plan.md (critério, linha de Assumptions com "y" ou AD-NNN no STATE), corrija o que a revisão achou e rode o validate_plan.py. Reapresente o plano e pare. Não escreva a linha **Approved** sem a minha aprovação por escrito.

Restrições: a regra das rotas, do limite, do registro e da frase de segurança não se reabre, e decide e as palavras-chave não mudam. O Compose desta pasta não sobe aqui: as portas 8000, 4000 e 11434 estão com outro Compose meu e não há .env. No build, o switch real sobe noutra porta com um gateway falso, como no núcleo. Commit e push só com o meu sim para cada ato.

Ao terminar, diga os próximos passos: o que depende de mim, o que vem em seguida e em qual modelo (AD-004).

---

Resposta às perguntas P1 a P4, no mesmo dia: "P1 a P4: recomendado"
