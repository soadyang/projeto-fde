# Relatório de impacto

Chat corporativo com switch, 10/12/2026. Valores em real, com o dólar ao lado, na cotação de R$ 5,6696 por dólar (USD/BRL de fechamento em 09/12/2026, Investing.com). Os valores medidos vêm da medição de 30/11/2026 e do uso de preparação de 09/12/2026. Cada premissa que não vem deles traz a palavra hipótese. Na tabela de indicadores, a licença e a meta do custo por pessoa aparecem em real inteiro, como na tela: US$ 20 a 30 dá R$ 113 a 170, e US$ 10 dá R$ 57. As contas partem de 20 × 5,6696 = R$ 113,392 por pessoa, sem arredondar, e é desse valor que saem os totais; a premissa e o ponto de empate o mostram com duas casas, R$ 113,39.

## 1. Resultado em uma frase

Se 60% dos 200 colaboradores trocarem a licença pelo chat, a troca devolve R$ 39.449,53 (US$ 6.958,08) líquidos em 12 meses: ROI de 50,5%, com a implantação paga no 6º mês. Com um servidor com GPU para a rota de número, uma T4 reservada por 1 ano no Brasil a R$ 2.183,76 (US$ 385,17) por mês, hipótese, o ROI cai para 12,7% e o payback vai para o 9º mês, se uma T4 bastar, o que não foi medido.

## 2. Indicadores

| Indicador | Baseline | Meta | Medido |
| --- | --- | --- | --- |
| Custo do conjunto de 20 perguntas | R$ 2,7950 (US$ 0,492972), tudo no modelo forte | até R$ 1,3975 (US$ 0,246486) | R$ 1,0666 (US$ 0,188126), 30/11/2026 |
| Custo por turno | R$ 0,1395 (US$ 0,0246) | até R$ 0,0697 (US$ 0,0123) | R$ 0,0533 (US$ 0,0094) no conjunto; R$ 0,0777 (US$ 0,0137) no uso de preparação (R$ 1,32, US$ 0,233138, em 17 turnos) |
| Custo por pessoa no mês | R$ 113 a 170 (US$ 20 a 30), licença a preço de tabela | até R$ 57 (US$ 10) | R$ 0,5088 (US$ 0,089742), a pessoa mais cara no uso de preparação |
| Pessoas ativas no mês | 0 | 6 de 7 | 6 de 7, 09/12/2026 |
| Turnos com CPF ou CNPJ formatado respondidos fora | sem medida antes do switch | 0 | 0 de 4 no uso de preparação; 0 de 6 na medição |

## 3. Do anunciado ao realizado

| Passo, no cenário de 60% | Valor no mês |
| --- | --- |
| Anunciado: 120 pessoas × licença de US$ 20 | R$ 13.607,04 (US$ 2.400,00) |
| Menos o baseline de 10%, as licenças que cairiam sem o chat | R$ 12.246,34 (US$ 2.160,00) |
| Vezes a captura de 80%, as licenças de fato canceladas: o realizado | R$ 9.797,07 (US$ 1.728,00) |

## 4. Investimento e custo de operar

| Item | Quando | Valor | Varia com a adoção |
| --- | --- | --- | --- |
| Implantação: instalação, integração, cadastro e treino do administrador | uma vez | R$ 34.017,60 (US$ 6.000,00), hipótese: preço do produto | não |
| Sustentação: atualização, suporte e rito mensal | por mês | R$ 2.267,84 (US$ 400,00), hipótese: preço do produto | não |
| Tokens pagos pela empresa ao provedor | por mês | pessoas que adotam × turnos × R$ 0,0533 (US$ 0,0094) por turno, medido em 30/11/2026 | sim |

## 5. ROI e payback em três cenários

| Premissa | Valor |
| --- | --- |
| Pessoas na empresa | 200, hipótese: a empresa é fictícia |
| Licença por pessoa no mês | R$ 113,39 (US$ 20,00), hipótese: o menor preço de tabela |
| Turnos por pessoa no mês | 220, hipótese: 10 por dia útil |
| Adoção | 30%, 60% e 80%, hipótese: um cenário cada |
| Baseline | 10%, hipótese |
| Captura | 80%, hipótese |
| Janela | 12 meses, com a adoção constante desde o 1º mês, hipótese |

