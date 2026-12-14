# Review: a vitrine em camadas

Revisão de `8bca953..8eb04f5` (S1 `a928e74`, S2 `4bafa96`, S3 `4b9c03c`, S4 `21e2aca`, S5 `0ae7547`, S6 `5785406`, S7 `8eb04f5`) mais o que estava sem commit desta rodada (a linha `**Review:**` do `plan.md` e o registro do pedido do build no `request.md`). Revisor: subagente novo, que não escreveu o código. Nenhum código foi alterado, nada foi commitado, `data/switch.db`, as imagens, os contêineres e a porta 5173 não foram tocados.

## Verdict

**Falta um passe de correção: um achado médio na tela (critério 15) e três baixos.** A regra do catálogo e os números estão certos e firmes, a suíte, o `tsc -b` e o build passam, e as cinco telas batem com o rascunho aprovado nos dois produtos, nos três perfis, em 1440 e 390 px, claro e escuro.

- O pedido, frase por frase: branch `vitrine-camadas` a partir do `main` (base `8bca953`), sete commits, um por fatia, com a fatia e os critérios na mensagem, autor `contato.yang@gmail.com`, em pt-BR. Só front-end: nenhuma rota nova; em `switch/` mudou só o `AJUDA` de `jornada.py`. Door 1 montada como o plano diz (`catalogo.ts` sem import, `node --test` chamado pelo pytest, Node 24 no `tests.yml`). `Breadcrumb` e `Rate` conferidos nos tipos instalados (`antd/es/breadcrumb/Breadcrumb.d.ts:58`, `antd/es/rate/index.d.ts:6`, `@rc-component/rate/lib/Rate.d.ts:3-4`: conferi as três linhas). O `.mcp.json` não entrou em commit. Nenhum termo da origem no diff da branch (busca do `CLAUDE.local.md`). Nenhum valor de segredo em tela. Só Financeiro, Jurídico, RH e "Todos os setores". A tela de entrada (item 122) não foi tocada. `git push` não houve.
- O critério 15 falha num caminho que a demonstração alcança: o guia "O que é?" volta aberto (achado 1).
- Os outros 48 critérios passam no que foi usado ou lido (tabela abaixo).
- Não existe a pasta `.specs/features/vitrine-camadas/captures/` e o plano não cita captura nenhuma: a comparação foi contra os dois rascunhos locais que o `CLAUDE.local.md` indica (catálogo e as outras quatro telas), lado a lado no navegador.

## Achados

### 1. Médio. O guia "O que é?" abre aberto na segunda vez (critério 15)

Passos, como administrador na 5175: "Adicionar" > "Servidor MCP"; abrir "O que é?"; preencher o nome e "Salvar"; de novo "Adicionar" > "Skill". A gaveta "Nova skill" abre com o guia já expandido (`.ant-collapse-item-active` = 1). O mesmo acontece ao cancelar com o guia aberto e abrir outro formulário. Na primeira abertura ele vem recolhido, como pede o critério.

Causa (lida): em `web/src/pages/Catalogo.tsx:371-386` a gaveta do formulário não tem `destroyOnHidden` e o conteúdo fica montado (`mostrado` guarda o último tipo, linha 343-345); o `Collapse` da linha 387 não é controlado, e o `limpar()` das linhas 347-351 zera campos, erro e teste, mas não o guia. Skill e servidor usam a mesma instância do `Collapse`, então o estado passa de um formulário para o outro.

Nenhum teste cobre: é estado de tela, fora da door 1. Captura local em `.playwright-mcp/rev-bug-guia-aberto.png` (fora do git).

### 2. Baixo. Fechar a gaveta do catálogo empilha uma entrada no histórico

`onFechar={() => go("catalogo")}` (`Catalogo.tsx:122`) grava `#/catalogo` como entrada nova. Sequência usada: abrir "Sistema de RH" (`#/catalogo?item=m1`), fechar com Esc (`#/catalogo`), voltar do navegador: a gaveta reabre em `#/catalogo?item=m1`; um segundo voltar fecha. O critério 13 passa, e o voltar a partir do detalhe volta à lista, como a door 3 quer; o que estranha é o voltar depois de fechar. Fica para o autor decidir se vale trocar por voltar no histórico quando o detalhe foi aberto pela lista.

### 3. Baixo. Dinheiro quebra em duas linhas na tabela de cobrança em 390 px

Em "Gestão da plataforma", em 390 px, as colunas "Custo do mês" e "Orçamento" mostram "US$" numa linha e "96,00" na outra (`rev-390-light-gestao.png`). A tabela rola dentro do cartão e não há rolagem da página, então o critério 47 passa; é acabamento (falta `whiteSpace: "nowrap"` no valor, ou largura mínima na coluna).

