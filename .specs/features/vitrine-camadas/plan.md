# Vitrine em camadas

**Approved**: 2026-12-13 - user: "sim às duas, plano aprovado"
**Settled mid-build:** none
**Build:** S1 em 13/12/2026, na branch `vitrine-camadas`. A suíte tinha, antes da S1, uma falha que não é desta rodada: `tests/test_docs_tag.py::test_the_changelog_opens_with_v1_without_a_date_and_lists_this_round` pede `## v1.0` sem data, e o commit da tag (`c79970b`) datou o CHANGELOG. O critério 46 pede esse arquivo passando; a S7 o resolve pela AD-080, sem mudar o teste: a tag vai sair de `c79970b` para um commit novo, então a seção volta a abrir com `## v1.0`, sem data, e a data entra no commit que for tagueado. A ajuda (i) das cinco vitrines não aparece no navegador durante o build: as portas 8000 e 8001 servem a imagem antiga, sem as chaves novas em `AJUDA`; o `tests/test_ajuda.py` cobre o texto, e o (i) se confere no fechamento, depois da reconstrução. Fatias commitadas: S1 `a928e74`, S2 `4bafa96`, S3 `4b9c03c`, S4 `21e2aca`, S5 `0ae7547`, S6 `5785406`, S7 no commit seguinte; cada uma com a suíte (só a falha do `test_docs_tag` até a S7, que a fecha: 1139 passam), o `tsc -b` e o build passando, e a tela usada no navegador pelo servidor de desenvolvimento do `web/` nas portas 5175 (API 8000) e 5174 (API 8001), em 1440 e 390 px, claro e escuro.
**Review:** sent at 8eb04f5
**Fix pass:** done - achado 1: o guia "O que é?" do formulário do catálogo passa a ser controlado e volta fechado a cada formulário (`Catalogo.tsx`); achado 2: fechar o detalhe do catálogo troca a entrada do histórico em vez de empilhar uma nova (`window.location.replace`), e o voltar depois de fechar não reabre a gaveta; achado 3: o valor em dólar da tabela de cobrança não quebra linha em 390 px (`Gestao.tsx`). Usados no navegador na 5175. Achado 4 não mudou: "Um arquivo: planilha" é o valor do item de exemplo s1; a skill nova cadastrada com "Arquivo" não diz o tipo do arquivo, e "Um arquivo" é o que se sabe dela. O autor decidiu em 14/12/2026: fica como está. A contradição entre a AD-080 (data no commit tagueado) e `tests/test_docs_tag.py` (`## v1.0` sem data) é decisão do autor antes de mover a tag.

## Ordem

Esta rodada é só o plano (AD-004). O build é de outra sessão, numa branch, fatia por fatia, e tem hora para parar: 14/12/2026 às 18h, tudo ou nada (AD-089). A seção `## Prazo e corte` diz como o `main` fica e a que horas cada fatia tem de estar commitada.

## Problem

O menu tem hoje dois itens, "Skills corporativas" e "MCP corporativo", sob o grupo "Catálogo". Cada um abre uma tela estática com a marca "Em breve" (`web/src/pages/Skills.tsx`, `web/src/pages/Mcp.tsx`). Quem assiste à demonstração lê que o produto vai crescer e não vê para onde: não há sistema usando o switch, assistente de setor, catálogo, canal nem orçamento para olhar. O PRD decidiu em 13/12/2026 trocar essas duas telas por cinco vitrines e fixou o conteúdo de cada uma, mas a forma de quatro delas não estava desenhada, e o primeiro desenho saiu diferente do que o autor reconhece: "me parece que estamos indo para um caminho diferente". A evidência que a fonte dá é essa frase e o prazo: a vitrine entra inteira até 14/12/2026 às 18h ou não entra.

Quando isto entra, a pessoa dos três perfis abre, nos dois produtos, cinco telas sob "Para onde o produto cresce" e lê em cada uma, com dados de exemplo, o que o produto faria ali. No catálogo ela procura, filtra e abre um item, e o administrador cadastra um item que some ao recarregar. Nada daquilo chega ao chat, é gravado ou sai da máquina.

## Shape

Reusa a casca (`Shell`), o menu por perfil de `routes.tsx`, a faixa do produto de exemplo (`FaixaExemplo`), a ajuda por tela (`Ajuda`, com o texto de `AJUDA` em `switch/jornada.py`) e o tema; não cria rota no `switch`, tabela nem chamada. As regras que mudam o que a pessoa vê no catálogo (buscar, filtrar, contar, separar em seções, salvar, ativar) moram numa função pura em TypeScript, sem import, que o `python -m pytest` executa pelo `node --test` (door 1).

1. hash `#/<chave>` ou `#/<chave>?item=<id>` -> `routes.tsx` (exists) - reconhece as cinco chaves novas e deixa de reconhecer `skills` e `mcp`; entrega a chave e o item (door 2, door 3)
2. `Shell` (exists) - desenha o grupo "Para onde o produto cresce" com os cinco itens para os três perfis e escolhe a página
3. `vitrine/dados` (new) - os itens e números fixos das cinco telas, só com os setores que o PRD permite
4. `vitrine/catalogo` (door 1) - função pura: recebe os itens, a busca, os filtros, o setor e o perfil da pessoa; devolve a lista, a contagem e as seções; e as funções que salvam, ativam e liberam ferramenta devolvendo uma lista nova
5. `vitrine/estado` (new) - guarda em memória, acima das páginas, a lista do catálogo da visita; some ao recarregar
6. páginas `ApiSwitch`, `Assistentes`, `Catalogo`, `Canais`, `Gestao` (new) - desenham; a de assistentes manda para `#/catalogo?item=<id>`
7. out: a tela. Nada persiste e nada sai: nenhum módulo da vitrine importa o cliente da API nem usa `fetch` ou armazenamento do navegador

