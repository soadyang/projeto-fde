# Request

Recebido em 2026-12-04. Texto do usuário, sem alteração. Nenhuma captura veio junto.

---

pode deixar de pé e seguir com o recomendado

---

Nota da sessão (não é texto do usuário): o pedido responde ao item 28 da "Próxima sessão" do `.specs/STATE.md`, achado (b). Com o Compose e os modelos de verdade, a primeira pergunta da rota de número levou 140,7 s, e a seguinte, com o modelo carregado, 3,1 s. O Ollama descarrega o modelo depois de 5 min parado (`OLLAMA_KEEP_ALIVE` padrão), então a banca pode pegar o modelo frio. A recomendação dada ao autor, e aceita com esta frase, foi manter o modelo carregado. Mudança de um arquivo (`docker-compose.yml`), sem porta sem volta: não há `plan.md`, e este arquivo é a spec da revisão. A semântica foi conferida na documentação do Ollama (FAQ, pelo MCP `context7`): `OLLAMA_KEEP_ALIVE` negativo mantém o modelo carregado sem prazo, e `ollama run <modelo> ""` carrega o modelo sem gerar texto.

1. O serviço `ollama` recebe `OLLAMA_KEEP_ALIVE: "-1"`: o modelo não sai da memória por tempo parado.
2. O `ollama-pull`, depois de baixar (ou achar) o `qwen2.5:7b`, carrega o modelo e faz uma geração curta, para a primeira pergunta de número da demo não pagar nem a carga nem a primeira leitura de prompt. Ajuste no meio da rodada, medido: com `ollama run qwen2.5:7b ""` o modelo ficou carregado ("Forever"), mas a primeira pergunta pela tela levou 59,1 s, dos quais 47,3 s na leitura de 78 tokens de prompt; o prompt vazio carrega o modelo e não passa por essa primeira leitura, que é a parte lenta nesta máquina (25 de 29 camadas na GPU). O `ollama-pull` continua sem segurar o chat (o comentário do serviço continua verdadeiro) e termina com 0 quando o pull dá certo, mesmo que a carga falhe.
3. Prova: depois de `docker compose up -d`, `ollama ps` mostra o `qwen2.5:7b` carregado com prazo "Forever", sem nenhuma pergunta feita; e a primeira pergunta da rota de número pela tela responde no tempo do modelo quente (alguns segundos), não no do frio.
4. A regra das rotas, do limite, do registro e da frase de segurança não muda. O modelo da rota de número continua `local-qwen` -> `qwen2.5:7b` (AD-003).

Custo conhecido: o modelo fica na memória de vídeo (cerca de 4,3 GB da RTX 4050 de 6 GB) enquanto o Compose estiver de pé.
