# O simulador de retorno

**Approved**: 2026-12-07 - user: "aprovado"
**Settled mid-build:** depois da revisão, em 07/12/2026, sobre o `review.md`: o passe de correção cobre P1 a P4, com a data da medição (P4) tirada do arquivo; O1 ("empata em 97" ao lado de "Acima da licença" com 97 perguntas) e O3 (a `frase` da situação só em dólar, com cotação) ficam como estão; O2 e O4 não pedem correção - user: "vamos no recomendado."
**Build:** S1 (critérios 1 a 22) no commit da S1 do simulador. Decisão que sai da fatia: AD-046 (porta 1, com três acréscimos anotados em `Landing`). No `switch`: `switch/simulador.py` (novo) e `GET /api/simulador` em `switch/api.py`; nenhum outro módulo do `switch` mudou. `tests/test_simulador.py` (novo, 57 testes) cobre os critérios 1 a 9 com os exemplos do plano, inclusive os casos fortes (o custo por turno sem arredondar, 300 perguntas com diferença negativa, "24,90" nunca 2490, "1.000" recusado na licença e aceito em pessoas); três mutações da regra derrubam 5, 31 e 18 testes. O critério 10 se prova pela suíte: nenhum teste existente mudou, e `python -m pytest` deu 339 passed. No front: `web/src/pages/Simulador.tsx` (novo), `web/src/api.ts` (`Simulador`, `api.simulador`, `campo` no `ApiError`), `web/src/routes.tsx` e `web/src/components/Shell.tsx`. Os campos são `Input` com `inputMode` num `Form` vertical, cada um num `Form.Item` com rótulo visível e `htmlFor`; a recusa da API vai no `help` do campo que o 422 nomeia. A barra do pago por uso é preta no claro, porque o amarelo sobre o trilho claro não chega a 3:1. `tsc -b` e o build passam; o `web/` não tem lint configurado. **Rodado:** `python -m pytest`; `npm run build` no `web/`; o `switch` real nas portas 8050, 8051 (`SWITCH_MEDICAO` num arquivo que não existe) e 8052 (`SWITCH_USD_BRL=5,50`), bancos descartáveis no scratchpad, `SWITCH_DEMO=1` e gateway falso que levanta erro se chamado (não foi); um script Playwright próprio, em 1440 e 390 px, claro e escuro, pelo clique e pelo teclado: o menu do administrador com o item depois de "Indicadores", o clique que abre `#/simulador`, o cenário inicial com os totais, a diferença, o por pessoa, o percentual, a linha do cenário, "Simulação" e os três avisos sem fechar; cada campo trocado (50 pessoas, "24,90", 300 perguntas no Enter), a chamada com os textos como digitados e a espera de cerca de 400 ms; um valor recusado em cada campo ("0", "1.000", "2,5") com a frase no campo, o resultado e a linha do cenário de antes e os avisos de pé; "Voltar ao cenário inicial" pelo clique e pelo Enter; Tab entre os campos e até o botão, com foco visível; o recálculo lento por stub, com os valores de antes e "Recalculando" sem `Skeleton`; o erro 500 por stub no bloco, com os campos de pé e "Tentar de novo"; o carregando da primeira resposta com dois cartões de `Skeleton`; o sem medição com ícone, frase, próximo passo, dois avisos e nenhum número de custo; o real ao lado do dólar com a cotação; o custo por turno igual ao de "Indicadores"; o gestor e o colaborador sem o item e com a tela de sem permissão e a saída; o cartão de resultado amarelo no escuro; sem rolagem lateral em 390 px: 230 conferências, nenhuma falhou. As capturas foram olhadas para o Gate do `DESIGN.md`, que passa. **Só lido:** o `DESIGN.md` (Gate), as armadilhas do `showcase/README.md`, os tipos instalados citados em `Sources`. **Sem verificar:** o contraste foi medido só a olho nas capturas, nenhum par de cor novo entrou (todos já usados em "Indicadores"); leitor de tela não foi usado. **S2** (critérios 23 a 29) no commit da S2 do simulador. Decisão que sai da fatia: o acréscimo da S2 à AD-046, anotado em `Landing`. No `switch`: `switch.indicators.load_medicao` devolve também `custo_token` (forte, simples e mistura, de `breakeven.scenarios[].cost_per_token`; o que falta, não é número ou não é finito vem `None`, sem anular o resto da medição); `switch.indicators.build` e `GET /api/indicadores` não mudaram. `switch.simulador` chama `switch.breakeven.breakeven` com a licença informada nos dois extremos, `machine_monthly_usd=None` e o turno médio sem arredondar, e preenche `empate` e `resultado.situacao` e `resultado.frase`; `switch/api.py`, `switch/breakeven.py`, `switch/medicao.py`, `switch/router.py` e `switch/limits.py` ficaram fora do diff. `tests/test_simulador_empate.py` (novo, 27 testes) cobre os critérios 23 a 26 com os exemplos do plano: licença 20 e 30 com os números de `medicoes/20261130T081633329158.md:432-434` (e um teste que lê os pontos do próprio `.json`), 96 e 97 perguntas com as frases exatas, "no ponto" em US$ 0,21, o empate igual com 1 e 100.000 pessoas e com 1 e 1.000 perguntas em quatro licenças, o cenário sem custo por token (ausente, 0, "0", "abc", nulo, "NaN") e o arquivo sem cenários. Três mutações da regra derrubam testes: situação comparada sem arredondar aos centavos (1), perguntas por dia arredondadas para baixo (11), licença fixa no `breakeven` (6). `tests/test_indicadores.py` e `tests/test_medicao.py` passam sem mudança; `python -m pytest` deu 366 passed. No front: `web/src/api.ts` (`CenarioEmpate`, `SituacaoSimulador`, `empate`, `situacao` e `frase`) e `web/src/pages/Simulador.tsx` (o cartão "Ponto de empate", largura inteira abaixo dos dois cartões, com `Reveal` índice 2; o carregando ganhou um terceiro cartão de `Skeleton`; o bloco some quando o resultado está em erro). Nenhum par de cor novo: "abaixo" e "acima" são `Tag` `success` e `error` `filled`, pares já em `tests/test_design_tokens.py`; "no ponto" é a `Tag` neutra, a mesma de "Simulação". Achado no uso e corrigido: em 390 px o `extra` do cartão ("na licença de US$ 20,00") sobrepunha o título; a licença passou para a frase que abre o ponto. `tsc -b` e o build passam. **Rodado:** `python -m pytest`; `npx tsc -b` e `npm run build` no `web/`; o `switch` real nas portas 8060 (medição de 30/11), 8061 (`SWITCH_MEDICAO` num arquivo que não existe) e 8062 (`SWITCH_USD_BRL=5,50`), bancos descartáveis no scratchpad, `SWITCH_DEMO=1`, gateway falso que levanta erro se chamado (não foi); um roteiro Playwright pelo MCP, em 1440 e 390 px, claro e escuro: o cenário inicial com "Abaixo da licença" e a frase de US$ 2,07; a licença 30 digitada, com os nove números conferidos contra o relatório e a chamada com `licenca_usd=30`; "Voltar ao cenário inicial" pelo Enter; 96 e 97 perguntas digitadas, com a `Tag` e o ícone trocando e as duas frases exatas; o bloco igual ao trocar perguntas e pessoas (1.000); a licença recusada ("1.000") com o bloco do último cenário aceito; sem rolagem lateral; o sem medição sem o bloco; com cotação, o bloco sem real; o carregando com três `Skeleton`; o erro 500 por stub sem o bloco e "Tentar de novo" que o traz de volta; Tab até "Voltar ao cenário inicial" com contorno de 2,4 px: 183 conferências, nenhuma falhou, rodadas duas vezes (antes e depois da correção do título). As capturas foram olhadas para o Gate do `DESIGN.md`, que passa. **Só lido:** o Gate do `DESIGN.md`, os tipos instalados citados em `Sources`. **Sem verificar:** leitor de tela não foi usado; a captura de página inteira pega a entrada do `Reveal` ao rolar no meio, então os cartões abaixo da dobra foram conferidos rolando até eles.
**Review:** sent at f40e691 (o último commit do build; o commit que registra este envio só traz o `request.md` e esta linha), a um subagente novo no Fable 5.2, lançado de uma sessão no Opus 5.5
**Fix pass:**

