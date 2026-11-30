Escreva o plano dos menus no Open WebUI. Não implemente. Não abra o build nesta sessão.

Antes de escrever o plan.md, leia:
1. .prd/chat-corporativo-com-switch.md. Onde divergir, vale o PRD. Boundary e Journey não se reabrem.
2. .specs/STATE.md, em especial AD-008, AD-010, AD-011, AD-014 e AD-015. A AD-015 pode estar só no arquivo, sem commit.
3. AGENTS.md. O método é o tlc-spec-lean. Avise antes de gravar o plan.md e espere o sim.
4. docker-compose.yml, o banner em WEBUI_BANNERS, e como switch/api.py reconhece quem abre /uso e /registros (X-User-Email ou user_email).

Decisão já tomada, não reabra:
- O menu leva o gestor e o colaborador a /uso e /registros já no próprio perfil. Hoje o link "Ver uso e limites" aponta para http://localhost:8000/uso e não envia o e-mail. Sem user_email ou X-User-Email a página não reconhece o usuário.
- Sem plugin e sem frontend próprio no Open WebUI (AD-008).
- Não recrie os canais #financeiro, #juridico e #rh, nem as contas do elenco.
- A rota simples fica em cheap-gemini (AD-014 e AD-015). A frase de segurança não muda. Não há máquina da empresa a precificar (AD-012).
- O arquivo medicoes/20261129T204522561359.md não é reescrito. A medição de 30/11 está em medicoes/20261130T081633329158.md e a pasta medicoes/ não entra no Git.

Fora desta sessão: implementar o menu, recriar o Docker, uso de preparação, push, pull request, merge e deploy. O valor de chave e de senha não entra no repositório nem no chat.

Toda pergunta traz uma resposta recomendada com motivo. O plano decide o lugar do menu e como a pessoa chega identificada. Grave o plano só depois do sim escrito. Commit local do plano só com esse sim. Sem push.
