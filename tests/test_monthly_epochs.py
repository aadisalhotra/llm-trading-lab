"""The monthly builder's epoch rule (hub H-OPS-100; epoch_label_wording_2026-12-10.md
section 3, with its amendment; hub H-OPS-102, H-OPS-105, H-OPS-110).

Pinned here:
  * epoch keys and the two shared readers: an epoch key reads only its epoch;
  * the epochs come from the ledger's closure and handover entries, with each
    epoch's capital from starting_capital for its mode, and every epoch agrees
    with its archived or current state file (a mismatch raises);
  * the builder-side role mapping, checked against the ledger;
  * the labels, byte for byte from Research's two files (open epochs from the
    amendment, closed ones from the original), and the files' ratified hashes;
  * rank groups: only the confirmatory arms' and the fallbacks' 12-07 epochs;
  * the validator rejects a mixed rank group, a rank outside a group, a rank
    not by the month's return, an unlabelled row and a point outside its epoch;
  * November 2026 builds under the rule: the pilot paper epoch's figures stop at
    its closure and equal the ledger's terminal values, the venue epoch starts
    from its own inception value, nothing is ranked, the 11-06 cash flag lands
    on the venue epoch only;
  * June 2026, a month before the rule, still rebuilds to its committed layer,
    under the reproduce-May comparison (tests/layer_compare.py): exact locally,
    float leaves within 1e-12 relative in CI only, reported as a warning
    (hub ruling 2026-10-24; H-OPS-112).
"""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
RULINGS = ROOT / "docs" / "ops" / "research_rulings"
LEDGER = ROOT / "scripts" / "phase_a_integrity_ledger.json"

from scripts import monthly_epochs as me  # noqa: E402
from tests import layer_compare  # noqa: E402
from src.analytics import epoch_keys as ek  # noqa: E402
from src.config_loader import load_settings  # noqa: E402

LABEL_FILES = {
    "closed": ("epoch_label_wording_2026-12-10.md",
               "354dd27b4ccddc8ea05622e7be43976617e1b75ac245d2665d86fee7dda4ce9e"),
    "open": ("epoch_label_wording_amendment_2026-12-10.md",
             "2bc7b74ce58e9fb347cde3f14ce46aa9509eb70cff4fc7a86d8a38d1e838b4c1"),
}