## Ordem

É o quinto item da fila a sair, lida de trás para frente (`.prd/chat-corporativo-com-switch.md:73`): a economia estimada, a leitura pelo gestor, o registro em tela própria e os bônus estão fechados. Se sair no corte, o PRD diz o que fica: o ponto de empate na apresentação.

## Problem

O administrador não tem onde ver, no produto, quanto o pago por uso custaria para a empresa do cenário. O PRD promete uma tela em que ele informa quantas pessoas, o preço da licença e quantas perguntas por pessoa por dia, e vê o custo pago por uso contra o das licenças e o ponto de empate (`:42`, `:122`). Hoje essa conta só existe em dois lugares fora do alcance dele: o relatório da medição, um arquivo (`medicoes/20261130T081633329158.md:427-434`), e uma frase do README (`README.md:32`). A busca por "simulad", "empate" e "breakeven" em `web/src` não acha nada, e nenhuma rota do `switch` devolve o ponto de empate.

Quem paga é o autor na banca. O painel de indicadores mostra o custo por turno medido (US$ 0,0094) e a licença de US$ 20 a 30 como baseline, e a pergunta seguinte de quem assiste é "e para 200 pessoas?". Sem a tela, a resposta sai de um slide com um cenário só, e não dá para trocar a premissa na frente da banca. O PRD não traz outra evidência.

Quando isto estiver pronto, o administrador abre "Simulador de retorno", troca as três premissas e lê, para aquele cenário, o custo pago por uso ao lado do custo das licenças e a quantas perguntas por dia os dois empatam. A tela diz que é simulação, que a máquina não está na conta e que a medição não passou por PDF longo, e não chama o resultado de economia da empresa.

## Levantamento

**Rodado em 07/12/2026:** `python -m pytest` na raiz: 282 passed, 2 avisos. `git rev-parse HEAD origin/main`: os dois em `a47d06f`. `grep` de "breakeven", "empate" e "simulad" em `switch/`, `web/src`, `tests/`, `docs/` e `README.md`. Leitura do `medicoes/20261130T081633329158.json` por um script (chaves, custos e chamadas por rota). `grep` das props nos tipos instalados em `web/node_modules/antd/es` (`antd` 6.7.0) e do ícone em `@ant-design/icons/es/icons/`. As contas dos exemplos dos critérios foram refeitas com `Decimal`.
**Só lido:** os arquivos citados abaixo, o PRD, o `CLAUDE.md`, o `STATE.md` inteiro, o plano dos bônus e o Gate do `DESIGN.md`; do showcase, `INDEX.md`, as armadilhas do `README.md` e as linhas citadas de `pages/Roi.tsx`. Nada foi aberto no browser. Nenhuma pergunta foi feita a modelo, de verdade ou falso, e o Compose não foi tocado. O simulador não chama modelo: o build e o uso no browser não pedem nenhuma pergunta paga.

