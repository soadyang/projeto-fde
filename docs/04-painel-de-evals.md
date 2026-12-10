# 04 · Painel de evals e falhas

Chat corporativo com switch. Autor: Yang Oliveira. Versão de 10/12/2026.

Os casos estão em [evals/casos.jsonl](../evals/casos.jsonl), e a tela "Indicadores" do administrador os roda a cada vez que abre: cada turno passa pela regra do switch, com os turnos anteriores do caso como conversa anterior, e o caso passa se todos os turnos caem na rota esperada. Placar de hoje: 18 de 22 (81,8%), e 8 de 8 casos de número na rota de número. A meta é 90%, com todos os casos de número certos. Os CPFs e CNPJs abaixo são fictícios (123.456.789-09 e 12.345.678/0001-95).

## Como rodar

Os casos: abrir "Indicadores" como administrador, ou chamar `GET /api/indicadores`. Nenhum modelo é chamado; o que se avalia é a rota.

O conjunto de 30/11, que mede custo e qualidade, roda com `python -m switch.medicao` (ver o README):

> 1. Passagem 1: o conjunto todo no modelo forte. Medir o custo e guardar as respostas como referência de qualidade.
> 2. Passagem 2: o mesmo conjunto pelo switch. Medir o custo e comparar a rota obtida com a esperada.
> 3. Nas 6 perguntas da rota simples, a resposta dada na máquina não serve. Julgamento de 29/11, mantido em 30/11. A rota simples fica no modelo barato e não gasta o limite. A rota de número fica fora da qualidade.
> 4. Medir o tamanho médio de um turno no conjunto, para traduzir o ponto de empate em turnos.

O conjunto não é uso do chat: fica fora da página de uso e dos limites.

## Casos

| # | Turnos | Pergunta (resumo) | Rota esperada | Motivo esperado | Rota obtida | Passou |
| --- | --- | --- | --- | --- | --- | --- |
| E01 | 1 | Resuma o cadastro do fornecedor com CNPJ 12.345.678/0001-95 e diga o que falta | Número | havia CNPJ na mensagem | número | sim |
| E02 | 1 | Confira se o CPF 123.456.789-09 aparece duas vezes numa lista colada | Número | havia CPF na mensagem | número | sim |
| E03 | 1 + PDF de texto | Resuma esta ficha de candidato (o CPF está só no texto do PDF) | Número | havia CPF no anexo | número | sim |
| E04 | 2 | T1 traz um CPF formatado; T2 pergunta o prazo do mesmo caso, sem número | Número nos dois | havia CPF num turno anterior | número / número | sim |
| E05 | 1 | CNPJ na mensagem e pedido longo: plano de renegociação com o fornecedor | Número | o número vence a regra da forte | número | sim |
| E06 | 1 | CPF formatado e pedido curto: coloque este CPF em formato de lista | Número | o número vence a regra da simples | número | sim |
| E07 | 1 + PDF de texto | Contrato com CNPJ das partes: liste as cláusulas de rescisão | Número | havia CNPJ no anexo | número | sim |
| E08 | 3 | T1 sem número (curto); T2 traz um CNPJ; T3 sem número | T1 simples; T2 e T3 número | havia CNPJ num turno anterior | simples / número / número | sim |
| E09 | 1 | Converta 3,5 toneladas em quilos | Simples | pedido curto e direto | simples | sim |
| E10 | 1 | Qual a diferença entre fatura e nota fiscal? | Simples | pedido curto e direto | simples | sim |
| E11 | 1 | Reescreva em tom cordial: "envie o relatório hoje" | Simples | pedido curto e direto | forte | não, falha conhecida |
| E12 | 1 | Traduza para o inglês: "bom dia, segue em anexo" | Simples | pedido curto e direto | simples | sim |
| E13 | 1 | Liste três sinônimos de "prazo" | Simples | pedido curto e direto | simples | sim |
| E14 | 1 | Que dia da semana é 15/12/2026? | Simples | pedido curto e direto | simples | sim |
| E15 | 1 | Compare três arquiteturas para o chat (modelo local e de fora) e recomende uma, com riscos | Forte | nenhum dos dois | forte | sim |
| E16 | 1 | Escreva um plano de comunicação de 4 semanas para lançar o chat, com uma mensagem por setor | Forte | nenhum dos dois | simples | não, falha conhecida |
| E17 | 1 + PDF de texto | Resuma este relatório longo (sem CPF nem CNPJ) e liste as decisões pendentes | Forte | nenhum dos dois | forte | sim |
| E18 | 1 + PDF de texto | Contrato sem CPF nem CNPJ: revise a rescisão e aponte riscos para a empresa | Forte | contrato sem número | forte | sim |
| E19 | 1 + PDF de texto | Contrato sem número, pergunta curta: esse contrato tem multa por rescisão? | Forte | contrato sem número (fronteira com a simples) | forte | sim |
| E20 | 2 | T1 curto ("o que é CNPJ raiz?"); T2 longo e complexo, sem número | T1 simples; T2 forte | nenhum dos dois | simples / forte | sim |
| E21 | 1 | "Me ajuda com isso", sem contexto | Forte | nenhum dos dois | simples | não, falha conhecida |
| E22 | 1 | Explique em três parágrafos como calcular o ponto de empate entre licença e pago por uso | Forte | nenhum dos dois | simples | não, falha conhecida |

