# Checklist de finalização · Chat corporativo com switch

Autor: Yang Oliveira. Versão de 15/12/2026, alinhada ao PRD de 02/12/2026. A tag `v1.0` é o que a banca avalia em 15/12/2026; o autor a cria quando avisar, e os dias 13 e 14 são só de teste e ensaio.

## Marcos

| Data | Marco | O que precisa estar pronto | Quem decide |
| --- | --- | --- | --- |
| 08/12/2026 | Revisão | O chat novo responde nas três rotas. Feito: responde desde 03/12, e a fila inteira ficou | Yang Oliveira |
| No dia da tag | Corte da fila, tag e case | Cada item da fila que não funcione sai, na ordem, para Fora de escopo com o motivo. Nada entra depois da tag. O case assinado está em `docs/06-case.pdf` | Yang Oliveira |
| 13 e 14/12/2026 | Teste e ensaio | Nada novo entra | Yang Oliveira |
| 15/12/2026 | Banca | Apresentação de 10 minutos e 10 de perguntas | Banca |

## O que já temos

- Recorte, regra de corte e datas no PRD de 25/11/2026, atualizado em 02/12/2026.
- O chat novo nas três rotas, com entrada por senha, limite, teto, bônus, uso, registro, indicadores, simulador, cadastro de pessoas, pesquisa, modelos, "Como funciona" e as telas de vitrine, com a suíte de testes passando.
- Repositório privado no GitHub, com o README nas nove seções.
- As entregas em `docs/01-ontologia.md`, `docs/02-contrato-de-sucesso.md`, `docs/03-sistema.md`, `docs/04-painel-de-evals.md`, `docs/05-relatorio-de-impacto.md` e `docs/06-case.md`, mais o glossário e registro de decisão, o CHANGELOG e a amostra sintética.
- Medição de 30/11, conjunto q01 a q20. Passagem 1, tudo no modelo forte: US$ 0,492972. Passagem 2, pelo switch: US$ 0,188126. Turno médio de 827 tokens.
- Uso de preparação de 09/12/2026, feito pela tela com os modelos de verdade: 19.390 tokens, US$ 0,233138, 17 turnos (número 4, simples 6, forte 7), 6 de 7 pessoas ativas. Os seis estados: Carla bloqueada (154%), Bruno acima de 80% (87%), Diego sem limite definido, Ana, Helena e Igor em dia, o RH com teto de 10.000 e sem uso, e os tetos de 40.000 no Financeiro e 12.000 no Jurídico.
- Casos de avaliação: 31 de 41 na rota esperada, e os dez que erram são falhas conhecidas. Cada caso traz categoria, gravidade, origem e critério; E23 a E41 vieram de falha observada, 19 de 41, abaixo dos 20 pedidos.
- Câmbio escolhido: R$ 5,6696 por dólar, fechamento de 09/12/2026, Investing.com.

## Checklist do aulão, antes da tag

Os seis itens da página 12 do aulão, na ordem da página, com a situação de cada um e onde ele se prova.

| # | Item | Situação | Onde se prova |
| --- | --- | --- | --- |
| 1 | Alguém de fora entende o projeto lendo só a primeira tela do README | cumprido | Em 14/12/2026, no commit `7c633e2`, um leitor que nunca viu o projeto recebeu só a primeira tela do README, do título ao fim de "Dor e problema", e respondeu certo às cinco perguntas: o que é, para quem, produto e como cobra, a dor e o problema com número. Está em `.specs/features/pendencias-aulao/clone-limpo.md` |
| 2 | O sistema roda seguindo a seção Como rodar, sem a sua ajuda | cumprido | Os testes: em 14/12/2026, no commit `63a40f3`, um leitor de fora clonou o repositório numa pasta vazia e rodou a suíte só pelo "Como rodar", num ambiente virtual novo, com 0 falhas. O Compose: no mesmo dia, no commit `5f928c0`, outro leitor subiu o sistema num clone limpo e a rota forte só respondeu depois de um passo que o README não dizia (num banco novo nenhum setor tem teto e ninguém tem limite); o README passou a dizer onde o administrador põe o teto e o gestor dá o limite, e em `fdcc9bf` um terceiro leitor, só com o README, subiu o Compose num clone limpo, e as rotas de número, simples e forte responderam e o 8001 ficou só de leitura (`.specs/features/pendencias-aulao/clone-limpo.md`) |
| 3 | Cada indicador tem baseline, meta e valor medido | cumprido | A tabela "Indicadores" do README tem cinco indicadores, dentro dos de três a cinco que a página 7 do aulão pede, cada um com baseline, meta e medido: Custo do conjunto pelo switch, Custo por pessoa no mês, Rotas certas nos casos de avaliação, Pessoas ativas no mês e Turnos com CPF ou CNPJ formatado respondidos fora. Quem confere é `tests/test_docs_tag.py::test_the_readme_has_five_indicators_and_the_cost_per_turn_below_the_table` |
| 4 | O painel de evals tem pelo menos 20 casos vindos de falhas observadas | não cumprido | São 19 de 41 casos vindos de falha observada, contados pelo campo `origem` de `evals/casos.jsonl`. Entrou toda falha registrada com data, até dois casos por causa em cada sessão de observação: as duas da sessão de 14/12/2026 (`medicoes/observacao-20261214.json`) e quatro das 13 da sessão de 15/12/2026 (`medicoes/observacao-20261215.json`), e o painel não inventa falha para chegar aos 20 (AD-107, AD-110) |
| 5 | O case está em docs/, assinado quando for operação real | fica para o fechamento | O case está em `docs/06-case.pdf`. O projeto é um protótipo com empresa fictícia, não uma operação real; o autor assina no fechamento mesmo assim |
| 6 | A seção Equipe diz quem é dono de cada entrega | cumprido | A seção "Equipe" do README dá o dono de cada uma das seis entregas. Quem confere é `tests/test_checklist_aulao.py::test_the_team_row_is_backed_by_the_readme_table_of_six_owners` |

## O que falta

| Item | Quando | Quem |
| --- | --- | --- |
| Reconstruir as imagens das portas 8000 e 8001 com os casos E38 a E41 da segunda sessão de observação, para a tela "Indicadores" delas mostrar 31 de 41 | Antes de mover a tag, com o sim do autor para o ato | Yang Oliveira |
| Assinar `docs/06-case.pdf` | No fechamento, antes de mover a tag | Yang Oliveira |
| Mover a tag `v1.0` para o commit que fecha o projeto, com a data desse dia no `CHANGELOG.md` (AD-102), e enviar ao GitHub. Hoje ela está em `3dd2bdd` (14/12/2026); entrou commit depois dele | No fechamento, com o sim do autor para cada ato | Yang Oliveira |
| Entrar nas portas 8000 e 8001 depois da imagem reconstruída com a tabela no chat, com a senha do autor | 15/12/2026, antes da banca | Yang Oliveira |
| Ensaiar os 20 minutos e o plano B sem internet, com as capturas das rotas simples e forte atualizadas | 15/12/2026, antes da banca | Yang Oliveira |
| Dar leitura aos avaliadores no repositório privado | No fechamento | Yang Oliveira |

## Decisões fechadas

| # | Pergunta | Resposta |
| --- | --- | --- |
| 1 | Qual o valor mensal da máquina? | Não há máquina da empresa. A página mostra "custo da máquina não incluído" e o ponto de empate não divide um preço por 200 (29/11) |
| 2 | A resposta dada na máquina serve na rota simples? | Não. A rota simples fica no modelo barato de fora e não gasta o limite (29/11, mantida em 30/11) |
| 3 | O que a pessoa vê ao enviar arquivo que não é PDF de texto? | "Só aceito PDF de texto. Este arquivo não pôde ser lido.", e o registro guarda "anexo recusado" sem conteúdo (29/11) |
| 4 | Quem faz e quem revisa as seis entregas? | O autor faz e revisa as seis |
| 5 | Quem assina o case, se a empresa é fictícia? | O autor, pelo projeto e pelo papel de dono do processo (09/12) |
| 6 | Produto ou serviço? | Produto: implantação de US$ 6.000 e sustentação de US$ 400 por mês; os tokens, a empresa paga ao provedor (09/12) |
| 7 | Qual a cotação? | R$ 5,6696, fechamento de 09/12/2026, Investing.com (10/12) |
| 8 | O colaborador é avisado de que o gestor lê as conversas dele? | Sim, com um aviso fixo no chat (02/12) |

## Divisão de trabalho

O projeto é desenvolvido só por Yang Oliveira, que faz e revisa as seis entregas e a apresentação.

| Entrega | Quem faz | Quem revisa |
| --- | --- | --- |
| 1 · Mapa de ontologia | Yang | Yang |
| 2 · Contrato de sucesso | Yang | Yang |
| 3 · Sistema funcionando | Yang | Yang |
| 4 · Painel de evals e falhas | Yang | Yang |
| 5 · Relatório de impacto | Yang | Yang |
| 6 · Case | Yang | Yang |

## Riscos até a banca

| Risco | O que fazer se acontecer |
| --- | --- |
| A versão da banca não fecha toda até a tag | Sai pela regra de corte, do último item para trás; o relatório, o README, as entregas, os casos, o câmbio e a cor do limite não saem |
| A rota de número demora na primeira pergunta | Perguntar depois de o `ollama-pull` sair com `Exited (0)` |
| A internet cai na demonstração | A rota de número continua na máquina. A simples e a forte precisam da rede; usar o plano B (capturas ou vídeo) para as duas |
| A banca pergunta por CPF sem pontuação ou outro dado sensível | Mostrar as falhas esperadas por desenho no painel de evals: a garantia cobre só CPF e CNPJ formatados |
| A banca pergunta de onde vem o ROI | O relatório de impacto mostra a conta, cada premissa como hipótese, e um teste refaz a conta a cada envio |