| PRD pede | O que já existe (conferido no código) | O que falta |
| --- | --- | --- |
| "O custo por turno é o medido no conjunto" (`:42`, `:122`) | `switch.indicators.load_medicao` lê do arquivo da medição o custo e o número de chamadas das duas passagens e o turno médio (`switch/indicators.py:33-51`); `_custo_turno` divide o custo da passagem pelo switch pelas chamadas: 0,188126 / 20 = US$ 0,0094063, rótulo "US$ 0,0094", turno médio 827 (`:196-219`; `tests/test_indicadores.py:141`). O caminho vem de `SWITCH_MEDICAO` (`switch/api.py:62`, `:120`) e a imagem leva o arquivo (`Dockerfile:16`) | usar o mesmo número, sem arredondar antes de multiplicar |
| O custo pago por uso contra o das licenças (`:42`) | nada: nenhuma função multiplica pessoas, perguntas e custo por turno | a regra, a rota e a tela |
| O ponto de empate (`:42`, `:65`, `:162`): faixa da rota forte à simples, a mistura do conjunto como um ponto, "escolha do autor", em tokens com tradução em turnos | `switch.breakeven.breakeven` faz essa conta para um par de licenças e devolve tokens e turnos por cenário (`switch/breakeven.py:12-50`, `:78-89`; `tests/test_medicao.py:160-242`). O custo por token de cada cenário está gravado no arquivo, em `breakeven.scenarios[].cost_per_token`, calculado em `switch/medicao.py:123-145`. Para US$ 20: forte 1.054.137 tokens e 1.274 turnos, simples 13.616.747 e 16.458, mistura 1.759.140 e 2.126 | `load_medicao` não lê o custo por token dos cenários; ninguém chama `breakeven` fora da medição; falta a tradução em perguntas por dia |
| Preço da licença informado (`:42`) | `breakeven` aceita `license_min` e `license_max` (`breakeven.py:19-20`); com os dois iguais, os dois pontos de cada cenário saem iguais | chamar com o preço informado |
| "A tela diz que é simulação, que o custo da máquina não está incluído e que a medição não passou por PDF longo" (`:42`, `:122`) | a frase `MACHINE_NOTICE`, "custo da máquina não incluído" (`switch/usage.py:23`); `breakeven` com `machine_monthly_usd=None` não fabrica custo (`breakeven.py:27-30`) | as três frases na resposta e na tela |
| "Não é resultado medido da empresa" (`:42`, `:19`, `:104`) | "Economia estimada" já tem sentido fechado em "Uso": o que as rotas de número e simples deixaram de custar (AD-038, AD-039) | um nome para a diferença que não seja "economia" (P4) |
| Só o administrador (`:42`, `:122`) | `GET /api/indicadores`: 401 sem sessão, 403 "Só o administrador vê os indicadores." sem evento (`switch/api.py:359-378`, AD-036; `tests/test_indicadores.py:90-91`). No front, rota de outro perfil mostra o 403 com saída (`web/src/components/Shell.tsx:210-214`) | a mesma conferência na rota nova; o item no menu (`web/src/routes.tsx:5-19`) e a página em `PAGES` (`Shell.tsx:40`) |
| Indicador sem valor medido não mostra número inventado (`:121`) | `load_medicao` devolve `None` se o arquivo não pode ser lido, e o painel responde `nao_medido` "Ainda não medido." (`indicators.py:50-51`, `:115`) | o mesmo no simulador |
| Real ao lado do dólar (`:57`, `:155-156`) | `with_brl` põe `X_brl` e `X_brl_label` ao lado de todo `X_usd` em texto, e `rate_info` dá a `cotacao` (`switch/usage.py:106-128`, AD-033) | passar a resposta nova por eles |
| Tela | cartão focal amarelo no escuro, carregando no formato da tela e erro por bloco em "Indicadores" (`web/src/pages/Indicadores.tsx:196-227`, `:231-258`) e `BlockError` (`web/src/pages/Uso.tsx:22`); `Reveal` e `CountUp` (`web/src/components/motion.tsx:22`, `:58`) | a tela "Simulador de retorno" |

Banco: nada muda e nada é gravado. A regra das rotas, do limite, do registro e da frase de segurança não muda. O `web/` não tem `@ant-design/charts` instalado (`web/package.json`; AD-032 diz que entra na fatia que desenhar o primeiro gráfico).

Visto e deixado como está: `format_usd` escreve até seis casas e não põe ponto de milhar (`switch/usage.py:75-82`), então os totais do simulador pedem um rótulo próprio de duas casas (critério 1). O 403 de `GET /api/indicadores` não grava `access_denied`, embora a Journey peça o registro de quem tenta abrir o que não é dele (`:132`); está aberto no item 8 do `STATE.md` e a rota nova segue a AD-036 (A6).

## Shape

Reusa `switch.indicators.load_medicao` para o custo por turno, `switch.breakeven.breakeven` para o ponto de empate, `with_brl` e `rate_info` para o real, e no front o cartão focal, o carregando e o erro de "Indicadores" e de "Uso", sem segunda conta do custo por turno e sem segunda forma de ponto de empate. As regras que mudam resultado (ler e recusar cada valor informado, o cenário inicial, o custo do mês, a diferença, o ponto de empate e a situação do cenário contra ele) rodam em `switch.simulador`, que `python -m pytest` alcança; o front manda o texto dos três campos como foi digitado, mostra o que a API devolve e não calcula nem formata número.

1. O administrador abre "Simulador de retorno" ou muda um campo -> `web/src/pages/Simulador.tsx` (new) chama `GET /api/simulador` com `pessoas`, `licenca_usd` e `perguntas_dia`, ou sem nenhum na abertura
2. `switch.api` (exists) - lê a sessão, confere o perfil (401, 403) e passa os três textos adiante
3. `switch.indicators.load_medicao` (exists) - lê o arquivo de `SWITCH_MEDICAO`: custo e chamadas da passagem pelo switch, turno médio e, a partir da S2, o custo por token dos três cenários
4. `switch.simulador` (door 1) - lê e recusa os valores (422), aplica o cenário inicial, calcula o custo pago por uso, o das licenças e a diferença; na S2 chama `switch.breakeven.breakeven` (exists) com o preço informado e traduz os turnos em perguntas por dia
5. `switch.usage.with_brl` (exists) - põe o real ao lado do dólar quando há cotação, e a cotação usada vai na resposta
6. out: `entrada`, `premissas`, `resultado`, `empate`, `avisos`, `nao_medido`, `cotacao`; nada persiste e nada entra em `usage_events`

