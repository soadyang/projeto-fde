# Review: registro em tela própria

Revisão de `0d3c6bf..0199e23` (S1 em `10a4e9c`, S2 em `0199e23`) mais o que estava sem commit (só a linha `**Review:**` do `plan.md`). Revisor: subagente novo, modelo forte (AD-004). Nenhum código foi alterado nesta sessão.

## Verdict

**Não está pronta: um achado alto de tela, dois médios.** A regra e os testes estão certos e firmes; o que falha é a lista em 1440 px.

- A regra (`summary`, `empty`, porta 1 / AD-044) confere com o plano, e os 17 mutantes que apliquei em `present_registros` foram todos derrubados por `tests/test_registros_resumo.py`.
- A tela cumpre os critérios 7, 8, 10 a 17 e 19 a 23 no browser, nos três perfis, em 1440 e 390 px, claro e escuro (652 conferências minhas, nenhuma falhou).
- O critério 9 falha em 1440 px para o administrador e para o gestor: a etiqueta do tipo sai da coluna e fica por baixo da etiqueta da rota. Na linha do bloqueio lê-se "bloqueado por li" e, por cima, "Rota forte". As conferências do autor (154 + 252) leem o texto do DOM e não a geometria, por isso passaram.
- O Gate do `DESIGN.md` falha em "Interação" e "Contraste" num ponto: o número da página ativa some sob o ponteiro (amarelo sobre amarelo).

O passe de correção cabe em `web/src/pages/Registros.tsx` e num token do tema; não toca na regra das rotas, do limite, do registro nem da frase de segurança.

## Findings

### Alto

**A1. Em 1440 px a etiqueta do tipo cobre a coluna vizinha (administrador e gestor).**
`web/src/pages/Registros.tsx:172-184` (colunas sem `width`, só "Custo" com 200) e `:195` (`scroll.x` de 1100 ou 960).

- Medido no browser, administrador em 1440 px, claro e escuro: as oito colunas do meio ficam com 116 px cada; a tabela mede 1126 px num cartão de 1128, então o `scroll.x` de 1100 nunca entra. A etiqueta "bloqueado por limite" tem 145 px, "entrada recusada" 129 px, "anexo recusado" 121 px, "Rota de número" 122 px.
- Sobreposição medida (borda direita da etiqueta contra o início do conteúdo da célula seguinte): "bloqueado por limite" cobre 29 px de "Rota forte"; "entrada recusada" cobre 13 px do "—"; "Rota de número" encosta 6 px em "havia CPF na mensagem". Helena em 1440 px (colunas de 132 px): "bloqueado por limite" cobre 13 px de "Rota forte". Ana em 1440 px (154 px): sem sobreposição.
- O mesmo acontece em 1280, 1024 e 768 px para o administrador (colunas de 113 px).
- Efeito: na linha do bloqueio por limite, que é a que a banca vai olhar, o tipo não se lê. O critério 9 pede a lista com o tipo (`event_label`) de cada registro; o critério 18 pede a tela usada em 1440 px.
- Mesma causa, mesmo tamanho: o e-mail quebra no meio ("carla@empresa.fi / cticia"), o modelo quebra ("cheap- / gemini"), os tokens quebram ("300 + 200 = / 500") e o real ocupa duas ou três linhas. Cada linha de turno fica com cerca de 77 px, e 20 linhas passam de 1500 px de altura.
- Capturas: `shots/dbg2-admin-1440.png` (página 2) e `shots/admin-1440-light.png`, na pasta temporária citada em "Rodado".

### Médio

**M1. Em 390 px o custo quebra em quatro a seis linhas com espaço sobrando ao lado.**
`web/src/pages/Registros.tsx:174-181` (no celular a coluna "Custo" fica sem largura e sem `nowrap`).

- Medido com a Ana em 390 px: colunas "Quando" 95 px, "Tipo" 161 px, "Custo" 76 px. Entre a etiqueta "turno" (64 px) e o custo sobram 97 px vazios. O próprio valor em dólar parte em dois ("US$" / "0,000375"), e o bloco do custo mede de 94 a 135 px de altura; a linha de turno fica com 114 a 155 px, contra 39 px de uma recusa.
- O critério 17 passa pela letra (quando, tipo e custo aparecem sem gesto, sem rolagem lateral), mas o custo é o dado que a tela promete ao colaborador (PRD `:152`) e está difícil de ler. O autor anotou isto como limite conhecido (1). Recomendo corrigir no passe: há largura livre na própria tabela.
- Captura: `shots/extra-ana-390-light.png`.