```mermaid
flowchart LR
    R["1. routes.tsx (exists)"] --> S["2. Shell (exists)"]
    S --> PA["6. ApiSwitch (new)"]
    S --> PB["6. Assistentes (new)"]
    S --> PC["6. Catalogo (new)"]
    S --> PD["6. Canais (new)"]
    S --> PE["6. Gestao (new)"]
    D["3. vitrine/dados (new)"] --> E["5. vitrine/estado (new)"]
    E --> C["4. vitrine/catalogo (door 1)"]
    C --> PC
    D --> PA
    D --> PB
    D --> PD
    D --> PE
    PB -->|"1. #/catalogo?item=id (door 3)"| R
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | "Catálogo" era o nome do grupo de menu com duas telas "Em breve"; passa a ser a tela "Skills e MCP". O grupo de menu passa a se chamar "Para onde o produto cresce". Quem lê o grupo hoje: `routes.tsx` (`CATALOGO`, `MENU`) e `Shell.tsx` (`PAGES`) |
| stored data | nothing to migrate - a vitrine não lê nem grava banco |
| readers | `switch/jornada.py` (`AJUDA`: saem `skills` e `mcp`, entram as cinco chaves); `tests/test_ajuda.py` (o total de chaves vai de 14 a 17); os documentos da S7 |

Data: none - os dados são constantes do front, e o que o administrador cadastra vive só na memória da página.

```mermaid
stateDiagram-v2
    [*] --> Fixo : página carregada (5 skills e 5 servidores)
    Fixo --> Alterado : administrador salva, ativa, desativa ou libera ferramenta
    Alterado --> Alterado : outra alteração, ou navegar entre telas
    Alterado --> Fixo : página recarregada
```

## Surface

None - nothing consumed outside. Nenhuma rota do `switch` nasce ou muda de assinatura; `GET /api/como-funciona` continua igual e só passa a trazer o texto de ajuda das cinco chaves novas.

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Regra de tela testada pelo `pytest` por meio do `node --test` | `web/src/vitrine/catalogo.ts` sem nenhum `import`; `tests/web/catalogo.test.mjs` com `import { ... } from "../../web/src/vitrine/catalogo.ts"` e `node:test`; `tests/test_vitrine_catalogo.py` roda `subprocess.run(["node", "--test", "tests/web/catalogo.test.mjs"])` e afirma `returncode == 0`; `.github/workflows/tests.yml` ganha `actions/setup-node@v4` com `node-version: "24"`. Sem `node` no caminho o teste falha dizendo qual versão instalar; não pula | `vitest`: dependência e executor novos na véspera do prazo. Rota no `switch`: a AD-088 proíbe. `pytest` lendo o texto do `.ts`: não executa a regra |
| 2. Chaves de rota das cinco telas | `"api-switch" \| "assistentes" \| "catalogo" \| "canais" \| "gestao"` em `RouteKey`, e as mesmas chaves em `AJUDA`; saem `"skills"` e `"mcp"` | Manter `skills` e `mcp` e somar três: o PRD junta skills e servidores numa tela só |
| 3. Item aberto pelo endereço | `#/<chave>?item=<id>` em `catalogo`, `assistentes`, `api-switch` e `canais`; um leitor só, ao lado do `readHash`, que hoje corta o `?` | Estado local da página: o botão de voltar do navegador não voltaria do detalhe para a lista, e o link do assistente não teria para onde apontar |

- Nothing else in this change is hard to reverse

## Criteria

O catálogo fixo, os setores e os números de exemplo estão em `## Dados fixos`. Frase entre aspas é a que a tela mostra.

### S1: A pessoa abre o grupo novo no menu e usa o catálogo "Skills e MCP" em leitura (P1)

Os três perfis veem as cinco telas no menu, e o catálogo busca, filtra, conta, separa em seções e abre o detalhe.

**Acceptance Criteria**

1. The system SHALL mostrar no menu lateral, para administrador, gestor e colaborador, nos dois produtos, o grupo "Para onde o produto cresce" com cinco itens nesta ordem: "API do switch", "Assistentes por setor", "Skills e MCP", "Canais", "Gestão da plataforma"; e SHALL NOT mostrar "Skills corporativas", "MCP corporativo" nem o grupo "Catálogo".
2. The system SHALL mostrar, em cada uma das cinco telas, a etiqueta "Dados de exemplo" ao lado do título e a frase "O chat ainda não usa nada desta tela. Nada aqui é gravado e nada sai da máquina."
3. WHILE o produto é o de dados de exemplo the system SHALL manter nas cinco telas a faixa que ele já mostra nas outras.
4. The system SHALL ter em `AJUDA` exatamente as 17 chaves de `RouteKey`, e o texto de ajuda de cada vitrine SHALL dizer o que a tela mostra e que nada ali funciona.
5. The system SHALL NOT, em nenhum arquivo de `web/src/vitrine/` nem nas cinco páginas, importar o cliente da API nem usar `fetch(`, `XMLHttpRequest`, `WebSocket`, `localStorage`, `sessionStorage`, `indexedDB` ou `document.cookie`.
   - um teste lê esses arquivos e falha se achar qualquer um dos termos
