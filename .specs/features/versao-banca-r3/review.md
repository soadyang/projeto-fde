# Review - versao-banca-r3 (R3a)

Revisor: subagente novo do Opus 5.5, em 10/12/2026. Escopo: os commits depois de `32faa08` (`1826b01`, `bec588d`, `ca414cf`, `438cdf3`, `16519b3`) e a única mudança sem commit (`plan.md`, linha Review). Nenhum código, teste ou commit foi alterado por esta revisão.

## Veredito

**Aprovado, com achados menores.** Os 51 critérios estão construídos. Nenhum achado quebra uma regra do plano, do PRD ou do `CLAUDE.md`. Os achados 1 a 3 cabem no passe de correção; os de 4 a 7 são anotação.

## O que foi rodado e o que foi só lido

Rodado:
- `python -m pytest -p no:cacheprovider -q -x` na raiz: **859 passed, 2 warnings, 294 s**.
- `npm run build` em `web/` (`tsc -b && vite build`): passou. O bundle saiu com o mesmo hash do que a porta 8020 já servia (`index-ByI2-D8X.js`), então o app testado é o do `HEAD`.
- `npm run lint`: **não existe** em `web/package.json` (achado 2).
- O browser, com Playwright 1.65 em Python e Chromium, no app da porta 8020 (banco SQLite temporário, fora do repositório, com pessoas sintéticas). Foi uso de verdade: clicar, digitar, enviar, navegar, recarregar, Tab e setas. Capturas ficaram fora do repositório, em `C:\Users\Yang Oliveira\AppData\Local\Temp\claude\s\254611175522\scratchpad\shots\`.
- A busca dos termos proibidos do `CLAUDE.local.md` nos arquivos do diff: nada encontrado.

O que mudou no banco temporário da 8020 durante a revisão: duas pessoas criadas (`revisor.r3a@empresa.ficticia` e `revisor2.r3a@empresa.ficticia`, cargo "Estagiário"); o cargo de Bruno passou a ser "Assistente fiscal"; o nome do administrador mudou e voltou a "Administrador"; a cor do avatar do administrador foi de `preto` para `amarelo`; cerca de 20 trocas de pessoa foram gravadas. O `data/switch.db`, as portas 8000 e 8010, o `.env` e os containers não foram tocados.

Respostas simuladas no browser (`page.route`), sem tocar o banco: `PUT /api/pessoas/bruno…` respondendo 422 `{campo: "cargo"}`, e `PUT /api/perfil/cor` respondendo 500.

Só lido: o diff inteiro de `switch/`, `tests/`, `web/src/` e dos documentos; o `plan.md`, o `request.md` e o `STATE.md` (AD-061 a AD-073).

**Capturas:** a pasta `.specs/features/versao-banca-r3/captures/` não existe. O plano diz, em "Differences from the source", que nenhuma captura veio com o pedido. A tela foi comparada com a tabela "Design" do plano e com o Gate do `DESIGN.md`, em 1440 px e 390 px, no claro e no escuro.

## O pedido, frase por frase

| Frase do pedido de build | Onde ficou | Situação |
| --- | --- | --- |
| Fatia por fatia, S1 a S5, cada uma com commit próprio que cita a fatia e os critérios | 5 commits, um por fatia, com "(critérios N a M)" | ok |
| Cada critério tem um teste que falha se a regra estiver errada | `tests/test_vitrines.py`, `test_cargo.py`, `test_avatar.py`, `test_troca.py`; tela no browser | ok; ver "Testes" abaixo |
| Os três testes que mudam estão na seção "Testes"; nenhum outro muda | `test_session.py:242`, `test_inicio.py:107-122`, os testes de `summary` e os de chaves da pessoa, todos na tabela "Testes" ou na linha "Settled mid-build" | ok, com o achado 3 |
| Conferir a prop do antd nos tipos instalados | Seção Sources; `Alert title`, `Drawer size`, `Tag variant` usados como lá | ok (lido) |
| Cada tela usada no browser, claro e escuro, 1440 e 390 | Refeito nesta revisão (abaixo) | ok, com o achado 1 |
| Depois de cada fatia, pytest, build e lint | pytest e build passam; lint não existe | achado 2 |
| Escolha que a R3b ou a R3c têm de seguir vai para o STATE | AD-073 (a troca no registro, para o `por_dia` da R3b) | ok |
| Não tocar os arquivos novos da R3b | Nenhum deles está no diff | ok |
| A troca vai para `person_swaps`, sem reconstruir `usage_events` | `switch/store.py`, tabela própria; `test_troca.py` confere o SQL de criação de `usage_events` | ok |
| SSO, Google e recuperação só visual, sem chamada externa | Browser: nenhum pedido de rede e nenhuma escrita em `localStorage`, `sessionStorage` ou cookie | ok |
| Dado sintético em exemplo e teste | Só `@empresa.ficticia` | ok |
| Nada versionado cita terceiros | Busca no diff limpa; o botão do Google usa `LoginOutlined`, sem a marca | ok |
| Ao fechar: revisão, passe de correção, item novo no STATE | Esta revisão; o passe e o item do STATE ainda não existem | pendente, como o plano prevê |

## Critérios conferidos no browser

| Critério | O que foi feito | Resultado |
| --- | --- | --- |
| 1, 2 | Entrada nos 4 tamanhos e temas: ordem do texto (Entrar, ou, SSO, Google, Esqueci); clicar em SSO e Google; medir o estilo calculado | Nenhum pedido de rede, tela igual. Hover: borda vai de `rgb(229,229,225)` para `rgb(20,20,20)` no claro e fica amarela no escuro. Foco: `outline` sólido de 3 px |
| 3, 4, 5 | Digitar o e-mail, "Esqueci minha senha", trocar o e-mail, "Enviar link" e Enter, "Voltar para a entrada" | O e-mail veio preenchido; o envio não fez pedido, não mostrou mensagem e o campo ficou como estava; na volta o e-mail ficou e a senha estava vazia |
| 6 | Armazenamento antes e depois de usar a entrada | `localStorage`, `sessionStorage` e cookie iguais |
| 8 | Modelos, administrador | Dois botões desligados, duas etiquetas "Em breve" (preto sobre amarelo), nota "Esta tela é só de leitura." mantida |
| 16, 18 | Usuários; "Nova pessoa" com cargo | Cargo abaixo do nome; "primeiro acesso pendente" com o relógio; a pessoa criada aparece com cargo e pendente |
| 17 | "Editar" em Bruno; salvar cargo; 422 simulado | Painel com Nome, "Cargo (opcional)" e e-mail, perfil e setor só para leitura; "Pessoa atualizada." e o cargo na lista; o erro simulado ficou no campo Cargo e o painel continuou aberto |
| 19 | Gestora em Equipe e Limites; administrador na lista do atalho | Cargo junto do nome nas três |
| 24 | Contar avatares em Usuários, Equipe, Limites, Uso, Indicadores, Registros, atalho, menu e cabeçalho | Presentes em todas; a mesma pessoa tem o mesmo desenho e a mesma cor |
| 25, 27 | "Meu perfil" pelo cartão do menu e pelo avatar do cabeçalho | Avatar grande, nome, e-mail, cargo, perfil, setor; rádios lidos como "Amarelo", "Laranja", "Âmbar", "Ardósia", "Preto"; seta muda a cor; a cor em uso fica marcada |
| 26 | Escolher uma cor e recarregar; depois escolher com 500 simulado | O avatar do menu trocou e a cor ficou depois de recarregar; com o 500 a cor voltou à anterior, o menu não mudou e o painel mostrou "Não foi possível concluir agora." |
| 28 | O administrador renomeia a si mesmo | O menu e o cabeçalho mostraram o nome novo sem recarregar; o nome foi devolvido depois |
| 30, 41 | Trocar para Ana e para Helena; navegar para Uso | A faixa diz "Você entrou como Administrador e está vendo como …", com "Voltar para Administrador", em toda rota; "Trocar de pessoa" continua no cabeçalho |
| 42 | "Voltar para Administrador" | Abriu `#/indicadores`, o início do administrador, sem a faixa |
| 40 | Entrar como Ana e como Helena | Nenhum botão "Trocar de pessoa" |
| 43 | Lista do atalho | Avatar, cargo, perfil e setor em cada pessoa; o administrador está nela, marcado "agora" |
| 44 | Registros como administrador e como Ana | Administrador: cartão "Trocas de pessoa", opção "troca de pessoa" no filtro, linha com os dois avatares e seta, painel com Quando, Tipo, Quem entrou, Quem passou a ser visto, sem rota, tokens ou custo. Ana: sem cartão e sem a opção |

