# Revisão: entrada-showcase

**Revisado:** os commits depois de `d75e9ad`: `ba40038` (plano), `92d3818` (S1), `f3da863` (S2), `8b95d1a` (S3), e o que está sem commit (só a linha **Review:** do `plan.md`).
**Revisor:** subagente novo do Opus 5.5, que não escreveu o código. Lidos: `request.md`, `plan.md`, o item 122 e as AD-098 a AD-101 do `STATE.md`, o diff inteiro, `web/src/App.tsx`, `web/src/api.ts` (`call`, `entrar`), `web/src/components/Exemplo.tsx`, `tests/test_vitrine_catalogo.py` e as cinco capturas.
**Veredito:** aprovado, sem bloqueador. A tela bate com as capturas no claro e no escuro, em 1440 e 390 px, e os critérios 1 a 23 passam no navegador ou no teste, com quatro desvios baixos (P1 a P4). Nenhum pede outra rodada; P1 e P2 pedem uma escolha no passe de correção (mudar o critério ou o código).

## O que foi rodado

- `python -m pytest` na raiz da worktree, com `SWITCH_DB_PATH` num arquivo do scratchpad: 1192 passando, 2 avisos, em 5min16s.
- `npx tsc -b --noEmit` em `web/`: sem erro. `npm run build`: sem erro; só o aviso de chunk acima de 500 kB, que já existia. `web/dist` é ignorado pelo git.
- Mutação dos testes do Node numa cópia no scratchpad (`mascara.ts` com três asteriscos; `email.ts` sem exigir o ponto no domínio): os dois testes de `tests/web/entrada.test.mjs` falham. O original passa (2 de 2).
- `grep` dos termos da origem no diff `d75e9ad..HEAD`: nada. `grep` de hex solto, do azul do antd e de `framer-motion` no diff de `web/`: nada. `.mcp.json` não está em nenhum commit. As capturas ficam fora do git (`.gitignore`), e `git ls-files` da pasta da feature mostra só `plan.md` e `request.md`. Os quatro commits têm o autor com o gmail.
- Tipos instalados: `antd` 6.7.0 e `motion` 13.4.4 em `web/node_modules`; conferidos `Segmented` `block` (`segmented/index.d.ts:39`), `Divider` `plain` (`divider/index.d.ts:39`), `Result` `title`/`subTitle`/`extra` (`result/index.d.ts:39-41`) e `Alert` `title` (`Alert.d.ts:48`), como o `## Sources` diz.
- Navegador pelo MCP `playwright`, no servidor de desenvolvimento desta worktree (`http://localhost:5176`, a API na 8000 com o banco descartável). Nenhum dado da API foi escrito: todo pedido a `POST /api/entrar` foi respondido por stub no navegador (`page.route`): 401 com a mensagem de hoje, 500 sem corpo JSON, rede cortada e 200 com uma sessão sintética. O aviso do `App` foi alcançado cortando `GET /api/sessao` por stub, e o produto de exemplo, respondendo `GET /api/ambiente` com `exemplo: true` por stub. O modo do tema foi trocado pela chave `chat.modo` do `localStorage`. Capturas da revisão em `Chat corporativo com switch/.playwright-mcp/rev-entrada-*.png`, fora do git.

## As capturas, estado por estado