```mermaid
sequenceDiagram
    participant W as web Simulador.tsx
    participant A as switch.api
    participant M as switch.indicators.load_medicao
    participant S as switch.simulador
    participant B as switch.breakeven.breakeven
    participant U as switch.usage.with_brl
    W->>A: 1. GET /api/simulador?pessoas&licenca_usd&perguntas_dia
    A->>A: 2. sessão e perfil (401, 403)
    A->>M: 3. arquivo da medição
    M-->>A: 3. custo por turno, turno médio, custo por token
    A->>S: 4. três textos e a medição
    S->>B: 4. licença informada (S2)
    B-->>S: 4. tokens e turnos por cenário
    S-->>A: 4. resultado ou 422
    A->>U: 5. cotação
    U-->>W: 6. entrada, premissas, resultado, empate, avisos
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | "ponto de empate" continua o do PRD (`:65`); o simulador o mostra para um preço de licença só, o informado, em vez da faixa de US$ 20 a 30. "Economia estimada" não muda de sentido e não é usada aqui (P4) |
| stored data | nothing to migrate - nada é gravado |
| `switch.indicators.load_medicao` | passa a devolver também o custo por token dos cenários forte, simples e mistura (S2); `switch.indicators.build` e `GET /api/indicadores` ficam iguais (critério 10) |
| readers | "Indicadores" lê o mesmo arquivo e mostra o mesmo custo por turno (critério 2); `switch.medicao` e o relatório não mudam; o `/uso` e o `/registros` da V1 não leem nada disto |
| `web/src/routes.tsx`, `Shell.tsx` | a chave `simulador`, só do administrador, logo depois de `indicadores` (critério 11) |

Data: none - a rota lê o arquivo da medição e a sessão, e não lê nem grava nenhuma tabela de uso.

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `GET /api/simulador` | sessão; `pessoas`, `licenca_usd` e `perguntas_dia`, opcionais, em texto | `entrada`, `premissas`, `resultado`, `empate`, `avisos`, `nao_medido`, `cotacao` | `200`; `401` sem sessão; `403` para gestor e colaborador; `422` valor inválido | só o administrador; os outros recebem 403 "Só o administrador vê o simulador." |

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. A resposta de `GET /api/simulador` e o módulo `switch.simulador` | `{"entrada": {"pessoas": 200, "licenca_usd": "20.00", "licenca_label": "US$ 20,00", "perguntas_dia": 10}, "premissas": {"dias_mes": 22, "custo_turno_usd": "0.009406", "custo_turno_label": "US$ 0,0094", "turno_medio_tokens": 827, "origem": "conjunto de 20 perguntas pelo switch, medição de 30/11/2026"}, "resultado": {"turnos_pessoa_mes": 220, "uso_pessoa_usd": "2.069386", "uso_pessoa_label": "US$ 2,07", "uso_total_usd": "413.877200", "uso_total_label": "US$ 413,88", "licencas_total_usd": "4000.000000", "licencas_total_label": "US$ 4.000,00", "diferenca_usd": "3586.122800", "diferenca_label": "US$ 3.586,12", "percentual": 10, "situacao": "abaixo", "frase": "..."}, "empate": {"ponto": {"id": "mix", "rotulo": "mistura do conjunto, escolha do autor", "tokens_mes": 1759140, "turnos_mes": 2126, "perguntas_dia": 97}, "faixa": [{"id": "forte", "rotulo": "100% na rota forte", "tokens_mes": 1054137, "turnos_mes": 1274, "perguntas_dia": 58}, {"id": "simples", "rotulo": "100% na rota simples", "tokens_mes": 13616747, "turnos_mes": 16458, "perguntas_dia": 748}]}, "avisos": ["...", "...", "..."], "nao_medido": null, "cotacao": null}`; sem medição, `premissas`, `resultado` e `empate` vêm nulos e `nao_medido` traz "Ainda não medido."; `empate` entra na S2; o real segue a AD-033; tipo `Simulador` em `web/src/api.ts` | calcular no front: a conta, o arredondamento e a leitura de "24,90" ficariam fora do que os testes alcançam, porque o `web/` não tem executor de teste, e a tela poderia discordar de "Indicadores". Pôr o simulador dentro de `GET /api/indicadores`: a resposta do painel tem formato fechado na AD-036 e não recebe parâmetros de cenário. `POST`: nada é gravado e a conta é a mesma para os mesmos três valores |

- Acrescentado no build da S1 (AD-046): `resultado.percentual_label` ("10%", com ponto de milhar) e `resultado.cenario` (a linha do cenário pronta, para o front não formatar o número de pessoas e de perguntas); o 422 traz `campo` ao lado de `detail`, para a frase ir ao campo certo sem o front comparar texto. Na S1, `resultado` não traz `situacao` nem `frase` e `empate` vem sempre nulo: entram na S2. Os `_brl_label` de `entrada` e `resultado` têm duas casas e ponto de milhar, como o dólar; o de `premissas.custo_turno`, quatro. Alternativa rejeitada: montar a linha e o percentual no front com `toLocaleString`, que seria formatar número fora do que os testes alcançam.
- Acrescentado no build da S2 (AD-046): cada cenário de `empate` traz também `tokens_mes_label`, `turnos_mes_label` e `perguntas_dia_label` (ponto de milhar) e `aviso`, nulo quando calculado; sem custo por token, os seis números vêm nulos e `aviso` é "O arquivo da medição não traz o custo por token deste cenário.". `empate` não repete a licença: a tela usa `entrada.licenca_label`. A situação compara o pago por uso por pessoa com a licença nos centavos, os mesmos que a frase mostra; "no ponto" diz "igual à licença de ...". Alternativa rejeitada: comparar sem arredondar, que deixaria a frase dizer "US$ 20,00 ..., acima da licença de US$ 20,00".
- Nothing else in this change is hard to reverse. Nenhuma dependência nova entra no `web/` (P6).

## Criteria

### S1: O administrador simula o custo pago por uso contra o das licenças (P1)

O administrador abre "Simulador de retorno", vê o cenário inicial já calculado, troca pessoas, licença e perguntas por dia e lê o custo pago por uso ao lado do custo das licenças, com os três avisos.

**Acceptance Criteria**

1. WHEN o administrador chama `GET /api/simulador` com `pessoas`, `licenca_usd` e `perguntas_dia` THEN o `switch` SHALL responder 200 com `resultado`: `turnos_pessoa_mes` = perguntas por dia vezes `dias_mes`; `uso_pessoa_usd` = turnos vezes o custo por turno medido; `uso_total_usd` = pessoas vezes isso; `licencas_total_usd` = pessoas vezes a licença; `diferenca_usd` = licenças menos pago por uso; `percentual` = pago por uso sobre licenças, inteiro; e cada valor em dólar com um rótulo de duas casas e ponto de milhar
   - 200, 20, 10, com 22 dias -> `turnos_pessoa_mes` 220, `uso_pessoa_label` "US$ 2,07", `uso_total_usd` "413.877200" e "US$ 413,88", `licencas_total_label` "US$ 4.000,00", `diferenca_label` "US$ 3.586,12", `percentual` 10
   - o caso forte: o custo por turno entra na conta sem arredondar (0,188126 / 20 = 0,0094063); com o rótulo "0,0094" a conta daria US$ 413,60, e isso é erro. Com 200, 20 e 300 -> pago por uso US$ 12.416,32, `diferenca_label` "-US$ 8.416,32", `percentual` 310
2. The `switch` SHALL tirar o custo por turno e o turno médio do arquivo de `SWITCH_MEDICAO`, com a mesma conta do indicador "Custo por turno": `premissas.custo_turno_label` é igual ao `medido` do cartão `custo_turno` de `GET /api/indicadores`, e `premissas.turno_medio_tokens` ao `turno_medio_tokens` dele
   - arquivo de 30/11/2026 -> "US$ 0,0094" e 827 nas duas rotas; um arquivo de teste com passagem pelo switch de US$ 0,40 em 20 chamadas -> "US$ 0,0200" nas duas
3. WHEN a rota é chamada sem nenhum dos três parâmetros THEN o `switch` SHALL usar o cenário inicial e devolvê-lo em `entrada`; WHEN vem só parte deles THEN os que faltam SHALL valer o do cenário inicial
   - sem parâmetros -> `entrada` `{"pessoas": 200, "licenca_usd": "20.00", "licenca_label": "US$ 20,00", "perguntas_dia": 10}` (P2); só `pessoas=50` -> 50, "20.00", 10
4. The `switch` SHALL devolver em toda resposta 200 os três `avisos`, nesta ordem e com estas frases (A1): "Isto é uma simulação: os valores saem das premissas informadas e nenhum foi medido na empresa."; "O custo da máquina não está incluído."; "O custo por turno vem de um conjunto de 20 perguntas, com turno médio de 827 tokens, que não passou por PDF longo."; o número de perguntas e o turno médio da terceira saem do arquivo
5. IF um valor informado não pode ser lido ou está fora da faixa THEN o `switch` SHALL responder 422 com uma frase que nomeia o campo, sem calcular
   - `pessoas`: "0", "-5", "abc", "1,5", "100001" -> "Informe de 1 a 100.000 pessoas."; "1.000" -> 1000; "1000" -> 1000
   - `licenca_usd`: "0", "-1", "abc", "1.000", "24,905", "1001" -> "Informe o preço da licença em dólar, de 0,01 a 1.000,00."; "24,90" e "24.90" -> "24.90", nunca 2490
   - `perguntas_dia`: "0", "2,5", "1001" -> "Informe de 1 a 1.000 perguntas por pessoa por dia."; "1" -> 1
6. IF quem chama não tem sessão THEN o `switch` SHALL responder 401 "Entre com seu e-mail e senha."; IF é gestor ou colaborador THEN 403 "Só o administrador vê o simulador."; nos dois casos, e em toda chamada do administrador, o número de linhas de `usage_events` SHALL ficar igual
7. IF o arquivo da medição não pode ser lido THEN o `switch` SHALL responder 200 com `premissas`, `resultado` e `empate` nulos, `nao_medido` "Ainda não medido.", `entrada` com os valores lidos e os dois primeiros `avisos`, sem nenhum número de custo
8. WHERE `SWITCH_USD_BRL` traz uma cotação válida THEN cada campo `_usd` da resposta SHALL ganhar `_brl` e `_brl_label`, e `cotacao` SHALL vir preenchida; sem cotação, só o dólar e `cotacao` nula (AD-033)
   - cotação 5,50, cenário inicial -> `uso_total_brl` "2276.324600" e `cotacao.label` "R$ 5,50"; cotação vazia ou "abc" -> nenhum campo `_brl`
9. WHERE `SWITCH_MACHINE_MONTHLY_USD` está informada THEN a resposta SHALL ser a mesma de quando não está, com o segundo aviso (P5)
10. The `switch` SHALL manter `GET /api/indicadores`, `switch.medicao` e `switch.breakeven` como estão: `tests/test_indicadores.py` e `tests/test_medicao.py` passam sem mudança
11. WHEN o administrador abre o menu THEN "Simulador de retorno" SHALL aparecer logo depois de "Indicadores" e abrir `#/simulador`; o gestor e o colaborador SHALL não ter o item, e ao digitar `#/simulador` SHALL ver a tela de sem permissão com a saída que as outras rotas já mostram
12. WHEN o administrador abre a tela THEN ela SHALL chamar `GET /api/simulador` sem parâmetros e mostrar três campos com rótulo visível, "Pessoas", "Preço da licença (US$ por pessoa por mês)" e "Perguntas por pessoa por dia", preenchidos com `entrada`
13. WHEN a resposta chega THEN a tela SHALL mostrar, com os rótulos que a API devolve: o custo pago por uso no mês e o custo das licenças no mês, lado a lado; a diferença, com o nome "Diferença no cenário" (P4); o custo pago por uso por pessoa; o percentual; e uma linha com o cenário calculado, tirada de `entrada` e `premissas` ("200 pessoas, licença de US$ 20,00, 10 perguntas por dia, 22 dias no mês, US$ 0,0094 por turno")
14. The tela SHALL mostrar a palavra "Simulação" junto do título e os `avisos` da resposta, sem botão de fechar, em todo estado em que há resposta: com resultado, depois de um 422 e sem medição
15. WHEN o administrador muda um campo e para de digitar por 400 ms, ou aperta Enter, THEN a tela SHALL chamar `GET /api/simulador` com os três textos como estão nos campos e mostrar o que voltar; a tela SHALL não calcular nem formatar valor (A3)
16. IF a API responde 422 THEN a tela SHALL mostrar a frase da resposta junto dos campos, e o resultado SHALL continuar o do último cenário aceito, com a linha do cenário dizendo de que valores ele é
17. WHEN o administrador usa "Voltar ao cenário inicial" THEN a tela SHALL chamar a rota sem parâmetros, preencher os campos com `entrada` e tirar a frase de recusa
18. WHILE a primeira resposta não chegou THEN a tela SHALL mostrar um `Skeleton` no formato dela; WHILE um recálculo corre THEN os valores de antes SHALL ficar à vista, sem `Skeleton`; IF a chamada falha por outro motivo que não o 422 THEN o bloco do resultado SHALL mostrar "Não foi possível carregar." com "Tentar de novo", e os campos SHALL continuar de pé
19. IF a resposta traz `nao_medido` THEN o bloco do resultado SHALL mostrar um ícone, a frase "Ainda não medido." e o próximo passo "O arquivo da medição não foi lido. Sem ele o simulador não calcula.", sem nenhum número de custo
20. WHERE a resposta traz `cotacao` THEN cada valor em dólar do resultado SHALL mostrar ao lado o real, como "R$ ... estimado, cotação de R$ ..."
21. WHILE a janela tem 390 px THEN a tela SHALL não rolar de lado, e os três campos e "Voltar ao cenário inicial" SHALL ser alcançáveis pelo toque e pelo teclado, com foco visível
22. WHEN a fatia fecha THEN a tela SHALL ter sido usada no browser com o `switch` real noutra porta e banco descartável, em 1440 e 390 px, claro e escuro, pelo clique e pelo teclado: o cenário inicial; cada campo trocado; "24,90" na licença; um valor recusado em cada campo; "Voltar ao cenário inicial"; o carregando, o erro e o sem medição (com `SWITCH_MEDICAO` apontando para um arquivo que não existe); o gestor e o colaborador sem o item e com a tela de sem permissão; o custo por turno conferido contra "Indicadores"; e o Gate do `DESIGN.md`