## Testes: falhariam com a regra errada?

| Regra | Teste | Falharia? |
| --- | --- | --- |
| 6, nenhuma rota de SSO, Google ou senha | `test_vitrines.py::test_nenhuma_rota_…` varre `app.routes` | Sim |
| 7, `controles` na ordem | `test_modelos_trazem_os_dois_controles_…` compara a lista inteira | Sim |
| 9, 10, cargo aparado, 60/61, vazio, `{}`, 403 sem evento | `test_cargo.py`, com os exemplos do plano | Sim |
| 11, cargo não muda uso nem registro | `test_cargo_nao_muda_uso_nem_registro` compara as respostas inteiras dos três perfis, menos a chave `cargo` | Sim |
| 13, primeira entrada gravada uma vez | O teste grava um valor antigo à mão e entra de novo | Sim: se o `UPDATE` perdesse `first_login_at IS NULL`, o valor mudaria |
| 14, os seis exemplos de pendente | Um teste por exemplo, inclusive a sessão do atalho e a sessão por senha antes da coluna | Sim: tirar `origin_user_id IS NULL` de `_PENDING` quebra o exemplo do atalho |
| 15, 38, subida sobre o esquema de hoje | Banco montado com o SQL antigo, linhas e o SQL de `usage_events` comparados | Sim |
| 20, avatar em toda rota | Percorre dez respostas e exige o avatar da Ana em cada uma | Sim |
| 21, cor padrão estável e sem maiúsculas | 200 e-mails, as cinco cores aparecem, maiúsculas iguais | Sim |
| 22, cor válida e 422 | Seis valores errados, inclusive `"Laranja"` e hex | Sim |
| 23, nome aparado, 80/81, `email` no corpo, nome novo em meses antigos | `test_avatar.py` | Sim |
| 30, 31, origem e volta | Linhas de `sessions` comparadas | Sim |
| 32, `demo` só para quem entrou como administrador | Ana e Helena com `demo` falso, administrador verdadeiro, sem `SWITCH_DEMO` falso | Sim |
| 33, 403 e a origem que se mantém | Se `_swapper` olhasse a pessoa vista, `test_admin_vendo_como_a_colaboradora_…` quebraria | Sim |
| 34, uma linha por troca, nenhuma na recusa | Três trocas, três linhas; 404 e 403 sem linha | Sim |
| 35, ordem, filtro, busca nos dois lados | Eventos antes e depois das trocas, pelo relógio da suíte | Sim |
| 36, alcance da pessoa vista | Se `_registros` usasse quem entrou, `test_admin_vendo_como_a_gestora_nao_ve_troca` quebraria | Sim |
| 37, troca não é uso | Uso, indicadores, conta, `first_login_at` e `usage_events` iguais antes e depois | Sim |
| 39, origem desativada | Pela rota que apaga as sessões e por uma sessão que sobrou | Sim |
| 45, texto da ajuda | Frases conferidas nos dois lugares | Sim |
| 1 a 5, 8, 16 a 19, 24 a 28, 40 a 44 | Não há executor de teste no front | Provados no browser, nesta revisão |

