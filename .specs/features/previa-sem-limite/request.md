# Pedido: a prévia de quem não tem limite e tem bônus futuro

Pedido do autor, em 13/12/2026, como veio:

```
corrige o O1 como você recomendou, com teste
```

O O1 é a observação da revisão de `pendencias-pre-tag` (`.specs/features/pendencias-pre-tag/review.md`, item 109 do STATE): na prévia da mudança de setor de quem não tem limite e tem bônus em mês seguinte, "Diego Paz não tinha limite definido no Jurídico: nada volta para a reserva." vem antes de "O bônus de 300 tokens de meses seguintes também volta para a reserva do Jurídico.", e as duas frases se contradizem.

A recomendação, como foi dada ao autor: "Recomendo, quando houver bônus futuro, trocar 'nada volta para a reserva' por 'o limite não volta para a reserva'. É uma linha em `_frases` (`switch/mudanca.py`), com teste."

## Decisões

- Com bônus futuro e sem limite, a frase fica "{nome} não tinha limite definido {no setor}: o limite não volta para a reserva.". A frase do bônus futuro que vem depois não muda.
- Sem bônus futuro e sem limite, a frase de hoje fica ("nada volta para a reserva"), porque nesse caso é verdade.
- Sem `plan.md`: um arquivo de código e um de teste, sem porta sem volta. O revisor roda com este arquivo como spec.

## Decisão depois da revisão (13/12/2026)

A revisão (A1) mostrou que quem não tem limite não ocupa a reserva com o bônus futuro (`month_distributed`, `switch/limits.py:33-39`, pula limite nulo): apagar esse bônus na mudança de setor não muda a reserva. A frase "nada volta para a reserva" estava certa; erradas eram a frase do bônus futuro na prévia, o aviso de "Salvar" e o `bonus_futuro_devolvido` nesse caso. Pergunta ao autor, com a recomendação; resposta: "Nada volta (Recommended)". Sem limite: `bonus_futuro_devolvido` 0, a prévia diz "nada volta para a reserva" sem a frase do bônus futuro, e o aviso volta a "Não havia limite, então a reserva do {setor} não mudou.". O bônus continua apagado. Desfaz o código de `5df4535` e muda os critérios 11 e 14 da `pendencias-pre-tag` (AD-084). O teste confere a reserva, não só a frase.

**Review:** sent at 5df4535
**Fix pass:** done - A1 corrigido com a decisão do autor (AD-084): sem limite, `devolve_futuro` e `bonus_futuro_devolvido` vêm 0, a prévia volta a "nada volta para a reserva" sem a frase do bônus futuro, e o ramo do aviso do critério 14 saiu de `web/src/pages/Pessoas.tsx`. Os testes afirmam a reserva antes e depois. Mudaram com a regra: o teste do critério 11 da `pendencias-pre-tag` (agora `test_without_a_limit_no_later_bonus_returns`) e a linha de limite nulo do teste de unidade de `decidir`. O1 da revisão: registrado no item 111 do STATE. O2: as imagens do Compose esperam o sim do autor. O3 não pede mudança
