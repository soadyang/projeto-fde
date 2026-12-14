# Revisão: custo-maquina

Revisado em 13/12/2026, por um subagente novo que não escreveu o código. Escopo: o commit `b6861dc` (o único depois de `8eb04f5`) e a mudança não commitada em `.specs/features/custo-maquina/request.md` (só a linha `**Review:** sent at b6861dc`). As outras mudanças não commitadas (`.mcp.json`, `STATE.md` com a AD-094, `vitrine-camadas/`, `exemplo-volume/`) são de outra rodada e ficaram fora.

## Veredito

**Feito, com um problema de definição para o autor decidir e três correções pequenas.** A pesquisa existe, tem fonte e data, separa fato de estimativa, traz as duas opções (alugar e comprar, com amortização e energia) e diz que não é recomendação de onde hospedar. O relatório cita a faixa como hipótese e dá um teto e um ROI com a máquina, e o teste refaz essas duas contas. O problema é que o teto calculado não é o teto que o pedido descreve (P1). Nenhuma tela mudou, então não houve browser.

## O que foi rodado

- `python -m pytest tests/test_relatorio_impacto.py tests/test_readme.py`: 13 passando.
- Suíte inteira (`python -m pytest`): ver o fim deste arquivo.
- Mutação do relatório com a função `conferir` do próprio teste (script descartável no scratchpad, sem tocar no repositório): resultado em "Testes".
- Todas as contas da pesquisa refeitas em `Decimal` (hora × 730 e × 220, câmbio, amortização, energia, somas).
- A Azure Retail Prices API consultada de novo para `Standard_NC4as_T4_v3` em `eastus`: US$ 0,526 sob demanda, US$ 2.709 na reserva de 1 ano e US$ 5.198 na de 3 anos, com `unitOfMeasure` "1 Hour", como a pesquisa escreve. As outras fontes (AWS, Google, RunPod, Hetzner, KaBuM!, NVIDIA, ANEEL SAMP) não foram reabertas: os preços delas estão só lidos.
- `git show b6861dc` procurado pelos termos da origem: nenhum.

## O pedido, frase por frase

| Frase | Onde ficou | Situação |
| --- | --- | --- |
| "para apresentação da banca, vamos precisar mostrar dados, segurança, ROI, Evals, Governança... estamos prestando atenção nisso?" | Respondida na conversa com a ordem "Máquina, evals, vitrine, exemplo". Esta rodada é só a máquina | Fora do escopo desta rodada, por decisão do autor. Evals é a próxima rodada |
| "estamos buscando economia perante ao switch, mas não temos o custo do hardware/nuvem" | `docs/pesquisa-custo-maquina.md`, `docs/05-relatorio-de-impacto.md` §6 | Feito |
| "pesquisa de mercado quanto custa alugar em alguma empresa de servidores" | Pesquisa, seção A: AWS, Google, Azure, RunPod, Hetzner, com hora, mês 24x7 e horário comercial | Feito |
| "ou o valor de uma máquina comprada local" | Pesquisa, seção B: dois PCs da loja, amortização de 36 meses, energia pela tarifa ANEEL | Feito, com o erro de um centavo de P2 |
| Decisão: "referência de mercado marcada como hipótese" | Relatório §6: "por mês, hipótese:"; pesquisa: "Esta nota é uma **hipótese de custo**" | Feito. O teste não cobre a palavra (P4) |
| Decisão: "duas opções: alugar servidor com GPU e comprar máquina local (amortizada, com energia)" | Faixa de R$ 285,73 (compra) a R$ 7.077,36 (aluguel) | Feito |
| Decisão: "Ao lado, o teto: quanto a máquina pode custar por mês antes de a economia da rota de número zerar" | Relatório §6: "a troca ainda se paga em 12 meses se a máquina custar até R$ 3.287,46" | **Diverge** (P1) |
| Decisão: "não recomendação de onde hospedar; onde roda é decisão do time de tecnologia" | Pesquisa, 3º parágrafo e fim da tabela-resumo; relatório §6, última frase | Feito |
| Decisão: arquivos `docs/pesquisa-custo-maquina.md`, `docs/05-relatorio-de-impacto.md`, `README.md` | Os três, mais `tests/test_relatorio_impacto.py` | Feito; ver P5 sobre o número de arquivos |
| "a tag final será feita amanhã" | Nada a construir | n/a |

## Problemas

### P1. O teto não é o da decisão (maior; decisão do autor)

A decisão escrita no `request.md` pede o teto "antes de a economia da rota de número zerar". No projeto, "economia da rota de número" tem sentido fixo: é quanto os tokens respondidos na máquina custariam no modelo forte (PRD, linha 215; AD-038; a página de uso desconta dela o custo da máquina e mostra o saldo). O build calculou outra coisa: o líquido da troca inteira (licenças canceladas menos implantação, sustentação e tokens) dividido por 12 (`tests/test_relatorio_impacto.py:193`, `teto = base["liquido"] / p["janela"]`), que dá R$ 3.287,46 (US$ 579,84). É o teto para o ROI do cenário de 60% não ficar negativo, não o ponto em que a máquina custa mais do que economiza.

A diferença de ordem de grandeza importa para a banca. Conta minha, só ilustrativa: na medição de 30/11, a rota de número teve 6 de 20 turnos e 2.536 tokens; ao custo do modelo forte (US$ 0,00001897 por token, `breakeven` da medição), dá cerca de US$ 0,008 por turno. Com 120 pessoas, 220 turnos e a mesma fração de 30% na rota de número, a economia da rota seria perto de US$ 64 (R$ 360) por mês. Por essa leitura, o PC comprado em horário comercial (R$ 285,73) mal cabe, o PC ligado 24x7 (R$ 429,89) já passa, e nenhum aluguel cabe. A fração de 30% vem do conjunto de teste, não de volume real, e a própria pesquisa diz que não há volume da rota.

O que o relatório escreve é correto para a definição que ele usa, e a frase diz "a troca ainda se paga", não "a economia da rota zera". Então o texto não mente; só responde a outra pergunta. Ou a decisão é reescrita para "antes de a troca deixar de se pagar em 12 meses", ou o relatório ganha o teto da rota de número. Cabe ao autor.

### P2. R$ 477,15 está errado por um centavo (menor)

`docs/pesquisa-custo-maquina.md`, tabela "Total por mês, compra", linha do PC de 16 GB, 24x7: "270,81 + 206,35 = R$ 477,15". A soma dá R$ 477,16 (e a conta sem arredondar, 270,8056 + 206,3528, também dá 477,16). O mesmo R$ 477,15 está na tabela-resumo e no relatório §6.

O relatório não pode só trocar para 477,16: o teste deriva o real do dólar (`_confere_dinheiro`, US$ 84,16 × 5,6696 = R$ 477,15), enquanto a pesquisa deriva o dólar do real. As duas direções dão centavos diferentes. Para consertar, o relatório tem de citar o valor da pesquisa e o teste tem de conferir o real contra ela, ou a pesquisa passa a converter na mesma direção do relatório. As outras somas e conversões da pesquisa batem (as linhas da nuvem foram conferidas uma a uma; as diferenças de 1 a 2 centavos entre converter o dólar exato e o arredondado não são erro, porque a pesquisa converte sempre o exato).

### P3. No relatório, "o computador comprado" muda de máquina no meio do parágrafo (menor)

Relatório §6: o mínimo da faixa é "um computador comprado... ligado em horário comercial" (o PC de 8 GB, R$ 285,73). Duas frases depois, "Com o computador comprado e ligado o mês inteiro, a R$ 477,15" é o PC de 16 GB. Quem lê entende que é o mesmo computador ligado mais horas, o que daria R$ 429,89. Falta dizer "o de 16 GB" ou usar o de 8 GB.

### P4. O teste não pega a faixa, a palavra "hipótese" nem a frase do cenário de 30% (menor)

Mutações no texto do relatório, passadas por `conferir`:

| Mutação | Resultado |
| --- | --- |
| Teto trocado (R$ 3.500,00 / US$ 617,33) | falha, pega |
| ROI com a máquina 40,2% → 45,0% | falha, pega |
| Payback com a máquina 7º → 6º | falha, pega |
| R$ 477,15 → 477,16 com o mesmo US$ | falha, pega |
| Máquina trocada (R$ 300,00 / US$ 52,91) sem refazer o ROI | falha, pega |
| Mínimo da faixa R$ 285,73 → R$ 100,00 | **passa** |
| Máximo da faixa R$ 7.077,36 → R$ 9.999,99 | **passa** |
| "hipótese" tirada da frase da faixa | **passa** |
| "No de 30%, o ROI já é negativo" → "é positivo" | **passa** |
| Data da pesquisa trocada | **passa** |

