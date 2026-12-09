# Revisão: vitrine

**Revisado:** os commits depois de `679098f`: `d16fcf6` (S1, pontos 1 a 8) e `bacd07b` (a linha **Review:**). Nada sem commit.
**Revisor:** subagente novo do Opus 5.5, que não escreveu o código (AD-004). Lidos: `request.md` (a única especificação, sem `plan.md`), o diff inteiro, `web/src/components/motion.tsx`, `web/src/theme/accents.ts`, `web/src/theme/antd-theme.ts` e o Gate do `DESIGN.md`.
**Veredito:** aprovado, sem bloqueador. Os oito pontos de "O que tem de ser verdade" passam. Duas observações baixas, nenhuma pede correção.

## O que foi rodado

- `python -m pytest`: 633 passando. `data/switch.db` conferido só por `stat`, igual antes e depois (86016 bytes, mtime 1796688913). O arquivo não foi aberto.
- `npx tsc -b` (sem erro) e `npm run build` (sem erro; o aviso de chunk acima de 500 kB já existia) em `web/`.
- `grep` dos nomes da origem no diff `679098f..HEAD`: nada. `git diff --name-only 679098f..HEAD -- switch tests data`: vazio.
- `grep` de hex e `rgb(` em `Skills.tsx` e `Mcp.tsx`: nada.
- Browser pelo MCP `playwright`, com o `create_app` real servindo `web/dist` na porta 8098, `SWITCH_DEMO=1`, senha sintética, banco descartável e gateway falso de texto fixo, o lançador no scratchpad da sessão. Nenhum stub de resposta foi preciso: a tela não chama a API. O banco real, o Compose e a porta 8000 não foram tocados; nenhum modelo foi chamado. O servidor foi parado e `.playwright-mcp/` foi apagada no fim.

## Capturas

Não há: o pedido veio sem captura (`request.md:3`). A tela foi medida contra a seção Design, os oito pontos e o Gate.

## O pedido, frase a frase

O pedido em `request.md` era para a sessão do Fable (pedido e decisões, sem código); o que ele pedia daquela sessão está em `679098f`, fora deste diff. Para o build, valem o PRD:46 citado no pedido e as decisões 1 a 8.

| Pedido ou decisão | Como está |
| --- | --- |
| PRD:46, "dois itens de menu, 'Skills corporativas' e 'MCP corporativo', abrem telas estáticas marcadas 'Em breve' ... não fazem nada" | Atendido. Os dois itens abrem `#/skills` e `#/mcp`, cada um com a etiqueta "Em breve", nenhum elemento interativo em `main` e nenhum pedido a `/api/`. |
| PRD:88-89, skill e MCP no chat ficam fora | Atendido. Nenhum arquivo do `switch` muda; o fecho de cada tela diz que hoje não existe. |
| Decisão 1, os três perfis | Atendido. Ana (colaborador), Helena (gestor) e administrador veem os dois itens. |
| Decisão 2, no fim, depois de "Como funciona", Skills antes de MCP, sem divisor | Atendido. Menu do colaborador: Início, Chat, Uso, Registros, Como funciona, Skills corporativas, MCP corporativo; gestor e administrador na mesma lógica. |
| Decisão 3, duas páginas | Atendido. `Skills.tsx` e `Mcp.tsx`; a composição comum (`Vitrine`) é exportada de `Skills.tsx`, sem quinto arquivo (ver O1). |
| Decisão 4, frase + três exemplos + "hoje não faz" | Atendido. |
| Decisão 5, `ToolOutlined` e `ApiOutlined` | Atendido. Ícones `tool` e `api` no menu dos três perfis. |
| Decisão 6, sem pytest | Atendido como decidido (ver "Regras e testes"). |
| Decisão 7, caminho curto com quatro arquivos | Atendido. O diff de código é só os quatro arquivos. |
| Decisão 8, frases copiadas, sem reescrita | Atendido. O `innerText` de `main` nos três perfis bate palavra por palavra com "Frases da tela" (abertura, título dos exemplos, três exemplos, fecho), nas duas telas. |

## Os oito pontos

