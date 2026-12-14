# Entrada no layout "Centralizado" do showcase

**Approved**: 2026-12-14 - user: "plano aprovado, pode mover para worktree e voltar a branch"
**Settled mid-build:** none
**Review:** sent at 8b95d1a
**Fix pass:** done - P2: "Esqueci a senha" leva o e-mail sem os espaços das pontas, e o formulário da recuperação recebe o e-mail por `initialValues` com `preserve={false}`, o que tira o aviso de `useForm` não conectado (O1) e um defeito achado no passe: a segunda abertura mostrava o e-mail da primeira (`Entrada.tsx`); P4: o critério 23 cita `tests/web/entrada.test.mjs`, o arquivo construído; O2: item 129 do `STATE.md`. Sem mudança: P1, porque o exemplo do critério 5 ("API fora do ar → Não foi possível entrar agora.") estava errado desde o plano: com a rede cortada a tela mostra a mensagem do cliente da API, "Não foi possível falar com o servidor. Confira a conexão e tente de novo.", como antes da rodada; mudar a frase é decisão do autor. P3, porque o `web/` não tem executor de teste de tela (AD-091 rejeitou o `vitest`); os três "não manda pedido" foram conferidos no navegador pela contagem de pedidos, na build e na revisão.

## Problem

A entrada de hoje (`web/src/pages/Entrada.tsx`) é um cartão branco de 420 px sobre fundo preto, com o símbolo ao lado do nome, "Entre com seu e-mail e senha.", e-mail, senha, "Entrar", "ou", "Entrar com SSO" e "Entrar com Google" e o link "Esqueci minha senha" centrado no fim. O autor tinha pedido que ela seguisse a tela de entrada do showcase, e o pedido não chegou ao trabalho. A evidência é a frase dele em 13/12/2026 (item 122 do `STATE.md`): "a tela de login atual, eu ja tinha pedido para seguir o showcase. vc nao prestou atenção." Quem paga é o autor: a primeira tela que a banca vê não é a que ele aprovou como referência, e ele teve de pedir de novo.

Quando isto entra, quem abre o produto vê a entrada na composição do layout "Centralizado" do showcase, no claro e no escuro, em 1440 e 390 px. O fundo é pontilhado com dois brilhos, e o cartão traz o símbolo centrado no topo, o seletor "Entrar" e "Primeiro acesso", "Bem-vindo(a) de volta", "Lembrar-me" e "Esqueci a senha" na mesma linha, "Entrar", "ou continue com" e os dois botões do PRD. Entrar continua igual: o mesmo `POST /api/entrar`, a mesma mensagem de erro, o mesmo aviso de sessão encerrada.

## Shape

Reusa o pedido de entrada de hoje (`api.entrar`, `POST /api/entrar`), o aviso que o `App` passa em `notice`, o e-mail pré-preenchido do produto de exemplo (`EMAIL_ENTRADA_EXEMPLO`), o `BrandMark`, os variants de página (`usePageVariants`) e o tema de `web/src/theme/`; não cria rota no `switch`, tabela nem chamada nova. A única regra que muda o que a pessoa vê, a máscara do e-mail na confirmação da recuperação, mora numa função pura em TypeScript sem `import`, executada pelo `python -m pytest` por meio do `node --test`, como a AD-091 manda.

1. a pessoa abre o produto sem sessão -> `App` (exists) - mostra `Entrada` com o aviso, se houver
2. `Entrada` (exists) - desenha o cartão no layout "Centralizado" e troca, sem pedido, entre os passos "Entrar", "Primeiro acesso", "Recuperar senha" e "Verifique seu e-mail"
3. `entrada/email` e `entrada/mascara` (new) - funções puras: se o e-mail digitado tem formato válido (o sinal no campo) e a forma mascarada da confirmação
4. "Entrar" -> `api.entrar` (exists) -> `POST /api/entrar` (exists) - abre a sessão ou devolve 401 com a mensagem de hoje
5. out: a sessão aberta vai para o `App` (exists), como hoje; "Primeiro acesso", "Lembrar-me", "Enviar link", SSO e Google não mandam pedido nenhum