### S2: O administrador vê o ponto de empate do cenário (P1)

Na mesma tela, o administrador lê a quantas perguntas por pessoa por dia o pago por uso empata com a licença informada, com a faixa da rota forte à simples, e se o cenário dele está abaixo ou acima desse ponto.

**Acceptance Criteria**

23. WHEN o administrador chama `GET /api/simulador` THEN a resposta SHALL trazer `empate`, calculado por `switch.breakeven.breakeven` com a licença informada e o custo por token de cada cenário gravado no arquivo da medição: `ponto` é a mistura do conjunto, com o `rotulo` "mistura do conjunto, escolha do autor"; `faixa` traz "100% na rota forte" e "100% na rota simples", nesta ordem; cada um com `tokens_mes`, `turnos_mes` e `perguntas_dia` (turnos sobre `dias_mes`, arredondado)
    - licença 20 -> ponto 1.759.140 tokens, 2.126 turnos, 97 por dia; forte 1.054.137, 1.274, 58; simples 13.616.747, 16.458, 748
    - o caso forte: licença 30 -> ponto 2.638.710, 3.189, 145; forte 1.581.205, 1.911, 87; simples 20.425.121, 24.687, 1.122. Os tokens e os turnos de 20 e de 30 são os do relatório `medicoes/20261130T081633329158.md:432-434`