6. The system SHALL citar nos dados da vitrine só os setores "Financeiro", "Jurídico", "RH" e "Todos os setores", só endereços terminados em `.example`, e nenhum valor de chave, token ou senha.
   - um teste lê `vitrine/dados` e falha com "Comercial", "Operações", um endereço fora de `.example` ou um campo de segredo com valor
7. WHEN a pessoa abre "Skills e MCP" sem busca e com os filtros em "Todos" e "Todas as situações" THEN the system SHALL mostrar as seções "Do seu setor", "Da empresa" e "Mais usados", cada uma com o botão "Mostrar tudo".
   - "Do seu setor": os itens cujo setor dono é o da pessoa; o administrador não tem setor e não vê a seção
   - "Da empresa": os outros itens, até seis, na ordem do catálogo
   - "Mais usados": os quatro itens com mais pessoas no mês de exemplo, do maior para o menor; empate pela ordem do catálogo
   - gestor do Jurídico → "Do seu setor" traz "Resumir contrato no padrão do setor", "Calcular prazo de contrato" e "Repositório de contratos"; colaborador do RH → só "Sistema de RH"
8. WHEN a pessoa digita na busca THEN the system SHALL mostrar, numa lista só e sem seções, os itens cujo nome ou descrição contém o texto, sem diferenciar maiúscula nem acento, e a contagem "N encontrados" ("1 encontrado" quando for um).
   - "ferias" → "Sistema de RH" (a descrição diz "férias"); "CONTRATO" → os três itens de contrato; "   " → conta como busca vazia
9. WHEN a pessoa escolhe o tipo ("Todos", "Servidores MCP", "Skills") ou a situação ("Todas as situações", "Ativos", "Inativos") THEN the system SHALL mostrar numa lista só os itens que atendem ao tipo, à situação e à busca ao mesmo tempo, com a contagem.
   - "Skills" + "Inativos" → só "Calcular prazo de contrato", "1 encontrado"
10. WHEN a pessoa clica em "Mostrar tudo" THEN the system SHALL mostrar os dez itens numa lista só com "10 encontrados" e o botão "Ver por seção", que volta às seções.
11. IF nada atende à busca e aos filtros THEN the system SHALL mostrar o vazio com ícone, "Nenhum item encontrado" e o botão "Limpar a busca", que apaga a busca e volta os filtros; o administrador vê também "Adicionar", e os outros leem "Quem cadastra é o administrador."
12. WHEN a pessoa clica num item THEN the system SHALL abrir o detalhe dele e pôr o endereço em `#/catalogo?item=<id>`.
    - skill: quando e para que usar, os parâmetros e a entrega ("Texto" ou "Um arquivo: planilha")
    - servidor: o prefixo das ferramentas, o endereço fictício, o tempo limite, o tipo de autenticação e as ferramentas, cada uma "Liberada" ou "Não liberada"; a que grava traz "pede confirmação"
    - no lugar do segredo: "O segredo fica com o time de tecnologia e não aparece na tela."
13. WHEN o endereço é `#/catalogo?item=<id>` THEN the system SHALL abrir o catálogo com o detalhe desse item; IF o id não existe na lista da visita THEN the system SHALL abrir o catálogo sem detalhe.
14. WHILE a pessoa é gestor ou colaborador the system SHALL NOT mostrar "Adicionar", "Ativar", "Desativar" nem o controle de liberar ferramenta.

### S2: O administrador cadastra no catálogo e nada é gravado (P1)

O administrador adiciona uma skill ou um servidor, testa, salva, ativa e desativa; tudo vale até recarregar.

**Acceptance Criteria**

15. WHEN o administrador clica em "Adicionar" THEN the system SHALL pedir a escolha entre "Skill" e "Servidor MCP" e abrir o formulário escolhido com o guia "O que é?" recolhido.
16. The system SHALL mostrar no formulário de skill o nome, "Quando e para que usar", os parâmetros (um por linha) e a entrega ("Texto" ou "Arquivo"); e no de servidor o nome com o prefixo que ele gera, o endereço, o tempo limite em segundos, o tipo de autenticação ("Sem autenticação", "Token", "Cabeçalho próprio") e o segredo, escolhido pelo nome numa lista fixa.
17. The system SHALL NOT ter, em nenhum formulário da vitrine, campo de tipo senha nem campo em que se digite valor de segredo.
    - um teste lê as páginas e falha com `Input.Password` ou `type="password"`
18. WHEN o administrador clica em "Testar e descobrir ferramentas" THEN the system SHALL mostrar a lista fixa de três ferramentas com o aviso "Resultado de exemplo. Nenhuma conexão foi feita." sem fazer requisição alguma.
19. IF o administrador clica em "Salvar" com o nome vazio ou só com espaços THEN the system SHALL NOT pôr item na lista e SHALL mostrar "Informe o nome." no campo.
20. WHEN o administrador clica em "Salvar" com nome THEN the system SHALL pôr o item no começo da lista, ativo, com o setor "Todos os setores", e mostrar o aviso "Nada foi gravado. O item fica na lista só até a página ser recarregada."
    - o item novo entra na busca, nos filtros e na contagem: depois de salvar um servidor, "Mostrar tudo" mostra "11 encontrados"
21. WHEN o administrador clica em "Desativar" ou "Ativar" no detalhe de um item, ou muda a liberação de uma ferramenta THEN the system SHALL mostrar a situação nova no item, na lista e nos filtros.
    - desativar "Sistema de RH" → o filtro "Inativos" passa a trazê-lo e "Ativos" deixa de trazer