```mermaid
flowchart LR
    A["1. App (exists)"] --> E["2. Entrada (exists)"]
    E -->|"Entrar"| P["4. api.entrar (exists)"]
    P --> S["POST /api/entrar (exists)"]
    S -->|"sessão"| A
    E -->|"Enviar link"| M["3. entrada/mascara (new)"]
    E -->|"e-mail digitado"| V["3. entrada/email (new)"]
    M -->|"e-mail mascarado"| E
```

```mermaid
stateDiagram-v2
    [*] --> Entrar
    Entrar --> PrimeiroAcesso : seletor "Primeiro acesso"
    PrimeiroAcesso --> Entrar : seletor "Entrar" ou "Voltar para a entrada"
    Entrar --> Recuperar : "Esqueci a senha"
    Recuperar --> Verifique : "Enviar link" com e-mail válido
    Recuperar --> Entrar : "Voltar para o login"
    Verifique --> Entrar : "Voltar para o login"
    Entrar --> [*] : "Entrar" com 200
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | nada muda de sentido; "Primeiro acesso" na entrada é vitrine e não mexe na marca "primeiro acesso pendente" de Usuários |
| stored data | nothing to migrate |
| readers | o texto que descreve a entrada: PRD (linha 33 e a lista de vitrine), `README.md` (linha 103), `docs/03-sistema.md` (linha 39), `docs/glossario-e-decisoes.md` (linhas 21 e 67), `CHANGELOG.md` (conforme a pergunta de entrada no `main`) |

Data: none - a entrada não lê nem grava nada além do que já faz.

## Surface

None - nothing consumed outside. `POST /api/entrar` não muda.

## Landing

None - a função pura com teste pelo `node --test` já é o padrão da AD-091, a tela é reversível no diff, e nada persiste.

- Nothing else in this change is hard to reverse

## Criteria

### S1: entrar pela tela nova (P1)

A pessoa abre o produto sem sessão, vê a entrada na composição do "Centralizado" e entra como hoje.

**Acceptance Criteria**

1. WHEN a pessoa abre o produto sem sessão, no claro, em 1440 px, THEN o sistema SHALL mostrar a entrada na composição de `.specs/features/entrada-showcase/captures/showcase-centralizado-1440-claro.png`, com as diferenças de `## Differences from the source`: fundo pontilhado com dois brilhos, cartão centrado de até 440 px com o símbolo centrado no topo e "Chat corporativo com switch" embaixo dele, o seletor "Entrar" e "Primeiro acesso" com "Entrar" ativo, o título "Bem-vindo(a) de volta" e embaixo "Entre com seu e-mail e senha.", "E-mail", "Senha", a linha com "Lembrar-me" à esquerda e "Esqueci a senha" à direita, o botão "Entrar", o divisor "ou continue com" e "Entrar com SSO" e "Entrar com Google" lado a lado
2. WHILE o tema é escuro, WHEN a pessoa abre a entrada, THEN o sistema SHALL mostrar a composição de `captures/showcase-centralizado-1440-escuro.png`: fundo grafite com os mesmos pontos e brilhos, cartão escuro e "Esqueci a senha" em amarelo sobre o cartão escuro
3. WHEN a pessoa abre a entrada em 390 px THEN o sistema SHALL mostrar o mesmo cartão em uma coluna, como em `captures/showcase-centralizado-390-claro.png` (sem a barra do showcase), sem rolagem lateral, com "Entrar com SSO" e "Entrar com Google" lado a lado ou empilhados, sem texto cortado
4. WHEN a pessoa digita um e-mail e uma senha certos e usa "Entrar" THEN o sistema SHALL mandar um único `POST /api/entrar` com `email` sem espaços nas pontas e `senha`, mostrar "Entrar" carregando enquanto espera e abrir o produto com a sessão devolvida, como hoje
5. IF `POST /api/entrar` devolve erro THEN o sistema SHALL mostrar no topo do formulário um aviso de erro com a mensagem da API (ou "Não foi possível entrar agora." quando não há mensagem), apagar só o campo da senha e manter o e-mail
   - senha errada → aviso com a mensagem de 401 de hoje, e-mail no campo, senha vazia; API fora do ar → "Não foi possível entrar agora."
