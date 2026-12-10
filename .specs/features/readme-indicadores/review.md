# Review: readme-indicadores (commit 4653e42)

Revisor: subagente novo do Opus 5.5, que não escreveu a mudança.

**Veredito: aprovado.** Nenhuma correção obrigatória; dois achados baixos, informativos.

## Rodado
- `git show 4653e42`: duas linhas do README.md (34 e 36) e o `request.md` da rodada.
- Script que repete o corpo de `GET /api/indicadores` (`switch/api.py:404-426`) numa cópia temporária de `data/switch.db`, mês 2026-12, cotação 5.6696; a cópia foi apagada e o original não foi aberto para escrita.
- `python -m pytest tests/test_readme.py tests/test_entregas.py tests/test_relatorio_impacto.py -q`: 22 passed.
- `grep` pelos valores antigos em `.py` e `.md`, fora de `showcase/`.

## Só lido
- `switch/indicators.py:134-320`, `switch/usage.py:119-134` (`with_brl`), `web/src/pages/Indicadores.tsx:99-100` (a tela mostra `card.baseline` e `card.meta` sem formatar de novo). A tela não foi aberta no browser; a comparação foi com o JSON que a alimenta.

## Pergunta central
Os quatro valores alterados são iguais ao que o `switch` devolve: custo por pessoa "R$ 113 a 170 (US$ 20 a 30)" e "até R$ 57 (US$ 10)"; custo por turno "R$ 0,1395 (US$ 0,0246)" e "até R$ 0,0697 (US$ 0,0123)". Os números da coluna "Medido" e das linhas sem moeda também batem.

## Achados
1. README.md:33-38, baixa, anterior ao commit. A tabela diz "Valores da tela", mas parte do texto ao lado dos números é paráfrase ("o conjunto no modelo forte" contra "a média do conjunto no modelo forte"; a meta do turno sem ", a metade"; metas de rotas e proteção resumidas; "medição de 30/11/2026" onde a tela diz "turno médio de 827 tokens"). Nenhum número diverge. Fica para o autor decidir se "Valores da tela" vale também para o texto.
2. docs/05-relatorio-de-impacto.md:15 e docs/02-contrato-de-sucesso.md:37, baixa. A linha "Custo por pessoa no mês" desses documentos escreve "R$ 113,39 a R$ 170,09" e "até R$ 56,70", e o README agora "R$ 113 a 170" e "até R$ 57". O pedido exclui `docs/` e a linha 13 do README de propósito; a mudança respeita isso.

## Escopo
A mudança fez só o pedido. A mensagem do commit está em pt-BR e não cita a origem do material de referência.