### 4. Baixo. Entrega de skill cadastrada com "Arquivo" aparece só "Um arquivo"

`salvar` grava `entrega: "Um arquivo"` (`web/src/vitrine/catalogo.ts:133`) e o detalhe mostra "Entrega: Um arquivo". O critério 12 dá como formas "Texto" ou "Um arquivo: planilha"; a skill fixa `s2` mostra "Um arquivo: planilha". Com o formulário só dizendo "Arquivo", sem o tipo, "Um arquivo" é defensável. Registro para o autor decidir; não pede correção por si.

## Fora dos achados, para o fechamento

- **AD-080 e `tests/test_docs_tag.py` se contradizem no commit da tag.** A AD-080 manda a data entrar no commit tagueado; o teste exige `## v1.0` sem data. Foi o que quebrou o teste em `c79970b`. A S7 tirou a data e o teste passa em `8eb04f5` (critério 46 atendido), mas se o fechamento datar o CHANGELOG no commit que receber a tag, o teste volta a falhar nesse commit. Não é desta rodada; pede uma decisão antes de mover a tag.
- **O (i) das cinco vitrines não aparece na 5174 nem na 5175**: as APIs nas portas 8000 e 8001 são a imagem de antes da branch, sem as chaves novas no `AJUDA`. Conferido só por `tests/test_ajuda.py`. O `plan.md` já registra; confere-se depois da reconstrução.
- **O registro de verificação por fatia não é conferível.** Os commits S2 a S7 saíram com 6 a 10 minutos de intervalo, e a suíte sozinha leva cerca de 5 min 20 s aqui. A linha `**Build:**` diz que cada fatia teve suíte, `tsc -b`, build e uso no navegador em duas larguras, dois temas, três perfis e dois produtos. Esta revisão refez tudo isso sobre o `HEAD` e não depende desse registro.
- **Nenhum item novo no `STATE.md` para o build ainda.** O pedido do build quer o STATE dizendo onde parou ao fim do passe de correção; hoje o registro está só na linha `**Build:**` do `plan.md`.

## Como foi conferido

**Rodado:**

- `python -m pytest` na raiz, com `SWITCH_DB_PATH` num arquivo da pasta temporária da sessão: **1139 passed** em 5 min 18 s. Durante a revisão, outra sessão alterou `README.md`, `docs/05-relatorio-de-impacto.md` e `tests/test_relatorio_impacto.py` sem commit; para isolar, a suíte rodou de novo numa cópia limpa do `HEAD` (`git archive`) na pasta temporária: 1137 passed, 1 skipped e 1 failed. A falha é `tests/test_entregas.py::test_gitignore_opens_only_the_case_pdf_and_the_sample`, que roda `git check-ignore` e devolve vazio fora de um repositório git; vem da cópia sem `.git`, não do código. Os testes da vitrine (`test_vitrine_*`, `test_ajuda`, `test_docs_tag`) passaram também ali.
- `npx tsc -b` e `npm run build` em `web/`: sem erro (só o aviso de tamanho de pedaço, que já existia).
- Mutação da regra numa cópia descartável de `web/src/vitrine/` e `tests/web/` na pasta temporária: a cópia sem mutação passa os 41 testes do `node --test`; cada um dos 12 mutantes da tabela abaixo derruba a suíte.
- Navegador (Playwright), pelos servidores de desenvolvimento já de pé, só lendo: 5175 (API 8000) com `admin@`, `gestor.juridico@` e `ana@`; 5174 (API 8001) com `valter.guedes@` e `renata.campos@`. Entrada por e-mail e senha pela tela (a senha veio do auxiliar local, dentro da página, sem passar por aqui). Não usei "Trocar de pessoa", que grava no registro. Nenhum stub e nenhuma cópia de banco foram precisos: as vitrines não leem a API. O cadastro, o desativar e o liberar ferramenta foram feitos pela tela e sumiram ao recarregar, como devem. No fim a 5175 ficou de novo com o administrador e o modo escuro, como estava.
- Larguras 1440 e 390 px, claro e escuro: as cinco telas e os detalhes (`catalogo?item=m1`, `api-switch?item=portal`, `assistentes?item=juridico`, `canais?item=intranet`, `gestao`) sem rolagem horizontal (`scrollWidth == clientWidth` em todas).
- Teclado: Tab percorre busca, filtros, "Mostrar tudo" e cartões com contorno de foco visível (`.vitrine-cartao:focus-visible`); Enter abre o item do catálogo, espaço abre o assistente, seta e Enter trocam a aba da gestão.
- Rede: durante busca, filtros, detalhe, cadastro e "Testar e descobrir ferramentas" nenhuma requisição saiu além das da casca (`/api/sessao`, `/api/ambiente`, avatar e `/api/como-funciona` da ajuda). "Exportar o mês" não disparou download.

**Só lido:** o PRD (In "Vitrine", "Dados de exemplo", Out, Journey e regra de corte), o `STATE.md` (AD-057, AD-080, AD-087 a AD-093, itens 120 a 122), o `plan.md`, o `request.md`, os arquivos da branch e o `DESIGN.md` só no que o plano cita.

**Sem verificar:** o (i) das vitrines no navegador (imagem antiga nas APIs), o Node 24 no executor do GitHub (só no primeiro push), Firefox e WebKit, leitor de tela.

### Rascunho contra a tela

| Tela | Rascunho local | Tela na 5175, 1440 px | Diferença |
| --- | --- | --- | --- |
| API do switch | cabeçalho, guia recolhido, três números com o focal amarelo no escuro, lista de sistemas, bloco da proteção ao lado | igual, com os mesmos números e frases; o bloco desce para baixo da lista em 390 px | nenhuma que importe |
| Assistentes por setor | caminho em três passos, reserva, três cartões com barra, nota e contagem | igual; os passos ficam com o título abaixo do número | só a disposição do passo |
| Canais | quatro cartões, três passos, tabela de cinco turnos | igual | nenhuma |
| Gestão da plataforma | cinco abas, quatro números com "US$ 0,00" amarelo, tabela da cobrança com "Ver tudo" | igual | nenhuma |
| Skills e MCP | busca, tipo, situação, "Adicionar", seções com "Mostrar tudo" | igual na organização; nomes e setores seguem o PRD (AD-090), não o rascunho | as do PRD, já decididas |

### Cada critério

| Critério | Resultado | Como |
| --- | --- | --- |
| 1 | passa | menu dos três perfis nos dois produtos: o grupo "Para onde o produto cresce" com os cinco itens na ordem; sem "Catálogo", "Skills corporativas" ou "MCP corporativo"; `#/skills` cai na tela inicial |
| 2 | passa | etiqueta e frase nas cinco telas e nos detalhes |
| 3 | passa | 5174: a faixa "Dados de exemplo" no topo das cinco telas |
| 4 | passa | `tests/test_ajuda.py` (17 chaves, iguais às de `RouteKey`, pela API) e `test_each_showcase_help_says_what_it_shows_and_that_nothing_works` |
| 5 | passa | `test_no_network_and_no_browser_storage` e a rede no navegador |
| 6 | passa | `test_the_data_cites_only_the_allowed_sectors_and_example_addresses` |
| 7 | passa | gestor do Jurídico: "Do seu setor" com os três itens; `ana@` (Financeiro) com os três do Financeiro; `valter.guedes@` (RH, 5174) só "Sistema de RH"; administrador sem a seção |
| 8 | passa | "ferias" dá "1 encontrado", "CONTRATO" dá "3 encontrados", "   " mantém as seções |
| 9 | passa | "Skills" + "Inativos": só "Calcular prazo de contrato", "1 encontrado" |
| 10 | passa | "10 encontrados" e "Ver por seção" volta |
| 11 | passa | vazio com ícone, "Nenhum item encontrado" e "Limpar a busca", que zera busca e filtros; "Adicionar" para o administrador, "Quem cadastra é o administrador." para gestor e colaborador |
| 12 | passa | skill e servidor com todos os campos, "Liberada"/"Não liberada", "pede confirmação" e a frase do segredo; ver achado 4 |
| 13 | passa | `?item=s2` abre o detalhe; `?item=zz` abre sem detalhe; ver achado 2 |
| 14 | passa | gestor e colaborador: sem "Adicionar", sem rodapé de "Ativar"/"Desativar", sem chave de liberar |
| 15 | **falha num caso** | achado 1 |
| 16 | passa | campos dos dois formulários; autenticação com as três opções; segredo numa lista de nomes |
| 17 | passa | `test_no_password_field`; nenhum `input[type=password]` na gaveta |
| 18 | passa | três ferramentas `viagens_*` e o aviso; nenhuma requisição |
| 19 | passa | vazio e só espaços: "Informe o nome." no campo, nada entra |
| 20 | passa | item no começo, ativo, "Todos os setores", aviso de que nada foi gravado; "Mostrar tudo" dá "11 encontrados" |
| 21 | passa | desativar "Sistema de RH": entra em "Inativos", sai de "Ativos", a gaveta mostra "Inativo" e o botão vira "Ativar"; liberar `rh_pedir_ferias` muda a etiqueta |
| 22 | passa | dois itens cadastrados e o RH inativo sobrevivem à ida a "API do switch" e à volta ("12 encontrados"); ao recarregar, "10 encontrados" e o RH ativo |
| 23 | passa | três passos e a frase da reserva |
| 24 | passa | três cartões com situação, gasto contra limite e percentual na escala, nota e contagem de itens |
| 25 | passa | `#/assistentes?item=juridico`, trilha, quatro abas com o conteúdo pedido |
| 26 | passa | "Repositório de contratos" abre `#/catalogo?item=m4` com a gaveta dele |
| 27 | passa | trilha, "Voltar para a lista", voltar do navegador e `?item=xx` mostram a lista |
| 28 | passa | nenhum `form`, `input` ou `textarea` em "Assistentes por setor" |
| 29 | passa | 3, 2 e 1, contados por `contarChaves` |
| 30 | passa | os três sistemas com os campos pedidos |
| 31 | passa | bloco ao lado em 1440 e abaixo em 390; só o primeiro "Funciona hoje" |
| 32 | passa | três seções numeradas; "Não aparece aqui. Fica com o time de tecnologia."; nenhum caractere de chave |
| 33 | passa | guia começa recolhido e abre com o texto |
| 34 a 37 | passam | quatro cartões, três passos, tabela com as cinco colunas e cinco turnos sem nome nem texto, detalhe com três seções |
| 38 | passa | `test_channels_name_no_third_party_tool_and_take_no_file`; nenhum envio de arquivo na tela |
| 39 a 44 | passam | cinco abas, abre em "Visão geral"; "US$ 0,00" em destaque; "Ver tudo" leva à aba; camadas 250, 120 e 20; Jurídico 85% com alerta e RH 70% sem; três rotas; "Exportar o mês" mostra a mensagem e não baixa nada; "24 meses" |
| 45 | passa | os seis documentos citados descrevem as cinco vitrines; a busca por "Skills corporativas", "MCP corporativo" e "Em breve" só acha o histórico do CHANGELOG (seção de 08/12), a tela de modelos e a entrada |
| 46 | passa | nenhum documento dá a tag como movida; `test_docs_tag.py` passa; ver a nota do fechamento |
| 47 | passa | sem rolagem horizontal nas duas larguras e nos dois temas; tabelas rolam dentro do cartão; ver achado 3 |
| 48 | passa | teclado, como acima |
| 49 | passa | dinheiro sempre por `usd()`, números por `inteiro()`/`decimal()` |

