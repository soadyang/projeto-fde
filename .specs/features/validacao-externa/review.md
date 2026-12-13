# Revisão: validacao-externa

Revisor: subagente novo (Opus 5.5), que não escreveu o código. Escopo: os sete commits depois de `7303a5d` (`6637d08` S1 a `6e20080` S7) e o que estava sem commit (só a linha `**Review:** sent at 6e20080` do `plan.md`). A régua é o `request.md` (frase por frase), o `plan.md` (35 critérios) e as AD-078 a AD-081.

## Veredito

**Aprovado com correções.** Os seis achados altos e médios do pedido estão corrigidos e passam rodando: na API, nos testes e no browser. Os baixos que o autor aceitou também entraram. Ficam um achado médio, de texto na tela, que o próprio plano especificou assim (P1), e quatro baixos, sendo três de força de teste (P2 a P5). Nenhum achado reabre uma decisão do autor.

## O que foi rodado

- `python -m pytest` na raiz, com `SWITCH_DB_PATH` num arquivo temporário: **1072 passed** (4min59s). Antes da rodada eram 1037. Nenhum teste existente mudou: o `git diff --stat 7303a5d..HEAD -- tests/` só tem arquivos novos.
- `cd web && npm run typecheck` (`tsc -b`): sem erro.
- `docs/06-case.pdf`: lido com `pypdf`. São 3 páginas. Os metadados (`/Title Case`, `Skia/PDF`, 13/12/2026) não trazem caminho local, e os bytes não contêm `Users` nem `file:`. O texto bate palavra por palavra com o `docs/06-case.md`, sem link e sem crase; a única diferença é o cabeçalho de uma tabela ("Premissa Valor Tipo").
- `grep` de "12/12" em `README.md`, `CHANGELOG.md` e `docs/*.md` (fora a análise de 02/12, que o plano exclui): sobram só a linha de 02/12 do glossário, marcada "Substituída em 10/12", e a linha de 02/12 do CHANGELOG, que diz "data retirada em 10/12". A linha de versão diz 13/12/2026 em 01, 02, 04, 06, no Checklist e no glossário.
- `git diff 7303a5d..HEAD` procurado pelos termos da origem: nada.
- Browser: Playwright MCP, Chromium. As capturas ficaram em `C:\Users\Yang Oliveira\AppData\Local\Temp\claude\s\353227871175\scratchpad\rev\`, fora do repositório, e o `.playwright-mcp/` está no `.gitignore`. O `git status` terminou só com o `plan.md` da linha de revisão.

### Bancos e portas

- **8050** (medido, sem cotação): só entrei como administrador e li o Simulador e a API. Não houve escrita além da sessão.
- **8051** (exemplo): entrei como Renata e, numa segunda sessão, como Leonardo (o pendente), que depois saiu. Pela própria regra da S2, isso não grava nada em `users`. Não houve outra escrita.
- **8052**: cópia descartável que eu subi com o `serve.py` da tarefa, com `SWITCH_DEMO=1`, `SWITCH_USD_BRL=5.6696` e um banco novo em `scratchpad\rev\brl.db`. Todo estado que os dados não tinham foi criado aqui:
  - a "Outra Admin" criada, trocada para a Ana e rebaixada;
  - uma pergunta da Helena pelo gateway falso, a Lúcia desativada e a Helena movida para o RH;
  - teto, limite e bônus no Jurídico para Carla e Diego, e a Carla movida;
  - uma imagem PNG transparente sintética no avatar do administrador.
- Nenhuma resposta foi simulada no browser.
- As portas 8000 e 8001, o `data/switch.db` e o `.env` não foram tocados.

## Capturas

A pasta `.specs/features/validacao-externa/captures/` não existe, e o plano diz por quê: "Differences from the source: None - o pedido não traz captura de tela a seguir: as capturas do relatório mostram os defeitos, não a tela esperada". Por isso as telas foram conferidas contra a seção `## Design` e contra os critérios, nos tamanhos do pedido (1440 e 390 px), no claro e no escuro. O tema muda pelo botão do cabeçalho, não por `prefers-color-scheme`.

## O pedido, frase por frase