22. WHILE a página não é recarregada the system SHALL manter o que o administrador cadastrou ao sair do catálogo e voltar pelo menu; WHEN a página é recarregada THEN the system SHALL voltar às cinco skills e aos cinco servidores fixos.

### S3: A pessoa lê os assistentes por setor e chega ao catálogo por eles (P1)

**Acceptance Criteria**

23. The system SHALL mostrar em "Assistentes por setor" o bloco "O caminho de uma pergunta" com três passos numerados, "A regra fixa do switch decide antes", "O assistente do setor é escolhido" e "A resposta mostra quem respondeu", e a frase "Assistente de reserva. Sem assistente para a pergunta, responde a rota simples ou a forte de hoje."
24. The system SHALL mostrar três cartões, do Jurídico, do RH e do Financeiro, cada um com nome, descrição, "Ativo" ou "Inativo", o gasto do mês contra o limite em dólar com a barra na escala do limite (AD-057), a nota de exemplo e quantas skills e servidores ele usaria.
25. WHEN a pessoa clica num cartão THEN the system SHALL abrir o detalhe em página própria, em `#/assistentes?item=<id>`, com a trilha "Assistentes por setor / <nome>" e quatro abas: "Básico" (descrição, setor, situação, nota), "Instruções" (o resumo das instruções e a frase de que a regra da rota não é escrita ali), "Skills e MCP" (os itens que ele usaria) e "Limite" (gasto, limite, percentual e como funcionaria).
26. WHEN a pessoa clica numa skill ou num servidor na aba "Skills e MCP" THEN the system SHALL abrir "Skills e MCP" com o detalhe desse item.
27. WHEN a pessoa clica na trilha, em "Voltar para a lista" ou no voltar do navegador THEN the system SHALL mostrar a lista; IF o id do endereço não existe THEN the system SHALL mostrar a lista.
28. The system SHALL NOT mostrar em "Assistentes por setor" formulário, botão de criar ou de editar, nem campo para escrever regra de rota.

### S4: A pessoa lê os sistemas que usariam o switch (P1)

**Acceptance Criteria**

29. The system SHALL mostrar em "API do switch" três cartões de número, "Sistemas", "Chaves ativas" e "Chaves revogadas", contados da lista de sistemas (3, 2 e 1).
30. The system SHALL mostrar os três sistemas, cada um com nome, setor dono, uso de exemplo contra o limite do mês em tokens, o percentual na escala do limite, "Chave ativa" ou "Chave revogada" e o dia em que a chave foi emitida.
31. The system SHALL mostrar ao lado dos sistemas, e abaixo deles em tela estreita, o bloco "O que a proteção poderia cobrir" com cinco tipos de dado: só "CPF e CNPJ formatados" marcado "Funciona hoje", os outros "Não coberto", e a frase "Cada tipo novo mudaria a frase de segurança, que é aprovada à parte."
32. WHEN a pessoa clica num sistema THEN the system SHALL abrir o detalhe em página própria, em `#/api-switch?item=<id>`, com a trilha e três seções numeradas: "Sistema", "Chave" e "Limite e uso do mês"; a seção "Chave" SHALL mostrar a situação, o dia da emissão e "Não aparece aqui. Fica com o time de tecnologia.", e nenhum caractere de chave.
33. WHEN a pessoa abre o guia "Como funcionaria?" THEN the system SHALL mostrar o texto que explica a chave, a regra, o limite e o registro; ele começa recolhido.

### S5: A pessoa lê os canais (P1)

**Acceptance Criteria**

34. The system SHALL mostrar em "Canais" quatro cartões: "Chat dentro da intranet", "Chat na ferramenta de mensagens", "Áudio" e "Imagem", cada um com uma linha que diz como a pergunta chegaria.
35. The system SHALL mostrar o bloco "Áudio e imagem: antes da regra" com três passos numerados: chega o áudio ou a imagem, vira texto na máquina, a regra do CPF e do CNPJ decide a rota.
36. The system SHALL mostrar a tabela "A origem de cada turno no registro" com as colunas "Quando", "Setor", "Origem", "Rota" e "Tokens" e cinco turnos de exemplo, sem nome de pessoa e sem texto de conversa.
37. WHEN a pessoa clica num canal THEN the system SHALL abrir o detalhe em página própria, em `#/canais?item=<id>`, com a trilha e três seções numeradas: "Como a pessoa entra", "O que passa pela regra" e "O que fica no registro".
38. The system SHALL NOT oferecer em "Canais" chat sem login, nome de ferramenta de mensagens de terceiros nem envio de arquivo.

### S6: A pessoa lê a gestão da plataforma (P1)

**Acceptance Criteria**

39. The system SHALL mostrar em "Gestão da plataforma" cinco abas: "Visão geral", "Orçamento", "Cobrança por setor", "Saúde por rota" e "Registro"; a tela abre em "Visão geral".
40. The system SHALL mostrar em "Visão geral" quatro cartões de número, com "Custo do roteamento", "US$ 0,00" e "por regra, é zero" em destaque, e o resumo da cobrança por setor com "Ver tudo", que abre a aba "Cobrança por setor".
41. The system SHALL mostrar em "Orçamento" as três camadas, "Setor", "Assistente" e "Pessoa", com um valor de exemplo em cada uma, em que o da pessoa não passa do do assistente e o do assistente não passa do do setor.
42. The system SHALL mostrar em "Cobrança por setor" os três setores com custo do mês, orçamento e percentual na escala do limite; o setor com 80% ou mais SHALL trazer "Alerta: passou de 80%".
    - Jurídico, US$ 212,00 de US$ 250,00 → 85%, com alerta; RH, 70%, sem alerta
43. The system SHALL mostrar em "Saúde por rota" as três rotas, "de número", "simples" e "forte", com turnos, percentual respondido e tempo médio de exemplo.
44. WHEN a pessoa clica em "Exportar o mês" na aba "Registro" THEN the system SHALL mostrar "Exemplo. Nenhum arquivo foi gerado." e não baixar arquivo; a aba SHALL mostrar o prazo de guarda de exemplo, "24 meses".

### S7: Os documentos deixam de citar as duas telas "Em breve" (P1)

**Acceptance Criteria**

45. The system SHALL descrever as cinco vitrines, com dados de exemplo, onde `docs/03-sistema.md`, `docs/02-contrato-de-sucesso.md`, `docs/glossario-e-decisoes.md`, `docs/proposta-slm-por-setor.md`, `docs/visao-plataforma.md` e a seção v1.0 do `CHANGELOG.md` hoje citam "Skills corporativas", "MCP corporativo" ou o catálogo "Em breve".
46. The system SHALL NOT dar a tag `v1.0` como movida em nenhum documento antes de ela ser movida (AD-080), e `tests/test_docs_tag.py` SHALL passar.

### Valem para as cinco telas, em toda fatia

47. The system SHALL caber em 1440 px e em 390 px de largura, em claro e em escuro, sem rolagem horizontal da página; tabela larga rola dentro do próprio cartão.
48. WHEN a pessoa usa só o teclado THEN the system SHALL deixar alcançar e abrir cada cartão, aba, filtro e botão, com o foco visível.
49. The system SHALL mostrar valores em dinheiro só em dólar, no formato "US$ 0,00", e números com o separador do pt-BR.

## Dados fixos

Catálogo, na ordem em que aparece. "Pessoas" é o uso de exemplo no mês.

| Id | Tipo | Nome | Setor dono | Pessoas | Situação |
| --- | --- | --- | --- | --- | --- |
| `s1` | skill | Resumir contrato no padrão do setor | Jurídico | 14 | ativo |
| `s2` | skill | Relatório mensal no modelo da empresa (entrega uma planilha) | Financeiro | 22 | ativo |
| `s3` | skill | Revisar e-mail para cliente | Todos os setores | 31 | ativo |
| `s4` | skill | Buscar política interna | Todos os setores | 40 | ativo |
| `s5` | skill | Calcular prazo de contrato | Jurídico | 9 | inativo |
| `m1` | servidor | Sistema de RH (`rh_`: saldo de férias, benefícios, pedir férias com "pede confirmação") | RH | 36 | ativo |
| `m2` | servidor | Sistema de compras (`compras_`: buscar pedido, situação do pedido) | Financeiro | 18 | ativo |
| `m3` | servidor | Suporte de TI (`suporte_`: consultar chamado, abrir chamado com "pede confirmação") | Todos os setores | 40 | ativo |
| `m4` | servidor | Repositório de contratos (`contratos_`: buscar contrato) | Jurídico | 11 | ativo |
| `m5` | servidor | Contas a pagar (`financeiro_`, sem ferramenta liberada) | Financeiro | 0 | inativo |

Sistemas: "Portal do colaborador" (RH, 1.240.000 de 2.000.000 tokens, chave ativa, 03/11/2026), "Gestão de contratos" (Jurídico, 1.290.000 de 1.500.000, ativa, 18/10/2026), "Fechamento contábil" (Financeiro, 310.000 de 1.000.000, revogada, 02/09/2026).

Assistentes: do Jurídico (US$ 78,00 de US$ 120,00, nota 4,6, ativo; `s1`, `s4`, `m4`), do RH (US$ 41,00 de US$ 80,00, nota 4,2, ativo; `s4`, `m1`), do Financeiro (US$ 0,00 de US$ 100,00, nota 3,9, inativo; `s2`, `m5`).

Tipos de dado da proteção: "CPF e CNPJ formatados", "CPF e CNPJ sem pontuação", "Dados bancários", "Dados de saúde", "Nome com endereço".

Cobrança por setor: Financeiro US$ 96,00 de US$ 200,00; Jurídico US$ 212,00 de US$ 250,00; RH US$ 104,60 de US$ 150,00. Os demais números de exemplo (turnos, saúde por rota, camadas do orçamento) são os do rascunho local das quatro telas.

## Design

A organização das quatro telas segue a da plataforma interna que o autor indicou em 13/12/2026: cabeçalho com título e uma linha de explicação, cartões de número com pastilha de ícone, lista em cartões, detalhe em página própria com trilha e seções numeradas ou abas, guia recolhido "Como funcionaria?" e abas no topo da tela de acompanhamento. De lá vem só a organização. Cor, fonte, raio, texto e ícone são os deste projeto (`DESIGN.md`, AD-087). O catálogo segue o rascunho que o autor já aprovou, com o detalhe e o formulário em gaveta.

| Tela | Elemento focal (o que se lê em dois segundos) | Estados |
| --- | --- | --- |
| Skills e MCP | A busca no alto e a seção "Do seu setor" | seções; lista filtrada com contagem; vazio com ícone e "Limpar a busca"; detalhe; formulário; aviso depois de salvar |
| API do switch | O cartão "Sistemas" com o 3, amarelo no escuro e com o maior número no claro | lista; detalhe; guia recolhido e aberto |
| Assistentes por setor | "O caminho de uma pergunta" em três passos | lista; detalhe com quatro abas |
| Canais | Os quatro cartões de canal | lista; detalhe |
| Gestão da plataforma | "Custo do roteamento US$ 0,00", amarelo no escuro e com o maior número no claro | cinco abas |

