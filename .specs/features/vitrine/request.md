# Pedido: a vitrine

Recebido em 08/12/2026, do autor, por escrito no chat. Nenhuma captura veio junto. Texto como chegou:

---

/tlc-spec-lean

Pedido e decisões da vitrine, a última da fila (AD-047), pelo caminho curto do spec-lean, sem plan.md. Rode no Fable 5.2, pela AD-004: este modelo fica só para o plano, e o build, a revisão e o passe de correção vão para o Opus 5.5. Se a sessão abriu em outro modelo, avise antes de começar. O main está em 320ec19, igual ao GitHub, com a árvore limpa. A tela de modelos está fechada (item 63 da "Próxima sessão").

Decisão do autor, em 08/12/2026: "vitrine sem plan.md, segue no Fable". Registre essa frase no item 63 do .specs/STATE.md, no lugar de "a decidir com o autor".

Leia antes: o .specs/STATE.md (AD-004, AD-040, AD-047 e os itens 58 e 63 da "Próxima sessão"), o CLAUDE.md, o PRD (.prd/chat-corporativo-com-switch.md: a vitrine na linha 46, a lista de telas na 31, a fila na 73, a regra de corte na 75 e o que está fora nas 88 e 89) e o SKILL.md da tlc-spec-lean, na parte do caminho curto, abaixo de "Artifacts". Use como modelo a tela de modelos (web/src/pages/Modelos.tsx, web/src/routes.tsx, web/src/components/Shell.tsx). Trabalhe do que está escrito, não da memória de outra sessão.

O que o PRD pede: "dois itens de menu, 'Skills corporativas' e 'MCP corporativo', abrem telas estáticas marcadas 'Em breve'. Mostram para onde o produto pode crescer e não fazem nada." Skill e MCP funcionando no chat ficam fora (PRD:88-89).

O que eu espero:
- O pedido entra primeiro, palavra por palavra, em .specs/features/vitrine/request.md.
- Levantamento no código antes de perguntar: quantos arquivos a vitrine toca (a página, ou uma página para as duas telas, routes.tsx e Shell.tsx), se precisa de algo no switch e qual padrão de tela estática o web/ já tem. O caminho curto só vale até cerca de três arquivos e sem porta de mão única. Se o levantamento passar disso, pare e me diga antes de seguir, com a sua recomendação: plan.md ou um corte.
- Cada decisão de produto vem para mim antes do build, cada uma com a sua recomendação e o motivo. Entre elas: quais perfis veem os dois itens; onde eles entram no menu; o que cada tela diz além de "Em breve" (as frases passam pela humanizer); se as duas telas são uma página com dois conteúdos ou duas páginas; o ícone de cada item (só de @ant-design/icons); e se a regra de quem vê o item precisa de teste no pytest ou fica coberta pelo uso no browser. Cada resposta vai para request.md, abaixo do pedido, no turno em que chegar.
- Tela segue o CLAUDE.md: o antd primeiro, sem hex solto, claro e escuro, foco visível, sem gráfico, o motion só onde o antd não anima. Não há carregando nem erro se a tela não chamar a API; diga isso no request.md. Anote ali os componentes e as props que a tela vai usar, conferidos nos tipos instalados de web/node_modules/antd.
- Prazo: o corte é 12/12/2026 (AD-047), e a vitrine é a primeira a sair se apertar.

Rode python -m pytest (eram 633; data/switch.db só por stat, antes e depois). Não toque em data/switch.db, no Compose nem na porta 8000. Nenhuma chamada a modelo. Nenhum código: só request.md e o STATE.md. Registre num item novo da "Próxima sessão" o que foi feito, o que foi rodado e o que fica aberto, e faça o commit e o push pela AD-040 (git status, procura dos nomes da origem no stage, mensagem em pt-BR passada pela humanizer).

Ao terminar, diga os próximos passos: o que depende de mim, o que vem em seguida e em qual modelo. O esperado é o build da vitrine numa sessão do Opus 5.5, depois a revisão num subagente novo e o passe de correção, também no Opus 5.5. Depois da fila vêm o "Uso de preparação" e a decisão do banco da demo (AD-047), perto da tag.

---

## Levantamento (08/12/2026, antes das perguntas)

Lido no código, não rodado no browser.

