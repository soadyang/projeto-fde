# Análise do PRD · Chat corporativo com switch

Feita em 02/12/2026, a dez dias da tag (12/12) e a treze da banca (15/12).

## Resumo

O projeto faz sentido e o PRD é mais defensável do que a descrição falada do projeto. Há três riscos:

1. A descrição falada promete coisas que o PRD recusou de propósito. Se ela for para a banca, contradiz o próprio repositório.
2. A interface em React e Ant Design não é só tela. O chat dependia do Open WebUI, que saiu do Compose, e quatro peças que ele entregava precisam ser refeitas no backend.
3. Nesta pasta faltam arquivos que o material do curso trata como obrigatórios, a começar pelo `README.md`.

## O que foi lido

| Lido | Para quê |
|---|---|
| `.prd/chat-corporativo-com-switch.md` | O que o produto é |
| `docs/diagramas/jornada-da-mensagem.html` | Os dois diagramas: a jornada da mensagem e quem define o limite |
| `.specs/STATE.md` | Decisões AD-001 a AD-018 |
| `docs/Aulao-Trabalho-Final-FDE.pdf` | Regras da banca e estrutura do repositório |
| `docs/Checklist de finalização` e `docs/Business case e plano de adoção` | Estado em 01/12 e números medidos |
| `switch/router.py`, `switch/session.py`, parte de `switch/api.py`, `docker-compose.yml` | O que o código faz hoje |

Não foi lido: `docs/Chat corporativo com switch · pacote documental.md`, `docs/pesquisa-modelo-pago.md`, `switch/store.py` e `switch/page.py` por inteiro. Os testes não foram rodados. Esta pasta não é um repositório git, então não foi possível conferir o repositório que a banca vai abrir.

## 1. Onde a descrição falada diverge do PRD

Os dois diagramas batem com o PRD. A divergência está entre o PRD e o resumo usado para explicar o projeto.

### 1.1 IA local para tarefas simples

- **Descrição:** a IA local responde bate-papo, leitura de PDF e tarefas fracas.
- **PRD e código:** a máquina só responde a rota de número, quando há CPF ou CNPJ formatado. A rota simples foi para o modelo barato de fora (`cheap-gemini`) em 29/11, porque a resposta local inverteu quem emite a nota de débito em q01 e q02 (AD-014, mantida na AD-015). No roteador, mensagem com anexo nunca é simples: um PDF sem CPF nem CNPJ vai para a rota forte.
- **Na banca:** são três rotas, não duas. A máquina não é a rota barata, é a rota que não deixa o texto sair.

### 1.2 Assunto da empresa, LGPD e dado sigiloso ficam na máquina

- **Descrição:** qualquer coisa da empresa, LGPD ou dado delicado vai para a IA local.
- **PRD e código:** só CPF no formato `000.000.000-00` e CNPJ no formato `00.000.000/0000-00`, na mensagem, no anexo ou num turno anterior. Um CPF digitado sem pontuação sai para um modelo de fora. O PRD coloca em Out "detecção de outros dados sensíveis" e "tratar o modelo local como prova de LGPD".
- **Na banca:** usar a frase de segurança literal e não usar a palavra LGPD. O CPF sem pontuação entra como falha conhecida, mostrada antes de a banca perguntar.

### 1.3 O switch mede o esforço da tarefa

- **Descrição:** o switch avalia o nível de esforço e escolhe o modelo.
- **Código (`switch/router.py`):** regra fixa. A pergunta é simples quando tem até 200 caracteres, não tem anexo e não contém nenhuma de 11 palavras-chave (contrato, cláusula, parecer, relatório, analise, análise, compare, comparação, estratégia, plano detalhado, reescreva o documento). O resto é rota forte.
- **Consequência:** uma pergunta curta e difícil vai para o modelo barato. Uma conversa longa e banal vai para o forte e gasta o limite.
- **Na banca:** dizer "pedido curto e direto", que é a regra do PRD, e mostrar um caso em que ela erra.

### 1.4 Senioridade decide quem usa a IA forte

- **Descrição:** júnior, pleno, sênior e especialista, com permissão de uso da IA forte por nível. Hierarquia de gerente de produto, coordenador e analistas.
- **PRD:** três perfis fixos: administrador, gestor de setor e colaborador. Não há senioridade. "Matriz configurável de permissões" está em Out.
- **O que já cobre o pedido:** a pessoa sem limite definido não usa a rota forte. Dar ou não dar limite é a permissão.
- **Recomendação:** não acrescentar senioridade. Ela muda o elenco e os perfis, que o PRD fechou.

### 1.5 Medir ROI

