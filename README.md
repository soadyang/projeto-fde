# Chat corporativo com switch

## Em uma frase

Produto para empresas que pagam licença individual de chat de IA: um chat interno pago por uso, instalado na infraestrutura da empresa, que manda cada pergunta para o modelo mais barato que a resolve e deixa a empresa limitar e conferir o gasto de cada pessoa. A cobrança tem duas linhas: implantação de R$ 34.017,60 (US$ 6.000) uma vez e sustentação de R$ 2.267,84 (US$ 400) por mês. Os tokens são pagos pela empresa direto ao provedor.

[![Testes](https://github.com/soadyang/projeto-fde/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/soadyang/projeto-fde/actions/workflows/tests.yml)

![Tela Indicadores do produto de exemplo, vista pela administradora: custo por pessoa no mês e pessoas ativas, com a faixa "Dados de exemplo" no topo](docs/imagens/indicadores.png)

![Arquitetura: o navegador fala com o switch, que grava no SQLite e chama o LiteLLM; o LiteLLM manda a rota de número ao Ollama, na máquina, e as rotas simples e forte ao Gemini, fora da empresa](docs/diagramas/arquitetura.svg)

A empresa, as pessoas e os dados são fictícios. Os valores em real usam a cotação de R$ 5,6696 por dólar (USD/BRL de fechamento em 09/12/2026, Investing.com).

## Dor e problema

A empresa fictícia tem 200 colaboradores e paga licença individual de chat de IA a R$ 113 a 170 (US$ 20 a 30) por pessoa no mês: de R$ 22.678,40 a R$ 34.017,60 (US$ 4.000 a 6.000) por mês, use a pessoa muito ou nada. O valor por pessoa aparece em real inteiro, como na tela do app; o total é 200 vezes o preço em dólar convertido pela cotação, sem arredondar (200 × R$ 113,392 = R$ 22.678,40 e 200 × R$ 170,088 = R$ 34.017,60). Quem paga não sabe quanto cada setor usa, não tem como pôr teto, e uma pergunta com CPF ou CNPJ de cliente sai para o fornecedor como qualquer outra. O dono do problema é o Administrador da empresa, o papel que responde pelo custo de TI e pelo dado de cliente.

## O que resolve e o que não resolve

A mudança é de governo do custo e do dado com CPF ou CNPJ, não de produtividade: o chat responde como os de mercado, e o que muda é quem paga quanto, quem pode gastar e para onde vai o texto.

Resolve:

- Cada pergunta vai para uma de três rotas, e só a mais cara gasta o limite da pessoa.
- O gestor distribui o teto do setor em limites por pessoa; o administrador define os tetos.
- O administrador muda uma pessoa de setor ou de perfil, e o limite e o bônus do mês dela voltam para a reserva do setor de origem. Cada setor tem um gestor ativo, e o último administrador não muda de perfil.
- Cada conversa fica no setor em que nasceu: o gestor lê as do setor dele escritas por colaborador, e quem mudou lê as antigas sem perguntar nelas.
- Pergunta, anexo ou conversa com CPF ou CNPJ formatado é respondida na máquina, sem sair da empresa.
- Cada turno fica registrado com quem, setor, rota, motivo, modelo, tokens e custo, sem o texto.

Não resolve, e fica fora: medir ganho de produtividade ou horas economizadas; detectar CPF sem pontuação, cartão, endereço ou outro dado pessoal; busca em documentos da empresa (RAG); escolher modelo por pessoa ou trocar de fornecedor pela tela; entrada por SSO; o custo da máquina da rota de número fica fora do ROI: hoje é o computador do autor, e a faixa de mercado e o teto estão no relatório de impacto.

## Indicadores

Valores da tela "Indicadores" (`GET /api/indicadores`) no banco preparado em 09/12/2026, que não vem com o repositório: a pasta `data/` fica fora do git, e num clone novo a tela começa sem uso, com "Ainda não medido" onde não há turno. As metas foram fixadas em 02/12/2026, depois da medição de 30/11/2026.

| Indicador | Tipo | Baseline | Meta | Medido |
| --- | --- | --- | --- | --- |
| Custo do conjunto pelo switch | resultado | R$ 2,79 (US$ 0,492972), o conjunto todo no modelo forte | até a metade, R$ 1,40 (US$ 0,246486) | R$ 1,07 (US$ 0,188126), medição de 30/11/2026 |
| Custo por pessoa no mês | resultado | R$ 113 a 170 (US$ 20 a 30), licença a preço de tabela | até R$ 57 (US$ 10) | R$ 0,508801 (US$ 0,089742), a pessoa mais cara das 7 com chat |
| Rotas certas nos casos de avaliação | qualidade | os casos ainda não tinham rodado por inteiro | 90% dos casos na rota esperada, e todos os de CPF ou CNPJ na rota de número | 31 de 41 (75,6%); 10 de 10 casos de número na rota de número |
| Pessoas ativas no mês | adoção | 0, o chat novo ainda não tinha sido usado | 6 de 7 | 6 de 7 |
| Turnos com CPF ou CNPJ formatado respondidos fora | proteção | sem medida antes do switch | nenhum | 0 de 4 |

Custo por turno: baseline de R$ 0,1395 (US$ 0,0246), o conjunto no modelo forte, meta de até R$ 0,0697 (US$ 0,0123) e medido de R$ 0,0533 (US$ 0,0094). É a mesma medição de 30/11/2026 do custo do conjunto, dividida pelos turnos, e por isso fica fora da tabela.

A conta do retorno, com ROI e payback em três cenários de adoção, está no [relatório de impacto](docs/05-relatorio-de-impacto.md).

## Como funciona

O código está em `switch/` (a API e as regras, em Python) e em `web/` (as telas, em React). Não há pasta `src/`.

```text
navegador ──> switch (FastAPI, :8000) ──> LiteLLM (:4000) ──> Ollama (:11434)   rota de número
  (web/)          │                            └──────────> Gemini             rotas simples e forte
                  └── SQLite (data/switch.db): pessoas, sessões, conversas, limites e registro
```

![Decisão de rota: CPF ou CNPJ formatado na mensagem, no anexo ou num turno anterior vai para a rota de número; senão, pergunta de até 200 caracteres, sem anexo e sem palavra de trabalho pesado vai para a simples; o resto vai para a forte, a única que gasta o limite](docs/diagramas/rotas.svg)

| Rota | Quando | Quem responde | Gasta o limite |
| --- | --- | --- | --- |
| Número | A mensagem, o anexo ou um turno anterior da conversa traz um CPF ou CNPJ formatado | `qwen2.5:7b`, na máquina, pelo Ollama | Não |
| Simples | Mensagem de até 200 caracteres, sem anexo e sem palavra de trabalho pesado (contrato, parecer, análise e outras) | `gemini-3.1-flash-lite`, pago por uso | Não |
| Forte | Todo o resto | `gemini-4-carbon`, pago por uso | Sim |

![Chat do produto de exemplo, com a administradora vendo como uma colaboradora do Financeiro pelo atalho "Trocar de pessoa": uma conversa aberta com um turno na rota simples e outro na rota de número, cada um com o motivo, o modelo, os tokens e o custo](docs/imagens/chat.png)

O switch decide a rota ([switch/router.py](switch/router.py)), confere o limite antes de chamar o modelo, grava o turno e calcula o custo. O LiteLLM é o gateway dos três modelos ([litellm/config.yaml](litellm/config.yaml)). A interface em React fica em `web/` e é servida pelo próprio switch. O registro não guarda o texto da conversa.

A frase de segurança do produto:

> Quando a pergunta, o anexo ou a conversa anterior trazem um CPF ou CNPJ formatado, a resposta é dada na máquina e o texto não sai da empresa. Fora desse caso não há garantia: a pergunta pode ser respondida por um modelo de fora, mesmo que traga outro dado sensível.

O mesmo conjunto de 20 perguntas fictícias ([data/conjunto_medicao.json](data/conjunto_medicao.json)) rodou duas vezes em 30/11/2026: R$ 2,79 (US$ 0,492972) com tudo no modelo forte e R$ 1,07 (US$ 0,188126) pelo switch. Os relatórios estão em [medicoes/](medicoes/).

## Como rodar

Precisa de Docker com Compose e de uma GPU NVIDIA visível para o Docker, porque o serviço do Ollama pede `gpus: all`. Na primeira subida o Compose baixa o `qwen2.5:7b`, de cerca de 4,7 GB, que levou uns 4 minutos no ensaio de 14/12/2026. Somados os tamanhos que o Docker mostrou nesse ensaio (o modelo e as imagens do Ollama, do LiteLLM e do switch), são perto de 17 GB de disco; deixe folga além disso. A entrada abre antes de o modelo chegar, mas a rota de número só responde depois que o serviço `ollama-pull` sai com `Exited (0)`. Para acompanhar, em outro terminal, `docker compose logs -f ollama-pull` mostra o download e `docker compose ps -a` mostra o estado de cada serviço.

```bash
cp .env.example .env    # preencha as variáveis abaixo
docker compose up --build
```

| Variável | Para que serve |
| --- | --- |
| `SWITCH_API_KEY` | Chave que um cliente de API manda ao switch no cabeçalho `Authorization: Bearer` |
| `LITELLM_API_KEY` | Chave entre o switch e o LiteLLM |
| `GEMINI_API_KEY` | Chave do provedor das rotas simples e forte |
| `SWITCH_DEMO_PASSWORD` | Senha de todo o elenco. Sem ela ninguém entra |
| `SWITCH_DEMO` | `1` liga o atalho "Trocar de pessoa" da demonstração, que só aparece para quem entrou como administrador. Cada troca fica no registro, e só ele a vê. O Compose liga por padrão |
| `SWITCH_USD_BRL` | Cotação do dólar em reais. Vazia, os custos saem só em dólar |
| `SWITCH_MACHINE_MONTHLY_USD` | Custo mensal da máquina em dólar. Vazio, a tela mostra "custo da máquina não incluído" |

Com tudo no ar, abra `http://localhost:8000` e entre com um e-mail do elenco e a senha de `SWITCH_DEMO_PASSWORD`:

| E-mail | Pessoa | Perfil | Setor |
| --- | --- | --- | --- |
| `admin@empresa.ficticia` | Administrador | administrador | nenhum |
| `gestor.financeiro@empresa.ficticia` | Helena Prado | gestor | Financeiro |
| `ana@empresa.ficticia` | Ana Lima | colaborador | Financeiro |
| `bruno@empresa.ficticia` | Bruno Dias | colaborador | Financeiro |
| `gestor.juridico@empresa.ficticia` | Igor Bastos | gestor | Jurídico |
| `carla@empresa.ficticia` | Carla Nunes | colaborador | Jurídico |
| `diego@empresa.ficticia` | Diego Paz | colaborador | Jurídico |
| `gestor.rh@empresa.ficticia` | Lúcia Mendes | gestor | RH |

A demonstração começa pela entrada do administrador. Só ele vê o atalho "Trocar de pessoa", que abre o produto como outra pessoa do elenco sem pedir a senha. Enquanto ele vê outra pessoa, uma faixa diz quem entrou e oferece o botão para voltar. Cada troca fica no registro, e só o administrador a vê.

O administrador não tem chat: para perguntar, ele usa "Trocar de pessoa" e passa a um colaborador, como a Ana Lima.

Na primeira subida, nenhum setor tem teto e ninguém tem limite. As rotas de número e simples não passam pelo limite e respondem desde o começo. A rota forte fica bloqueada até o administrador pôr o teto do setor, em Configurações > Limites, e o gestor do setor dar o limite de cada pessoa, o dele inclusive, em Equipe > Limites. Até lá, o colaborador vê "Seu gestor ainda não definiu o seu limite.", e o gestor vê "O administrador ainda não definiu o teto do setor." ou, com o teto posto, "Defina seu limite na página de limites antes de usar a rota forte.". Teto e limite contam tokens do mês.

Em "Meu perfil", cada pessoa pode trocar o avatar desenhado por uma imagem PNG, JPEG ou WebP de até 1 MB. O arquivo fica em `data/avatares/`, ao lado do banco e fora do git, e só quem entrou no produto o vê. O administrador pode remover a imagem de alguém, mas não envia por ninguém.

Na tela de entrada, "Primeiro acesso", "Lembrar-me", "Esqueci a senha", "Entrar com SSO" e "Entrar com Google" são vitrine: aparecem e não conectam a nada. "Esqueci a senha" mostra "Verifique seu e-mail", mas nenhum e-mail sai. Na tela de modelos, "Trocar modelo" e "Modelo por pessoa" aparecem como "Em breve".

O mesmo `docker compose up --build` sobe também o produto de exemplo, em `http://localhost:8001`. É o mesmo switch sobre outro banco: 40 pessoas fictícias em 5 setores e 24 meses de uso, que o switch gera na primeira subida, de semente fixa, no volume `exemplo` do Docker, fora do git. Para gerar de novo, com os meses contados a partir do dia, na pasta do clone: `docker compose rm -sf switch-exemplo`, depois `docker compose run --rm --no-deps --entrypoint sh switch-exemplo -c "rm -f /app/exemplo/exemplo.db*"`, que apaga o banco dentro do volume deste clone, e `docker compose up -d switch-exemplo`. Entre com renata.campos@empresa.ficticia, a administradora do exemplo, e a mesma senha de `SWITCH_DEMO_PASSWORD`; o "Trocar de pessoa" passa às outras pessoas do exemplo. Ele é só de leitura. No chat, a pergunta fica desligada e a busca nas conversas responde. A Renata não tem chat: para vê-lo só de leitura, troque para uma pessoa do Financeiro, como a Beatriz Rocha. A troca de pessoa funciona e não entra no registro, e toda outra gravação, a cor do avatar inclusive, volta com "Dados de exemplo: só leitura.". Uma faixa "Dados de exemplo" fica no topo de toda tela. Todo número do exemplo é fictício. O produto da demonstração, em `http://localhost:8000`, mostra só o que foi medido, e nenhum número do exemplo entra no relatório de impacto, no contrato de sucesso nem no case.

Os testes não chamam modelo nenhum (o gateway é um dublê e o banco é um SQLite temporário). Eles pedem Python 3.12 ou mais novo, de preferência num ambiente virtual criado para isso, e a suíte leva cerca de 10 minutos:

```bash
pip install -e ".[dev]"
python -m pytest
```

## Falhas conhecidas e limites

| # | Situação | O que acontece | Por quê |
| --- | --- | --- | --- |
| F1 | CPF sem pontuação (12345678909) na mensagem | Não vai para a rota de número, e o texto sai da empresa | A garantia cobre só CPF e CNPJ formatados, e a frase de segurança diz isso |
| F2 | Outro dado sensível (cartão, e-mail pessoal, endereço) | Vai para um modelo de fora | Detectar outros dados está fora do escopo |
| F3 | Arquivo que não é PDF de texto (Excel, escaneado) | Recusado no envio com "Só aceito PDF de texto. Este arquivo não pôde ser lido.", e o registro guarda "anexo recusado" sem conteúdo | Decisão de 29/11/2026 |
| F4 | Pedido curto sobre contrato, sem número | Cai na rota forte pela palavra "contrato" | A regra da rota simples procura palavras de trabalho pesado |
| F5 | Resposta da rota simples dada na máquina | Não serviu no julgamento de 30/11/2026; a rota simples ficou no modelo barato de fora | Qualidade da resposta local |

Casos de avaliação ([evals/casos.jsonl](evals/casos.jsonl)): 31 de 41 na rota esperada. Os dez que erram estão marcados como falha conhecida. E23 a E41 vieram de falha observada: CPF ou CNPJ sem pontuação, outro dado sensível, contrato numa pergunta curta, as dúvidas de rota do teste manual de 09/12/2026, as quatro falhas de rota da revisão do núcleo em 29/11/2026, as duas perguntas da medição de 29/11/2026 cuja resposta na máquina não serviu, as duas falhas da sessão de observação de 14/12/2026, em que um agente no papel de colaborador escreveu 40 perguntas sem conhecer a regra (`medicoes/observacao-20261214.json`), e quatro da segunda sessão, de 15/12/2026, com 80 perguntas de Compras, Marketing, TI, Atendimento ao cliente e Controladoria (`medicoes/observacao-20261215.json`). São 19 de 41 casos vindos de falha observada, abaixo dos 20 que o checklist pede. A segunda sessão teve 13 falhas, mas só duas por causa viram caso; as outras repetem a causa do E36 ou do E37 e ficam no arquivo da sessão. No E11 ("Reescreva em tom cordial: ..."), a palavra "relatório" manda um pedido curto para a rota forte. No E16, no E21 e no E22, a pergunta é curta e cai na rota simples, embora peça uma resposta longa ou não tenha contexto: a regra mede o tamanho da pergunta, não o da resposta. O E36 e o E37 vieram da sessão de observação e também são falha conhecida: no E36, um pedido de fórmula com contexto, em menos de 200 caracteres, cai na rota simples; no E37, a terceira pergunta de uma conversa sobre contrato cai na rota simples porque a palavra contrato está só nos turnos anteriores, e a regra da simples olha o próprio turno. O E38, o E39, o E40 e o E41 vieram da segunda sessão e também são falha conhecida: no E38 e no E39, a comparação e o pedido de argumento que seguem a proposta de um fornecedor em PDF caem na rota simples, porque a proposta está só no anexo do primeiro turno, a causa do E37; no E40 e no E41, um pedido de cobrança a um fornecedor que atrasou e a pergunta seguinte, se vale cotar com outro, caem na rota simples, cada uma em menos de 200 caracteres e sem turno forte antes, a causa do E36. O painel completo está em [docs/04-painel-de-evals.md](docs/04-painel-de-evals.md).

Não verificado: Firefox, WebKit e leitor de tela. As telas foram usadas no Chromium. A demonstração roda numa máquina só, sem HTTPS, sem backup automático do banco e sem monitoramento. A rota de número roda no Ollama do notebook do autor, que gera cerca de 15 tokens por segundo e atende um pedido por vez: uma resposta leva de 5 s a mais de 1 minuto, 20 s na mediana, e 10 perguntas ao mesmo tempo terminam em quase 4 minutos (medição de 14/12/2026 em `medicoes/capacidade-20261214.json`, explicada em `docs/pesquisa-custo-maquina.md`). Na média, 200 pessoas ocupariam essa GPU em cerca de 41% da hora; é nos picos que a fila cresce. Por isso, numa empresa, a rota de número precisa de um servidor com GPU e de um servidor de inferência que atenda vários pedidos juntos, escolhidos pelo time de tecnologia.

## Handover

Quem opera depois da implantação é o Administrador da empresa, como papel: define os tetos dos setores, cadastra pessoas, muda o setor e o perfil delas, desativa quem sai e acompanha "Uso", "Registros" e "Indicadores". Os gestores distribuem o teto do setor em limites por pessoa.

Rito mensal, no primeiro dia útil: o Administrador abre "Uso" do mês que fechou, compara o custo de cada setor com o teto, lê os bloqueios e os anexos recusados em "Registros", confere "Indicadores" e ajusta os tetos do mês novo com os gestores.

| Alerta | Limite | Dono | Primeira ação |
| --- | --- | --- | --- |
| Custo do mês | o setor passa de 80% do teto antes do dia 20 | gestor do setor | conferir em "Uso" quem gasta e em que rota, e rever os limites |
| Proteção | qualquer turno com CPF ou CNPJ formatado respondido fora da máquina | Administrador | achar o turno em "Registros", registrar o caso no painel de evals e abrir chamado com a TI |
| Ponto de empate | uma pessoa passa de 1.054.137 tokens na rota forte no mês | Administrador | rever o limite da pessoa e comparar o custo dela com a licença |

Hoje os alertas são lidos no rito; o produto não envia aviso sozinho.

O que falta para uma empresa real: uma máquina da empresa com GPU para a rota de número, entrada pela conta corporativa (SSO), HTTPS, backup do banco, monitoramento e a revisão do tratamento de dados pela área responsável. A conexão com sistemas da empresa é do time de TI dela.

Risco de hoje: só o autor sabe manter o sistema. O runbook acima, a suíte de testes e as decisões em [.specs/STATE.md](.specs/STATE.md) são o que permite passar adiante.

## Equipe

O projeto é feito e revisado por Yang Oliveira, dono das seis entregas:

| Entrega | Arquivo | Dono |
| --- | --- | --- |
| 1 · Mapa de ontologia | [docs/01-ontologia.md](docs/01-ontologia.md) | Yang Oliveira |
| 2 · Contrato de sucesso | [docs/02-contrato-de-sucesso.md](docs/02-contrato-de-sucesso.md) | Yang Oliveira |
| 3 · Sistema funcionando | [docs/03-sistema.md](docs/03-sistema.md) e este repositório, com o código em `switch/` (API e regras, Python) e `web/` (telas, React); não há `src/` | Yang Oliveira |
| 4 · Painel de evals | [docs/04-painel-de-evals.md](docs/04-painel-de-evals.md) | Yang Oliveira |
| 5 · Relatório de impacto | [docs/05-relatorio-de-impacto.md](docs/05-relatorio-de-impacto.md) | Yang Oliveira |
| 6 · Case | [docs/06-case.md](docs/06-case.md) e [docs/06-case.pdf](docs/06-case.pdf) | Yang Oliveira |

Também no repositório: o [PRD](.prd/chat-corporativo-com-switch.md), o [glossário e o registro de decisão](docs/glossario-e-decisoes.md), o [CHANGELOG](CHANGELOG.md), a [amostra sintética](data/amostra-sintetica.csv) e o [DESIGN.md](DESIGN.md).

O [índice da pasta docs](docs/README.md) diz o que é entrega da banca, o que é apoio e o que é do processo. A pasta `.specs/` guarda o plano e as decisões de cada rodada, e a `.claude/` guarda o harness de desenvolvimento (skills, agentes e regras do Claude Code), que não faz parte do produto.
