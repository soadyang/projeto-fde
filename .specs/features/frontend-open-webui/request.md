Planeje a cópia do Open WebUI para este projeto passar a ter frontend próprio. Não implemente. Não abra o build nesta sessão.

O método é o tlc-spec-lean. Leia a skill e references/plan.md antes de escrever. Avise antes de gravar o plan.md e espere o sim. O commit local do plano só entra com esse sim. Sem push. Toda pergunta traz uma resposta recomendada com motivo. Boundary e Journey do PRD não se reabrem.

Antes de escrever, leia:
1. .prd/chat-corporativo-com-switch.md. Onde divergir, vale o PRD.
2. .specs/STATE.md, em especial AD-008, AD-010, AD-011, AD-012, AD-014, AD-015 e AD-016.
3. AGENTS.md.
4. .specs/features/menus-open-webui/plan.md e o que já está em main depois de 8e2f42c: c2c48f5, 7628d64 e 68f00a4.
5. docker-compose.yml, switch/session.py, switch/page.py e a imagem do Open WebUI que está no ar.

Decisão desta sessão, já tomada, não reabra:
- O chat não é feito do zero. O PRD tirou isso do recorte.
- Também não fica na imagem pronta ghcr.io/open-webui/open-webui:main com script injetado. A coluna da esquerda dessa imagem não é nossa, e Uso e limites e Registros hoje são HTML à parte, fora do padrão visual do chat.
- A saída é copiar o Open WebUI que já roda, numa versão fixa, e desenvolver em cima dessa cópia. O frontend passa a ser do projeto: dá para criar e tirar menu e tela. O switch continua dono das três rotas, do uso, dos registros, dos limites e da frase de segurança.
- A imagem em execução é ghcr.io/open-webui/open-webui:main, id sha256:ff7f7cbb4545aacec2c22d085b2bc406b299c119bd98747421124a1a6c03795f, container criado em 2026-11-29. O plano prende a cópia a esse id, não à tag main.
- Precisa estar visível antes da banca. A tag é 12/12/2026. A apresentação é 15/12/2026. Hoje é 30/11/2026.

O que a pessoa viu e o que falta:
- No chat, a faixa INFORMAÇÃO é o banner menu-switch (tipo info). Os links Uso e limites e Registros estão nessa faixa, não na coluna da esquerda. Era para serem menus novos nessa coluna.
- localhost:8000/uso abre no perfil do administrador, com a barra Chat, Uso e limites, Registros e o nome. O visual é o HTML do switch, claro, e não o padrão escuro do Open WebUI.
- O seletor do chat mostra setor-financeiro, setor-juridico, setor-rh e também qwen2.5:7b. Os três setores vêm do switch. O qwen aparece porque o Open WebUI lista o Ollama direto. Escolher o qwen pula o switch.

O que já está feito e não se refaz:
- Cookie token do Open WebUI identifica a pessoa em /uso, /registros e /api/*. Cookie válido ignora X-User-Email e user_email. Sem cookie válido, o fallback antigo continua. Falha ao validar um cookie presente responde 503, sem fallback. Não recrie switch/session.py.
- Não recrie o volume open-webui, os canais #financeiro, #juridico e #rh, nem as oito contas. Não reinicie nem recrie o container do Open WebUI nesta sessão de plano.
- Não altere cheap-gemini, a frase de segurança literal, machine_monthly_usd nem medicoes/. medicoes/ não entra no Git.
- Valor de chave e de senha não entra no repositório nem no chat. A senha nova do elenco está só em C:\Users\Yang Oliveira\AppData\Local\Temp\fde-acesso.txt. Não leia esse arquivo para o plano e não copie o valor.

Recomendação para o plano confirmar, cada uma com o motivo no texto:
- A cópia mora neste repositório e o serviço open-webui do compose passa a ser construído por ela, no mesmo volume. Motivo: uma imagem só, contas e canais preservados.
- Uso e limites e Registros viram telas dessa cópia, no mesmo padrão visual do chat, chamando a API do switch que já existe. O switch não absorve o frontend. Motivo: uma cara só, e a regra continua onde o pytest alcança.
- A coluna da esquerda fica com Uso e limites e Registros. A faixa menu-switch sai. A faixa de segurança fica, com a frase literal. Notas e Espaço de Trabalho saem da coluna. Motivo: é a cara da demo, e a AD-010 deixa de ficar adiada para esses itens.
- O qwen2.5:7b sai do seletor do chat. A rota de número continua nele por dentro do switch. Motivo: o seletor é o setor, não o modelo da máquina.
- AD-008, AD-010 e AD-016 ficam como estavam para a imagem pronta. O plano grava uma decisão nova que abre a cópia do frontend e não apaga o switch.

Fora desta sessão: implementar, construir a imagem, recriar container, uso de preparação, push, pull request, merge e deploy.

Grave o plan.md só depois do sim escrito.
