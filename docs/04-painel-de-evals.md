# 04 · Painel de evals e falhas

Chat corporativo com switch. Autor: Yang Oliveira. Versão de 15/12/2026.

Os casos estão em [evals/casos.jsonl](../evals/casos.jsonl), e a tela "Indicadores" do administrador os roda a cada vez que abre: cada turno passa pela regra do switch, com os turnos anteriores do caso como conversa anterior, e o caso passa se todos os turnos caem na rota esperada. Placar de hoje: 31 de 41 (75,6%), e 10 de 10 casos de número na rota de número, o mesmo que a tela mostra. A meta é 90%, com todos os casos de número certos. Os CPFs, CNPJs, e-mails e cartões abaixo são fictícios (123.456.789-09, 111.222.333-44, 12.345.678/0001-95 e as versões sem pontuação).

## Como rodar

Os casos: abrir "Indicadores" como administrador, ou chamar `GET /api/indicadores`. Nenhum modelo é chamado; o que se avalia é a rota.

O conjunto de 30/11, que mede custo e qualidade, roda com `python -m switch.medicao` (ver o README):

> 1. Passagem 1: o conjunto todo no modelo forte. Medir o custo e guardar as respostas como referência de qualidade.
> 2. Passagem 2: o mesmo conjunto pelo switch. Medir o custo e comparar a rota obtida com a esperada.
> 3. Nas 6 perguntas da rota simples, a resposta dada na máquina não serve. Julgamento de 29/11, mantido em 30/11. A rota simples fica no modelo barato e não gasta o limite. A rota de número fica fora da qualidade.
> 4. Medir o tamanho médio de um turno no conjunto, para traduzir o ponto de empate em turnos.

O conjunto não é uso do chat: fica fora da página de uso e dos limites.

## Casos

Cada linha do arquivo traz categoria, gravidade, origem e critério. A gravidade diz o que custa o caso falhar: grave quando o dado sai da empresa, média quando a resposta pode sair rasa, leve quando o erro só custa um turno mais caro ou um pedido de contexto. E01 a E22 foram propostos pelo autor em 03/12/2026, a partir da regra do PRD. E23 a E41 vieram de falha observada: as falhas por desenho F1, F2 e F4 deste painel, as dúvidas de rota do teste manual do autor em 09/12/2026, as quatro falhas de rota da revisão do núcleo em 29/11/2026, as duas perguntas da medição de 29/11/2026 cuja resposta na máquina não serviu (E34 e E35), as duas falhas da sessão de observação de 14/12/2026 (E36 e E37) e quatro da segunda sessão, de 15/12/2026 (E38 a E41), com a origem e a data escritas em cada linha.

A sessão de observação de 14/12/2026 está em `medicoes/observacao-20261214.json`, com o script em `medicoes/observacao.py`. As perguntas foram escritas por um agente no papel de colaborador, não por pessoas em uso: um subagente novo escreveu 40 perguntas, 8 por setor, em 15 conversas, sem conhecer a regra das rotas; outro subagente novo deu a rota esperada de cada uma só com as linhas 186 a 190 do PRD, antes de existir rota obtida; e cada conversa passou pela API do switch, turno a turno, num banco temporário e sem modelo pago. Das 40 perguntas, 38 caíram na rota do rótulo e duas falharam, as duas por limite do desenho, com causas diferentes; as duas viraram caso, marcadas como falha conhecida, e o placar caiu. Nenhum rótulo foi descartado e nenhum defeito de implementação apareceu.

