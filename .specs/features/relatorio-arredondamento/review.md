# Review: relatorio-arredondamento (commit 423bdc9)

Revisor: subagente novo do Opus 5.5, que não escreveu a mudança.

**Veredito:** aprovado com correções (uma média, de redação).

## Rodado e só lido
- Rodado: `git show 423bdc9`, onde o diff é só a frase nova no fim da linha 3 e o `request.md`. `wc -l`: 70 linhas. A aritmética em `Decimal` com 5,6696. `python -m pytest tests/test_readme.py tests/test_entregas.py tests/test_relatorio_impacto.py -q`: 22 passed.
- Só lido: `switch/indicators.py:184-200` e `:267-279`, e `web/src/pages/Indicadores.tsx:99`. A tela não foi aberta e o `data/switch.db` também não.

## Conferências
1. A conta: 20 × 5,6696 = 113,392; 30 × 5,6696 = 170,088, que vira 170; 10 × 5,6696 = 56,696, que vira 57. Os totais saem de 113,392: 13.607,04 (linhas 23 e 50), 12.246,34, 9.797,07, 6.803,52, 4.898,53, 18.142,72 e 13.062,76. Com 113,39, o primeiro total daria 13.606,80.
2. "Em real inteiro, como na tela" está certo. `_brl_like` dá ao real as casas do dólar, e `_whole_usd` tira o ",00". A tela mostra a string da API sem mudar nada.
3. A frase fala só da licença e não afirma nada falso sobre as outras linhas da tabela.
4. Nenhum número mudou, o relatório tem 70 linhas e os testes passam.

## Achados
1. `docs/05-relatorio-de-impacto.md:3`, média. "É dele que saem os totais" aponta para R$ 113,39, mas os totais saem de 113,392. Quem fizer 120 × 113,39 chega a 13.606,80, não a 13.607,04. Correção: dizer que as contas partem de R$ 113,392 sem arredondar e que a premissa e o ponto de empate mostram R$ 113,39.
2. `docs/05-relatorio-de-impacto.md:15`, baixa. A meta "até R$ 57 (US$ 10)" é o mesmo arredondamento, e a frase não cita a meta. Correção opcional: citar a licença e a meta.
3. `docs/05-relatorio-de-impacto.md:3`, baixa. O pt-BR está correto e claro, sem cara de texto de IA. A frase fica longe da tabela porque o limite de 70 linhas obriga. Não há o que corrigir.
