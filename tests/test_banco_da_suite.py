"""A suíte não abre o banco da demo (M1 da revisão do cadastro de pessoas).

`switch.api` monta o `app` na importação com `SWITCH_DB_PATH`, cujo padrão é `data/switch.db`.
"""

import os
from pathlib import Path

import switch.api

RAIZ = Path(__file__).resolve().parent.parent
BANCO_DA_DEMO = (RAIZ / "data" / "switch.db").resolve()


def test_o_app_da_importacao_nao_usa_o_banco_da_demo():
    caminho = switch.api.app.state.store.path.resolve()
    assert caminho != BANCO_DA_DEMO
    assert RAIZ not in caminho.parents


def test_o_conftest_aponta_para_a_pasta_dele_mesmo_com_a_variavel_de_fora():
    # O conftest sobrescreve SWITCH_DB_PATH; um valor vindo do terminal não vale na suíte.
    caminho = switch.api.app.state.store.path
    assert caminho == Path(os.environ["SWITCH_DB_PATH"])
    assert caminho.parent.name.startswith("switch-suite-")