| Captura | Tela rodando | Resultado |
| --- | --- | --- |
| `showcase-centralizado-1440-claro.png` | 1440 x 940, claro | Bate. Fundo pontilhado com o brilho âmbar no alto à esquerda e o cinza embaixo à direita; cartão de 440 px centrado, símbolo amarelo de 48 px centrado e "Chat corporativo com switch" embaixo; seletor com "Entrar" ativo; "Bem-vindo(a) de volta" e "Entre com seu e-mail e senha."; "E-mail", "Senha" com "Sua senha"; "Lembrar-me" marcada à esquerda e "Esqueci a senha" à direita; "Entrar" amarelo; "ou continue com"; "Entrar com SSO" e "Entrar com Google" lado a lado. Diferenças só as do `## Differences from the source`: sem "Portal do aluno", sem o painel de contas, sem rodapé, sem a barra do showcase, sem placeholder no e-mail. O cartão fica mais baixo na tela porque não tem o painel nem o rodapé. |
| `showcase-centralizado-1440-escuro.png` | 1440 x 940, escuro | Bate. Grafite com os mesmos pontos, brilho âmbar no alto à esquerda, cartão escuro, seletor escuro, "Lembrar-me" com a caixa amarela e "Esqueci a senha" em amarelo sobre o cartão escuro. |
| `showcase-centralizado-1440-escuro-contas.png` | 1440, escuro | O painel "Contas de demonstração" e as frases de senha de teste não existem na tela (critério 12). |
| `showcase-centralizado-390-claro.png` | 390 x 844, claro e escuro | Bate, sem a barra do showcase. Uma coluna, `scrollWidth` 390 = largura, nenhum botão com texto cortado; SSO e Google empilhados, o que o critério 3 permite. |
| `entrada-hoje-1440-claro.png` | 1440, claro | A composição antiga saiu: nada de fundo preto, de símbolo ao lado do nome nem de "Esqueci minha senha" centrado. |

## O pedido, frase a frase

| Frase do pedido | Como está |
| --- | --- |
| "Rodada nova do tlc-spec-lean: a tela de entrada (login) seguindo a tela 'Centralizado' do showcase" | Atendido. Ver as capturas acima. |
| "O pedido está registrado no item 122 [...] Leia esse item primeiro, e também o CLAUDE.md, o CLAUDE.local.md e o DESIGN.md" | Inferido, não verificável: o `request.md` cita o item 122 e o plano segue o `DESIGN.md` (cores só da paleta, amarelo como preenchimento). |
| "A vitrine já fechou (itens 123 e 124 do STATE), então a rodada pode começar" | Atendido: a branch saiu do `main` em `d75e9ad`, depois do fechamento (item 128). |
| 1. "Abrir a feature em .specs/features/ [...] com o request.md e uma branch nova a partir do main" | Atendido: `.specs/features/entrada-showcase/request.md`, branch `entrada-showcase` a partir de `d75e9ad`. |
| 2. "Ler o showcase/INDEX.md e abrir a tela 'Centralizado'. Comparar lado a lado no navegador com a entrada de hoje: a composição inteira" | Atendido pelo que está escrito: item 128 e as cinco capturas, entre elas a entrada de hoje. O `## Design` cita `Login.tsx:722-755` (`CenterLayout`) e a composição inteira, não só peças. |
| 3. "conferir no PRD o que ele diz sobre cadastro, troca de senha e os botões [...]. Depois, me perguntar, com a sua recomendação, o que fazer com [...] 'Primeiro acesso', 'Lembrar-me', 'Esqueci a senha' e as contas de demonstração" | Atendido: AD-098 a AD-101 trazem a pergunta, a recomendação e a resposta de cada um, e o `## Out of scope` cita o PRD sobre cadastro e troca de senha. |
| 4. "Escrever o plan.md com as seções Design e Sources e pedir a minha aprovação" | Atendido: as duas seções existem e o plano traz a aprovação literal. |
| "antd 6 com as props conferidas nos tipos instalados" | Atendido (amostra conferida acima). |
| "nada de hex solto nem do azul do antd; sem emoji" | Atendido. As cores do fundo saem de `palette` e `tint` (`Entrada.tsx:36-39`); o sinal de válido usa `token.colorSuccess`. |
| "Segredo e senha nunca aparecem no chat nem no repositório" | Atendido. Nenhuma senha no diff; a frase "Use a senha [...]" do showcase não entrou. |
| "Nenhum nome da origem em arquivo versionado" | Atendido. O `plan.md` cita o nome que o showcase mostra na tela ("CRM Showcase"), que não é termo da origem do `CLAUDE.local.md`. |
| "O .mcp.json modificado é meu e não entra em commit" | Atendido. |

## Critérios

