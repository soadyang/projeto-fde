from html import escape
from urllib.parse import urlencode

from switch.session import public_url
from switch.usage import SAFETY

_ROLE = {
    "admin": "Administrador",
    "gestor": "Gestor",
    "colaborador": "Colaborador",
}


def _qs(user_email: str, month: str) -> str:
    pairs = {}
    if user_email:
        pairs["user_email"] = user_email
    if month:
        pairs["month"] = month
    encoded = urlencode(pairs)
    return f"?{encoded}" if encoded else ""


def _menu_link(href: str, label: str, *, current: bool, link_id: str | None) -> str:
    ident = f' id="{link_id}"' if link_id else ""
    current_attr = ' aria-current="page"' if current else ""
    return f'<a{ident} href="{escape(href, quote=True)}"{current_attr}>{label}</a>'


def _menu(report: dict, user_email: str, *, active: str) -> str:
    viewer = report.get("viewer") or {}
    name = viewer.get("name") or ""
    role = _ROLE.get(viewer.get("role"), "")
    month = report.get("month") or ""
    uso = "/uso" + _qs(user_email, month)
    registros = "/registros" + _qs(user_email, month)
    who = escape(f"{name} · {role}")
    links = (
        f'<a href="{escape(public_url(), quote=True)}">Chat</a>'
        + _menu_link(
            uso,
            "Uso e limites",
            current=active == "uso",
            link_id=None if active == "uso" else "back-uso",
        )
        + _menu_link(
            registros,
            "Registros",
            current=active == "registros",
            link_id="nav-registros" if active == "uso" else None,
        )
        + f'<span class="whoami">{who}</span>'
    )
    return _MENU_STYLE + f'<nav class="menu" aria-label="Menu">{links}</nav>'


_MENU_STYLE = """<style>
.menu { display: flex; flex-wrap: wrap; gap: 0.75rem 1.1rem; align-items: baseline; margin: 0 0 1.25rem; max-width: 100%; }
.menu a { color: var(--color-accent); white-space: nowrap; }
.menu a[aria-current="page"] { color: var(--color-ink); font-weight: 600; text-decoration: none; }
.whoami { margin-left: auto; color: var(--color-muted); font-family: var(--font-mono); font-size: 0.78rem; }
</style>
"""

_MONTH_SCRIPT = """<script>
document.addEventListener("DOMContentLoaded", function () {
  var month = document.getElementById("month");
  var link = document.getElementById("nav-registros") || document.getElementById("back-uso");
  if (!month || !link) return;
  month.addEventListener("change", function () {
    var url = new URL(link.getAttribute("href"), window.location.href);
    url.searchParams.set("month", month.value);
    link.setAttribute("href", url.pathname + url.search);
  });
});
</script>
"""


def render_page(report: dict, *, user_email: str, machine_query: str) -> str:
    role = report.get("viewer", {}).get("role", "admin")
    if role == "colaborador":
        page = COLAB_SHELL
        page = page.replace("__PAINEL__", render_colaborador(report))
        machine = ""
    else:
        page = SHELL
        page = page.replace("__TITLE__", "Uso da empresa" if role == "admin" else "Uso do setor")
        page = page.replace("__EYEBROW__", "Administrador" if role == "admin" else "Gestor")
        page = page.replace("__PAINEL__", render_painel(report))
        machine = escape(machine_query, quote=True)
    page = page.replace("__MENU__", _menu(report, user_email, active="uso"))
    page = page.replace("__SAFETY__", escape(SAFETY))
    page = page.replace("__EMAIL__", escape(user_email, quote=True))
    page = page.replace("__MACHINE__", machine)
    page = page.replace("__MONTH__", escape(report["month"]))
    return page.replace("</body>", _MONTH_SCRIPT + "</body>", 1)


def render_painel(report: dict) -> str:
    role = report.get("viewer", {}).get("role", "admin")
    parts = ['<p class="form-error" id="form-error"></p>']
    if "company" in report:
        company = report["company"]
        parts.extend(
            [
                '<section class="block" id="company">',
                "<h2>Empresa</h2>",
                '<p class="stat">',
                f'<span class="num" id="company-tokens">{company["tokens"]}</span> tokens ',
                f'<span class="num" id="company-cost">{escape(company["cost_label"])}</span>',
                "</p>",
                f'<p class="routes" id="company-routes">{_routes(company["turns"])}</p>',
                '<p class="note">A empresa não tem teto.</p>',
                "</section>",
            ]
        )
    parts.append(_estimated(report))
    heading = "Setor" if role == "gestor" else "Setores"
    parts.append(f'<section class="block"><h2>{heading}</h2>')
    for sector in report["sectors"]:
        parts.append(f'<article class="sector" id="sector-{escape(sector["slug"])}">')
        parts.append(f"<h3>{escape(sector['name'])}</h3>")
        parts.append(
            '<p class="stat">'
            f'<span class="num">{sector["tokens"]}</span> tokens '
            f'<span class="num">{escape(sector["cost_label"])}</span>'
            "</p>"
        )
        parts.append(f'<p class="routes">{_routes(sector["turns"])}</p>')
        parts.append(_cap_line(sector))
        if role == "admin":
            parts.append(_cap_form(sector))
        if sector["notice"]:
            parts.append(f'<p class="empty">{escape(sector["notice"])}</p>')
        parts.append(_people(sector["people"], editable=role == "gestor"))
        parts.append("</article>")
    parts.append("</section>")
    parts.append('<section class="block"><h2>Modelos</h2>')
    if report["models"]:
        parts.append(_models(report["models"]))
    else:
        parts.append('<p class="empty">Nenhum modelo neste mês.</p>')
    parts.append("</section>")
    parts.append('<section class="block"><h2>Registros</h2>')
    if report["events"]:
        parts.append(_events(report["events"]))
    else:
        parts.append('<p class="empty">Nenhum registro neste mês.</p>')
    parts.append("</section>")
    return "".join(parts)