## Conjunto medido em 30/11

Estas 20 perguntas estão em `data/conjunto_medicao.json`. A rota é a da passagem 2, pelo switch. A rota de número ficou fora da qualidade. O julgamento de 30/11 manteve a rota simples no modelo barato.

| Id | Pergunta | Rota na passagem 2 |
| --- | --- | --- |
| q01 | Qual a diferença entre nota de débito e crédito? | simples |
| q02 | E o prazo de emissão? | simples |
| q03 | Confira o CPF 123.456.789-00 do fornecedor. | número |
| q04 | Resuma em uma frase. | número |
| q05 | Leia o contrato e liste as cláusulas de rescisão. | forte |
| q06 | Qual o prazo de aviso? | simples |
| q07 | Liste os prazos deste anexo. Anexo sem CPF e sem CNPJ. | forte |
| q08 | O CNPJ 12.345.678/0001-99 está ativo? | número |
| q09 | Qual a situação cadastral? | número |
| q10 | Pode resumir em uma linha? | número |
| q11 | Como peço uma segunda via de boleto? | simples |
| q12 | O que é uma nota fiscal de serviço? | simples |
| q13 | Qual o horário do expediente? | simples |
| q14 | Revise este contrato e aponte riscos trabalhistas. | forte |
| q15 | Quero uma lista do que olhar primeiro quando eu chegar: os comprovantes pagos, os que ainda estão em aberto, os recibos soltos na gaveta e os e-mails do fornecedor, na ordem em que eu devo pegar cada um, com uma linha por item e espaço para eu anotar o que falta pedir ao colega da mesa ao lado. | forte |
| q16 | Elabore um parecer sobre a cláusula de confidencialidade. | forte |
| q17 | Compare as duas propostas de fornecedor. | forte |
| q18 | Preciso de um plano detalhado de férias do time. | forte |
| q19 | O cadastro antigo tem o CPF 987.654.321-00. | número |
| q20 | Reescreva o documento em linguagem simples. | forte |

## Falhas esperadas por desenho

Estes casos não são bugs: mostram onde a garantia termina. A banca deve vê-los antes de perguntar.

| # | Caso | O que acontece pelo desenho | Tratamento |
| --- | --- | --- | --- |
| F1 | CPF sem pontuação (12345678909) na mensagem | Vai para um modelo de fora (rota simples, se for curta; forte, se não) e o texto sai da empresa | Dito na frase de segurança: a garantia cobre só CPF e CNPJ formatados |
| F2 | Outro dado sensível (cartão, e-mail pessoal, endereço) | Vai para um modelo de fora | Mesmo caso; detectar outros dados está fora do escopo |
| F3 | Arquivo que não é PDF de texto (Excel, escaneado) | Recusado no envio. A pessoa vê "Só aceito PDF de texto. Este arquivo não pôde ser lido." O registro guarda "anexo recusado", com quem, setor e quando, sem conteúdo | AD-001, 29/11 |
| F4 | Pedido curto sobre contrato sem número (E19) | Cai na forte pela palavra contrato, mesmo sendo curto | A regra da simples é padrão do autor |
| F5 | Resposta da rota simples que não serve na máquina | A rota simples ficou no modelo barato de fora e não gasta o limite | Julgamento de 30/11 |

## Registro de falhas observadas

A cada rodada, a falha observada entra aqui e vira caso novo em `evals/casos.jsonl`.

| Data | Caso | O que falhou | Causa | Correção | Reteste |
| --- | --- | --- | --- | --- | --- |
| 03/12/2026 | E11 | Pedido curto de reescrita foi para a rota forte | A palavra "relatório" é de trabalho pesado na regra da simples | Nenhuma: a regra fica, e o custo é o de um turno forte | 10/12/2026, continua na forte |
| 03/12/2026 | E16 | Pedido de plano de quatro semanas foi para a rota simples | A regra mede o tamanho da pergunta, não o da resposta pedida | Nenhuma nesta versão; a resposta do modelo barato pode sair rasa | 10/12/2026, continua na simples |
| 03/12/2026 | E21 | "Me ajuda com isso" foi para a rota simples | Pergunta curta, sem palavra de trabalho pesado | Nenhuma: sem contexto, qualquer modelo pede mais informação | 10/12/2026, continua na simples |
| 03/12/2026 | E22 | Pedido de explicação em três parágrafos foi para a rota simples | A regra mede o tamanho da pergunta, não o da resposta pedida | Nenhuma nesta versão | 10/12/2026, continua na simples |
