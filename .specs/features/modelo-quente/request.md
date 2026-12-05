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

**Review:** sent at 5304cc9
**Fix pass:** done - o revisor deu "pronto, com dois achados pequenos" (`review.md`); os quatro itens estavam feitos, e ele refez a prova num início a frio: o modelo carregado com "Forever" sem pergunta, e a primeira pergunta direto no Ollama com a leitura de 109 tokens de prompt em 0,45 s. A1, corrigido: o comentário do `ollama-pull` no `docker-compose.yml` passou a dizer que, enquanto o modelo carrega, a pergunta espera a carga (o revisor mediu 96,1 s numa pergunta feita logo depois do pull, com 200) e que, na demo, se pergunta depois de o serviço sair com `Exited (0)`, uns 100 s depois da subida com o modelo no volume; o comportamento não mudou. A2, corrigido: o item 29 da "Próxima sessão" do `STATE.md` registra a rodada e fecha o achado (b) do item 28. Fora do pedido, não mudou: o `README.md` não diz para esperar o `ollama-pull`; é documento da banca e fica para o autor decidir. Nenhum teste lê o `docker-compose.yml`; a prova é de execução.