24. WHEN o `resultado` é calculado THEN `situacao` SHALL dizer se o custo pago por uso por pessoa fica abaixo da licença ("abaixo"), acima ("acima") ou igual ("no ponto"), e `frase` SHALL dizer isso com os dois valores
    - licença 20: 96 perguntas por dia -> US$ 19,87 por pessoa, "abaixo", "Neste cenário o pago por uso custa US$ 19,87 por pessoa no mês, abaixo da licença de US$ 20,00."; 97 -> US$ 20,07, "acima", "Neste cenário o pago por uso custa US$ 20,07 por pessoa no mês, acima da licença de US$ 20,00."
25. The `empate` SHALL depender só da licença: com a mesma licença, 1 pessoa e 100.000 pessoas, ou 1 e 1.000 perguntas por dia, devolvem o mesmo `empate`
26. IF o arquivo da medição não traz o custo por token de um cenário, ou ele é zero, THEN esse cenário SHALL vir com `aviso` no lugar dos números, e os outros SHALL vir calculados; IF a medição não pode ser lida THEN `empate` SHALL vir nulo (critério 7)
27. WHEN a resposta traz `empate` THEN a tela SHALL mostrar um bloco "Ponto de empate" com: o `ponto` em perguntas por pessoa por dia como o número maior, com os turnos e os tokens por pessoa no mês e o `rotulo`; a `faixa`, da rota forte à simples, com os mesmos três números; a licença do cenário; e a `frase` da situação, com um ícone além da cor
28. WHEN o administrador muda a licença THEN o bloco "Ponto de empate" SHALL mostrar o que a resposta nova devolve; WHEN muda pessoas ou perguntas por dia THEN só a `frase` da situação SHALL mudar nesse bloco
29. WHEN a fatia fecha THEN a tela SHALL ter sido usada no browser como na S1, em 1440 e 390 px, claro e escuro: a licença 20 e a 30 conferidas contra o relatório da medição; a passagem de 96 para 97 perguntas por dia digitada, com a situação mudando; o cenário inicial com "abaixo"; o sem medição; e o Gate do `DESIGN.md`

## Design

Nenhuma captura veio com o pedido. A tela segue o `DESIGN.md` e as telas que o `web/` já tem; o Gate do `DESIGN.md` fecha as duas fatias.