- **Descrição:** o sistema mede o ROI.
- **PRD:** não afirma que a empresa economiza, porque a empresa é fictícia e não há uso por pessoa. Mostra duas coisas medidas: o custo do mesmo conjunto nas duas passagens e o ponto de empate com a licença.
- **Na banca:** dizer "ponto de empate" e "economia estimada", não ROI.

## 2. Números já medidos

Medição de 30/11, conforme o checklist e o business case de 01/12.

| Item | Valor |
|---|---|
| Passagem 1, conjunto todo no modelo forte | US$ 0,492972 |
| Passagem 2, mesmo conjunto pelo switch | US$ 0,188126 (cerca de 62% menos) |
| Turno médio | 827 tokens |
| Ponto de empate, tudo na rota forte | 1.054.137 a 1.581.205 tokens por pessoa no mês |
| Ponto de empate, mistura escolhida pelo autor | 1.759.140 a 2.638.710 |
| Ponto de empate, tudo na rota simples | 13.616.747 a 20.425.121 |
| Licença de comparação | US$ 20 a 30 por usuário no mês, preço de tabela |

O `STATE.md` (AD-007) registra a medição anterior, de 29/11: US$ 0,471712 e US$ 0,168036. Os documentos precisam citar uma só, com a data.

O uso de preparação já produziu os estados que a demo precisa: uma pessoa em 94% com o aviso, uma em 103% bloqueada, três sem limite e o RH sem teto e sem uso.

## 3. O risco maior: a interface em React e Ant Design

### 3.1 O que já existe

O backend está construído: as três rotas, o bloqueio por limite, teto, limite e bônus, o registro e as páginas de uso e de registro renderizadas pelo servidor.

| Endpoint | O que faz |
|---|---|
| `POST /v1/chat/completions` | Pergunta, no formato compatível com OpenAI |
| `PUT /process` | Recebe o anexo e extrai o texto do PDF |
| `GET /api/uso`, `GET /api/registros` | Dados da página de uso e do registro |
| `PUT /api/setores/{slug}/teto`, `PUT /api/pessoas/{email}/limite` | Teto do setor e limite da pessoa |
| `POST /api/pessoas/{email}/bonus`, `POST /api/setores/{slug}/bonus` | Bônus |
| `GET /uso`, `GET /registros` | Páginas HTML prontas |

### 3.2 O que o Open WebUI entregava e sumiu

O `docker-compose.yml` hoje sobe Ollama, LiteLLM e o switch. O Open WebUI não está mais lá, e o switch ainda conta com ele em quatro pontos.

| Peça | Como está hoje | O que a interface nova precisa |
|---|---|---|
| Identidade | O chat lê quem pergunta do cabeçalho `x-openwebui-user-email`. As páginas confirmam o cookie na API do Open WebUI (`switch/session.py`) | Uma entrada própria. Para a demo basta um "entrar como" com as oito pessoas do elenco |
| Histórico do setor | O texto das conversas morava nos canais do Open WebUI. O banco tem `sectors`, `users`, `usage_events` e as duas tabelas de bônus, nenhuma com texto | Uma tabela de turnos por setor e os endpoints para ler e gravar. A rota de número depende do histórico |
| Anexo | O PDF chegava pelo carregador de documentos do Open WebUI, que chama `PUT /process` | O envio do arquivo feito pela tela |
| Rota e tokens do turno | Vêm como rodapé de texto dentro da resposta | Campos separados na resposta, para a tela não ter de interpretar texto |

Dois detalhes do mesmo problema:

- O chat exige a chave `SWITCH_API_KEY` como Bearer. Chamado direto do navegador, o segredo ficaria no front, e o CORS atual só libera os cabeçalhos `Content-Type` e `X-User-Email`. A tela precisa de um caminho que não leve a chave ao navegador.
- O CORS só aceita a origem de `OPENWEBUI_PUBLIC_URL`, por padrão `http://localhost:3000`.

### 3.3 Recomendação

Fazer em React só o chat: entrada como uma pessoa do elenco, escolha do setor, histórico com a rota e os tokens de cada turno, contador contra o limite, aviso aos 80%, mensagem de bloqueio e envio de PDF. As páginas de uso e de registro já funcionam em `switch/page.py` e ficam como estão até sobrar tempo.

O motivo é o calendário do próprio PRD: núcleo pronto em 04/12, congelamento em 09/12. Refazer as três telas em React disputa esses dias com o README, os evals e os ensaios.

## 4. O que a banca exige e não foi encontrado nesta pasta

Se o repositório da banca for outro, os itens de arquivo abaixo precisam ser conferidos lá.