def _routes(turns: dict) -> str:
    return f'número {turns["numero"]} · simples {turns["simples"]} · forte {turns["forte"]}'


def _machine(report: dict) -> str:
    if report["machine_notice"]:
        return f'<p class="note" id="machine">{escape(report["machine_notice"])}</p>'
    return f'<p class="note" id="machine">Máquina no mês: {escape(report["machine_label"])}</p>'


def _estimated(report: dict) -> str:
    if "estimated_simples_label" not in report:
        return ""
    parts = [
        '<section class="block" id="estimated"><h2>Economia estimada</h2>',
        f'<p id="estimated-simples">Rota simples: {escape(report["estimated_simples_label"])}</p>',
        f'<p id="estimated-numero">Rota de número: {escape(report["estimated_numero_label"])}</p>',
        f'<p id="estimated-gross">Total bruto: {escape(report["estimated_gross_label"])}</p>',
    ]
    if report.get("estimated_net_label"):
        parts.append(f'<p id="estimated-net">Saldo estimado: {escape(report["estimated_net_label"])}</p>')
    parts.append(_machine(report))
    parts.append("</section>")
    return "".join(parts)


def _cap_line(sector: dict) -> str:
    slug = escape(sector["slug"])
    if sector.get("cap_notice"):
        return f'<p class="note" id="cap-{slug}">{escape(sector["cap_notice"])}</p>'
    return (
        f'<p class="note" id="cap-{slug}">'
        f'Teto {sector["effective_cap_tokens"]} · distribuído {sector["distributed_tokens"]} · '
        f'reserva {sector["reserve_tokens"]}</p>'
    )


def _cap_form(sector: dict) -> str:
    slug = escape(sector["slug"], quote=True)
    current = sector.get("monthly_cap_tokens")
    value = "" if current is None else str(current)
    return (
        '<p class="edit"><label>Teto do setor '
        f'<input id="cap-input-{slug}" type="number" min="0" step="1" value="{escape(value, quote=True)}">'
        f'</label> <button type="button" data-save-cap="{slug}">Salvar teto</button> '
        f'<label>Bônus do mês <input data-sector-bonus="{slug}" type="number" min="1" step="1"></label> '
        f'<button type="button" data-save-sector-bonus="{slug}">Subir teto do mês</button></p>'
    )


def _people(people: list, *, editable: bool = False) -> str:
    if not people:
        return ""
    rows = []
    for person in people:
        turns = person["turns"]
        email = escape(person["email"], quote=True)
        label = escape(person.get("percent_label") or "sem limite")
        # Quem mudou de setor está aqui só pelo turno gravado no setor: sem campo de limite (R3c, porta 6).
        if editable and not person.get("mudou_de_setor"):
            current = person.get("monthly_limit_tokens")
            value = "" if current is None else str(current)
            limit_cell = (
                f'<span class="num">{label}</span> '
                f'<input data-limit-for="{email}" type="number" min="0" step="1" '
                f'value="{escape(value, quote=True)}"> '
                f'<button type="button" data-save-limit="{email}">Salvar limite</button> '
                f'<input data-bonus-for="{email}" type="number" min="1" step="1"> '
                f'<button type="button" data-save-bonus="{email}">Dar bônus</button>'
            )
        else:
            limit_cell = f'<span class="num">{label}</span>'
        rows.append(
            "<tr>"
            f"<td>{escape(person['name'])} <span class=\"who\">{escape(person['email'])}</span></td>"
            f'<td class="num">{person["tokens"]}</td>'
            f'<td class="num">{escape(person["cost_label"])}</td>'
            f'<td class="num">{turns["numero"]}</td>'
            f'<td class="num">{turns["simples"]}</td>'
            f'<td class="num">{turns["forte"]}</td>'
            f"<td>{limit_cell}</td>"
            "</tr>"
        )
    return (
        '<div class="table-scroll"><table><thead><tr>'
        "<th>Pessoa</th><th>Tokens</th><th>Custo</th>"
        "<th>Número</th><th>Simples</th><th>Forte</th><th>Limite</th>"
        "</tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table></div>"
    )


def render_colaborador(report: dict) -> str:
    person = report["person"]
    parts = ['<section class="block" id="person">']
    parts.append(f'<p class="stat" id="own-tokens">{person["tokens"]} tokens no mês</p>')
    if person.get("notice"):
        parts.append(f'<p class="note" id="limit-notice">{escape(person["notice"])}</p>')
    else:
        parts.append(
            '<p class="stat" id="limit-counter">'
            f'Limite do mês (rota forte): {person["spent_strong_tokens"]} / '
            f'{person["effective_limit_tokens"]} tokens ({person["percent"]}%)'
            "</p>"
        )
    if person.get("state"):
        parts.append(f'<p class="note" id="limit-state">{escape(person["state"])}</p>')
    if person.get("warning"):
        parts.append(f'<p class="note" id="limit-warning">{escape(person["warning"])}</p>')
    parts.append(f'<p class="routes" id="own-routes">{_routes(person["turns"])}</p>')
    parts.append("</section>")
    parts.append('<section class="block"><h2>Turnos</h2>')
    if report["events"]:
        parts.append(_own_events(report["events"]))
    else:
        parts.append('<p class="empty">Nenhum turno neste mês.</p>')
    parts.append("</section>")
    return "".join(parts)


