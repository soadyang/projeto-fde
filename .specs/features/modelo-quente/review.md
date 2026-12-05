# Review: modelo-quente

Revisor: subagente novo, que não escreveu o código. Data: 2026-12-04. Spec: `request.md` (sem `plan.md`, mudança de um arquivo). Alcance: `403483a` (`docker-compose.yml` e `request.md`) e o que está fora de commit (só a linha `**Review:**` no `request.md`). O `5304cc9` é da feature `resposta-formatada` e foi revisado só no que toca esta: não muda `docker-compose.yml`, `switch/`, `litellm/` nem `tests/`.

## Veredito

Pronto, com dois achados pequenos. Os quatro itens do pedido estão feitos, e o efeito foi medido aqui num início a frio. Nenhum achado pede mudança de comportamento. Um deles é uma frase do comentário do serviço que deixou de ser verdadeira na maior parte da janela de subida.

## Como foi conferido

Rodado:

- `docker compose up -d --force-recreate ollama ollama-pull`, duas vezes (o que o pedido de revisão permitia). Os dois serviços ficaram de pé depois. O `switch`, o LiteLLM e o banco da demo não foram tocados.
- `ollama ps` e `GET /api/ps` depois de cada subida, sem nenhuma pergunta feita.
- Três perguntas de número com dado sintético direto no Ollama (porta 11434), sem passar pela tela, para não escrever no banco da demo. A rota de número pela tela não foi usada nesta revisão, e o tempo de 9,0 s pela tela está só na mensagem do commit.
- A lógica do `entrypoint` do `ollama-pull`, num `sh` local com um `ollama` falso, nos três casos: pull e carga dão certo, pull dá certo e carga falha, pull falha.
- `python -m pytest`: 261 passed.
- `git diff 47f0a9a HEAD -- switch tests litellm data`: vazio.

Só lido: o comentário e o `entrypoint` em `docker-compose.yml`, o `README.md` (linha 54) e o timeout do gateway (`switch/gateway.py:11`, 180 s).

## Item a item

1. **`OLLAMA_KEEP_ALIVE: "-1"` no serviço `ollama`.** Feito (`docker-compose.yml:9-11`). Depois da subida, `ollama ps` mostra `UNTIL Forever` e `GET /api/ps` mostra `expires_at` em 2319: o modelo não sai por tempo parado.
2. **O `ollama-pull` carrega o modelo e faz uma geração curta, sem segurar o chat, e sai com 0 quando o pull dá certo mesmo que a carga falhe.** Feito (`docker-compose.yml:19`, `ollama run qwen2.5:7b 'Responda apenas: ok' > /dev/null || true; exit 0`). Com o `ollama` falso: pull e carga certos dão 0; pull certo e carga falha dão 0; pull falhando 20 vezes dá 1, como antes. O `switch` continua dependendo só do `litellm`, então o chat sobe sem esperar. A geração curta faz o que o pedido diz: na primeira pergunta depois da subida, `load_duration` foi 1,5 ms e a leitura de 109 tokens de prompt levou 0,45 s. O pedido registra 47,3 s para 78 tokens com o prompt vazio. A parte "o comentário do serviço continua verdadeiro" não se confirma: ver A1.
3. **Prova: `ollama ps` com "Forever" sem pergunta feita, e a primeira pergunta de número no tempo do modelo quente.** A primeira parte foi conferida nas duas subidas. A segunda foi conferida pelo Ollama direto, não pela tela. A primeira pergunta levou 45,1 s no total, quase tudo geração (641 tokens a uns 14 tokens/s), com carga e leitura do prompt somando menos de 0,5 s. O tempo total depende do tamanho da resposta. A parte que o pedido manda tirar (carga e primeira leitura) saiu.
4. **A regra das rotas, do limite, do registro e da frase de segurança não muda; `local-qwen` -> `qwen2.5:7b`.** Conferido: nenhuma linha de `switch/`, `tests/` ou `litellm/` mudou desde `47f0a9a`. `litellm/config.yaml:2-4` e `switch/router.py:23` seguem com `local-qwen` e `ollama_chat/qwen2.5:7b`. A suíte passa (261).

## Testes da regra

Este pedido não traz regra de negócio: é configuração de execução. Nenhum teste da suíte lê `docker-compose.yml`, então nenhum falharia se o `OLLAMA_KEEP_ALIVE` sumisse ou se o `|| true` saísse. A prova é só de execução (`ollama ps` e o tempo medido), e foi refeita aqui. As regras do item 4 continuam cobertas pelos testes que já existiam, e o diff não as toca.

## Achados

### A1 (pequeno): o comentário diz 502 numa janela em que a pergunta fica esperando

`docker-compose.yml:14`: "Não segura o chat: se ainda não terminou, a rota local responde 502." O `request.md` (item 2) afirma que essa frase continua verdadeira.

Medido no segundo início a frio, com o modelo já no volume: o pull terminou com `success` em 9 s. A carga e a geração curta levaram até os 106 s, quando o `ollama-pull` saiu. Uma pergunta mandada ao Ollama logo depois do pull (com `GET /api/ps` ainda vazio) não deu erro: respondeu 200 em 96,1 s, porque esperou a carga. Então, com o `ollama-pull` ainda rodando, a rota de número só dá 502 nos primeiros segundos, enquanto o modelo falta no volume. Na janela do aquecimento, de cerca de 95 s nesta máquina, ela espera e responde no tempo do modelo frio. Isso cabe no timeout de 180 s do gateway (`switch/gateway.py:11`). O comportamento é aceitável, mas o comentário não o descreve, e quem demonstra não tem onde ler que precisa esperar o `ollama-pull` sair (`Exited (0)`) antes da primeira pergunta de número. O `README.md:54` fala só do download da primeira subida.

Correção sugerida: uma frase no comentário (por exemplo, "enquanto o modelo baixa, a rota local responde 502; enquanto carrega, a pergunta espera") e, se o autor quiser, uma linha no `README.md` sobre esperar o `ollama-pull` terminar. Não muda comportamento.

### A2 (pequeno): o estado da rodada não foi escrito fora do commit

O `.specs/STATE.md` não tem item sobre esta mudança. O item 28 ainda dá o achado (b) como aberto e recomenda "uma pergunta de número para aquecer antes da banca", passo que o `ollama-pull` agora faz sozinho. O resultado medido depois do ajuste (9,0 s pela tela) está só na mensagem do `403483a`. O `request.md` registra o ajuste do meio da rodada (59,1 s), mas não o número final. O `CLAUDE.md` ("Fim da sessão") pede isso no `STATE.md`.

## Observações fora do pedido (não são achados)

- O custo em memória de vídeo bate com o que o pedido diz: `size_vram` 4.199.263.764 bytes (4,2 GB; o pedido diz cerca de 4,3 GB). O `ollama ps` mostra 18% na CPU e 82% na GPU.
- O aquecimento só roda junto com o `ollama-pull`. Se o `ollama` reiniciar sozinho, o modelo volta frio. Hoje nenhum serviço tem `restart:`, então isso só acontece com um `docker compose up` ou `restart` feito à mão, e o `up` roda o `ollama-pull` de novo.
- O `5304cc9` (`resposta-formatada`) não foi revisado contra o pedido dele.

## Estado deixado

Os serviços `ollama` (recriado duas vezes) e `ollama-pull` (`Exited (0)`) ficaram de pé, com o `qwen2.5:7b` carregado e `UNTIL Forever`. O `switch`, o LiteLLM, o banco da demo e o `.env` não foram tocados. Os scripts e as respostas das perguntas diretas ficaram no scratchpad da sessão, fora do repositório. Nenhum código mudou e nada foi commitado.