### Cada regra e o teste dela

Mutante aplicado na cópia descartável; "cai" quer dizer que `node --test tests/web/*.mjs` falhou com ele.

| Critério | Mutante | Resultado |
| --- | --- | --- |
| 7 | o administrador também ganha "Do seu setor" | cai |
| 7 | "Da empresa" até cinco | cai |
| 7 | "Mais usados" com três | cai |
| 7 | empate de "Mais usados" pela ordem inversa | cai |
| 8 | busca sem tirar acento | cai |
| 8 | busca só com espaços desfaz as seções | cai |
| 19 | nome só com espaços aceito | cai |
| 20 | item salvo no fim da lista | cai |
| 20 | item salvo inativo | cai |
| 21 | "Ativar"/"Desativar" não muda a situação | cai |
| 24, 42 (AD-057) | faixa alta só acima de 80% | cai |
| 42 | alerta só acima de 80% | cai |

Regras que a suíte não alcança, conferidas só no navegador:

- **Critério 14**, quem vê "Adicionar", "Ativar"/"Desativar" e a chave de liberar: a regra está no componente (`admin && …` em `Catalogo.tsx:54, 205, 223, 308`), não na door 1. Se o teste de `admin` fosse trocado, nenhum teste cairia. O `CLAUDE.md` pede regra que muda resultado numa camada que o teste alcança; a door 1 do plano lista "buscar, filtrar, contar, separar em seções, salvar, ativar", não o perfil, então não é desvio do plano, mas é o ponto mais frágil da tela.
- **Critérios 1 e 2**, o menu e o cabeçalho comum: sem teste; um item fora de ordem ou a frase trocada passaria.
- **Critério 5**: o teste procura `fetch(` e o import direto de `@/api`, `./api` ou `../api` nos arquivos da vitrine. Um componente importado de fora da vitrine que chame a API passaria (hoje só o `Ajuda`, que é a ajuda de toda tela e está no plano).
- **Critério 6**: a regex de segredo pega só os nomes `senha`, `password`, `secret`, `segredo`, `token`, `chave`, `apiKey` e `api_key` seguidos de valor; `apiToken: "x"` ou `valorDoSegredo: "x"` passariam.
- **Critério 15** (achado 1) e o histórico do detalhe (achado 2): estado de tela, sem teste.
