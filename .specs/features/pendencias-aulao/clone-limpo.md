# Clone limpo (S3)

Data: 14/12/2026. Feito na worktree `../chat-switch-aulao`, branch `pendencias-aulao`.

## Os clones

Cada clone veio de `git clone` do repositório local, no commit em teste, para uma pasta vazia na pasta temporária da sessão, fora das worktrees e com nome diferente do da pasta principal. Nada foi copiado das pastas de trabalho para eles: nem `.env`, nem `data/switch.db`, nem `node_modules`.

| Clone | Pasta | Commit |
| --- | --- | --- |
| 1 | `clone-readme-s3` | `7c633e2` (fim da S2) |
| 2 | `clone-readme-s3b` | `63a40f3` (correção do README desta fatia) |

## Leitura da primeira tela (critério 24)

Um subagente novo recebeu só a primeira tela do README do clone 1, do título ao fim de "Dor e problema", sem abrir arquivo. As respostas, comparadas com o PRD (Situation e Problem) e com a decisão 6 do checklist (produto, com implantação e sustentação):

| Pergunta | Resposta do leitor | Contra o PRD |
| --- | --- | --- |
| O que é | Um chat interno de IA, pago por uso, na infraestrutura da empresa, que manda cada pergunta ao modelo mais barato que a resolve e deixa a empresa limitar e conferir o gasto de cada pessoa | certa |
| Para quem | Empresas que pagam licença individual de chat de IA; o dono do problema é o Administrador | certa |
| Produto ou serviço e como cobra | Produto; implantação de R$ 34.017,60 (US$ 6.000) uma vez e sustentação de R$ 2.267,84 (US$ 400) por mês; os tokens a empresa paga ao provedor | certa |
| A dor | Valor fixo por pessoa, use muito ou nada; não sabe quanto cada setor usa, não tem como pôr teto; CPF ou CNPJ de cliente sai para o fornecedor | certa |
| O problema com número | 200 colaboradores, R$ 113 a 170 (US$ 20 a 30) por pessoa, de R$ 22.678,40 a R$ 34.017,60 (US$ 4.000 a 6.000) por mês | certa |

Nenhuma resposta veio errada nem como "o texto não diz", então a primeira tela não mudou e a leitura não se repetiu. O leitor deixou duas observações, registradas aqui sem mudança no README: a seção "Dor e problema" não separa a dor do problema, e implantação mais sustentação mensal lhe pareceu cobrança de serviço, embora o texto diga produto (a decisão 6 do checklist e o PRD dizem produto).

## Testes pelo "Como rodar" (critérios 25 e 26)

### Clone 1, commit `7c633e2`

Um subagente novo recebeu só o caminho do clone e a instrução de seguir a parte de testes do "Como rodar", num ambiente virtual novo.

1. `python --version`: Python 3.12.10, o global, só para criar o ambiente.
2. `python -m venv .venv`: sem erro.
3. `.venv/Scripts/python.exe -m pip install -e ".[dev]"`: saiu com código 0.
4. `.venv/Scripts/python.exe -m pytest`: `1286 passed, 1 warning in 511.31s`.

Onde o README não bastou:

- A versão do Python. O `pyproject.toml` pede `>=3.12`, e o README não dizia; com uma versão mais velha, o `pip install` falha. Corrigido no commit `63a40f3`, com o teste `tests/test_readme.py::test_how_to_run_says_the_python_the_project_requires_and_how_long_the_tests_take`.
- O tempo da suíte, que passa de 8 minutos sem aviso. Entrou na mesma frase: "cerca de 10 minutos".
- O ambiente virtual: o README não falava dele. Entrou na mesma frase, como recomendação.

### Clone 2, commit `63a40f3`

Outro subagente novo, com a mesma instrução, sem a ordem de criar ambiente virtual, porque agora o README diz.

1. `python --version`: Python 3.12.10, que atende ao "3.12 ou mais novo".
2. `python -m venv .venv`: sem erro.
3. `source .venv/Scripts/activate && pip install -e ".[dev]"`: "Successfully installed".
4. `python -m pytest`, no mesmo ambiente: `1287 passed, 1 warning in 577.46s`.

O único aviso, nas duas vezes, é um `StarletteDeprecationWarning` da biblioteca, não uma falha.

Onde o leitor ainda adivinhou, sem travar: como criar e ativar o ambiente virtual e onde deixá-lo, que o `pip install` roda na raiz do repositório, e se serve o Python do Windows ou é preciso WSL. Ele seguiu pelo caminho comum, e os dois comandos funcionaram como estão escritos. Nenhum desses pontos impediu um passo, por isso o README não mudou de novo; fica para o autor decidir se vale escrever.

## O Compose num clone limpo (S5, critérios 34 a 42)

Data: 14/12/2026, à noite, com o sim do autor para parar os quatro contêineres da pasta principal. Clone novo do `main` em `5f928c0` (as duas rodadas juntas), na pasta `clone-s5` da pasta temporária da sessão, com o projeto Compose `clone-s5`. O `.env` veio do `.env.example`: o agente gerou `SWITCH_API_KEY`, `LITELLM_API_KEY` e `SWITCH_DEMO_PASSWORD`, guardou a senha de teste no scratchpad, e o autor colou `GEMINI_API_KEY`; depois disso nenhum comando leu nem imprimiu o arquivo.