def _own_events(events: list) -> str:
    rows = []
    for event in events:
        rows.append(
            "<tr>"
            f'<td class="num">{escape(event["when"])}</td>'
            f"<td>{escape(event['event_label'])}</td>"
            f"<td>{escape(event['route_label'])}</td>"
            f"<td>{escape(event['route_reason'])}</td>"
            f"<td>{escape(event['model_id'])}</td>"
            f'<td class="num">{escape(event["tokens_label"])}</td>'
            "</tr>"
        )
    return (
        '<div class="table-scroll"><table class="wide"><thead><tr>'
        "<th>Quando</th><th>Tipo</th><th>Rota</th><th>Motivo</th><th>Modelo</th><th>Tokens</th>"
        "</tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table></div>"
    )


def _models(models: list) -> str:
    rows = []
    for model in models:
        count = sum(model["turns"].values())
        rows.append(
            "<tr>"
            f"<td>{escape(model['model_id'])}</td>"
            f'<td class="num">{model["tokens"]}</td>'
            f'<td class="num">{escape(model["cost_label"])}</td>'
            f'<td class="num">{count}</td>'
            "</tr>"
        )
    return (
        '<div class="table-scroll"><table><thead><tr>'
        "<th>Modelo</th><th>Tokens</th><th>Custo</th><th>Turnos</th>"
        "</tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table></div>"
    )


def _events(events: list) -> str:
    rows = []
    for event in events:
        rows.append(
            "<tr>"
            f'<td class="num">{escape(event["when"])}</td>'
            f"<td>{escape(event['name'])}</td>"
            f"<td>{escape(event['sector'])}</td>"
            f"<td>{escape(event['event_label'])}</td>"
            f"<td>{escape(event['route_label'])}</td>"
            f"<td>{escape(event['route_reason'])}</td>"
            f"<td>{escape(event['model_id'])}</td>"
            f'<td class="num">{escape(event["tokens_label"])}</td>'
            f'<td class="num">{escape(event["cost_label"])}</td>'
            "</tr>"
        )
    return (
        '<div class="table-scroll"><table class="wide"><thead><tr>'
        "<th>Quando</th><th>Quem</th><th>Setor</th><th>Tipo</th><th>Rota</th>"
        "<th>Motivo</th><th>Modelo</th><th>Tokens</th><th>Custo</th>"
        "</tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table></div>"
    )


SHELL = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>__TITLE__</title>
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    :root {
      --color-paper: #f5f5f5;
      --color-ink: #2d3142;
      --color-muted: #4f5d75;
      --color-accent: #bf4520;
      --font-sans: "Geist", system-ui, sans-serif;
      --font-serif: "Instrument Serif", "Noto Serif", serif;
      --font-mono: "Geist Mono", ui-monospace, monospace;
    }
    body {
      font-family: var(--font-sans);
      background: var(--color-paper);
      color: var(--color-ink);
      font-size: 15px;
      line-height: 1.45;
    }
    .wrap {
      width: min(1120px, 100%);
      margin: 0 auto;
      padding: 28px 28px 48px;
      min-width: 0;
    }
    .eyebrow {
      font-family: var(--font-mono);
      font-size: 0.66rem;
      font-weight: 500;
      letter-spacing: 0.18em;
      text-transform: uppercase;
      color: var(--color-muted);
      margin-bottom: 0.4rem;
    }
    h1, h2 {
      font-family: var(--font-serif);
      font-weight: 400;
      letter-spacing: -0.02em;
      line-height: 1.15;
    }
    h1 { font-size: 2rem; margin-bottom: 1rem; }
    h2 { font-size: 1.45rem; margin-bottom: 0.6rem; }
    h3 { font-size: 1rem; font-weight: 600; margin-bottom: 0.25rem; }
    .safety {
      max-width: 68ch;
      padding-left: 0.9rem;
      border-left: 3px solid var(--color-accent);
      margin-bottom: 1.25rem;
    }
    .month { margin-bottom: 1.25rem; }
    .month label {
      font-family: var(--font-mono);
      font-size: 0.72rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--color-muted);
      margin-right: 0.5rem;
    }
    input[type="month"] {
      font-family: var(--font-sans);
      color: var(--color-ink);
      background: var(--color-paper);
      border: 1px solid var(--color-muted);
      border-radius: 4px;
      padding: 0.3rem 0.45rem;
    }
    input[type="month"]:focus { outline: 2px solid var(--color-accent); outline-offset: 1px; }
    .block { margin-bottom: 1.5rem; min-width: 0; }
    .sector { margin: 0 0 1rem; min-width: 0; }
    .stat { margin: 0.15rem 0; }
    .num { font-family: var(--font-mono); }
    .routes, .who { color: var(--color-muted); }
    .who { font-size: 0.85rem; margin-left: 0.35rem; }
    .note, .empty {
      font-family: var(--font-serif);
      font-style: italic;
      font-size: 1.15rem;
      margin-top: 0.3rem;
    }
    .edit { margin-top: 0.45rem; }
    .edit input[type="number"], td input[type="number"] {
      font-family: var(--font-mono);
      width: 7.5rem;
      color: var(--color-ink);
      background: var(--color-paper);
      border: 1px solid var(--color-muted);
      border-radius: 4px;
      padding: 0.25rem 0.4rem;
    }
    button {
      font-family: var(--font-sans);
      color: var(--color-paper);
      background: var(--color-ink);
      border: 0;
      border-radius: 4px;
      padding: 0.3rem 0.6rem;
      cursor: pointer;
    }
    .form-error { color: var(--color-accent); min-height: 1.2em; margin: 0 0 0.6rem; }
    .table-scroll { width: 100%; max-width: 100%; overflow-x: auto; margin-top: 0.45rem; }
    table { border-collapse: collapse; width: max-content; min-width: 100%; }
    th, td { text-align: left; padding: 0.3rem 0.85rem 0.3rem 0; white-space: nowrap; vertical-align: baseline; }
    th { color: var(--color-muted); font-weight: 500; font-size: 0.78rem; }
  </style>
