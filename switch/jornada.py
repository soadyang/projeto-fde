"""A jornada de uma mensagem, para a página "Como funciona" (porta 1 do plano `como-funciona`).

Função pura, sem banco: devolve o mesmo corpo para qualquer perfil. As frases da regra moram aqui
para o `pytest` as conferir contra `decide`, `forte_block` e `account_view`, que não mudam.
"""

from switch.pdf import REFUSAL
from switch.router import SIMPLE_LIMIT
from switch.usage import EVENT_LABEL, SAFETY, SUMMARY_TYPES

AVISO_PERCENTUAL = 80
BLOQUEIO_PERCENTUAL = 100
PALAVRAS_EXEMPLO = ("contrato", "parecer", "relatório", "análise")

MOTIVOS = {
    "numero": (
        "havia CPF na mensagem",
        "havia CNPJ na mensagem",
        "havia CPF no anexo",
        "havia CNPJ no anexo",
        "havia CPF na conversa anterior",
        "havia CNPJ na conversa anterior",
    ),
    "simples": ("pedido curto e direto",),
    "forte": ("nenhum dos dois",),
}

# A dica de cada motivo gravado, para a tela explicar o motivo sem trocar a frase (versão da banca, S6).
_ONDE = ("na mensagem", "no anexo", "na conversa anterior")
DICA_MOTIVO = {
    **{
        f"havia {doc} {onde}": (
            f"Havia um {doc} formatado {onde}: a pergunta foi para o modelo da máquina, "
            "e o texto não saiu da empresa."
        )
        for doc in ("CPF", "CNPJ")
        for onde in _ONDE
    },
    "pedido curto e direto": (
        f"Não havia CPF ou CNPJ formatado, e o pedido era curto e direto (sem anexo, com até {SIMPLE_LIMIT} "
        "caracteres e sem palavra de análise): a pergunta foi para o modelo barato, que não gasta o limite."
    ),
    "nenhum dos dois": (
        "Não havia CPF ou CNPJ formatado e o pedido não era curto e direto: a pergunta foi para o modelo forte."
    ),
}

# Junto do rótulo da barra do chat: o que o limite conta e o que continua respondendo (critério 43).
NOTA_LIMITE = "Só a rota forte gasta este limite. As rotas de número e simples continuam respondendo."


# A conversa só para leitura (R3c, porta 5): nasceu noutro setor ou noutro perfil da dona.
_PERFIL = {"gestor": "gestor", "colaborador": "colaborador"}


def so_leitura(conversa: dict, dona: dict) -> str | None:
    """A frase da conversa só para leitura, ou `None` quando ela aceita pergunta e anexo.

    Aceita enquanto o setor e o perfil gravados nela são o setor e o perfil atuais da dona.
    """
    if conversa.get("sector_id") != dona.get("sector_id"):
        return f"Esta conversa é do setor {conversa.get('sector_name')}, em que você estava. Ela fica só para leitura."
    papel = conversa.get("author_role")
    if papel is not None and papel != dona.get("role"):
        return f"Esta conversa é de quando você era {_PERFIL.get(papel, papel)}. Ela fica só para leitura."
    return None


def dica_do_motivo(motivo) -> str | None:
    """A explicação do motivo gravado; `None` para motivo vazio ou desconhecido."""
    return DICA_MOTIVO.get(motivo) if isinstance(motivo, str) else None


# Cada coluna de `usage_events` e o dado que a página diz que ela guarda; `None` é controle da linha.
# O teste compara com as colunas da tabela: coluna nova sem entrada aqui derruba a suíte.
REGISTRO_COLUNAS = {
    "id": None,
    "event_type": None,
    "created_at": "quando",
    "month_key": "quando",
    "user_id": "quem",
    "sector_id": "o setor",
    "route": "a rota",
    "route_reason": "o motivo",
    "model_id": "o modelo",
    "prompt_tokens": "os tokens",
    "completion_tokens": "os tokens",
    "total_tokens": "os tokens",
    "cost_usd": "o custo",
}


def _lista(itens) -> str:
    itens = list(itens)
    return itens[0] if len(itens) == 1 else ", ".join(itens[:-1]) + " e " + itens[-1]


def _dados_do_registro() -> list[str]:
    vistos = []
    for dado in REGISTRO_COLUNAS.values():
        if dado and dado not in vistos:
            vistos.append(dado)
    return vistos


