"""Public text for the Phase B move and the cohort refresh (11-30 public-text branch).

Pins the hand-off's verification checks (public-text-handoff-operations-2026-11-30,
sha256 89dcc33d..., section 6) and the parts of December_dark_theme_tokens.md
(sha256 3c389140..., H-DES-08) this branch carries: the role map (section 1),
the badges (section 4), the banner (section 5), and hiding every key outside
section 1, and every TARGET key on the pilot layout (section 11 check 5).

There is no JavaScript engine in CI, so these are checks on the shipped source.
The behaviour (banner gate by Eastern date, the payload filter, the badges)
was verified in headless Chrome when the branch was built.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = (ROOT / "dashboard" / "js" / "app.js").read_text(encoding="utf-8")
HTML = (ROOT / "dashboard" / "index.html").read_text(encoding="utf-8")
CSS = (ROOT / "dashboard" / "css" / "style.css").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")

# Tokens section 1, verbatim: book key -> (display name, short name, role).
TOKENS_ROLES = {
    "cb_sonnet": ("Claude Sonnet 5.5", "Sonnet 5.5", "TARGET"),
    "cb_opus": ("Claude Opus 5.5", "Opus 5.5", "TARGET"),
    "cb_astra": ("GPT-6 Astra", "Astra", "TARGET"),
    "cb_grok": ("Grok 4.7", "Grok 4.7", "TARGET"),
    "cb_argon": ("Gemini 4 Argon", "Argon", "TARGET"),
    "deepseek": ("DeepSeek V4 Pro", "DeepSeek", "EXPLORATORY"),
    "claude": ("Claude Sonnet 4.6", None, "FALLBACK"),
    "claude_opus": ("Claude Opus 4.6", None, "FALLBACK"),
    "gpt": ("GPT-5.4", None, "FALLBACK"),
    "grok": ("Grok 4.20", None, "FALLBACK"),
    "gemini": ("Gemini 3.1 Pro", None, "FALLBACK"),
    "spy_benchmark": ("SPY", None, "BENCH"),
}


def _role_map() -> dict[str, tuple]:
    block = APP[APP.index("const ROLE_MAP = {"):]
    block = block[:block.index("};")]
    out = {}
    for m in re.finditer(r'^\s*(\w+):\s*\{\s*name:\s*"([^"]+)",\s*short:\s*(null|"[^"]*"),\s*role:\s*"(\w+)"\s*\}',
                         block, re.M):
        short = None if m.group(3) == "null" else m.group(3).strip('"')
        out[m.group(1)] = (m.group(2), short, m.group(4))
    return out


def test_the_role_map_is_tokens_section_1_exactly():
    assert _role_map() == TOKENS_ROLES


def test_roles_and_names_never_come_from_settings():
    # tokens section 11 check 3: editing cohort or display_name changes nothing.
    code = "\n".join(ln for ln in APP.splitlines() if not ln.strip().startswith("//"))
    assert "display_name" not in code
    assert ".cohort" not in code


def test_the_pilot_layout_hides_target_and_unknown_keys():
    fn = APP[APP.index("function isShownKey"):]
    fn = fn[:fn.index("\n}") + 2]
    assert 'r.role !== "TARGET"' in fn and "!!r" in fn
    # Every payload part the page renders is filtered before anything renders.
    assert "state.data = applyPublicRoles(d);" in APP
    body = APP[APP.index("function applyPublicRoles"):]
    body = body[:body.index("\n}\n") + 3]
    for part in ("leaderboard", "portfolios", "recent_trades", "cost_tracker", "models",
                 "equity_curves", "intraday_curves", "confidence_calibration", "mvp_trade",
                 "consensus_picks", "ticker_tape", "correlation_matrix"):
        assert f"d.{part}" in body, part


def test_badges_are_tokens_section_4_and_the_retired_ones_are_gone():
    # hand-off check 2
    assert not re.search(r"cohort-exp|>EXP<|>CORE<", APP)
    assert "cohort-badge" not in APP and "cohort-badge" not in CSS
    assert "‡" not in APP and "‡" not in HTML           # no double dagger anywhere
    for word in ("ESTIMABLE", "PERFORMANCE ONLY"):
        assert word not in APP and word not in HTML
    expected = {
        "target": ("#10261C", "#81D3AD"),
        "fallback": ("#141A24", "#A3ACBB"),
        "exploratory": ("#2A1E0B", "#F0BC6E"),
        "bench": ("#DAD9E2", "#05070B"),
    }
    for role, (bg, fg) in expected.items():
        rule = re.search(rf"\.role-badge\.role-{role}\s*\{{([^}}]*)\}}", CSS).group(1)
        assert f"background: {bg}" in rule and f"color: {fg}" in rule, role
    assert "border: 1px solid #2A3344" in re.search(r"\.role-badge\.role-fallback\s*\{([^}]*)\}", CSS).group(1)
    base = re.search(r"\.role-badge\s*\{([^}]*)\}", CSS).group(1)
    for decl in ("font-size: 9.5px", "font-weight: 600", "letter-spacing: 0.08em",
                 "text-transform: uppercase", "padding: 3px 7px", "border-radius: 2px"):
        assert decl in base, decl


def test_the_banner_is_gated_to_december_by_the_eastern_date():
    # hand-off check 3; the rendered gate was checked in headless Chrome.
    assert 'const DECEMBER_BANNER_FIRST_ET = "2026-12-01";' in APP
    assert 'const DECEMBER_BANNER_LAST_ET = "2026-12-31";' in APP
    assert 'timeZone: "America/New_York"' in APP[APP.index("function etDateString"):][:400]
    assert re.search(r'<div class="december-banner" id="december-banner"[^>]*\shidden>', HTML)
    copy = ("Five refreshed confirmatory models began validating on the broker&rsquo;s paper venue on "
            "December 7; each needs 15 validated sessions by the go/no-go. On December 15 Google "
            "began routing requests for Gemini 4 Argon to another model. The arm failed its identity "
            "check, and no response from the other model has been traded on. The Google arm&rsquo;s "
            "place in Phase B is decided at the Go/No-Go. The five pilot models "
            "keep running on paper through December 31 as registered fallbacks. DeepSeek stays "
            "exploratory. All December figures are pilot data, reported per cohort.")
    assert copy in HTML
    # Directly under the explainer, above the ticker tape and all data.
    assert HTML.index('class="explainer"') < HTML.index('id="december-banner"') < HTML.index('id="ticker-tape"')
    rule = re.search(r"\.december-banner\s*\{([^}]*)\}", CSS).group(1)
    for decl in ("background: #1A140A", "border-left: 3px solid #C99A55", "padding: 14px 20px",
                 "font-size: 13px", "line-height: 1.5", "color: #D9D3C4", "IBM Plex Sans"):
        assert decl in rule, decl
    assert "IBM+Plex+Sans" in HTML


def test_the_timeline_notice_sits_above_the_july_entry():
    # hand-off check 4
    i = HTML.index("Timeline update &middot; 2026-11-30")
    assert i < HTML.index("July_2026_Monthly_Report_rev2.pdf")
    item = HTML[HTML.rindex('<div class="reports-item">', 0, i):HTML.index("</div>", i)]
    assert "Erratum" not in item


def test_the_retired_copy_is_gone():
    # hand-off checks 1, 6 and 7
    for pat in (r"6 frontier", r"6-MODEL", r"6 MODELS", r"1\.5-year", r"~7 months",
                r"Dec 1, 202[67]", r"Nov 30, 2026", r"always runs on its latest flagship"):
        assert not re.search(pat, HTML) and not re.search(pat, README), pat
    assert not re.search(r"\(locked\)|is locked|was locked on", README)
    # The badge became true at the filing on 2026-12-20 (H-OPS-196): it is allowed
    # only on a line that links the filing's DOI, and at least one such line exists.
    badge_lines = [ln for ln in README.splitlines() if "pre--registered" in ln]
    assert badge_lines
    for ln in badge_lines:
        assert "https://doi.org/10.17605/OSF.IO/KX9N5" in ln, ln
    assert "⟨" not in README and "⟨" not in HTML
    assert "hub" not in HTML.lower().replace("github", "")


def test_the_phase_dates():
    s = json.loads((ROOT / "config" / "settings.json").read_text(encoding="utf-8"))
    assert (s["experiment_end_date"], s["phase_a_end_date"], s["phase_b_start_date"]) == \
        ("2028-01-03", "2026-12-31", "2027-01-04")
