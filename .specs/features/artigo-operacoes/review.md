# Review: o artigo de "Operações" nas frases do front

Revisão de `abad2f2..900674a` (S1 em `2fcde96`, linha `**Review:**` em `900674a`); a árvore estava limpa. Revisor: subagente novo (Opus 5.5), que não escreveu o código. Nenhum código foi alterado, nada foi commitado ou enviado, `data/switch.db`, `.env`, as portas 8000/8001 e os contêineres não foram tocados.

## Verdict

**Pronto, sem achado que peça correção.** O que o pedido e o plano pedem foi feito e está certo; ficam duas observações fora do escopo, para o autor decidir se viram outra rodada.

- A regra mora onde o `pytest` alcança: `present_pessoa` (`switch/pessoas.py:127-129`) e `_setor` (`switch/inicio.py:75`) chamam `_do` e `_no` de `switch/mudanca.py`, sem copiar a regra. O front só põe `setor_do`, `setor_no` e `nome_do` na frase.
- As nove frases trocadas são as nove do item 114 (8 em `web/src/pages/Pessoas.tsx`, 1 em `web/src/pages/Inicio.tsx`). Minha busca larga em `web/src` não achou outra frase com artigo antes do nome do setor: as demais ("Turnos do setor X", "Registros do setor X", "Teto de X", "X no mês", "Gestor · X") já servem para qualquer nome.
- Os critérios 1 a 11 passam: os da API pelos testes, os da tela no browser, nos quatro tamanhos e temas.
- Não havia captura: a pasta `captures/` não existe e o plano diz "não há captura; a fonte é o texto da prévia do `switch`". A tela foi conferida contra o texto dos critérios e contra a prévia que o próprio modal mostra.

## Como foi conferido

**Rodado:**

- `python -m pytest` na raiz, com `SWITCH_DB_PATH` num arquivo temporário: 1101 passed, 2 warnings, em 6 min 17 s.
- `npm run typecheck` e `npm run build` em `web/`: passam (só o aviso de chunk acima de 500 kB, que já existia).
- `validate_plan.py` no `plan.md`: 0 erros, 0 avisos.
- Mutação da regra em memória (sem tocar o arquivo): com `switch.mudanca._sem_artigo` trocado por "sempre falso", 7 dos 13 testes de `tests/test_artigo_setor.py` caem; com "sempre verdadeiro", 5 caem.
- Browser (Playwright MCP): `switch` real na 8052, banco descartável na pasta temporária da sessão, gateway inexistente, senha sintética. No banco descartável, o Financeiro foi renomeado para "Operações" por SQL (slug `financeiro` mantido), e a preparação foi pela API do próprio app nesse banco: teto de 100.000 para Operações (admin), limite de 20.000 para Ana e Bruno e de 5.000 para oito pessoas sintéticas `op1`..`op8` (gestora de Operações), e um bônus de 3.000 tokens em 2027-01 para `op1`. Nenhum stub foi preciso. O resto foi pela interface: clicar, escolher no `Select`, salvar e confirmar.
- Em cada um dos quatro (1440 claro, 1440 escuro, 390 escuro, 390 claro), como administrador: criar uma pessoa em Operações; abrir o "Desativar" de alguém de Operações com limite e confirmar; desativar a pessoa recém-criada (sem limite); mudar alguém de Operações com limite para o RH; mudar alguém do Jurídico para Operações; e de volta de Operações (sem limite) para o Jurídico. Depois, como a gestora de Operações, o Início nos quatro; como o gestor do Jurídico, o Início em 1440 claro.
- Servidor parado no fim; banco, cookies e capturas apagados.

**Só lido:** o diff inteiro, `switch/mudanca.py:49-66`, os chamadores de `present_pessoa` em `switch/api.py` (326, 627, 646, 672), `docs/06-case.md`, o item 114 e as AD-083, AD-084 e AD-086 do `STATE.md`, `references/review.md` do `tlc-spec-lean`.

**Sem verificar:** Firefox e WebKit, leitor de tela, o Compose. A ordem "teste antes do código, vendo falhar" não se confere pelo git: S1 é um commit só, com teste e código juntos.

## O que o browser mostrou

Os quatro tamanhos e temas deram o mesmo texto (só mudou o nome da pessoa):

| Ação | Texto na tela |
| --- | --- |
| Criar em Operações (crit. 6) | "Cadastro de Nova Claro Grande criado sem limite definido. O gestor de Operações define o limite." |
| Popconfirm de desativar, Operações (crit. 5) | "Teste Op2 não entra mais no chat, e o limite volta para a reserva de Operações. Os turnos continuam no registro e no custo do mês. Não há como reativar." |
| Desativar com limite (crit. 5) | "Teste Op2 não entra mais. 5.000 tokens voltaram para a reserva de Operações." |
| Desativar sem limite (crit. 5) | "Nova Claro Grande não entra mais. Não havia limite, então a reserva de Operações não mudou." |
| Mudar de Operações para o RH, com limite e bônus futuro (crit. 7) | "Teste Op1 agora está no RH, sem limite definido. 5.000 tokens voltaram para a reserva de Operações. O bônus de 3.000 tokens de meses seguintes também voltou para a reserva de Operações." |
| Mudar do Jurídico para Operações (crit. 7, 9) | "Carla Nunes agora está em Operações, sem limite definido. Não havia limite, então a reserva do Jurídico não mudou." |
| Mudar de Operações sem limite para o Jurídico (crit. 7) | "Carla Nunes agora está no Jurídico, sem limite definido. Não havia limite, então a reserva de Operações não mudou." |
| Início da gestora de Operações (crit. 8) | título "Reserva de Operações" (cartão amarelo no escuro, branco no claro) |
| Outros setores (crit. 9), 390 claro e 1440 claro | "O gestor do Jurídico define o limite."; "... a reserva do Jurídico ..."; Início do gestor do Jurídico: "Reserva do Jurídico" |

