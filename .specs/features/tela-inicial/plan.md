# Tela inicial do colaborador e do gestor

**Approved**: 2026-12-07 - user: "Aprovação do plano: aprovado."
**Settled mid-build:** 2026-12-07, S1 - o campo `inicio` da porta 1 quebrava `tests/test_session.py:65-71` e `:252`, que conferem o formato exato da pessoa, contra o critério 15. user: "Acrescentar inicio (Recomendado)" - os dois testes passam a esperar `inicio` no formato exato; nenhum outro teste existente mudou.
**Build:** S1 (critérios 1 a 16) no commit da S1 da tela inicial. Decisões que saem da fatia: AD-048 (porta 1) e AD-049 (porta 2; `setor` sai `null` até a S2). No `switch`: `switch/inicio.py` (novo: `HOME`, `home`, `build`) e, em `switch/api.py`, `inicio` em `_pessoa` e a rota `GET /api/inicio`; `switch/router.py`, `switch/limits.py`, `switch/usage.py`, `switch/conversa.py` e `switch/store.py` ficaram fora do diff. `tests/test_inicio.py` (novo) tem 45 testes para os critérios 1 e 5 a 8, com os casos fortes do plano; dois mutantes (turnos de qualquer pessoa do setor; `HOME["gestor"] = "chat"`) derrubam 1 e 9 deles. Dois testes existentes mudaram, pelo **Settled mid-build:** (`tests/test_session.py:65-71` e `:252`, só o `inicio` no formato exato); a suíte tem 419 passando. No front: `web/src/pages/Inicio.tsx` (novo), `web/src/api.ts` (`Pessoa.inicio`, `Inicio`, `api.inicio`), `web/src/routes.tsx` ("Início" no menu e `homeFor`, que cai em `firstFor`), `web/src/App.tsx` e `web/src/components/Shell.tsx` (abrem em `homeFor`). `tsc -b` e o build passam; o `web/` não tem lint configurado. Usado no browser com o `switch` real na porta 8060, banco descartável no scratchpad e gateway falso (300 + 200 tokens por turno, nenhuma pergunta paga), por um script Playwright próprio: 110 conferências, nenhuma falhou, em 1440 e 390 px, claro e escuro. Entrar como Ana com senha e cair em "Início"; sem limite e sem turnos; "Abrir o chat" por clique e por Enter; teto e limite pelas rotas reais; um turno na rota forte pelo chat e "Início", a faixa do chat e "Uso" com "500 / 2500 tokens (20%)" e forte 1 (critério 14); normal, aviso (500 de 625) e bloqueio (500 de 500); o erro com "Tentar de novo", menu e cabeçalho de pé; recarregar em `#/uso` fica, endereço desconhecido vai para `#/inicio`; trocar para o administrador e cair em "Indicadores", com o menu como estava; `#/inicio` digitado pelo administrador mostra o 403 com "Ir para Indicadores"; trocar para a Helena e cair em "Início" com a frase do gestor sem limite. As capturas foram conferidas contra o Gate do `DESIGN.md` e não foram guardadas. Nenhum par de cor novo. `data/switch.db`, o Compose e a porta 8000 não foram tocados.
**Build:** S2 (critérios 17 a 28) no commit da S2 da tela inicial. No `switch`: em `switch/inicio.py`, `_setor` monta o bloco do gestor no formato da porta 2 (AD-049) a partir de `sectors[0]` de `report`, e `_pessoa` monta cada linha com `effective_limit_tokens`, `spent_strong_tokens` e `percent` da mesma linha de "Uso"; nenhum número é recalculado. Cada pessoa cai num grupo só: sem limite em `sem_limite`, de 100% para cima em `bloqueados`, de 80 a 99 em `acima_80`, as demais contadas em `em_dia`; as listas saem por percentual decrescente e nome, `sem_limite` por nome. `build` só preenche `setor` para o gestor. `switch/router.py`, `switch/limits.py`, `switch/usage.py`, `switch/conversa.py` e `switch/store.py` ficaram fora do diff. `tests/test_inicio.py` ganhou 23 testes para os critérios 17 a 20, com os casos fortes do pedido (1.999 de 2.500 em dia; 3.000 de 2.500 só em `bloqueados`; limite 0 sem gasto em `bloqueados`; Ana bloqueada com bônus de 1.000 em dia, 71%; Carla, do Jurídico, a 100% fora da Helena e bloqueada para o Igor; dez turnos simples sem mudar o grupo; empate de percentual por nome, com quem tem mais tokens vindo antes em "Uso"; `sem_limite` por nome). Quatro mutantes (`>= 100` para `> 100`; `>= 80` para `>= 79`; empate sem o nome; `sem_limite` sem ordem) derrubam 6, 1, 2 e 1 testes. Teste existente ajustado, como o pedido da S2 autorizou: em `test_colaborador_and_gestor_200_and_nothing_written`, a afirmação da S1 de `setor` nulo passa a valer só para a Ana (para a Helena e a Lúcia, `setor` vem preenchido pelo critério 17); nenhum outro teste existente mudou. A suíte tem 442 passando. No front: `web/src/pages/Inicio.tsx` (o cartão da reserva, amarelo no escuro para o gestor, com a frase de `aviso_teto` no lugar do número; o limite do gestor passa a cartão comum; as listas "Passaram de 80%" e "Bloqueados" com o vazio de cada uma; "Sem limite definido" só com alguém; a linha do gestor com "você"; "Ir para Limites" só para o gestor), `web/src/api.ts` (`SetorInicio`, `PessoaInicio`) e `web/src/components/Shell.tsx` (passa `perfil` para `Inicio`, como já fazia com `Uso`). As listas são `Flex` com linhas próprias, sem `List`; props conferidas nos tipos instalados (`Tag` `variant`, `color` e `icon` em `antd/es/tag/index.d.ts:29-36`; `Empty` `image` e `description` em `antd/es/empty/index.d.ts:28-29`; os ícones `WalletOutlined`, `QuestionCircleOutlined`, `UserOutlined`, `CheckCircleOutlined` e `SlidersOutlined` em `@ant-design/icons/es/icons/`). `tsc -b` e o build passam; o `web/` não tem lint configurado. Usado no browser pelo MCP `playwright`, com o `switch` real na porta 8061, banco descartável no scratchpad e um gateway que recusa qualquer chamada (os turnos foram gravados direto no banco descartável; teto, limites e bônus pelas rotas reais): a Helena com ela mesma acima de 80% ("você"), a Ana bloqueada e o Bruno sem limite; "Ir para Limites" por clique e por Tab e Enter, com o contorno de foco amarelo; um bônus de 1.000 para a Ana dado em "Limites" tirou-a de "Bloqueados" (lista vazia com a frase) sem levá-la a "Passaram de 80%" (71%), e "Início" e "Limites" mostram a mesma reserva (5.500); o Igor com as duas listas vazias e sem "Sem limite definido"; a Lúcia com o setor sem teto (a frase no lugar da reserva) e só a linha dela; o erro com "Tentar de novo", menu e cabeçalho de pé, e a tela de volta depois; a Ana como na S1 (o limite com o bônus, 71%, no cartão amarelo, sem reserva nem "Ir para Limites"); 1440 e 390 px, claro e escuro, sem rolagem horizontal. A tela "Uso" não mostra a reserva em lugar nenhum: o critério 27 foi conferido contra `GET /api/uso`, a rota que "Uso" lê (`sectors[0].reserve_tokens` 5.500, igual a `setor.reserva`), e pelo teste `test_setor_reserve_after_a_bonus_matches_uso`. As capturas foram conferidas contra o Gate do `DESIGN.md` e apagadas. Nenhum par de cor novo. Nenhuma pergunta foi feita a modelo; `data/switch.db`, o Compose e a porta 8000 não foram tocados. O revisor ainda não rodou.
**Review:** sent at 05e4cbe
**Fix pass:** done - os dois achados do revisor (P1 e P2, lacunas de teste; veredito "approved") viraram testes em `tests/test_inicio.py`: `test_setor_cap_includes_the_sector_bonus` (teto 10.000 com bônus de setor de 500 dá `teto` 10.500 e `reserva` 4.500, igual a `GET /api/uso`) e o caso 2.499 de 2.500 (99%) em `acima_80` no `test_ana_group_by_strong_spend`. Os dois mutantes que o revisor achou vivos (`monthly_cap_tokens` no lugar de `effective_cap_tokens`; `>= 95` no lugar de `>= 100`) agora derrubam testes. Nenhum código de produto mudou. As observações O1, O2, O4 e O5 ficam como estão (O1 já estava no **Build:** da S2; O4 não acontece com o elenco de hoje e fica para o cadastro de pessoas). A O3, a frase do teto sem setor repetida em duas grafias na tela da Lúcia, é decisão do autor e foi levada a ele; nada mudou nela.

