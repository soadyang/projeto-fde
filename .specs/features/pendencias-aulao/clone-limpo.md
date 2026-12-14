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

## O que não foi feito aqui

O sistema pelo Compose num clone limpo é a S5. Ela espera a rodada `pontos-abertos-20261214` entrar no `main` e o sim do autor para parar os contêineres das portas 8000, 8001, 4000 e 11434.