def ledger() -> dict:
    return json.loads(LEDGER.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- epoch keys
def test_epoch_keys_round_trip_and_bounds():
    k = ek.make_epoch_key("claude", "2026-11-06", "2026-12-04")
    assert k == "claude@2026-11-06..2026-12-04"
    assert ek.parse_epoch_key(k) == ("claude", "2026-11-06", "2026-12-04")
    assert ek.parse_epoch_key("claude@2026-12-07..").end is None
    assert ek.parse_epoch_key("claude") is None and ek.book_of(k) == "claude"
    assert ek.in_epoch("2026-11-06", k) and ek.in_epoch("2026-12-04", k)
    assert not ek.in_epoch("2026-11-05", k) and not ek.in_epoch("2026-12-07", k)
    assert ek.in_epoch("2026-01-01", "claude")
    for bad in ("claude@", "claude@2026-11-06", "@2026-11-06..", "c@2026-12-04..2026-11-06"):
        with pytest.raises(ValueError):
            ek.parse_epoch_key(bad)


def test_readers_return_only_the_epoch():
    from src.analytics.performance import load_eod_history
    from src.analytics.research_metrics import load_decision_records
    key = "claude@2026-11-06..2026-12-04"
    eod = load_eod_history(key)
    days = eod["date"].dt.strftime("%Y-%m-%d")
    assert days.min() >= "2026-11-06" and days.max() <= "2026-12-04" and len(eod) > 0
    assert float(eod["total_value"].iloc[0]) < 2100          # a $2,000 book, not $100,000
    recs = load_decision_records(key)
    assert recs and all("2026-11-06" <= r["date"] <= "2026-12-04" for r in recs)
    whole = load_decision_records("claude")
    assert len(whole) > len(recs)


# ---------------------------------------------------------------- the epochs
def test_epochs_from_the_ledger():
    eps = me.book_epochs(ledger(), load_settings())
    assert set(eps) == set(me.SNAPSHOTS) | set(me.CONFIRMATORY_ARMS) | set(me.EXPLORATORY_ARMS)
    c = eps["claude"]
    assert [(e.start, e.end, e.capital, e.venue) for e in c] == [
        ("2026-04-09", "2026-11-05", 100000.0, "internal paper"),
        ("2026-11-06", "2026-12-04", 2000.0, "broker paper"),
        ("2026-12-07", None, 2000.0, "internal paper")]
    assert [(e.start, e.end, e.capital) for e in eps["cb_argon"]] == [("2026-12-07", None, 2000.0)]
    assert [(e.start, e.end, e.capital) for e in eps["deepseek"]] == [("2026-04-09", None, 100000.0)]
    ranked = {e.key for es in eps.values() for e in es if e.rank_group}
    assert ranked == {f"{b}@2026-12-07.." for b in me.SNAPSHOTS + me.CONFIRMATORY_ARMS}
    assert len({e.rank_group for es in eps.values() for e in es if e.rank_group}) == 2


def test_a_state_file_that_disagrees_with_the_ledger_raises(tmp_path):
    import shutil
    shutil.copytree(ROOT / "data" / "state", tmp_path / "state")
    shutil.copytree(ROOT / "data" / "state_archive", tmp_path / "state_archive")
    p = tmp_path / "state_archive" / "venue_epoch_2026-12-04" / "gpt.json"
    st = json.loads(p.read_text(encoding="utf-8"))
    st["inception_value"] = 100000.0
    p.write_text(json.dumps(st), encoding="utf-8")
    with pytest.raises(ValueError, match="gpt"):
        me.book_epochs(ledger(), load_settings(), tmp_path)


def test_the_role_mapping_is_checked_against_the_ledger():
    led = copy.deepcopy(ledger())
    hand = next(e for e in led["operational_events"]["2026-12"]
                if e["id"] == "venue_path_handover_2026_12_06")
    hand["verify_after"]["venue_books"] = ["cb_sonnet", "cb_opus", "cb_astra", "cb_grok", "deepseek"]
    with pytest.raises(ValueError, match="confirmatory"):
        me.book_epochs(led, load_settings())


def test_a_book_with_no_role_is_refused():
    with pytest.raises(KeyError, match="no role"):
        me.month_epochs(ledger(), load_settings(), ["claude", "new_book"], "2026-12-01", "2026-12-31")


def test_spy_anchors_from_the_ledger():
    a = me.spy_anchors(ledger())
    assert a["2026-11-06"]["benchmark_value"] == 735.47998046875
    assert a["2026-12-07"]["benchmark_value"] == 722.6950073242188
    assert a["2026-04-09"]["source"] == "ledger:spy_benchmark_anchor"


# ------------------------------------------------------------------ labels
def test_ruling_files_are_the_ratified_ones():
    # The committed blobs are LF; a Windows checkout may hold them as CRLF.
    for name, sha in LABEL_FILES.values():
        body = (RULINGS / name).read_bytes().replace(b"\r\n", b"\n")
        assert hashlib.sha256(body).hexdigest() == sha


@pytest.mark.parametrize("state", ["open", "closed"])
def test_labels_are_verbatim(state):
    text = (RULINGS / LABEL_FILES[state][0]).read_text(encoding="utf-8")
    labels = [v for k, v in me.LABELS.items() if k[2] == state]
    assert labels and all(f"| {v} |" in text for v in labels)


def test_every_epoch_has_its_label_and_status():
    eps = me.book_epochs(ledger(), load_settings())
    assert eps["claude"][0].label.endswith("2026-04-09 to 2026-11-05 (closed; pilot data, exploratory)")
    assert eps["claude"][1].label.startswith("Pilot arms — venue validation")
    assert "from 2026-12-07" in eps["claude"][2].label
    assert eps["deepseek"][0].label.endswith("from 2026-04-09 (exploratory data)")
    assert all("validation month" not in e.label for e in eps["deepseek"])


# ---------------------------------------------------------------- validator
def _row(key, group, rank_group, rank, mret, start="2026-12-07", label=None):
    lab = label or me.LABELS[(group, "validation month", "open")]
    return {"model": key, "book": key.split("@")[0], "group": group, "label": lab,
            "rank_group": rank_group, "rank": rank, "monthly_return": mret,
            "cumulative_return_epoch": mret,
            "epoch": {"start": start, "end": None, "venue": "broker paper",
                      "inception_value_usd": 2000.0, "label": lab}}


def _layer(rows, series=None):
    return {"leaderboard": rows, "performance": {}, "profiles": [],
            "charts": {"equity_curve": {"series": series or {}}, "underwater": {"series": {}}}}


def test_validator_accepts_a_clean_table_and_catches_each_defect():
    from scripts import build_monthly_data_layer as b
    g = me.GROUP_CONFIRMATORY
    ok = [_row("cb_a@2026-12-07..", g, "G", 1, 0.02), _row("cb_b@2026-12-07..", g, "G", 2, 0.01)]
    assert b._epoch_validate(_layer(ok)) == []
    mixed = copy.deepcopy(ok)
    mixed[1]["epoch"]["start"] = "2026-11-06"
    assert any("mixes" in i for i in b._epoch_validate(_layer(mixed)))
    by_cum = copy.deepcopy(ok)
    by_cum[0]["rank"], by_cum[1]["rank"] = 2, 1
    assert any("month's return" in i for i in b._epoch_validate(_layer(by_cum)))
    outside = copy.deepcopy(ok)
    outside[0]["rank_group"] = None
    assert any("outside a rank group" in i for i in b._epoch_validate(_layer(outside)))
    unlabelled = copy.deepcopy(ok)
    unlabelled[0]["label"] = unlabelled[0]["epoch"]["label"] = "Confirmatory arms"
    assert any("not a ruled label" in i for i in b._epoch_validate(_layer(unlabelled)))
    early = _layer(ok, {"cb_a@2026-12-07..": [{"date": "2026-12-04"}]})
    assert any("outside its epoch" in i for i in b._epoch_validate(early))


# ------------------------------------------------------------ November build
@pytest.fixture(scope="module")
def november():
    """The November 2026 layer. The conservation audit is stubbed: November's
    certification waits on the interim months' (operational, not this rule)."""
    from scripts import build_monthly_data_layer as b
    orig = b._conservation_audit_block
    b._conservation_audit_block = lambda *a, **k: {"stub": True}
    try:
        layer = b.build("2026-11")
    finally:
        b._conservation_audit_block = orig
    return b, layer


def test_november_validates(november):
    b, layer = november
    ok, report = b._self_validate(layer)
    assert ok, report
    assert any("epoch rules" in line and "PASS" in line for line in report)


def test_november_pilot_epoch_ends_at_its_closure(november):
    _, layer = november
    closure = next(e for e in ledger()["operational_events"]["2026-11"]
                   if e["id"] == "paper_epoch_closure_and_broker_paper_cutover")["series_closure"]["books"]
    rows = {r["model"]: r for r in layer["leaderboard"]}
    for book, c in closure.items():
        r = rows[f"{book}@2026-04-09..2026-11-05"]
        assert r["cumulative_return_epoch"] == pytest.approx(c["cumulative_return_vs_100000"], abs=1e-12)
        assert r["rank"] is None and "closed; pilot data" in r["label"]
        pts = layer["charts"]["equity_curve"]["series"][r["model"]]
        assert pts[-1]["date"] == "2026-11-05"


def test_november_venue_epoch_starts_from_its_own_inception(november):
    _, layer = november
    rows = {r["model"]: r for r in layer["leaderboard"]}
    for book in me.SNAPSHOTS:
        key = f"{book}@2026-11-06..2026-12-04"
        r = rows[key]
        assert r["rank"] is None and r["epoch"]["inception_value_usd"] == 2000.0
        assert r["monthly_return"] == r["cumulative_return_epoch"]   # the epoch starts in November
        pts = layer["charts"]["equity_curve"]["series"][key]
        assert pts[0] == {"date": "2026-11-06", "point": "inception", "portfolio_value": 2000.0,
                          "indexed_return": 100.0}
        assert layer["performance"][key]["return_base"]["kind"] == "epoch_inception"
        assert r["cumulative_return_clean"]["source"] == "not_applicable"
    assert all(r["rank"] is None for r in layer["leaderboard"])
    assert set(layer["cash_defect_flags"]["books"]) == {f"{b}@2026-11-06..2026-12-04" for b in me.SNAPSHOTS}
    spy = rows["spy_benchmark|Pilot arms|2026-11-06"]
    assert spy["epoch"]["spy_anchor"]["benchmark_value"] == 735.47998046875


def test_november_carries_no_cross_epoch_figure(november):
    _, layer = november
    assert layer["report_meta"]["data_window"]["inception_anchor"] is None
    assert layer["report_meta"]["spy_benchmark"]["cumulative_return_since_inception"] is None
    for prof in layer["profiles"]:
        assert prof["label"] and prof["cohort"] == prof["group"]


# --------------------------------------------------------- before the rule
JUNE = ROOT / "reports" / "monthly" / "2026-06" / "data_layer.json"
JUNE_AUTHORED = {"style_tag", "risk_posture_tag", "strengths", "weaknesses", "evidence", "read",
                 "note", "status_tag"}


def _june_comparable(layer: dict) -> dict:
    """The layer without its build-time and authored fields, which a build
    cannot reproduce."""
    layer = copy.deepcopy(layer)
    for k in ("generated_at_utc", "source_commit", "provenance"):
        layer["report_meta"].pop(k, None)
    for prof in layer["profiles"]:
        for k in JUNE_AUTHORED:
            prof.pop(k, None)
    return layer


def _june_check(built: dict, committed: dict) -> list:
    """The June check: the reproduce-May comparison of a build against the
    committed layer. Returns the differences; float fields tolerated in CI are
    reported as a warning."""
    out: list = []
    tolerated: list = []
    layer_compare.diff(_june_comparable(built), _june_comparable(committed), "", out, tolerated)
    layer_compare.warn_tolerated("June rebuild", tolerated)
    return out


def test_june_still_rebuilds_to_its_committed_layer():
    """A month before the rule is built as before: June's computed fields equal
    the committed layer's (authored and build-time fields aside), exactly
    locally and within 1e-12 relative on float leaves in CI."""
    from scripts import build_monthly_data_layer as b
    committed = json.loads(JUNE.read_text(encoding="utf-8"))
    built = json.loads(json.dumps(b.build("2026-06"), default=str))
    diffs = _june_check(built, committed)
    assert not diffs, "June rebuild diffs:\n" + "\n".join(str(d) for d in diffs[:40])


def _leaves(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from _leaves(v, f"{path}.{k}")
    elif isinstance(node, list):
        yield path, node
        for i, v in enumerate(node):
            yield from _leaves(v, f"{path}[{i}]")
    else:
        yield path, node


def _set(layer: dict, path: str, value) -> None:
    import re
    parts = re.findall(r"\.([^.\[]+)|\[(\d+)\]", path)
    node = layer
    for key, idx in parts[:-1]:
        node = node[key] if key else node[int(idx)]
    key, idx = parts[-1]
    if key:
        node[key] = value
    else:
        node[int(idx)] = value


def test_june_check_in_ci_mode_tolerates_only_float_noise(monkeypatch):
    """In CI mode a float leaf within 1e-12 relative passes with a warning;
    a float beyond it, an integer, a string, a boolean, a key and a list
    length still fail the June check. Locally the float noise fails too."""
    committed = _june_comparable(json.loads(JUNE.read_text(encoding="utf-8")))
    leaves = list(_leaves(committed))

    def first(pred):
        return next(p for p, v in leaves if pred(v))
    f_path = first(lambda v: isinstance(v, float) and v != 0.0 and abs(v) > 1e-6)
    i_path = first(lambda v: isinstance(v, int) and not isinstance(v, bool))
    s_path = first(lambda v: isinstance(v, str))
    b_path = first(lambda v: isinstance(v, bool))
    l_path = first(lambda v: isinstance(v, list) and len(v) > 0)
    f_val = dict(leaves)[f_path]

    def mutated(path, value):
        layer = copy.deepcopy(committed)
        _set(layer, path, value)
        return layer

    monkeypatch.setattr(layer_compare, "REL_TOL", layer_compare.CI_REL_TOL)
    with pytest.warns(UserWarning, match="June rebuild NOT EXACT: 1 float field"):
        assert _june_check(mutated(f_path, f_val * (1 + 2.39e-14)), committed) == []
    assert _june_check(copy.deepcopy(committed), committed) == []

    beyond = _june_check(mutated(f_path, f_val * (1 + 1e-10)), committed)
    assert [d[:2] for d in beyond] == [("CHANGED", f_path)]
    for path, value in ((i_path, dict(leaves)[i_path] + 1), (s_path, dict(leaves)[s_path] + "x"),
                        (b_path, not dict(leaves)[b_path])):
        assert [d[:2] for d in _june_check(mutated(path, value), committed)] == \
            [("CHANGED", path)]
    shorter = mutated(l_path, dict(leaves)[l_path][:-1])
    assert [d[:2] for d in _june_check(shorter, committed)] == [("LISTLEN", l_path)]
    extra = copy.deepcopy(committed)
    extra["report_meta"]["not_in_the_committed_layer"] = 1
    assert _june_check(extra, committed) == [
        ("ONLY_CANDIDATE", ".report_meta.not_in_the_committed_layer")]

    monkeypatch.setattr(layer_compare, "REL_TOL", None)       # local: exact
    noisy = _june_check(mutated(f_path, f_val * (1 + 2.39e-14)), committed)
    assert [d[:2] for d in noisy] == [("CHANGED", f_path)]
