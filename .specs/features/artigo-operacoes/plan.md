# O artigo de "Operações" nas frases do front

**Approved**: 2026-12-13 - user: "aprovado, pode seguir com o build"
**Settled mid-build:** três testes existentes a mais conferem o formato exato (pelas constantes `FORMATO` e `SETOR_KEYS`); autor: "Acrescentar as chaves (Recommended)" (critério 10)
**Review:** sent at 2fcde96
**Fix pass:** done - no changes needed. A revisão deu pronto, sem achado que peça correção. O1 (o popconfirm de desativar diz "o limite volta para a reserva" também para quem não tem limite, `frase()` em `web/src/pages/Pessoas.tsx`, anterior a esta rodada) e O2 (`_sem_artigo` só reconhece nome terminado em "ões") são decisão de produto: ficam para o autor, registrados no item 115 do STATE

Pedido em `request.md`, como veio. O `main` está em `abad2f2`.

## Problem

O `switch` já escreve "de Operações", "em Operações" e "a Operações" nas frases que monta (`_sem_artigo`, `_do`, `_no`, `_ao` em `switch/mudanca.py:49-66`), e "do Jurídico", "no Jurídico" nos outros setores. O front monta nove frases com "do/no {setor}" fixos e não tem essa regra. Para quem é de Operações, a tela diz "reserva do Operações", "está no Operações", "O gestor do Operações define o limite." e, no Início do gestor, "Reserva do Operações". Quem paga é o administrador e o gestor de Operações, que leem português errado num aviso de confirmação, e a banca, que lê o erro na demo. Evidência: item 114 do STATE, contado só lendo o código; a busca larga desta rodada achou as mesmas nove e nenhuma outra (as outras frases com setor, "Turnos do setor X", "Registros do setor X" e "Teto de X", já estão certas para qualquer nome).

Quando isto sair: toda frase do front com o nome do setor usa a mesma preposição que a prévia do `switch` usa; para Operações, "de" e "em"; para os outros, "do" e "no", como hoje.

## Shape

Reusa `_do` e `_no` de `switch/mudanca.py`, sem copiar a regra. A regra que muda o texto mora na API, onde o `pytest` alcança: a resposta traz a preposição já com o nome do setor, e o front só a coloca na frase, porque não tem script de teste.

1. `GET /api/pessoas`, `POST /api/pessoas`, `PUT /api/pessoas/{email}` e `POST /api/pessoas/{email}/desativar` -> `switch.api` (exists) - chamam `present_pessoa`, como hoje
2. `switch.pessoas.present_pessoa` (exists) - acrescenta `setor_do` e `setor_no` a partir de `sector_name`, com `_do` e `_no` de `switch.mudanca` (exists); nulos sem setor (door 1)
3. `GET /api/inicio` do gestor -> `switch.inicio._setor` (exists) - acrescenta `nome_do` ao setor, com `_do` (door 2)
4. out: `web/src/pages/Pessoas.tsx` (exists) troca "do ${...setor}" por `${...setor_do}` e "no ${...setor}" por `${...setor_no}` nas oito frases; `web/src/pages/Inicio.tsx` (exists) troca "Reserva do ${setor.nome}" por "Reserva ${setor.nome_do}"; os tipos em `web/src/api.ts` (exists) ganham os campos