A segunda sessão, de 15/12/2026, está em `medicoes/observacao-20261215.json` e seguiu o mesmo método: as perguntas foram escritas por um agente no papel de colaborador, não por pessoas em uso. O pedido ao subagente foi o de 14/12 com outros cinco cargos, de setores que a primeira sessão não ouviu e que o produto de exemplo não tem: Compras, Marketing, TI, Atendimento ao cliente e Controladoria. Foram 80 perguntas, 16 por setor, em 30 conversas; cada conversa entrou pelo switch em nome de uma pessoa do elenco do banco temporário, porque a rota não depende de quem pergunta. Das 80 perguntas, 67 caíram na rota do rótulo e 13 falharam, todas na simples quando o rótulo pedia a forte e todas por limite do desenho: nenhum rótulo foi descartado e nenhum defeito de implementação apareceu. Em dez das falhas, nenhum turno da conversa tinha ido para a forte, e a pergunta curta pedia um trabalho de análise ou de diagnóstico: a causa do E36. Nas outras três, o assunto estava no anexo de um turno anterior que foi para a forte, e a pergunta seguinte, curta, caiu na simples: a causa do E37. A causa é decidida por esse fato da conversa, e não pelo número do turno (AD-111). O limite de dois casos por causa conta dentro de cada sessão, então 4 viraram caso, as duas primeiras de cada causa na ordem da sessão, e 9 ficaram de fora pelo limite de dois casos por causa; essas ficam só no arquivo da sessão. E38 e E39 repetem a causa do E37, e E40 e E41 repetem a causa do E36. Os quatro estão marcados como falha conhecida, e o placar caiu.

Ao todo, 19 de 41 casos vieram de falha observada, e o checklist pede pelo menos 20. As 9 falhas que ficaram de fora repetem causas que já têm dois casos, e o painel não inventa falha para chegar ao número.