## Achados

### 1. Em 390 px, o nome no cabeçalho fica ilegível (menor, visual)

O botão do avatar (40 px) entrou no cabeçalho antes do nome (`web/src/components/Shell.tsx`, o `Button` com `aria-label` "Meu perfil" logo depois do menu). Em 390 px sobram poucos pixels para o nome: aparece "A…" para o administrador, "An…" para Ana e "Helena…" para Helena, no claro e no escuro (`shots/registros-390-dark.png`, `shots/faixa-390-top.png`, `shots/pessoas-390-light.png`). Nenhum critério pede o nome no cabeçalho em 390 px, mas antes da R3a ele era legível, e o Gate do `DESIGN.md` pede leitura. Sugestão para o passe: em 390 px, esconder o nome quando o avatar estiver no cabeçalho, já que o avatar abre "Meu perfil", ou tirar a etiqueta de perfil. Prove no browser.

### 2. O "lint do front" não existe (menor, processo)

O pedido de build manda rodar "o build e o lint do front" depois de cada fatia. `web/package.json` só tem `dev`, `build`, `typecheck` e `preview`, e `npm run lint` dá "Missing script". O plano, em "Prazo e corte", pede só `typecheck` e `build`, e esses passam. O item do STATE desta rodada tem de dizer que não há lint, em vez de dar a entender que ele rodou.

