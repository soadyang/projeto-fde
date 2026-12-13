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

**Review:** sent at 5df4535
**Fix pass:**