def _rotas() -> list[dict]:
    exemplos = _lista(f"“{palavra}”" for palavra in PALAVRAS_EXEMPLO)
    return [
        {
            "id": "numero",
            "nome": "Rota de número",
            "quando": "Há um CPF ou CNPJ formatado na pergunta, no anexo ou na conversa anterior.",
            "motivos": list(MOTIVOS["numero"]),
            "responde": "O modelo local responde na máquina, e o texto não sai da empresa.",
            "onde": "maquina",
            "gasta_limite": False,
            "limite": "Não gasta o limite do mês.",
        },
        {
            "id": "simples",
            "nome": "Rota simples",
            "quando": (
                f"Pedido sem anexo, com até {SIMPLE_LIMIT} caracteres e sem palavra de análise, "
                f"como {exemplos}."
            ),
            "motivos": list(MOTIVOS["simples"]),
            "responde": "Um modelo barato, de fora, responde.",
            "onde": "fora",
            "gasta_limite": False,
            "limite": "Não gasta o limite do mês e continua respondendo quando ele acaba.",
        },
        {
            "id": "forte",
            "nome": "Rota forte",
            "quando": "Todo o resto: pergunta longa, com anexo ou com palavra de análise.",
            "motivos": list(MOTIVOS["forte"]),
            "responde": "Um modelo forte, de fora, responde.",
            "onde": "fora",
            "gasta_limite": True,
            "limite": f"Gasta o limite do mês e para quando ele chega a {BLOQUEIO_PERCENTUAL}%.",
        },
    ]


# A ajuda de cada tela, pelo (i) ao lado do título (porta 4 do plano `versao-banca`). Uma entrada por chave de
# `web/src/routes.tsx`; o teste falha se faltar uma.
# Critério 45 da R3a: a troca pelo atalho fica no registro, e só o administrador a vê.
TROCA_NO_REGISTRO = (
    "A troca de pessoa pelo atalho da demonstração também fica no registro, com quem entrou, "
    "quem passou a ser visto e quando, e só o administrador a vê."
)

AJUDA = {
    "inicio": {
        "titulo": "Início",
        "texto": (
            "O seu mês num lugar só: o limite da rota forte e as perguntas por rota. "
            f"O gestor vê também a reserva do setor e quem passou de {AVISO_PERCENTUAL}% ou está bloqueado."
        ),
    },
    "chat": {
        "titulo": "Chat",
        "texto": (
            "As suas conversas. Cada pergunta mostra a rota escolhida, o motivo, os tokens e o custo do turno. "
            "Só a rota forte gasta o limite do mês."
        ),
    },
    "equipe": {
        "titulo": "Conversas da equipe",
        "texto": "As conversas que nasceram no seu setor, escritas por colaborador, para ler. O gestor não escreve nelas, e quem saiu do setor aparece com a situação ao lado do nome.",
    },
    "limites": {
        "titulo": "Limites",
        "texto": (
            "O limite mensal de tokens na rota forte. O administrador define o teto de cada setor, "
            "e o gestor distribui esse teto entre as pessoas da equipe."
        ),
    },
    "indicadores": {
        "titulo": "Indicadores",
        "texto": (
            "Os números do mês para a empresa: o custo pelo switch, o custo por turno e por pessoa, "
            "as pessoas ativas e as rotas certas nos casos de avaliação."
        ),
    },
    "simulador": {
        "titulo": "Simulador de retorno",
        "texto": "Quanto o pago por uso custaria no mês contra o preço das licenças. Os valores são simulação e mudam com as premissas.",
    },
    "pessoas": {
        "titulo": "Usuários",
        "texto": "Quem pode entrar no chat, com perfil e setor. O administrador cadastra, muda o setor e o perfil e desativa; cada setor tem um gestor, que define o limite.",
    },
    "modelos": {
        "titulo": "Modelos",
        "texto": "Os três modelos que o switch usa, um por rota: o local, o barato e o forte, com o preço de cada um.",
    },
    "uso": {
        "titulo": "Uso",
        "texto": "Os tokens e o custo do mês, por rota, e a economia estimada contra mandar toda pergunta para o modelo forte.",
    },
    "registros": {
        "titulo": "Registros",
        "texto": (
            "Um evento por pergunta respondida, recusa ou bloqueio, com a rota, o motivo, os tokens e o custo. "
            "O texto da pergunta, do anexo e da resposta não entra no registro. "
            f"{TROCA_NO_REGISTRO}"
        ),
    },
    "ranking": {
        "titulo": "Ranking",
        "texto": (
            "Quem fez mais turnos no mês, quantos em cada rota e por qual motivo o switch escolheu cada uma. "
            "O motivo é a frase gravada no registro; o texto da conversa não entra."
        ),
    },
    "como-funciona": {
        "titulo": "Como funciona",
        "texto": "O caminho de uma pergunta: a escolha da rota, o limite, o modelo que responde e o que fica no registro.",
    },
    "api-switch": {
        "titulo": "API do switch",
        "texto": "Vitrine: sistemas da empresa que usariam o switch, com a chave, o limite do mês e o que a proteção cobriria. Os dados são de exemplo e nada nesta tela funciona.",
    },
    "assistentes": {
        "titulo": "Assistentes por setor",
        "texto": "Vitrine: um assistente por setor, com instruções, limite de gasto e as skills e os servidores que usaria. Os dados são de exemplo e nada nesta tela funciona.",
    },
    "catalogo": {
        "titulo": "Skills e MCP",
        "texto": "Vitrine: o catálogo de skills e servidores MCP, com busca, filtros e detalhe. O que se cadastra aqui some ao recarregar. Os dados são de exemplo e nada nesta tela funciona.",
    },
    "canais": {
        "titulo": "Canais",
        "texto": "Vitrine: por onde a pergunta chegaria além do chat, e a origem de cada turno no registro. Os dados são de exemplo e nada nesta tela funciona.",
    },
    "gestao": {
        "titulo": "Gestão da plataforma",
        "texto": "Vitrine: orçamento em camadas, cobrança por setor, saúde por rota e guarda do registro. Os dados são de exemplo e nada nesta tela funciona.",
    },
}


