# Pedido: a vitrine em camadas

Recebido em 13/12/2026, do autor, por escrito no chat. Um rascunho HTML do catálogo, já aprovado por ele, veio citado no pedido: fica numa pasta local fora do git e, nas palavras dele, "é referência de organização, não fonte: a fonte é o PRD". Nenhuma captura veio junto. Texto como chegou:

---

Ler o CLAUDE.md, o .specs/STATE.md (AD-087, AD-088, AD-089, AD-040, item 120), o PRD (Vitrine e Dados de exemplo em In, regra de corte, Out, Journey da vitrine, questões abertas 4 a 6), o DESIGN.md, o showcase/INDEX.md e, em web/src: pages/Skills.tsx, pages/Mcp.tsx, routes.tsx, components/Shell.tsx e components/Exemplo.tsx.

Pelo tlc-spec-lean, escrever request.md e plan.md em .specs/features/vitrine-camadas/, com critérios EARS, fatias verticais, ## Design e ## Sources. Só front-end: sem rota nova no switch, sem chamada externa, sem gravar. Prazo da AD-089: pronta até 14/12/2026 às 18h, tudo ou nada.

O plano fecha: (1) a aparência de "API do switch", "Assistentes por setor", "Canais" e "Gestão da plataforma", me mostrando um rascunho HTML clicável no navegador antes de eu aprovar; (2) como o main fica se às 18h a vitrine não estiver pronta; (3) os arquivos que citam as duas telas de hoje e mudam junto (item 120, letra a); (4) a ordem das fatias para caber no prazo.

O rascunho do catálogo que aprovei está em [uma pasta local fora do git]. É referência de organização, não fonte: a fonte é o PRD. Não citar esse caminho em arquivo versionado.

Parar no plano, sem build. Pronto quando o plan.md estiver escrito, aprovado por mim por escrito, com commit e push (AD-040).

---

Nota de quem gravou: o caminho do rascunho foi trocado por "[uma pasta local fora do git]", porque o próprio pedido manda não citá-lo em arquivo versionado. O resto está palavra por palavra.

## Mensagens seguintes do autor, na mesma conversa (13/12/2026)

Depois de ver o primeiro rascunho das quatro telas e quatro perguntas de uma vez:

> eu nao sei se entendi oque cada um faz, qual o ganho com eles. me pareceu meio confuso.

Em seguida:

> voce nao gostaria de analisar novamente o [endereço de uma plataforma interna que o autor usa como referência], me parece que estamos indo para um caminho diferente.

Depois de entrar nela com a própria conta, na janela do navegador:

> entrei, pode ler as telas. nao perca nenhum detalhe, eu vejo muita coisa que vale a pena trazer como vitrine para nos, ate mesmo mantendo o layout do [nome da plataforma de referência].

Depois de ver o segundo rascunho e o plano, com duas perguntas (a aparência das quatro telas é a do rascunho novo; o build fica numa branch `vitrine-camadas` e só entra no `main` pronto):

> sim às duas, plano aprovado, obs: a tela de login atual, eu ja tinha pedido para seguir o showcase. vc nao prestou atenção.

A observação sobre a tela de entrada veio com duas imagens (a entrada de hoje e a tela de entrada centralizada do showcase) e não é desta rodada: está no item 122 do `.specs/STATE.md`.

Nota de quem gravou: o endereço e o nome da plataforma foram trocados pelos colchetes, porque nenhum arquivo versionado cita produto de terceiros. A leitura foi só de tela: nada foi criado, salvo ou enviado lá, e as telas de chave e de perfil não foram abertas. O primeiro rascunho das quatro telas foi abandonado. O segundo segue a organização de tela daquela plataforma com a identidade deste projeto, e é ele que o plano descreve.

## Pedido do build (13/12/2026, numa sessão nova do Opus 5.5)

Texto como chegou:

---

Build da vitrine em camadas. Prazo: 14/12/2026 às 18h, tudo ou nada (AD-089).

