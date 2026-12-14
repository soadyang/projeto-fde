# Request: entrada-showcase

Pedido do autor em 14/12/2026, literal:

> Rodada nova do tlc-spec-lean: a tela de entrada (login) seguindo a tela "Centralizado" do showcase. O pedido está registrado no item 122 do .specs/STATE.md. Leia esse item primeiro, e também o CLAUDE.md, o CLAUDE.local.md e o DESIGN.md. A vitrine já fechou (itens 123 e 124 do STATE), então a rodada pode começar.
>
> O que fazer:
> 1. Abrir a feature em .specs/features/ (por exemplo entrada-showcase), com o request.md e uma branch nova a partir do main.
> 2. Ler o showcase/INDEX.md e abrir a tela "Centralizado". Comparar lado a lado no navegador com a entrada de hoje: a composição inteira, não só as peças.
> 3. Antes do plano, conferir no PRD o que ele diz sobre cadastro, troca de senha e os botões "Entrar com SSO" e "Entrar com Google" (vitrine). Depois, me perguntar, com a sua recomendação, o que fazer com o que o showcase desenha e o produto não tem: "Primeiro acesso", "Lembrar-me", "Esqueci a senha" e as contas de demonstração recolhidas.
> 4. Escrever o plan.md com as seções Design e Sources e pedir a minha aprovação.
>
> Limites:
> - antd 6 com as props conferidas nos tipos instalados; nada de hex solto nem do azul do antd; sem emoji.
> - Segredo e senha nunca aparecem no chat nem no repositório.
> - Nenhum nome da origem em arquivo versionado.
> - O .mcp.json modificado é meu e não entra em commit.

Pedido anterior, registrado no item 122 do `.specs/STATE.md` (13/12/2026): "a tela de login atual, eu ja tinha pedido para seguir o showcase. vc nao prestou atenção." Veio com duas imagens: a entrada de hoje e a tela de entrada "Centralizado" do showcase. As imagens não foram guardadas no repositório; as capturas desta rodada ficam em `captures/`.

## Fonte

- Tela de entrada do showcase, layout "Centralizado" (`showcase/src/pages/Login.tsx`), aberta no navegador. Binding: o autor pediu para seguir.
- Entrada de hoje: `web/src/pages/Entrada.tsx`.
