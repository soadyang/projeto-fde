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
