# Review: economia-estimada

Revisor: subagente novo, que não escreveu o código. Base `76e7597`, HEAD `70419b8` (S1 `239b8fb`, STATE `b90527c`, S2 `70419b8`), mais o `plan.md` não commitado (só a linha `**Review:**`). Data: 2026-12-03.

## Veredito

**Pronto, com um achado pequeno para o passe de correção.** S1 e S2 foram construídas, testadas e commitadas como o plano pede. A regra mora no `switch` e os testes novos derrubam cada mutação de regra que tentei. Na tela, administrador, gestora e colaboradora leem o que os critérios 1 a 24 pedem, nas duas portas e com as variáveis ligadas e desligadas. O único desvio do texto aprovado está no critério 12: quando `GET /api/uso` falha, o erro aparece nos quatro blocos, e o critério diz que os outros "SHALL continuar de pé" (achado 1). O builder já tinha declarado isso como limite, mas o critério continua escrito do outro jeito. O resto são observações.

## Como foi conferido

- **Rodado:** `python -m pytest` na raiz: 228 passed, 2 avisos. `npx tsc -b` em `web/`: saída 0. Build do front com `npx vite build --outDir <scratchpad>/distcheck`: passou. Usei outra pasta de saída para não reescrever o `web/dist` que os apps em 8021 e 8022 servem.
- **Mutações (numa cópia do HEAD por `git archive`, no scratchpad, fora do repositório):** seis mudanças de regra contra `tests/test_economia.py`, `tests/test_economia_setor.py` e `tests/test_estimate.py`. Todas as de regra derrubaram ao menos um teste. Detalhe em "Regras e testes".
- **Browser:** MCP `playwright` (Chromium). Nos apps em 8021 (sem variáveis) e 8022 (`SWITCH_MACHINE_MONTHLY_USD=100`, `SWITCH_USD_BRL=5,50`) só fiz leitura: entrar (`POST /api/entrar`, que grava sessão no banco descartável deles) e abrir telas. Nada de chat, nem `PUT`. Para o critério 14 e para o vazio de verdade subi duas cópias minhas do `switch` com o `run_switch.py` do scratchpad e bancos novos fora do repositório: **8031** com o seed sintético (`scratchpad/rev-a.db`) e **8032** com banco vazio (`scratchpad/rev-b.db`), as duas sem variáveis de máquina e cotação. Parei as duas no fim. 8021 e 8022 continuam de pé.
- **Estados que os dados não têm, por stub no browser (`page.route`):** `GET /api/uso` atrasado 4 s (carregando), 500 (erro de rede), `estimated_gross_label` trocado por um objeto (erro de desenho) e `estimated_empty: true` com a máquina informada (vazio com máquina e saldo).
- **Capturas:** a pasta `.specs/features/economia-estimada/captures/` não existe. O `request.md` diz "Nenhuma captura veio junto" e o plano diz "Nenhuma captura veio com o pedido". Não houve captura para comparar. As telas foram julgadas contra o PRD, os critérios, o `## Design` do plano e o `DESIGN.md`. As imagens da revisão estão em `.playwright-mcp/rev-*.png` (fora do git).
- **Não verificado aqui:** `docker compose up` com a variável nova e qualquer pergunta a modelo de verdade, porque as portas 8000, 4000 e 11434 são de outro Compose e não há `.env`. O `docker-compose.yml` e o `.env.example` foram só lidos.

## Achados

### 1. Critério 12: com `GET /api/uso` falhando, o erro não fica só no bloco (pequeno)

O critério diz: "IF a resposta falha ou o bloco quebra ao desenhar THEN o erro SHALL ficar só nele, com 'Tentar de novo', e os outros blocos de 'Uso' SHALL continuar de pé".

Evidência: com o stub de 500, os quatro cartões mostram `Alert` de erro ("Total do mês", "Economia estimada", "Custo por modelo" e "Por setor"; `.playwright-mcp/rev-stub-500-1440.png`). Os quatro blocos leem a mesma chamada (`web/src/pages/Uso.tsx`, `fetchUso` → um `Load` para todos). Com o erro de desenho (rótulo inválido), só "Economia estimada" mostra o erro, e "Tentar de novo" volta tudo ao normal. Essa metade do critério está cumprida.