- **Arquivos.** O menu e a regra de quem vê cada item moram em `web/src/routes.tsx` (`RouteKey`, `routes`, `ORDER`, `menuFor`). O `web/src/components/Shell.tsx` liga a chave à página em `PAGES` (linha 45) e já recusa a rota fora do perfil e a tela que quebra ao desenhar (`BlockBoundary`). A vitrine toca esses dois e a página nova.
- **Switch.** Nada. O `switch` só devolve a tela de abertura de cada perfil (`switch/inicio.py:5`, `pessoa.inicio`); o menu é do front. A vitrine não cria rota de API, não lê nem grava dado.
- **Tela estática.** O `web/` não tem nenhuma: todas as páginas chamam a API ("Como funciona" lê `GET /api/como-funciona`). O que se aproveita é o cabeçalho de página (`Typography.Title level={2}`, `Modelos.tsx:31`), o cartão com `Tag` em pílula (`Modelos.tsx:71-79`), a entrada ao rolar `Reveal` (`web/src/components/motion.tsx:22`) e o vazio com ícone (`Uso.tsx:162`).
- **Teste.** O `web/` não tem executor de teste (`package.json`: `dev`, `build`, `typecheck`, `preview`). O `tests/test_menu.py` é do menu do HTML da V1 (`switch/page.py`), não do front.
- **Portas de mão única.** Nenhuma: sem contrato de API, sem banco, sem dado. Duas chaves novas de rota no front (`#/skills`, `#/mcp`) saem com um revert.

## Decisões do autor (08/12/2026)

Cada uma foi perguntada com recomendação; a resposta está nas palavras da opção escolhida.

1. **Perfis.** "Os três perfis": administrador, gestor e colaborador veem os dois itens (PRD:126 diz "Pessoa abre").
2. **Lugar no menu.** "No fim, depois de "Como funciona"": Skills corporativas primeiro, MCP corporativo depois, como itens comuns, sem divisor. A tela de abertura de nenhum perfil muda.
3. **Uma página ou duas.** "Duas páginas". A recomendação era uma página com duas rotas. Consequência: quatro arquivos (`web/src/pages/Skills.tsx`, `web/src/pages/Mcp.tsx`, `routes.tsx`, `Shell.tsx`), um a mais que o "cerca de três" do caminho curto. Ver a decisão 7.
4. **Conteúdo.** "Frase + três exemplos + "hoje não faz"": título, etiqueta "Em breve", uma frase do que seria, três exemplos fictícios sem botão e a frase de que hoje não existe.
5. **Ícones.** "ToolOutlined e ApiOutlined": `ToolOutlined` em Skills corporativas, `ApiOutlined` em MCP corporativo.
6. **Teste.** "Uso no browser, sem pytest": a regra de quem vê o item fica em `routes.tsx`, como a de todo item de menu, e é conferida usando a tela com os três perfis.
7. **Caminho.** "Caminho curto com quatro arquivos": segue sem `plan.md`, com este arquivo como única especificação do build e do revisor. O motivo registrado na pergunta: não há porta de mão única e as duas páginas são estáticas.
8. **Frases.** "Aprovo as frases": o texto da seção "Frases da tela" abaixo está fechado. O build copia; não reescreve.

## Frases da tela

Passadas pela `humanizer` em 08/12/2026 e aprovadas pelo autor (decisão 8). Os exemplos são fictícios, como a empresa.

**Skills corporativas** (rótulo do menu e título da página), com a etiqueta "Em breve".

- Abertura: "Uma skill é uma instrução que a empresa escreve uma vez para o chat repetir uma tarefa sempre do mesmo jeito."
- Título dos exemplos: "Exemplos do que poderia existir aqui"
- Exemplos: "Resumir um contrato no padrão do setor"; "Montar o relatório mensal no modelo da empresa"; "Revisar um e-mail para cliente no tom da empresa".
- Fecho: "Hoje o chat não usa skill nenhuma. Esta tela mostra para onde o produto pode crescer."

**MCP corporativo** (rótulo do menu e título da página), com a etiqueta "Em breve".

- Abertura: "MCP é o padrão que liga o chat aos sistemas da empresa, para a resposta consultar o dado onde ele está."
- Título dos exemplos: "Exemplos do que poderia existir aqui"
- Exemplos: "Consultar o saldo de férias no sistema de RH"; "Buscar um pedido no sistema de vendas"; "Abrir um chamado no suporte de TI".
- Fecho: "Hoje o chat não se liga a sistema nenhum. Esta tela mostra para onde o produto pode crescer."

## O que tem de ser verdade

O revisor confere estes pontos; o build decide como chegar neles.

1. Os três perfis veem "Skills corporativas" e "MCP corporativo" no menu, nesta ordem, depois de "Como funciona", com `ToolOutlined` e `ApiOutlined`.
2. Cada item abre a sua tela (`#/skills`, `#/mcp`), com o título igual ao rótulo do menu, a etiqueta "Em breve" e as frases da seção acima, palavra por palavra.
3. Nada na tela age: sem botão, link, campo ou cartão clicável, e nenhum pedido à API ao abrir (a aba de rede não mostra chamada nova a `/api/`).
4. A tela de abertura de cada perfil continua a mesma (`homeFor`), e a ordem dos itens que já existem não muda.
5. Nenhuma das duas telas promete data, nem diz que skill ou MCP funcionam no chat (PRD:88-89). A frase de segurança não é repetida ali (AD-047).
6. `switch/`, `tests/` e `data/` ficam fora do diff. O diff é `web/src/pages/Skills.tsx`, `web/src/pages/Mcp.tsx`, `web/src/routes.tsx` e `web/src/components/Shell.tsx`. Um quinto arquivo (um componente comum às duas páginas) pede uma pergunta ao autor antes.
7. `python -m pytest` segue em 633 passando, e `npx tsc -b` e `npm run build` passam em `web/`.
8. A tela foi usada no browser antes de a fatia fechar: entrar com um colaborador, um gestor e o administrador, clicar nos dois itens, ir e voltar para outra tela, abrir `#/skills` e `#/mcp` pelo endereço, em 1440 e 390 px, no claro e no escuro, pelo teclado e com movimento reduzido.

