# Chat corporativo com switch

Decisões já tomadas para este repositório. O método de construir uma feature é o `tlc-spec-lean`. Este arquivo não repete o método.

## Precedência

1. `.prd/chat-corporativo-com-switch.md` — o que o produto é. Onde outro documento divergir, vale o PRD. Skill, MCP e segunda chamada ficam fora.
2. `.specs/STATE.md` — decisão tomada no meio do caminho que a feature seguinte tem de seguir.
3. Este arquivo — base, GitHub e o que está instalado.
4. `tlc-spec-lean` — como a feature é planejada, fatiada, commitada e revisada.

A interface está aberta desde 02/12/2026. As telas são deste projeto. A regra das rotas, do limite, do registro e da frase de segurança não se reabre.

## O que o spec-lean conduz

Spec-lean conduz: um plano a partir do PRD, fatias verticais, uma revisão no fim. Spec-driven entra quando a feature não cabe nesse plano e nessas fatias.

Plano aprovado por escrito, fatia vertical, commit da fatia, um revisor que não escreveu o código, um passe de correção. O revisor é um subagente novo (Agent tool). Os arquivos da rodada são `request.md`, `plan.md`, `review.md` e `.specs/STATE.md`. O chat não substitui esses arquivos.

Uma mudança de até três arquivos, sem porta sem volta, pode pular o `plan.md`. O revisor ainda roda.

`git push`, pull request, merge, deploy e escrita em dado de produção só com um sim explícito para aquele ato. Plano aprovado autoriza editar e commitar localmente.

## Como trabalhar

- **Verificado ou inferido.** Dizer o que foi rodado e o que só foi lido. Nunca afirmar que funciona sem rodar, quando dá para rodar. Se não dá para verificar neste ambiente, dizer isso.
- **Mudança cirúrgica.** Cada linha alterada responde ao pedido. Não melhorar código, comentário ou formatação vizinha. Remover só o que a própria mudança deixou sem uso. Código morto ou problema alheio se relata no fim da resposta: não se apaga e não vira comentário no código.
- **Começo da sessão.** Ler `.specs/STATE.md` e os arquivos da rodada da feature antes de tocar no código. Trabalhar do que está escrito, não da memória de outra sessão.
- **Fim da sessão.** O que mudou de estado fica escrito no `plan.md`, no `review.md` ou no `STATE.md`. O que ficou quebrado ou sem verificar é nomeado lá, não só no chat.
- **Pouco contexto.** Não correr nem pular verificação. Parar num ponto em que os testes passam, registrar onde parou e passar adiante.

## Base

O `switch` é dono das três rotas, do limite, do uso e do registro. O gateway é o LiteLLM. O modelo da máquina sobe no Ollama. A interface nasce neste repositório.

Sem RAG. A demo roda na máquina local, no computador pessoal do autor. Não há máquina da empresa a precificar, nem preço de tabela para os 200 colaboradores. Sem `machine_monthly_usd`, a página de uso mostra "custo da máquina não incluído".

## O que fica e o que é refeito

Fica, já testado na V1: Docker Compose, o pacote `switch` em Python (rotas, limite, uso, registro, API), LiteLLM, Ollama, `data/` e `tests/`. Muda só o necessário para o front novo funcionar, com o teste junto.

É refeito do zero: o front-end. O HTML gerado em `switch/page.py` é da V1 e sai quando as telas novas cobrirem o que ele mostra, provadas no browser. Até lá ele continua de pé.

## Front-end

Stack: React + `antd` 6 + `motion` + `@ant-design/charts`, em TypeScript com Vite, numa pasta própria que consome a API do `switch`. Idioma pt-BR, `antd/es/locale/pt_BR`.