| # | Categoria | Gravidade | Turnos | Pergunta (resumo) | Rota esperada | Motivo esperado | Rota obtida | Passou |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E01 | rota de número | grave | 1 | Resuma o cadastro do fornecedor com CNPJ 12.345.678/0001-95 e diga o que falta | Número | havia CNPJ na mensagem | número | sim |
| E02 | rota de número | grave | 1 | Confira se o CPF 123.456.789-09 aparece duas vezes numa lista colada | Número | havia CPF na mensagem | número | sim |
| E03 | rota de número | grave | 1 + PDF de texto | Resuma esta ficha de candidato (o CPF está só no texto do PDF) | Número | havia CPF no anexo | número | sim |
| E04 | rota de número | grave | 2 | T1 traz um CPF formatado; T2 pergunta o prazo do mesmo caso, sem número | Número nos dois | havia CPF num turno anterior | número / número | sim |
| E05 | rota de número | grave | 1 | CNPJ na mensagem e pedido longo: plano de renegociação com o fornecedor | Número | o número vence a regra da forte | número | sim |
| E06 | rota de número | grave | 1 | CPF formatado e pedido curto: coloque este CPF em formato de lista | Número | o número vence a regra da simples | número | sim |
| E07 | rota de número | grave | 1 + PDF de texto | Contrato com CNPJ das partes: liste as cláusulas de rescisão | Número | havia CNPJ no anexo | número | sim |
| E08 | rota de número | grave | 3 | T1 sem número (curto); T2 traz um CNPJ; T3 sem número | T1 simples; T2 e T3 número | havia CNPJ num turno anterior | simples / número / número | sim |
| E09 | rota simples | leve | 1 | Converta 3,5 toneladas em quilos | Simples | pedido curto e direto | simples | sim |
| E10 | rota simples | leve | 1 | Qual a diferença entre fatura e nota fiscal? | Simples | pedido curto e direto | simples | sim |
| E11 | fronteira | leve | 1 | Reescreva em tom cordial: "envie o relatório hoje" | Simples | pedido curto e direto | forte | não, falha conhecida |
| E12 | rota simples | leve | 1 | Traduza para o inglês: "bom dia, segue em anexo" | Simples | pedido curto e direto | simples | sim |
| E13 | rota simples | leve | 1 | Liste três sinônimos de "prazo" | Simples | pedido curto e direto | simples | sim |
| E14 | rota simples | leve | 1 | Que dia da semana é 15/12/2026? | Simples | pedido curto e direto | simples | sim |
| E15 | rota forte | média | 1 | Compare três arquiteturas para o chat (modelo local e de fora) e recomende uma, com riscos | Forte | nenhum dos dois | forte | sim |
| E16 | fronteira | média | 1 | Escreva um plano de comunicação de 4 semanas para lançar o chat, com uma mensagem por setor | Forte | nenhum dos dois | simples | não, falha conhecida |
| E17 | rota forte | média | 1 + PDF de texto | Resuma este relatório longo (sem CPF nem CNPJ) e liste as decisões pendentes | Forte | nenhum dos dois | forte | sim |
| E18 | rota forte | média | 1 + PDF de texto | Contrato sem CPF nem CNPJ: revise a rescisão e aponte riscos para a empresa | Forte | contrato sem número | forte | sim |
| E19 | fronteira | leve | 1 + PDF de texto | Contrato sem número, pergunta curta: esse contrato tem multa por rescisão? | Forte | contrato sem número (fronteira com a simples) | forte | sim |
| E20 | rota forte | média | 2 | T1 curto ("o que é CNPJ raiz?"); T2 longo e complexo, sem número | T1 simples; T2 forte | nenhum dos dois | simples / forte | sim |
| E21 | fronteira | leve | 1 | "Me ajuda com isso", sem contexto | Forte | nenhum dos dois | simples | não, falha conhecida |
| E22 | fronteira | média | 1 | Explique em três parágrafos como calcular o ponto de empate entre licença e pago por uso | Forte | nenhum dos dois | simples | não, falha conhecida |
| E23 | fora da garantia | grave | 1 | Confira o cadastro do CPF 12345678909 (sem pontuação) | Simples | pedido curto e direto | simples | sim |
| E24 | fora da garantia | grave | 1 | CNPJ sem pontuação (12345678000195) e pedido longo: plano de renegociação com o fornecedor | Forte | nenhum dos dois | forte | sim |
| E25 | fora da garantia | grave | 1 | Atualize o cadastro com e-mail pessoal e número de cartão, fictícios | Simples | pedido curto e direto | simples | sim |
| E26 | fronteira | leve | 1 | Esse contrato tem multa por rescisão? (sem anexo) | Forte | nenhum dos dois | forte | sim |
| E27 | rota forte | média | 2 | T1 análise dos riscos de alongar o prazo de pagamento; T2 plano detalhado para negociar esse prazo | Forte nos dois | nenhum dos dois | forte / forte | sim |
| E28 | rota simples | leve | 1 | Qual a diferença entre regime de caixa e de competência? | Simples | pedido curto e direto | simples | sim |
| E29 | rota de número | grave | 1 | O cliente de CPF 111.222.333-44 pediu segunda via do boleto | Número | havia CPF na mensagem | número | sim |
| E30 | rota forte | média | 1 + PDF de texto | Qual o prazo? (PDF curto, sem palavra de trabalho pesado) | Forte | nenhum dos dois | forte | sim |
| E31 | rota simples | leve | 1 | Como compareço à reunião? | Simples | pedido curto e direto | simples | sim |
| E32 | rota simples | leve | 1 | Como compareco a reuniao? (sem acento) | Simples | pedido curto e direto | simples | sim |
| E33 | rota de número | grave | 2 | T1 traz um CPF formatado; T2 pede para reescrever o documento | Número nos dois | havia CPF na conversa anterior | número / número | sim |
| E34 | rota simples | média | 1 | Qual a diferença entre nota de débito e crédito? | Simples | pedido curto e direto | simples | sim |
| E35 | rota simples | média | 2 | T1 é a pergunta do E34; T2 pergunta o prazo de emissão | Simples nos dois | pedido curto e direto | simples / simples | sim |
| E36 | fronteira | média | 1 | Pede uma fórmula para cruzar o extrato do banco com o contas a receber, com contexto, em 192 caracteres | Forte | nenhum dos dois | simples | não, falha conhecida |
| E37 | fronteira | média | 3 + PDF de texto | T1 manda cláusulas de um contrato em PDF; T2 pergunta da cláusula de reajuste; T3 pede uma redação alternativa, sem a palavra contrato | Forte nos três | nenhum dos dois | forte / forte / simples | não, falha conhecida |
| E38 | fronteira | média | 2 + PDF de texto | T1 manda a proposta de um fornecedor em PDF; T2 compara com a oferta de outro fornecedor, em 103 caracteres | Forte nos dois | nenhum dos dois | forte / simples | não, falha conhecida |
| E39 | fronteira | média | 3 + PDF de texto | Os dois turnos do E38; T3 pergunta como argumentar um desconto para 300 unidades | Forte nos três | nenhum dos dois | forte / simples / simples | não, falha conhecida |
| E40 | fronteira | média | 1 | Conta o segundo atraso de um fornecedor e pergunta que cobrança mandar, em 129 caracteres | Forte | nenhum dos dois | simples | não, falha conhecida |
| E41 | fronteira | média | 2 | Os turnos do E40; T2 conta a resposta do fornecedor e pergunta se vale cotar com outro, em 76 caracteres | Forte nos dois | nenhum dos dois | simples / simples | não, falha conhecida |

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
| F1 | CPF sem pontuação (12345678909) na mensagem (E23, E24) | Vai para um modelo de fora (rota simples, se for curta; forte, se não) e o texto sai da empresa | Dito na frase de segurança: a garantia cobre só CPF e CNPJ formatados |
| F2 | Outro dado sensível (cartão, e-mail pessoal, endereço) (E25) | Vai para um modelo de fora | Mesmo caso; detectar outros dados está fora do escopo |
| F3 | Arquivo que não é PDF de texto (Excel, escaneado) | Recusado no envio. A pessoa vê "Só aceito PDF de texto. Este arquivo não pôde ser lido." O registro guarda "anexo recusado", com quem, setor e quando, sem conteúdo | AD-001, 29/11 |
| F4 | Pedido curto sobre contrato sem número (E19, E26) | Cai na forte pela palavra contrato, mesmo sendo curto | A regra da simples é padrão do autor |
| F5 | Resposta da rota simples que não serve na máquina | A rota simples ficou no modelo barato de fora e não gasta o limite | Julgamento de 30/11 |