| # | Como foi conferido | Resultado |
| --- | --- | --- |
| 1, 2, 3 | Capturas acima | Passa |
| 4 | Stub 200: um único `POST /api/entrar` com `{"email":"ana@empresa.ficticia","senha":...}` a partir de `"  ana@empresa.ficticia  "` no campo; o botão com `ant-btn-loading` e o campo desabilitado durante a espera; a entrada some e a URL vai para `#/inicio` | Passa |
| 5 | Stub 401: aviso de erro "O e-mail ou a senha não conferem.", e-mail no campo, senha vazia. Stub 500 e rede cortada: ver P1 | Passa, com P1 |
| 6 | "Entrar" com tudo vazio: "Informe seu e-mail." e "Informe sua senha.", nenhum pedido | Passa |
| 7 | Digitando letra a letra: sem sinal em `ana@empresa`, sinal em `ana@empresa.ficticia`, sai ao apagar `.ficticia` (some em menos de 1 s, depois da animação de saída); o foco fica no `#email` o tempo todo | Passa |
| 8 | Stub de rede cortada em `/api/sessao`: o aviso do `App` aparece no topo como `ant-alert-info` com `role="alert"` | Passa |
| 9 | Stub de `/api/ambiente` com `exemplo: true`: faixa de 38 px, e-mail de `EMAIL_ENTRADA_EXEMPLO` no campo, `scrollHeight` igual à altura da janela | Passa |
| 10 | "Lembrar-me" abre marcada; desmarcada, o corpo do pedido tem só `email` e `senha`, igual ao de marcada | Passa (sem teste automático, ver P3) |
| 11 | Clique em SSO e Google: nenhum pedido, o texto do cartão igual antes e depois | Passa (sem teste automático, ver P3) |
| 12 | Capturas acima | Passa |
| 13 | `prefers-reduced-motion: reduce` emulado: com 401 o formulário fica em `transform: none` (sem ele, oscila de -8 a 10 px); na troca para "Primeiro acesso" nenhum `translateX` (sem ele, desliza até 48 px) | Passa |
| 14 | "Primeiro acesso": título, a frase da AD-098, "Voltar para a entrada", nenhum campo e nenhum pedido; claro e escuro, 1440 e 390 | Passa |
| 15 | "Voltar para a entrada" e "Entrar" no seletor: seletor em "Entrar", o e-mail digitado (`Ana.Silva@Empresa.Ficticia`) no campo | Passa |
| 16 | "Esqueci a senha": sem o seletor, título, frase, "E-mail" com o e-mail digitado, "Enviar link", "Voltar para o login" | Passa |
| 17 | Vazio: "Informe seu e-mail"; `ana@empresa`: "E-mail inválido"; fica no passo | Passa, com P2 |
| 18 | `bruno.costa@empresa.ficticia`: "Verifique seu e-mail" e "Se houver uma conta para b****@empresa.ficticia, você receberá um link para criar uma nova senha.", nenhum pedido em todo o fluxo | Passa |
| 19 | `tests/web/entrada.test.mjs`, os três exemplos do critério e mais um | Passa; o teste falha com a máscara errada |
| 20 | "Voltar para o login" da confirmação traz `bruno.costa@empresa.ficticia` ao "Entrar"; da recuperação sem enviar, traz o e-mail editado ali | Passa |
| 21 | PRD: Status, "Vitrine na entrada" e três linhas da jornada | Passa. Se a emenda passou pela skill `tlc-prd` não dá para ver no diff |
| 22 | `README.md:103`, `docs/03-sistema.md:39`, `docs/glossario-e-decisoes.md:21` e `:68`; `grep` de "Esqueci minha senha" fora do histórico (AD-064, AD-067, R3) só acha o Status do PRD, que conta a decisão de 10/12 | Passa |
| 23 | `tests/test_vitrine_catalogo.py` lista os três arquivos e roda o `node --test` | Passa, com P4 |

## As regras e os testes