## Ordem

É o primeiro dos seis itens que faltam da fila, lida de trás para frente (`.prd/chat-corporativo-com-switch.md:73`, AD-047). Depois vêm o cadastro de pessoas, a pesquisa, "Como funciona", a tela de modelos e a vitrine. Se sair no corte, o PRD diz o que fica: cada um abre no chat, como hoje.

## Problem

O colaborador e o gestor entram e caem no chat. O PRD promete outra coisa: cada perfil abre numa tela com os seus números (`:34`, `:117`). O colaborador vê o limite e os turnos por rota; o gestor vê a reserva do setor, quem passou de 80% e quem está bloqueado. Hoje esses números existem, mas espalhados: o limite numa faixa em cima do chat, os turnos por rota em "Uso", a reserva em "Limites", e quem passou de 80% é uma etiqueta numa linha de tabela que o gestor tem de procurar. Nenhuma tela junta o que cada um precisa saber ao entrar.

Quem paga é o autor na banca. O critério de sucesso do PRD pede que "colaborador, gestor e administrador aparecem cada um no seu estado de uso e de limite" (`:23`). Na troca de pessoa da demonstração, o administrador cai no painel e os outros dois caem num campo de pergunta vazio; o estado de cada um só aparece depois de dois ou três cliques. A conferência de 07/12/2026 marcou isso: J04.I1 e J04.I2 sem implementação, e J04.T1 sem teste (`.specs/evaluations/p0-p1-prd-inteiro-20261207T212016Z.md:404`, `:412`, `:455-458`). O PRD não traz outra evidência.

Quando isto estiver pronto, quem entra ou é escolhido na troca de pessoa abre numa tela "Início" que diz, sem clicar em nada: para o colaborador, quanto do limite gastou e quantos turnos fez em cada rota; para o gestor, quanto sobra na reserva e o nome de quem passou de 80% e de quem está bloqueado. O administrador continua abrindo em "Indicadores". O chat fica a um clique.

## Levantamento