</head>
<body data-user-email="__EMAIL__" data-machine="__MACHINE__">
  <main class="wrap">
    __MENU__
    <p class="eyebrow">__EYEBROW__</p>
    <h1>__TITLE__</h1>
    <p class="safety">__SAFETY__</p>
    <p class="month"><label for="month">Mês</label><input id="month" type="month" value="__MONTH__"></p>
    <div id="painel">__PAINEL__</div>
  </main>
  <script>
    function esc(value) {
      return String(value == null ? "" : value).replace(/[&<>"']/g, function (ch) {
        return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[ch];
      });
    }
    function routes(turns) {
      return "número " + turns.numero + " · simples " + turns.simples + " · forte " + turns.forte;
    }
    function machineLine(data) {
      if (data.machine_notice) return '<p class="note" id="machine">' + esc(data.machine_notice) + "</p>";
      return '<p class="note" id="machine">Máquina no mês: ' + esc(data.machine_label) + "</p>";
    }
    function capLine(sector) {
      if (sector.cap_notice) return '<p class="note" id="cap-' + esc(sector.slug) + '">' + esc(sector.cap_notice) + "</p>";
      return '<p class="note" id="cap-' + esc(sector.slug) + '">Teto ' + sector.effective_cap_tokens + " · distribuído " + sector.distributed_tokens + " · reserva " + sector.reserve_tokens + "</p>";
    }
    function capForm(sector) {
      var value = sector.monthly_cap_tokens == null ? "" : String(sector.monthly_cap_tokens);
      return '<p class="edit"><label>Teto do setor <input id="cap-input-' + esc(sector.slug) + '" type="number" min="0" step="1" value="' + esc(value) + '"></label> <button type="button" data-save-cap="' + esc(sector.slug) + '">Salvar teto</button> <label>Bônus do mês <input data-sector-bonus="' + esc(sector.slug) + '" type="number" min="1" step="1"></label> <button type="button" data-save-sector-bonus="' + esc(sector.slug) + '">Subir teto do mês</button></p>';
    }
    function peopleTable(people, editable) {
      if (!people.length) return "";
      var html = '<div class="table-scroll"><table><thead><tr><th>Pessoa</th><th>Tokens</th><th>Custo</th><th>Número</th><th>Simples</th><th>Forte</th><th>Limite</th></tr></thead><tbody>';
      people.forEach(function (person) {
        var label = esc(person.percent_label || "sem limite");
        var limitCell = '<span class="num">' + label + "</span>";
        if (editable) {
          var value = person.monthly_limit_tokens == null ? "" : String(person.monthly_limit_tokens);
          limitCell += ' <input data-limit-for="' + esc(person.email) + '" type="number" min="0" step="1" value="' + esc(value) + '">';
          limitCell += ' <button type="button" data-save-limit="' + esc(person.email) + '">Salvar limite</button>';
          limitCell += ' <input data-bonus-for="' + esc(person.email) + '" type="number" min="1" step="1">';
          limitCell += ' <button type="button" data-save-bonus="' + esc(person.email) + '">Dar bônus</button>';
        }
        html += "<tr><td>" + esc(person.name) + ' <span class="who">' + esc(person.email) + "</span></td>";
        html += '<td class="num">' + person.tokens + "</td>";
        html += '<td class="num">' + esc(person.cost_label) + "</td>";
        html += '<td class="num">' + person.turns.numero + "</td>";
        html += '<td class="num">' + person.turns.simples + "</td>";
        html += '<td class="num">' + person.turns.forte + "</td>";
        html += "<td>" + limitCell + "</td></tr>";
      });
      return html + "</tbody></table></div>";
    }
    function renderPainel(data) {
      var role = data.viewer ? data.viewer.role : "admin";
      var html = '<p class="form-error" id="form-error"></p>';
      if (data.company) {
        html += '<section class="block" id="company"><h2>Empresa</h2>';
        html += '<p class="stat"><span class="num" id="company-tokens">' + data.company.tokens + '</span> tokens <span class="num" id="company-cost">' + esc(data.company.cost_label) + "</span></p>";
        html += '<p class="routes" id="company-routes">' + routes(data.company.turns) + "</p>";
        html += '<p class="note">A empresa não tem teto.</p>';
        html += "</section>";
      }
      if (data.estimated_simples_label) {
        html += '<section class="block" id="estimated"><h2>Economia estimada</h2>';
        html += '<p id="estimated-simples">Rota simples: ' + esc(data.estimated_simples_label) + "</p>";
        html += '<p id="estimated-numero">Rota de número: ' + esc(data.estimated_numero_label) + "</p>";
        html += '<p id="estimated-gross">Total bruto: ' + esc(data.estimated_gross_label) + "</p>";
        if (data.estimated_net_label) html += '<p id="estimated-net">Saldo estimado: ' + esc(data.estimated_net_label) + "</p>";
        html += machineLine(data);
        html += "</section>";
      }
      html += '<section class="block"><h2>' + (role === "gestor" ? "Setor" : "Setores") + "</h2>";
      data.sectors.forEach(function (sector) {
        html += '<article class="sector" id="sector-' + esc(sector.slug) + '"><h3>' + esc(sector.name) + "</h3>";
        html += '<p class="stat"><span class="num">' + sector.tokens + '</span> tokens <span class="num">' + esc(sector.cost_label) + "</span></p>";
        html += '<p class="routes">' + routes(sector.turns) + "</p>";
        html += capLine(sector);
        if (role === "admin") html += capForm(sector);
        if (sector.notice) html += '<p class="empty">' + esc(sector.notice) + "</p>";
        html += peopleTable(sector.people, role === "gestor");
        html += "</article>";
      });
      html += '</section><section class="block"><h2>Modelos</h2>';
      if (!data.models.length) {
        html += '<p class="empty">Nenhum modelo neste mês.</p>';
      } else {
        html += '<div class="table-scroll"><table><thead><tr><th>Modelo</th><th>Tokens</th><th>Custo</th><th>Turnos</th></tr></thead><tbody>';
        data.models.forEach(function (model) {
          var count = model.turns.numero + model.turns.simples + model.turns.forte;
          html += "<tr><td>" + esc(model.model_id) + '</td><td class="num">' + model.tokens + '</td><td class="num">' + esc(model.cost_label) + '</td><td class="num">' + count + "</td></tr>";
        });
        html += "</tbody></table></div>";
      }
      html += '</section><section class="block"><h2>Registros</h2>';
      if (!data.events.length) {
        html += '<p class="empty">Nenhum registro neste mês.</p>';
      } else {
        html += '<div class="table-scroll"><table class="wide"><thead><tr><th>Quando</th><th>Quem</th><th>Setor</th><th>Tipo</th><th>Rota</th><th>Motivo</th><th>Modelo</th><th>Tokens</th><th>Custo</th></tr></thead><tbody>';
        data.events.forEach(function (event) {
          html += '<tr><td class="num">' + esc(event.when) + "</td><td>" + esc(event.name) + "</td><td>" + esc(event.sector) + "</td><td>" + esc(event.event_label) + "</td><td>" + esc(event.route_label) + "</td><td>" + esc(event.route_reason) + "</td><td>" + esc(event.model_id) + '</td><td class="num">' + esc(event.tokens_label) + '</td><td class="num">' + esc(event.cost_label) + "</td></tr>";
        });
        html += "</tbody></table></div>";
      }
      html += "</section>";
      return html;
    }
    function authQuery() {
      var params = new URLSearchParams();
      var email = document.body.dataset.userEmail || "";
      if (email) params.set("user_email", email);
      return params;
    }
    function showError(message) {
      var el = document.getElementById("form-error");
      if (el) el.textContent = message;
    }
    function reloadPainel() {
      var params = authQuery();
      params.set("month", document.getElementById("month").value);
      var machine = document.body.dataset.machine || "";
      if (machine) params.set("machine_monthly_usd", machine);
      return fetch("/api/uso?" + params.toString()).then(function (response) {
        if (!response.ok) return;
        return response.json().then(function (data) {
          document.getElementById("painel").innerHTML = renderPainel(data);
          var url = new URL(window.location.href);
          url.searchParams.set("month", data.month);
          history.replaceState(null, "", url);
        });
      });
    }
    function wholeTokens(raw) {
      var text = String(raw == null ? "" : raw).trim();
      if (!/^\\d+$/.test(text)) return null;
      return Number(text);
    }
    function putJson(url, body, method) {
      var params = authQuery();
      return fetch(url + "?" + params.toString(), {
        method: method || "PUT",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(body)
      }).then(function (response) {
        return response.json().then(function (data) {
          if (!response.ok) {
            showError(data.detail || "Não deu para salvar.");
            return;
          }
          return reloadPainel();
        });
      });
    }
    document.getElementById("month").addEventListener("change", reloadPainel);
    document.getElementById("painel").addEventListener("click", function (event) {
      var capBtn = event.target.closest("[data-save-cap]");
      if (capBtn) {
        var slug = capBtn.getAttribute("data-save-cap");
        var capInput = document.getElementById("cap-input-" + slug);
        var cap = wholeTokens(capInput ? capInput.value : "");
        if (cap == null) {
          showError("Informe um número inteiro de tokens.");
          return;
        }
        putJson("/api/setores/" + encodeURIComponent(slug) + "/teto", {monthly_cap_tokens: cap});
        return;
      }
      var sectorBonus = event.target.closest("[data-save-sector-bonus]");
      if (sectorBonus) {
        var bonusSlug = sectorBonus.getAttribute("data-save-sector-bonus");
        var sectorInput = document.querySelector('[data-sector-bonus="' + bonusSlug + '"]');
        var sectorTokens = wholeTokens(sectorInput ? sectorInput.value : "");
        if (sectorTokens == null || sectorTokens <= 0) {
          showError("Informe um bônus maior que zero.");
          return;
        }
        putJson("/api/setores/" + encodeURIComponent(bonusSlug) + "/bonus", {tokens: sectorTokens, month: document.getElementById("month").value}, "POST");
        return;
      }
      var bonusBtn = event.target.closest("[data-save-bonus]");
      if (bonusBtn) {
        var bonusEmail = bonusBtn.getAttribute("data-save-bonus");
        var bonusInput = document.querySelector('[data-bonus-for="' + bonusEmail + '"]');
        var bonusTokens = wholeTokens(bonusInput ? bonusInput.value : "");
        if (bonusTokens == null || bonusTokens <= 0) {
          showError("Informe um bônus maior que zero.");
          return;
        }
        putJson("/api/pessoas/" + encodeURIComponent(bonusEmail) + "/bonus", {tokens: bonusTokens, month: document.getElementById("month").value}, "POST");
        return;
      }
      var limitBtn = event.target.closest("[data-save-limit]");
      if (!limitBtn) return;
      var email = limitBtn.getAttribute("data-save-limit");
      var limitInput = document.querySelector('[data-limit-for="' + email + '"]');
      var raw = limitInput ? String(limitInput.value).trim() : "";
      var payload = {monthly_limit_tokens: raw === "" ? null : wholeTokens(raw)};
      if (raw !== "" && payload.monthly_limit_tokens == null) {
        showError("Informe um número inteiro de tokens.");
        return;
      }
      putJson("/api/pessoas/" + encodeURIComponent(email) + "/limite", payload);
    });
  </script>