O builder anotou isso como limite (2) da S1, "como no núcleo". O texto do critério aprovado, porém, não foi mudado. Há duas saídas: (a) reescrever o critério 12 para dizer o que a tela faz (o erro de desenho fica no bloco; a falha da chamada aparece em cada bloco que depende dela, cada um com "Tentar de novo"), registrando como decisão; ou (b) separar a chamada, o que muda a API e não vale para este item. Recomendo (a). Mudar o texto de um critério aprovado é decisão do autor.

### Observações (sem pedido de mudança)

- **O título do setor apertado em 390 px com cotação.** Aparece "Finan…" e "Jurídi…" no cartão do setor (`.playwright-mcp/rev-admin-8022-390-dark-2.png`, `-3.png`). Vem do `extra` com custo e real, que existia antes desta feature. O builder registrou como limite (4) da S2. Não é desta feature, mas pesa no Gate do `DESIGN.md` quando a página for fechada.
- **A soma em real pode diferir em R$ 0,000001** (limite (2) da S2, regra da AD-033). Em dólar a soma é exata; conferi na tela abaixo.
- **V1 e a variável:** com `SWITCH_MACHINE_MONTHLY_USD=100`, a `/uso` da V1 do administrador grava `data-machine="100.00"` e a manda de volta como query no refresh. O resultado é o mesmo valor, então não há efeito visível. Só registro.
- **Front sem teste automatizado:** "a frase aparece uma vez" (5), o vazio (11), o carregando e o erro (12) e o tamanho e a cor (13) só se provam no browser. O plano aceita isso (critérios 15 e 24), e eu conferi cada um abaixo.

## Pedido, frase por frase

Os pedidos de plano e de revisão do plano estão fechados no `plan.md` (Ordem, Levantamento, critérios EARS, portas, fatias, Design, Sources, P1 a P4 com "y", Prazo e corte, `**Approved**`). Daqui em diante, o pedido de build.

**Build da S1**

1. "Só a S1, critérios 1 a 15 ... a variável SWITCH_MACHINE_MONTHLY_USD (porta 1) e o gestor sem máquina nem saldo (P4, critério 8)": `239b8fb`. Feito.
2. "A conta, a variável, a query no lugar da variável e o que o gestor e o colaborador não recebem ficam em switch/usage.py e switch/api.py, cobertos por python -m pytest": `machine_from_env` e `estimated_empty` em `usage.py`, P4 em `usage.present`, ordem query → variável em `api._usage`; `tests/test_economia.py`. Feito.
3. "O front só desenha os rótulos prontos: não formata nem calcula dinheiro, e o 'Total bruto' não usa CountUp": `Valor` só concatena o rótulo e "estimado, cotação de …", como o `Dinheiro` já fazia; o vazio vem de `estimated_empty`; sem `CountUp` no bloco. Feito.
4. "as linhas 87-92 de tests/test_estimate.py mudam ... Nenhum outro teste existente muda": o diff de `76e7597..HEAD` em `tests/test_estimate.py` é só esse trecho; `git diff 239b8fb HEAD -- tests/` mostra só o arquivo novo da S2. Feito.
5. "A variável entra no docker-compose.yml (...) e no .env.example vazia ... registre como AD nova": as duas linhas estão lá; AD-038 no STATE. Feito (lido).
6. "web/src/pages/Uso.tsx e os tipos em web/src/api.ts ... A frase 'custo da máquina não incluído' sai do rodapé e vai para o bloco": o `Footer` perdeu a frase; o bloco a mostra; contei uma ocorrência na página do administrador (8021) e da Helena (8021 e 8022), e zero para o administrador com a máquina (8022). Feito.
7. "Uso no browser (critério 15) ... carregando e o erro do bloco por stub. No critério 14, pergunte no chat como a Helena": refeito por mim, ver abaixo. Feito, com o achado 1.
8. "Fazer um commit da S1 em pt-BR ... autor contato.yang@gmail.com, depois de procurar no stage os nomes da origem": autor confere nos três commits; a busca pelos nomes da origem (a lista fica no `CLAUDE.local.md`, fora do git) no diff `76e7597..HEAD` não acha nada. Feito.
9. "switch/router.py e switch/limits.py ficam fora do diff": não estão no `--stat`. Feito.

**Build da S2**

1. "Só a S2, critérios 16 a 24 ... nos nomes da porta 2, sem estimated_net_* no setor nem na pessoa": `SECTOR_ESTIMATE` e `PERSON_ESTIMATE` em `usage.py`; `test_sector_and_person_carry_only_the_door_2_names` afirma o conjunto exato de chaves. Feito.
2. "A soma ... usa o mesmo _estimate ... O turno com setor diferente do atual da pessoa e o turno com sector_id nulo seguem o critério 17": `_estimate_part` chama `_estimate`; os testes dos dois casos existem e caem com a mutação 2. Feito.
3. "Nenhum teste existente muda ... tests/test_indicadores.py e tests/test_limits.py sem mudança": confere. Feito.
4. "SectorCard e PeopleTable ... Critério 21: a /uso da V1 continua como está, e o gestor não vê máquina nem saldo": as três linhas no cartão e a coluna na tabela estão na tela. A V1 foi aberta por mim no browser (o builder só usou `curl`): o administrador em 8022 lê "Rota simples", "Rota de número", "Total bruto", "Saldo estimado: -US$ 99,9756 estimado" e "Máquina no mês: US$ 100,00"; a Helena lê as três linhas e "custo da máquina não incluído", sem máquina nem saldo. Feito.
5. "Confira na mesma tela que a soma dos setores bate com o 'Total bruto' ... abra 'Limites' uma vez como administrador e como gestora": conferido (ver tabela). "Limites" abriu como administrador (8022) e Helena (8021), sem erro. Feito.
6. "Revisão ... Grave o veredito no review.md e na linha **Review:**": este arquivo. O passe de correção e a linha `**Fix pass:**` ficam com quem constrói.

## Uso no browser

| Perfil | Onde, tamanho e modo | Resultado |
| --- | --- | --- |
| Administrador | 8022, 1440 claro e escuro | Bloco ao lado do total: "Total bruto US$ 0,0244 estimado" (30 px, 700, conferido no `getComputedStyle`), "Rota de número: US$ 0,014", "Rota simples: US$ 0,0104", "Máquina no mês: US$ 100,00", "Saldo estimado: -US$ 99,9756 estimado", cada um com o real e a cotação embaixo; a frase da máquina não aparece. No escuro o bloco é grafite `rgb(38, 41, 45)` e o amarelo `rgb(255, 214, 10)` continua só no total do mês. Setores: Financeiro US$ 0,019575 + Jurídico US$ 0,004825 + RH US$ 0,00 = US$ 0,0244; rotas 0,014 + 0 = 0,014 e 0,005575 + 0,004825 = 0,0104; pessoas do Financeiro 0,014 + 0,005575 + 0 = 0,019575. `scrollWidth` 1440 |
| Administrador | 8022, 390 escuro | `scrollWidth` 375 = `clientWidth` 375 (janela 390, menos a barra): sem rolagem lateral. O real quebra em duas linhas; a tabela de pessoas rola dentro do cartão; título do setor apertado (observação) |
| Administrador | 8021, 1440 claro | Sem real; "custo da máquina não incluído" uma vez, dentro do bloco; sem máquina nem saldo |
| Helena | 8022, 1440 escuro; 390 claro | "Total bruto US$ 0,019575 estimado", as duas rotas, "custo da máquina não incluído" uma vez, sem "Máquina no mês" nem "Saldo estimado", apesar da variável 100. A API devolve só o setor `financeiro`, com o mesmo total. 390: `scrollWidth` 375 = `clientWidth` |
| Helena | 8021, 1440 claro | Mesmo bloco, sem real, a frase uma vez |
| Ana | 8021 e 8022, 1440 claro | Sem bloco de economia, sem "Máquina", sem a frase; "estimado" 0 vezes em 8021 e 1 vez em 8022, no real do próprio custo |
| Helena (critério 14) | 8031 (cópia minha), 1440 claro | Antes, "US$ 0,019575 estimado". No chat: "O que é uma nota de débito?" → Rota simples, `cheap-gemini`, 300 + 200, US$ 0,000375; "Confira o cadastro do CPF 123.456.789-09 no sistema." → Rota de número, `local-qwen`, 300 + 200, US$ 0,00. Depois, "US$ 0,0296 estimado". Conta com `switch/pricing.py`: forte 300 + 200 = 0,0052; (0,0052 − 0,000375) + 0,0052 = 0,010025; 0,019575 + 0,010025 = 0,0296. Confere |
| Administrador (vazio real) | 8032 (cópia minha, banco vazio), 1440 claro | Ícone `FundOutlined`, "Nenhum turno nas rotas de número e simples neste mês. A economia aparece depois da primeira resposta nessas rotas." e "custo da máquina não incluído" |
| Administrador (stubs) | 8021 e 8022, 1440 claro | Carregando: títulos "Total do mês", "Economia estimada", "Custo por modelo", "Por setor"; o bloco mostra `Skeleton` sem título e com 3 linhas. 500: erro nos quatro blocos (achado 1). Rótulo inválido: erro só em "Economia estimada"; "Tentar de novo" volta tudo. `estimated_empty: true` com a máquina: vazio, mais "Máquina no mês" e "Saldo estimado" (critério 11) |
| V1 `/uso` | 8022, 1440 | Ver item 4 da S2 acima |
| "Limites" | 8022 administrador, 8021 Helena | Abre com teto, distribuído e reserva, sem erro |