**Rodado em 07/12/2026:** `git status` (árvore limpa), `git log -1` e `git rev-parse origin/main` (os dois em `6f1b82e`). `grep` das props nos tipos instalados em `web/node_modules/antd/es` (`antd` 6.7.0) e dos ícones em `@ant-design/icons/es/icons/`. `validate_plan.py tela-inicial`. A suíte não foi rodada nesta sessão: o relatório de 07/12 registra `374 passed` em `cced3bc`, e de lá até `6f1b82e` só entraram arquivos de `.specs/`.
**Só lido:** o PRD, o `CLAUDE.md`, as decisões do `STATE.md` e os itens 33 a 39, o Gate do `DESIGN.md`, o relatório e a baseline da conferência, e os arquivos citados abaixo. Do showcase, só o `INDEX.md`; nenhum arquivo dele foi aberto, porque os padrões que a tela compõe já estão copiados no `web/`. Nada foi aberto no browser. Nenhuma pergunta foi feita a modelo, e a porta 8000, o Compose e `data/switch.db` não foram tocados. A tela inicial só lê: o build também não pede pergunta paga.

| PRD pede | O que o `switch` já devolve (conferido no código) | O que falta |
| --- | --- | --- |
| "Pessoa entra. Abre a tela inicial do perfil dela" (`:117`) | nada no `switch`. A tela em que cada um abre é decidida no front: `firstFor` devolve o primeiro item do menu do perfil (`web/src/routes.tsx:20-28`), e `App` vai para ele depois de entrar e depois da troca (`web/src/App.tsx:25-28`). O `web/` não tem executor de teste, então nenhum teste alcança essa regra | a regra num lugar que o `pytest` alcança, e o front obedecendo |
| O colaborador vê o limite (`:34`) | `GET /api/conta`: `limite`, `gasto`, `percentual`, `estado` (`normal`, `aviso`, `bloqueio`, `sem_limite`), `aviso`, `mensagem`, `texto` e `mes`, montados em `switch.conversa.account_view` (`switch/conversa.py:78-102`, `switch/api.py:354-358`, AD-035). `GET /api/uso` do colaborador repete o limite em `person` (`switch/usage.py:476-523`) | nada na regra; só a tela |
| O colaborador vê os turnos por rota (`:34`) | `GET /api/uso` do colaborador: `person.turns` com `numero`, `simples` e `forte` (`switch/usage.py:513`), contados dos eventos `turn` do mês (`:147-154`, `:204-257`). `GET /api/conta` não traz turnos por rota | os turnos ao lado do limite, numa resposta só |
| O gestor vê a reserva (`:34`) | `GET /api/uso` do gestor: `sectors[0]` com `effective_cap_tokens`, `distributed_tokens`, `reserve_tokens` e `cap_notice` (`switch/usage.py:259-272`), só do setor dele (`scope_snapshot`, `:445-457`) | nada na regra; só a tela |
| O gestor vê quem passou de 80% e quem está bloqueado (`:34`) | cada pessoa do setor em `sectors[0].people[]` traz `percent`, `state` ("acima de 80%" a partir de 80, "bloqueado" a partir de 100; `switch/limits.py:90-97`) e `percent_label` (`switch/usage.py:241-255`). A lista vem ordenada por tokens, com todos misturados | separar os grupos. Filtrar e contar decidem o que o gestor vê, então é regra e tem de morar onde o teste alcança (regra 2 do método); hoje teria de ser feito no front |
| O administrador vê o painel de indicadores (`:34`) | já abre em `#/indicadores` (J04.I3 atendido; `web/src/routes.tsx:11`, `:20`) | nada; só o teste |
| "Tenta abrir o que não é dele [...] é recusada" (`:132`) | rota de outro perfil no front mostra o 403 com saída (`web/src/components/Shell.tsx:212-223`); as rotas da equipe gravam `access_denied` a cada 403 (`switch/api.py:587-601`, AD-041) | o mesmo para o administrador na rota nova |
| Real ao lado do dólar (`:57`) | `with_brl` e `rate_info` (`switch/usage.py:106-128`, AD-033); `account_view` já passa `mes` por eles | passar a resposta nova pela mesma regra |
| Tela | o bloco com carregando, erro e conteúdo, amarelo no escuro quando é o focal (`web/src/pages/Uso.tsx:64-90`); o limite do colaborador com `CountUp` e `Progress` (`:445-495`); as pílulas das rotas (`:107-118`); `BlockError` (`:22`); `Reveal` e `CountUp` (`web/src/components/motion.tsx:22`, `:58`) | a tela "Início" e o item no menu |

Banco: nada muda e nada é gravado, fora o `access_denied` do critério 5. A regra das rotas, do limite, do registro e da frase de segurança não muda: a tela lê o que `limits.py` e `usage.py` já calculam.

Visto e deixado como está: `GET /api/uso` do gestor continua trazendo os grupos misturados na tabela de pessoas, e "Uso" não muda. O menu do administrador sem o chat segue sem teste (J18.T2 do relatório); o critério 1 cobre só a tela de abertura.

## Shape

Reusa `account_view` para o limite e `usage.report` para os turnos e para a linha de cada pessoa do setor; nenhum número é calculado de novo. As duas regras novas (em que tela cada perfil abre, e em que grupo cada pessoa do setor cai) moram num módulo novo do `switch`, `switch/inicio.py`, que o `pytest` alcança; o front só desenha e navega.