| Peça | Elemento focal (o que se lê em dois segundos) | Padrões compostos | Motion | Estados |
| --- | --- | --- | --- | --- |
| Resultado (S1) | os dois totais do mês lado a lado, pago por uso e licenças, com uma barra do pago por uso sobre as licenças; é o cartão amarelo no escuro | cartão focal de "Indicadores" (`web/src/pages/Indicadores.tsx:196-227`), a barra com `Progress` (`:79-94`), o real ao lado do dólar (`:67-71`); do showcase, a ideia de premissas num cartão e resultado ao lado (`showcase/src/pages/Roi.tsx:30-64`), sem `Slider` e sem cenários prontos | `Reveal` na entrada dos cartões (`web/src/components/motion.tsx:22`); nada novo; os valores trocam sem `CountUp`, porque o rótulo vem pronto da API | carregando no formato da tela; recálculo com os valores de antes; 422 junto dos campos; erro no bloco; sem medição com ícone e próximo passo |
| Premissas (S1) | os três campos com rótulo visível | campo de texto com `inputMode`, lido pela API, como o diálogo de bônus depois do passe de correção (`web/src/pages/Limites.tsx:263-268`); a armadilha do `InputNumber` em pt-BR, "99,50" vira 9950 (`showcase/README.md:61`), é o motivo de não usar `InputNumber` aqui | nenhum | frase de recusa junto dos campos; "Voltar ao cenário inicial" |
| Avisos (S1) | a palavra "Simulação" junto do título | `Tag` em pílula (`Indicadores.tsx:46`) e `Alert` sem fechar | nenhum | sempre à vista |
| Ponto de empate (S2) | as perguntas por dia que empatam | `Descriptions` para os três números de cada cenário (`Indicadores.tsx:104-110`); a situação como `Tag` com ícone (`:46`) | o mesmo `Reveal` | sem medição; cenário sem custo por token |

Verde e vermelho só aparecem na situação, que é estado de sistema (AD-025), e sempre com ícone e texto. Nenhum gráfico entra (P6). Os ícones saem de `@ant-design/icons` (`CalculatorOutlined` no menu).

## Out of scope

| Excluded | Why |
| --- | --- |
| Chamar a diferença de economia da empresa | o PRD deixa fora: depende de um uso por pessoa que não existe (`:19`, `:104`) |
| O custo da máquina na conta, mesmo informado | o PRD manda a tela dizer que não está incluído (`:42`, `:122`); a AD-012 fecha que não há máquina da empresa a precificar (P5) |
| Gráfico do ponto de empate e `@ant-design/charts` | dependência nova a cinco dias da tag, com a armadilha de fonte do G2 anotada no item 2 do `STATE.md`; os dois totais e a barra já dizem o resultado (P6) |
| Dias por mês como quarto campo | o PRD lista três valores informados (`:42`); os dias ficam à vista como premissa (P1) |
| Escolher a mistura de rotas ou o custo por turno | "o custo por turno é o medido no conjunto" (`:42`); a faixa da S2 mostra os dois extremos |
| Licença informada em real | a licença do PRD é em dólar; o real aparece só como estimativa ao lado, pela AD-033 |
| Guardar o cenário, pô-lo no endereço ou exportá-lo | capacidade nova; ao sair da tela o cenário volta ao inicial (A4) |
| Simulador para o gestor ou o colaborador | o PRD o dá ao administrador (`:42`, `:122`) |
| `access_denied` no 403 da rota nova | é regra do registro, aberta no item 8 do `STATE.md` para as rotas de administrador, e não se resolve só aqui (A6) |
| O ponto de empate no `/uso` da V1 e no README | o HTML da V1 sai numa tarefa à parte; o README é da `docs-writer`, na entrega |
| Refazer a medição ou medir com PDF longo | o número é o de 30/11/2026; medir de novo custa pergunta paga e muda o painel |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| A1. As três frases de aviso | as do critério 4 | dizem o que o PRD manda dizer (`:42`), sem prometer economia; a terceira usa os números do arquivo - user, 07/12/2026: "vamos no recomendado." | y |
| A2. Faixas aceitas | pessoas de 1 a 100.000, inteiro; licença de 0,01 a 1.000,00, até duas casas, com vírgula ou ponto; perguntas por dia de 1 a 1.000, inteiro | cobrem o cenário de 200 pessoas com folga e recusam o que seria erro de digitação; "1.000" na licença é recusado em vez de adivinhado - user, 07/12/2026: "vamos no recomendado." | y |
| A3. Quando recalcula | 400 ms depois da última tecla, ou no Enter; sem botão "Simular" | a conta é local e rápida, e trocar a premissa na frente da banca fica a um gesto - user, 07/12/2026: "vamos no recomendado." | y |
| A4. Cenário ao sair da tela | volta ao inicial | nada é gravado e nenhuma outra tela lê o cenário - user, 07/12/2026: "vamos no recomendado." | y |
| A5. Arredondamentos | rótulo de dinheiro com duas casas e ponto de milhar; `percentual` inteiro; perguntas por dia do empate arredondadas para o inteiro mais próximo; a conta usa o valor sem arredondar | o total do mês se lê em dólares e centavos; o custo por turno continua com quatro casas, como no painel - user, 07/12/2026: "vamos no recomendado." | y |
| A6. O 403 sem evento | como `GET /api/indicadores` (AD-036) | uma regra só para as rotas do administrador, até o item 8 do `STATE.md` ser decidido - user, 07/12/2026: "vamos no recomendado." | y |
| A7. Item do menu | "Simulador de retorno", só do administrador, logo depois de "Indicadores" | é o nome do PRD (`:31`), e as duas telas leem a mesma medição - user, 07/12/2026: "vamos no recomendado." | y |
| A8. Banco e modelo no build | banco descartável noutra porta; nenhuma pergunta a modelo, de verdade ou falso; `data/switch.db` e o Compose não são tocados | o simulador não chama modelo nem lê uso - user, 07/12/2026: "vamos no recomendado." | y |
| P1. Dias do mês da conta | 22 dias úteis, fixos, escritos na tela como premissa | é uso de trabalho, e 30 dias inflaria o custo pago por uso em um terço sem ninguém ter pedido; um quarto campo sairia do que o PRD lista - user, 07/12/2026: "vamos no recomendado." | y |
| P2. Cenário inicial | 200 pessoas, licença de US$ 20,00 e 10 perguntas por pessoa por dia (critério 3) | 200 é o cenário do PRD; US$ 20 é a licença mais barata, o lado mais difícil para a aposta; 10 por dia é um número redondo que a banca entende, e fica longe do ponto de empate (97), o que a tela mostra em vez de esconder - user, 07/12/2026: "vamos no recomendado." | y |
| P3. O ponto de empate da tela | a mistura do conjunto como o ponto, marcada "escolha do autor", com a faixa de 100% na rota forte a 100% na rota simples, tudo no preço de licença informado (critérios 23 e 27) | é o que a Journey descreve (`:162`), e a mistura é o cenário que bate com o custo por turno que a S1 usa (US$ 20 / US$ 0,0094063 = 2.126 turnos) - user, 07/12/2026: "vamos no recomendado." | y |
| P4. Nome de licenças menos pago por uso | "Diferença no cenário", nunca "economia" (critério 13) | o PRD não afirma que a empresa economiza (`:19`, `:104`), e "Economia estimada" já quer dizer outra coisa em "Uso" (AD-038) - user, 07/12/2026: "vamos no recomendado." | y |
| P5. A máquina com `SWITCH_MACHINE_MONTHLY_USD` informada | não entra na conta do simulador, e o aviso fica (critério 9) | o PRD manda a tela dizer que a máquina não está incluída (`:42`), e a AD-012 fecha que não há máquina da empresa; dividir o valor por um número de pessoas digitado fabricaria um custo por pessoa - user, 07/12/2026: "vamos no recomendado." | y |
| P6. Gráfico do ponto de empate com `@ant-design/charts` | não entra nesta feature | seria a primeira dependência de gráfico do `web/`, com a fonte do G2 por resolver, a cinco dias da tag e com sete itens da fila ainda por planejar; os dois totais com a barra e o bloco do ponto de empate dão o elemento focal sem ela - user, 07/12/2026: "vamos no recomendado." | y |