## Regras e testes

| Regra (critério) | Teste | Cai se a regra estiver errada? |
| --- | --- | --- |
| Só `turn` de número e simples (3) | `test_strong_route_and_non_turn_events_stay_out`, `test_only_strong_turns_leave_the_savings_empty` | Sim. Mutação 4 (forte entra em `_saves`) derruba |
| Simples = forte − gravado; número = forte inteiro (4) | `test_estimate.py` (já existia) e `test_cheap_route_saves_the_strong_price_minus_the_recorded_cost` | Sim. Valores exatos (0,005575; 0,006; 0,014) |
| Vazio vem da API (11, porta 3) | `test_only_strong_turns_leave_the_savings_empty`, `test_manager_reads_only_the_own_sector` (Igor) | Sim. Mutação 5 (`estimated_empty` sempre falso) derruba |
| Variável inválida = não informada; ponto e vírgula (5) | `test_machine_not_stated_…` (parametrizado), `test_invalid_machine_variable_…`, `test_machine_variable_accepts_dot_and_comma` | Sim. Afirmam 200, nulos e a frase |
| Variável informada dá máquina e saldo (6) | `test_machine_stated_shows_machine_and_balance`, `test_machine_zero_…` | Sim. Mutação 3 (variável ignorada) derruba |
| Query no lugar da variável; query inválida 422 (7) | `test_query_wins_over_the_variable_and_stays_strict` | Sim. Afirma 50 contra 100 e o texto do 422 |
| Gestor sem máquina nem saldo, com variável ou query (8, P4) | `test_manager_never_gets_machine_or_balance`, `test_manager_without_variable_gets_the_notice_too`, `test_estimate.py:91-94` (V1) | Sim. Mutação 1 (P4 pela metade) derruba |
| Real com sinal antes do símbolo (9) | `test_rate_puts_reais_…`, `test_negative_reais_keep_the_sign_before_the_symbol` | Sim. Afirma "-R$ 549,89" |
| Colaborador sem economia nem máquina (10) | `test_collaborator_gets_no_savings_and_no_machine`, `test_collaborator_still_gets_no_savings` | Sim. Procura chaves e texto, com e sem variável e query |
| Setor e pessoa só com os nomes da porta 2 (16) | `test_sector_and_person_carry_only_the_door_2_names` | Sim. Igualdade de conjunto, então chave a mais ou a menos falha |
| Pessoa só com os turnos do setor; turno sem setor só na empresa (17) | `test_turn_recorded_in_another_sector_…`, `test_turn_without_sector_…`, `test_sectors_add_up_…` | Sim. Mutação 2 (pessoa sem filtro de setor) derruba |
| Gestor só o próprio setor (19) | `test_manager_gets_only_the_own_sector` | Sim. Afirma a lista de slugs e a ausência da Carla |
| Indicadores e Limites sem mudança (22, 23) | `tests/test_indicadores.py`, `tests/test_limits.py`, sem diff | Sim, pelos testes que já existiam |
| Tela: frase uma vez, vazio, carregando, erro, 30 px 700, escuro sem amarelo, 390 sem rolagem lateral (5, 11, 12, 13) | nenhum teste automatizado; prova pelo browser (critérios 15 e 24) | Conferido acima; o achado 1 é a única diferença |

Uma sexta execução sem mutação na mesma cópia deu 37 passed, então as quedas vêm das mutações e não da cópia.
