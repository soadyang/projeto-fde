from html import escape

from switch.usage import SAFETY


def render_page(report: dict, *, user_email: str, machine_query: str) -> str:
    page = SHELL
    page = page.replace("__SAFETY__", escape(SAFETY))
    page = page.replace("__EMAIL__", escape(user_email, quote=True))
    page = page.replace("__MACHINE__", escape(machine_query, quote=True))
    page = page.replace("__MONTH__", escape(report["month"]))
    page = page.replace("__PAINEL__", render_painel(report))
    return page


def render_painel(report: dict) -> str:
    company = report["company"]
    parts = [
        '<section class="block" id="company">',
        "<h2>Empresa</h2>",
        '<p class="stat">',
        f'<span class="num" id="company-tokens">{company["tokens"]}</span> tokens ',
        f'<span class="num" id="company-cost">{escape(company["cost_label"])}</span>',
        "</p>",
        f'<p class="routes" id="company-routes">{_routes(company["turns"])}</p>',
        '<p class="note">A empresa não tem teto.</p>',
        _machine(report),
        "</section>",
        '<section class="block"><h2>Setores</h2>',
    ]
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
        if sector["notice"]:
            parts.append(f'<p class="empty">{escape(sector["notice"])}</p>')
        parts.append(_people(sector["people"]))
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


def _people(people: list) -> str:
    if not people:
        return ""
    rows = []
    for person in people:
        turns = person["turns"]
        rows.append(
            "<tr>"
            f"<td>{escape(person['name'])} <span class=\"who\">{escape(person['email'])}</span></td>"
            f'<td class="num">{person["tokens"]}</td>'
            f'<td class="num">{escape(person["cost_label"])}</td>'
            f'<td class="num">{turns["numero"]}</td>'
            f'<td class="num">{turns["simples"]}</td>'
            f'<td class="num">{turns["forte"]}</td>'
            "</tr>"
        )
    return (
        '<div class="table-scroll"><table><thead><tr>'
        "<th>Pessoa</th><th>Tokens</th><th>Custo</th>"
        "<th>Número</th><th>Simples</th><th>Forte</th>"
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
  <title>Uso da empresa</title>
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
    .table-scroll { width: 100%; max-width: 100%; overflow-x: auto; margin-top: 0.45rem; }
    table { border-collapse: collapse; width: max-content; min-width: 100%; }
    th, td { text-align: left; padding: 0.3rem 0.85rem 0.3rem 0; white-space: nowrap; vertical-align: baseline; }
    th { color: var(--color-muted); font-weight: 500; font-size: 0.78rem; }
  </style>
</head>
<body data-user-email="__EMAIL__" data-machine="__MACHINE__">
  <main class="wrap">
    <p class="eyebrow">Administrador</p>
    <h1>Uso da empresa</h1>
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
    function peopleTable(people) {
      if (!people.length) return "";
      var html = '<div class="table-scroll"><table><thead><tr><th>Pessoa</th><th>Tokens</th><th>Custo</th><th>Número</th><th>Simples</th><th>Forte</th></tr></thead><tbody>';
      people.forEach(function (person) {
        html += "<tr><td>" + esc(person.name) + ' <span class="who">' + esc(person.email) + "</span></td>";
        html += '<td class="num">' + person.tokens + "</td>";
        html += '<td class="num">' + esc(person.cost_label) + "</td>";
        html += '<td class="num">' + person.turns.numero + "</td>";
        html += '<td class="num">' + person.turns.simples + "</td>";
        html += '<td class="num">' + person.turns.forte + "</td></tr>";
      });
      return html + "</tbody></table></div>";
    }
    function renderPainel(data) {
      var html = '<section class="block" id="company"><h2>Empresa</h2>';
      html += '<p class="stat"><span class="num" id="company-tokens">' + data.company.tokens + '</span> tokens <span class="num" id="company-cost">' + esc(data.company.cost_label) + "</span></p>";
      html += '<p class="routes" id="company-routes">' + routes(data.company.turns) + "</p>";
      html += '<p class="note">A empresa não tem teto.</p>';
      html += machineLine(data);
      html += '</section><section class="block"><h2>Setores</h2>';
      data.sectors.forEach(function (sector) {
        html += '<article class="sector" id="sector-' + esc(sector.slug) + '"><h3>' + esc(sector.name) + "</h3>";
        html += '<p class="stat"><span class="num">' + sector.tokens + '</span> tokens <span class="num">' + esc(sector.cost_label) + "</span></p>";
        html += '<p class="routes">' + routes(sector.turns) + "</p>";
        if (sector.notice) html += '<p class="empty">' + esc(sector.notice) + "</p>";
        html += peopleTable(sector.people);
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
    document.getElementById("month").addEventListener("change", function (event) {
      var params = new URLSearchParams();
      params.set("month", event.target.value);
      var email = document.body.dataset.userEmail || "";
      var machine = document.body.dataset.machine || "";
      if (email) params.set("user_email", email);
      if (machine) params.set("machine_monthly_usd", machine);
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