| Frase do pedido | Onde ficou | Resultado |
| --- | --- | --- |
| Ler o STATE (101 a 104, AD-061) e o relatório; conferir cada achado antes de aceitar | A tabela "Conferência dos achados" do plano, com "rodado" ou "lido" em cada linha | Feito na sessão do plano. Os achados 8 e 12.2 a 12.5 saíram com o motivo |
| 1 Alta: admin rebaixado segue na sessão do atalho | S1, `Store.session_user` | Corrigido. Rodado (abaixo) |
| 2 Média: gestor movido vê "Nenhuma pergunta" | S3, `switch/inicio.py` | Corrigido. Rodado |
| 3 Média: exemplo grava `first_login_at` | S2, `create_app` | Corrigido, e também o achado a mais (a sessão por senha derrubava a marca). Rodado |
| 4 Média: bônus de outro mês acompanha a pessoa | S4, `update_person`, `account`, `snapshot`, `_decidir` | Corrigido conforme a AD-079. Rodado |
| 5 Média: documentos com "tag de 12/12" e docs/02 sem a fila de 10/12 | S7 | Corrigido, também no Checklist, que o relatório não tinha visto. Lido e testado |
| 6 Média: três textos do Simulador só em dólar | S5 | Corrigido com campos `_real` novos. Rodado. Ver P1 |
| Baixos, só com o sim do autor | S5 (4 casas), S6 (favicon, avatar, rolagem, "Usuários"), S7 (omissões) | Os que o autor aceitou entraram. O e-mail ficou (AD-081) |
| Decisões a perguntar ao autor | AD-078 a AD-081 e as Assumptions marcadas `y` | Feito |
| Cada conserto começa por um teste que reproduz o bug | Sete arquivos de teste novos | Os testes falham sem o conserto (ver "Os testes" abaixo). Não há como provar a ordem dos commits: teste e conserto estão no mesmo commit |
| Nenhum teste existente muda | `git diff --stat` | Cumprido |
| Telas em porta de teste, claro e escuro, 1440 e 390 | — | Conferido por mim, nas 8050, 8051 e 8052 |
| Dado sintético; nada cita a origem | — | Cumprido |
| Um commit por fatia, com push no `main` | 7 commits, S1 a S7 | Cumprido. O push não foi conferido aqui |
| Revisor novo, passe de correção e item novo no STATE | Esta revisão | O passe de correção e o item do STATE ainda faltam. Ver P5 |
| A tag pede sim próprio | — | Nenhuma tag criada (`git tag -l` vazio, conforme o plano) |

## Critérios, rodados

| Critérios | Como | Resultado |
| --- | --- | --- |
| 1, 2, 3, 4, 6 (S1) | 8052: a Outra Admin troca para a Ana e abre a conversa 1. O admin a rebaixa a colaboradora do RH. Na aba que já estava aberta, a sessão pede a conversa e o elenco, e depois a página é recarregada | Antes do rebaixamento: a faixa "Você entrou como Outra Admin e está vendo como Ana Lima." Depois: `GET /api/conversas/1` dá 403 "Esta conversa não é sua.", e `GET /api/elenco` dá 403. Na recarga aparecem "Outra Admin, Colaborador · RH", sem a faixa e sem "Trocar de pessoa". `/api/sessao` devolve `entrou_como: null` e `demo: false` |
| 7, 8 (S2) | 8051: `primeiro_acesso_pendente` do Leonardo antes, com a sessão dele aberta e depois de ele sair. Depois, a tela "Usuários" | `true`, `true`, `true`. A linha dele na tela diz "primeiro acesso pendente" |
| 10, 11, 12, 14 (S3) | 8052: a Helena faz 1 turno simples no Financeiro, a Lúcia é desativada e a Helena é movida para o RH. Depois ela abre o Início | `turnos` = `{0,1,0,total 1}`, igual a `conta.mes.turns`, com `vazio: false` e `setor: rh`. A tela mostra "1 simples · Total: 1 pergunta respondida", sem "Nenhuma pergunta neste mês" |
| 15 a 18 (S4) | 8052: Carla com limite 1.000 e bônus de 500 em 2026-11, 2026-12 e 2027-01; prévia e mudança para o Financeiro. Diego com bônus de 700 em 2027-02; prévia pela tela em 390 px | A prévia da Carla traz "O bônus de 500 tokens de meses seguintes também volta para a reserva do Jurídico.". A do Diego, no modal "Editar pessoa", traz a frase com 700. Depois da mudança, em `/api/uso`, o Jurídico fica com distribuído 1.000 e reserva 9.000 em 2026-11, 2026-12 e 2027-01, só com o Diego, igual à guarda |
| 20, 22 (S5) | 8052, Simulador ao abrir, em 1440 claro | Os três textos idênticos aos da porta do Landing, letra por letra |
| 22 | O mesmo, recalculado com licença 0,21 e 1 pergunta | Os três em real, mas com a frase de P1 |
| 22 | 390 escuro | A frase quebra dentro do bloco, sem rolagem lateral (`scrollWidth` 375) |
| 21, 22 sem cotação | 8050 | As três chaves não vêm, e os três textos ficam em dólar como antes |
| 23 | 8052, Indicadores | "Custo por turno: R$ 0,0533 · US$ 0,0094" |
| 24 | 8050, 8051 e 8052 carregados de novo | O `index.html` servido tem `<link rel="icon" … href="/favicon.svg">`, e `/favicon.svg` dá 200 `image/svg+xml`. O console fica sem 404 de favicon. Os dois 404 de `/favicon.ico` que aparecem no histórico do console são de navegações anteriores, antes deste build ser servido |
| 25 | 8052: PNG 64×64 com o fundo transparente, enviado como avatar do administrador | Nos três avatares da tela o fundo é `rgb(75, 80, 88)` (cor `ardosia`), no claro e no escuro. Na captura, o anel aparece na cor do avatar |
| 26 | 8051, Indicadores, 39 pessoas, 1440 escuro | A lista mostra 10 linhas (`maxHeight` 547, `scrollHeight` 2137) com `tabindex=0`. O `PageDown` com o foco nela rola 479 px, e o foco tem contorno amarelo de 2,67 px |
| 27 | 8052 e 8051 | O título é "Usuários", e a aba "Usuários" fica ao lado de "Limites" e "Modelos" |
| 28 a 35 (S7) | Lidos, mais o PDF (acima) | Cumpridos. O README tem as cinco linhas do painel mais a de proteção |

## Os testes: falhariam se a regra estivesse errada?

| Teste | Regra | Falha sem o conserto? |
| --- | --- | --- |
| `test_atalho_rebaixado.py` | AD-078 | Sim. Sem o ramo `origin["role"] != "admin"`, `/api/sessao` devolve a Ana e a conversa responde 200. Mas veja P2 |
| `test_exemplo_entrar.py` | Critérios 7 a 9 | Sim. Sem anular `record_first_login`, as linhas de `users` mudam. Sem `PENDING_SEM_SESSAO`, o "durante" e o "sessão deixada" viram `false`. O teste 9 guarda o produto medido |
| `test_inicio_mudou_de_setor.py` | Critérios 10 a 13 | Sim. Com o `_turnos` antigo, que lia o `payload` do setor atual, a Helena no RH dá `total 0`. O teste de igualdade com `conta.mes` cobre os dois perfis |
| `test_bonus_mudanca_setor.py` | AD-079 | Sim, por partes. O filtro de `account` e o de `snapshot` só falham pelo mês **passado** (2026-10), porque as linhas futuras já foram apagadas. Ainda assim, cada filtro tem uma asserção que cai: `_account(...)["limit"] == 1_000` em 2026-10 e o `distributed_tokens == 1_000` do Jurídico em 2026-10. `month_key >= ?` falha por `_linhas == [PASSADO]`. A frase e o `bonus_futuro` falham pela prévia. Veja P3 |
| `test_simulador_real.py` | Critérios 20, 21 e 23 | Sim: textos exatos e as quatro casas do custo por turno |
| `test_tela_acertos.py` | Critérios 24 e 27 | Sim. O nome `test_the_icon_…_uses_the_theme_colors` promete mais do que confere: não olha cor nenhuma |
| `test_docs_tag.py` | Critérios 28 a 31 | Sim. A regex cobre as formas que existiam, e a ordem da fila é conferida por posição |
| Critérios 25 e 26 | — | Sem teste automático, como o plano previa (o front não tem script de teste). Conferidos só no browser |

