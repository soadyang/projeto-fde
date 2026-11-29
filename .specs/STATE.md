# Project state

## Decisions

| ID | Decision | Rationale | Status | Date |
| --- | --- | --- | --- | --- |
| AD-001 | Anexo que não é PDF de texto é recusado no envio com a mensagem "Só aceito PDF de texto. Este arquivo não pôde ser lido." e gravado no registro como "anexo recusado" (quem, setor, quando, sem conteúdo) | Fecha a Pergunta Aberta #3 do PRD; barra o arquivo antes de virar turno ou sair da máquina e mantém o registro alinhado ao PRD (guardar também o que não virou resposta) | active | 2026-11-29 |
| AD-002 | Rota forte usa Gemini (`gemini/gemini-4-carbon`, variável `GEMINI_API_KEY`) com tabela oficial de US$ 4 / US$ 20 por MTok a partir de 01/12/2026 | Escolhido pelo usuário a partir de `docs/pesquisa-modelo-pago.md`; mesma chave cobre eventual reserva barata (`gemini/gemini-3.1-flash-lite`) se 04/12 reprovar a rota simples na máquina | active | 2026-11-29 |
| AD-003 | A demo do Núcleo roda na máquina local (RTX 4050 + 23,3 GB RAM) via Docker Compose, com Ollama rodando `qwen2.5:7b` para a rota de número e a rota simples | Escolhido pelo usuário em vez da VPS Hostinger (2 vCPUs / 8 GB RAM sem GPU); mantém alinhamento com `AGENTS.md`, garante resposta em segundos na banca e melhor qualidade em português para o julgamento de 04/12 | active | 2026-11-29 |
| AD-004 | Preferências de fluxo do usuário: (1) toda pergunta traz sempre uma resposta recomendada com motivo; (2) sempre avisar antes de abrir um novo plano (`plan.md`) para usar nova sessão com modelo forte, deixando o build para outro modelo; (3) consultar também o MCP de skills do TLC (`user-agent-skills`) quando pertinente | Definido pelo usuário em 29/11/2026 para valer em todas as sessões seguintes do projeto | active | 2026-11-29 |
| AD-005 | A chave entre o Open WebUI e o switch é a variável `SWITCH_API_KEY` (Bearer). O compose repassa a mesma variável para `OPENAI_API_KEY` e `EXTERNAL_DOCUMENT_LOADER_API_KEY`. A variável `LITELLM_API_KEY` autentica só o switch no LiteLLM. O valor não entra no repositório | Uma chave interna da demo, separada da chave do provedor (`GEMINI_API_KEY`) | active | 2026-11-29 |
