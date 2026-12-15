"""Vitrine em camadas, door 1 (AD-091): as regras da vitrine rodam pelo `node --test`, chamado daqui.

Sem `node` no caminho o teste falha e diz qual versão instalar: não pula.
"""

import shutil
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
TESTES = sorted((RAIZ / "tests" / "web").glob("*.test.mjs"))


def test_the_node_tests_are_found():
    assert [teste.name for teste in TESTES] == ["catalogo.test.mjs", "entrada.test.mjs", "markdown.test.mjs", "numeros.test.mjs"]


def test_the_showcase_rules_pass_under_node():
    node = shutil.which("node")
    assert node, "Os testes da vitrine precisam do Node 24 ou mais novo no caminho (executa .ts sem flag)."
    resultado = subprocess.run([node, "--test", *map(str, TESTES)], cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", timeout=120)
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr
