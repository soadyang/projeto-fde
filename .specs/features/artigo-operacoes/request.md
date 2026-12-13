# Pedido: o artigo de "Operações" nas frases do front

Pedido do autor, em 13/12/2026, como veio:

```
Ler o CLAUDE.md, o .specs/STATE.md (item 114 e as AD ativas, em especial AD-083 e AD-084) e o switch/mudanca.py:49-66.

Corrigir o "do Operações" antes da tag v1.0, pelo tlc-spec-lean: Plan, Build, Review.

O problema:
O front monta frases com "do/no/ao {setor}" sem a regra de artigo que o switch já tem (_sem_artigo, _do, _no, _ao em switch/mudanca.py). Para "Operações" sai "do Operações" no lugar de "de Operações". Na sessão anterior foram contadas 9 ocorrências de (do|no|ao) ${...setor} em web/src: 8 em web/src/pages/Pessoas.tsx (avisos de "Salvar", de desativar, o modal de desativar, o de criar) e 1 em web/src/pages/Inicio.tsx. Primeiro fazer uma busca mais larga ("O gestor do ...", frases montadas no front com o nome do setor), em todo web/src.

Ordem:
1. Salvar este pedido, como veio, no request.md de uma rodada nova em .specs/features/.
2. A regra tem de ficar onde o pytest alcança (o front não tem script de teste). Se isso pedir campo novo na API ou mudar o formato de uma resposta, é porta sem volta: me perguntar com a recomendação antes de mostrar o plano. Se couber em até três arquivos sem porta sem volta, pode pular o plan.md e seguir só com o request.md.
3. Se houver plan.md: rodar validate_plan.py, mostrar o plano e esperar minha aprovação por escrito.
4. Build: testes novos antes do código, vendo que falham. Nenhum teste existente muda sem me perguntar.

Cada fatia só fecha com tudo isto passando:
- python -m pytest com SWITCH_DB_PATH apontando para um arquivo temporário
- npm run typecheck e npm run build em web/
- a tela usada no browser pelo Playwright MCP, numa porta de teste (8050 ou outra livre), com banco temporário e dado sintético: mudar alguém de Operações de setor, desativar alguém de Operações e ver o Início de quem é de Operações. Em 1440 e 390 px, claro e escuro: clicar, escolher e salvar, não basta a captura do primeiro paint.
Depois, commit da fatia com push no main (AD-040). Mensagem em pt-BR, passada pela humanizer, citando a fatia e os critérios. Antes do commit: git status e procurar os nomes da origem no stage.

Depois do build:
- Escrever "**Review:** sent at <hash>" no plan.md (ou no request.md) e mandar a revisão a um subagente novo do Opus 5.5, com o prompt fixo de references/review.md. O veredito vai em review.md.
- Um passe de correção, com a linha "**Fix pass:**", commit e push. Achado que muda decisão de produto vem para mim antes.
- Conferir se o docs/06-case.md cita algum texto mudado. Se citar, me avisar antes de reimprimir o PDF.
- Registrar um item novo no STATE com o que foi rodado, o que não foi e os próximos passos. Commit e push.

Não fazer:
- abrir o data/switch.db ou o .env
- tocar nas portas 8000/8001 ou nos contêineres (reconstruir as imagens só com o meu sim, depois)
- criar a tag v1.0
- abrir pull request
```
