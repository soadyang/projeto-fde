"""Validação externa, S1: quem deixa de ser administrador para de ver a outra pessoa (critérios 1, 2 e 4; AD-078).

Dados sintéticos, banco temporário. O relógio da suíte está em 30/11/2026.
"""

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from tests.sessao import como

ADMIN = "admin@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
ANA = "ana@empresa.ficticia"
OUTRA_ADMIN = "outra.admin@empresa.ficticia"


PERGUNTA = "Qual o prazo sintético do fechamento?"


class Gateway:
    def complete(self, model_id, messages):
        return "resposta sintética", 4, 6


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_DEMO", "1")
    return create_app(db_path=tmp_path / "switch.db", gateway=Gateway(), api_key="k")


def _ok(response, status=200):
    assert response.status_code == status, response.text
    return response.json()


def _admin_vendo_a_ana(app):
    """A Outra Admin entra, troca para a Ana, e a Ana (vista) abre uma conversa."""
    admin = TestClient(app)
    _ok(como(admin, ADMIN).post("/api/pessoas", json={"nome": "Outra Admin", "email": OUTRA_ADMIN, "perfil": "admin"}), 201)
    outra = TestClient(app)
    como(outra, OUTRA_ADMIN)
    _ok(outra.post("/api/trocar", json={"email": ANA}))
    conversa = _ok(outra.post("/api/conversas"), 201)["id"]
    # Um turno de verdade: a conversa entra na lista e tem texto que não pode vazar.
    turno = outra.post(f"/api/conversas/{conversa}/turnos", json={"mensagem": PERGUNTA})
    assert turno.status_code == 200, turno.text
    assert conversa in [c["id"] for c in _ok(outra.get("/api/conversas"))["conversas"]]
    return admin, outra, conversa


def _rebaixar(admin, **body):
    _ok(admin.put(f"/api/pessoas/{OUTRA_ADMIN}", json=body))


def test_while_the_origin_is_admin_the_shortcut_session_still_sees_the_chosen_person(app):
    _admin, outra, conversa = _admin_vendo_a_ana(app)
    sessao = _ok(outra.get("/api/sessao"))
    assert sessao["pessoa"]["email"] == ANA
    assert sessao["entrou_como"]["email"] == OUTRA_ADMIN
    assert sessao["demo"] is True
    assert _ok(outra.get(f"/api/conversas/{conversa}"))["id"] == conversa


def test_a_demoted_origin_gets_its_own_account_back_in_the_same_session(app):
    admin, outra, _conversa = _admin_vendo_a_ana(app)
    _rebaixar(admin, perfil="colaborador", setor="rh")

    sessao = _ok(outra.get("/api/sessao"))
    assert sessao["pessoa"]["email"] == OUTRA_ADMIN
    assert sessao["pessoa"]["perfil"] == "colaborador"
    assert sessao["pessoa"]["setor_slug"] == "rh"
    assert sessao["entrou_como"] is None
    assert sessao["demo"] is False


def test_a_demoted_origin_no_longer_reads_the_conversation_of_who_it_was_seeing(app):
    admin, outra, conversa = _admin_vendo_a_ana(app)
    _rebaixar(admin, perfil="colaborador", setor="rh")

    response = outra.get(f"/api/conversas/{conversa}")
    assert response.status_code == 403
    assert PERGUNTA not in response.text
    assert _ok(outra.get("/api/conversas"))["conversas"] == []


def test_demoted_to_manager_of_the_seen_persons_sector_lists_only_its_own_conversations(app):
    admin, outra, conversa = _admin_vendo_a_ana(app)
    _ok(admin.post(f"/api/pessoas/{HELENA}/desativar"))
    _rebaixar(admin, perfil="gestor", setor="financeiro")

    sessao = _ok(outra.get("/api/sessao"))
    assert (sessao["pessoa"]["email"], sessao["pessoa"]["perfil"]) == (OUTRA_ADMIN, "gestor")
    ids = [c["id"] for c in _ok(outra.get("/api/conversas"))["conversas"]]
    assert conversa not in ids
    assert outra.get(f"/api/conversas/{conversa}").status_code == 403
    # A conversa da Ana só chega a ela pela regra do gestor, em "Equipe".
    equipe = outra.get("/api/equipe")
    assert equipe.status_code == 200, equipe.text
    assert PERGUNTA in equipe.text