**M2. O número da página ativa fica ilegível sob o ponteiro.**
Aparece em `web/src/pages/Registros.tsx:214-220` (primeira tabela paginada do `web/`); a origem é `web/src/theme/antd-theme.ts:167`, que define `itemActiveBg` e `itemActiveColor` e não define `itemActiveColorHover` (existe nos tipos instalados: `web/node_modules/antd/es/pagination/style/index.d.ts:38`).

- Medido: sem ponteiro, texto `rgb(17, 17, 17)` sobre `rgb(255, 214, 10)`. Com o ponteiro em cima, texto `rgb(255, 228, 51)` no claro e `rgb(232, 207, 48)` no escuro, sobre o mesmo amarelo. Depois de clicar no "2" o ponteiro continua ali e o número some (visível em `shots/dbg2-admin-1440.png`).
- Gate do `DESIGN.md`, itens "Interação" (hover visível em todo controle) e "Contraste" (texto 4,5:1). Também contraria a regra "amarelo como texto só sobre fundo escuro" (`CLAUDE.md`, Front-end).

### Pequeno

**P1. A seção `## Sources` do plano não lista tudo o que a tela usa.**
`.specs/features/registro-tela/plan.md:198-209`. Usados em `Registros.tsx` e fora da seção: `Table` `rowKey` (`:192`), paginação `current` e `onChange` (`:215`, `:218`), coluna `width` (`:179`), `Select` `id` e `style` (`:266-267`), `Skeleton.Input` `block` (`:292`), `Button` `loading` (`:398`), `Skeleton` `title.width`. A linha `**Build:**` cita parte deles como "Só lido", mas `rowKey`, `current` e `onChange` não aparecem em lugar nenhum. Conferi os três nos tipos instalados: `@rc-component/table/lib/Table.d.ts:51`, `@rc-component/pagination/lib/interface.d.ts:24` e `:53`. Na direção contrária, a seção cita props que a tela não usa (`locale.emptyText`, `responsive`, `rowExpandable`, `hideOnSinglePage`, `Select` `variant`). O `CLAUDE.md` ("Plano de tela") pede cada prop usada com onde foi confirmada. Nenhuma prop usada falta nos tipos; é só o registro.

**P2. No erro, o cabeçalho perde o mês por extenso.**
`web/src/pages/Registros.tsx:384`, `:394`. Com `GET /api/registros` em 500 (stub) o cabeçalho mostra "Mês corrente · Registros da empresa", sem "Dezembro de 2026". O critério 8 pede o mês por extenso ao abrir a tela. "Uso" faz o mesmo (`web/src/pages/Uso.tsx:321`), então é coerente com a tela vizinha; fica anotado.

**P3. O botão de expandir a linha em 390 px tem 16 × 16 px.**
`web/src/pages/Registros.tsx:196-212` (botão padrão do antd). O toque e o Tab com Enter funcionam (testados), o foco tem contorno de 3 px e o nome acessível está em pt-BR (li "Colapsar linha" com a linha aberta). O alvo é menor que os 24 px que a WCAG 2.2 (2.5.8) recomenda.

**P4. Nos dois vazios o ícone fica longe da frase.**
`web/src/pages/Registros.tsx:228` e `:246`: a imagem do `Empty` reserva 100 px de altura para um ícone de 32 px. Em 390 px, no vazio do filtro, a frase e o botão "Limpar filtros" ficam abaixo da dobra (`shots/admin-390-dark-vaziofiltro.png`). Limite conhecido (5) do autor.

### Pergunta (pede decisão de produto)

