# README visual

**Approved**: 2026-12-15 - user: "sim, aprovo o plano com a AD-112 executar em nova sessao"
**Settled mid-build:** none
**Review:** 2026-12-15 - subagente novo, aprovado com ressalvas (`review.md`)
**Fix pass:** 2026-12-15 - o achado importante e quatro nits corrigidos; um nit fica (`review.md`)

## Problem

Quem abre o repositório no GitHub vê um README de 166 linhas só de texto e tabela: a primeira tela traz a frase do produto com preço e câmbio, e o único desenho é um bloco de texto em "Como funciona". O diagrama que existe (`docs/diagramas/jornada-da-mensagem.html`) é HTML, e o GitHub mostra o código dele, não o desenho. A pasta `docs/` tem 16 arquivos sem ordem: as seis entregas da banca, o material de apoio e dois documentos do processo (o Checklist e a análise do PRD de 02/12) aparecem misturados. A descrição do repositório está sem acento e sem tópicos. O autor pergunta: "essa home esta boa mesmo?", "tem muito doc que talvez nao deveria estar ali?" e "senti falta de um diagrama, algo visual". Quem paga é o avaliador, que precisa ler muito texto para ver o que o produto é e onde está cada entrega.

Quando isto sair, quem abre o repositório vê, logo abaixo da frase do produto, a tela de Indicadores e o desenho da arquitetura; em "Como funciona", o desenho da decisão de rota e a tela do chat; e um índice da `docs/` que diz o que é entrega, o que é apoio e o que é processo.

## Shape

Reaproveita o README, as nove seções e os testes que já o conferem, os dados de exemplo da porta 8001 (`switch/exemplo.py`) e a skill `diagram-design`; nada do produto muda. As regras novas são de documento (toda imagem citada existe; o índice cobre todo arquivo de `docs/`) e moram em `tests/test_readme.py`, que o `python -m pytest` alcança.

1. `diagram-design` (exists) desenha dois diagramas e exporta cada um em SVG para `docs/diagramas/` (new): `arquitetura.svg` e `rotas.svg`
2. `switch` em modo exemplo (exists), numa instância local de teste, serve as telas; o Playwright (exists) tira duas capturas PNG para `docs/imagens/` (new): indicadores e chat
3. `README.md` (exists) passa a mostrar a captura de indicadores e `arquitetura.svg` logo abaixo da primeira frase, e `rotas.svg` e a captura do chat em "Como funciona"
4. `docs/03-sistema.md` (exists) mostra os dois SVGs
5. `docs/README.md` (new) é o índice da pasta, em três grupos
6. `tests/test_readme.py` (exists) confere que toda imagem citada existe e que o índice cobre a pasta
7. out: o GitHub mostra o README com as imagens; `gh repo edit` troca a descrição e os tópicos

