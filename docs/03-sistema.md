# 03 · Sistema funcionando

Chat corporativo com switch. Autor: Yang Oliveira. Versão de 10/12/2026.

O sistema é este repositório. Ele sobe com `docker compose up --build`, e o [README](../README.md) diz o que preencher no `.env`, o endereço e os e-mails do elenco. A demonstração roda na máquina do autor, com os modelos de verdade.

O mesmo Compose sobe um segundo endereço, o produto de exemplo, com 40 pessoas fictícias e 24 meses de uso gerados por programa. Ele mostra as telas cheias, com as séries no tempo e o ranking, e não aceita escrita. Todo número dele é fictício. O produto da demonstração mostra só o que foi medido, e nenhum número do exemplo entra no relatório de impacto, no contrato de sucesso nem no case.

## O que roda

![Arquitetura: o navegador fala com o switch, que grava no SQLite e chama o LiteLLM; o LiteLLM manda a rota de número ao Ollama, na máquina, e as rotas simples e forte ao Gemini, fora da empresa](diagramas/arquitetura.svg)

| Serviço | Papel | Porta |
| --- | --- | --- |
| `switch` | FastAPI: entrada com senha, rota de cada pergunta, limite, registro, custo, API e a interface em React | 8000 |
| `litellm` | Gateway dos três modelos | 4000 |
| `ollama` | O `qwen2.5:7b` da rota de número, na GPU da máquina | 11434 |
| `ollama-pull` | Baixa e carrega o modelo local na primeira subida e sai | nenhuma |
| `switch-exemplo` | A mesma imagem do `switch` com `SWITCH_EXEMPLO=1`, sobre o banco de exemplo no volume `exemplo` do Docker. Não monta `./data`, não recebe a chave do gateway e recusa toda gravação | 8001 |

O banco é um SQLite em `data/switch.db`, fora do git. Ele guarda pessoas, sessões, conversas e turnos, tetos, limites, bônus e o registro de eventos. A imagem que uma pessoa envia para o avatar fica fora do banco, em `data/avatares/`, também fora do git. O registro não tem coluna de texto. As trocas de pessoa pelo atalho ficam numa tabela à parte, também sem texto. O banco de exemplo leva uma marca própria: o switch medido recusa subir sobre ele, e o de exemplo recusa subir sobre um banco que não a tem.

## Tecnologias e por quê

![Decisão de rota: CPF ou CNPJ formatado na mensagem, no anexo ou num turno anterior vai para a rota de número; senão, pergunta de até 200 caracteres, sem anexo e sem palavra de trabalho pesado vai para a simples; o resto vai para a forte, a única que gasta o limite](diagramas/rotas.svg)