6. IF a pessoa usa "Entrar" com o e-mail ou a senha vazios THEN o sistema SHALL mostrar "Informe seu e-mail." ou "Informe sua senha." no campo e não mandar pedido
7. WHEN a pessoa digita um e-mail no formato `nome@dominio.tld` THEN o sistema SHALL mostrar o sinal de e-mail válido no fim do campo, e SHALL tirá-lo quando o formato deixar de valer, sem tirar o foco do campo
8. WHEN o `App` passa um aviso (sessão encerrada, pessoa desativada) THEN o sistema SHALL mostrá-lo no topo do formulário como aviso informativo, como hoje
9. WHEN a pessoa abre a entrada no produto de exemplo THEN o sistema SHALL trazer o e-mail de `EMAIL_ENTRADA_EXEMPLO` no campo e descontar a altura da faixa do exemplo, como hoje
10. WHEN a pessoa marca ou desmarca "Lembrar-me" THEN o sistema SHALL mudar só a caixa: o pedido de "Entrar", o cookie e o prazo da sessão ficam iguais aos de hoje (AD-099); a caixa abre marcada
11. WHEN a pessoa usa "Entrar com SSO" ou "Entrar com Google" THEN o sistema SHALL não mandar pedido nenhum e não mudar a tela (AD-067)
12. The entrada SHALL não mostrar o painel de contas de demonstração nem as frases das senhas de teste que `captures/showcase-centralizado-1440-escuro-contas.png` desenha (AD-101), e SHALL deixar a composição de `captures/entrada-hoje-1440-claro.png`: fundo preto, símbolo ao lado do nome e "Esqueci minha senha" centrado no fim do cartão
13. WHILE o navegador pede movimento reduzido, WHEN a pessoa erra a senha ou troca de passo, THEN o sistema SHALL mostrar o resultado sem tremer o cartão e sem deslizar o passo

### S2: "Primeiro acesso" e a recuperação (P1)

A pessoa abre os passos de vitrine do cartão e volta para "Entrar".

**Acceptance Criteria**

14. WHEN a pessoa usa "Primeiro acesso" no seletor THEN o sistema SHALL trocar o conteúdo do cartão, deslizando, pelo título "Primeiro acesso", a frase "Seu acesso é criado pelo administrador. Use o e-mail e a senha que ele passou para entrar." e o botão "Voltar para a entrada", sem formulário e sem pedido (AD-098)
15. WHEN a pessoa usa "Voltar para a entrada" ou "Entrar" no seletor THEN o sistema SHALL voltar ao passo "Entrar" com o seletor em "Entrar" e o e-mail que estava no campo
16. WHEN a pessoa usa "Esqueci a senha" THEN o sistema SHALL mostrar, sem o seletor, o título "Recuperar senha", a frase "Informe o e-mail da sua conta e enviaremos um link de redefinição.", o campo "E-mail" com o e-mail que estava digitado, "Enviar link" e "Voltar para o login" (AD-100)
17. IF a pessoa usa "Enviar link" com o campo vazio ou fora do formato de e-mail THEN o sistema SHALL mostrar "Informe seu e-mail" ou "E-mail inválido" no campo e ficar no passo
18. WHEN a pessoa usa "Enviar link" com um e-mail válido THEN o sistema SHALL mostrar "Verifique seu e-mail", a frase "Se houver uma conta para <e-mail mascarado>, você receberá um link para criar uma nova senha." e "Voltar para o login", sem mandar pedido nenhum e sem gravar nada (AD-100)
19. The `mascararEmail` (`web/src/entrada/mascara.ts`) SHALL devolver a primeira letra do nome, quatro asteriscos, `@` e o domínio inteiro
    - `ana@empresa.ficticia` → `a****@empresa.ficticia`; `x@b.co` → `x****@b.co`; ` Ana@Empresa.Ficticia ` → `A****@Empresa.Ficticia` (pontas sem espaço, caixa mantida)