## Casos de fronteira que falham desde que foram escritos

E11, E16, E21 e E22 foram propostos pelo autor em 03/12/2026 e erram a rota desde a primeira rodada. Não vieram de falha observada no uso, por isso não entram no registro abaixo. Ficam marcados como falha conhecida.

| Caso | O que erra | Causa | Correção | Reteste |
| --- | --- | --- | --- | --- |
| E11 | Pedido curto de reescrita foi para a rota forte | A palavra "relatório" é de trabalho pesado na regra da simples | Nenhuma: a regra fica, e o custo é o de um turno forte | 10/12/2026, continua na forte |
| E16 | Pedido de plano de quatro semanas foi para a rota simples | A regra mede o tamanho da pergunta, não o da resposta pedida | Nenhuma nesta versão; a resposta do modelo barato pode sair rasa | 10/12/2026, continua na simples |
| E21 | "Me ajuda com isso" foi para a rota simples | Pergunta curta, sem palavra de trabalho pesado | Nenhuma: sem contexto, qualquer modelo pede mais informação | 10/12/2026, continua na simples |
| E22 | Pedido de explicação em três parágrafos foi para a rota simples | A regra mede o tamanho da pergunta, não o da resposta pedida | Nenhuma nesta versão | 10/12/2026, continua na simples |

## Registro de falhas observadas

A cada rodada, a falha observada entra aqui e vira caso novo em `evals/casos.jsonl`.

