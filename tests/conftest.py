from datetime import datetime, timedelta, timezone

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
