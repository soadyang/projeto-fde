# Chat corporativo com switch

[![Testes](https://github.com/soadyang/projeto-fde/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/soadyang/projeto-fde/actions/workflows/tests.yml)

Protótipo de um chat interno de IA pago por uso, para uma empresa fictícia de 200 colaboradores que hoje paga licenças individuais de US$ 20 a 30 por pessoa por mês. Cada pergunta passa por um switch que escolhe uma de três rotas, e a empresa vê, limita e confere o uso de cada pessoa e de cada setor.

É um trabalho de certificação, com empresa, pessoas e dados fictícios. O autor é Yang Oliveira.

## As três rotas

| Rota | Quando | Quem responde | Gasta o limite |
| --- | --- | --- | --- |
| Número | A mensagem, o anexo ou um turno anterior da conversa traz um CPF ou CNPJ formatado | `qwen2.5:7b`, na máquina, pelo Ollama | Não |
| Simples | Mensagem de até 200 caracteres, sem anexo e sem palavra de trabalho pesado (contrato, parecer, análise e outras) | `gemini-3.1-flash-lite`, pago por uso | Não |
| Forte | Todo o resto | `gemini-4-carbon`, pago por uso | Sim |

A regra está em [switch/router.py](switch/router.py). Cada turno mostra a rota, o motivo e os tokens.

A frase de segurança do produto é esta:

> Quando a pergunta, o anexo ou a conversa anterior trazem um CPF ou CNPJ formatado, a resposta é dada na máquina e o texto não sai da empresa. Fora desse caso não há garantia: a pergunta pode ser respondida por um modelo de fora, mesmo que traga outro dado sensível.

## O que foi medido

O mesmo conjunto de cerca de 20 perguntas fictícias ([data/conjunto_medicao.json](data/conjunto_medicao.json)) rodou duas vezes em 30/11/2026:

| Passagem | Custo |
| --- | --- |
| Tudo no modelo forte | US$ 0,492972 |
| Pelo switch | US$ 0,188126 |

O ponto de empate com a licença ficou entre 1.054.137 e 1.581.205 tokens por pessoa no mês, com o uso todo na rota forte.

Esses números têm limites, e o [PRD](.prd/chat-corporativo-com-switch.md) os lista. A licença é preço de tabela. O conjunto não passou por um PDF longo. O custo da máquina não entra, porque a demonstração roda no computador do autor. A empresa é fictícia, então o projeto não afirma que ela economiza.

## Estado

O back-end está pronto e testado: as três rotas, o limite por pessoa e o teto por setor, os bônus do mês, a página de uso, o registro e a medição das duas passagens.

A interface está sendo refeita em React com Ant Design, numa pasta própria que consome a API do switch. Até ela cobrir o que as páginas antigas mostram, `/uso` e `/registros` continuam servidas pelo próprio switch.

## Arquitetura

```
pergunta ──> switch (FastAPI, :8000) ──> LiteLLM (:4000) ──> Ollama (:11434)   rota de número
                 │                            └──────────> Gemini             rotas simples e forte
                 └── SQLite (data/switch.db): uso, limites, bônus e registro
```

O switch decide a rota, confere o limite antes de chamar o modelo, grava o turno e calcula o custo. O LiteLLM é o gateway dos três modelos ([litellm/config.yaml](litellm/config.yaml)). O texto da conversa não entra no registro.

## Como rodar

Precisa de Docker com Compose e de uma GPU NVIDIA visível para o Docker, porque o serviço do Ollama pede `gpus: all`. A rota de número baixa o `qwen2.5:7b` na primeira subida.

```bash
cp .env.example .env    # preencha os três valores
docker compose up --build
```

As variáveis do `.env`:

| Variável | Para que serve |
| --- | --- |
| `SWITCH_API_KEY` | Chave que o cliente manda ao switch no cabeçalho `Authorization: Bearer` |
| `LITELLM_API_KEY` | Chave entre o switch e o LiteLLM |
| `GEMINI_API_KEY` | Chave do provedor das rotas simples e forte |

Com tudo no ar, o switch responde em `http://localhost:8000`. A API de chat segue o formato da OpenAI em `/v1/chat/completions` e pede, além da chave, o cabeçalho `X-OpenWebUI-User-Email` com o e-mail de uma pessoa do elenco. O uso fica em `/api/uso` e o registro em `/api/registros`.

As rotas de uso e de registro ainda identificam a pessoa pelo parâmetro `user_email` e não pedem a chave. Isso é herança da primeira versão, que rodava atrás de um chat de terceiros, e serve só para a demonstração na máquina local. A entrada com e-mail e senha chega com a interface nova.

## Testes

```bash
pip install -e ".[dev]"
python -m pytest
```

Os testes não chamam modelo nenhum: o gateway é trocado por um dublê e o banco é um SQLite temporário.

## Medição

Com o Compose no ar e a chave do provedor no nível pago, rode da raiz do repositório, apontando para a porta que o LiteLLM publica:

```bash
export LITELLM_BASE_URL=http://localhost:4000
export LITELLM_API_KEY=...    # o mesmo valor do .env
python -m switch.medicao
```

O comando roda o conjunto nas duas passagens e grava o relatório em `medicoes/`. Os relatórios de 29/11 e 30/11/2026 estão versionados ali, como evidência dos números.

## Estrutura

```
switch/        o pacote: rotas, limite, uso, registro, preço, medição e API
tests/         a suíte do pytest
litellm/       configuração do gateway
data/          o conjunto de medição (o banco SQLite fica fora do git)
docs/          business case, pacote documental, pesquisa de modelo e diagramas
.prd/          o PRD, que define o que o produto é
.specs/        decisões tomadas no caminho (STATE.md)
.claude/       skills, subagentes e regras usados no desenvolvimento com Claude Code
```

## Documentos

- [PRD](.prd/chat-corporativo-com-switch.md): o problema, o recorte e a regra de corte.
- [Decisões](.specs/STATE.md): cada decisão tomada no caminho, com o motivo e a data.
- [Jornada de uma mensagem](docs/diagramas/jornada-da-mensagem.html): o diagrama do caminho de uma pergunta.
- [Pesquisa do modelo pago](docs/pesquisa-modelo-pago.md): como o modelo da rota forte foi escolhido.
- [DESIGN.md](DESIGN.md): a identidade visual (cores, fontes, formas) e o critério que decide quando uma tela está pronta.
- [CLAUDE.md](CLAUDE.md): as regras que o assistente de código segue neste repositório.