```mermaid
flowchart LR
    D["1. diagram-design (exists)"] --> S["docs/diagramas (new)"]
    E["2. switch em modo exemplo + Playwright (exists)"] --> P["docs/imagens (new)"]
    S --> R["3. README.md (exists)"]
    P --> R
    S --> T["4. docs/03-sistema.md (exists)"]
    I["5. docs/README.md (new)"] --> X["6. tests/test_readme.py (exists)"]
    R --> X
    R --> G["7. GitHub, gh repo edit (exists)"]
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | nada |
| stored data | nada - as capturas usam um banco de exemplo de teste no scratchpad, fora do git |
| readers | quem lê o README e a `docs/` no GitHub; os testes que leem o README (`test_readme.py`, `test_casos.py`, `test_checklist_aulao.py`, `test_entregas.py`, `test_docs_tag.py`) continuam passando sem mudança |

Data: none - só documento e imagem.

## Surface

None - nothing consumed outside.

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| Imagens no git | `docs/imagens/*.png` e `docs/diagramas/*.svg`, citadas por caminho relativo no README | Imagem hospedada fora (anexo de issue, serviço de imagem): sai da governança do repositório e some se o anexo for apagado |

- Nothing else in this change is hard to reverse

## Criteria

### S1: a primeira tela mostra o produto (P1)

Quem abre o repositório vê a tela de Indicadores e a arquitetura logo abaixo da primeira frase.

**Acceptance Criteria**

1. The README SHALL keep the first line of "Em uma frase" and its nine sections in order, so the existing tests in `tests/test_readme.py` pass unchanged
2. WHEN someone opens the README THEN it SHALL show, right after the first sentence and the tests badge, the Indicadores capture (`docs/imagens/`, file `indicadores`, PNG) and `docs/diagramas/arquitetura.svg`, before the paragraph about fictitious data and exchange rate
3. The architecture diagram `docs/diagramas/arquitetura.svg` SHALL draw navegador -> switch (FastAPI, :8000) -> LiteLLM (:4000) -> Ollama (rota de número) and Gemini (rotas simples e forte), with SQLite next to the switch, and be readable on GitHub's light and dark themes (its own opaque background)
4. The Indicadores capture SHALL be the "Indicadores" screen of the example product, light theme, 1440 px wide, with the "Dados de exemplo" banner visible
5. The README SHALL give each image alt text in pt-BR alt text saying what it shows
6. IF the README cites an image path that does not exist THEN `tests/test_readme.py` SHALL fail
   - the Indicadores capture present → passes; its path misspelled in the README (file `indicador`) → fails naming the path

### S2: "Como funciona" mostra a rota e o chat (P1)

"Como funciona" mostra como a rota é decidida e o chat em uso.

**Acceptance Criteria**

7. The route diagram `docs/diagramas/rotas.svg` SHALL draw the decision in the order of `switch/router.py`: CPF ou CNPJ formatado na mensagem, no anexo ou num turno anterior → número (máquina, não gasta limite); até 200 caracteres, sem anexo e sem palavra de trabalho pesado → simples (não gasta limite); o resto → forte (gasta o limite)
8. WHEN someone reads "Como funciona" THEN the README SHALL show `rotas.svg` above the routes table and the chat capture (`docs/imagens/`, file `chat`, PNG) below it; the text block of the architecture stays
9. The chat capture SHALL be the chat screen of the example product with one conversation open, light theme, 1440 px wide, read as a person of the Financeiro sector
10. The document `docs/03-sistema.md` SHALL show `arquitetura.svg` and `rotas.svg`

### S3: a pasta docs tem índice (P2)

Quem entra em `docs/` sabe o que é entrega, apoio e processo.

**Acceptance Criteria**

11. The index `docs/README.md` SHALL list every file of `docs/` (except itself) in exactly one of three groups: "Entrega da banca" (01 a 06 e o `06-case.pdf`), "Apoio" (business case, glossário, pesquisas, proposta, visão da plataforma, diagramas) and "Processo" (Checklist, análise do PRD), each with one line on what it is
12. IF a file is added to `docs/` without a line in `docs/README.md` THEN `tests/test_readme.py` SHALL fail naming the file
13. The README "Equipe" section SHALL link `docs/README.md` and say in one sentence that `.specs/` holds the plans and decisions of each round and `.claude/` the development harness, not part of the product
14. The change SHALL NOT move or remove any file of `docs/`

### S4: a página do repositório (P2)

15. WHEN the author approves the push THEN the repository description SHALL be "Chat corporativo pago por uso que manda cada pergunta para o modelo mais barato que a resolve, com limite por pessoa e CPF/CNPJ respondido na máquina." and the topics `litellm`, `ollama`, `fastapi`, `react`, `antd`, `llm-routing`

## Out of scope

| Excluded | Why |
| --- | --- |
| Mudar a primeira frase ou as seções do README | Os testes e o checklist do aulão exigem a frase e as nove seções; o autor escolheu manter |
| Mover o Checklist e a análise do PRD para `.specs/` | O autor escolheu ficar com índice; mover quebra links e testes antes da banca |
| Tirar `.claude/` ou `.specs/` do git | O `CLAUDE.md` depende da `.claude/`; a `.specs/` mostra o método |
| Converter `jornada-da-mensagem.html` | Continua como está; o índice diz que abre no navegador |
| Captura da tela de Uso ou do tema escuro | O autor escolheu Indicadores e chat, no claro |
| Mudar o produto | Só documento |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Topo do README | frase atual, depois a captura de Indicadores e o diagrama; a nota de dados fictícios e câmbio desce para baixo das imagens | autor: "Frase atual, depois imagens (Recomendado)" | y |
| Telas capturadas | Indicadores e chat, dados de exemplo da porta 8001, tema claro | autor: "Indicadores e chat (Recomendado)" | y |
| Documentos do processo | ficam em `docs/`, com índice | autor: "Ficam, com índice (Recomendado)" | y |
| Descrição do repositório | frase do produto e seis tópicos | autor: "Frase do produto (Recomendado)" | y |
| Imagens do README no git | as capturas do README são documento, não saída de teste do Playwright: entram no git em `docs/imagens/`; a regra do `CLAUDE.md` contra saída do Playwright no git continua valendo para teste | AD-112, aprovada com o plano | y |
| Onde as capturas são tiradas | numa instância local do exemplo, com banco e senha de teste no scratchpad, igual à usada no item 160; as portas 8000 e 8001 não são tocadas | a senha do autor não passa pela conversa; o banco de exemplo é gerado da mesma semente | n |
| Ferramenta do diagrama | `diagram-design`, exportado em SVG com fundo próprio | instalada no repositório; a `archify` da pasta de modelos só gera HTML, que o GitHub não mostra | n |
| Texto novo | `docs-writer` para o índice e `humanizer` como último passo nas frases do README | tabela de skills do `CLAUDE.md` | n |

**Open questions:** none - all resolved or logged above.

## Differences from the source

None - the product matches the source

## Sources

- `.specs/features/readme-visual/request.md` - binding - o pedido e as escolhas do autor
- `tests/test_readme.py` - binding - a primeira frase e as nove seções
- `switch/router.py` - binding - a ordem da decisão de rota que `rotas.svg` desenha
