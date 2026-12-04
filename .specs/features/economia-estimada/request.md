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

---

## Build da S1

Recebido em 2026-12-03, numa sessão nova. Texto do usuário, sem alteração.

---

Build da S1 da economia estimada, com o tlc-spec-lean. O plano está aprovado desde 03/12/2026 e o main está em 76e7597.

Antes de tudo, leia:
- .specs/STATE.md inteiro, em especial AD-004, AD-012, AD-030, AD-033, AD-035 e os itens 9 e 10 da "Próxima sessão";
- .specs/features/economia-estimada/request.md e plan.md, inteiros. O plano é a fonte. O chat de outra sessão não vale;
- o DESIGN.md (Components, Estados de bloco, Movimento, Gate);
- a referência build.md do tlc-spec-lean.

1. Escopo. Só a S1, critérios 1 a 15: o bloco "Economia estimada" no total, a variável SWITCH_MACHINE_MONTHLY_USD (porta 1) e o gestor sem máquina nem saldo (P4, critério 8). A S2 fica para depois do commit da S1.

2. Regra no switch, com teste. A conta, a variável, a query no lugar da variável e o que o gestor e o colaborador não recebem ficam em switch/usage.py e switch/api.py, cobertos por python -m pytest. O front só desenha os rótulos prontos: não formata nem calcula dinheiro, e o "Total bruto" não usa CountUp. Como o comportamento do gestor muda (P4), as linhas 87-92 de tests/test_estimate.py mudam nesta fatia para afirmar a frase "custo da máquina não incluído" e a ausência de "Máquina no mês" e "Saldo estimado". Nenhum outro teste existente muda. Se algum quebrar, pare e me pergunte.

3. Porta 1. A variável entra no docker-compose.yml (SWITCH_MACHINE_MONTHLY_USD: ${SWITCH_MACHINE_MONTHLY_USD:-}) e no .env.example vazia, como a SWITCH_USD_BRL. Quando ela estiver construída, registre como AD nova no STATE.

4. Tela. web/src/pages/Uso.tsx e os tipos em web/src/api.ts. Antes de usar uma prop do antd, confira nos tipos instalados em web/node_modules/antd/es (o plan.md lista onde). A frase "custo da máquina não incluído" sai do rodapé e vai para o bloco. As frases novas passam pela humanizer.

5. Uso no browser (critério 15). O Compose desta pasta não sobe: as portas 8000, 4000 e 11434 estão com outro Compose meu e não há .env. Suba o switch real noutra porta com um gateway falso, como no núcleo. Use a tela como administrador e como gestora em 1440 px e 390 px, no claro e no escuro, com e sem a variável da máquina, e como colaboradora em 1440 px no claro. Abra o carregando e o erro do bloco por stub. No critério 14, pergunte no chat como a Helena e confira o "Total bruto". Saída do Playwright não entra no git.

6. Fechar a fatia. python -m pytest, tsc -b e o build do web/ passando. Escreva o que mudou de estado no plan.md e no STATE.md. Faça um commit da S1 em pt-BR, passado pela humanizer, com a fatia e os critérios no texto, autor contato.yang@gmail.com, depois de procurar no stage os nomes da origem. Diga o que rodou e o que só leu, e o que ficou sem verificar.

Restrições: a regra das rotas, do limite, do registro e da frase de segurança não se reabre, e decide e as palavras-chave não mudam. switch/router.py e switch/limits.py ficam fora do diff. O plano aprovado autoriza editar e commitar localmente. Push só com o meu sim.

Ao terminar, diga os próximos passos: o que depende de mim, o que vem em seguida e em qual modelo (AD-004).

---

## Build da S2

Recebido em 2026-12-03, numa sessão nova. Texto do usuário, sem alteração.

---

Build da S2 da economia estimada, com o tlc-spec-lean. O plano está aprovado desde 03/12/2026. A S1 está no main do GitHub (239b8fb) e o main está em b90527c.

Antes de tudo, leia:
- .specs/STATE.md inteiro, em especial AD-004, AD-012, AD-030, AD-033, AD-035, AD-038 e o item 11 da "Próxima sessão";
- .specs/features/economia-estimada/request.md e plan.md, inteiros, inclusive a linha **Build:** da S1 e a porta 3 do Landing. O plano é a fonte. O chat de outra sessão não vale;
- o DESIGN.md (Components, Estados de bloco, Movimento, Gate);
- a referência build.md do tlc-spec-lean.

1. Escopo. Só a S2, critérios 16 a 24: a economia por setor (as duas rotas e o total) e por pessoa (só o total), nos nomes da porta 2, sem estimated_net_* no setor nem na pessoa.

2. Regra no switch, com teste. A soma por setor e por pessoa usa o mesmo _estimate sobre os eventos de cada um, em switch/usage.py, coberta por python -m pytest. O turno com setor diferente do atual da pessoa e o turno com sector_id nulo seguem o critério 17, como o custo já faz. O front só desenha os rótulos prontos. Nenhum teste existente muda: se algum quebrar, pare e me pergunte. Critérios 22 e 23: tests/test_indicadores.py e tests/test_limits.py sem mudança.

3. Tela. web/src/pages/Uso.tsx (SectorCard e PeopleTable) e os tipos em web/src/api.ts. Antes de usar uma prop do antd, confira nos tipos instalados em web/node_modules/antd/es. Frases novas passam pela humanizer. Critério 21: a /uso da V1 continua como está, e o gestor não vê máquina nem saldo.

4. Uso no browser (critério 24). O Compose desta pasta não sobe: as portas 8000, 4000 e 11434 estão com outro Compose meu e não há .env. Suba o switch real noutra porta com um gateway falso, como na S1. Use a tela como administrador e gestora em 1440 px e 390 px, claro e escuro, com e sem as variáveis da máquina e da cotação, e como colaboradora em 1440 px claro. Confira na mesma tela que a soma dos setores bate com o "Total bruto" do bloco da S1, e abra "Limites" uma vez como administrador e como gestora. Saída do Playwright não entra no git.

5. Fechar a fatia. python -m pytest, tsc -b e o build do web/ passando. Escreva o que mudou de estado no plan.md e no STATE.md. Faça um commit da S2 em pt-BR, passado pela humanizer, com a fatia e os critérios no texto, autor contato.yang@gmail.com, depois de procurar no stage os nomes da origem. Diga o que rodou e o que só leu, e o que ficou sem verificar.

6. Revisão. Depois do commit da S2, mande o revisor do spec-lean (subagente novo, com request.md, plan.md e o prompt fixo da skill) sobre a feature inteira, S1 e S2. Grave o veredito no review.md e na linha **Review:**, faça o passe de correção, preencha a linha **Fix pass:** e commite.

Restrições: a regra das rotas, do limite, do registro e da frase de segurança não se reabre, e decide e as palavras-chave não mudam. switch/router.py e switch/limits.py ficam fora do diff. O plano aprovado autoriza editar e commitar localmente. Push só com o meu sim.

Ao terminar, diga os próximos passos: o que depende de mim, o que vem em seguida e em qual modelo (AD-004).