- **Componente vem do antd.** Nunca escrever à mão o que o antd oferece. Confirmar a API pelo MCP `antd` ou pela skill `antd-component-lookup` antes de usar uma prop.
- **Armadilha de versão.** O showcase declara `antd` `^6.7.0` e o MCP `antd` responde pela documentação do antd 6 (`@ant-design/cli@6.7.2`), não pela versão instalada no front. Uma prop só conta como confirmada nos tipos instalados do front (`node_modules/antd/es/<componente>/*.d.ts`), ou no showcase quando a versão do `antd` for a mesma. Prop só do v6 (`Masonry`, `Tag.CheckableTagGroup`, `Alert title`, `Drawer size`, `styles.container`) pede essa conferência. O `antd_changelog` do MCP não serve de prova de diferença entre versões.
- **Identidade própria.** A base é preto, amarelo e branco, tirada das imagens em `design-system/referencias/`. O claro segue a referência `12181e09…` (lateral preta, conteúdo branco). O escuro segue a `original-e2e8e565…` (grafite, cards amarelos em destaque). O amarelo é preenchimento com texto preto; como texto, só sobre fundo escuro. O resto da paleta, a fonte e as formas são livres, dentro do antd e do motion. Os tokens novos vão para um `DESIGN.md` e para o tema do showcase, que viram a fonte do `src/theme/` do front. Até lá, o design system de referência que está na máquina é só referência de estrutura e sai quando o tema novo estiver pronto; os caminhos e a skill dele estão no `CLAUDE.local.md`. Nunca hex solto no componente, nunca o azul padrão do antd, nunca logotipo ou marca de terceiros.
- **Ícones** só de `@ant-design/icons`. Sem emoji.
- **Gráficos** só com `@ant-design/charts`, tema por `showcase/src/theme/chart-theme.ts`.
- **Animação** com `motion` só onde o antd não anima (rota, entrada ao rolar, gesto). Não reanimar Modal, Drawer, Dropdown, Collapse ou message. Respeitar `prefers-reduced-motion`. Nunca importar `framer-motion`.
- **Ambição:** tela só com `Card` + `Table` está inacabada. Cada tela tem um elemento focal, estados de carregando, vazio e erro, hover e foco visíveis, claro e escuro. O carregando é um `Skeleton` no formato da tela. O vazio traz um ícone e o próximo passo. O erro é por bloco, não por página. O Gate da skill do design system de referência (`CLAUDE.local.md`) decide se a tela está pronta até o `DESIGN.md` trazer o seu.
- **Plano de tela.** O `plan.md` de uma feature com tela tem duas seções a mais. `## Design`: o elemento focal (o que se lê em dois segundos), os padrões do showcase compostos (arquivo:linha), o motion usado e os estados. `## Sources`: cada componente e prop usados, com onde foram confirmados (arquivo:linha do showcase, tipos instalados ou MCP `antd`). Componente ou prop sem confirmação ali não está pronto.

### impeccable

A skill `impeccable` cuida do visual: fonte (`typeset`), paleta (`colorize`), `DESIGN.md` (`document`/`extract`), crítica e polimento. Ela decide a aparência e não troca a stack: componente continua do antd, animação continua do `motion`.

- Se ela gerar um `PRODUCT.md`, ele não contradiz o PRD. Onde divergir, vale o PRD.
- Na primeira execução o launcher baixa o executável da versão 0.1.22 de `github.com/pbakaus/impeccable/releases`, conferido pelo checksum em `.claude/skills/impeccable/scripts/engine-checksums.txt`. No Windows sem `sh`, usar `impeccable.cmd`.
- O hook automático (`impeccable hooks on`) fica desligado. Só liga com um sim do usuário.

### Showcase e design system (referência)

`showcase/` e `design-system/` são material de referência de um projeto anterior do autor. Não são o produto e não entram no git: ficam só na máquina, listados no `.gitignore`, até o showcase ganhar a identidade própria (AD-021). Num clone sem essas pastas, a fonte do visual é o `DESIGN.md` e o MCP `antd`.

- Antes de desenhar uma tela, ler `showcase/INDEX.md` e abrir só o arquivo que ele indica. As armadilhas de antd 6, G2, locale e Form estão em `showcase/README.md`.
- Copiar o padrão, nunca importar de `showcase/`. Nunca copiar `showcase/src/data.ts` nem `showcase/src/mocks/`.
- Não instalar, buildar nem alterar `showcase/` numa tarefa do produto, exceto para abrir uma tela no browser e consultar. Trocar o visual do showcase para a identidade própria é uma tarefa à parte, com plano próprio (AD-021).

## MCP (ferramenta de desenvolvimento, não do produto)

`.mcp.json` liga quatro servidores, com versão fixa nos de npm:

