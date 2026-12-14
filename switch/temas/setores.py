"""Os temas dos quatro setores com uso, por slug (o RH não tem uso no exemplo)."""

from switch.temas import comercial, financeiro, juridico, operacoes

TEMAS = {
    "financeiro": financeiro.TEMAS,
    "juridico": juridico.TEMAS,
    "comercial": comercial.TEMAS,
    "operacoes": operacoes.TEMAS,
}