20. WHEN a pessoa usa "Voltar para o login" na recuperação ou na confirmação THEN o sistema SHALL voltar ao passo "Entrar" com o seletor em "Entrar" e o e-mail que estava no campo da recuperação

### S3: o texto que descreve a entrada (P2)

Quem lê o PRD e os documentos encontra a entrada que a tela mostra.

**Acceptance Criteria**

21. The PRD SHALL dizer, na vitrine da entrada, que "Primeiro acesso" mostra só a frase da AD-098, que "Lembrar-me" é vitrine sem efeito, que "Esqueci a senha" abre a recuperação e que "Enviar link" mostra "Verifique seu e-mail" sem que nenhum e-mail saia; a emenda passa pela skill `tlc-prd`
22. The `README.md`, o `docs/03-sistema.md` e o `docs/glossario-e-decisoes.md` SHALL dizer o mesmo que o PRD sobre a entrada, com "Esqueci a senha" no lugar de "Esqueci minha senha"
23. WHEN `python -m pytest` roda THEN o sistema SHALL executar `tests/web/entrada.test.mjs` pelo `node --test`, e `tests/test_vitrine_catalogo.py` SHALL listar os três arquivos de teste do Node

## Design

**Elemento focal.** O cartão centrado: o símbolo amarelo no topo e "Bem-vindo(a) de volta" se leem em dois segundos, e o botão amarelo "Entrar" é a única ação cheia da tela.

**Padrões do showcase compostos** (copiados, nunca importados):

- `showcase/src/pages/Login.tsx:722-755` (`CenterLayout`): o fundo com `colorBgLayout`, dois `radial-gradient` de brilho e um de pontos em 22 px; o `Card` de `maxWidth: 440`, `boxShadowSecondary`, corpo `32px 28px` em coluna centrada; o `BrandMark` de 48 px com o texto secundário de 12 px embaixo. No produto, as cores saem de `palette` e `tint` de `web/src/theme/` (o `web/` não tem `useAccents`; o builder usa os tons da paleta que já existem, sem hex novo). Sem o rodapé (AD-101). Sem o padding de 88 px do topo, que no showcase abre espaço para a barra de troca de layout, que não existe no produto.
- `Login.tsx:516-571` (`AuthForm`): o `Segmented` `block` "Entrar"/"Primeiro acesso" só nos passos "Entrar" e "Primeiro acesso"; o contêiner com `overflow: hidden` e a margem de 4 px que preserva o anel de foco; a troca de passo com `AnimatePresence mode="wait"` e o slide para o lado do passo.
- `Login.tsx:79-88` (`StepTitle`): título `h1` de 26 px e o texto secundário.
- `Login.tsx:94-274` (`LoginStep`): o aviso no topo, o e-mail com o sinal de válido no `suffix` sempre presente, a senha, a linha `Flex` `space-between` com "Lembrar-me" e "Esqueci a senha" (`Button type="link" size="small"`), "Entrar" `block` grande, o `Divider plain` "ou continue com" e a `Row` de botões com o leve subir no hover. Sem `Collapse` de contas e sem as frases de senha de teste (AD-101).
- `Login.tsx:468-513` (`RecoverStep`): o passo de recuperação e o `Result` com `MailOutlined` da confirmação, sem a espera fingida de 800 ms (ver `## Assumptions`).

**Motion** (`motion/react`, nunca `framer-motion`; a skill `motion` antes de escrever):

- entrada da página: `usePageVariants` de hoje, que já respeita o movimento reduzido;
- troca de passo: slide horizontal de 48 px com `AnimatePresence`, como `Login.tsx:68-72`; com movimento reduzido, troca sem deslizar;
- erro: tremor do formulário com `useAnimate`, como `Login.tsx:107-110`, desligado com `useReducedMotion`;
- sinal de e-mail válido: escala com mola, `bounce: 0`, como `Login.tsx:174-185`;
- hover dos botões SSO e Google: `y: -2` com mola, como `Login.tsx:217`.
Nada disso reanima componente do antd.

