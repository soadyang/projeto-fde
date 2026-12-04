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
