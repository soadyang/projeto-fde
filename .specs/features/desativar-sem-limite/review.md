# Revisão: desativar-sem-limite

Revisor: subagente novo (Opus 5.5), sem ter escrito o código. Spec: `request.md` (sem `plan.md`). Trabalho revisado: `77e96e9` e `7e9a422`, depois de `60f4bbb`. Nada fora do commit no momento da revisão.

## Veredito

**Pronto, sem correção.** O O1 foi corrigido com a frase exata da decisão; o O2 ficou como estava. O teste novo cai quando a regra do store é trocada. Os três casos da tela (sem limite, com limite, administrador) foram usados no browser.

## O pedido, frase por frase

| Pedido / decisão | O que foi feito | Evidência |
| --- | --- | --- |
| "corrige o O1" | `frase()` ganhou o ramo `row.limite === null` | `web/src/pages/Pessoas.tsx:168-169` |
| "deixa o O2 como está" | `_sem_artigo` não mudou | `git diff 60f4bbb..HEAD` só toca `request.md`, `tests/test_pessoas.py` e `Pessoas.tsx` |
| Sem limite, a frase "{nome} não entra mais no chat. Não há limite definido, então a reserva {setor_do} não muda. Os turnos continuam no registro e no custo do mês. Não há como reativar." | Igual, letra por letra | código lido e texto lido no popconfirm do browser (abaixo) |
| Com limite, a frase de hoje fica | Igual à de antes | browser: Ana Lima |
| O administrador continua com a frase de hoje | O ramo de admin vem antes do novo | browser: Lúcia Mendes promovida a admin no banco descartável |
| A confirmação lê `limite` (`monthly_limit_tokens`) e só escolhe a frase | Sim, nenhum campo novo, nenhuma resposta muda | diff |
| Teste novo: sem limite e com bônus no mês, desativar devolve 0 e a reserva não muda | `test_sem_limite_e_com_bonus_no_mes_desativar_devolve_zero_e_a_reserva_nao_muda` | `tests/test_pessoas.py:501-512` |

## A regra e o teste

Regra: `Store.deactivate_person` (`switch/store.py:426-436`) só soma limite e bônus do mês quando `monthly_limit_tokens` não é nulo.

O teste monta o caso forte de verdade: o bônus fica em `user_month_bonuses` depois que o limite vira `NULL` (o `set_limit` não apaga bônus), e `month_distributed` ignora pessoa sem limite. Então, se a regra somasse o bônus de quem não tem limite, `limite_devolvido` viraria 400.

**Mutação rodada** numa cópia descartável de `switch/` e `tests/` (fora do repositório, na pasta temporária da sessão): troquei a condição por `if True:` e a soma por `int(row["monthly_limit_tokens"] or 0) + int(bonus)`. Resultado em `tests/test_pessoas.py`: 1 falha, 75 passando. A falha é o teste novo. O teste antigo `test_pessoa_sem_limite_nao_muda_a_reserva` passa com a mutação porque não tem bônus. A mensagem do commit diz isso e está certa.

A escolha da frase na tela não tem teste automático. A decisão do pedido aceita isso ("só escolhe a frase"), e a regra que muda o resultado mora na API. Na tela, conferi no browser.

## Verificado (rodado)

- `python -m pytest` com `SWITCH_DB_PATH` temporário: **1102 passed** (1101 da rodada anterior mais 1), 358 s.
- `npx tsc -b --noEmit` em `web/`: sem erro.
- `web/dist` (build das 19:05) já tem a frase nova. Não reconstruí.
- App próprio na porta 8053, banco descartável na pasta temporária da sessão, dado sintético. No banco descartável: Jurídico renomeado para "Operações"; Financeiro com teto 10.000; Ana com limite 3.000; Bruno com limite 2.000, bônus de 400 no mês e depois o limite tirado (o caso forte); Lúcia Mendes (gestor.rh) virou admin por SQL direto, para ter um administrador que não sou eu. Nada foi stubado no browser.
- Popconfirm, texto lido do DOM:
  - Diego (Operações, sem limite), 1440 claro: "Diego Paz não entra mais no chat. Não há limite definido, então a reserva de Operações não muda. Os turnos continuam no registro e no custo do mês. Não há como reativar."
  - Ana (com limite), 1440 claro: "… e o limite volta para a reserva do Financeiro. …" (frase de antes).
  - Bruno (sem limite, com bônus no mês), 1440 claro: "… Não há limite definido, então a reserva do Financeiro não muda. …". Confirmei: o aviso disse "Bruno Dias não entra mais. Não havia limite, então a reserva do Financeiro não mudou." e `/api/uso` mostrou a reserva do Financeiro em 7.000 antes e depois. A confirmação, o aviso e a página de uso batem.
  - Lúcia (admin), 390 escuro: "Lúcia Mendes não entra mais no chat. Não há como reativar."
  - Diego, 390 escuro: frase nova, popconfirm cabe na largura e não corta (captura `.playwright-mcp/diego-390-escuro.png`, fora do git).
- A rodada não tem captura de referência. Comparei a frase com o texto da decisão, não com uma imagem.

## Não verificado

- 390 claro e 1440 escuro com o popconfirm aberto: a mudança é só de texto, e o popconfirm é o mesmo componente já usado nas outras combinações. Não abri.
- Firefox, WebKit, leitor de tela.

## Observações (não pedem correção nesta rodada)

- **N1.** `.specs/STATE.md` (item 115) ainda lista o O1 como decisão pendente do autor e não tem entrada para esta rodada. Isso cabe ao passe de correção ou ao fim da rodada, que o `request.md` deixa em aberto ("Fix pass: <…>").
- **N2.** Setor sem teto (RH, Operações no banco novo) não tem reserva (`reserve_tokens` nulo), e a frase nova diz "a reserva de Operações não muda". É verdade no número. A frase com limite ("o limite volta para a reserva …"), anterior a esta rodada, e o aviso depois de desativar também falam em reserva para setor sem teto. O pedido não cobre esse caso. Fica como nota, para o autor decidir se quiser.

Servidor parado, browser fechado. As portas 8000/8001, os contêineres, `data/switch.db` e `.env` não foram tocados.
