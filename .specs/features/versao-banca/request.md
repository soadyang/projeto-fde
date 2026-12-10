# Pedido: a versão da banca

Escrito em 09/12/2026, numa sessão de análise do Opus 5.5 (AD-004), a pedido do autor, ao fim da análise registrada no item 77 da "Próxima sessão". O autor pediu: "certo, entao temos que fazer o visual que deixei anotado nos word e oq vimos aqui no material de referência, pdf e planilha. criar um plano em nova sessao." e, depois de ler o prompt, "salva esse prompt no request.md e commita". É o prompt da sessão do Fable 5.2 que vai escrever o plano. Texto como foi entregue:

---

/tlc-spec-lean

Plano da versão da banca: o que a análise do material de referência mostrou que pesa na banca, mais o que eu anotei nos meus testes de 09/12 (visual e experiência). Rode no Fable 5.2, pela AD-004: este modelo fica só para o plano; o build, a revisão (subagente novo) e o passe de correção vão para o Opus 5.5. Se a sessão abriu em outro modelo, avise antes de começar. O main está em d26461c, igual ao GitHub; na árvore há o item 77 do STATE sem commit e três .docx soltos em docs/ (fora do git, não versionar).

Salve este prompt inteiro em .specs/features/versao-banca/request.md antes de qualquer outra coisa.

Leia antes:
- .specs/STATE.md: AD-004, AD-012, AD-022, AD-025, AD-030, AD-031, AD-033, AD-036, AD-040 e os itens 74 a 77 da "Próxima sessão". Os candidatos C-001 e C-002.
- CLAUDE.md e CLAUDE.local.md, o PRD (.prd/chat-corporativo-com-switch.md), o DESIGN.md, o README.md, o pacote documental, o business case e o checklist em docs/.
- A análise, fora do repositório: analise-banca.md, na pasta da análise. As seções 1 e 2 dão os critérios e a comparação com o projeto. A seção 3 classifica meus testes. A seção 4 dá a recomendação em três prazos.
- Meus testes, fora do git: docs/Usuario Bruno Dias.docx (6 capturas, extraídas na pasta da análise, fora do repositório), docs/Já em gestors.docx e docs/admin.docx.
- Para o visual: showcase/INDEX.md e só o arquivo que ele indicar, e a skill tlc-spec-lean.
Trabalhe do que está escrito, não da memória de outra sessão.

Regras de dados: a análise, o material de referência e os .docx ficam fora do git. Nenhum arquivo versionado cita a origem do material de referência, o curso, empresa, professor ou aluno (CLAUDE.md, "Repositório independente"). O que veio do material de referência entra no plano como critério do projeto, com referência só a "analise-banca.md, seção X".

O que eu quero, em três blocos:
(A) O que pesa na banca (análise, seção 4.1): relatório de impacto em uma página em docs/05-relatorio-de-impacto.md, com ROI e payback em três cenários de adoção, cada premissa escrita e a decisão pedida; README nas nove seções do enunciado, com "Como rodar" correto; as entregas em docs/01 a docs/06, mais CHANGELOG.md e data/amostra-sintetica.csv, com os números de 02/12 atualizados; o case no cartão de oito campos; casos de eval com categoria, gravidade, origem e critério, vindos das falhas observadas, com o teste junto, porque switch/indicators.py lê evals/casos.jsonl; o câmbio em SWITCH_USD_BRL; docs/*.docx no .gitignore.
(B) Os pedidos dos meus .docx: as falhas pequenas do grupo (a) e o visual do grupo (d), com o showcase como base de layout e não só de componente. Isso inclui menu recolhível, perfil, Logs, Indicadores mais ricos, abas e submenus, o (i) explicativo e a lista de pessoas do gestor.
(C) Os pedidos do grupo (c), que mexem em regra (nomes das rotas, ranking de temas, SSO e recuperação de senha, gestão de modelos). Esses pedem decisão antes de plano: o que muda no PRD passa pela tlc-prd, e o que é integração externa vai pelo time de TI.

O que eu espero do plano:
- Levantamento antes de perguntar, lido no código, nos documentos e no showcase. Cada item de (A), (B) e (C): o que existe hoje, o que falta em documento, API, banco e tela, e o custo estimado.
- A tag é em 12/12 e o que entrar depois não conta; 13 e 14/12 são só ensaio. Proponha uma regra de corte por peso na banca e diga o que cabe antes da tag e o que fica para depois. Se não couber num plano, divida em rodadas, como o CLAUDE.md manda. Diga também se o relatório de impacto deve estar pronto para o hotseat de 10/12.
- Cada decisão de produto vem para mim antes do plano, uma pergunta por vez, com a sua recomendação e o motivo. Cada resposta vai para o plano no turno em que chegar.
- Critérios em EARS, fatias verticais, portas de mão única nomeadas. As telas levam as seções ## Design e ## Sources, como o CLAUDE.md pede. Os documentos para a banca passam pela humanizer no build.
- Mexer no Compose de pé ou no data/switch.db (o câmbio recria o container) pede o meu sim para aquele ato.

Nesta sessão: nenhum código, nenhuma chamada a modelo. Não abra o data/switch.db, não suba o Compose e não toque na porta 8000. Só request.md, plan.md e o STATE. Rode python -m pytest (são 645; data/switch.db só por stat, antes e depois) e o validate_plan.py da skill antes de me apresentar o plano.

Registre num item novo da "Próxima sessão" o que foi feito, o que foi rodado e o que fica aberto. Faça o commit (junto com o item 77 do STATE) e o push pela AD-040: git status, procura dos nomes da origem no stage, mensagem em pt-BR passada pela humanizer.

Ao terminar, diga os próximos passos: o que depende de mim, o que vem em seguida e em qual modelo. O esperado é: o meu sim ao plano; a execução no Opus 5.5 em 10 e 11/12; a tag v1.0 em 12/12, com o meu sim para esse ato.

---

## Nota

O prompt manda salvá-lo aqui "antes de qualquer outra coisa". Este arquivo já é esse passo: a sessão do Fable 5.2 confere que o texto acima é o que recebeu e segue para o levantamento.

Duas frases do prompt ficaram velhas quando ele foi salvo. O `main` não está em `d26461c`: estava em `cfc7e5e` (o item 76 do STATE), e este pedido entrou no commit seguinte, junto com o item 77. O item 77 já está commitado nesse commit, então o "commit junto com o item 77" do fim do prompt não se aplica; o commit da sessão do plano leva só o que ela mesma escrever.