**Q1. Quando a chamada de um filtro falha, as contagens devem sumir?**
Hoje somem: com o filtro em 500 (stub), os dois blocos mostram o erro e as quatro contagens desaparecem (`web/src/pages/Registros.tsx:368-370`, `:105-110`). O critério 15 pede o erro nos dois blocos para qualquer falha; o critério 20 diz que, ao escolher um tipo, "as quatro contagens ficam como estavam". Os dois valem ao mesmo tempo e o plano não diz qual ganha. Recomendo: na falha de uma chamada só de lista (`soLista`), manter as contagens que já estavam na tela e mostrar o erro só no bloco da lista. Motivo: `summary` não depende do filtro (AD-044), então o número em tela continua verdadeiro, e o erro por bloco fica mais fiel ao que quebrou. É mudança de critério, por isso fica como pergunta.

## Critérios, um a um

| # | Resultado | Evidência |
| --- | --- | --- |
| 1 | passa | `switch/usage.py:417-427`. `test_summary_counts_each_kind_in_the_viewer_scope`, `test_a_turn_from_another_month_is_not_counted`, `test_a_kind_without_events_comes_as_zero` afirmam os números do plano; mutantes M5, M6, M7, M12, M13, M14, M15, M17 derrubaram |
| 2 | passa | `test_filters_change_events_but_not_the_summary` (tipo, rota, os dois, Helena); mutantes M2, M3, M4, M8, M16 derrubaram |
| 3 | passa | `test_empty_is_true_only_without_events_in_scope`, `test_empty_month_for_everyone`; mutantes M1, M9, M10, M11 derrubaram |
| 4 | passa | `test_the_fields_of_today_stay` afirma o conjunto de chaves e a ordem; `test_registros.py`, `test_cotacao.py`, `test_menu.py`, `test_session.py` sem mudança no diff e passando; `GET /registros` da V1 respondeu 200 `text/html` no `switch` rodando |
| 5 | passa | `test_reading_writes_nothing` conta as linhas de `usage_events` antes e depois de leituras, de um 401 e de um 422. Só lido: não mutei o caminho de gravação |
| 6 | passa | `test_summary_turn_matches_usage_turns_for_the_three_profiles`; M13 e M17 derrubaram. No browser, "Turnos" igual à soma das rotas de `GET /api/uso` nos três perfis (21/22, 3, 3) |
| 7 | passa | menu lido no browser, três perfis e Lúcia, 1440 e 390 px: "Registros" logo depois de "Uso" (`web/src/routes.tsx:16`, `:19`) |
| 8 | passa | "Dezembro de 2026, mês corrente", "Registros da empresa", "Registros do setor Financeiro", "Registros do setor RH", "Seus registros" e a frase sem texto, lidos na tela. Ver P2 para o estado de erro |
| 9 | **falha** em 1440 px para administrador e gestor | conteúdo certo no DOM (contagens iguais a `summary`, ordem de `events`, quando, quem, setor, rota, motivo, modelo, `tokens_label`, dólar e "R$ … estimado, cotação de R$ 5,50", dica "quem perguntou"), mas o tipo fica coberto pela rota: A1 |
| 10 | passa | colunas lidas no browser: colaborador sem "Quem" e "Setor", gestor sem "Setor", administrador com todas; a linha aberta em 390 px respeita o mesmo corte |
| 11 | passa | "—" em tokens e custo de bloqueio, entrada recusada e anexo recusado; "—" em rota, motivo e modelo vazios; turno de número com "US$ 0,00". O bloqueio mostra "Rota forte" e "bloqueado por limite". Para o administrador a entrada recusada mostra também o setor, como a A2 permite |
| 12 | passa | administrador com 25 e depois 26 registros: 20 linhas na página 1, "25 registros" à vista, página 2 do 21º em diante na ordem da API |
| 13 | passa | Lúcia em 1440 e 390 px, claro e escuro: quatro zeros, ícone, "Nenhum registro neste mês.", o próximo passo, sem lista e sem filtros; "Ir para o chat" pelo teclado abre `#/chat`. Administrador sem botão: só lido (`Registros.tsx:234`), o banco da revisão não teve mês vazio para ele |
| 14 | passa | stub com 2,5 s de atraso: quatro `Skeleton` nas contagens e o da lista, 1440 claro e 390 escuro |
| 15 | passa | stub 500: "Não foi possível carregar." (AD-043) com "Tentar de novo" nos dois blocos, título e menu de pé; cada um dos dois botões refez a chamada. Ver Q1 |
| 16 | passa | "Atualizar" com filtro mandou `?event_type=turn&route=forte`; depois de um turno novo da Helena pela interface, "Turnos" foi de 21 para 22 e a linha nova apareceu no topo |
| 17 | passa, com M1 e P3 | 390 px: `scrollWidth` igual a `clientWidth` em todos os passos; colunas "Quando", "Tipo", "Custo"; a linha abre por Tab e Enter e pelo toque, com os outros campos |
| 18 | **falha** por A1 e M2 | o uso no browser foi refeito por mim com tudo o que o critério lista; a tela não fecha o Gate (ver "Gate") |
| 19 | passa | rótulos visíveis, `combobox` achado pelo nome "Tipo" e "Rota", opções na ordem do critério, usáveis por Enter e setas |
| 20 | passa | cada tipo, pelo clique em 1440 e pelo teclado em 390: query `?event_type=…`, lista só com aquele tipo, contagens iguais às de antes |
| 21 | passa | cada rota, pelo teclado em 1440 e pelo clique em 390: `?route=…`; os dois juntos: `?event_type=turn&route=forte` |
| 22 | passa | da página 2, escolher um tipo volta a página ativa a 1 (`Registros.tsx:338`) |
| 23 | passa | anexo recusado com rota forte: `FilterOutlined`, "Nenhum registro com este filtro.", "Limpar filtros" pelo clique e por Enter volta os dois a "Todos" e a lista inteira. Ver P4 |
| 24 | passa | filtros usados em 1440 e 390 px, claro e escuro, clique e teclado, com o administrador; Helena e Ana com um tipo e os dois juntos |

## Porta 1 (AD-044), Shape, Design e Sources

- **Porta 1.** A forma literal confere: `summary` com `total` primeiro e os quatro tipos sempre, contado antes dos filtros no alcance já cortado por `scope_snapshot` (`switch/api.py:670`, `switch/usage.py:420-440`); `empty` é `summary.total == 0`. Os tipos `TipoRegistro`, `Registro`, `ResumoRegistros` e `Registros` em `web/src/api.ts` batem com a resposta. A AD-044 no `STATE.md` descreve o que foi construído.
- **Shape.** O front não conta nem filtra: `Registros.tsx` lê `summary[tipo]`, `empty` e pagina `events` (`:121`, `:311`, `:193`). A única decisão local é `events.length === 0` com `empty` falso para o vazio do filtro, que é o critério 23. Reuso confirmado: `BlockError`, `BlockBoundary`, `Dinheiro`, `monthLabel` (`Uso.tsx`), `when`, `RotaTag` com `leitura` (`Turno.tsx`), `Reveal`, `CountUp`. Mudança cirúrgica: fora da tela nova, só o `export` de `monthLabel`, a rota, a linha do `Shell` e os tipos.
- **Design.** Elemento focal: "Turnos" é o cartão amarelo no escuro (`rgb(255, 214, 10)`, texto `on-accent`) e o maior número no claro (30 px contra 24). Motion: só `Reveal`, `CountUp` e a troca de página do `Shell`. Estados: carregando, vazio do mês, vazio do filtro, erro por bloco. Tipo como `Tag` com ícone em tom de categoria, sem verde nem vermelho. Sem gráfico.
- **Sources.** Cada linha citada foi conferida nos tipos instalados (`antd` 6.7.0, `@ant-design/icons` 6.3.4): todas existem na linha indicada, inclusive `allowClear` (`BaseSelect/index.d.ts:96`), que não é usado. Os nove ícones existem em `@ant-design/icons/es/icons/`. Falta de registro: P1.

## Mutações em `switch/usage.py` (`present_registros`)

Cada uma aplicada, `python -m pytest` rodado na raiz, arquivo restaurado antes da seguinte. Todos os testes que falharam são de `tests/test_registros_resumo.py`.

