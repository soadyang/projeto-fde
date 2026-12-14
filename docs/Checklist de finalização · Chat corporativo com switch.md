# Checklist de finalização · Chat corporativo com switch

Autor: Yang Oliveira. Versão de 13/12/2026, alinhada ao PRD de 02/12/2026. A tag `v1.0` é o que a banca avalia em 15/12/2026; o autor a cria quando avisar, e os dias 13 e 14 são só de teste e ensaio.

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
- Casos de avaliação: 29 de 33 na rota esperada, e os quatro que erram são falhas conhecidas. Cada caso traz categoria, gravidade, origem e critério; E23 a E33 vieram de falha observada, 11 de 33, abaixo dos 20 pedidos.
- Câmbio escolhido: R$ 5,6696 por dólar, fechamento de 09/12/2026, Investing.com.

## O que falta

| Item | Quando | Quem |
| --- | --- | --- |
| A cotação no `.env` da demonstração, com o container recriado | 11/12/2026, com o sim do autor | Yang Oliveira |
| A cor do limite igual em toda tela e os rótulos lidos errado nos testes de 09/12 | 11/12/2026 | Yang Oliveira |
| O visual da versão da banca: real em destaque, menu em grupos, ajuda por tela, busca na equipe e no registro | 11/12/2026, sai pela regra de corte se não fechar | Yang Oliveira |
| Assinar `docs/06-case.pdf` | Antes da tag | Yang Oliveira |
| Criar a tag `v1.0` | Quando o autor avisar, antes de 15/12/2026 | Yang Oliveira |
| Ensaiar os 20 minutos e o plano B sem internet | 13 e 14/12/2026 | Yang Oliveira |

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