Não há carregando nem erro nestas telas: nenhuma faz chamada, e os dados chegam junto com o código. O vazio existe só no catálogo. O bloco de erro por tela continua o da casca (`BlockBoundary`).

Padrões do showcase a compor (copiar o padrão, nunca importar):

- Grupo com título na lateral e indicador do item ativo: `showcase/src/components/AppSidebar.tsx:78-99` e `:46-57`
- Cabeçalho de tela: `showcase/src/components/PageHeader.tsx:5-30`
- Busca, contagem, seletores e vazio: `showcase/src/pages/media-parts/SearchHero.tsx:47-57`, `showcase/src/pages/MediaLibrary.tsx:200-255`; a função pura de filtro em `showcase/src/pages/media-parts/search.ts:63-71`
- Cartão de número com pastilha de ícone: `showcase/src/components/StatCard.tsx:17-74`
- Gaveta com `Descriptions` e formulário em gaveta: `showcase/src/pages/Logs.tsx:344-388`, `showcase/src/pages/Items.tsx:234-377`
- "Testar" simulado e chave por linha: `showcase/src/pages/Integrations.tsx:614-711`, `showcase/src/pages/Users.tsx:97-121`
- Passos numerados: `showcase/src/pages/Pipeline.tsx:247-253`
- Guia recolhido: `showcase/src/components/FilterPanel.tsx:31-77`
- Barra de limite: `web/src/components/BarraUso.tsx:56`

Motion: a entrada da tela pelo `usePageVariants` e a entrada dos cartões pelo `Reveal` (`web/src/components/motion.tsx`), como nas outras telas; o indicador do menu já existe. Nada novo: gaveta, abas, guia recolhido e aviso animam pelo antd. `prefers-reduced-motion` já é respeitado por esses dois.

## Out of scope

| Excluded | Why |
| --- | --- |
| Assistente que monta recursos por conversa, com plano para aprovar | Está na plataforma de referência e não no PRD. Fica anotado para depois da banca |
| Formulário de criação de assistente, regra de rota em texto, modelo de decisão do roteador | PRD, Out: a regra que muda a rota continua fixa e testada |
| Chave pessoal ou de fornecedor, cadastro de fornecedor de modelo | PRD, Out: furaria o limite, o orçamento e o registro; bastam três modelos |
| Base de conhecimento, código escrito pela pessoa, saída estruturada, seleção em massa | PRD, Out: fora do conteúdo aprovado em 13/12/2026 |
| Chat sem login | PRD, Out: sem pessoa identificada não há limite, registro nem responsável |
| Compartilhar a conta com níveis de permissão | PRD, Out: os perfis são três e fixos |
| Painel com gráficos de execução e custo por dia dentro da vitrine | O produto já tem "Uso" e "Indicadores" medidos; número de exemplo em gráfico ao lado deles confunde |
| Rota nova no `switch`, tabela, chamada externa, armazenamento no navegador | AD-088 |
| Valor em real nas vitrines | A cotação é do produto medido; exemplo fica em dólar fixo |
| `docs/06-case.md` e o PDF da entrega | Não citam as duas telas (conferido por busca) |
| Trocar o detalhe do catálogo de gaveta para página | O rascunho do catálogo já foi aprovado com gaveta |
| Reconstruir imagens, recriar contêineres, mover a tag | São atos do fechamento, cada um com o sim do autor (AD-089), depois da revisão |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Organização das quatro telas | A da plataforma de referência, com a identidade deste projeto | user: "até mesmo mantendo o layout" da plataforma de referência. A AD-087 já deixava entrar a organização de tela de terceiros, e só ela | y |
| Aparência das quatro telas | A do rascunho local refeito em 13/12/2026 (lista em cartões, detalhe em página com trilha, abas em "Gestão") | O pedido manda mostrar o rascunho antes de aprovar. Pergunta: "A aparência das quatro telas é a do rascunho novo?" user: "sim às duas" (AD-090) | y |
| Como o `main` fica durante o build | O build fica na branch `vitrine-camadas` e só entra no `main` pronto | Pergunta: "O build fica numa branch `vitrine-camadas` e só entra no `main` quando estiver pronto?" user: "sim às duas" (AD-093) | y |
| Itens do catálogo fora dos setores do PRD | "Revisar e-mail para cliente" vai para "Todos os setores"; "Calcular prazo de entrega" vira "Calcular prazo de contrato", do Jurídico; "Sistema de vendas" vira "Sistema de compras", do Financeiro | O rascunho aprovado usa "Comercial" e "Operações", que o PRD não permite na vitrine; "rota" de entrega confundiria com a rota do switch | n |
| "Mostrar tudo" | Mostra os dez itens numa lista só, com a contagem, e "Ver por seção" volta | É o que o rascunho aprovado faz; o botão de voltar é acréscimo, para a pessoa não ficar presa | n |
| Seções com filtro de tipo | Qualquer filtro ou busca desfaz as seções | PRD, Journey: "Sem busca nem filtro, as seções". No rascunho o filtro de tipo mantinha as seções | n |
| Cartões de número em "API do switch" e "Gestão", tipos de dado da proteção, formatos de áudio e imagem | Os do rascunho local | O PRD lista os blocos, não cada número. São exemplo e não prometem nada que o PRD não diga | n |
| "Gestão da plataforma" sem página de detalhe | Cinco abas, sem detalhe | A AD-088 fala em "lista e detalhe" para as quatro; nesta, o conteúdo do PRD é de acompanhamento e cabe em abas | n |
| Moeda | Dólar fixo, "US$" | PRD: o custo aparece em dólar; o real depende da cotação informada, que é do produto medido | n |
| Endereço antigo `#/skills` ou `#/mcp` | Cai na tela inicial da pessoa, como qualquer chave desconhecida hoje | Comportamento que já existe em `readHash`; ninguém guarda esse endereço | n |
| Ajuda das cinco telas | Cada vitrine tem o botão de ajuda como as outras telas; o texto vem de `AJUDA` | `tests/test_ajuda.py` exige um texto por chave de rota. É a única linha que muda em `switch/` | n |
| Uso no navegador durante o build | Pelo servidor de desenvolvimento do `web/`, apontado para a API de cada produto, só lendo. As portas 8000 e 8001 com a imagem nova ficam para o fechamento | Recriar contêiner pede um sim (AD-089); o proxy do Vite hoje aponta para a 8000 | n |
| CI | O `tests.yml` ganha o Node 24 | O teste novo roda `node`; não dá para conferir a versão do executor do GitHub neste ambiente. Confere-se no primeiro push | n |