| Peça | Tecnologia | Por quê |
| --- | --- | --- |
| Regras e API | Python 3.12, FastAPI e Uvicorn, no pacote `switch` | O switch é o dono da rota, do limite, do uso e do registro. Toda regra que muda resultado está em Python, onde o `pytest` testa sem chamar modelo nenhum. O pacote existe desde a primeira versão, com testes, e cresceu com a interface nova: a entrada com senha, as conversas, o cadastro, os indicadores e o produto de exemplo entraram nele, cada um com teste |
| Decisão de rota | Regra fixa em [switch/router.py](../switch/router.py): expressão regular para CPF e CNPJ formatados, tamanho da pergunta, presença de anexo e lista de palavras | A rota sai antes de o texto deixar a máquina e sem consultar outro modelo. A mesma pergunta cai sempre na mesma rota, o motivo cabe numa frase e o teste confere cada caso |
| Banco | SQLite, um arquivo em `data/switch.db` | A demonstração roda numa máquina só, então um arquivo basta e não há servidor de banco a manter. Os testes usam um SQLite temporário |
| Gateway | LiteLLM, com os nomes `local-qwen`, `cheap-gemini` e `strong-gemini` em [litellm/config.yaml](../litellm/config.yaml) | O switch conversa com os três modelos num só formato, o da OpenAI, e nunca fala direto com o provedor. Trocar o modelo por trás de um nome é mexer na configuração do gateway e na tabela de preço do switch ([switch/pricing.py](../switch/pricing.py)). A chave `LITELLM_API_KEY` só autentica o switch no gateway |
| Rota de número | Ollama com `qwen2.5:7b`, na GPU da máquina | Pela frase de segurança, pergunta com CPF ou CNPJ formatado não sai da máquina. Foi escolhida a máquina local, e não um servidor alugado sem GPU, porque responde em segundos e escreve melhor em português. `OLLAMA_KEEP_ALIVE=-1` deixa o modelo na memória, e a rota não paga a carga de novo depois de um tempo parada |
| Rota forte | `gemini-4-carbon`, US$ 4 de entrada e US$ 20 de saída por milhão de tokens, desde 01/12/2026 | Escolhido pelo autor a partir da [pesquisa do modelo pago](pesquisa-modelo-pago.md). A mesma chave serve à rota simples |
| Rota simples | `gemini-3.1-flash-lite`, US$ 0,25 de entrada e US$ 1,50 de saída por milhão de tokens | No julgamento de 29/11/2026, mantido em 30/11, a resposta dada na máquina errou o conteúdo ([medicoes/20261129T204522561359.md](../medicoes/20261129T204522561359.md)), e a rota simples passou para um modelo barato de fora. Ela não gasta o limite |
| Interface | React 19, TypeScript e Vite, com `antd` 6, `@ant-design/icons`, `@ant-design/charts` e `motion` | O chat anterior dependia de um produto de terceiros, que saiu do projeto, e a interface foi refeita aqui. Os componentes vêm do `antd`, que tem tradução para o português do Brasil. Os gráficos de uso e de indicadores usam `@ant-design/charts`, com o mesmo tema. `motion` anima só o que o `antd` não anima e respeita quem pede menos movimento no sistema |
| Empacotamento | [Dockerfile](../Dockerfile) em dois estágios e Docker Compose | O Node compila a interface e a imagem Python a serve, junto com a API. Um só `docker compose up --build` sobe tudo na máquina local, sem hospedagem de fora, e a mesma imagem serve o produto de exemplo |

