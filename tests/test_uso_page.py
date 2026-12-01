from pathlib import Path

PAGE = Path("open-webui/src/routes/(app)/uso/+page.svelte")
PHRASE_FIELD = "report.safety"


def test_uso_page_keeps_the_chat_contract():
    text = PAGE.read_text(encoding="utf-8")
    assert "bg-base-0 dark:bg-base-900" in text
    assert "text-base-700 dark:text-base-100" in text
    assert 'id="month"' in text
    assert 'type="month"' in text
    assert 'id="form-error"' in text
    assert 'id="load-error"' in text
    assert "credentials: 'include'" in text
    assert "user_email" not in text
    assert "next.searchParams.set('month', month)" in text
    assert "formError = detailOf(data)" in text
    assert "/api/setores/${encodeURIComponent(slug)}/teto" in text
    assert "/api/setores/${encodeURIComponent(slug)}/bonus" in text
    assert "/api/pessoas/${encodeURIComponent(email)}/limite" in text
    assert "/api/pessoas/${encodeURIComponent(email)}/bonus" in text
    assert "PUBLIC_SWITCH_URL" in text
    assert PHRASE_FIELD in text
    for label in (
        "A empresa não tem teto.",
        "Economia estimada",
        "Rota simples:",
        "Rota de número:",
        "Total bruto:",
        "Saldo estimado:",
        "Máquina no mês:",
        "Salvar teto",
        "Subir teto do mês",
        "Salvar limite",
        "Dar bônus",
        "Nenhum modelo neste mês.",
        "Nenhum registro neste mês.",
        "tokens no mês",
        "Limite do mês (rota forte):",
        "Nenhum turno neste mês.",
        "Não foi possível confirmar sua sessão no chat agora. Tente novamente.",
    ):
        assert label in text
    for field in (
        "report.safety",
        "report.machine_notice",
        "sector.cap_notice",
        "sector.notice",
        "report.person.notice",
        "report.person.state",
        "report.person.warning",
    ):
        assert field in text
    assert "US$" not in text
    colaborador = text.split("report.viewer.role === 'colaborador'", 1)[1].split("{:else}", 1)[0]
    assert "cost_label" not in colaborador
    assert "Economia estimada" not in colaborador
    assert "Modelos" not in colaborador
    assert "report.viewer.role === 'admin' && report.company" in text