## Design

- **Elemento focal.** O título com a etiqueta "Em breve" ao lado: é o que se lê em dois segundos. A etiqueta é amarela preenchida com texto preto (`token.colorPrimary` de fundo e `token.colorTextLightSolid` no texto, como a etiqueta focal de `Modelos.tsx:69`), nos dois modos. O amarelo não entra como texto sobre fundo claro.
- **Composição.** Título de página como `Modelos.tsx:31`; a frase de abertura em `Typography.Paragraph`; os três exemplos em três cartões lado a lado (`Row`/`Col` como `Modelos.tsx:44-46`, um por linha em 390 px), cada um com um ícone de `@ant-design/icons` e a frase do exemplo; o fecho em texto secundário abaixo. Os cartões não são `hoverable` e não têm cursor de clique, porque não fazem nada.
- **Motion.** Só o `Reveal` de `web/src/components/motion.tsx:22` na entrada dos cartões, que já respeita `prefers-reduced-motion`, e a transição de rota que o `Shell.tsx` já faz. Nada novo, e nada do antd é reanimado.
- **Estados.** A tela não chama a API: não há carregando, vazio nem erro de dado, e por isso não há `Skeleton` nem `BlockError`. Se a tela quebrar ao desenhar, o `BlockBoundary` do `Shell.tsx:230` já mostra o erro no lugar dela. A rota fora do perfil não se aplica: os três perfis veem os dois itens.
- **Foco e teclado.** A tela não tem elemento interativo. O foco visível que conta é o dos dois itens novos no menu, igual ao dos outros. Os títulos seguem a ordem h2 (página), h3 (exemplos).
- **Claro e escuro.** Cores só por `theme.useToken()` e `@/theme/`. Nenhum hex no componente, nenhum azul padrão do antd, nenhum logotipo ou marca de terceiros (inclusive nos ícones dos exemplos).
- **Sem gráfico.** Não há dado.

## Sources

antd 6.7.0 e `@ant-design/icons` 6.3.4, conferidos em `web/node_modules` em 08/12/2026.

| Componente | Props | Onde foi confirmado |
| --- | --- | --- |
| `Typography.Title` | `level` | `antd/es/typography/Title.d.ts:5`; uso em `Modelos.tsx:31` |
| `Typography.Text` / `Paragraph` | `type`, `strong` | `antd/es/typography/Base/index.d.ts:88,96` |
| `Tag` | `variant` (`filled`), `icon`, `style` | `antd/es/tag/index.d.ts:30,36`; uso em `Modelos.tsx:77` |
| `Card` | `styles.body`, `style` | `antd/es/card/Card.d.ts:30,66`; uso em `Modelos.tsx:71-74` |
| `Flex` | `vertical`, `gap`, `wrap`, `align` | `antd/es/flex/interface.d.ts:8-14` |
| `Row` | `gutter` | `antd/es/grid/row.d.ts:12` |
| `Col` | `xs`, `lg` | uso em `Modelos.tsx:46`, que passa no `tsc -b`; `span` em `antd/es/grid/col.d.ts:16` |
| `theme.useToken` | `colorPrimary`, `colorTextLightSolid`, `colorTextSecondary` | uso em `Modelos.tsx:63-69` |
| `ToolOutlined`, `ApiOutlined` | ícones do menu | `@ant-design/icons/es/icons/ToolOutlined.d.ts`, `ApiOutlined.d.ts` |
| `Reveal` | `index`, `style` | `web/src/components/motion.tsx:22` |

Os ícones dos seis exemplos ficam com o build, desde que existam em `@ant-design/icons/es/icons/` e não sejam marca de ninguém. Prop que não está nesta tabela se confere nos tipos instalados antes de usar.

## Prazo

O corte é 12/12/2026 (AD-047), e a vitrine é a primeira da fila a sair (PRD:73). Ela ocupa uma sessão de build, uma de revisão e, se houver achado, um passe de correção, todas no Opus 5.5. Se em 12/12 as duas telas não estiverem funcionando para os três perfis, as duas chaves saem de `routes.tsx` e de `PAGES`, as páginas saem, e a vitrine vai para Out no PRD com o motivo.

**Review:** sent at d16fcf6

**Fix pass:** done - no changes needed (decisão do autor, 08/12/2026: "O1 e O2 ficam, fecha o Fix pass sem mudanças")