</body>
</html>
"""

COLAB_SHELL = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Seu uso</title>
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    :root {
      --color-paper: #f5f5f5;
      --color-ink: #2d3142;
      --color-muted: #4f5d75;
      --color-accent: #bf4520;
      --font-sans: "Geist", system-ui, sans-serif;
      --font-serif: "Instrument Serif", "Noto Serif", serif;
      --font-mono: "Geist Mono", ui-monospace, monospace;
    }
    body {
      font-family: var(--font-sans);
      background: var(--color-paper);
      color: var(--color-ink);
      font-size: 15px;
      line-height: 1.45;
    }
    .wrap {
      width: min(1120px, 100%);
      margin: 0 auto;
      padding: 28px 28px 48px;
      min-width: 0;
    }
    .eyebrow {
      font-family: var(--font-mono);
      font-size: 0.66rem;
      font-weight: 500;
      letter-spacing: 0.18em;
      text-transform: uppercase;
      color: var(--color-muted);
      margin-bottom: 0.4rem;
    }
    h1, h2 {
      font-family: var(--font-serif);
      font-weight: 400;
      letter-spacing: -0.02em;
      line-height: 1.15;
    }
    h1 { font-size: 2rem; margin-bottom: 1rem; }
    h2 { font-size: 1.45rem; margin-bottom: 0.6rem; }
    .safety {
      max-width: 68ch;
      padding-left: 0.9rem;
      border-left: 3px solid var(--color-accent);
      margin-bottom: 1.25rem;
    }
    .month { margin-bottom: 1.25rem; }
    .month label {
      font-family: var(--font-mono);
      font-size: 0.72rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--color-muted);
      margin-right: 0.5rem;
    }
    input[type="month"] {
      font-family: var(--font-sans);
      color: var(--color-ink);
      background: var(--color-paper);
      border: 1px solid var(--color-muted);
      border-radius: 4px;
      padding: 0.3rem 0.45rem;
    }
    input[type="month"]:focus { outline: 2px solid var(--color-accent); outline-offset: 1px; }
    .block { margin-bottom: 1.5rem; min-width: 0; }
    .stat { margin: 0.15rem 0; }
    .num { font-family: var(--font-mono); }
    .routes { color: var(--color-muted); }
    .note, .empty {
      font-family: var(--font-serif);
      font-style: italic;
      font-size: 1.15rem;
      margin-top: 0.3rem;
    }
    .table-scroll { width: 100%; max-width: 100%; overflow-x: auto; margin-top: 0.45rem; }
    table { border-collapse: collapse; width: max-content; min-width: 100%; }
    th, td { text-align: left; padding: 0.3rem 0.85rem 0.3rem 0; white-space: nowrap; vertical-align: baseline; }
    th { color: var(--color-muted); font-weight: 500; font-size: 0.78rem; }
  </style>
</head>
<body data-user-email="__EMAIL__" data-machine="__MACHINE__">
  <main class="wrap">
    __MENU__
    <p class="eyebrow">Colaborador</p>
    <h1>Seu uso</h1>
    <p class="safety">__SAFETY__</p>
    <p class="month"><label for="month">Mês</label><input id="month" type="month" value="__MONTH__"></p>
    <div id="painel">__PAINEL__</div>
  </main>
  <script>
    function esc(value) {
      return String(value == null ? "" : value).replace(/[&<>"']/g, function (ch) {
        return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[ch];
      });
    }
    function renderPainel(data) {
      var person = data.person;
      var html = '<section class="block" id="person">';
      html += '<p class="stat" id="own-tokens">' + person.tokens + " tokens no mês</p>";
      if (person.notice) {
        html += '<p class="note" id="limit-notice">' + esc(person.notice) + "</p>";
      } else {
        html += '<p class="stat" id="limit-counter">Limite do mês (rota forte): ' + person.spent_strong_tokens + " / " + person.effective_limit_tokens + " tokens (" + person.percent + "%)</p>";
      }
      if (person.state) html += '<p class="note" id="limit-state">' + esc(person.state) + "</p>";
      if (person.warning) html += '<p class="note" id="limit-warning">' + esc(person.warning) + "</p>";
      html += '<p class="routes" id="own-routes">número ' + person.turns.numero + " · simples " + person.turns.simples + " · forte " + person.turns.forte + "</p>";
      html += '</section><section class="block"><h2>Turnos</h2>';
      if (!data.events.length) {
        html += '<p class="empty">Nenhum turno neste mês.</p>';
      } else {
        html += '<div class="table-scroll"><table class="wide"><thead><tr><th>Quando</th><th>Tipo</th><th>Rota</th><th>Motivo</th><th>Modelo</th><th>Tokens</th></tr></thead><tbody>';
        data.events.forEach(function (event) {
          html += '<tr><td class="num">' + esc(event.when) + "</td><td>" + esc(event.event_label) + "</td><td>" + esc(event.route_label) + "</td><td>" + esc(event.route_reason) + "</td><td>" + esc(event.model_id) + '</td><td class="num">' + esc(event.tokens_label) + "</td></tr>";
        });
        html += "</tbody></table></div>";
      }
      html += "</section>";
      return html;
    }
    document.getElementById("month").addEventListener("change", function () {
      var params = new URLSearchParams();
      params.set("month", document.getElementById("month").value);
      var email = document.body.dataset.userEmail || "";
      if (email) params.set("user_email", email);
      fetch("/api/uso?" + params.toString()).then(function (response) {
        if (!response.ok) return;
        response.json().then(function (data) {
          document.getElementById("painel").innerHTML = renderPainel(data);
          var url = new URL(window.location.href);
          url.searchParams.set("month", data.month);
          history.replaceState(null, "", url);
        });
      });
    });
  </script>
</body>
</html>
"""


