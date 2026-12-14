"""Os temas das conversas do banco de exemplo (S2 do plano `pontos-abertos-20261214`).

Cada setor com uso tem 8 temas. Uma conversa do exemplo é de um tema só: começa por uma das 3 aberturas,
segue com continuações na ordem em que o tema as escreve (puladas algumas, nunca repetidas), pode trazer
um dos PDFs do tema e, às vezes, fecha com o CPF ou o CNPJ fictício, que só aparece no último turno.
Cada pergunta tem a sua resposta, só dela. A rota sai de `switch.router.decide`, como no chat.
"""

from dataclasses import dataclass

# (pergunta, resposta)
Par = tuple[str, str]
# (nome do PDF, texto do PDF, pergunta, resposta)
Anexo = tuple[str, str, str, str]


@dataclass(frozen=True)
class Tema:
    nome: str
    aberturas: tuple[Par, ...]
    continuacoes: tuple[Par, ...]
    anexos: tuple[Anexo, ...]
    # Fechos com número: a pergunta traz o CPF ou o CNPJ fictício.
    fechos: tuple[Par, ...]
    # O PDF de fecho, com o CPF fictício no texto.
    anexo_cpf: Anexo

