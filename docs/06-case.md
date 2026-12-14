# 06 · Case: chat corporativo com switch

Autor: Yang Oliveira. Versão de 13/12/2026, para a tag `v1.0`, que o autor cria antes da banca de 15/12/2026. A empresa, as pessoas e os dados são fictícios. Valores em real usam a cotação de R$ 5,6696 por dólar (USD/BRL de fechamento em 09/12/2026, Investing.com).

## 1. Business case

Uma empresa de 200 colaboradores paga licença individual de chat de IA a R$ 113 a 170 (US$ 20 a 30) por pessoa no mês, de R$ 22.678,40 a R$ 34.017,60 (US$ 4.000 a 6.000) por mês, sem saber quanto cada setor usa. O valor por pessoa aparece em real inteiro, como na tela do app; o total é 200 vezes o preço em dólar convertido pela cotação, sem arredondar (200 × R$ 113,392 = R$ 22.678,40 e 200 × R$ 170,088 = R$ 34.017,60). O produto troca essas licenças por um chat interno pago por uso, instalado na infraestrutura da empresa, cobrado em implantação de R$ 34.017,60 (US$ 6.000) uma vez e sustentação de R$ 2.267,84 (US$ 400) por mês. No cenário base, com 60% de adoção, a troca devolve R$ 39.449,53 (US$ 6.958,08) líquidos em 12 meses, ROI de 50,5%, e a implantação se paga no 6º mês ([relatório de impacto](05-relatorio-de-impacto.md)).

## 2. Desafio

Quem paga a licença não sabe quanto cada setor usa e não tem como pôr teto, e uma pergunta com CPF ou CNPJ de cliente sai para o fornecedor como qualquer outra. Trocar a licença por pago por uso só compensa abaixo de um certo uso por pessoa, e ninguém sabia onde fica esse ponto.

## 3. Premissa

Nem toda pergunta precisa do modelo mais caro. Um switch escolhe a rota de cada pergunta por uma regra que se lê numa frase: CPF ou CNPJ formatado vai para um modelo na máquina, sem sair da empresa; pedido curto e direto vai para um modelo barato de fora; o resto vai para o modelo forte, o único que gasta o limite da pessoa. O gestor distribui o teto do setor em limites, e cada turno fica registrado com rota, motivo, tokens e custo, sem o texto. Decidimos assim porque a regra é verificável em código, e o custo fica preso ao uso que a empresa autoriza.

## 4. Stack e quem participou

| Parte | O que é |
| --- | --- |
| Switch | Python com FastAPI: rotas, limite, registro, custo e API, com a suíte do `pytest` |
| Gateway | LiteLLM, na frente dos três modelos |
| Modelos | `qwen2.5:7b` no Ollama, na máquina (rota de número); `gemini-3.1-flash-lite` (simples); `gemini-4-carbon` (forte) |
| Banco | SQLite, com pessoas, sessões, conversas, limites e registro |
| Interface | React, Ant Design e Motion, servida pelo switch |
| Execução | Docker Compose, num comando |

| Papel | Quem |
| --- | --- |
| FDE: construção, medição e operação da demonstração | Yang Oliveira, com o assistente de código Claude Code |
| Patrocinador e dono do processo | O Administrador da empresa fictícia, como papel |
| Operação | O Administrador (tetos, pessoas, uso) e os gestores de setor (limites) |
| Champions | Os gestores de setor, um por onda de implantação |

## 5. Janela de medição

| Marco | Data | O que foi medido |
| --- | --- | --- |
| Baseline | 30/11/2026 | Passagem 1: o conjunto de 20 perguntas todo no modelo forte, R$ 2,79 (US$ 0,492972) |
| Primeira medição | 30/11/2026 | Passagem 2: o mesmo conjunto pelo switch, R$ 1,07 (US$ 0,188126), turno médio de 827 tokens |
| Go-live da demonstração | 03/12/2026 | O chat novo respondendo nas três rotas, com entrada por senha |
| Segunda medição | 09/12/2026 | Uso de preparação: o chat usado pela tela, com os modelos de verdade, em nome do elenco |