def render_registros(report: dict, *, user_email: str) -> str:
    role = report.get("viewer", {}).get("role", "admin")
    show_cost = role != "colaborador"
    shell = REGISTROS_SHELL if show_cost else REGISTROS_COLAB
    page = shell
    page = page.replace("__MENU__", _menu(report, user_email, active="registros"))
    page = page.replace("__EMAIL__", escape(user_email, quote=True))
    page = page.replace("__MONTH__", escape(report["month"]))
    page = page.replace("__TYPE__", _options(_TYPE_OPTIONS, report.get("event_type")))
    page = page.replace("__ROUTE__", _options(_ROUTE_OPTIONS, report.get("route")))
    page = page.replace("__ROWS__", _record_rows(report["events"], show_cost=show_cost))
    return page.replace("</body>", _MONTH_SCRIPT + "</body>", 1)


def _options(options, current) -> str:
    chosen = current or ""
    parts = []
    for value, label in options:
        selected = " selected" if value == chosen else ""
        parts.append(
            f'<option value="{escape(value, quote=True)}"{selected}>{escape(label)}</option>'
        )
    return "".join(parts)


def _record_rows(events, *, show_cost: bool) -> str:
    if not events:
        colspan = 9 if show_cost else 8
        return f'<tr><td colspan="{colspan}">Nenhum registro neste mês.</td></tr>'
    rows = []
    for event in events:
        cells = [
            escape(event["when"]),
            escape(event["name"]),
            escape(event["sector"]),
            escape(event["event_label"]),
            escape(event["route_label"]),
            escape(event["route_reason"]),
            escape(event["model_id"]),
            escape(event["tokens_label"]),
        ]
        if show_cost:
            cells.append(escape(event["cost_label"]))
        rows.append("<tr>" + "".join(f"<td>{cell}</td>" for cell in cells) + "</tr>")
    return "".join(rows)


