import atexit
import os
import shutil
import tempfile
from datetime import datetime, timedelta, timezone

# Antes de qualquer importação de switch.api: o módulo monta o app na importação com
# SWITCH_DB_PATH, cujo padrão é o banco da demo (data/switch.db). A suíte sempre usa
# um arquivo temporário, mesmo que a variável já venha definida de fora.
# `from tests.conftest import ...` executa este arquivo de novo com outro nome de módulo;
# a marca com o pid faz o bloco valer uma vez por processo.
if os.environ.get("SWITCH_SUITE_PID") != str(os.getpid()):
    _PASTA_DO_BANCO = tempfile.mkdtemp(prefix="switch-suite-")
    os.environ["SWITCH_DB_PATH"] = os.path.join(_PASTA_DO_BANCO, "switch.db")
    os.environ["SWITCH_SUITE_PID"] = str(os.getpid())
    atexit.register(shutil.rmtree, _PASTA_DO_BANCO, ignore_errors=True)

import pytest

import switch.store
import switch.usage

# Os testes semeiam eventos em novembro de 2026 e consultam esse mês.
# O relógio fica parado nele para a suíte não depender do dia em que roda.
FROZEN_NOW = datetime(2026, 11, 30, 12, tzinfo=timezone(timedelta(hours=-3)))


class _FrozenDatetime(datetime):
    @classmethod
    def now(cls, tz=None):
        moment = FROZEN_NOW if tz is None else FROZEN_NOW.astimezone(tz)
        return cls.fromisoformat(moment.isoformat())


@pytest.fixture(autouse=True)
def frozen_clock(monkeypatch):
    monkeypatch.setattr(switch.store, "datetime", _FrozenDatetime)
    monkeypatch.setattr(switch.usage, "datetime", _FrozenDatetime)
