# Custo de referência da máquina da rota "número"

Consulta feita em 13 de dezembro de 2026. Fontes: páginas e APIs públicas de preço dos provedores de nuvem, página de produto de loja brasileira, comunicado do fabricante da GPU, dados abertos da ANEEL e documentação do Ollama e do llama.cpp.

Esta nota é uma **hipótese de custo**, não uma recomendação. Ela não escolhe provedor, loja nem lugar para a máquina rodar. Numa empresa, onde a máquina roda é decisão do time de tecnologia, de preferência num ambiente da própria organização.

A rota "número" roda o `qwen2.5:7b` quantizado em Q4 no Ollama: cerca de 4,7 GB de pesos e uns 5 a 6 GB de VRAM. Hoje ela roda no notebook do autor, com uma RTX 4050 de 6 GB, e o relatório de impacto conta essa rota como custo zero. Os números abaixo servem para trocar esse zero por uma faixa de mercado.

Câmbio usado em toda conversão: **R$ 5,6696 por US$**, fechamento de 09/12/2026 (Investing.com), o mesmo do projeto. Nenhuma outra moeda foi convertida.

## Como ler

- **Fato**: número lido na fonte, com o link e a data de acesso.
- **Estimativa**: conta minha (mês, amortização, energia, conversão). Toda estimativa mostra a conta.
- Mês ligado 24x7 = **730 h**. Mês em horário comercial = 22 dias × 10 h = **220 h**.
- Preço de nuvem nesta nota é só a instância (GPU, vCPU e memória). Disco, tráfego de saída, IP e suporte ficam fora. O custo real de nuvem é maior que o da tabela.

## A. Alugar: instância com GPU de entrada

### AWS (EC2 sob demanda, Linux)