_TYPE_OPTIONS = (
    ("", "Todos os tipos"),
    ("turn", "turno"),
    ("blocked_by_limit", "bloqueado por limite"),
    ("access_denied", "entrada recusada"),
    ("attachment_rejected", "anexo recusado"),
)
_ROUTE_OPTIONS = (
    ("", "Todas as rotas"),
    ("numero", "número"),
    ("simples", "simples"),
    ("forte", "forte"),
)

_REGISTROS_CSS = """
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    :root {
      --color-paper: #f5f5f5; --color-ink: #2d3142; --color-muted: #4f5d75; --color-accent: #bf4520;
      --font-sans: "Geist", system-ui, sans-serif; --font-serif: "Instrument Serif", serif;
      --font-mono: "Geist Mono", ui-monospace, monospace;
    }
    body { font-family: var(--font-sans); background: var(--color-paper); color: var(--color-ink); font-size: 15px; line-height: 1.45; }
    .wrap { width: min(1120px, 100%); margin: 0 auto; padding: 28px 28px 48px; min-width: 0; }
    h1 { font-family: var(--font-serif); font-weight: 400; font-size: 2rem; margin-bottom: 1rem; }
    a { color: var(--color-accent); }
    .filters { display: flex; flex-wrap: wrap; gap: 0.8rem; margin: 0.8rem 0 1rem; align-items: end; }
    label { font-family: var(--font-mono); font-size: 0.72rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--color-muted); display: block; margin-bottom: 0.25rem; }
    input, select { font-family: var(--font-sans); color: var(--color-ink); background: var(--color-paper); border: 1px solid var(--color-muted); border-radius: 4px; padding: 0.3rem 0.45rem; }
    .table-scroll { width: 100%; max-width: 100%; overflow-x: auto; }
    table { border-collapse: collapse; width: max-content; min-width: 100%; }
    th, td { text-align: left; padding: 0.3rem 0.85rem 0.3rem 0; white-space: nowrap; vertical-align: baseline; }
    th { color: var(--color-muted); font-weight: 500; font-size: 0.78rem; }
    .num { font-family: var(--font-mono); }
"""