Em todos os casos o aviso usa a mesma preposição que a prévia do `switch` mostra no modal ("volta para a reserva de Operações", "chega a Operações", "não tinha limite definido em Operações").

## Cada regra e o teste dela

| Critério | Teste | Cai se a regra estiver errada? |
| --- | --- | --- |
| 1 (lista, criar, desativar) | `test_the_list_brings_de_and_em_for_operacoes`, `test_creating_in_operacoes_brings_de_operacoes`, `test_deactivating_someone_from_operacoes_brings_de_operacoes`, `test_present_pessoa_follows_the_switch_rule` | Sim: comparam o texto literal ("de Operações", "em Operações"); caem com `_sem_artigo` sempre falso. O de desativar só confere `setor_do`, não `setor_no` |
| 1 e 9 (outros setores) | `test_the_list_keeps_do_and_no_for_the_other_sectors`, os casos Financeiro e RH do parametrizado, `test_cria_com_nome_e_email_normalizados` | Sim: caem com `_sem_artigo` sempre verdadeiro |
| 2 (sem setor) | `test_without_a_sector_both_are_null`, `test_present_pessoa_without_sector_name_gives_null` | Sim, se viesse "do None" ou string vazia |
| 3 (o `PUT` traz o setor novo) | `test_moving_out_of_operacoes_brings_the_new_sector_and_the_list_had_the_old_one`, `test_moving_into_operacoes_brings_em_operacoes` | Sim: se o `PUT` devolvesse o setor antigo, o primeiro cairia ("de Operações" no lugar de "do Jurídico") |
| 4 (Início) | `test_the_gestor_of_operacoes_gets_nome_do_de_operacoes`, `test_the_gestor_of_juridico_gets_nome_do_do_juridico` | Sim, nos dois sentidos |
| 5 a 8 (as frases da tela) | nenhum teste: o `web/` não tem executor | Só o browser prova; conferido acima |
| 10 (testes existentes) | `FORMATO` e `test_cria_com_nome_e_email_normalizados` em `tests/test_pessoas.py`, `SETOR_KEYS` em `tests/test_inicio.py` | Mudaram só acrescentando as chaves novas, como o critério e a linha `**Settled mid-build:**` registram com a resposta do autor |

## O pedido, frase por frase

- "Salvar este pedido, como veio, no request.md": feito, em bloco de código, igual ao pedido.
- "busca mais larga": registrada no Problem do plano; a minha deu o mesmo resultado.
- "A regra tem de ficar onde o pytest alcança... campo novo na API... me perguntar com a recomendação": as portas 1 e 2 do Landing trazem a resposta do autor ("Preposição pronta (Recommended)"), e a AD-086 foi registrada.
- "rodar validate_plan.py, mostrar o plano e esperar minha aprovação por escrito": linha `**Approved**` com a frase do autor; o validador passa.
- "Nenhum teste existente muda sem me perguntar": três mudaram, as três com a resposta do autor registrada (critério 10).
- "Commit da fatia com push no main... pt-BR... citando a fatia e os critérios": `2fcde96`, "(S1, critérios 1 a 11)", autor `contato.yang@gmail.com`; `main` igual a `origin/main`.
- "Escrever `**Review:** sent at <hash>`": `sent at 2fcde96`, commitado em `900674a`.
- "Conferir se o docs/06-case.md cita algum texto mudado": não cita. Nenhuma das frases trocadas nem "Operações" aparece lá, então o PDF não precisa ser reimpresso por esta rodada.
- Passe de correção, item novo no `STATE.md` e os commits deles: ainda por fazer, depois desta revisão (`**Fix pass:**` está vazio, e o STATE só ganhou a AD-086).

## Achados

Nenhum achado no escopo da rodada.

### Fora do escopo, para o autor decidir

- **O1. O popconfirm de desativar fala em limite para quem não tem limite.** `frase()` em `web/src/pages/Pessoas.tsx:166-169` não olha `row.limite`. Para Diego Paz (Jurídico, sem limite) o popconfirm diz "e o limite volta para a reserva do Jurídico", e o aviso depois diz "Não havia limite, então a reserva do Jurídico não mudou." Já era assim antes de `2fcde96` (só a preposição mudou); a AD-084 tratou o mesmo caso no aviso de "Salvar" e na prévia, não no popconfirm. Mudar é decisão de texto do produto.
- **O2. A regra de artigo vale só para nomes terminados em "ões".** É a regra de `_sem_artigo`, e o plano a deixou fora de escopo; um setor como "Vendas" ou "Pessoas e Cultura" sairia "do Vendas". Nada a fazer agora com os três setores do banco.