| Cenário | Pessoas | Anunciado no mês | Realizado no mês | Operar no mês | ROI em 12 meses | Payback |
| --- | --- | --- | --- | --- | --- | --- |
| Conservador, 30% | 60 | R$ 6.803,52 (US$ 1.200,00) | R$ 4.898,53 (US$ 864,00) | R$ 2.971,32 (US$ 524,08) | −15,6% | 18º mês, fora da janela |
| Base, 60% | 120 | R$ 13.607,04 (US$ 2.400,00) | R$ 9.797,07 (US$ 1.728,00) | R$ 3.674,81 (US$ 648,16) | 50,5% | 6º mês |
| Otimista, 80% | 160 | R$ 18.142,72 (US$ 3.200,00) | R$ 13.062,76 (US$ 2.304,00) | R$ 4.143,80 (US$ 730,88) | 87,2% | 4º mês |

Realizado = pessoas que adotam × licença × (1 − baseline) × captura. Operar = pessoas que adotam × turnos × custo por turno + sustentação. ROI = (realizado − implantação − operar) ÷ (implantação + operar), em 12 meses. Payback = o primeiro mês em que o acumulado de (realizado − operar) cobre a implantação. O anunciado é o que se diria sem baseline nem captura, e não é o número do ROI. O ROI cai mais rápido que a adoção, porque implantação e sustentação não diminuem quando menos gente usa: com menos de 73 pessoas (36,5%), a troca não se paga em 12 meses. Com o servidor do resultado, são 105 pessoas (52,5%).

## 6. O que não está na conta

- O custo da máquina da rota de número, fora da tabela de cenários. A demonstração roda no notebook do autor. Para 200 pessoas usando o chat como a única IA da empresa, a referência é um servidor com GPU de datacenter ligado o mês inteiro, de R$ 1.279,91 (US$ 225,75) a R$ 7.077,36 (US$ 1.248,30) por mês pela pesquisa de 13/12/2026 (`docs/pesquisa-custo-maquina.md`), hipótese. O preço de nuvem é só a referência de custo de uma GPU de servidor; o equivalente em máquina própria não foi levantado. No cenário de 60%, a troca ainda se paga em 12 meses com a máquina até R$ 3.287,46 (US$ 579,84) por mês. Com a T4 do resultado sob demanda em São Paulo, a R$ 3.700,09 (US$ 652,62) por mês, o ROI já é negativo: −4,0%, com payback no 15º mês. No de 30%, o ROI já é negativo e qualquer máquina o piora. O teto e a escala respondem a perguntas diferentes: o teto é quanto a máquina pode custar antes de zerar o ROI da troca inteira, e a escala compara só a economia de tokens da rota de número com o servidor. Pela economia de tokens, sem contar a segurança, a rota de número só paga o servidor do resultado a partir de 838 pessoas usando o chat. Com as 200 pessoas, a rota de número economiza R$ 521,28 (US$ 91,94) por mês e custa R$ 1.662,48 (US$ 293,23) a mais do que economiza: é o preço da proteção do CPF e do CNPJ formatados. Onde a máquina roda é decisão do time de tecnologia da empresa.
- As horas economizadas: ninguém decidiu o que fazer com elas, e contá-las poria no ROI um dinheiro que não chega ao caixa.
- O tempo do gestor para definir limites e ler conversas: não foi medido.
- A economia dos 200 colaboradores como resultado medido: a empresa é fictícia, e o uso medido é o de 7 pessoas numa demonstração.

## 7. Riscos e métrica de proteção

- Métrica de proteção, o ponto de empate: com todo o uso na rota forte e licença de R$ 113,39 (US$ 20), o pago por uso só passa da licença acima de 1.054.137 tokens por pessoa no mês. O limite por pessoa e o teto por setor travam a rota forte antes disso.
- Turno mais caro: no uso de preparação, com mais perguntas na rota forte, o turno custou R$ 0,0777 (US$ 0,0137). Com esse custo, o cenário de 60% cai para ROI de 37,0% e payback no 7º mês. Com esse custo e o servidor do resultado, o ROI cai para 4,9% e o payback vai para o 11º mês.
- Dado sensível: só o CPF ou CNPJ formatado garante a resposta na máquina. Um número sem pontuação ou outro dado pessoal pode sair para o modelo de fora, e a tela diz isso.

## 8. Decisão pedida

Seguir para um piloto de um setor, com o limite por pessoa e o teto do setor ligados, medindo o uso por pessoa todo mês. Condição: parar o piloto se o uso de uma pessoa passar do ponto de empate.