## Achados

### P1 · Média · No ponto de empate, a frase em real chama de "igual" dois valores diferentes

- **Evidência:** na 8052, com licença 0,21 e 1 pergunta por dia, a tela mostra: "Neste cenário o pago por uso custa **R$ 1,17** (US$ 0,21) por pessoa no mês, **igual à** licença de **R$ 1,19** (US$ 0,21)."
- **Por quê:** a situação é decidida nos centavos de dólar (`_situacao`, `switch/simulador.py`). O real de cada lado é convertido sem arredondar o dólar antes, então US$ 0,2068 vira R$ 1,17 e US$ 0,21 vira R$ 1,19. Com o real na frente (AD-058), quem lê compara os reais e vê uma contradição.
- **Contexto:** o plano escreveu esse caso como o "caso forte" do critério 20 e testou só o fim da frase (`endswith("igual à licença de R$ 1,19 (US$ 0,21).")`). O build seguiu o plano, mas o defeito é do texto que a pessoa lê.
- **Correção possível, sem mudar teste existente nem as chaves:** no `frase_real`, converter o uso já arredondado nos centavos de dólar, para que os dois reais saiam iguais quando a situação é "no ponto". Outra saída é a situação passar a usar o real quando há cotação. Isso muda a regra do critério 24 do Simulador, e a decisão é do autor.

### P2 · Baixa · O teste da S1 tem duas asserções que passam sem o conserto

- `test_a_demoted_origin_no_longer_reads_the_conversation…` afirma `"pergunta" not in response.text` e `/api/conversas == []`. A conversa criada não tem turno, e `Store.conversations` só lista conversa com turno. Por isso a lista seria vazia mesmo com a sessão ainda vendo a Ana, e não há texto que possa vazar.
- O caso forte do critério 1 ("a conversa da Ana só chega a ele por `GET /api/equipe`") não é testado.
- O que de fato guarda a regra é o 403 e o `/api/sessao`, e os dois caem sem o conserto. Fortalecer: postar um turno como a Ana pelo gateway falso, antes do rebaixamento.

### P3 · Baixa · Duas asserções da S4 não afirmam o critério

- No critério 17, "o Financeiro em 2027-01: a reserva volta ao teto". O teste afirma `reserve == effective_cap - distributed`, que é verdade por construção.
- O teste do critério 16 nos meses seguintes (2026-12, 2027-01) passa mesmo sem o filtro por setor, porque as linhas já foram apagadas.
- O filtro está guardado pelo mês passado (ver a tabela), então a regra não fica descoberta. As duas asserções só não acrescentam nada.

### P4 · Baixa · O aviso de sucesso da mudança de setor não cita o bônus futuro que voltou

Na 8052, ao mover a Carla, o aviso diz: "1.500 tokens voltaram para a reserva do Jurídico." A prévia tinha dito que os 500 de 2027-01 também voltavam. O número vem de `limite_devolvido`, que o plano manteve de propósito (critério 18: "`limite_devolvido` não muda"). O aviso não está errado sobre o mês corrente, mas cala o que a prévia prometeu. Fica para o autor decidir se o aviso ganha a soma futura.

### P5 · Baixa · Estado da rodada

- O plano diz "o item 105 do STATE" (`plan.md`, Prazo e corte), mas o 105 já é o registro do próprio plano. O registro do build, da revisão e do passe de correção será o 106.
- Nenhum commit do build tocou `.specs/STATE.md` nem o `plan.md`: `**Settled mid-build:** none` e `**Fix pass:**` vazio. O CLAUDE.md pede que o estado fique escrito no fim da sessão. Isso cabe ao passe de correção.

### Observação, fora dos critérios

`Store.session_user` confere primeiro a pessoa vista. Se a Ana for desativada enquanto a origem já foi rebaixada, a sessão dá 401 em vez de voltar a ser da origem, e a ex-administradora precisa entrar de novo. É seguro e já era assim antes. Fica anotado, sem pedido de mudança.

## Fora do que revisei

- O push no `main` e as portas 8000 e 8001, que seguem com a versão antiga até o sim do autor para reconstruir.
- A assinatura do PDF e a tag `v1.0`, que são do autor.