| Exigência do material do curso | Situação nesta pasta |
|---|---|
| `README.md` na ordem de nove seções. A banca abre o README antes da fala | Não existe |
| `.env.example`, `CHANGELOG.md` | Não existem |
| `evals/casos.jsonl` com pelo menos 20 casos vindos de falhas observadas | Não existe. O checklist cita 22 casos propostos (E01 a E22), ainda não rodados |
| `docs/01-ontologia.md`, `02-contrato-de-sucesso.md`, `04-painel-de-evals.md`, `05-relatorio-de-impacto.md`, `06-case.pdf` | Há um pacote documental num arquivo só, não lido nesta análise |
| De três a cinco indicadores, cada um com baseline, meta e valor medido, ao menos um de resultado | O business case lista métricas, várias ainda com "[a medir]" |
| O sistema roda seguindo "Como rodar", sem ajuda | A conferir depois da interface nova |
| Tag `v1.0` em 12/12. O que entra depois não conta | Pendente |

Reprova direto, segundo o material: ausência na banca, entrega incompleta e dado real de cliente no repositório.

### Inconsistências entre os documentos

- **Tempo da banca.** O curso pede 10 minutos de apresentação: 2 de dor e problema, 4 de demo, 2 de indicadores, 2 de falhas e handover. O PRD reserva 4 para a apresentação e 6 para a demo. Com 6 de demo sobram 4 para três blocos que o curso dimensiona em 6.
- **PRD desatualizado.** Situation ainda diz "ainda não construído" e Problem diz "nenhum número foi medido ainda". O núcleo existe e a medição é de 30/11.
- **STATE.md.** As AD-005 e AD-007 descrevem a chave e os canais do Open WebUI, que deixou de ser a interface na AD-018.

## 5. Ideias de baixo custo

Nenhuma muda a regra das rotas, do limite, do registro ou da frase de segurança.

1. **Prévia da rota ao digitar.** O campo de pergunta avisa "esta pergunta fica na máquina" quando encontra CPF ou CNPJ formatado. Usa a função `decide`, que já existe e é pura. A frase de segurança passa a ser vista na demo, não só lida.
2. **Motivo da rota no turno.** Uma etiqueta ao lado de cada resposta com o motivo que o registro já grava: "havia CPF na mensagem", "pedido curto e direto", "nenhum dos dois".
3. **Os 22 evals como teste do roteador.** Um teste parametrizado sobre `decide`, lendo `evals/casos.jsonl`. Fecha a exigência dos 20 casos e dá o indicador de qualidade "% de rotas esperadas".

Ideias descartadas, com o motivo:

- **Senioridade por pessoa.** Reabre os perfis fixos do PRD.
- **Detectar CPF sem pontuação ou outros dados sensíveis.** Muda a garantia e a frase de segurança, que o PRD fechou.
- **Tela com simulador do ponto de empate.** O PRD diz que o ponto de empate aparece na apresentação e não é tela de nenhum perfil.

## 6. Indicadores sugeridos

Sugestão para a seção 4 do README. As metas são decisão do autor.

| Tipo | Indicador | Baseline | Medido |
|---|---|---|---|
| Resultado | Custo do conjunto de perguntas | US$ 0,492972, tudo no forte | US$ 0,188126 pelo switch |
| Resultado | Uso por pessoa que empata com a licença | Licença de US$ 20 a 30 | 1.054.137 a 1.581.205 tokens no mês, na rota forte |
| Qualidade | Rotas esperadas nos 22 casos de eval | A definir | A medir |
| Proteção | Casos com CPF ou CNPJ formatado que saíram para modelo de fora | Nenhum aceito | A medir nos evals |
| Operação | Tokens por turno | A definir | 827 em média |

## 7. Ordem sugerida até a banca

| Data | O que fechar |
|---|---|
| 02 a 04/12 | Backend que a interface exige: entrada, histórico do setor, anexo, campos de rota e tokens. Chat em React funcionando com as três rotas |
| 05 a 08/12 | `README.md`, `.env.example`, `CHANGELOG.md`, `evals/casos.jsonl` e o teste dos 22 casos. Prévia da rota e etiqueta de motivo, se o chat estiver estável |
| 09/12 | Corte da fila, como o PRD define. Nada novo entra depois |
| 10 a 11/12 | Números iguais em todos os documentos, "Como rodar" testado do zero, plano B da demo gravado |
| 12/12 | Tag `v1.0` |
| 13 a 14/12 | Ensaio no tempo que a coordenação confirmar |

## 8. Decisões que são do autor

1. O React cobre só o chat, ou também as páginas de uso e de registro?
2. Qual divisão de tempo vale na banca: a do PRD ou a do material do curso?
3. O PRD recebe a atualização das frases "ainda não construído" e "nenhum número foi medido ainda"? Alterar o PRD passa pela skill `tlc-prd`.