- `antd`: documentação, props, tokens e demos do antd 6, local.
- `motion`: busca na documentação do Motion, plano grátis, remoto em `mcp.motion.dev`. Não mandar código com dado real na pergunta. A auditoria estática de MotionScore é paga e fica fora; a de runtime é `npx motionscore <url> --no-upload`.
- `playwright`: usar a tela no browser, local.
- `context7`: documentação atual de biblioteca, framework e CLI (React, Vite, LiteLLM, Ollama, pytest). O processo roda local, mas a consulta vai para o serviço do Context7. Não mandar código com dado real nem segredo na pergunta. Para antd e Motion, o MCP próprio vem primeiro.

A frase do PRD "Skill, MCP e segunda chamada ficam fora" é sobre o chat que o colaborador usa, não sobre estas ferramentas.

## GitHub

O remoto é GitHub. Branch, push, pull request e merge esperam um sim para aquele ato.

Havendo um pull request, a skill `the-judge` revisa o diff. Ela olha o PR. O revisor do spec-lean olha a feature contra o plano. Uma não substitui a outra.

Segredo não entra no repositório nem no chat. Nome de variável sim. Valor não.

## Testes

A regra que muda resultado mora numa camada que o teste alcança. O teste afirma o critério, não o que o código aconteceu de fazer. Tela se usa no browser, no tamanho da captura, antes de a fatia ficar pronta. Usar é clicar, digitar, enviar e navegar no app rodando: captura do primeiro paint não conta, e teste de unidade não substitui. Saída do Playwright (capturas, traces, relatórios) não entra no git.

Comando de teste: `python -m pytest` na raiz do repositório.

## Skills deste repositório

A skill entra quando a situação dela chega. Ninguém precisa nomeá-la. Só vale skill instalada neste repositório, em `.claude/skills/`.

| Situação | Skill |
| --- | --- |
| Feature a construir | `tlc-spec-lean` |
| A feature não cabe num plano e em fatias | `tlc-spec-driven` |
| O PRD precisa ser escrito ou alterado | `tlc-prd` |
| Frase que a pessoa vê na tela, texto que a banca lê, descrição de pull request, mensagem de commit ou comentário de revisão | `humanizer` |
| Pull request no GitHub | `the-judge` |
| O trabalho precisa de um diagrama | `diagram-design` |
| Paleta, fonte, `DESIGN.md`, crítica ou polimento visual | `impeccable` |
| Estrutura do tema e Gate da tela, até o `DESIGN.md` existir | a skill do design system de referência, nomeada no `CLAUDE.local.md` |
| Componente, prop ou demo do antd | `antd`, `antd-component-lookup` |
| Token ou `ConfigProvider` do antd | `antd-theme-customization` |
| Tela com animação, gesto ou transição | `motion` |
| Teste da tela no browser | `playwright-best-practices` |
| Acessibilidade da tela | `accessibility` |
| Performance de tela em React | `react-best-practices` |
| Decisão fraca, termo solto, ou fato fora do repositório | `the-fool`, `the-jury`, `grilling`, `grill-with-docs`, `research`, `domain-modeling` |

`humanizer` vale na frase da tela, no texto da banca, na descrição de pull request, na mensagem de commit e no comentário de revisão no PR, e não reescreve o PRD. Nesses três últimos ele é o último passo antes de o texto sair, também quando quem escreveu foi outra skill (`the-judge`), e nunca muda o sentido de uma decisão, de um critério ou de um número. Não vale para `request.md`, `plan.md`, `review.md` nem `STATE.md`, que seguem o formato do `tlc-spec-lean`. `the-fool` e `the-jury` entram numa decisão fraca, não como passo final de toda fatia.

## Configuração do Claude Code

- Subagentes: `.claude/agents/motion-reviewer.md`, para auditar animação em mais de um arquivo, e os quatro `impeccable-*.md`, que a skill `impeccable` chama.
- Regra por caminho: `.claude/rules/motion.md`, nos arquivos de tela e estilo.
- Servidores MCP: `.mcp.json` na raiz. O Claude Code pede aprovação na primeira sessão.
- Instruções só da máquina: `CLAUDE.local.md`, fora do git. Guarda o que depende do material de referência local.

## Repositório público

O projeto é independente. Nenhum arquivo versionado cita empresa, cliente, marca ou projeto de terceiros, nem traz logotipo, token de marca ou dado deles. O que foi reaproveitado de trabalho anterior entra como padrão técnico, sem o nome da origem. Antes de um commit, conferir o que vai entrar com `git status` e procurar esses nomes no que está no stage.