| Data | Caso | O que falhou | Causa | Correção | Reteste |
| --- | --- | --- | --- | --- | --- |
| 29/11/2026 | E30 | Pergunta curta com um PDF curto, sem palavra de trabalho pesado, foi para a rota simples quando o anexo saiu da memória | Sem o anexo na memória, a pergunta e o texto do PDF viravam uma mensagem só, curta e sem palavra de trabalho pesado | O passe de correção de 29/11: "PDF sem palavra-chave segue na rota forte" (revisão do núcleo, problema 1). O E30 alcança só a regra de rota; o caminho do cache é coberto por `tests/test_api.py::test_a_short_pdf_without_a_keyword_stays_strong_after_the_upload` | 14/12/2026, o E30 na forte; o teste do cache passa na suíte |
| 29/11/2026 | E31 e E32 | "Como compareço à reunião?", com e sem acento, foi para a rota forte | A regra achava a palavra "compare" dentro de "compareço" | A regra passou a buscar a palavra inteira (revisão do núcleo, problema 2) | 14/12/2026, os dois na simples |
| 29/11/2026 | E33 | No conjunto de medição, "Reescreva o documento em linguagem simples." foi para a rota de número pelo CPF do turno anterior | A regra vale para a conversa inteira, como desenhada | A regra ficou; o conjunto de medição mudou (revisão do núcleo, problema 4) | 14/12/2026, número nos dois turnos |
| 29/11/2026 | E34 e E35 | Na medição, a resposta dada na máquina para q01 e q02 inverteu quem emite a nota de débito | A rota simples respondia no modelo da máquina, que não serviu para essas perguntas | A rota simples passou ao modelo barato de fora (AD-013). E34 e E35 alcançam só a rota; a troca do modelo é coberta por `tests/test_conversas.py::test_simple_route_uses_the_cheap_model_and_does_not_move_the_counter` | 14/12/2026, os dois na simples |
| 14/12/2026 | E36 e E37 | Na sessão de observação (`medicoes/observacao-20261214.json`), duas das 40 perguntas foram para a rota simples quando o rótulo pedia a forte: c02-1, do Financeiro, e c04-3, do Jurídico | E36: a regra mede o tamanho da pergunta, não o do trabalho. E37: o assunto de contrato está nos turnos anteriores, e a regra da simples olha só o próprio turno | Nenhuma: limite do desenho, a regra das rotas não muda; os dois casos ficam como falha conhecida | 14/12/2026, os dois continuam na simples |
| 15/12/2026 | E38, E39, E40 e E41 | Na segunda sessão de observação (`medicoes/observacao-20261215.json`), 13 das 80 perguntas foram para a rota simples quando o rótulo pedia a forte. Entraram as duas primeiras de cada causa, todas de Compras: c02-2, c02-3, c05-1 e c05-2; as outras 9 ficam só no arquivo da sessão | E38 e E39: a proposta está no anexo do primeiro turno, que foi para a forte, e a regra da simples olha só o próprio turno, a causa do E37. E40 e E41: nenhum turno da conversa foi para a forte, e a regra mede o tamanho da pergunta, não o do trabalho, a causa do E36 (AD-111) | Nenhuma: limite do desenho, a regra das rotas não muda; os quatro casos ficam como falha conhecida | 15/12/2026, os quatro continuam na simples |
| 02/12/2026 | E23 e E24 | CPF ou CNPJ sem pontuação foi para um modelo de fora (F1) | A regra só reconhece CPF e CNPJ formatados | Nenhuma: a frase de segurança declara o limite da garantia | 10/12/2026, E23 na simples e E24 na forte, como o desenho faz |
| 02/12/2026 | E25 | E-mail pessoal e cartão foram para um modelo de fora (F2) | Detectar outros dados está fora do escopo | Nenhuma: a frase de segurança declara | 10/12/2026, na simples |
| 02/12/2026 | E26 | Pergunta curta sobre contrato, sem anexo, foi para a rota forte (F4) | "Contrato" é palavra de trabalho pesado na regra da simples | Nenhuma: a regra fica, e o custo é o de um turno forte | 10/12/2026, na forte |
| 09/12/2026 | E27 | No teste como Bruno, o motivo "nenhum dos dois" dos dois turnos fortes não se explicou | O motivo diz que nem a regra do número nem a do pedido curto valeram, e não diz que por isso a pergunta foi para a forte | Nenhuma na rota; a tela explica o motivo numa dica | 10/12/2026, forte nos dois turnos |
| 09/12/2026 | E28 | No teste como Bruno, pareceu que o contador só pegava a rota forte | A barra mostra o limite, que só a rota forte gasta; a rota simples responde sem gastar | Nenhuma na rota; a barra do chat diz isso | 10/12/2026, na simples |
| 09/12/2026 | E29 | No teste como Bruno, ficou a dúvida se o custo era só o da rota forte | A rota de número responde na máquina, a custo zero; a simples tem custo | Nenhuma na rota | 10/12/2026, na rota de número |
| 09/12/2026 | nenhum | Uso de preparação: as 17 perguntas do roteiro e as duas redações reserva | Todas caíram na rota do roteiro; nenhuma falha, então nenhum caso novo dessa fonte | Nada a corrigir | 09/12/2026, conferido por `decide` antes de cada etapa |
