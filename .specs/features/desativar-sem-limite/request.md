# Pedido: a confirmação de desativar quem não tem limite

Pedido do autor, em 13/12/2026, como veio:

```
sim, corrige o O1 e deixa o O2 como está
```

A pergunta que ele respondeu, como foi feita: "Quer que eu corrija o O1 numa rodada curta e deixe o O2 como está?". A recomendação dada antes dela: "Recomendo corrigir numa rodada curta: sem limite, a frase diria que a reserva não muda."

O O1 é a observação da revisão de `artigo-operacoes` (`.specs/features/artigo-operacoes/review.md`, item 115 do STATE): a confirmação de desativar (o popconfirm, `frase()` em `web/src/pages/Pessoas.tsx`) diz "o limite volta para a reserva de …" também para quem não tem limite, como o Diego. O O2 (`_sem_artigo` só reconhece nome terminado em "ões") fica como está.

## Decisões

- Sem limite (`limite` nulo), a confirmação diz "{nome} não entra mais no chat. Não há limite definido, então a reserva {setor_do} não muda. Os turnos continuam no registro e no custo do mês. Não há como reativar." Com limite, a frase de hoje fica. O administrador continua com a frase de hoje.
- A regra que decide o resultado já mora na API, onde o `pytest` alcança: `Store.deactivate_person` devolve 0 quando `monthly_limit_tokens` é nulo, mesmo com bônus no mês, e a reserva não muda (`test_pessoa_sem_limite_nao_muda_a_reserva`). A confirmação lê o mesmo campo (`limite`, que é `monthly_limit_tokens`) e só escolhe a frase, como o aviso depois de desativar já faz com `limite_devolvido`. Um teste novo prende o caso forte: sem limite e com bônus no mês, desativar devolve 0 e a reserva não muda.
- Sem `plan.md`: um arquivo de tela e um de teste, sem porta sem volta (nenhum campo novo, nenhuma resposta muda). O revisor roda com este arquivo como spec.

**Review:** sent at 77e96e9
**Fix pass:** done - no changes needed. A revisão deu pronto, sem correção. N1 (o STATE ainda dava o O1 como pendente) fica resolvido no item 116 do STATE. N2 (num setor sem teto não há reserva, e as frases de desativar, a nova e as de antes, falam da reserva mesmo assim) é decisão do autor, registrada no item 116
