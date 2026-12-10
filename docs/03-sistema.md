# 03 · Sistema funcionando

Chat corporativo com switch. Autor: Yang Oliveira. Versão de 10/12/2026.

O sistema é este repositório. Ele sobe com `docker compose up --build`, e o [README](../README.md) diz o que preencher no `.env`, o endereço e os e-mails do elenco. A demonstração roda na máquina do autor, com os modelos de verdade.

## O que roda

| Serviço | Papel | Porta |
| --- | --- | --- |
| `switch` | FastAPI: entrada com senha, rota de cada pergunta, limite, registro, custo, API e a interface em React | 8000 |
| `litellm` | Gateway dos três modelos | 4000 |
| `ollama` | O `qwen2.5:7b` da rota de número, na GPU da máquina | 11434 |
| `ollama-pull` | Baixa e carrega o modelo local na primeira subida e sai | nenhuma |

O banco é um SQLite em `data/switch.db`, fora do git. Ele guarda pessoas, sessões, conversas e turnos, tetos, limites, bônus e o registro de eventos. O registro não tem coluna de texto.

## O que cada perfil faz na tela

O menu fica à esquerda, em grupos. Um grupo com mais de uma tela abre em abas. O menu recolhe e muda de largura, e cada tela tem um (i) que diz para que ela serve.

| Perfil | Menu |
| --- | --- |
| Colaborador | Início, com o próprio limite, os turnos por rota e o "Como funciona"; Chat, com conversas separadas, anexo em PDF de texto, rota, motivo, tokens e custo em cada turno, e a barra do limite; Uso, com as abas Resumo e Registros, só dele; Catálogo, com Skills e MCP corporativos, marcados "Em breve" |
| Gestor de setor | O mesmo do colaborador, mais o grupo Equipe, com as abas Conversas (a lista da equipe com busca e as conversas de cada pessoa, só leitura) e Limites (limite por pessoa e bônus da reserva). Uso e Registros mostram o setor |
| Administrador | Indicadores, com as abas Painel e Simulador; Uso, com Resumo e Registros da empresa; Configurações, com Usuários (criar e desativar), Limites (teto de cada setor) e Modelos (só leitura); Como funciona; Catálogo. Não pergunta e não lê conversa |

Na demonstração, o atalho "Trocar de pessoa" passa de uma pessoa do elenco a outra sem digitar a senha de novo (`SWITCH_DEMO=1`).

## Como se sabe que funciona

- A suíte do `pytest` roda sem modelo nenhum: o gateway é um dublê e o banco é temporário. Ela cobre as três rotas, o limite e o bloqueio, o teto, os bônus, o registro, o custo em dólar e em real, os indicadores, o relatório de impacto e o README. O GitHub roda a suíte a cada envio ao `main`.
- `npm run typecheck` e `npm run build`, em `web/`, conferem a interface.
- O uso de preparação de 09/12/2026 foi feito pela tela, com os modelos de verdade, e as telas de uso e de registro bateram entre si pessoa a pessoa. Os números estão no [contrato de sucesso](02-contrato-de-sucesso.md).
- As duas passagens do conjunto de 30/11/2026 estão em [medicoes/](../medicoes/).

## Integração

O switch fala com os modelos só pelo LiteLLM, no formato da OpenAI. A API de chat em `/v1/chat/completions` aceita um cliente de fora com a chave `SWITCH_API_KEY`. Conectar o produto à conta corporativa (SSO) ou a outros sistemas da empresa é trabalho do time de TI da empresa, fora deste repositório.

## O que não foi verificado

Firefox, WebKit e leitor de tela. As telas foram usadas no Chromium.