**Estados.**

- carregando: o botão "Entrar" com `loading` e o formulário desabilitado. Não há dado a buscar antes de a tela aparecer, então não há `Skeleton`;
- erro: o `Alert` de erro no topo do formulário, por bloco;
- aviso: o `Alert` informativo de `notice`;
- vazio: não se aplica, porque a tela não lista nada;
- foco: anel de foco visível em todo campo, link e botão, com a margem de 4 px do contêiner;
- claro e escuro: pelo modo salvo do tema, sem chave na tela (a chave do showcase é da barra de demonstração dele).

## Out of scope

| Excluded | Why |
| --- | --- |
| Cadastro pelo "Primeiro acesso", troca de senha, código de verificação (OTP) | PRD: cadastro é do administrador; troca de senha e senha provisória ficam para depois da banca (AD-098) |
| "Lembrar-me" com efeito no cookie | AD-099: vitrine sem efeito |
| Envio de e-mail de recuperação | AD-100 e PRD: nenhum e-mail sai |
| Contas de demonstração, senha de teste na tela, "Diretório", "Portal do aluno", rodapé | AD-101 |
| Barra do showcase ("Voltar ao showcase", troca de layout, chave do modo escuro) | é a moldura de demonstração do showcase, não a tela |
| Layouts "Dividido" e "Cartão escuro" | o autor pediu o "Centralizado" |
| Mexer no `showcase/` | CLAUDE.md: só abrir e consultar |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Texto de exemplo nos campos | Sem placeholder em "E-mail"; "Sua senha" em "Senha" | o do showcase usa o domínio da origem, e um e-mail inventado no campo confunde quem vai digitar o do elenco | y |
| Espera antes da confirmação | sem espera fingida: "Enviar link" mostra a confirmação na hora | uma espera de 800 ms finge um pedido que não existe | y |
| Mensagens de validação | as de hoje no "Entrar" ("Informe seu e-mail.", "Informe sua senha."); as do showcase na recuperação ("Informe seu e-mail", "E-mail inválido") | o "Entrar" mantém o que a pessoa já via; a recuperação vem inteira do showcase (AD-100) | y |
| Larguras | 1440 e 390 px, claro e escuro | são as larguras das capturas e das rodadas anteriores | y |
| Capturas fora do git | `.specs/features/entrada-showcase/captures/` entra no `.gitignore` | CLAUDE.md: saída do Playwright e o showcase não entram no git; as capturas mostram o showcase | y |

**Open questions:** none - all resolved or logged above. A de entrada no `main` foi apresentada com a recomendação e fechada com a aprovação do plano: o build vai na branch `entrada-showcase`, um commit por fatia; o `main` avança e a tag `v1.0` se move só com o sim do autor para cada ato, e só se as três fatias estiverem prontas e usadas no navegador antes da banca; senão, a branch espera a banca, e o `CHANGELOG.md` só ganha a linha da entrada junto com o avanço do `main`.

## Differences from the source

| Source shows | Product shows | Confirmed |
| --- | --- | --- |
| "CRM Showcase · Painel acadêmico" sob o símbolo | "Chat corporativo com switch" | y - AD-101 |
| "Acesse o painel acadêmico com sua conta institucional." | "Entre com seu e-mail e senha." | y - AD-101 |
| "SSO institucional", "Diretório", "Portal do aluno" | "Entrar com SSO" e "Entrar com Google" | y - AD-101 |
| painel "Contas de demonstração (perfis do acervo)" e as frases das senhas de teste | nada | y - AD-101 |
| rodapé "© 2026 CRM Showcase · Ambiente de demonstração · dados fictícios" | nada | y - AD-101 |
| "Primeiro acesso" abre o cadastro com senha, perfil, termos e código | "Primeiro acesso" mostra só a frase e "Voltar para a entrada" | y - AD-098 |
| "Lembrar-me" | "Lembrar-me", sem efeito | y - AD-099 |
| a entrada que aceita qualquer e-mail e mensagens de bloqueio, convite e conta inativa | o pedido e as mensagens de hoje do `switch` | y - AD-101 (nenhuma rota nova) |