Antes de tocar em código, ler: CLAUDE.md, CLAUDE.local.md, .specs/STATE.md (AD-087 a AD-093, AD-040, AD-057, AD-080, itens 121 e 122), .specs/features/vitrine-camadas/request.md e plan.md, DESIGN.md, showcase/INDEX.md e, em web/src: routes.tsx, components/Shell.tsx, components/Exemplo.tsx, components/Ajuda.tsx, components/motion.tsx, pages/Skills.tsx e pages/Mcp.tsx. Abrir no navegador os dois rascunhos locais que o CLAUDE.local.md indica (o catálogo e as outras quatro telas): são referência de composição, a fonte é o PRD. O caminho deles não entra em arquivo versionado.

Pelo tlc-spec-lean, construir o plan.md aprovado, fatia por fatia, S1 a S7, na ordem do plano. Criar a branch vitrine-camadas a partir do main e trabalhar só nela: um commit por fatia, com a fatia e os critérios que ela fecha na mensagem. Nada vai para o main nesta sessão sem o meu sim (AD-093).

Limites que não se reabrem (AD-088): só front-end, sem rota nova no switch, sem chamada externa, sem gravar nada, nem no navegador. A única linha que muda em switch/ é o AJUDA de jornada.py. Nenhum valor de segredo em tela, nem fictício. Só os setores Financeiro, Jurídico, RH e "Todos os setores". Nenhum nome, endereço ou logotipo de terceiros.

Na S1, antes de qualquer tela: montar a door 1 (a regra do catálogo em web/src/vitrine/catalogo.ts sem import, testada por node --test chamado pelo pytest, e o Node 24 no tests.yml) e confirmar nos tipos instalados o Breadcrumb e o Rate, que o Sources do plano deixou a confirmar. Teste primeiro para cada regra do catálogo, com os exemplos dos critérios 7 a 11 e 19 a 22.

Cada fatia só fecha com: python -m pytest passando (com SWITCH_DB_PATH num arquivo temporário; nunca tocar data/switch.db), tsc -b e build do web/ passando, e a tela usada no navegador de verdade (clicar, digitar, filtrar, navegar), em 1440 e 390 px, claro e escuro, nos três perfis onde o critério distingue perfil. Usar pelo servidor de desenvolvimento do web/, apontado para a API de cada produto, só lendo. Não reconstruir imagem nem recriar contêiner.

Horários de 14/12 (AD-093): S1 até 10h30, S2 12h00, S3 13h00, S4 13h45, S5 14h30, S6 15h15, S7 15h45, revisão 16h30, passe de correção 17h15. Me avisar em uma linha ao fechar cada fatia, com a hora. Se às 15h45 a S6 não estiver commitada com os testes passando, parar, registrar no STATE e me dizer: a vitrine não entra.

Depois da S7: revisão por um subagente novo, que não escreveu o código, com o request.md, o plan.md e o prompt fixo da skill; gravar review.md; um passe de correção; rodar tudo de novo. Então parar e me pedir o sim, um ato por vez: avançar o main até a branch, enviar ao GitHub, marcar as imagens atuais como v1.0-sem-vitrine e reconstruir, recriar os contêineres, usar as cinco telas nas portas 8000 e 8001 em claro e escuro, mover a tag v1.0. Enviar a branch ao remoto também pede o meu sim.

Regras da casa: mudança cirúrgica; dizer o que foi rodado e o que só foi lido; commits em pt-BR passados pela humanizer, com o autor do git já configurado; antes de cada commit, git status e a busca dos nomes da origem no stage; o .mcp.json modificado é meu e não entra em commit. O que ficar quebrado ou sem verificar vai escrito no plan.md, no review.md ou no STATE, não só no chat.

A tela de entrada (item 122) não é desta sessão: vem depois da vitrine.

Pronto quando: as sete fatias estão commitadas na branch, a suíte, o tsc -b e o build passam, as cinco telas foram usadas no navegador, a revisão foi fechada por um passe de correção, o STATE registra onde parou, e você está parado esperando o meu sim para o primeiro ato do fechamento.

---

Nota de quem gravou: gravado depois da S7, antes da revisão; a sessão do build começou sem este registro.