def build() -> dict:
    rotas = _rotas()
    recusas = _lista(EVENT_LABEL[kind] for kind in SUMMARY_TYPES if kind != "turn")
    passos = [
        {
            "id": "pergunta",
            "titulo": "Pergunta",
            "texto": "A pessoa escreve a pergunta numa conversa dela e pode anexar um PDF de texto.",
            "pontos": [
                f"Outro tipo de arquivo é recusado no envio, com a frase “{REFUSAL}” A recusa fica no registro.",
                "O administrador não pergunta no chat.",
            ],
        },
        {
            "id": "rota",
            "titulo": "Escolha da rota",
            "texto": (
                "O switch lê a pergunta, o anexo e a conversa anterior e escolhe a rota, "
                "testando nesta ordem: número, simples, forte. "
                "A rota e o motivo aparecem na tela antes de o modelo responder."
            ),
            "pontos": ["A conversa anterior é a pergunta, o texto do anexo e a resposta de cada turno já gravado."],
        },
        {
            "id": "limite",
            "titulo": "Limite",
            "texto": "Só a rota forte passa pelo limite do mês, contado em tokens.",
            "pontos": [
                f"A partir de {AVISO_PERCENTUAL}% do limite, a pessoa vê um aviso.",
                (
                    f"Com {BLOQUEIO_PERCENTUAL}% do limite gasto, sem limite definido ou com o setor sem teto, "
                    "a rota forte é bloqueada e a pergunta não chega ao modelo. Quem aumenta o limite é o gestor do setor."
                ),
                "A rota de número e a rota simples continuam respondendo.",
                "O bloqueio fica no registro, e nada entra na conversa.",
            ],
        },
        {
            "id": "modelo",
            "titulo": "Modelo",
            "texto": "O modelo da rota escolhida responde.",
            "pontos": [f"{rota['nome']}: {rota['responde'][0].lower()}{rota['responde'][1:]}" for rota in rotas]
            + ["Se o modelo falha, a pessoa vê o erro e nada é gravado."],
        },
        {
            "id": "registro",
            "titulo": "Registro",
            "texto": "O evento do turno vai para o registro e o turno com o texto vai para a conversa, gravados juntos.",
            "pontos": [
                f"O evento guarda {_lista(_dados_do_registro())}.",
                "O texto da pergunta, do anexo e da resposta não entra no registro. Ele fica só na conversa.",
                f"O registro guarda também o que não virou resposta: {recusas}.",
                TROCA_NO_REGISTRO,
            ],
        },
        {
            "id": "resposta",
            "titulo": "Resposta",
            "texto": (
                "A pessoa recebe a resposta e, junto, a rota, o motivo, "
                "os tokens de entrada e de saída e o custo do turno."
            ),
            "pontos": ["A barra do limite vem atualizada na mesma resposta."],
        },
    ]
    return {
        "ajuda": AJUDA,
        "passos": passos,
        "rotas": rotas,
        "regra": {
            "simples_max_caracteres": SIMPLE_LIMIT,
            "palavras_exemplo": list(PALAVRAS_EXEMPLO),
            "aviso_percentual": AVISO_PERCENTUAL,
            "bloqueio_percentual": BLOQUEIO_PERCENTUAL,
        },
        "frase_seguranca": SAFETY,
    }