Fonte: os dados de preço que alimentam a página [Amazon EC2 On-Demand Pricing](https://aws.amazon.com/ec2/pricing/on-demand/), lidos direto do arquivo público da própria página (`b0.p.awsstatic.com/pricing/2.0/meteredUnitMaps/ec2/USD/current/ec2-ondemand-without-sec-sel/<região>/Linux/index.json`). Data de publicação no arquivo: 2026-12-11. Acesso em 13/12/2026.

Fato, preço por hora em US$:

| Instância | GPU | US East (N. Virginia) | South America (São Paulo) |
| :--- | :--- | :--- | :--- |
| `g4dn.xlarge` | 1× NVIDIA T4 | US$ 0,526 | US$ 0,894 |
| `g6.xlarge` | 1× NVIDIA L4, 24 GB | US$ 0,8048 | US$ 1,368 |
| `g5.xlarge` | 1× NVIDIA A10G, 24 GB | US$ 1,006 | US$ 1,71 |

As três têm 4 vCPU e 16 GiB de memória. GPU e memória da GPU vêm das páginas [G4](https://aws.amazon.com/ec2/instance-types/g4/), [G5](https://aws.amazon.com/ec2/instance-types/g5/) e [G6](https://aws.amazon.com/ec2/instance-types/g6/) (acesso em 13/12/2026). A página do G4 não diz a memória da T4. A T4 tem 16 GB na página do Google Cloud citada abaixo.

O mesmo arquivo lista `g6f.xlarge` (US$ 0,2375 na Virgínia, US$ 0,40371 em São Paulo). Ela fica fora da tabela: o arquivo não traz a memória de GPU dela, e não confirmei se a fração de L4 dessa instância comporta 5 a 6 GB de VRAM.

Preço de compromisso de 1 ano (Savings Plans ou instância reservada) da AWS: **não coletado** nesta consulta.

### Google Cloud (Compute Engine)

Fonte: [Accelerator-optimized pricing](https://cloud.google.com/products/compute/pricing/accelerator-optimized?region=us-central1), acesso em 13/12/2026. A página veio com a região "Iowa (us-central1)" selecionada. Ela não mostra data de atualização.

Fato, tabela G2 Standard, linha `g2-standard-4` (1× NVIDIA L4, 4 vCPU, 16 GiB), preço da máquina inteira:

| Modalidade | US$ por hora |
| :--- | :--- |
| Sob demanda | US$ 0,706832276 |
| Compute Flexible CUD, 1 ano | US$ 0,558397485 |
| Compute Flexible CUD, 3 anos | US$ 0,402894397 |

A página [GPU pricing](https://cloud.google.com/products/compute/gpus-pricing) (acesso em 13/12/2026) lista a NVIDIA T4, 16 GB GDDR6, a US$ 0,35 por hora por GPU sob demanda e US$ 0,22 com compromisso de 1 ano. Esse preço é **só da GPU**: a VM N1 a que ela se liga é cobrada à parte. Por isso a T4 do Google não entra na tabela-resumo.

**São Paulo (`southamerica-east1`) no Google Cloud: não obtido.** A página troca de região no navegador, e o HTML que baixei trouxe só Iowa. Não confirmei se a L4 está disponível em São Paulo nem o preço dela lá.

### Azure (máquinas virtuais, Linux)

Fonte: [Azure Retail Prices API](https://prices.azure.com/api/retail/prices), a API pública de preço de varejo da Microsoft, consultada em 13/12/2026 com `serviceName eq 'Virtual Machines'`, `armSkuName eq 'Standard_NC4as_T4_v3'` e as regiões `eastus` e `brazilsouth`. A API chama a série de "NCasT4 v3 Series" (GPU NVIDIA T4).

Fato:

| Item | East US | Brazil South (São Paulo) |
| :--- | :--- | :--- |
| Sob demanda, Linux, por hora | US$ 0,526 | US$ 0,894 |
| Reserva de 1 ano, valor do ano | US$ 2.709 | US$ 4.622 |
| Reserva de 3 anos, valor do período | US$ 5.198 | US$ 8.930 |

A API devolve a reserva com `unitOfMeasure` "1 Hour", mas o valor é o total do período (US$ 2.709 por hora não faz sentido para essa VM). Tratei como total do ano, que é a leitura que a API dá às reservas.

Estimativa, reserva de 1 ano por mês: East US US$ 2.709 / 12 = **US$ 225,75** (R$ 1.279,91). Brazil South US$ 4.622 / 12 = **US$ 385,17** (R$ 2.183,76, do valor mensal arredondado × 5,6696). A reserva é paga ligada ou não, então o horário comercial custa o mesmo que o 24x7.

A série `NVadsA10_v5` (A10) aparece na mesma API, mas o tamanho menor, `Standard_NV6ads_A10_v5`, é uma fração da A10. Não confirmei a VRAM dele e não o pus na tabela.

### Provedor de GPU em nuvem e servidor dedicado

**RunPod.** Fonte: [Pricing](https://www.runpod.io/pricing), acesso em 13/12/2026. Fato: NVIDIA L4, 24 GB, US$ 0,69 por hora no Secure Cloud (US$ 0,44 no Community Cloud). A página não publica preço de compromisso de 1 ano: a reserva está como "Contact sales".

**Hetzner (servidor dedicado).** Fonte: [GEX45](https://www.hetzner.com/dedicated-rootserver/gex45/), acesso em 13/12/2026. O endereço do GEX44 redireciona para essa página. Fato: NVIDIA RTX PRO 4000 Blackwell SFF Edition, 24 GB GDDR7 ECC; Intel Core i5-13500; 64 GB DDR4; € 214,00 por mês sem IVA, mais € 209,00 de taxa única de instalação; € 0,3429 por hora; data center listado: HEL1 (Finlândia). O preço é em euro. O projeto não fixou câmbio de euro, então **não converti**, e o Hetzner fica fora da faixa final.

### Conta do mês, aluguel (estimativa)

Preço por hora × 730 h ou × 220 h. Reais = dólares × 5,6696.

| Opção | 24x7 (730 h) | Horário comercial (220 h) |
| :--- | :--- | :--- |
| AWS `g4dn.xlarge`, Virgínia | 0,526 × 730 = US$ 383,98 (R$ 2.177,01) | 0,526 × 220 = US$ 115,72 (R$ 656,09) |
| AWS `g4dn.xlarge`, São Paulo | 0,894 × 730 = US$ 652,62 (R$ 3.700,09) | 0,894 × 220 = US$ 196,68 (R$ 1.115,10) |
| AWS `g6.xlarge`, Virgínia | 0,8048 × 730 = US$ 587,50 (R$ 3.330,91) | 0,8048 × 220 = US$ 177,06 (R$ 1.003,84) |
| AWS `g6.xlarge`, São Paulo | 1,368 × 730 = US$ 998,64 (R$ 5.661,89) | 1,368 × 220 = US$ 300,96 (R$ 1.706,32) |
| AWS `g5.xlarge`, Virgínia | 1,006 × 730 = US$ 734,38 (R$ 4.163,64) | 1,006 × 220 = US$ 221,32 (R$ 1.254,80) |
| AWS `g5.xlarge`, São Paulo | 1,71 × 730 = US$ 1.248,30 (R$ 7.077,36) | 1,71 × 220 = US$ 376,20 (R$ 2.132,90) |
| Google `g2-standard-4`, Iowa, sob demanda | 0,706832276 × 730 = US$ 515,99 (R$ 2.925,44) | 0,706832276 × 220 = US$ 155,50 (R$ 881,64) |
| Google `g2-standard-4`, Iowa, CUD 1 ano | 0,558397485 × 730 = US$ 407,63 (R$ 2.311,10) | 0,558397485 × 220 = US$ 122,85 (R$ 696,50) |
| Azure `NC4as_T4_v3`, East US | 0,526 × 730 = US$ 383,98 (R$ 2.177,01) | 0,526 × 220 = US$ 115,72 (R$ 656,09) |
| Azure `NC4as_T4_v3`, Brazil South | 0,894 × 730 = US$ 652,62 (R$ 3.700,09) | 0,894 × 220 = US$ 196,68 (R$ 1.115,10) |
| RunPod L4, Secure Cloud | 0,69 × 730 = US$ 503,70 (R$ 2.855,78) | 0,69 × 220 = US$ 151,80 (R$ 860,65) |

O compromisso de 1 ano do Google (CUD) é cobrado pelas horas do compromisso, não só pelas horas ligadas. A linha de 220 h com CUD só vale como comparação de preço por hora.

## B. Comprar: desktop com GPU de 8 a 16 GB

As RTX 4060 e RTX 4060 Ti, citadas no enunciado desta pesquisa, foram substituídas pela família RTX 5060. A RTX 5060 Ti sai com 8 GB ou 16 GB.

### Preço do fabricante, em US$ (referência)

Fonte: comunicado da NVIDIA [NVIDIA Blackwell GeForce RTX Arrives for Every Gamer, Starting at $299](https://nvidianews.nvidia.com/news/nvidia-blackwell-geforce-rtx-arrives-for-every-gamer-starting-at-299), de 15/04/2025, acesso em 13/12/2026. Fato: RTX 5060 Ti 16 GB a partir de **US$ 429**, 8 GB a partir de US$ 379; RTX 5060 a partir de US$ 299.

Esse é o preço de lançamento, de abril de 2025, só da placa. A página atual do produto, [GeForce RTX 5060 Family](https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5060-family/) (acesso em 13/12/2026), mostra "Starting at $XXX.XX", sem número. Não achei um preço atual da NVIDIA em US$.

### Preço no Brasil, em R$ (loja)

Fonte: KaBuM!, página de cada produto, acesso em 13/12/2026. A loja mostra dois preços: à vista (com desconto) e parcelado. Uso o à vista nas contas.

Fato:

| Produto | Vendedor na página | À vista | Parcelado |
| :--- | :--- | :--- | :--- |
| [Placa Gigabyte RTX 5060 Ti WINDFORCE MAX OC 16 GB](https://www.kabum.com.br/produto/1084466) (só a placa) | KaBuM! | R$ 6.479,86 | R$ 7.199,84 |
| [PC Ryzen 5 5600X, RTX 5060 Ti, 16 GB DDR4, SSD 500 GB, fonte 700 W](https://www.kabum.com.br/produto/1046452) | parceiro do marketplace | R$ 8.047,61 | R$ 9.145,01 |
| [PC Ryzen 5 5500, RTX 5060 Ti 16 GB, 32 GB RAM, SSD 1 TB, fonte 600 W](https://www.kabum.com.br/produto/1021363) | parceiro do marketplace | R$ 9.749,00 | R$ 10.832,22 |

O primeiro PC diz "RTX 5060 Ti" no nome e "5060 Ti com 8GB GDDR7" na descrição. Tratei como a versão de **8 GB**. O segundo diz 16 GB no nome e na descrição. Os 16 GB no nome do primeiro são a memória RAM, não a da GPU.

O preço da placa sozinha no Brasil (R$ 6.479,86) é bem maior que o preço de lançamento da NVIDIA convertido (US$ 429 × 5,6696 = R$ 2.432,26). A nota não explica a diferença: impostos, frete e preço de mercado de 2026 não foram separados.

Workstation com GPU profissional (RTX PRO 4000 ou similar) não teve preço em R$ coletado nesta consulta.

### Amortização em 36 meses (estimativa)

- PC com RTX 5060 Ti 8 GB: R$ 8.047,61 / 36 = **R$ 223,54 por mês** (US$ 39,43).
- PC com RTX 5060 Ti 16 GB: R$ 9.749,00 / 36 = **R$ 270,81 por mês** (US$ 47,76).

Sem juros, sem valor residual, sem manutenção, sem nobreak e sem licença de sistema.

### Energia (estimativa)

**Potência.** Fato: a NVIDIA dá à RTX 5060 Ti uma Total Graphics Power de 180 W e uma potência de sistema recomendada de 600 W ([GeForce RTX 5060 Family](https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5060-family/), acesso em 13/12/2026). Os 600 W são para escolher a fonte, não o consumo. Estimativa: **250 W** com a máquina em uso, 180 W da GPU mais uns 70 W do resto do sistema. É um teto: a GPU só chega perto dos 180 W enquanto gera resposta, e parada consome bem menos. Não medi.

**Tarifa.** A ANEEL não publica, numa página que eu tenha encontrado, um único número de "tarifa média comercial". Calculei a partir dos dados abertos dela: conjunto [SAMP](https://dadosabertos.aneel.gov.br/dataset/samp), arquivo `samp-2026.parquet` (data de geração no arquivo: 15/11/2026; acesso em 13/12/2026).

Filtro: classe "Comercial", mercado "CATIVO", tipo "Regular" (sem geração distribuída e sem refaturamento), competências de janeiro a setembro de 2026 (outubro está incompleto no arquivo, com 26 de 103 distribuidoras).

| Recorte | Energia faturada | Receita de energia, bandeiras e demanda | Tarifa média sem tributos | Com ICMS e PIS/COFINS |
| :--- | :--- | :--- | :--- | :--- |
| Comercial, subgrupo B3 (baixa tensão) | 22.590 GWh | R$ 19,86 bilhões | R$ 0,879 / kWh | **R$ 1,131 / kWh** |
| Comercial, todos os subgrupos | 28.159 GWh | R$ 24,34 bilhões | R$ 0,864 / kWh | R$ 1,108 / kWh |

As somas de energia e receita são fato (lidas no arquivo). A divisão é estimativa minha. Com tributos, a tarifa sobe cerca de 28,7% (1,131 ÷ 0,879 ≈ 1,287); a conta desse acréscimo não está reproduzida nesta nota, e o valor deve ser tratado como estimativa. Uso o B3 com tributos, **R$ 1,1307 / kWh**, porque um escritório pequeno costuma estar em baixa tensão e paga a conta com imposto. É média nacional: a tarifa real depende da distribuidora.

**Conta da energia por mês:**

- 24x7: 0,25 kW × 730 h = 182,5 kWh × R$ 1,1307 = **R$ 206,35** (US$ 36,40).
- Horário comercial: 0,25 kW × 220 h = 55 kWh × R$ 1,1307 = **R$ 62,19** (US$ 10,97).

### Total por mês, compra (estimativa)

Amortização + energia.

| Opção | 24x7 | Horário comercial |
| :--- | :--- | :--- |
| PC com RTX 5060 Ti 8 GB | 223,54 + 206,35 = R$ 429,89 (US$ 75,82) | 223,54 + 62,19 = R$ 285,73 (US$ 50,40) |
| PC com RTX 5060 Ti 16 GB | 270,81 + 206,35 = R$ 477,16 (US$ 84,16) | 270,81 + 62,19 = R$ 332,99 (US$ 58,73) |

## C. Capacidade

Há benchmark, mas ele não responde à pergunta dos 200 colaboradores.

- O placar [Performance of llama.cpp on Nvidia CUDA](https://github.com/ggml-org/llama.cpp/discussions/15013) (aberto em 01/08/2025, acesso em 13/12/2026) mede Llama 2 7B em Q4_0 com `llama-bench`. Geração de 128 tokens (tg128), sem flash attention: RTX 5060 Ti 16 GB 90,94 tokens/s; RTX 4060 Ti 8 GB 63,86; Tesla T4 46,38; RTX 4050 Laptop 43,72; RTX PRO 4000 Blackwell 131,66. A página não diz o tamanho do lote. O modelo é outro (Llama 2, não `qwen2.5:7b`) e o motor é o llama.cpp direto, não o Ollama.
- O [FAQ do Ollama](https://docs.ollama.com/faq) (acesso em 13/12/2026) diz que `OLLAMA_NUM_PARALLEL`, fora do MLX no Metal, vale 1 por padrão, e que a fila (`OLLAMA_MAX_QUEUE`) aceita 512 pedidos antes de recusar. Com o padrão, o Ollama responde um pedido por vez por modelo e enfileira o resto. Paralelismo maior aumenta a memória usada.

Nenhuma fonte lida diz quantas perguntas com CPF ou CNPJ uma empresa de 200 pessoas faz por hora, nem quantos usuários simultâneos uma dessas GPUs atende com o `qwen2.5:7b`. Por isso esta nota **não afirma** que uma GPU dessas basta para a rota de número. Para afirmar, falta o volume da rota e uma medição com o modelo do projeto.

### Medido no notebook da demonstração (14/12/2026)

Fato, medido em 14/12/2026 com `medicoes/capacidade.py`, que guardou a saída em `medicoes/capacidade-20261214.json`: Ollama 0.40.19 no Docker, `qwen2.5:7b` em Q4_K_M, numa RTX 4050 Laptop de 6 GB. O modelo ocupa 5,15 GB e só 4,2 GB cabem na GPU, então parte dele roda na CPU. As perguntas são as seis da rota de número do conjunto sintético de 30/11/2026 (`data/conjunto_medicao.json`: q03, q04, q08, q09, q10 e q19), cada uma com o histórico da conversa, chamando a API do Ollama direto, sem o switch. A medição de 13/12/2026 não tem saída guardada, e os números dela não são usados aqui: refeita em 14/12, a vazão e o lote de 10 se confirmaram, e as medianas não, porque o tamanho das respostas muda a cada rodada.

| Teste | Respostas | Tempo de cada uma | Vazão somada |
| :--- | :--- | :--- | :--- |
| Uma por vez, duas rodadas | 12, média de 368 tokens | mediana de 19,7 s; de 5,8 s a 77,6 s | 14,9 tokens/s |
| 5 ao mesmo tempo | 5, 991 tokens no total | mediana de 46,5 s; o lote inteiro em 66,7 s | 14,9 tokens/s |
| 10 ao mesmo tempo | 10, 3.273 tokens no total | mediana de 83,9 s; o lote inteiro em 215,3 s | 15,2 tokens/s |

O Ollama atendeu os pedidos simultâneos um por vez, como o padrão do FAQ diz: cada resposta foi gerada a cerca de 15 tokens/s, e a soma dos tempos de geração quase fecha o tempo do lote (5 juntos: 65,8 s de geração, lote de 66,7 s; 10 juntos: 212,9 s de geração, lote de 215,3 s). Quem chega depois espera na fila. Ler a pergunta e o histórico levou de 0,06 s a 0,44 s; quase todo o tempo é a geração da resposta.

Estimativa, para 200 pessoas usando o chat como a única IA da empresa, com as premissas do relatório de impacto (220 turnos por pessoa no mês) e a fração de turnos de número da amostra sintética (6 de 20): 200 × 220 × 30% = 13.200 perguntas de número no mês, cerca de 60 por hora em 22 dias de 10 horas. No notebook, cada resposta ocupa a GPU por cerca de 24,7 s (368 ÷ 14,9), e as 60 por hora a ocupam em cerca de 41% da hora, com espera longa nos picos: 10 perguntas juntas terminam em quase 4 minutos. Uma GPU de servidor que carregue o modelo inteiro deve ser várias vezes mais rápida (no placar acima, a T4 e a RTX 5060 Ti geram de 3 a 6 vezes os 15 tokens por segundo medidos aqui, em outro modelo), e um servidor de inferência que agrupa pedidos aumenta a vazão somada. Nenhum dos dois foi medido.

## Tabela-resumo

Custo mensal estimado. Nuvem: só a instância, sem disco e tráfego. Compra: amortização em 36 meses mais energia.

| Opção | 24x7, US$ | 24x7, R$ | Horário comercial, US$ | Horário comercial, R$ | Fonte |
| :--- | :--- | :--- | :--- | :--- | :--- |
| PC com RTX 5060 Ti 8 GB (compra) | 75,82 | 429,89 | 50,40 | 285,73 | KaBuM! (produto 1046452), NVIDIA, ANEEL SAMP |
| PC com RTX 5060 Ti 16 GB (compra) | 84,16 | 477,16 | 58,73 | 332,99 | KaBuM! (produto 1021363), NVIDIA, ANEEL SAMP |
| Azure `NC4as_T4_v3`, reserva 1 ano, East US | 225,75 | 1.279,91 | 225,75 | 1.279,91 | Azure Retail Prices API |
| Azure `NC4as_T4_v3`, reserva 1 ano, Brazil South | 385,17 | 2.183,76 | 385,17 | 2.183,76 | Azure Retail Prices API |
| AWS `g4dn.xlarge` (T4), Virgínia | 383,98 | 2.177,01 | 115,72 | 656,09 | AWS EC2 On-Demand Pricing |
| Azure `NC4as_T4_v3` (T4), East US | 383,98 | 2.177,01 | 115,72 | 656,09 | Azure Retail Prices API |
| Google `g2-standard-4` (L4), Iowa, CUD 1 ano | 407,63 | 2.311,10 | (122,85) | (696,50) | Google Cloud Accelerator-optimized pricing |
| RunPod L4, Secure Cloud | 503,70 | 2.855,78 | 151,80 | 860,65 | RunPod Pricing |
| Google `g2-standard-4` (L4), Iowa | 515,99 | 2.925,44 | 155,50 | 881,64 | Google Cloud Accelerator-optimized pricing |
| AWS `g6.xlarge` (L4), Virgínia | 587,50 | 3.330,91 | 177,06 | 1.003,84 | AWS EC2 On-Demand Pricing |
| AWS `g4dn.xlarge` (T4), São Paulo | 652,62 | 3.700,09 | 196,68 | 1.115,10 | AWS EC2 On-Demand Pricing |
| Azure `NC4as_T4_v3` (T4), Brazil South | 652,62 | 3.700,09 | 196,68 | 1.115,10 | Azure Retail Prices API |
| AWS `g5.xlarge` (A10G), Virgínia | 734,38 | 4.163,64 | 221,32 | 1.254,80 | AWS EC2 On-Demand Pricing |
| AWS `g6.xlarge` (L4), São Paulo | 998,64 | 5.661,89 | 300,96 | 1.706,32 | AWS EC2 On-Demand Pricing |
| AWS `g5.xlarge` (A10G), São Paulo | 1.248,30 | 7.077,36 | 376,20 | 2.132,90 | AWS EC2 On-Demand Pricing |

Valores entre parênteses: o CUD é cobrado pelo período do compromisso, então o horário comercial não reduz a conta de verdade. Fora da tabela: Hetzner GEX45, € 214,00 por mês sem IVA mais € 209,00 de instalação, sem conversão.

**Faixa que o relatório pode citar como hipótese:** de **US$ 50,40 a US$ 1.248,30 por mês (R$ 285,73 a R$ 7.077,36)**. O mínimo é o PC com RTX 5060 Ti 8 GB em horário comercial. O máximo é a AWS `g5.xlarge` em São Paulo ligada 24x7. É referência de custo de mercado em 13/12/2026, não recomendação de provedor nem de onde hospedar.

## Afirmações que esta nota não faz

1. Que uma dessas GPUs atende sozinha a rota de número de 200 colaboradores. O `qwen2.5:7b` foi medido só no notebook da demonstração, e o volume da rota vem de 20 perguntas sintéticas.
2. Preço da AWS com compromisso de 1 ano. Não coletado.
3. Preço do Google Cloud em São Paulo (`southamerica-east1`), e se a L4 existe lá. A página só trouxe Iowa.
4. VRAM de `g6f.xlarge` (AWS) e de `Standard_NV6ads_A10_v5` (Azure). Por isso as duas ficaram fora.
5. Preço atual da RTX 5060 Ti em US$ na NVIDIA. O comunicado é de abril de 2025, e a página do produto mostra "$XXX.XX".
6. Preço em R$ de workstation com GPU profissional (RTX PRO 4000 ou similar).
7. O consumo real da máquina. Os 250 W são estimativa de teto, não medição.
8. Uma tarifa média comercial publicada pela ANEEL como número único. A de R$ 1,1307 / kWh é conta minha sobre o SAMP.
9. Disco, tráfego, IP, suporte e licença de sistema na nuvem, e nobreak, manutenção e juros na compra.
10. O Hetzner em reais ou em dólar. O projeto não fixou câmbio de euro.
