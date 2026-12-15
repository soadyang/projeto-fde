# Pedido

Em 15/12/2026, numa sessão do Fable 5.2 (só plano), o autor pediu, nestas palavras:

> Rodada nova do tlc-spec-lean: uma segunda sessão de observação para o painel de evals.
> Comece lendo .specs/STATE.md (AD-096, AD-107, AD-108, itens 139 a 141),
> .specs/features/pendencias-aulao/plan.md (a S2, que é o modelo desta rodada),
> medicoes/observacao.py, medicoes/observacao-20261214.json, evals/casos.jsonl
> e docs/04-painel-de-evals.md. Parta do main em aaa7d66.
>
> Hoje: 15 de 37 casos vêm de falha observada (campo origem); o aulão pede 20.
> Regra da AD-107: um subagente escreve as perguntas no papel de colaborador, sem conhecer
> a regra; outro dá a rota esperada só com as linhas 186 a 190 do PRD; o switch dá a rota
> obtida num banco temporário, sem modelo pago. Até 10 casos novos por sessão, no máximo
> dois da mesma causa, e nenhuma pergunta escrita para falhar. Defeito de implementação
> se conserta com teste; limite do desenho entra como falha conhecida; a regra das rotas
> não se reabre.
>
> Escreva request.md e plan.md em .specs/features/observacao-2/ com critérios EARS:
> setores e pessoas diferentes dos de 14/12, a sessão salva em medicoes/, cada caso com a
> origem escrita, o placar refeito no README, no docs/04 e no Checklist, e os testes que
> conferem a contagem. Me mostre o plano para aprovar antes de qualquer build.

Nenhuma captura veio com o pedido.

## O que a sessão achou antes de perguntar

- O `main` está em `3dd2bdd`, um commit depois de `aaa7d66`: o item 150 do STATE, que só mexe no `.specs/STATE.md`. A rodada parte de `3dd2bdd`, na worktree `../chat-switch-observacao-2`, branch `observacao-2`, porque a pasta principal está na branch `vitrine-camadas` com mudança sem commit.
- A sessão de 14/12 usou os cinco setores que o produto de exemplo tem (Financeiro, Jurídico, RH, Comercial, Operações). Setor diferente só existe fora dessa lista.
- Em 14/12, de 40 perguntas, 19 foram para a rota de número, 2 falharam e as 2 viraram caso (E36 e E37).

## Respostas do autor

Em 15/12/2026, às três perguntas feitas antes do plano, cada uma com a opção escolhida entre aspas:

- Quais setores e cargos entram na segunda sessão: "Cinco setores novos (Recomendado)". Compras, Marketing, TI, Atendimento ao cliente e Controladoria, um cargo em cada. O produto não tem esses setores: no arquivo da sessão eles são o setor e o cargo de quem pergunta, e a conversa entra pelo switch em nome de uma pessoa do elenco do banco temporário, porque a rota não depende de quem pergunta.
- Quantas perguntas tem a sessão: "80 perguntas (Recomendado)". O dobro de 14/12, com as cotas em dobro: 12 ou mais com CPF ou CNPJ fictício, 8 ou mais com PDF, 24 conversas ou mais. O painel diz quantas perguntas foram e quantas falharam; o teto de 10 casos continua. Nenhum tamanho garante os 20.
- O limite de dois casos da mesma causa: "Por sessão (Recomendado)". Até dois casos por causa nesta sessão, mesmo que a causa seja a do E36 ou a do E37. O painel diz quais casos repetem uma causa já registrada.

Logo depois das respostas, enquanto o plano era escrito, o autor disse:

> podemos chegar a 10 nao precisa de 20 nao

Lido pela sessão como: a meta desta rodada não é chegar aos 20 do aulão; entram até 10 casos novos, o que a sessão achar, como na AD-107 ("a gente não precisa desses 20 casos, a gente vai chegar no máximo a 10"). A leitura está na tabela de suposições do plano, para o autor confirmar.
