# Review: case-arredondamento (commit d964e6c)

Revisor: subagente novo do Opus 5.5, que não escreveu a mudança.

**Veredito:** aprovado com correções. As três correções são de gravidade baixa e nenhuma bloqueia.

## Rodado
- A aritmética em `Decimal` com a cotação 5,6696:
  - 20 × 5,6696 = 113,392, que arredonda para 113, e 200 × 113,392 = 22.678,40;
  - 30 × 5,6696 = 170,088, que arredonda para 170, e 200 × 170,088 = 34.017,60.
- `_em_real` e `_whole_usd` de `switch/indicators.py` com a mesma cotação devolvem "R$ 113 a 170 (US$ 20 a 30)" e "R$ 57 (US$ 10)". A frase "em real inteiro, como na tela do app" é verdadeira.
- `docs/06-case.pdf`, comparado com pypdf:
  - continua com 3 páginas, como antes;
  - os metadados trazem só Title, Creator, Producer e as datas;
  - não há caminho local, `file:`, `localhost` nem nome de origem nos bytes nem nos streams descomprimidos;
  - o texto difere do PDF anterior só pela frase nova;
  - o texto bate com o `docs/06-case.md` (semelhança de 0,995), com diferença só no link e nos cabeçalhos de tabela.
- `python -m pytest tests/test_readme.py tests/test_entregas.py tests/test_relatorio_impacto.py -q`: 22 passed.
- O commit mudou 4 arquivos e nada além do pedido.

## Só lido
- O parágrafo de abertura de `docs/05-relatorio-de-impacto.md` (linha 3) traz a mesma explicação.

## Achados
1. `README.md:13` e `docs/06-case.md:7`, baixa. O trecho "200 vezes o preço em dólar na cotação" está comprimido. A sugestão é "convertido pela cotação".
2. `README.md:13` e `docs/06-case.md:7`, baixa e opcional. O parêntese mostra só o extremo de baixo da faixa, e quem fizer 200 × 170 chega a 34.000. A sugestão é acrescentar "e 200 × R$ 170,088 = R$ 34.017,60".
3. `docs/06-case.pdf`, página 1, baixa. A quebra de linha separa "R$" de "34.017,60". A correção é usar espaço não separável no HTML de impressão, ou aceitar como está.