**Open questions:** none - P1 a P6 respondidas pelo autor em 07/12/2026 ("vamos no recomendado.") e A1 a A8 confirmadas na mesma resposta, dada à mensagem que trazia as seis perguntas e o pedido de confirmação das premissas; registradas acima.

## Prazo e corte

Hoje é 07/12; a revisão é 08/12 e a tag 12/12. A regra do ponto de empate já existe e tem teste; entram um módulo de conta, uma rota de leitura, os testes dos critérios 1 a 10 e 23 a 26, e uma tela. Estimativa: S1 um dia com o uso no browser, S2 meio dia, revisão e passe de correção no meio dia seguinte. Se apertar, sai a S2: a S1 sozinha mostra o custo contra as licenças, e o ponto de empate fica na apresentação, como a regra de corte prevê. Cortar a feature inteira depois do build é reverter os commits; nada é gravado e nenhuma outra tela depende dela.

## Differences from the source

None - nenhuma fonte visual veio com o pedido; o PRD é a fonte, e o plano segue o que ele diz.

## Sources

- `.prd/chat-corporativo-com-switch.md:17-19`, `:42`, `:65`, `:72-73`, `:104`, `:121-122`, `:162` - binding - o número da aposta e o que ele não cobre, o simulador, o ponto de empate, o lugar na fila e o que a tela não afirma
- AD-012 (sem máquina da empresa), AD-033 (o real ao lado do dólar), AD-036 (o painel, o custo por turno e o 403 do administrador), AD-038 e AD-039 (o sentido de "economia estimada"), AD-032 (o `web/` e quando entra a dependência de gráfico), AD-025 (verde e vermelho só em estado de sistema) - binding
- `medicoes/20261130T081633329158.json` e `.md` - binding - os números dos exemplos
- Componentes e props, conferidos nesta sessão nos tipos instalados (`web/node_modules`, antd 6.7.0, `@ant-design/icons` 6.3.4):
  - `Input` `status`: `antd/es/input/Input.d.ts:35`; `prefix` e `suffix`: `@rc-component/input/lib/interface.d.ts:5-6`; `onPressEnter`, `readOnly` e `inputMode` já em uso em `web/src/pages/Limites.tsx`
  - `Alert` `title`, `description`, `type`: `antd/es/alert/Alert.d.ts:48`, `:54`, `:31` (`message`, `:52`, é o nome antigo e não entra)
  - `Progress` `percent`, `showInfo`, `strokeColor`, `railColor`: `antd/es/progress/progress.d.ts:54`, `:57`, `:60`, `:63` (`trailColor`, `:62`, está obsoleto)
  - `Descriptions` `items`, `column`, `size`: `antd/es/descriptions/index.d.ts:66`, `:53`, `:46`
  - `Card`, `Row`, `Col`, `Flex`, `Tag`, `Typography`, `Skeleton`, `Button`: já usados em `web/src/pages/Indicadores.tsx` e `Limites.tsx`, sem prop nova
  - Ícones: `CalculatorOutlined`, `UndoOutlined`, `InfoCircleOutlined` em `@ant-design/icons/es/icons/*.d.ts`
- Conferidos no build da S1, nos tipos instalados: `Alert` `showIcon` e `icon` (`antd/es/alert/Alert.d.ts:65`, `:75`); `Form.Item` `htmlFor` (`antd/es/form/FormItemLabel.d.ts:11`), `validateStatus` (`antd/es/form/FormItem/index.d.ts:30`) e `help` (`antd/es/form/FormItemInput.d.ts:17`); `Empty` `image` e `description` (`antd/es/empty/index.d.ts:28-29`); `Form` `layout` e `requiredMark` já em uso em `web/src/pages/Entrada.tsx`; ícones `FileSearchOutlined` (o vazio do critério 19) e `LoadingOutlined` em `@ant-design/icons/es/icons/*.d.ts`. O contraste da situação fica para a S2.
- Conferidos no build da S2, nos tipos instalados (antd 6.7.0): `Tag` `color`, `variant` e `icon` (`antd/es/tag/index.d.ts:29`, `:30`, `:36`); `Card` `title` (`antd/es/card/Card.d.ts:40`); `Descriptions` `items`, `column`, `size` e `styles` (`antd/es/descriptions/index.d.ts:66`, `:53`, `:46`, `:65`); ícones `AimOutlined`, `CheckCircleOutlined`, `CloseCircleOutlined` e `MinusCircleOutlined` em `@ant-design/icons/es/icons/*.d.ts`. O contraste da situação usa os pares `light-success`/`light-success-bg`, `light-error`/`light-error-bg` e os do escuro, já em `tests/test_design_tokens.py`; nenhum par novo.
- Sem confirmação no plano, a conferir no build antes de usar: `Alert` `showIcon` e `icon`; o ícone do vazio do critério 19; o contraste da situação "acima" e "abaixo" sobre o cartão, que entra em `tests/test_design_tokens.py` se for par de cor novo