- **Máscara do e-mail (critério 19)**: `tests/web/entrada.test.mjs` afirma o critério (primeira letra, quatro asteriscos, domínio inteiro, pontas sem espaço, caixa mantida). Com três asteriscos na função, o teste falha. Falharia com a regra errada.
- **Sinal de e-mail válido (critério 7)**: o mesmo arquivo afirma válidos e inválidos, entre eles `ana@empresa` e o duplo `@`. Sem a exigência do ponto no domínio, o teste falha. Falharia com a regra errada. O teste não alcança se a tela usa a função; isso foi visto no navegador.
- **`python -m pytest` chama o Node**: `test_the_showcase_rules_pass_under_node` roda `node --test` sobre todos os `*.test.mjs` e falha com código diferente de zero; `test_the_node_tests_are_found` falha se o arquivo some.
- **"Lembrar-me" sem efeito, SSO e Google sem pedido, recuperação sem pedido (10, 11, 18)**: nenhum teste. Ver P3.

## Problemas

### P1 (baixo): o critério 5 promete "Não foi possível entrar agora." e a tela nunca mostra essa frase

`plan.md`, critério 5: "API fora do ar → 'Não foi possível entrar agora.'". No navegador, com a rede cortada no `POST /api/entrar`, o aviso diz "Não foi possível falar com o servidor. Confira a conexão e tente de novo."; com 500 sem corpo JSON, "Não foi possível concluir agora.". A causa: `call` em `web/src/api.ts:165-191` sempre lança `ApiError`, então o `"Não foi possível entrar agora."` de `Entrada.tsx:83` nunca roda. Era assim antes da rodada (a mesma linha está em `d75e9ad`), então o "como hoje" do critério vale e a frase do critério não. O passe de correção escolhe: corrigir o critério para as mensagens de `call`, ou mostrar a frase do critério quando `failure.status` for 0 ou 5xx. A segunda muda texto que a pessoa vê e pede o `humanizer`.

### P2 (baixo): um e-mail com espaço nas pontas é válido no "Entrar" e inválido na recuperação

O "Entrar" tira os espaços (`emailValido` faz `trim`, e `submit` manda `trim`), e o sinal de válido aparece com `"  ana@empresa.ficticia  "`. "Esqueci a senha" copia o valor cru para a recuperação (`Entrada.tsx:95`), e a regra `type: "email"` do antd não tira espaço: com `"  bruno.costa@empresa.ficticia "`, "Enviar link" mostra "E-mail inválido". Quem colou o e-mail com espaço e viu o sinal verde recebe "E-mail inválido" no passo seguinte. Conserto possível: copiar o e-mail com `trim` em `abrirRecuperar`, ou `transform`/`whitespace` na regra da recuperação. Começa por reproduzir no navegador.

### P3 (baixo): três regras de "não faz nada" só foram conferidas no navegador

"Lembrar-me" não muda o pedido (critério 10), SSO e Google não mandam pedido (11) e "Enviar link" não manda pedido (18) moram no componente, que nenhum teste alcança. O `CLAUDE.md` pede que a regra que muda resultado more numa camada que o teste alcança. Aqui as três regras são ausência de efeito, e o plano escolheu testar só a máscara (`## Shape`); fica registrado como risco de regressão, sem pedir mudança nesta rodada.

### P4 (baixo): o critério 23 cita um arquivo que não existe

Critério 23: "executar `tests/web/mascara.test.mjs`". O arquivo construído é `tests/web/entrada.test.mjs`, com a máscara e o sinal de válido. O comportamento pedido está lá; o nome do critério ficou para trás. Conserto: corrigir o nome no `plan.md` (anotar em **Settled mid-build**).

### Observações sem pedido de correção

- O1. No console, depois de "Voltar para o login", o aviso do antd "Instance created by `useForm` is not connected to any Form element" (o `voltar` chama `form.setFieldsValue` com o passo "Entrar" desmontado, ou o `Form.useWatch` olha um formulário desmontado). Os valores chegam certos (critérios 15 e 20 passam); é só ruído do modo de desenvolvimento.
- O2. O `STATE.md` não tem item do build: o item 128 para no plano. O que as fatias rodaram (testes, uso no navegador) está só nas mensagens de commit. O fim da rodada pede o registro lá.
- O3. O cartão muda de altura entre os passos e, centrado, pula na vertical. O showcase faz o mesmo; não é desvio da captura.