As decisões de produto que sustentam a tabela, como os três modelos, a rota simples fora da máquina e a interface refeita aqui, estão no [registro de decisão](glossario-e-decisoes.md#registro-de-decisão).

## O que cada perfil faz na tela

O menu fica à esquerda, em grupos. Um grupo com mais de uma tela abre em abas. O menu recolhe e muda de largura, e cada tela tem um (i) que diz para que ela serve.

| Perfil | Menu |
| --- | --- |
| Colaborador | Início, com o próprio limite, os turnos por rota e o "Como funciona"; Chat, com conversas separadas, anexo em PDF de texto, rota, motivo, tokens e custo em cada turno, e a barra do limite; Uso, com as abas Resumo (com o uso no tempo por dia, semana, mês ou ano), Registros (com os eventos por dia) e Ranking, só dele; e o grupo "Para onde o produto cresce", com as cinco vitrines |
| Gestor de setor | O mesmo do colaborador, mais o grupo Equipe, com as abas Conversas (a lista da equipe com busca e as conversas que nasceram no setor, escritas por colaborador, só leitura; quem saiu do setor ou mudou de perfil aparece com a situação ao lado do nome) e Limites (limite por pessoa e bônus da reserva). Uso, Registros e Ranking mostram o setor |
| Administrador | Indicadores, com as abas Painel (com o custo por pessoa e as pessoas ativas no tempo) e Simulador; Uso, com Resumo, Registros e Ranking da empresa; Configurações, com Usuários (criar, editar nome, cargo, setor e perfil, remover a imagem do avatar, desativar), Limites (teto de cada setor) e Modelos (só leitura, com "Trocar modelo" e "Modelo por pessoa" marcados "Em breve"); Como funciona; o grupo "Para onde o produto cresce". Não pergunta e não lê conversa |

Cada pessoa aparece com um avatar desenhado e, quando tem, com o cargo. Todo perfil abre "Meu perfil" pelo cartão do menu ou pelo avatar do cabeçalho e escolhe a cor do próprio avatar: amarelo, laranja, âmbar, ardósia ou preto. Em Usuários, quem ainda não entrou com e-mail e senha leva a marca "primeiro acesso pendente".

No lugar do desenho, a pessoa pode enviar em "Meu perfil" uma imagem PNG, JPEG ou WebP de até 1 MB. O switch confere o tipo pelo conteúdo do arquivo e grava em `data/avatares/`, com o nome feito só do número da pessoa. Só quem tem sessão no produto vê a imagem. O administrador remove a imagem de alguém, mas não envia por ninguém, e quem entrou pelo atalho "Trocar de pessoa" não mexe na imagem de quem está vendo.

Em "Editar pessoa", o administrador muda o setor e o perfil, e o painel mostra antes de salvar o que acontece: o limite e o bônus do mês voltam para a reserva do setor de origem, a pessoa chega sem limite, os turnos do mês ficam no custo de onde foram feitos, e quem lê as conversas dela. Cada setor tem um gestor ativo por vez, e o último administrador ativo não muda de perfil. Um setor sem gestor aparece num aviso no topo de Usuários. Depois da mudança, a pessoa lê as conversas antigas sem perguntar nelas, e o gestor do setor de origem continua lendo as que ela escreveu lá como colaboradora.

A demonstração começa pela entrada do administrador. Só ele vê o atalho "Trocar de pessoa" (`SWITCH_DEMO=1`), que passa a outra pessoa do elenco sem digitar a senha de novo. Enquanto ele vê outra pessoa, uma faixa diz quem entrou e oferece "Voltar para" ele. Cada troca fica no registro como "troca de pessoa", com quem entrou, quem passou a ser visto e quando, e só o administrador a vê. A troca não conta como uso.

Na entrada, "Primeiro acesso", "Lembrar-me", "Esqueci a senha", "Entrar com SSO" e "Entrar com Google" são vitrine: aparecem e não conectam a nada. "Esqueci a senha" mostra "Verifique seu e-mail", mas nenhum e-mail sai.

No fim do menu, para os três perfis e nos dois produtos, o grupo "Para onde o produto cresce" tem cinco vitrines com dados de exemplo: "API do switch", "Assistentes por setor", "Skills e MCP", "Canais" e "Gestão da plataforma". Cada uma traz a etiqueta "Dados de exemplo" e a frase "O chat ainda não usa nada desta tela. Nada aqui é gravado e nada sai da máquina." Nenhuma chama a API do switch, guarda algo no navegador ou mostra valor de segredo. Em "Skills e MCP" o administrador abre o cadastro de skill e de servidor, e o item salvo some quando a página é recarregada.

No produto de exemplo, uma faixa "Dados de exemplo" fica no topo de toda tela, a pergunta no chat fica desligada (a busca nas conversas responde), a troca de pessoa não entra no registro e o Simulador sai do menu, porque ele lê a medição e não o banco de exemplo. "Indicadores" mostra só o que sai do banco de exemplo, sem linha de base nem meta.

## Como se sabe que funciona

- A suíte do `pytest` roda sem modelo nenhum: o gateway é um dublê e o banco é temporário. Ela cobre as três rotas, o limite e o bloqueio, o teto, os bônus, o registro, o custo em dólar e em real, os indicadores, o relatório de impacto e o README. O GitHub roda a suíte a cada envio ao `main`.
- `npm run typecheck` e `npm run build`, em `web/`, conferem a interface.
- O uso de preparação de 09/12/2026 foi feito pela tela, com os modelos de verdade, e as telas de uso e de registro bateram entre si pessoa a pessoa. Os números estão no [contrato de sucesso](02-contrato-de-sucesso.md).
- As duas passagens do conjunto de 30/11/2026 estão em [medicoes/](../medicoes/).

## Integração

O switch fala com os modelos só pelo LiteLLM, no formato da OpenAI. A API de chat em `/v1/chat/completions` aceita um cliente de fora com a chave `SWITCH_API_KEY`. Conectar o produto à conta corporativa (SSO) ou a outros sistemas da empresa é trabalho do time de TI da empresa, fora deste repositório.

## O que não foi verificado

Firefox, WebKit e leitor de tela. As telas foram usadas no Chromium.