1. entrar, sessão ou troca -> `switch/api.py` (exists) - a função que monta a pessoa acrescenta `inicio`, lido do mapa de `switch/inicio.py` (door 1)
2. `web/src/App.tsx` e `web/src/components/Shell.tsx` (exists) - vão para `#/<pessoa.inicio>`; valor que não é tela do menu da pessoa cai no primeiro item do menu
3. `web/src/pages/Inicio.tsx` (new) - pede `GET /api/inicio`
4. `switch/api.py` (exists) - confere sessão e perfil; monta o recorte do mês com `Store.snapshot`, `scope_snapshot` e `report` (exists), e a conta com `account_view` (exists)
5. `switch/inicio.py` (new) - `build`: junta a conta, os turnos da pessoa e, para o gestor, o setor com os grupos (door 2)
6. out: a resposta com o real da AD-033 e `cotacao`; a tela desenha o que veio, sem somar nem filtrar

```mermaid
sequenceDiagram
    participant W as web (App, Shell, Inicio)
    participant A as switch/api.py
    participant I as switch/inicio.py
    participant U as usage.report e account_view
    W->>A: 1. POST /api/entrar ou /api/trocar
    A->>I: 1. HOME[perfil]
    A-->>W: 2. pessoa.inicio
    W->>A: 3. GET /api/inicio
    A->>U: 4. recorte do mês e conta
    U-->>A: 4. linhas de uso e conta
    A->>I: 5. build
    I-->>A: 5. conta, turnos, setor com os grupos
    A-->>W: 6. resposta com cotacao
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | "primeira tela" era o primeiro item do menu do perfil, decidido no front (`firstFor`, lido em `App.tsx:27` e `Shell.tsx:56`); passa a ser `pessoa.inicio`, decidido no `switch`. `firstFor` fica só como reserva |
| stored data | nothing to migrate |
| readers | `POST /api/entrar`, `GET /api/sessao`, `POST /api/trocar` e `GET /api/elenco` ganham `inicio` em cada pessoa (critério 1); `CastDrawer` lê o elenco e ignora o campo; "Uso", "Limites" e a faixa do chat não mudam e têm de bater com "Início" (critérios 14 e 27) |

```mermaid
erDiagram
    users ||--o{ usage_events : "gera"
    sectors ||--o{ users : "tem"
    sectors ||--o{ sector_month_bonuses : "recebe"
    users ||--o{ user_month_bonuses : "recebe"
```

New: nothing - read only. O único registro escrito é o `access_denied` que já existe, no 403 do critério 5.

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `GET /api/inicio` | nada | `perfil`, `mes`, `conta`, `turnos`, `vazio`, `setor`, `cotacao` (door 2) | `200`, `401`, `403` | colaborador e gestor; sem sessão 401 "Entre com seu e-mail e senha."; administrador 403 "O administrador abre no painel de indicadores." |
| `POST /api/entrar` | como hoje | como hoje, mais `pessoa.inicio` | `200`, `401` | anyone, como hoje |
| `GET /api/sessao` | como hoje | como hoje, mais `pessoa.inicio` | `200`, `401` | quem tem sessão, como hoje |
| `POST /api/trocar` | como hoje | como hoje, mais `pessoa.inicio` | `200`, `401`, `404` | quem tem sessão, com `SWITCH_DEMO=1`; sem ele 404, como hoje |
| `GET /api/elenco` | como hoje | como hoje, mais `inicio` em cada pessoa | `200`, `401`, `404` | quem tem sessão, com `SWITCH_DEMO=1`; sem ele 404, como hoje |

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. A tela de abertura vem do `switch` | `switch.inicio.HOME = {"admin": "indicadores", "gestor": "inicio", "colaborador": "inicio"}`; `_pessoa` devolve `"inicio": HOME[perfil]`; no front, `Pessoa.inicio: string` | manter `firstFor` no front e instalar um executor de teste no `web/` (Vitest): dependência e configuração novas a cinco dias da tag, e a regra continuaria fora do `python -m pytest`, que é o comando de teste do repositório |
| 2. A resposta de `GET /api/inicio` | `{"perfil": "colaborador" \| "gestor", "mes": "2026-12", "conta": <account_view da AD-035>, "turnos": {"numero", "simples", "forte", "total"}, "vazio": bool, "setor": null \| {"nome", "slug", "teto", "distribuido", "reserva", "aviso_teto", "acima_80": [<pessoa>], "bloqueados": [<pessoa>], "sem_limite": [<pessoa>], "em_dia": int}, "cotacao"}`; `<pessoa>` é `{"nome", "email", "voce": bool, "gasto", "limite", "percentual", "texto"}` | a tela compor `GET /api/uso` com `GET /api/conta` e separar os grupos no front: quem passou de 80% e quem está bloqueado seria decidido onde nenhum teste alcança, e a tela dependeria de dois pedidos para um número só |

- Nothing else in this change is hard to reverse. Cortar a feature depois do build é trocar `HOME` para `"chat"` nos dois perfis, com o teste do critério 1, e tirar o item do menu.

## Criteria

### S1: O colaborador entra e abre em "Início", com o limite e os turnos por rota (P1)

Quem entra abre na tela do perfil, e o colaborador lê ali o limite e os turnos por rota. O gestor abre na mesma tela, com os números dele (P3); o bloco do setor entra na S2.

**Acceptance Criteria**

1. WHEN `POST /api/entrar`, `GET /api/sessao` ou `POST /api/trocar` respondem 200 THEN the system SHALL trazer `pessoa.inicio` com "indicadores" para o administrador e "inicio" para o gestor e para o colaborador, e `GET /api/elenco` SHALL trazer o mesmo campo em cada pessoa. Um teste em `tests/test_inicio.py` afirma isso para as oito pessoas do elenco (fecha J04.T1)
   - administrador → "indicadores"; Helena, Igor e Lúcia (gestores, a Lúcia num setor sem colaboradores) → "inicio"; Ana, Bruno, Carla e Diego → "inicio"; o caso forte: com a sessão do administrador, o elenco traz "inicio" na linha da Ana, porque o valor sai do perfil da pessoa e não de quem pergunta
2. WHEN a pessoa entra com e-mail e senha, ou é escolhida em "Trocar de pessoa" THEN the system SHALL abrir o endereço `#/<pessoa.inicio>`; IF o valor não for uma tela do menu daquela pessoa THEN the system SHALL abrir o primeiro item do menu dela
3. WHILE a sessão está aberta, WHEN a página é recarregada num endereço conhecido do perfil THEN the system SHALL ficar nesse endereço, como hoje; IF o endereço for desconhecido THEN the system SHALL abrir `#/<pessoa.inicio>`
4. The system SHALL mostrar "Início" como primeiro item do menu do colaborador e do gestor, com ícone de `@ant-design/icons`, e SHALL manter o menu do administrador como está (Indicadores, Simulador de retorno, Limites, Uso, Registros); WHEN o administrador digita `#/inicio` THEN the system SHALL mostrar "Esta tela não é do seu perfil" com a saída "Ir para Indicadores", pela regra que já existe
5. WHEN `GET /api/inicio` é pedida THEN the system SHALL responder 401 "Entre com seu e-mail e senha." sem sessão, sem gravar nada; 403 "O administrador abre no painel de indicadores." para o administrador, gravando um `access_denied` sem texto; e 200 para o colaborador e o gestor, sem gravar nada
6. The system SHALL devolver em `conta` o mesmo que `GET /api/conta` devolve para a pessoa no mesmo instante, menos `cotacao`
   - limite 2.500 e 2.000 gastos na rota forte → `percentual` 80, `estado` "aviso"; 1.999 gastos → 79, "normal" (o caso forte: a divisão é inteira); 2.500 → 100, "bloqueio"; sem limite → `estado` "sem_limite" e `mensagem` "Seu gestor ainda não definiu o seu limite."; limite 0 e nada gasto → 100, "bloqueio"
7. The system SHALL devolver em `turnos` a contagem dos eventos `turn` da pessoa no mês corrente por rota, com `total`, igual a `person.turns` de `GET /api/uso` para o colaborador e à linha do gestor em `sectors[0].people[]`; e `vazio` SHALL ser verdadeiro só quando `total` é 0
   - Ana com 2 turnos de número, 1 simples e 3 fortes → `{"numero": 2, "simples": 1, "forte": 3, "total": 6}`; mais uma pergunta bloqueada por limite e um anexo recusado → continua 6; Bruno com 5 turnos fortes não muda os da Ana; turno de novembro com o relógio em dezembro → não conta; ninguém perguntou → tudo 0 e `vazio` verdadeiro
8. WHERE `SWITCH_USD_BRL` traz uma cotação válida the system SHALL acrescentar o real a cada `_usd` da resposta pela regra da AD-033 e devolver `cotacao`; sem ela, `cotacao` SHALL ser `null` e nenhum `_brl` aparece
9. WHEN o colaborador abre "Início" THEN the system SHALL mostrar o percentual do limite na rota forte com a barra e o texto de `conta.texto`, a frase de `conta.aviso` no estado "aviso" e a de `conta.mensagem` no estado "bloqueio", e as três contagens "número", "simples" e "forte" com o total, tudo como veio da resposta, sem conta no front
10. WHILE `conta.estado` é "sem_limite" the system SHALL mostrar a frase de `conta.mensagem` no lugar do percentual, sem barra
11. WHILE `vazio` é verdadeiro the system SHALL mostrar, no bloco dos turnos, um ícone e "Nenhuma pergunta neste mês. Abra o chat para fazer a primeira."
12. WHEN o colaborador ou o gestor usa o botão "Abrir o chat" de "Início" THEN the system SHALL abrir `#/chat` com o chat da pessoa
13. WHILE a resposta não chegou the system SHALL mostrar um `Skeleton` no formato da tela; IF o pedido falhar THEN the system SHALL mostrar "Não foi possível carregar." com "Tentar de novo" no lugar dos blocos, com o menu e o cabeçalho de pé; WHEN a pessoa usa "Tentar de novo" THEN the system SHALL pedir a rota outra vez
14. WHEN a pessoa faz um turno na rota forte no chat e volta a "Início" THEN the system SHALL mostrar o mesmo gasto, limite e percentual que a faixa do chat e que "Uso", e os mesmos turnos por rota que "Uso"
15. The system SHALL manter os testes existentes passando sem alteração, e `switch/router.py`, `switch/limits.py`, `switch/usage.py`, `switch/conversa.py` e `switch/store.py` fora do diff
16. WHEN a fatia fecha THEN a tela SHALL ter sido usada no browser, com o `switch` real noutra porta, banco descartável e gateway falso, em 1440 e 390 px, claro e escuro: entrar como Ana e cair em "Início"; trocar para o administrador e cair em "Indicadores"; trocar para a Helena e cair em "Início"; os estados normal, aviso, bloqueio, sem limite e sem turnos; "Abrir o chat"; o erro com "Tentar de novo"; `#/inicio` digitado pelo administrador; e o Gate do `DESIGN.md`

### S2: O gestor vê a reserva, quem passou de 80% e quem está bloqueado (P1)

O gestor lê em "Início" quanto sobra na reserva do setor e o nome de quem precisa dele.

**Acceptance Criteria**

17. WHEN o gestor pede `GET /api/inicio` THEN the system SHALL devolver `setor` com `nome`, `slug`, `teto` (o teto do mês, com o bônus do setor), `distribuido`, `reserva` e `aviso_teto`, iguais a `effective_cap_tokens`, `distributed_tokens`, `reserve_tokens` e `cap_notice` de `sectors[0]` em `GET /api/uso` do mesmo gestor; para o colaborador, `setor` SHALL ser `null`
    - teto 10.000 com Ana 2.500, Bruno 2.500 e Helena 1.000 → `distribuido` 6.000, `reserva` 4.000; mais um bônus de 500 para a Ana → 6.500 e 3.500; setor sem teto → `teto` e `reserva` nulos e `aviso_teto` "o administrador ainda não definiu o teto do setor"
18. The system SHALL pôr cada pessoa do setor do gestor (os colaboradores e o próprio gestor; nunca o administrador nem gente de outro setor) em exatamente um grupo, pelo gasto na rota forte no mês contra o limite com o bônus: `bloqueados` a partir de 100%, `acima_80` de 80% a 99%, `sem_limite` quando não há limite definido, e as demais contadas em `em_dia`
    - 2.000 de 2.500 → `acima_80` (80%); 1.999 de 2.500 → `em_dia` (o caso forte: 79%); 2.500 de 2.500 → `bloqueados`; 3.000 de 2.500 → só em `bloqueados`, não em `acima_80`; limite 0 e nada gasto → `bloqueados`; Ana bloqueada em 2.500 de 2.500 recebe bônus de 1.000 → 71%, `em_dia`; pessoa criada sem limite → `sem_limite`; Carla, do Jurídico, a 100% não aparece para a Helena
19. The system SHALL devolver cada pessoa listada com `nome`, `email`, `voce` (verdadeiro só na linha do próprio gestor), `gasto`, `limite`, `percentual` e `texto` ("2000 / 2500 tokens (80%)"; em `sem_limite`, `limite` e `percentual` nulos e `texto` "sem limite definido"), em ordem de percentual decrescente e, no empate e em `sem_limite`, de nome
20. The system SHALL contar só a rota forte para os grupos
    - Ana com limite 2.500 e dez turnos simples de 1.000 tokens → `em_dia`, `gasto` 0
21. WHEN o gestor abre "Início" THEN the system SHALL mostrar a reserva do setor com o teto e o distribuído, a lista "Passaram de 80%" e a lista "Bloqueados", cada pessoa com o nome e o `texto`, a linha do próprio gestor marcada "você", a lista "Sem limite definido" quando houver alguém nela (P1), e o limite e os turnos do próprio gestor como na S1 (P3)
22. WHILE uma das listas "Passaram de 80%" ou "Bloqueados" está vazia the system SHALL mostrar nela um ícone e a frase "Ninguém passou de 80% neste mês." ou "Ninguém está bloqueado."
23. WHILE `aviso_teto` não é nulo the system SHALL mostrar a frase dele no lugar do número da reserva
24. WHEN o gestor usa o botão "Ir para Limites" de "Início" THEN the system SHALL abrir `#/limites`
25. WHEN a Lúcia, gestora de um setor sem colaboradores, abre "Início" THEN the system SHALL mostrar a reserva do setor dela e os grupos só com a linha dela
26. IF o pedido falhar THEN the system SHALL mostrar o erro do critério 13; o bloco do setor não tem pedido próprio
27. WHEN o gestor define um limite ou dá um bônus em "Limites" e volta a "Início" THEN the system SHALL mostrar a mesma reserva que "Limites" e "Uso", e a pessoa no grupo que o novo limite manda
28. WHEN a fatia fecha THEN a tela SHALL ter sido usada no browser como na S1, em 1440 e 390 px, claro e escuro: a Helena com alguém acima de 80%, alguém bloqueado e alguém sem limite; os grupos vazios; o setor sem teto; a Lúcia; um bônus dado em "Limites" tirando a pessoa de "Bloqueados"; "Ir para Limites"; e o Gate do `DESIGN.md`

## Design

Nenhuma captura veio com o pedido. A tela segue o `DESIGN.md` e as telas que o `web/` já tem; o Gate do `DESIGN.md` fecha as duas fatias. Sem captura, o plano diz o que se vê e o que se faz; onde cada coisa fica é do build.

| Peça | Elemento focal (o que se lê em dois segundos) | Padrões compostos | Motion | Estados |
| --- | --- | --- | --- | --- |
| Limite (S1) | o percentual do limite na rota forte, com a barra; é o cartão amarelo no escuro para o colaborador | o bloco focal de "Uso" com `CountUp`, `Tag` do estado e `Progress` (`web/src/pages/Uso.tsx:64-90`, `:456-494`); as frases de aviso e de bloqueio como na faixa do chat (`web/src/components/BarraUso.tsx:55-64`) | `Reveal` na entrada dos cartões e `CountUp` no percentual (`web/src/components/motion.tsx:22`, `:58`); nada novo | carregando no formato do bloco; sem limite com a frase; aviso; bloqueio; erro da tela |
| Turnos por rota (S1) | as três contagens, uma por rota | as pílulas de rota de "Uso" (`Uso.tsx:107-118`), aqui com o número em destaque | o mesmo `Reveal` | vazio com ícone e a frase do critério 11 |
| Reserva do setor (S2) | o número da reserva; para o gestor é este o cartão amarelo no escuro, e o limite dele passa a cartão comum | o número grande de "Uso" (`Uso.tsx:120-127`) com o teto e o distribuído embaixo | `Reveal` e `CountUp` | setor sem teto com a frase; erro da tela |
| Quem precisa do gestor (S2) | os nomes, em duas listas com título | linhas de nome e texto com `Tag` de estado com ícone, como a situação do simulador (`web/src/pages/Simulador.tsx`, bloco "Ponto de empate") | o mesmo `Reveal`; as linhas não animam uma a uma | lista vazia com ícone e frase; "Sem limite definido" só quando há alguém |
| Cabeçalho da página | o título "Início" e os botões | título e ações alinhados pela base (`DESIGN.md`, "Cabeçalho da página") | nenhum | "Abrir o chat" é o primário; "Ir para Limites" é padrão |

Vermelho e a cor de aviso só aparecem no estado da pessoa (aviso, bloqueio), que é estado de sistema (AD-025), sempre com ícone e texto. No cartão amarelo, a etiqueta de estado é tinta de `on-accent`, como em "Uso". Nenhum gráfico entra. Nenhum par de cor novo é esperado; se o build precisar de um, ele entra no frontmatter do `DESIGN.md` e em `tests/test_design_tokens.py`.

## Out of scope

| Excluded | Why |
| --- | --- |
| Tela inicial própria para o administrador | o PRD manda abrir no painel de indicadores (`:34`, `:117`), e ele já abre |
| O custo do mês em "Início" | o PRD lista limite e turnos por rota (`:34`); o custo fica onde a AD-030 o pôs, no chat e em "Uso". A resposta carrega `conta.mes` porque reusa `account_view`, e a tela não o mostra |
| A frase de segurança em "Início" | AD-047: fica no botão "Segurança" do chat e no rodapé de "Uso" |
| Definir limite ou dar bônus a partir de "Início" | a tela lê; quem grava é "Limites", a um clique (critério 24) |
| O custo ou o texto das conversas de quem está nas listas | o gestor vê custo em "Uso" e texto em "Conversas da equipe"; aqui só nome, gasto e limite |
| Executor de teste no `web/` e teste de tela versionado | causa conhecida das 42 conferências de tela (itens 18 a 29 do `STATE.md`); dependência nova a cinco dias da tag. A tela é usada no browser (critérios 16 e 28) |
| Teste do menu do administrador sem o chat (J18.T2) e da composição do elenco (B02.T1) | lacunas da conferência que não são desta tela; o critério 1 passa pelas oito pessoas, mas não afirma a composição |
| Mudar "Uso", "Limites" ou a faixa do chat | continuam como estão e têm de bater com "Início" |
| Histórico de meses e escolha de mês | o PRD deixa evolução no tempo fora (`:101`); "Início" é o mês corrente |
| O `/uso` e o menu do HTML da V1 | saem numa tarefa à parte (AD-026) |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| A1. "Passou de 80%" | a partir de 80%, com a divisão inteira que `limits.percent` já faz | é a regra que o aviso do chat e a etiqueta "acima de 80%" de "Uso" usam (`switch/limits.py:48-51`, `:90-97`); a regra do limite não se reabre - user, 07/12/2026: "vamos no recomendado." | y |
| A2. O 403 do administrador em `GET /api/inicio` | grava `access_denied` sem texto, como as rotas da equipe (AD-041) e a do chat | a Journey pede o registro de quem tenta abrir o que não é dele (`:132`); as rotas só do administrador seguem a AD-036, e esta não é uma delas - user, 07/12/2026: "vamos no recomendado." | y |
| A3. Mês | o mês corrente, sem parâmetro `month` | é a tela de quem acabou de entrar; "Uso" continua com o mês - user, 07/12/2026: "vamos no recomendado." | y |
| A4. Recarregar a página | fica no endereço em que estava (critério 3) | é o comportamento de hoje; "entra" no PRD é entrar com senha ou ser escolhido na troca - user, 07/12/2026: "vamos no recomendado." | y |
| A5. Atualização dos números | ao abrir a tela; sem atualização automática | o número muda quando a própria pessoa pergunta, e ela volta do chat pela navegação, que remonta a tela - user, 07/12/2026: "vamos no recomendado." | y |
| A6. O gestor nas próprias listas | aparece no grupo em que cair, marcado "você" | ele também gasta o limite, e `GET /api/uso` já o traz entre as pessoas do setor - user, 07/12/2026: "vamos no recomendado." | y |
| A7. Banco e modelo no build | banco descartável noutra porta, gateway falso; `data/switch.db`, o Compose e a porta 8000 não são tocados; nenhuma pergunta paga | a tela só lê uso, e o uso de teste sai do gateway falso - user, 07/12/2026: "vamos no recomendado." | y |

| P1. Quem está sem limite definido, na tela do gestor | aparece numa terceira lista, "Sem limite definido", só quando há alguém (critérios 18, 19 e 21) | sem limite, a rota forte não responde àquela pessoa (`:142`), e é o gestor quem resolve; depois do cadastro de pessoas, toda pessoa nova nasce assim (`:118`) - user, 07/12/2026: "vamos no recomendado." | y |
| P2. Quem está bloqueado, em "Passaram de 80%" | não aparece: cada pessoa num grupo só, e "Passaram de 80%" vai de 80% a 99% (critério 18) | as duas listas pedem atitudes diferentes do gestor, e o mesmo nome nas duas parece duas pessoas - user, 07/12/2026: "vamos no recomendado." | y |
| P3. O próprio limite e os próprios turnos do gestor em "Início" | aparecem, além do setor (critérios 7 e 21); o gestor abre em "Início" desde a S1 | ele também pergunta e também é bloqueado, e o bloco é o mesmo do colaborador - user, 07/12/2026: "vamos no recomendado." | y |
| P4. O item do menu | "Início", primeiro item do colaborador e do gestor; o administrador não o tem (critério 4) | o PRD chama a tela de "tela inicial" e dá ao administrador o painel; um "Início" do administrador repetiria "Indicadores" - user, 07/12/2026: "vamos no recomendado." | y |
| P5. Os botões de "Início" | "Abrir o chat" para os dois perfis e "Ir para Limites" para o gestor (critérios 12 e 24) | hoje quem entra já está no chat; com a tela nova a pergunta fica a um clique, e a troca de pessoa seguida de uma pergunta continua curta na demonstração - user, 07/12/2026: "vamos no recomendado." | y |

**Open questions:** none - P1 a P5 respondidas pelo autor em 07/12/2026 ("vamos no recomendado.") e A1 a A7 confirmadas na mesma resposta, dada à mensagem que trazia as cinco perguntas e o pedido de confirmação das premissas; registradas acima.

## Prazo e corte

Hoje é 07/12, noite; a tag é 12/12. Sobram quatro dias cheios (08 a 11) e a manhã do dia 12, que também é do "Uso de preparação" e da conferência final (AD-047).

Estimativa, tirada do ritmo que o `STATE.md` registra (o simulador foi do plano ao passe de correção num dia, com duas fatias): esta feature ocupa o dia 08/12 inteiro. S1 pela manhã, S2 à tarde, revisão e passe de correção à noite. É cerca de um dos quatro dias e meio. A regra nova é pequena, porque o `switch` já calcula tudo que a tela mostra; o tempo vai para a tela nos dois perfis e para o uso no browser.

O que isso deixa: três dias e meio para os outros cinco itens e para o "Uso de preparação". A conta não fecha com folga. O cadastro de pessoas é o maior (muda o banco, a entrada e a reserva): um dia e meio. A pesquisa, de meio a um dia. "Como funciona" e a tela de modelos, meio dia cada. A vitrine, um quarto de dia. Somam de três dias e um quarto a três e três quartos, e o "Uso de preparação" pede mais meio dia e perguntas pagas. O provável é que a vitrine e a tela de modelos saiam para Out pela regra de corte, nessa ordem. Isto é estimativa, não medição.

Se apertar dentro desta feature, sai a S2 junto com a abertura do gestor em "Início": `HOME["gestor"]` volta a `"chat"`, com o teste do critério 1, e o gestor segue como hoje. A S1 sozinha entrega a tela do colaborador. Se a feature não estiver fechada no fim de 08/12, a recomendação é cortá-la ali e seguir para o cadastro, que pesa mais na nota da fila (dois critérios, J05 e J06, contra um).

## Differences from the source

None - nenhuma fonte visual veio com o pedido; o PRD é a fonte, e o plano segue o que ele diz.

## Sources

- `.prd/chat-corporativo-com-switch.md:23`, `:34`, `:73`, `:75`, `:117`, `:132`, `:142` - binding - o que cada perfil vê ao entrar, o lugar na fila e a regra de corte
- `.specs/evaluations/_ac-baseline.md:71-75` e `.specs/evaluations/p0-p1-prd-inteiro-20261207T212016Z.md:404`, `:412`, `:455-458` - binding - J04 e o teste que falta
- AD-035 (a conta do mês), AD-033 (o real), AD-041 (o `access_denied` no 403), AD-043 (o título do erro), AD-025 (verde e vermelho só em estado), AD-030 (onde o custo aparece), AD-047 (a fila e a frase de segurança) - binding
- Componentes e props, conferidos nesta sessão nos tipos instalados (`web/node_modules`, `antd` 6.7.0, `@ant-design/icons` 6.3.4):
  - `Progress` `percent`, `status`, `showInfo`, `strokeColor`, `railColor`: `antd/es/progress/progress.d.ts:54`, `:56`, `:57`, `:60`, `:63` (`trailColor`, `:62`, é o nome antigo e não entra)
  - `Empty` `image` e `description`: `antd/es/empty/index.d.ts:28-29`
  - `Tag` `color`, `variant` e `icon`: `antd/es/tag/index.d.ts:29`, `:30`, `:36`
  - `Alert` `type`, `title`, `description`, `showIcon` e `action`: `antd/es/alert/Alert.d.ts:31`, `:48`, `:54`, `:65`, `:80`; a tela usa o `BlockError` que já existe (`web/src/pages/Uso.tsx:22`)
  - `Skeleton` `active`, `title` e `paragraph`: `antd/es/skeleton/Skeleton.d.ts:33`, `:40`, `:41`
  - `Button` `type`, `icon` e `shape`: `antd/es/button/Button.d.ts:21`, `:24`, `:28`
  - `Card` `title` e `styles`, `Row`, `Col`, `Flex` e `Typography`: já usados em `web/src/pages/Uso.tsx:70-78`, `:454-455`, sem prop nova
  - Ícones: `HomeOutlined` (menu), `MessageOutlined`, `SlidersOutlined`, `WarningOutlined`, `StopOutlined`, `CheckCircleOutlined` e `UserOutlined` em `@ant-design/icons/es/icons/*.d.ts`
- Sem confirmação no plano, a conferir no build nos tipos instalados antes de usar: qualquer componente de lista para os grupos (a recomendação é `Flex` com linhas próprias, como "Uso" faz, para não depender de `List`); e o contraste da etiqueta de estado sobre o cartão amarelo, se sair dos pares que `tests/test_design_tokens.py` já tem