1. **Passa.** Três perfis, ordem e ícones conferidos no browser (`.ant-menu-item` e `aria-label` dos ícones: `tool`, `api`).
2. **Passa.** `#/skills` e `#/mcp`; h2 igual ao rótulo ("Skills corporativas", "MCP corporativo"); um `.ant-tag` "Em breve"; frases idênticas.
3. **Passa.** Em `main`: 0 elementos `a, button, input, textarea, select, [tabindex], [role=button], [role=link]`; 0 `.ant-card-hoverable`; cursor dos três cartões `auto`. Pedidos a `/api/` ao clicar em cada item, nos três perfis: nenhum. Na recarga de `#/skills`, só `GET /api/sessao`, que é do app.
4. **Passa.** Tela de abertura: Ana e Helena em `#/inicio`, administrador em `#/indicadores`. `ORDER` só ganhou `skills` e `mcp` no fim; os itens antigos ficaram na mesma ordem.
5. **Passa.** As frases não trazem data, não dizem que skill ou MCP funcionam, e a frase de segurança não aparece.
6. **Passa.** `switch/`, `tests/` e `data/` fora do diff; código só em `Skills.tsx`, `Mcp.tsx`, `routes.tsx` e `Shell.tsx`. Os outros dois arquivos do diff são `request.md` e `STATE.md`.
7. **Passa.** 633 no pytest, `tsc -b` e `build` sem erro.
8. **Passa, com o que segue.** Usado: entrar com os três perfis; clicar nos dois itens; ir a "Como funciona" e voltar pelo histórico (volta a `#/skills`, item selecionado certo) e avançar; mudar o endereço para `#/mcp` (abre, seleciona o item, sem `/api/`); recarregar em `#/skills` (abre de novo). 1440 px no escuro e 390 px no claro, com captura de cada um olhada; o modo trocado pelo botão do cabeçalho e as cores medidas nos dois. Em 390: um cartão por linha (x=16, largura 358), `scrollWidth` 390, e o item "MCP corporativo" abre pelo "Abrir menu". Teclado: foco no item "Skills corporativas", seta para baixo e Enter abrem `#/mcp`, com contorno sólido amarelo de 2,4 px no item focado.

## Design e Gate

- **Elemento focal.** Título h2 com a etiqueta ao lado. Etiqueta medida: fundo `rgb(255, 214, 10)` e texto `rgb(17, 17, 17)` no claro e no escuro, como pede a seção Design. O amarelo não aparece como texto sobre fundo claro.
- **Cor.** Só `token`, e o `tint(token.colorPrimary, 0.18)` do círculo do ícone, que já existe em `Indicadores.tsx:124`. Texto do ícone: `rgb(20, 20, 20)` no claro e `rgb(244, 244, 242)` no escuro sobre o amarelo a 18%; contraste folgado nos dois. Nenhum azul padrão.
- **Estados.** A tela não chama a API, então não há carregando, vazio nem erro de dado, como o `request.md:89` registra. Quebra ao desenhar cai no `BlockBoundary` que já envolvia todas as páginas (`Shell.tsx:232`).
- **Motion.** Só o `Reveal` existente nos cartões e a transição de rota do `Shell`. Nada do antd foi reanimado. Movimento reduzido: o código usa `revealReduced` (só opacidade) quando `useReducedMotion()` é verdadeiro (`motion.tsx:17-24`). No browser, com `prefers-reduced-motion: reduce` emulado, o cartão terminou em `transform: none`; a medição no meio da animação não separou os dois modos (os dois já estavam em `none` aos 150 ms), então o caminho reduzido está lido, não medido.
- **Ícones dos exemplos.** `FileTextOutlined`, `ReconciliationOutlined`, `MailOutlined`, `CalendarOutlined`, `ShoppingCartOutlined`, `CustomerServiceOutlined`: todos de `@ant-design/icons`, nenhum é marca.
- **Títulos.** h2 da página, h3 dos exemplos, como a seção Design pede.

## Regras e testes

A especificação nomeia uma regra que decide resultado: quem vê os dois itens (decisão 1). Pela decisão 6 do autor, ela não tem teste no pytest e fica coberta pelo uso no browser. Consequência, lida no código: se `perfis` de `skills` ou `mcp` em `routes.tsx` perdesse um perfil, nenhum teste falharia (o pytest não alcança o `web/`, e o `web/` não tem executor de teste). O mesmo vale para uma entrada esquecida em `PAGES`: o tipo é `Partial<Record<RouteKey, ...>>` e o `Shell` chama `PAGES[page]?.(pessoa)`, então o `tsc -b` passaria e a tela sairia em branco. Hoje as duas coisas estão certas, conferidas no browser nos três perfis. Não é achado: é a decisão 6 dita em termos do que ela deixa sem rede.

As frases (decisão 8) também não têm teste; foram conferidas no browser contra o `request.md`, palavra por palavra.

## Observações

- **O1 (baixa).** `Mcp.tsx` importa `Vitrine` de `@/pages/Skills`. O build seguiu o ponto 6 (um quinto arquivo pedia pergunta ao autor) e citou o precedente de `Modelos.tsx` importar `BlockError` de `Uso.tsx`. Funciona e está dentro do pedido; o custo é que a página MCP depende da página Skills, e o corte de 12/12 (`request.md:115`) teria de tirar as duas juntas, como o próprio texto já prevê. Recomendação: deixar como está.
- **O2 (baixa).** O item 65 do `STATE.md` diz que, com movimento reduzido, o `Reveal` "anima só a opacidade (transform `none`)" e que, sem a preferência, "sobe com `translateY`". Nesta revisão o código confirma isso, mas a medição no browser não distinguiu os dois modos (ver Design e Gate). Não muda nada na tela; fica registrado que esta revisão não reproduziu essa medição.

## Sem verificar

- Leitor de tela real (só a árvore de acessibilidade do Playwright).
- 390 px no escuro e 1440 px no claro por captura (as cores dos dois modos foram medidas em 1440; o 390 foi olhado só no claro).
- O caminho de movimento reduzido no meio da animação (ver O2).