```mermaid
sequenceDiagram
    participant P as Pessoas.tsx / Inicio.tsx
    participant A as switch.api
    participant S as switch.pessoas.present_pessoa
    participant I as switch.inicio._setor
    participant M as switch.mudanca._do, _no
    P->>A: 1. GET/POST/PUT pessoas, GET inicio
    A->>S: 2. a linha da pessoa
    S->>M: o nome do setor
    M-->>S: "de Operações" / "do Jurídico"
    A->>I: 3. o setor do gestor
    I->>M: o nome do setor
    A-->>P: 4. setor_do, setor_no, nome_do
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | Nenhum termo muda de sentido. `setor` e `nome` continuam o nome puro |
| stored data | Nada a migrar: os campos saem do nome do setor que já é lido |
| readers | O modal e o aviso de desativar, o aviso de criar e o aviso de "Salvar" em "Usuários"; o título do bloco da reserva no Início do gestor. O `_pessoa` da sessão (`switch/api.py:997`, nome no topo) não monta frase com artigo e não muda |

```mermaid
erDiagram
    sectors ||--o{ users : "tem"
```

New: nothing - read only. One-way constraints: nenhuma no banco; os contratos estão nas doors 1 e 2 (AD-086).

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `GET /api/pessoas`, `POST /api/pessoas`, `PUT /api/pessoas/{email}`, `POST /api/pessoas/{email}/desativar` | igual a hoje | cada `<pessoa>` traz também `setor_do` e `setor_no` | como hoje (`401` sem sessão, `403` fora do administrador) | só o administrador, como hoje |
| `GET /api/inicio` | igual a hoje | `setor` (só do gestor) traz também `nome_do` | `200`, `401` sem sessão, `403` para o administrador, como hoje | colaborador e gestor, como hoje |

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Dois campos novos em `<pessoa>` (`present_pessoa`) | `"setor_do": "de Operações"`, `"setor_no": "em Operações"`; `"do Jurídico"`, `"no Jurídico"` nos outros; `null` e `null` quando `setor` é `null`. No front, `PessoaCadastro` em `web/src/api.ts` ganha `setor_do: string \| null; setor_no: string \| null` | (a) A API devolver cada aviso pronto: mais campos e mais lugares mudando, e a AD-083 rejeitou esse caminho para o aviso de "Salvar". (b) Uma função no front igual à `_do`: a regra fica onde nenhum teste alcança. (c) A preposição na lista `setores` de `GET /api/pessoas`, procurada pelo slug: o aviso de criar e o de desativar ficam dependentes da lista carregada, e também muda um teste existente. Resposta do autor: "Preposição pronta (Recommended)" |
| 2. Um campo novo no setor do Início | `"nome_do": "de Operações"` ao lado de `"nome"` em `SetorInicio` (`switch/inicio.py`, `web/src/api.ts`) | As mesmas (a) e (b) acima |

- Nothing else in this change is hard to reverse

## Criteria

### S1: As frases com o nome do setor usam a preposição do `switch` (P1)

O administrador que cria, muda de setor ou desativa alguém de Operações, e o gestor de Operações no Início, leem "de/em Operações"; nos outros setores o texto fica como hoje.

**Acceptance Criteria**

1. The system SHALL trazer em cada `<pessoa>` de `GET /api/pessoas`, `POST /api/pessoas`, `PUT /api/pessoas/{email}` e `POST /api/pessoas/{email}/desativar` os campos `setor_do` e `setor_no`, iguais a `_do(setor)` e `_no(setor)` de `switch/mudanca.py`
   - Operações → "de Operações", "em Operações" (caso forte); Jurídico → "do Jurídico", "no Jurídico"; Financeiro → "do Financeiro", "no Financeiro"
2. IF a pessoa não tem setor (administrador) THEN `setor_do` e `setor_no` SHALL vir `null`
3. WHEN o administrador muda alguém de Operações para o Jurídico THEN a resposta do `PUT` SHALL trazer `setor_do` "do Jurídico" e `setor_no` "no Jurídico" (o setor novo), e a pessoa de antes, na lista, `setor_do` "de Operações"
4. WHEN o gestor de Operações abre o Início THEN `setor.nome_do` SHALL ser "de Operações"; o gestor do Jurídico recebe "do Jurídico"
5. WHEN o administrador confirma "Desativar" para alguém de Operações com limite THEN o modal SHALL dizer "... e o limite volta para a reserva de Operações. ..." e o aviso "... tokens voltaram para a reserva de Operações."; sem limite, "Não havia limite, então a reserva de Operações não mudou."
6. WHEN o administrador cria alguém em Operações THEN o aviso SHALL terminar em "O gestor de Operações define o limite."
7. WHEN o administrador muda alguém de Operações para outro setor e salva THEN o aviso SHALL dizer "... está no {setor novo}, sem limite definido." e "... voltaram para a reserva de Operações." (com bônus de meses seguintes, "... também voltou para a reserva de Operações."; sem limite, "Não havia limite, então a reserva de Operações não mudou."); WHEN muda alguém para Operações THEN SHALL dizer "... está em Operações, sem limite definido."
8. WHEN o gestor de Operações abre o Início THEN o bloco da reserva SHALL ter o título "Reserva de Operações"; sem setor, "Reserva do setor", como hoje
9. The system SHALL manter, para os setores que não são Operações, exatamente o texto de hoje nas nove frases ("reserva do Jurídico", "está no Financeiro", "O gestor do Financeiro", "Reserva do Jurídico")
10. The system SHALL mudar só os testes existentes que conferem o formato exato, e só acrescentando as chaves novas: `test_cria_com_nome_e_email_normalizados` (`tests/test_pessoas.py:151`) ganha `"setor_do": "do Financeiro"` e `"setor_no": "no Financeiro"` no corpo esperado (resposta do autor: "Acrescentar as duas chaves (Recommended)"); a constante `FORMATO` (`tests/test_pessoas.py:27`, lida por `test_banco_novo_lista_as_oito_com_o_resumo` e `test_desativar_grava_zera_o_limite_apaga_as_sessoes_e_devolve`) ganha `setor_do` e `setor_no`, e `SETOR_KEYS` (`tests/test_inicio.py:357`, lida por `test_setor_reserve_matches_uso`) ganha `nome_do` (resposta do autor no build: "Acrescentar as chaves (Recommended)")
11. WHEN o administrador, no browser, muda alguém de Operações de setor e salva, desativa alguém de Operações, e o gestor de Operações abre o Início THEN a tela SHALL mostrar os textos dos critérios 5, 7 e 8, em 1440 e 390 px, claro e escuro

## Out of scope

| Excluded | Why |
| --- | --- |
| Outros nomes de setor sem artigo além dos terminados em "ões" | A regra é a de `_sem_artigo` (AD já em uso na prévia); mudá-la é decisão à parte |
| `_ao` no front | Nenhuma frase do front usa "ao {setor}" |
| Reconstruir as imagens do Compose | Pedido do autor: só com o sim dele, depois |
| O HTML da V1 em `switch/page.py` | Não monta frase com artigo de setor |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Caminho da regra | Preposição pronta na API (`setor_do`, `setor_no`, `nome_do`) | Pergunta ao autor, resposta "Preposição pronta (Recommended)" | y |
| Teste existente do corpo de criar | Acrescentar as duas chaves | Pergunta ao autor, resposta "Acrescentar as duas chaves (Recommended)" | y |
| Uma fatia só | S1 cobre API, testes e as duas telas | As nove frases dependem do mesmo campo; separar Início de Pessoas não dá outro resultado observável | n |

**Open questions:** none - all resolved or logged above.

## Differences from the source

None - the product matches the source (não há captura; a fonte é o texto da prévia do `switch`).

## Sources

- `.specs/features/artigo-operacoes/request.md` - binding - o pedido do autor
- `switch/mudanca.py:49-66` - binding - a regra de artigo que o front passa a seguir
- `.specs/STATE.md` item 114, AD-083, AD-084 - binding - as frases do aviso de "Salvar" e de quem não tem limite