| # | Mutação | Testes que falharam |
| --- | --- | --- |
| M1 | `empty` por `len(events) == 0` depois dos filtros | `test_empty_is_true_only_without_events_in_scope` |
| M2 | contagem depois dos dois filtros | `test_empty_is_true_only…`, `test_filters_change_events_but_not_the_summary` |
| M3 | contagem depois só do `event_type` | os mesmos dois |
| M4 | contagem depois só do `route` | os mesmos dois |
| M5 | tipo com 0 some de `summary` | `test_a_kind_without_events_comes_as_zero`, `test_a_turn_from_another_month…`, `test_empty_is_true_only…`, `test_empty_month_for_everyone`, `test_summary_counts_each_kind…` |
| M6 | `total` sem `access_denied` | `test_empty_is_true_only…`, `test_filters_change…`, `test_summary_counts_each_kind…` |
| M7 | `total` igual a `turn` | `test_a_turn_from_another_month…`, `test_empty_is_true_only…`, `test_filters_change…`, `test_summary_counts_each_kind…` |
| M8 | `total` contado depois dos filtros, tipos antes | `test_filters_change…` |
| M9 | `empty` sempre falso | `test_empty_is_true_only…`, `test_empty_month_for_everyone` |
| M10 | `empty` sempre verdadeiro | `test_empty_is_true_only…` |
| M11 | `empty` quando não há turno | `test_empty_is_true_only…` |
| M12 | `SUMMARY_TYPES` sem `attachment_rejected` | seis testes, entre eles `test_summary_counts_each_kind…` e `test_a_kind_without_events_comes_as_zero` |
| M13 | cada evento conta 2 | cinco testes, entre eles `test_summary_turn_matches_usage_turns_for_the_three_profiles` |
| M14 | só conta `turn` | quatro testes |
| M15 | `total` por último na ordem das chaves | `test_a_kind_without_events_comes_as_zero` |
| M16 | `summary` zerado quando há filtro | `test_filters_change…` |
| M17 | bloqueio contado como turno | `test_a_turn_from_another_month…`, `test_summary_counts_each_kind…`, `test_summary_turn_matches_usage_turns…` |

Nenhum mutante sobreviveu. No fim, `git status --short` mostra só ` M .specs/features/registro-tela/plan.md` (a linha `**Review:**`, que já estava assim) e `git diff --stat -- switch tests web` vem vazio; a suíte limpa deu 261 passed.

## Gate do `DESIGN.md`, tela "Registros"

| Item | Resultado | Evidência |
| --- | --- | --- |
| Tema | passa | nenhum dos azuis padrão do antd em cor, fundo, borda, contorno ou sombra, varrendo todos os elementos em 16 combinações, com o `Select` aberto e em foco; rótulos do antd em pt-BR ("Página 2", "Colapsar linha") |
| Fonte | passa | `font-family` computada "Archivo"; `@font-face` local em `web/src/index.css:1-4`, arquivos em `web/public/fonts/` |
| Cor | passa | nenhum hex nem `rgb()` em `Registros.tsx`; cor vem de `token`, `palette` e `tint` |
| Carregando | passa | `Skeleton` no formato das contagens e da lista (stub) |
| Vazio | passa | ícone e próximo passo no vazio do mês e no do filtro (P4 é acabamento) |
| Erro | passa | por bloco, com "Tentar de novo" (stub) |
| Sem permissão | não se aplica | a rota é dos três perfis |
| Interação | **falha** | M2: hover da página ativa. Foco visível em tudo o que testei: `Select` (borda preta no claro, amarela no escuro), "Atualizar", etiqueta de rota, botão de expandir (3 px), links da paginação (1 px); a tela se usa inteira por Tab, Enter e setas |
| Modos | passa, com A1 nos dois | claro e escuro conferidos, elemento focal em cada um |
| Contraste | **falha** em M2 | texto medido no browser: etiquetas de tipo de 4,54 a 16,9; rótulos e secundários de 6,28 a 8,21; contagens de 6,92 a 18,42; pastilhas de ícone de 4,54 a 16,12. O hover da página ativa fica perto de 1:1 |
| Texto | passa | pt-BR, sem emoji |
| Ícones | passa | só `@ant-design/icons` |
| Movimento | passa | só `Reveal` e `CountUp`; com `prefers-reduced-motion` as contagens aparecem no valor final em 250 ms e os blocos entram sem `transform` |
| No browser | passa | fluxo usado com Playwright em 1440 e 390 px (ver "Rodado") |

## Rodado

