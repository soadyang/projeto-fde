Verdict: approved with reservations

Revisão de 2ee0d65..4a72d8c contra `request.md` e `pendencias-aulao/clone-limpo.md` ("O que o README não disse"). Revisor: subagente novo, que não escreveu o código.

## O que foi verificado

Rodado:
- `python -m pytest tests/test_readme.py -q`: 11 passed.
- Mutação do README na worktree, uma por vez, com cópia de segurança e volta ao original depois de cada uma (`cmp` confirmou o README igual ao commit no fim, `git status` limpo). Resultado na tabela do achado 1.

Só lido (sem rodar o app, sem Docker, sem abrir `data/switch.db`):
- `switch/limits.py:5-8,113-125` (`forte_block` e as mensagens), `switch/api.py:210-222,441-450` (o limite só é conferido quando `decision.route == "forte"`), `switch/api.py:679-697` (`put_limit`: só gestor, mesmo setor, alvo não admin; o próprio gestor passa), `switch/api.py:908-915` (`_chatter`: admin recebe 403 no chat), `switch/api.py:590,722` (teto e bônus de setor só pelo admin).
- `web/src/routes.tsx:16,44-51`: "Chat" só para colaborador e gestor; admin tem "Configurações" com a aba "Limites"; gestor tem "Equipe" com a aba "Limites". Os nomes do menu batem.
- `switch/store.py:28` (Ana Lima, colaboradora do Financeiro), `switch/exemplo.py:43,52` (Renata Campos admin; Beatriz Rocha colaboradora do Financeiro).
- `.gitignore:7` (`data/*`), `switch/indicators.py:18` ("Ainda não medido.").

Todas as afirmações novas do README conferem com o código, salvo o achado 2.

## Achados

1. `tests/test_readme.py:90-124` — os testes pegam a remoção das frases-marca, mas não a troca do sentido. Critérios 1, 2 e 3 têm partes sem teste. Prova (cada mutação manteve 11 passed):
   - `README.md:106`: trocar os papéis ("até o gestor pôr o teto do setor, em Equipe > Limites, e o administrador dar o limite ... em Configurações > Limites") passa, porque o teste só procura as duas strings de menu, não quem define o quê.
   - `README.md:106`: tirar ", o dele inclusive," passa (critério 1 pede que o gestor define o próprio limite).
   - `README.md:104`: trocar "para perguntar, ele usa "Trocar de pessoa" e passa a um colaborador, como a Ana Lima" por "ele pergunta pelo chat normalmente" passa (critério 2 pede a troca para um colaborador).
   - `README.md:112`: tirar "troque para uma pessoa do Financeiro, como a Beatriz Rocha" passa.
   - `README.md:32`: trocar "num clone novo a tela começa sem uso" por "num clone novo a tela já vem com estes números" passa (critério 3 pede "começa sem uso"; o teste só olha "num clone novo").
   - O teste de rotas confere que `label: "Limites"`, `"Configurações"` e `"Equipe"` existem em `routes.tsx`, mas não que "Limites" é aba de "Configurações" (admin) e de "Equipe" (gestor).
   O critério 5 ("SHALL falhar se qualquer um dos itens 1 a 4 sair do README") fica cumprido só em parte. Gravidade: média. Sugestão: procurar as frases inteiras ("o administrador pôr o teto do setor, em Configurações > Limites", "o gestor do setor dar o limite", "o dele inclusive", "passa a um colaborador", "a tela começa sem uso") e conferir no `MENU` de `routes.tsx` que "Limites" está nas abas dos dois grupos.

2. `README.md:106` — "A rota forte responde "Seu gestor ainda não definiu o seu limite."" vale só para o colaborador. Para o gestor, num banco novo, `forte_block` (`switch/limits.py:113-118`) devolve primeiro `NO_CAP` ("O administrador ainda não definiu o teto do setor.") e, com teto e sem limite, `GESTOR_NO_LIMIT` ("Defina seu limite na página de limites antes de usar a rota forte."). Quem trocar para um gestor (Carla, por exemplo) e testar a rota forte vê outra frase que a do README. Gravidade: baixa. Sugestão: "responde ao colaborador "Seu gestor ainda não definiu o seu limite."" ou citar as três frases.

3. `README.md:72` — "somado às imagens do Ollama e do LiteLLM, são perto de 17 GB de disco". O `request.md` declara que é soma de tamanhos vistos, não medição numa máquina vazia; o README não diz isso e lê como medida. Não deixa claro se conta as imagens do `switch` e do `switch-exemplo` que o `--build` cria. O ensaio que motivou a rodada encheu o disco na primeira tentativa (`clone-limpo.md:62`), e o README não sugere folga. "Perto de" sinaliza aproximação, então não é desonesto, mas pode ser mais exato. Não verificável aqui (Docker fora do escopo). Gravidade: baixa. Sugestão: "perto de 17 GB, pela soma dos tamanhos vistos no ensaio; deixe folga".

4. `request.md` Decisions, 2ª linha — diz que a tabela com pipes crus "Fica anotada no `STATE.md`". O diff não toca `.specs/STATE.md` e `grep -n "pipes" .specs/STATE.md` não acha nada. Pode estar previsto para o fechamento da rodada; se não, a decisão fica sem registro. Gravidade: baixa (registro, não produto).

## Cobertura do clone-limpo.md

- Item 1 (teto e limite, o único que impediu um passo): coberto em `README.md:106`, com a ressalva do achado 2.
- Item 2 (Indicadores do banco preparado): coberto em `README.md:32`.
- Item 3 (admin e Renata sem chat): coberto em `README.md:104` e `:112`.
- Item 4 (download, tempo, disco, comandos; a entrada abre antes do modelo): coberto em `README.md:72`.
- Item 5 (sem GPU): fora por decisão registrada no `request.md`.
- Tabela com pipes crus: fora por decisão, mas o registro no `STATE.md` ainda não existe (achado 4).

## Texto

O pt-BR está claro para quem só tem o README: diz o que acontece, por quê e onde clicar, com os nomes do menu como aparecem na tela. A frase do 8001 entra antes de "Ele é só de leitura.", e "Ele" passa a parecer que se refere à Beatriz e não ao produto de exemplo (`README.md:112`). Gravidade: baixa; mover a frase da Renata para depois de "Ele é só de leitura." ou trocar "Ele" por "O exemplo".
