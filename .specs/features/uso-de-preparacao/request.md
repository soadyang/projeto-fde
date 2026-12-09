# Pedido: o "Uso de preparação"

Escrito em 09/12/2026, numa sessão do Opus 5.5 (AD-004), a pedido do autor, ao fim das rodadas `frase-bloqueio-uso` e `uso-turnos-por-pessoa`. O autor concordou com o texto ("concordo, me forneça o prompt") e pediu que fosse salvo aqui ("salva esse prompt no request.md e commita"). É o prompt da sessão do Fable 5.2 que vai escrever o plano. Nenhuma captura veio junto. Texto como foi aprovado:

---

/tlc-spec-lean

Plano do "Uso de preparação" (PRD:68), junto da decisão do banco da demo (item 28, ponto c, da "Próxima sessão"). Rode no Fable 5.2, pela AD-004: este modelo fica só para o plano; o build, a revisão (subagente novo) e o passe de correção vão para o Opus 5.5. Se a sessão abriu em outro modelo, avise antes de começar. O main está em 1a58e48, igual ao GitHub, com a árvore limpa.

Leia antes: o .specs/STATE.md (AD-004, AD-022, AD-040, AD-047 e os itens 28, 68, 69 e 70 da "Próxima sessão"), o CLAUDE.md, o PRD (.prd/chat-corporativo-com-switch.md: o "Worked if" na linha 23, o "Uso de preparação" na 68, a regra de corte nas 72 a 75 e as datas na 11) e a skill tlc-spec-lean. Trabalhe do que está escrito, não da memória de outra sessão.

O pedido é o PRD:68, palavra por palavra: "antes da banca o chat novo é usado de verdade em nome do elenco, no mês da banca, até existirem turnos das três rotas, uso nos dois setores que têm colaboradores, uma pessoa acima de 80% do limite, uma bloqueada, uma sem limite definido e um setor sem uso. Nenhum número da página de uso é digitado à mão." Salve este prompt inteiro em .specs/features/uso-de-preparacao/request.md antes de qualquer outra coisa.

O que já se sabe, pelo STATE (não pelo banco):
- Item 28 (c): o data/switch.db ficou, em 04/12, com o teto do Jurídico em 12000, a Carla com limite de 1500 e bloqueada, e os eventos daquela sessão (cinco perguntas pagas). A cópia de antes está fora do repositório, em WorkSpace/_backup-chat-switch/.
- Item 28 (b): o Ollama descarrega o modelo depois de 5 min parado, e a primeira pergunta de número pode passar de dois minutos.
- O data/switch.db não está no git: o estado do banco não entra na tag de 12/12. A banca é em 15/12, e os dias 13 e 14 são de teste e ensaio (PRD:11).

O que eu espero do plano:
- Levantamento antes de perguntar, lido no código e nos documentos, sem abrir o data/switch.db: como o chat novo grava um turno, o que a página de uso, o Início, "Limites" e o painel leem, e o que precisa existir no banco para cada estado do PRD:68 aparecer nas três visões (colaborador, gestor, administrador).
- Cada decisão de produto vem para mim antes do plano, com a sua recomendação e o motivo, e cada resposta vai para o plano no turno em que chegar. Entre elas:
  (1) o banco da demo: voltar à cópia de antes do item 28, manter o de agora, ou começar de um banco novo só com o elenco;
  (2) quem do elenco fica em cada estado (acima de 80%, bloqueada, sem limite, o setor sem uso), e os tetos e limites que levam a isso;
  (3) como o uso acontece "de verdade": pela tela, com os modelos de verdade, por mim ou pelo assistente no browser, e quantas perguntas pagas isso custa, com um teto em dólar;
  (4) quando: antes ou depois da tag de 12/12, e como isso cabe nos dias 13 e 14;
  (5) se algo do código precisa mudar para isso (o esperado é que não), e o que fica fora.
- Critérios em EARS que se confiram nas telas: cada estado do PRD:68 visível onde a banca vai olhar, e as telas que leem o mesmo estado (Uso, Início, Limites, Registros, painel, barra do chat) batendo entre si.
- Portas de mão única nomeadas: mexer no data/switch.db é escrita no dado da demo e pede o meu sim para aquele ato, antes de cada escrita; chamar modelo de verdade custa dinheiro. Nenhuma das duas acontece nesta sessão.

Nesta sessão: nenhum código, nenhuma chamada a modelo, não abra o data/switch.db, não suba o Compose e não toque na porta 8000. Só request.md, plan.md e o STATE. Rode python -m pytest (são 643; data/switch.db só por stat, antes e depois) e rode o validate_plan.py da skill antes de me apresentar o plano.

Registre num item novo da "Próxima sessão" o que foi feito, o que foi rodado e o que fica aberto, e faça o commit e o push pela AD-040 (git status, procura dos nomes da origem no stage, mensagem em pt-BR passada pela humanizer).

Ao terminar, diga os próximos passos: o que depende de mim, o que vem em seguida e em qual modelo. O esperado é: o meu sim ao plano; a execução no Opus 5.5, com o meu sim antes de cada escrita no banco; a tag v1.0 em 12/12/2026, com o meu sim para esse ato.

---

## Nota

O prompt manda salvá-lo aqui "antes de qualquer outra coisa". Este arquivo já é esse passo: a sessão do Fable 5.2 confere que o texto acima é o que recebeu e segue para o levantamento.
