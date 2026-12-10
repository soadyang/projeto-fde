"""Contraste dos tokens de cor do DESIGN.md (plano showcase-visual-proprio, S1).

Lê o frontmatter do DESIGN.md na raiz sem dependência nova: só o subconjunto
`chave: "#RRGGBB"` em `colors:` e `prop: "{colors.x}"` em `components:`.
Contraste conforme WCAG 2.2: texto 4,5:1, foco (não-texto) 3:1.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

DESIGN_MD = Path(__file__).resolve().parent.parent / "DESIGN.md"

REQUIRED_KEYS = (
    "accent",
    "on-accent",
    "accent-2",
    "sidebar",
    "sidebar-text",
    "sidebar-text-muted",
    "light-canvas",
    "light-surface",
    "light-text",
    "light-text-secondary",
    "light-border",
    "light-focus",
    "light-success",
    "light-error",
    "light-warning",
    "dark-canvas",
    "dark-surface",
    "dark-surface-raised",
    "dark-text",
    "dark-text-secondary",
    "dark-border",
    "dark-focus",
    "dark-success",
    "dark-error",
    "dark-warning",
    # Escala do limite (versão da banca, porta 7)
    "light-limit-low",
    "light-limit-mid",
    "light-limit-high",
    "light-limit-low-bg",
    "light-limit-mid-bg",
    "light-limit-high-bg",
    "dark-limit-low",
    "dark-limit-mid",
    "dark-limit-high",
    "dark-limit-low-bg",
    "dark-limit-mid-bg",
    "dark-limit-high-bg",
)

# (texto, fundo): mínimo 4,5:1
TEXT_PAIRS = (
    ("light-text", "light-surface"),
    ("light-text-secondary", "light-surface"),
    ("light-success", "light-surface"),
    ("light-error", "light-surface"),
    ("light-text", "light-canvas"),
    ("on-accent", "accent"),
    ("sidebar-text", "sidebar"),
    ("accent", "sidebar"),
    ("dark-text", "dark-surface"),
    ("dark-text-secondary", "dark-surface"),
    ("accent", "dark-surface"),
    ("dark-success", "dark-surface"),
    ("dark-error", "dark-surface"),
    # Tons de categoria (S3): texto de tag e ícone de pastilha
    ("light-tone-amber", "light-surface"),
    ("light-tone-orange", "light-surface"),
    ("light-tone-slate", "light-surface"),
    ("dark-tone-slate", "dark-surface"),
    ("accent-2", "dark-surface"),
    # Estado sobre o próprio fundo (tag, alerta) e texto sobre a seleção amarelada (S3)
    ("light-error", "light-error-bg"),
    ("light-success", "light-success-bg"),
    ("light-warning", "light-warning-bg"),
    ("dark-error", "dark-error-bg"),
    ("dark-success", "dark-success-bg"),
    ("dark-warning", "dark-warning-bg"),
    ("light-text-secondary", "light-accent-bg"),
    ("light-success", "light-accent-bg"),
    ("dark-text-secondary", "dark-accent-bg"),
    ("dark-success", "dark-accent-bg"),
    ("accent", "dark-accent-bg"),
    # Escala do limite (versão da banca, porta 7): texto e barra sobre a superfície, o canvas e o fundo da etiqueta
    ("light-limit-low", "light-surface"),
    ("light-limit-low", "light-canvas"),
    ("light-limit-low", "light-limit-low-bg"),
    ("light-limit-mid", "light-surface"),
    ("light-limit-mid", "light-canvas"),
    ("light-limit-mid", "light-limit-mid-bg"),
    ("light-limit-high", "light-surface"),
    ("light-limit-high", "light-canvas"),
    ("light-limit-high", "light-limit-high-bg"),
    ("dark-limit-low", "dark-surface"),
    ("dark-limit-low", "dark-canvas"),
    ("dark-limit-low", "dark-limit-low-bg"),
    ("dark-limit-mid", "dark-surface"),
    ("dark-limit-mid", "dark-canvas"),
    ("dark-limit-mid", "dark-limit-mid-bg"),
    ("dark-limit-high", "dark-surface"),
    ("dark-limit-high", "dark-canvas"),
    ("dark-limit-high", "dark-limit-high-bg"),
)

# (tom, fundo): o tom como texto sobre a tinta de 16% dele, pousada no fundo (Tag, contador,
# pastilha). Mínimo 4,5:1.
TINT_ALPHA = 0.16
TONE_ON_TINT_PAIRS = (
    ("light-text", "light-surface"),
    ("light-text", "light-canvas"),
    ("light-tone-amber", "light-surface"),
    ("light-tone-amber", "light-canvas"),
    ("light-tone-orange", "light-surface"),
    ("light-tone-orange", "light-canvas"),
    ("light-tone-slate", "light-surface"),
    ("light-tone-slate", "light-canvas"),
    ("accent", "dark-surface"),
    ("accent", "dark-canvas"),
    ("accent-2", "dark-surface"),
    ("accent-2", "dark-canvas"),
    ("dark-tone-slate", "dark-surface"),
    ("dark-tone-slate", "dark-canvas"),
)

# (foco, fundo): mínimo 3:1
FOCUS_PAIRS = (
    ("light-focus", "light-surface"),
    ("dark-focus", "dark-surface"),
)

TEXT_MIN = 4.5
NON_TEXT_MIN = 3.0

HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")
REF = re.compile(r"^\{colors\.([a-z0-9-]+)\}$")


def parse_frontmatter(text: str) -> tuple[dict[str, str], dict[str, dict[str, str]]]:
    """Devolve (colors, components) do frontmatter YAML do DESIGN.md."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("DESIGN.md sem frontmatter: a primeira linha precisa ser ---")
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise ValueError("frontmatter do DESIGN.md sem o --- de fechamento") from exc

    colors: dict[str, str] = {}
    components: dict[str, dict[str, str]] = {}
    section = None
    component = None
    for raw in lines[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        key, _, value = raw.strip().partition(":")
        value = value.split(" #", 1)[0].strip().strip('"').strip("'")
        if indent == 0:
            section = key
            component = None
        elif section == "colors" and indent == 2:
            colors[key] = value
        elif section == "components" and indent == 2:
            component = key
            components[component] = {}
        elif section == "components" and indent == 4 and component:
            components[component][key] = value
    return colors, components


TYPOGRAPHY_ROLES = ("display", "headline", "title", "body", "label")
TYPOGRAPHY_PROPS = ("fontFamily", "fontSize", "fontWeight")


def parse_typography(text: str) -> dict[str, dict[str, str]]:
    """Devolve os papéis de `typography:` do frontmatter (S2, critério 15)."""
    lines = text.splitlines()
    end = lines.index("---", 1)
    roles: dict[str, dict[str, str]] = {}
    section = None
    role = None
    for raw in lines[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        key, _, value = raw.strip().partition(":")
        value = value.split(" #", 1)[0].strip().strip('"').strip("'")
        if indent == 0:
            section = key
        elif section == "typography" and indent == 2:
            role = key
            roles[role] = {}
        elif section == "typography" and indent == 4 and role:
            roles[role][key] = value
    return roles


def typography_failures(roles: dict[str, dict[str, str]]) -> list[str]:
    out = []
    for role in TYPOGRAPHY_ROLES:
        if role not in roles:
            out.append(f"typography.{role}: falta no frontmatter")
            continue
        for prop in TYPOGRAPHY_PROPS:
            if not roles[role].get(prop):
                out.append(f"typography.{role}.{prop}: falta")
    return out


def luminance(hex_color: str) -> float:
    channels = [int(hex_color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(a: str, b: str) -> float:
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def key_failures(colors: dict[str, str]) -> list[str]:
    out = []
    for key in REQUIRED_KEYS:
        if key not in colors:
            out.append(f"{key}: falta no frontmatter")
        elif not HEX.match(colors[key]):
            out.append(f"{key}: {colors[key]!r} não é #RRGGBB")
    return out


def pair_failures(colors: dict[str, str], pairs, minimum: float) -> list[str]:
    out = []
    for fg, bg in pairs:
        missing = [k for k in (fg, bg) if k not in colors]
        if missing:
            out.append(f"{fg} sobre {bg}: chave ausente ({', '.join(missing)})")
            continue
        ratio = contrast(colors[fg], colors[bg])
        if ratio < minimum:
            out.append(f"{fg} sobre {bg}: {ratio:.2f}:1, mínimo {minimum}:1")
    return out


def blend(fg: str, bg: str, alpha: float) -> str:
    """Cor de `fg` com opacidade `alpha` pousada sobre `bg`, como #RRGGBB."""
    f = [int(fg[i : i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * alpha + y * (1 - alpha)):02X}" for x, y in zip(f, b))


def tone_on_tint_failures(colors: dict[str, str], pairs=TONE_ON_TINT_PAIRS) -> list[str]:
    out = []
    for tone, base in pairs:
        missing = [k for k in (tone, base) if k not in colors]
        if missing:
            out.append(f"{tone} sobre a tinta dele em {base}: chave ausente ({', '.join(missing)})")
            continue
        ratio = contrast(colors[tone], blend(colors[tone], colors[base], TINT_ALPHA))
        if ratio < TEXT_MIN:
            out.append(f"{tone} sobre a tinta dele em {base}: {ratio:.2f}:1, mínimo {TEXT_MIN}:1")
    return out


def resolve(value: str, colors: dict[str, str]) -> str | None:
    match = REF.match(value)
    if match:
        return colors.get(match.group(1))
    return value if HEX.match(value) else None


def component_failures(colors: dict[str, str], components: dict[str, dict[str, str]]) -> list[str]:
    out = []
    for name, props in components.items():
        if "textColor" not in props or "backgroundColor" not in props:
            continue
        fg = resolve(props["textColor"], colors)
        bg = resolve(props["backgroundColor"], colors)
        if fg is None or bg is None:
            out.append(f"{name}: cor que não resolve ({props['textColor']} sobre {props['backgroundColor']})")
            continue
        ratio = contrast(fg, bg)
        if ratio < TEXT_MIN:
            out.append(f"{name}: {ratio:.2f}:1, mínimo {TEXT_MIN}:1")
    return out


def _frontmatter(colors: dict[str, str], components: str = "") -> str:
    body = "\n".join(f'  {k}: "{v}"' for k, v in colors.items())
    return f"---\nname: teste\ncolors:\n{body}\n{components}---\n"


# --- O DESIGN.md do repositório ---------------------------------------------


@pytest.fixture(scope="module")
def design():
    assert DESIGN_MD.exists(), "DESIGN.md não existe na raiz"
    return parse_frontmatter(DESIGN_MD.read_text(encoding="utf-8"))


def test_design_md_has_every_color_key_as_hex(design):
    colors, _ = design
    assert key_failures(colors) == []


def test_design_md_text_pairs_reach_4_5(design):
    colors, _ = design
    assert pair_failures(colors, TEXT_PAIRS, TEXT_MIN) == []


def test_design_md_focus_pairs_reach_3(design):
    colors, _ = design
    assert pair_failures(colors, FOCUS_PAIRS, NON_TEXT_MIN) == []


def test_design_md_components_have_readable_text(design):
    colors, components = design
    assert components, "DESIGN.md sem components:"
    assert component_failures(colors, components) == []


# --- A regra, provada nos dois lados do limite -------------------------------


def test_text_pair_at_4_54_passes():
    colors = {"light-text": "#767676", "light-surface": "#FFFFFF"}
    assert pair_failures(colors, [("light-text", "light-surface")], TEXT_MIN) == []


def test_text_pair_at_4_48_fails_naming_pair_and_ratio():
    colors = {"light-text": "#777777", "light-surface": "#FFFFFF"}
    assert pair_failures(colors, [("light-text", "light-surface")], TEXT_MIN) == [
        "light-text sobre light-surface: 4.48:1, mínimo 4.5:1"
    ]


def test_focus_below_3_fails_naming_pair():
    colors = {"light-focus": "#FFD60A", "light-surface": "#FFFFFF"}
    failures = pair_failures(colors, FOCUS_PAIRS[:1], NON_TEXT_MIN)
    assert len(failures) == 1 and failures[0].startswith("light-focus sobre light-surface")


def test_yellow_link_on_light_surface_fails_and_dark_text_passes():
    colors = {"accent": "#FFD60A", "light-text": "#141414", "light-surface": "#FFFFFF"}
    yellow = _frontmatter(
        colors,
        'components:\n  link-light:\n    textColor: "{colors.accent}"\n    backgroundColor: "{colors.light-surface}"\n',
    )
    dark = yellow.replace("{colors.accent}", "{colors.light-text}")
    assert component_failures(*parse_frontmatter(yellow))[0].startswith("link-light:")
    assert component_failures(*parse_frontmatter(dark)) == []


def test_missing_key_and_bad_hex_are_named():
    colors = {k: "#000000" for k in REQUIRED_KEYS if k != "accent-2"}
    colors["sidebar"] = "#111"
    parsed, _ = parse_frontmatter(_frontmatter(colors))
    assert key_failures(parsed) == [
        "accent-2: falta no frontmatter",
        "sidebar: '#111' não é #RRGGBB",
    ]


# --- Tipografia (S2) ---------------------------------------------------------


def test_design_md_has_every_typography_role():
    roles = parse_typography(DESIGN_MD.read_text(encoding="utf-8"))
    assert typography_failures(roles) == []


def test_missing_typography_role_and_prop_are_named():
    text = (
        "---\nname: teste\ntypography:\n"
        + "".join(
            f'  {r}:\n    fontFamily: "X"\n    fontSize: "1rem"\n    fontWeight: 400\n'
            for r in ("display", "headline", "title", "body")
        ).replace('  body:\n    fontFamily: "X"\n', "  body:\n")
        + "---\n"
    )
    assert typography_failures(parse_typography(text)) == [
        "typography.body.fontFamily: falta",
        "typography.label: falta no frontmatter",
    ]


# --- Formas (S3) -------------------------------------------------------------


def parse_rounded(text: str) -> dict[str, str]:
    lines = text.splitlines()
    end = lines.index("---", 1)
    out: dict[str, str] = {}
    section = None
    for raw in lines[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        key, _, value = raw.strip().partition(":")
        if indent == 0:
            section = key
        elif section == "rounded" and indent == 2:
            out[key] = value.strip().strip('"')
    return out


def rounded_failures(rounded: dict[str, str], components: dict[str, dict[str, str]]) -> list[str]:
    out = []
    for name, props in components.items():
        ref = props.get("rounded")
        if ref is None:
            continue
        match = re.match(r"^\{rounded\.([a-z0-9-]+)\}$", ref)
        if not match or match.group(1) not in rounded:
            out.append(f"{name}: rounded {ref!r} não existe em rounded:")
    return out


def test_design_md_component_radii_resolve():
    text = DESIGN_MD.read_text(encoding="utf-8")
    rounded = parse_rounded(text)
    _, components = parse_frontmatter(text)
    assert rounded, "DESIGN.md sem rounded:"
    for name in ("button-primary", "card-light", "input-light", "tag-light"):
        assert "rounded" in components.get(name, {}), f"{name} sem rounded"
    assert rounded_failures(rounded, components) == []


def test_unknown_radius_is_named():
    components = {"card": {"rounded": "{rounded.xl}"}}
    assert rounded_failures({"sm": "8px"}, components) == ["card: rounded '{rounded.xl}' não existe em rounded:"]


def test_design_md_tones_read_on_their_own_tint(design):
    colors, _ = design
    assert tone_on_tint_failures(colors) == []


def test_tone_too_light_for_its_tint_is_named():
    # O laranja de antes (#A84300) passava sobre a superfície e caía a 4,36:1 sobre a tinta no canvas.
    colors = {"light-tone-orange": "#A84300", "light-canvas": "#F4F4F2"}
    fails = tone_on_tint_failures(colors, (("light-tone-orange", "light-canvas"),))
    assert fails == ["light-tone-orange sobre a tinta dele em light-canvas: 4.36:1, mínimo 4.5:1"]


def test_pair_with_missing_key_is_named():
    fails = pair_failures({"light-text": "#141414"}, (("light-text", "light-accent-bg"),), TEXT_MIN)
    assert fails == ["light-text sobre light-accent-bg: chave ausente (light-accent-bg)"]


ANTD_BLUES = {"#1677FF", "#1890FF", "#4096FF", "#0958D9"}


def test_limit_low_blue_is_the_projects_not_antds(design):
    colors = design[0]
    for mode in ("light", "dark"):
        low = colors[f"{mode}-limit-low"].upper()
        assert low not in ANTD_BLUES, mode
        assert low != colors["accent"].upper(), mode