Uma primeira tentativa parou no meio: o disco C encheu durante o download do modelo e o Docker Desktop caiu. O autor liberou espaço e reabriu o Docker; o estado pela metade do clone saiu com `docker compose down -v --rmi local` e a tentativa foi refeita do começo, com 19 GB livres.

Um subagente novo recebeu só o caminho do clone e a ordem de seguir o README, sem ler código, testes, `.specs/` nem `docs/`.

| Critério | Esperado | Obtido |
| --- | --- | --- |
| 37 | `docker compose up --build` sobe os serviços, `ollama-pull` sai com `Exited (0)`, a 8000 abre a entrada | igual; o download de cerca de 4,7 GB levou uns 4 minutos e o disco desceu a 13 GB livres |
| 38 | como `admin@empresa.ficticia`, três perguntas com resposta e rota número, simples e forte | número e simples iguais, como Ana Lima pelo "Trocar de pessoa"; a forte voltou com 429, "Seu gestor ainda não definiu o seu limite.", e só respondeu, na rota forte, depois de o leitor pôr teto no Financeiro (Configurações > Limites, como administrador) e limite para a Ana (Equipe > Limites, como Helena) |
| 39 | na 8001, como `renata.campos@empresa.ficticia`, "Uso" com dados e o campo do chat desligado | igual; a Renata não tem chat, e o campo desligado foi visto como Beatriz Rocha |

### O que o README não disse (critério 40)

1. Num banco novo nenhum setor tem teto e ninguém tem limite, e toda pergunta da rota forte volta com 429. O README não avisa nem diz onde o administrador põe o teto e o gestor dá o limite. Foi o único ponto que impediu um passo.
2. Os números da seção Indicadores são do banco preparado em 09/12/2026, que não vem com o clone; no clone a tela mostra "0 de 7" e "Ainda não medido".
3. O administrador não tem chat; para perguntar é preciso trocar para um colaborador. Vale também para a Renata no 8001.
4. Como saber que o download acabou (`docker compose ps -a`, `docker compose logs ollama-pull`), quanto tempo e quanto disco ele toma. O switch aceita a entrada antes de o modelo estar pronto.
5. O que acontece sem a GPU NVIDIA que o README pede: não testado.

Fora do README, visto na resposta da rota forte: uma tabela em markdown saiu com os pipes crus, sem virar tabela.

A correção do README é uma rodada curta própria, com revisor próprio, como o critério 40 manda. Esta rodada não muda o README.

### Limpeza (critério 41)

`docker compose down -v --rmi local` no clone (contêineres, volumes `clone-s5_ollama` e `clone-s5_exemplo`, imagens `clone-s5-switch` e `clone-s5-switch-exemplo`); a pasta do clone, com o `.env`, e o arquivo da senha apagados; `docker compose start` na pasta principal, e 8000 e 8001 respondendo 200. As capturas do leitor ficaram em `.playwright-mcp/` da pasta principal, fora do git.

Suíte inteira em `5f928c0`, na worktree, depois de o Docker voltar: 1370 passed.

## O Compose de novo, com o README corrigido

Data: 14/12/2026, à noite, depois da rodada curta `readme-compose` (critério 40), com o sim do autor para subir de novo e parar os quatro contêineres da pasta principal. Clone novo do GitHub, `main` em `fdcc9bf`, pasta `clone-s5b` na pasta temporária da sessão; o `.env` veio do `.env.example` do mesmo jeito, com a `GEMINI_API_KEY` colada pelo autor e sem leitura depois. Um subagente novo, só com o README, sem saber nada de teto e limite além do que o README diz.

| Critério | Obtido |
| --- | --- |
| 37 | os serviços subiram, `ollama-pull` em `Exited (0)` em cerca de 3 min 50 s, acompanhado com `docker compose logs -f ollama-pull` e `docker compose ps -a`; a entrada abriu na 8000; disco de 18 a 17 GB livres |
| 38 | como administrador, trocando para Ana Lima como o README diz: número e simples com resposta; a forte voltou com "Seu gestor ainda não definiu o seu limite.", como o README avisa, e respondeu na rota forte depois de o leitor seguir o README (teto do Financeiro em Configurações > Limites, limite da Ana em Equipe > Limites, como Helena Prado) |
| 39 | no 8001, como Renata e depois Beatriz Rocha, "Uso" com dados e o campo do chat desligado com "Dados de exemplo: só leitura." |

Nenhum passo travou. O leitor ainda deduziu, sem travar, e o README não muda por isso: que valor pôr no teto e no limite (pôs 100.000 e 20.000 tokens); que para fazer o papel do gestor se troca para a Helena Prado pela tabela do elenco; que a pergunta depois da do CPF pede "Nova conversa", porque a rota de número olha os turnos anteriores; que o chat se abre pelo botão "Abrir o chat" do Início; e que `cp .env.example .env` é comando de shell Unix.

Limpeza: `docker compose down -v --rmi local` no clone, pasta com o `.env` e arquivo da senha apagados, contêineres da pasta principal religados, 8000 e 8001 em 200. A linha 2 do Checklist do aulão passa a "cumprido".