As duas regras que o teste afirma (teto = líquido ÷ janela; ROI com a máquina somada à sustentação) falhariam se a conta estivesse errada. Mas nenhum teste liga o relatório à pesquisa: a faixa e o valor da máquina comprada podem divergir do `docs/pesquisa-custo-maquina.md` sem nada falhar, e a regra "marcada como hipótese" da decisão não é afirmada. Também não há um teste negativo novo no estilo dos que já existem (`test_a_hand_typed_roi_fails`) para o teto ou o ROI com a máquina; a cobertura vem só de `test_the_report_matches_its_own_arithmetic`.

### P5. Processo: sem `plan.md` com quatro arquivos, e nada no `STATE.md` (menor)

O `CLAUDE.md` deixa pular o `plan.md` em mudança de até três arquivos. O commit mexe em quatro (`README.md`, `docs/05-relatorio-de-impacto.md`, `docs/pesquisa-custo-maquina.md`, `tests/test_relatorio_impacto.py`), mais o `request.md`. Não há porta sem volta, então o risco é baixo, mas a regra foi passada.

O `STATE.md` não registra a rodada. A AD-012 (ativa) ainda diz "não há máquina da empresa a precificar" e a AD-059 diz que o custo da máquina fica fora da conta e "todo documento seguinte repete igual". O relatório continua com a máquina fora do ROI principal, então não contradiz as duas, mas agora traz uma faixa e um teto. Essa é uma decisão que as rodadas seguintes (o case, o deck da banca) precisam seguir, e ela só está no `request.md`. Hoje `docs/02-contrato-de-sucesso.md` ("Não há preço de máquina da empresa"), `docs/06-case.md` §66 e o "Business case" seguem com a frase antiga; não estão errados, só não citam a faixa. Se a banca deve ver a faixa, falta decidir em quais documentos ela entra.

### P6. Referência a um "pedido" que não está no repositório (observação)

`docs/pesquisa-custo-maquina.md:100`: "As GPUs dos exemplos do pedido (RTX 4060, RTX 4060 Ti)". O pedido do usuário não cita GPU; o texto se refere ao enunciado da pesquisa, que não foi guardado. Quem lê não acha de onde veio.

## O que está certo e foi conferido

- Faixa de R$ 285,73 a R$ 7.077,36: são o mínimo e o máximo da tabela-resumo, e as duas contas batem.
- Teto R$ 3.287,46 (US$ 579,84) = US$ 6.958,08 ÷ 12, que é o líquido do §1; com a máquina nesse valor, o payback cai exatamente no 12º mês.
- ROI de 40,2% e payback no 7º mês com US$ 84,16 a mais na sustentação: refeitos pelo teste.
- "No de 30%, o ROI já é negativo": confere (−15,6% na tabela).
- Câmbio de R$ 5,6696, o mesmo do relatório.
- Tarifa ANEEL: as divisões (R$ 0,879 e R$ 0,864 por kWh) batem com as somas escritas. As somas do SAMP não foram conferidas (o arquivo não foi baixado). O fator de tributos (cerca de 1,287) não mostra a conta, embora a nota diga "Toda estimativa mostra a conta".
- `README.md`: a frase nova diz que o custo fica fora do ROI e aponta para o relatório; `tests/test_readme.py` passa e não toca nessa frase.
- Nenhum arquivo de `switch/`, `web/` ou `data/` mudou; o aviso "custo da máquina não incluído" da tela segue como a AD-012 e a AD-038 pedem.

## Suíte inteira

`python -m pytest` na raiz: 1139 passando, 2 avisos de depreciação, 5min42s, com a árvore de trabalho como estava (com as mudanças não commitadas da vitrine). Durante a revisão, outra sessão mexeu em `web/src/pages/Catalogo.tsx`, `web/src/pages/Gestao.tsx` e `.specs/STATE.md` (aparecem no `git status` do fim e não estavam no do começo). Esta revisão não tocou neles.