**Open questions:** none - all resolved or logged above.

## Prazo e corte

**Como o `main` fica (AD-093).** O build inteiro numa branch `vitrine-camadas`, com um commit por fatia. O `main` fica como está até a vitrine estar pronta, e então recebe a branch por avanço direto (fast-forward), com o sim do autor. Às 18h de 14/12/2026 sem a vitrine pronta, o `main` não tem o que desfazer: continuam as duas telas "Em breve", a tag fica em `c79970b`, e o PRD passa a vitrine para Out com o motivo (AD-089). Enviar a branch ao remoto, como cópia de segurança, pede um sim. A alternativa, commitar direto no `main`, deixa meio trabalho no ramo que a banca clona e exige reverter sete commits às 18h.

**Ordem e horário, em 14/12/2026.** O catálogo vem primeiro porque é a única tela com regra, formulário e porta nova; as três telas de leitura vêm depois, da maior para a menor.

| Até | Commitado |
| --- | --- |
| 10h30 | S1: menu, cinco rotas, cabeçalho comum, catálogo em leitura, `AJUDA`, door 1 a 3 |
| 12h00 | S2: cadastro do administrador |
| 13h00 | S3: assistentes e o link para o catálogo |
| 13h45 | S4: API do switch |
| 14h30 | S5: canais |
| 15h15 | S6: gestão |
| 15h45 | S7: documentos |
| 16h30 | revisão por subagente novo |
| 17h15 | passe de correção, suíte, `tsc -b` e build |
| 18h00 | com o sim do autor a cada ato: `main` avança, imagens reconstruídas (as atuais ficam marcadas `v1.0-sem-vitrine` para voltar rápido), contêineres recriados, cinco telas usadas nas portas 8000 e 8001 em claro e escuro, tag movida |

**Ponto de parada.** Se às 15h45 a S6 não estiver commitada com os testes passando, a vitrine não entra: o que falta (documentos, revisão, correção, imagens e uso nas duas portas) não cabe no que sobra.

**Arquivos que citam as duas telas de hoje e mudam junto (item 120, letra a).**

- `web/src/routes.tsx` (`RouteKey`, `routes.skills`, `routes.mcp`, o grupo `CATALOGO`, `MENU`), `web/src/components/Shell.tsx` (os dois imports e `PAGES`), `web/src/pages/Skills.tsx` e `web/src/pages/Mcp.tsx` (saem)
- `switch/jornada.py` (`AJUDA["skills"]` e `AJUDA["mcp"]` saem; entram cinco)
- `tests/test_ajuda.py` (o total de chaves, de 14 para 17): o único teste existente que muda, e muda com a afirmação que ele prova
- `.github/workflows/tests.yml` (Node para o door 1)
- `docs/03-sistema.md`, `docs/02-contrato-de-sucesso.md`, `docs/glossario-e-decisoes.md`, `docs/proposta-slm-por-setor.md`, `docs/visao-plataforma.md`, `CHANGELOG.md` (seção v1.0)
- Não mudam: `docs/06-case.md` (não cita), `README.md` (não cita), `docs/Checklist de finalização` (a frase é genérica e continua verdadeira)

## Differences from the source

None - the product matches the source. A fonte é o PRD ("Vitrine", "Dados de exemplo", regra de corte, Out e Journey). Os dois rascunhos e a plataforma de referência dão organização de tela e não são fonte.

## Sources

- `.prd/chat-corporativo-com-switch.md`, In ("Vitrine", "Dados de exemplo"), regra de corte, Out e Journey da vitrine, em 13/12/2026 - binding - o conteúdo de cada tela, quem vê o quê e o corte
- `.specs/STATE.md`, AD-087, AD-088, AD-089, AD-040, AD-057, AD-080 - binding - forma e lugar, conteúdo e comportamento, prazo, commit e push, escala do limite, tag
- Rascunho do catálogo, local e fora do git, aprovado pelo autor antes desta rodada - non-binding - user: "É referência de organização, não fonte: a fonte é o PRD" - a composição de "Skills e MCP"
- Rascunho das quatro telas, local e fora do git, refeito em 13/12/2026 e conferido no navegador em claro e escuro - non-binding - user: "até mesmo mantendo o layout" - a composição das outras quatro telas; o caminho dos dois rascunhos está nas instruções só da máquina
- Plataforma interna indicada pelo autor, lida em 13/12/2026 só em tela, sem criar nem salvar nada - non-binding - user: "eu vejo muita coisa que vale a pena trazer como vitrine para nos" - a organização de tela; nenhum nome, texto, endereço, logotipo ou captura de lá entra no repositório