Uso de preparação de 09/12/2026: 19.390 tokens, R$ 1,32 (US$ 0,233138), 17 turnos (número 4, simples 6, forte 7), 2 bloqueios por limite, 1 anexo recusado, 6 de 7 pessoas ativas. Os seis estados da demonstração saíram da tela: Carla bloqueada (2.312 de 1.500, 154%); Bruno acima de 80% (5.405 de 6.200, 87%); Diego sem limite definido; Ana, Helena e Igor em dia (9%, 14% e 28%); o RH com teto de 10.000 tokens e sem uso; tetos de 40.000 no Financeiro e 12.000 no Jurídico. Nenhum número foi digitado no banco.

Numa empresa real, a janela seria o piloto de um setor, com leitura mensal do uso por pessoa.

## 6. Meta de adoção

No elenco da demonstração, a meta é 6 das 7 pessoas que têm chat com ao menos um turno no mês, e o medido em 09/12/2026 foi 6 de 7. Na empresa, o cenário base é 60% dos 200 colaboradores, 120 pessoas trocando a licença pelo chat. Com menos de 73 pessoas (36,5%), a troca não se paga em 12 meses. Com o servidor do resultado, são 105 pessoas (52,5%): a T4 reservada da meta de ROI, abaixo.

## 7. Meta de ROI

ROI de 50,5% em 12 meses no cenário base, com payback no 6º mês; −15,6% com 30% de adoção e 87,2% com 80%. Com um servidor com GPU para a rota de número, uma T4 reservada por 1 ano no Brasil a R$ 2.183,76 (US$ 385,17) por mês, hipótese, o cenário base cai para ROI de 12,7% e payback no 9º mês, se uma T4 bastar, o que não foi medido. O teto da máquina, a faixa de mercado e a medição de capacidade estão no relatório de impacto e em `docs/pesquisa-custo-maquina.md`. A conta: realizado = pessoas que adotam × licença × (1 − baseline) × captura; operar = pessoas que adotam × turnos × custo por turno + sustentação; ROI = (realizado − implantação − operar) ÷ (implantação + operar).

| Premissa | Valor | Tipo |
| --- | --- | --- |
| Pessoas | 200 | hipótese |
| Licença | US$ 20 por pessoa no mês | hipótese, o menor preço de tabela |
| Turnos por pessoa | 220 no mês | hipótese |
| Baseline | 10% das licenças cairiam sem o chat | hipótese |
| Captura | 80% das licenças de fato canceladas | hipótese |
| Implantação e sustentação | US$ 6.000 uma vez e US$ 400 por mês | hipótese, preço do produto |
| Custo por turno | US$ 0,0094 | medido em 30/11/2026 |

Ficam fora da conta, com o motivo no relatório: o custo da máquina, as horas economizadas e o tempo do gestor.

## 8. O que deu trabalho

- A rota simples na máquina não serviu. Em 29/11/2026, o modelo local inverteu quem emite a nota de débito. A rota simples foi para um modelo barato de fora e deixou de gastar o limite, e o julgamento foi refeito em 30/11.
- A chave do provedor respondeu 429 até o projeto ter crédito no nível pago, e a medição esperou por isso.
- A primeira versão dependia de um chat de terceiros, que saiu em 02/12/2026. A interface foi refeita do zero a treze dias da banca, com entrada por senha própria.
- O banco de 04/12 tinha eventos sem conversa e uma mudança sem registro. Foi arquivado, e o uso de preparação foi refeito pela tela num banco novo.
- Nos testes de 09/12, o autor leu errado quatro pontos da tela: a cor do limite diferente entre telas, a etiqueta de perfil ao lado da de estado, a soma de tokens sem rótulo e o motivo "nenhum dos dois" sem explicação. Viraram critérios da versão da banca.

## Assinatura

Assina o autor, Yang Oliveira, pelo projeto e pelo papel de dono do processo da empresa fictícia.

Yang Oliveira, ____/____/2026: ________________________________