- `python -m pytest` na raiz, antes de tudo: 261 passed. De novo no fim, com a árvore limpa: 261 passed.
- `npm run build` em `web/` (`tsc -b` e Vite): passou; `antd` instalado 6.7.0.
- As 17 mutações acima, por um script meu que grava, roda a suíte e restaura.
- O `switch` real na porta 8040 (`python -m uvicorn switch.api:app`), com o `web/dist` buildado, `SWITCH_DEMO=1`, senha de teste, `SWITCH_USD_BRL=5,50`, **banco descartável** na pasta temporária e um gateway falso meu na 8041 (resposta fixa, 300 + 200 tokens). `data/switch.db` não foi tocado (última alteração em 03/12, antes desta sessão). A porta 8000 não foi tocada.
- Eventos criados pela interface, com entrada pela tela de login (Playwright 1.61.1, Chromium 1228): a Ana perguntou na rota forte sem limite (429), na de número com um CPF sintético e na simples; o administrador definiu o teto do Financeiro e a Helena o limite da Ana em "Limites"; a Ana perguntou de novo na rota forte (200) e abriu `/api/equipe` (403, entrada recusada); o Bruno anexou um `.txt` duas vezes (anexo recusado); a Carla fez 18 perguntas simples; mais tarde a Helena fez uma, para o "Atualizar". Total: 25 e depois 26 registros.
- Script de conferência próprio: administrador, Helena e Ana em 1440 e 390 px, claro e escuro; Lúcia nas quatro combinações; erro, carregando, filtro lento, corrida entre dois filtros e filtro que falha **por stub da resposta no browser**, em 1440 claro e 390 escuro. 652 conferências, nenhuma falhou. Uma primeira rodada do administrador em 390 px falhou por erro do meu script (deixava o menu aberto); corrigido o script, a tela não mudou.
- Sondas à parte: geometria das etiquetas em 1440, 1280, 1024 e 768 px (A1); cores da página ativa com e sem ponteiro (M2); larguras e alturas em 390 px (M1); `prefers-reduced-motion`; resposta sem cotação por stub (só dólar, sem real inventado); um tipo fora dos quatro por stub (a linha desenha, sem erro); `GET /registros` da V1 (200); paginação por Enter no link "Página 2".
- A corrida entre filtros: com a resposta de "turno" atrasada 3 s e a de "entrada recusada" 0,8 s, ficou na tela o último filtro escolhido.
- Console do browser: só o 401 de `GET /api/sessao` na tela de entrada.
- Procura dos nomes da origem no diff: nada. Commits em pt-BR, autor com o e-mail do gmail.
- Processos: o `switch` da 8040 e o gateway da 8041 foram parados no fim; nenhum `node` do script ficou rodando.
- Arquivos temporários (scripts, banco, capturas): `C:\Users\YANGOL~1\AppData\Local\Temp\claude\s\240662328695\scratchpad\revisor-registro\`, fora do repositório.

## Só lido

- `web/src/routes.tsx`, `web/src/components/Shell.tsx`, `web/src/api.ts`, `web/src/pages/Uso.tsx`, `web/src/components/Turno.tsx`, `web/src/components/motion.tsx` no que a tela reusa.
- O vazio do mês para o administrador (frase sem botão, `Registros.tsx:231-238`): o banco da revisão já tinha eventos quando ele entrou.
- O caminho de gravação do critério 5 e os campos do critério 4: li os testes e não os mutei.
- As linhas do showcase citadas em `## Design` (`DataDetails.tsx:92-97`, `:186-202`): existem e mostram o padrão descrito; o showcase declara `antd` `^6.7.0`.
- AD-030, AD-033, AD-041, AD-043 e AD-044 no `STATE.md`; li as decisões, não a seção "Próxima sessão" inteira.

## Sem verificar

- Nenhuma pergunta passou por modelo de verdade: o gateway era falso, como o pedido manda.
- Leitor de tela de verdade: só o nome acessível e os papéis pelo Playwright.
- Contraste de não-texto (borda do `Select`, ícones) não foi medido em número; o foco foi visto e tem 3 px de contorno, 1 px nos links da paginação.
- Firefox e WebKit: só Chromium.
- A virada do mês com a tela aberta e um mês com centenas de registros (o plano deixa a paginação no servidor fora do escopo).
- O Compose não subiu aqui, como o pedido manda; a imagem Docker com o `web/dist` novo não foi construída.