## Sources

- Pedido do autor de 13/12/2026, item 122 do `STATE.md`, e o `request.md` desta rodada - binding - seguir a tela de entrada "Centralizado" do showcase
- ![Centralizado, claro, 1440](captures/showcase-centralizado-1440-claro.png) - binding - a composição no claro; aberta em 14/12/2026 no servidor do showcase
- ![Centralizado, escuro, 1440](captures/showcase-centralizado-1440-escuro.png) - binding - a composição no escuro
- ![Centralizado, escuro, contas abertas](captures/showcase-centralizado-1440-escuro-contas.png) - binding - o painel que sai (AD-101)
- ![Centralizado, claro, 390](captures/showcase-centralizado-390-claro.png) - binding - a coluna no celular; a barra no topo é do showcase
- ![Entrada de hoje, 1440](captures/entrada-hoje-1440-claro.png) - referência do que muda, não binding
- `showcase/src/pages/Login.tsx` - binding - o código da composição, linhas citadas em `## Design`
- PRD, linhas 32, 33 e 100 - binding - entrada com senha, vitrine da entrada, troca de senha fora

Componentes e props, conferidos nos tipos instalados do `web/` (`antd` 6.7.0, `@ant-design/icons` 6.3.4, `motion` 13.4.4) ou no uso de hoje:

| Componente e prop | Onde foi confirmado |
| --- | --- |
| `Segmented` `block`, `options`, `value`, `onChange` | `web/node_modules/antd/es/segmented/index.d.ts:35-39` |
| `Card` `styles.body` | `web/node_modules/antd/es/card/Card.d.ts:27`; já em `Entrada.tsx` |
| `Alert` `title`, `type`, `showIcon`, `role` | `web/node_modules/antd/es/alert/Alert.d.ts:48`; já em `Entrada.tsx` |
| `Result` `icon`, `title`, `subTitle`, `extra` | `web/node_modules/antd/es/result/index.d.ts:37-41` |
| `Divider` `plain` | `web/node_modules/antd/es/divider/index.d.ts:39` |
| `Checkbox` `checked` por `Form.Item valuePropName="checked" noStyle` | `checkbox/Checkbox.d.ts:9`; `form/FormItem/index.d.ts:21` |
| `Flex` `vertical`, `justify`, `align` | `web/node_modules/antd/es/flex/interface.d.ts:8`; já em `Entrada.tsx` |
| `Form`, `Form.Item` `rules` `type: "email"`, `Form.useWatch`, `Input` `suffix`, `Input.Password`, `Button` `loading`/`block`/`type="link"`, `Row`/`Col`, `Typography`, `theme.useToken` | já em `Entrada.tsx`; `useWatch` em `web/node_modules/antd/es/form/index.d.ts:16`; `type: "email"` em `web/node_modules/@rc-component/form/lib/interface.d.ts:25` |
| ícones `MailOutlined`, `LockOutlined`, `KeyOutlined`, `LoginOutlined`, `CheckCircleFilled`, `ArrowLeftOutlined` | `@ant-design/icons` 6.3.4; os quatro primeiros já em `Entrada.tsx`; `CheckCircleFilled.d.ts` e `ArrowLeftOutlined.d.ts` em `web/node_modules/@ant-design/icons/es/icons/` |
| `AnimatePresence`, `motion.div`, `useAnimate`, `useReducedMotion` | `motion` 13.4.4; `AnimatePresence` já em `web/src/components/Shell.tsx`; `useAnimate` exportado em `web/node_modules/framer-motion/dist/index.d.ts`, que o `motion/react` reexporta |
