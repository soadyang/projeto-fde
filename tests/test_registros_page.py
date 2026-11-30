from pathlib import Path

PAGE = Path("open-webui/src/routes/(app)/registros/+page.svelte")
SIDEBAR = Path("open-webui/src/lib/components/layout/Sidebar.svelte")


def test_registros_page_keeps_the_filters_and_hides_cost_from_the_collaborator():
    text = PAGE.read_text(encoding="utf-8")
    assert "bg-base-0 dark:bg-base-900" in text
    assert "text-base-700 dark:text-base-100" in text
    assert 'id="month"' in text
    assert 'id="event_type"' in text
    assert 'id="route"' in text
    assert "credentials: 'include'" in text
    assert "/api/registros" in text
    assert "user_email" not in text.split("next.searchParams.delete('user_email')", 1)[0]
    for label in (
        "Todos os tipos",
        "turno",
        "bloqueado por limite",
        "entrada recusada",
        "anexo recusado",
        "Todas as rotas",
        "número",
        "simples",
        "forte",
        "Quando",
        "Quem",
        "Setor",
        "Tipo",
        "Rota",
        "Motivo",
        "Modelo",
        "Tokens",
        "Custo",
        "Nenhum registro neste mês.",
    ):
        assert label in text
    assert "US$" not in text
    assert "report.viewer.role !== 'colaborador'" in text
    assert text.count("<th>Custo</th>") == 1


def test_the_sidebar_keeps_the_chosen_month_between_the_two_screens():
    sidebar = SIDEBAR.read_text(encoding="utf-8")
    assert "href}?month=" in sidebar
    assert "withMonth(meta.href, $page.url.searchParams.get('month'))" in sidebar
