# readme-compose

## Request

Pedido do autor, em 14/12/2026, depois da S5 da rodada `pendencias-aulao`:

> pode fazer a rodada curta do README agora

O escopo é o que a S5 achou e o agente listou na mensagem anterior, aceita pelo autor com o pedido acima: o README diz onde o administrador põe o teto do setor e o gestor dá o limite da pessoa (sem isso a rota forte não responde num banco novo), que o administrador não tem chat, de onde vêm os números de "Indicadores" e como acompanhar o download do modelo. A lista completa está em `.specs/features/pendencias-aulao/clone-limpo.md`, seção "O que o README não disse".

Rodada curta (critério 40 do plano `pendencias-aulao`): até três arquivos, sem porta sem volta, sem `plan.md`.

## Decisions

- Só o README muda; o comportamento do produto não muda. O banco novo continua sem teto e sem limite, como o PRD e o handover descrevem: quem define é o administrador e o gestor.
- A tabela em markdown que saiu com os pipes crus na resposta da rota forte não entra: é código da tela, não README. Fica anotada no `STATE.md`.
- O caso sem GPU não entra: não foi testado, e o README não afirma o que não foi visto.
- O espaço em disco escrito no README é a soma dos tamanhos vistos em 14/12/2026 (`docker images` e o log do `ollama-pull`), não uma medição numa máquina sem nada baixado.

## Criteria

1. WHEN a pessoa lê "Como rodar" THEN o README SHALL dizer que num banco novo nenhum setor tem teto e ninguém tem limite, que a rota forte volta com a mensagem de `switch.limits` até lá, que as rotas de número e simples não passam pelo limite, e onde se define cada um: o teto em Configurações > Limites, pelo administrador, e o limite em Equipe > Limites, pelo gestor do setor, o dele inclusive; os nomes do menu SHALL ser os de `web/src/routes.tsx`.
2. O README SHALL dizer que o administrador não tem chat e que, para perguntar, ele troca para um colaborador, também no exemplo do 8001.
3. A seção "Indicadores" SHALL dizer que o banco preparado em 09/12/2026 não vem com o repositório e que, num clone novo, a tela começa sem uso.
4. "Como rodar" SHALL dizer o tamanho do download do modelo, quanto disco a primeira subida toma e o comando que acompanha o `ollama-pull`.
5. Um teste em `tests/test_readme.py` SHALL falhar se qualquer um dos itens 1 a 4 sair do README.

**Review:** sent at 4a72d8c, a fresh sub-agent with request.md and the diff 2ee0d65..4a72d8c; verdict in review.md
**Fix pass:** done - os testes passam a conferir as frases inteiras do README e as abas "Limites" dos grupos Configurações e Equipe no `MENU` (achado 1); a frase do bloqueio da rota forte dá a mensagem de cada perfil, as três vindas de `switch.limits` (achado 2); os 17 GB passam a dizer que são a soma dos tamanhos vistos no ensaio, contando as imagens do switch, e pedem folga (achado 3); o `STATE.md` ganha o item 147 com a tabela de pipes crus (achado 4); a frase da Renata vai para depois de "Ele é só de leitura." (achado 5).
