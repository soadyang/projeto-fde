# Revisão: o banco do 8001 num volume do Docker (AD-109)

Revisor: subagente novo, que não escreveu a mudança. Escopo: só o commit `af170a6` (comparado com `e25726c`), mais o `ad25430`, que só registra o envio no `plan.md`. Fora dos commits há o `.mcp.json` modificado e o `.specs/evaluations/revisao-sessao-20261213.md` sem commit. Nenhum dos dois é desta mudança.

## Veredito

**Aprovada, sem achado que bloqueie.** O pedido está cumprido no que cabe ao build: o Compose monta o volume `exemplo` em `/app/exemplo`, o README e o `docs/03-sistema.md` não falam mais de `data-exemplo/` e dizem como gerar de novo, e há teste junto. Os atos que esperam o sim do autor não foram feitos: o 8001 em execução ainda monta a pasta `data-exemplo`, o `main` continua em `9425c8f` e nada foi enviado. Os critérios 37 e 40 seguem abertos até o 8001 ser recriado e medido de novo. Os achados abaixo são baixos ou só informativos.

## O que foi rodado

Tudo ficou em `C:\Users\Yang Oliveira\AppData\Local\Temp\claude\s\916111501517\scratchpad\rev\`. Não toquei nos contêineres, imagens ou volumes `chatcorporativocomswitch*`, em `data/`, em `data-exemplo/`, no `.env` nem na worktree `../chat-switch-aulao`. Não fiz commit nem push, e não mexi no código.

- `docker compose config -q` na raiz: válido (rc 0). No `docker compose config` completo, o `switch-exemplo` sai com `type: volume`, `source: exemplo`, `target: /app/exemplo`, e o volume de topo vira `chatcorporativocomswitch_exemplo` (ver achado 4).
- Contêiner descartável `rev-volume-8043`, da imagem `chatcorporativocomswitch-switch-exemplo` (`df4aa097edd2`, de `9425c8f`; o `af170a6` não muda nada que entra na imagem, porque o `.dockerignore` deixa de fora `docs` e `tests`), em `127.0.0.1:8043`, com um volume meu (`rev-volume-exemplo`) em `/app/exemplo`, o ambiente do `switch-exemplo` e uma senha sintética. Resultado: o banco foi gerado no volume na subida (`exemplo.db`, 52 MB, dono root, com 40 pessoas, `example_marker` com 1 linha e 106.355 eventos). A entrada da Renata respondeu 200. `PUT /api/pessoas/...` respondeu 403 `{"detail":"Dados de exemplo: só leitura."}`. Depois de `docker restart`, o banco continuou com 106.355 eventos, sem gerar de novo nem recusar a marca, e a entrada respondeu 200. Pela API, pior de três: `/api/uso?month=2026-11&events=0` em 0,29 s e `/api/registros?month=2026-11&page=1` em 0,33 s. É só a API, não a tela, e não substitui a medida do critério 31 no 8001 recriado. Contêiner e volume removidos no fim.
- A sequência do README para gerar de novo, rodada à letra num projeto Compose descartável (`revcompose`, no scratchpad, com `image:` em vez de `build:` e a porta `127.0.0.1:8044`): `docker compose rm -sf switch-exemplo`, `docker volume rm revcompose_exemplo` e `docker compose up -d switch-exemplo`. O volume saiu, o banco voltou com data nova (23:43:21 → 23:43:57 UTC) e a entrada respondeu 200. Contêiner, volume e rede removidos no fim.
- Mutação numa cópia por `git archive af170a6`, rodando só os testes do Compose e dos textos (ver "Os testes").
- Suíte inteira: `python -m pytest -p no:cacheprovider` na raiz, com `SWITCH_DB_PATH` num arquivo temporário: **1370 passed**, 2 warnings, em 10 min 02 s.
- Lido, não rodado: `Dockerfile`, `.dockerignore`, as referências a `data-exemplo` no `main`, no `pendencias-aulao` e no `HEAD`, e os itens 142 e 143 e a AD-109 do `STATE.md`.

## O pedido, frase por frase

1. "pode fazer nesta rodada a mudança do 8001 para volume do Docker": **feito.** `docker-compose.yml:73` monta `exemplo:/app/exemplo`, e o `volumes:` de topo declara `exemplo:`. O serviço continua sem `./data`, sem chave do gateway, com `SWITCH_EXEMPLO=1` e o mesmo `SWITCH_DB_PATH`. Visto rodando no contêiner descartável e no projeto Compose descartável.
2. "com o teste junto": **feito.** `tests/test_exemplo.py` troca a asserção do bind pela do volume e ganha dois testes (Compose e textos). Eles falham quando o bind volta. Há duas lacunas pequenas nos textos (achado 1).
3. "Atualize também o README onde ele diz que o exemplo fica na pasta data-exemplo/": **feito.** `README.md:108` diz "no volume `exemplo` do Docker" e dá os três comandos para gerar de novo. Nenhum outro trecho do README cita `data-exemplo`. O `docs/03-sistema.md:17` foi corrigido junto. Fora de `.specs/` e dos testes, sobram no `HEAD` só o `.gitignore:11` (inofensivo, a pasta antiga continua na máquina do autor) e a docstring de `medicoes/observacao.py:7`, que diz que o script não abre `data-exemplo/`, e isso continua verdade (achado 5).
4. "porque a S5 da pendencias-aulao segue só o README num clone limpo": **atendido.** Num clone limpo, o `docker compose up --build` cria o volume `<pasta>_exemplo` sozinho, sem pasta a criar, e o banco é gerado na subida (visto no projeto descartável). A instrução de gerar de novo é ambígua numa máquina com dois clones (achado 2). O `pendencias-aulao` ainda tem o bind e o texto antigo. Ele pega a mudança quando o `main` avançar e for juntado lá.
5. "passe ela por um revisor novo, só sobre essa mudança, antes de avançar o main": **é esta revisão.** O `main` está em `9425c8f` e é ancestral do `HEAD`, então o avanço é direto.
6. "Cada ato (recriar o 8001, avançar o main, enviar) com o meu sim": **respeitado até aqui.** O `chatcorporativocomswitch-switch-exemplo-1` ainda monta `bind ...\data-exemplo -> /app/exemplo` (`docker inspect`, só leitura). O `main` não avançou. O `vitrine-camadas` não tem remoto que contenha `af170a6`.

## Os testes, e se falham com a regra errada

Mutação numa cópia (`git archive af170a6`), rodando `-k "compose or docker_volume or readme_and_the_system"`:

| Mutação | Resultado |
| --- | --- |
| M1: volta o bind `./data-exemplo:/app/exemplo` | 2 falham |
| M2: tira `exemplo:` do `volumes:` de topo | 1 falha (e o `docker compose config` também recusaria) |
| M3: monta, além do volume, `./data-x:/app/outro` | 1 falha |
| M4: bind em sintaxe longa (`type: bind`, `source: ./data-exemplo`) | 2 falham |
| M9: volume montado em `/app/outro` | 2 falham |
| M6: o `docs/03` diz "na pasta `exemplo/`" | 1 falha |
| M5: o README diz "na pasta `exemplo` da máquina" | **passa** |
| M7: o README manda apagar o volume terminado em `_ollama` | **passa** |
| M8: o README perde o `docker compose up -d switch-exemplo` final | **passa** |

A regra do Compose está bem coberta. A dos textos está coberta no `docs/03` e só em parte no README (achado 1).

## Achados

1. **Baixo. O teste do README não prende a frase do volume nem a sequência inteira.** Em `tests/test_exemplo.py:433`, `"volume" in texto` é satisfeito no README pelas palavras `docker volume rm` e `docker volume ls` da instrução de gerar de novo. Se a frase voltasse a dizer pasta (M5), o teste passaria. A sequência só confere o primeiro comando (`docker compose rm -sf switch-exemplo`). Trocar o sufixo do volume (M7) ou tirar o `up -d` final (M8) passa. Sugestão: afirmar a frase `no volume \`exemplo\` do Docker` e os três comandos.
2. **Baixo. "o volume que `docker volume ls` lista terminando em `_exemplo`" é ambíguo com mais de um clone.** O nome do volume vem da pasta do clone. Na S5, a máquina do autor terá ao mesmo tempo `chatcorporativocomswitch_exemplo` (depois de recriar o 8001) e `<pasta-do-clone>_exemplo`, e quem segue o README pode apagar o do outro produto. Não quebra a S5, que só sobe o Compose, mas a instrução pode dizer `<nome-da-pasta>_exemplo`, ou o Compose pode fixar `name:` no volume. Fica para o autor decidir.
3. **Informativo. O que muda quando o 8001 for recriado.** O volume novo nasce vazio, então o banco é gerado de novo com os meses contados a partir do dia (hoje, 106.355 eventos; no item 142, 106.352). A pasta `data-exemplo/` fica na máquina sem uso, coberta pelo `.gitignore`. Apagá-la é ato do autor. Os critérios 37 e 40 só fecham com a medida no 8001 recriado.
4. **Informativo, sobre o método.** `docker compose config` sem `--no-interpolate` imprime os valores do `.env`, inclusive o de `SWITCH_DEMO_PASSWORD`. O valor apareceu na saída da ferramenta desta revisão. Não foi copiado para este arquivo, para o chat nem para outro lugar. Para conferir o Compose numa próxima revisão, usar `docker compose config -q` ou `--no-interpolate`.
5. **Informativo.** `medicoes/observacao.py:7` ainda cita `data-exemplo/` numa frase que continua verdadeira. Fica como está. O `STATE.md` registra a decisão (AD-109, e a AD-069 com "detalhada pela AD-109") e o `plan.md` registra o pedido em Settled mid-build. Ainda não há item que diga que a mudança foi revisada e que o 8001 espera ser recriado. Isso cabe no passe que vier depois desta revisão.
