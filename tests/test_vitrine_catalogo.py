"""Vitrine em camadas, door 1 (AD-091): a regra do catálogo roda pelo `node --test`, chamado daqui.

Sem `node` no caminho o teste falha e diz qual versão instalar: não pula.
"""

import shutil
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
TESTE = RAIZ / "tests" / "web" / "catalogo.test.mjs"


def test_the_catalog_rule_passes_under_node():
    node = shutil.which("node")
    assert node, "O teste do catálogo precisa do Node 24 ou mais novo no caminho (executa .ts sem flag)."
    resultado = subprocess.run([node, "--test", str(TESTE)], cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", timeout=120)
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr
