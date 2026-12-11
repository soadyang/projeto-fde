"""O avatar de cada pessoa na API (portas 4 e 5 do plano `versao-banca-r3`).

O front desenha o rosto a partir de `semente`; a cor do fundo é decidida aqui, onde o `pytest` alcança:
a que a pessoa escolheu ou, sem escolha, uma das cinco calculada do e-mail. `imagem` fica `None` até a R3c.
"""

import hashlib

# Porta 5: os nomes, nesta ordem. O front aponta cada um para um token do tema; o banco guarda só o nome.
CORES = ("amarelo", "laranja", "ambar", "ardosia", "preto")
DESCONHECIDA = "Cor desconhecida."


def cor_padrao(email: str) -> str:
    """Uma das cinco, sempre a mesma para o mesmo e-mail, sem diferenciar maiúsculas (critério 21)."""
    digest = hashlib.sha256(email.strip().lower().encode("utf-8")).digest()
    return CORES[int.from_bytes(digest[:4], "big") % len(CORES)]


def avatar(email: str, escolhida: str | None, imagem: str | None = None) -> dict:
    """`{semente, cor, imagem}` de uma pessoa; uma cor gravada fora da lista volta para a padrão.

    `imagem` é o endereço da imagem enviada (R3c, porta 7), feito por `switch.imagem.url`, ou `None`.
    """
    cor = escolhida if escolhida in CORES else cor_padrao(email)
    return {"semente": email.strip().lower(), "cor": cor, "imagem": imagem}


def parse_cor(body) -> str:
    """O corpo de `PUT /api/perfil/cor`: só um dos cinco nomes passa (critério 22)."""
    cor = body.get("cor") if isinstance(body, dict) else None
    if not isinstance(cor, str) or cor not in CORES:
        raise ValueError(DESCONHECIDA)
    return cor