_REGISTROS_HEAD = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Registros</title>
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet">
  <style>__CSS__</style>
</head>
<body data-user-email="__EMAIL__">
  <main class="wrap">
    __MENU__
    <h1>Registros</h1>
    <div class="filters">
      <p><label for="month">Mês</label><input id="month" type="month" value="__MONTH__"></p>
      <p><label for="event_type">Tipo</label><select id="event_type">__TYPE__</select></p>
      <p><label for="route">Rota</label><select id="route">__ROUTE__</select></p>
    </div>
    <div class="table-scroll">
      <table>
        <thead><tr>
          <th>Quando</th><th>Quem</th><th>Setor</th><th>Tipo</th><th>Rota</th><th>Motivo</th><th>Modelo</th><th>Tokens</th>__COST_HEAD__
        </tr></thead>
        <tbody id="rows">__ROWS__</tbody>
      </table>
    </div>
  </main>
"""


def _registros_shell(script: str, cost_head: str) -> str:
    page = _REGISTROS_HEAD.replace("__CSS__", _REGISTROS_CSS) + script
    return page.replace("__COST_HEAD__", cost_head)


REGISTROS_SHELL = _registros_shell(
    """
  <script>
    function esc(value) {
      return String(value == null ? "" : value).replace(/[&<>"']/g, function (ch) {
        return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[ch];
      });
    }
    function row(event) {
      return "<tr><td>" + esc(event.when) + "</td><td>" + esc(event.name) + "</td><td>" + esc(event.sector) + "</td><td>" + esc(event.event_label) + "</td><td>" + esc(event.route_label) + "</td><td>" + esc(event.route_reason) + "</td><td>" + esc(event.model_id) + "</td><td class=\\"num\\">" + esc(event.tokens_label) + "</td><td class=\\"num\\">" + esc(event.cost_label) + "</td></tr>";
    }
    function reloadRecords() {
      var params = new URLSearchParams();
      params.set("month", document.getElementById("month").value);
      var kind = document.getElementById("event_type").value;
      var route = document.getElementById("route").value;
      var email = document.body.dataset.userEmail || "";
      if (email) params.set("user_email", email);
      if (kind) params.set("event_type", kind);
      if (route) params.set("route", route);
      var url = new URL(window.location.href);
      ["month", "event_type", "route"].forEach(function (key) { url.searchParams.delete(key); });
      params.forEach(function (value, key) { if (key !== "user_email") url.searchParams.set(key, value); });
      history.replaceState(null, "", url);
      fetch("/api/registros?" + params.toString()).then(function (response) {
        if (!response.ok) return;
        response.json().then(function (data) {
          var html = data.events.length ? data.events.map(row).join("") : '<tr><td colspan="9">Nenhum registro neste mês.</td></tr>';
          document.getElementById("rows").innerHTML = html;
        });
      });
    }
    document.getElementById("month").addEventListener("change", reloadRecords);
    document.getElementById("event_type").addEventListener("change", reloadRecords);
    document.getElementById("route").addEventListener("change", reloadRecords);
  </script>
</body>
</html>
""",
    "<th>Custo</th>",
)

REGISTROS_COLAB = _registros_shell(
    """
  <script>
    function esc(value) {
      return String(value == null ? "" : value).replace(/[&<>"']/g, function (ch) {
        return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[ch];
      });
    }
    function row(event) {
      return "<tr><td>" + esc(event.when) + "</td><td>" + esc(event.name) + "</td><td>" + esc(event.sector) + "</td><td>" + esc(event.event_label) + "</td><td>" + esc(event.route_label) + "</td><td>" + esc(event.route_reason) + "</td><td>" + esc(event.model_id) + "</td><td class=\\"num\\">" + esc(event.tokens_label) + "</td></tr>";
    }
    function reloadRecords() {
      var params = new URLSearchParams();
      params.set("month", document.getElementById("month").value);
      var kind = document.getElementById("event_type").value;
      var route = document.getElementById("route").value;
      var email = document.body.dataset.userEmail || "";
      if (email) params.set("user_email", email);
      if (kind) params.set("event_type", kind);
      if (route) params.set("route", route);
      var url = new URL(window.location.href);
      ["month", "event_type", "route"].forEach(function (key) { url.searchParams.delete(key); });
      params.forEach(function (value, key) { if (key !== "user_email") url.searchParams.set(key, value); });
      history.replaceState(null, "", url);
      fetch("/api/registros?" + params.toString()).then(function (response) {
        if (!response.ok) return;
        response.json().then(function (data) {
          var html = data.events.length ? data.events.map(row).join("") : '<tr><td colspan="8">Nenhum registro neste mês.</td></tr>';
          document.getElementById("rows").innerHTML = html;
        });
      });
    }
    document.getElementById("month").addEventListener("change", reloadRecords);
    document.getElementById("event_type").addEventListener("change", reloadRecords);
    document.getElementById("route").addEventListener("change", reloadRecords);
  </script>
</body>
</html>
""",
    "",
)