### 3. A linha "Settled mid-build" não lista todas as chaves trocadas (menor, registro)

A linha diz que `tests/test_pessoas.py:27` e `:167` mudaram por `avatar` (critério 20). O diff dessas duas linhas acrescenta também `cargo` e `primeiro_acesso_pendente` (`FORMATO` e o dicionário esperado de `test_cria_com_nome_e_email_normalizados`). A regra da classe que o autor aprovou cobre isso. Falta só escrever essas duas chaves na linha, para ela bater com o diff.

### 4. A tabela de Registros do administrador transborda em 1440 px (observação)

Com trocas no mês, a coluna "Quem" mostra duas pessoas e a tabela do administrador passa a medir 1175 px num cartão de 1126 px. A gestora fica em 1126/1126. O texto do motivo some sob a coluna fixa "Custo" até rolar (`shots/registros-1440-light.png`, "pergunta cur…"). Rolar dentro do cartão é o comportamento escolhido no `Registros.tsx` (A1), então não há violação. Fica a anotação para a R3b, que mexe nesta tela.

### 5. O início do gestor ainda usa o ícone genérico na lista "Sem limite definido" (observação)

`shots/faixa-1440-dark.png`: Ana, Bruno e Helena aparecem com `UserOutlined`, sem avatar. O critério 24 não cita "Início", então o critério está cumprido. É a única lista de pessoas do produto sem o rosto.

### 6. Sources cita `GoogleOutlined`, e o código usa `LoginOutlined` (observação)

`web/src/pages/Entrada.tsx`. A escolha segue o `CLAUDE.md` ("nunca logotipo ou marca de terceiros") e é a certa. A linha de Sources do plano ficou desatualizada.

### 7. Fechamento da rodada (pendente, como previsto)

A linha `**Fix pass:**` e o item novo do STATE (o que rodou, o que ficou sem verificar, o que ficou aberto) ainda não existem, como o fluxo prevê. Esse item tem de citar o achado 2, que Firefox, WebKit e leitor de tela não foram verificados (Out of scope), e que o esquema novo só chega ao banco medido quando a imagem do Compose for reconstruída, com um sim do autor.

## O que esta revisão não verificou

- Firefox, WebKit e leitor de tela.
- `prefers-reduced-motion` nas telas novas. A rodada não acrescenta animação nova; só o `Reveal` que já existia.
- O "não responde" do critério 26 foi simulado com um 500. Rede caída (`abort`) não foi simulada; o código trata as duas no mesmo `catch`.
- A troca de fuso nos `created_at` de `person_swaps` e `usage_events`, que são ordenados como texto. Os dois saem de `datetime.now().astimezone()` no mesmo processo, então o formato bate. Um banco com fusos misturados não foi testado.
