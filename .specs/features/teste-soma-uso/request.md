# Request: teste-soma-uso

/tlc-spec-lean

Teste da soma em "Uso" (critério 29 do "Uso de preparação", achado 6 do review.md dela). Rode no Opus 5.5, pela AD-004: é execução, e o revisor (subagente novo) e o passe de correção são deste modelo. Se a sessão abriu em outro modelo, avise antes de começar. O main está em f968407, igual ao GitHub, com a árvore limpa; confira antes de começar e diga se não bater.

Leia antes: o .specs/STATE.md (AD-004, AD-035, AD-040, AD-056 e o item 74, ponto (b), da "Próxima sessão"), o CLAUDE.md, o .specs/features/uso-de-preparacao/review.md (linha 66 e achado 6), switch/usage.py (_add na linha 149 e report na 206) e tests/test_usage.py perto da linha 208, e a skill tlc-spec-lean com o references/build.md e o references/review.md. Trabalhe do que está escrito, não da memória de outra sessão.

O pedido: hoje nenhum teste afirma que, em GET /api/uso do administrador, (1) a soma do custo por modelo (models[].cost_usd) é igual ao custo da empresa (company.cost_usd), e (2) a empresa é a soma dos setores quando mais de um setor tem uso, em tokens, custo e turnos por rota. Na tela as duas somas bateram em 09/12, mas um erro nelas passaria pela suíte. Escreva os testes que fecham isso.

Pelo caminho curto do spec-lean, sem plan.md: salve este prompt inteiro em .specs/features/teste-soma-uso/request.md antes de qualquer outra coisa, com as linhas **Review:** e **Fix pass:** no fim. Se aparecer uma decisão de produto, pergunte com a sua recomendação e escreva a resposta no request.md.

Regras:
- Só testes. O esperado é um arquivo novo ou um acréscimo em tests/test_usage.py, sem mudar switch/, web/, docker-compose.yml nem litellm/.
- O teste afirma o critério, não o que o código faz: dois setores com uso, mais de um modelo com custo diferente de zero (inclua um local-qwen com custo zero), turnos nas três rotas, e os valores esperados escritos à mão no teste a partir do dado sintético, não recalculados com a mesma soma do código.
- Prove que o teste pega o erro: numa cópia ou com uma mudança temporária que você desfaz, quebre a soma por modelo e a soma por setor (por exemplo, pular um evento, somar só o primeiro setor, perder a última casa do custo) e mostre o teste falhando; depois volte o código e mostre passando. Diga quais mutações rodou e o resultado. Nada disso fica no diff.
- Se o teste mostrar um defeito de verdade no switch, pare: escreva o achado no request.md e no STATE e me traga a recomendação. A correção é uma rodada própria, que começa pelo teste que reproduz o defeito.
- Não toque no banco da demo: nada em data/switch.db, nem no Compose, nem na porta 8000. O banco preparado de 09/12 é o da banca. Os testes usam o banco temporário da suíte e dado sintético.
- python -m pytest na raiz: hoje são 643; diga quantos ficam depois.

Depois do build: commit da mudança, grave a linha **Review:** com o hash, envie a revisão a um subagente novo do Opus 5.5 que não escreveu o teste, com o request.md e o prompt fixo da skill; ele não abre o app nem mexe no banco da demo. Grave o review.md e faça um passe de correção com a linha **Fix pass:**.

Registre num item novo da "Próxima sessão" o que foi feito, o que foi rodado (a suíte e as mutações) e o que fica aberto, e faça commit e push pela AD-040 (git status, procura dos nomes da origem no stage, mensagem em pt-BR passada pela humanizer).

Ao terminar, diga os próximos passos: o que depende de mim, o que vem em seguida e em qual modelo. O esperado é: a tag v1.0 em 12/12/2026, com o meu sim para esse ato; os ensaios de 13 e 14/12 com a Ana como pessoa da demonstração; a banca em 15/12.

**Review:** sent at 4febb4c
**Fix pass:** done - no changes needed (revisão aprovada sem problemas; as duas notas do revisor não pedem mudança)