Componentes e props, com onde foram confirmados. `A` é `web/node_modules/antd/es` (antd 6.7.0 instalado no front; o showcase declara a mesma versão):

| Componente | Props usadas | Confirmado em |
| --- | --- | --- |
| `Menu` | `items` com `type: "group"`; tokens `darkGroupTitleColor`, `groupTitleFontSize` | `A/menu/menu.d.ts:70`, `A/menu/interface.d.ts:28`, `A/menu/style/index.d.ts:31,294`; `showcase/src/components/AppSidebar.tsx:78-99` |
| `Drawer` | `open`, `size`, `destroyOnHidden`, `onClose`, `title`, `extra`, `footer` | `A/drawer/Drawer.d.ts:17,19,26`, `A/drawer/DrawerPanel.d.ts:46-48,61`; em uso em `web/src/components/CastDrawer.tsx:44` |
| `Tabs` | `items` (item com `icon`), `activeKey`, `onChange` | em uso em `web/src/components/Shell.tsx` (abas por grupo); `icon` do item em `web/node_modules/@rc-component/tabs/lib/interface.d.ts:19` (conferido na S3) |
| `Breadcrumb` | `items` | `A/breadcrumb/Breadcrumb.d.ts:58` (conferido na S1, em 13/12/2026) |
| `Input.Search`, `Input.TextArea` | `variant`, `allowClear`, `onChange` | `A/input/Input.d.ts:70`, `A/input/index.d.ts:17-18` |
| `Segmented` | `options`, `block` | `A/segmented/index.d.ts:37,39`; em uso em `web/src/components/IndicadoresNoTempo.tsx:78` |
| `Select` | `options`, `popupMatchSelectWidth` | `A/select/index.d.ts:102`; em uso em `web/src/components/Mes.tsx:14` |
| `Dropdown` | `menu` | `A/dropdown/dropdown.d.ts:34` |
| `Steps` | `items` (item com `title` e `content`), `current`, `orientation`, `titlePlacement` | `A/steps/index.d.ts:43,48,72,75,89,91` (`direction` e `description` estão marcados como antigos) |
| `Descriptions` | `items`, `column`, `size`, `bordered` | `A/descriptions/index.d.ts:42,46,53,66`; em uso em `web/src/pages/MeuPerfil.tsx:76` |
| `Progress` | `percent`, `format`, `strokeColor`, `railColor`, `showInfo`, `size` | `A/progress/progress.d.ts:54-72`; em uso em `web/src/components/BarraUso.tsx:56` |
| `Statistic` | `title`, `value`, `styles` | `A/statistic/Statistic.d.ts:33,36,40` (`valueStyle` é antigo) |
| `Collapse` | `items`, `ghost` | `A/collapse/Collapse.d.ts:24,45`; em uso em `web/src/pages/Inicio.tsx:152` |
| `Form` | `layout`, `form`, `requiredMark` | `A/form/Form.d.ts:44,49,54`; em uso em `web/src/pages/Entrada.tsx:74` |
| `Form.Item` | `htmlFor`, `validateStatus`, `help` | `A/form/FormItemLabel.d.ts:11`, `A/form/FormItem/index.d.ts:30` (conferido na S2) |
| `Grid.useBreakpoint` | `md` | `A/grid/index.d.ts:3` (conferido na S3) |
| `InputNumber` | `suffix` | `A/input-number/index.d.ts:60` (`addonAfter` é antigo) |
| `Switch` | `checked`, `onChange`, `disabled` | `A/switch/index.d.ts:28,40,44` |
| `Empty` | `image`, `description`, filhos | `A/empty/index.d.ts:28-30`; em uso em `web/src/components/IndicadoresNoTempo.tsx:95` |
| `Alert` | `title`, `description`, `type`, `showIcon`, `action` | `A/alert/Alert.d.ts:31,48,54,65,80` (`message` é antigo) |
| `Tag` | `variant`, `icon` | `A/tag/index.d.ts:30,36` |
| `Table` | `columns`, `dataSource`, `pagination`, `size`, `scroll` | `A/table/InternalTable.d.ts:47-52`; em uso em `web/src/pages/Limites.tsx:473` |
| `Card` | `hoverable`, `styles`, `variant` | `A/card/Card.d.ts:50,66,67` |
| `Rate` | `value`, `disabled`, `allowHalf` | `A/rate/index.d.ts:6` estende `web/node_modules/@rc-component/rate/lib/Rate.d.ts:3-4` (conferido na S1, em 13/12/2026) |
| `App.useApp` | `message` | `A/app/index.d.ts:6`; em uso em `web/src/pages/Limites.tsx:356` |
| Ícones | `ApiOutlined`, `RobotOutlined`, `AppstoreOutlined`, `ShareAltOutlined`, `ControlOutlined`, `KeyOutlined`, `AudioOutlined`, `PictureOutlined`, `GlobalOutlined`, `CommentOutlined`, `SafetyCertificateOutlined` e os demais | conferidos em `@ant-design/icons` 6.3.4 instalado |

Verificado nesta rodada: o Node 24.16.0 da máquina executa `.ts` sem flag, e um `node --test` chamado pelo Python 3.12 devolveu código 0 num experimento fora do repositório. Lido e não rodado: a suíte, o `tsc -b` e o build do `web/`, porque esta rodada não toca código. Não verificável aqui: a versão do Node no executor do GitHub.
