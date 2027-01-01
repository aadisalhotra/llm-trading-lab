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
  * rank groups: the confirmatory arms' and the fallbacks' 12-07 epochs, and a
    pilot epoch in its own month (h_res_59_60_64 section 4);
  * the validator rejects a mixed rank group, a rank outside a group, a rank
    not by the month's return, an unlabelled row and a point outside its epoch;
  * November 2026 builds under the rule: the pilot paper epoch's figures stop at
    its closure and equal the ledger's terminal values, the venue epoch starts
    from its own inception value, each pilot epoch is its own ranked group, the
    11-06 cash flag lands on the venue epoch only;
  * h_res_61_monthly_builder_rulings_2026-12-12.md (hub H-OPS-113), byte-checked:
    per-book 2026-04-09 SPY anchors read from the record, 680.40 nowhere but the
    note that withdraws it, each table's SPY row at its earliest admitted tick
    with a note naming later books (sections 1, 6); tables show both returns and
    name the rank column (2); model and configuration facts by date across epoch
    boundaries (3); the epoch rule from August 2026, the first unpublished month,
    with the dated note on published figures (4); the caption, verbatim (7);
  * June 2026, a month before the rule, still rebuilds to its committed layer,
    under the reproduce-May comparison (tests/layer_compare.py): exact locally,
    float leaves within 1e-12 relative in CI only, reported as a warning
  * h_res_59_60_64_rulings_2026-12-12.md (hub H-OPS-115), byte-checked: each
    book's first qualifying tick by section 2.1's three proofs (local commits
    refused; rows and state followed across the 2026-04-09 move of the Opus
    rows), the clean-window comparison with SPY beside the 04-09 one (2.3), the
    pilot epochs ranked in their own months (4);
    (hub ruling 2026-10-24; H-OPS-112).
"""
from __future__ import annotations

import copy
import hashlib
import json
import re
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


@pytest.mark.parametrize("month,end,ranked_pilot", [
    ("2026-08", "2026-08-31", {"2026-04-09"}), ("2026-10", "2026-10-31", {"2026-04-09"}),
    ("2026-11", "2026-11-30", {"2026-04-09", "2026-11-06"}), ("2026-12", "2026-12-31", set())])
def test_pilot_epochs_are_ranked_in_their_own_months(month, end, ranked_pilot):
    # h_res_59_60_64 section 4.
    books = list(me.SNAPSHOTS) + list(me.EXPLORATORY_ARMS) + (
        list(me.CONFIRMATORY_ARMS) if month == "2026-12" else [])
    eps = me.month_epochs(ledger(), load_settings(), books, f"{month}-01", end)
    pilot = {e.start for e in eps if e.group == me.GROUP_PILOT and e.rank_group}
    assert pilot == ranked_pilot
    assert all(e.rank_group is None for e in eps if e.group == me.GROUP_EXPLORATORY)
    groups = {e.rank_group for e in eps if e.group == me.GROUP_PILOT and e.rank_group}
    assert len(groups) == len(ranked_pilot)               # each pilot epoch its own group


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


def test_the_december_books_are_found_before_and_after_the_go_live_transition(tmp_path):
    """The transition archives their state files and puts live books in their place
    (scripts/golive_transition.py). The epochs are the same on both sides of it."""
    import shutil
    from scripts import golive_transition as gt
    assert me.GO_LIVE_ENDPOINT == gt.ENDPOINT
    december = {b: folder for b, (_, folder) in gt.closing_books(load_settings()).items()}
    assert set(december) == set(me.SNAPSHOTS) | set(me.CONFIRMATORY_ARMS)
    shutil.copytree(ROOT / "data" / "state_archive", tmp_path / "state_archive")
    (tmp_path / "state").mkdir()
    shutil.copy(ROOT / "data" / "state" / "deepseek.json", tmp_path / "state")
    for b, folder in december.items():                       # before: every book current
        done = ROOT / "data" / "state_archive" / folder / f"{b}.json"
        shutil.copy(done if done.exists() else ROOT / "data" / "state" / f"{b}.json", tmp_path / "state" / f"{b}.json")
        (tmp_path / "state_archive" / folder / f"{b}.json").unlink(missing_ok=True)
    before = me.book_epochs(ledger(), load_settings(), tmp_path)

    for b, folder in december.items():                       # after: archived, live or absent
        src, dest = tmp_path / "state" / f"{b}.json", tmp_path / "state_archive" / folder / f"{b}.json"
        dest.parent.mkdir(exist_ok=True)
        st = json.loads(src.read_text(encoding="utf-8"))
        shutil.move(src, dest)
        if b in ("cb_sonnet", "cb_opus", "cb_astra", "cb_grok", "gemini"):
            src.write_text(json.dumps(st | {"inception_date": "2027-01-04", "inception_epoch": "live"}), encoding="utf-8")
    assert me.book_epochs(ledger(), load_settings(), tmp_path) == before

    p = tmp_path / "state_archive" / december["cb_opus"] / "cb_opus.json"      # still checked there
    p.write_text(json.dumps(json.loads(p.read_text(encoding="utf-8")) | {"inception_value": 1.0}), encoding="utf-8")
    with pytest.raises(ValueError, match="cb_opus"):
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
    assert "2026-04-09" not in a                  # 680.40 is withdrawn (h_res_57 section 1)


# ------------------------------------------- H-RES-61 sections 1 and 6: anchors
H_RES_61 = ("h_res_61_monthly_builder_rulings_2026-12-12.md",
            "cda3f2f71c1fbaad29f7d9788e1dc12368ec8efceb7cafd2ec89a01f46e01001", 3801)
FIRST_TICK = "010ae46df"          # 2026-04-09 16:55:36Z, the 12:53:26 ET tick
SONNET_TICK = "1d1deb683"         # 2026-04-09 23:20:49Z, the 19:17 ET forced manual dispatch
H_RES_59 = ("h_res_59_60_64_rulings_2026-12-12.md",
            "8363219dde20f29d5a88421351e7e58c5e47ecd913db0dc6e00c38c317ca2dde", 8175)


def test_h_res_61_is_the_ratified_file():
    body = (RULINGS / H_RES_61[0]).read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(body).hexdigest() == H_RES_61[1] and len(body) == H_RES_61[2]


def test_h_res_59_60_64_is_the_ratified_file():
    body = (RULINGS / H_RES_59[0]).read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(body).hexdigest() == H_RES_59[1] and len(body) == H_RES_59[2]


# h_res_59_60_64 section 2.1, read from main's record. On 2026-04-09 at 18:09 ET
# the local commit 6fb70567e moved the rows the 12:53 ET tick wrote under the
# claude key (made by claude-opus-4-6) into claude_opus's trades file and renamed
# data/state/claude.json to claude_opus.json; the claude key's book then starts
# afresh (local smoke runs, then the 19:17 ET dispatch 1d1deb683).
@pytest.mark.parametrize("book,value,tick", [
    ("gemini", 679.8900146484375, FIRST_TICK), ("gpt", 679.8900146484375, FIRST_TICK),
    ("grok", 679.8900146484375, FIRST_TICK), ("deepseek", 679.8900146484375, FIRST_TICK),
    ("claude_opus", 679.8900146484375, FIRST_TICK), ("claude", 679.8699951171875, SONNET_TICK)])
def test_launch_anchors_are_each_books_first_qualifying_tick(book, value, tick):
    a = me.launch_anchor(book, "2026-04-09")
    assert a["benchmark_value"] == value and a["tick_commit"].startswith(tick)
    assert a["benchmark_value"] != 680.4000244140625
    assert all(p["passes"] for p in a["proofs"].values())
    # every earlier candidate on the date was a local commit: proof 1 refuses it
    for r in a["refused_earlier"]:
        assert not r["identity_and_form"]["passes"] and "Aadi" in r["identity_and_form"]["detail"]


def test_proof_1_refuses_a_local_commit_and_admits_a_manual_dispatch():
    assert me.tick_identity("aa01f91e9")[0] is False            # local smoke test
    assert me.tick_identity(SONNET_TICK)[0] is True             # 19:17 ET manual dispatch on CI
    assert me.tick_identity(FIRST_TICK)[2] == "2026-04-09T16:55:36Z"


def test_proof_3_refuses_a_tick_that_wrote_another_books_state():
    # 1d1deb683 carries Opus's row, but wrote no file in claude_opus's state history
    # (the routing bug cacd80582 fixed: Opus's runs saved to claude.json).
    p = me.tick_proofs(me._git("rev-parse", SONNET_TICK).strip(), "claude_opus",
                       "data/trades/claude_opus_2026-04.jsonl")
    assert p["identity_and_form"]["passes"] and p["in_main"]["passes"]
    assert not p["state_descends"]["passes"] and not p["passes"]


def test_the_opus_anchor_follows_its_moved_row_and_renamed_state():
    a = me.launch_anchor("claude_opus", "2026-04-09")
    assert a["row_written_at"] == "data/trades/claude_2026-04.jsonl"
    assert a["intraday_row"] == "data/intraday/claude_2026-04-09.jsonl"
    assert "data/state/claude.json" in a["proofs"]["state_descends"]["detail"]


def test_the_api_version_change_is_dated_by_the_first_production_tick_after_the_release():
    # H-OPS-114 item 2: the ledger's "from the first production install after it".
    # anthropic 2.0.0 was on PyPI 2026-10-21 15:51:52Z; the 11:30 ET cycle fetched
    # at 15:32Z (old SDK), the noon ET cycle 20261021T160312Z at 16:02:36Z.
    t = me.first_tick_after("2026-10-21T15:51:52Z")
    assert t["tick_commit"].startswith("e59723ba5") and t["cycle_id"] == "20261021T160312Z"
    s = load_settings()
    morning = {f["value"]: f for f in me.regime_facts(ledger(), s, "claude", "2026-10-21", "2026-10-21")
               if f["id"] == "anthropic_api_version"}
    assert morning["2023-06-01"]["in_force_until"] == "2026-10-21T16:03:12Z"
    assert morning["2026-10-21"]["in_force_from"] == "2026-10-21T16:03:12Z"
    before = [f["value"] for f in me.regime_facts(ledger(), s, "claude", "2026-10-20", "2026-10-20")
              if f["id"] == "anthropic_api_version"]
    after = [f["value"] for f in me.regime_facts(ledger(), s, "claude", "2026-10-22", "2026-10-22")
             if f["id"] == "anthropic_api_version"]
    assert before == ["2023-06-01"] and after == ["2026-10-21"]


def test_a_book_no_tick_admits_stops_the_build(monkeypatch):
    from scripts import build_monthly_data_layer as b
    me.first_tick_anchor.cache_clear()
    monkeypatch.setattr(me, "tick_identity", lambda sha: (False, "refused for the test", None))
    try:
        with pytest.raises(me.AnchorUnproven, match="section 2.1"):
            b.build("2026-11")
    finally:
        me.first_tick_anchor.cache_clear()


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


def _layer(rows, series=None, tables=None):
    if tables is None:
        tables = [{"group": rows[0]["group"], "epoch_start": rows[0]["epoch"]["start"],
                   "rank_group": rows[0]["rank_group"],
                   "ranked_by": "monthly_return" if rows[0]["rank_group"] else None,
                   "columns": ["monthly_return", "cumulative_return_epoch"],
                   "rows": [r["model"] for r in rows], "books_started_later": [], "note": None}]
    return {"leaderboard": rows, "performance": {}, "profiles": [], "leaderboard_tables": tables,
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
    # h_res_61 section 2: the table names its rank column and shows both returns
    t = _layer(ok)["leaderboard_tables"]
    unnamed = copy.deepcopy(t)
    unnamed[0]["ranked_by"] = None
    assert any("ranked by monthly_return" in i for i in b._epoch_validate(_layer(ok, tables=unnamed)))
    one_col = copy.deepcopy(t)
    one_col[0]["columns"] = ["monthly_return"]
    assert any("epoch-to-date" in i for i in b._epoch_validate(_layer(ok, tables=one_col)))
    no_cum = copy.deepcopy(ok)
    del no_cum[0]["cumulative_return_epoch"]
    assert any("lacks a shown column" in i for i in b._epoch_validate(_layer(no_cum)))
    unnoted = copy.deepcopy(t)
    unnoted[0]["books_started_later"] = [{"book": "cb_b"}]
    assert any("no note" in i for i in b._epoch_validate(_layer(ok, tables=unnoted)))
    assert any("in no table" in i for i in b._epoch_validate(_layer(ok, tables=[{**t[0], "rows": []}])))


# ------------------------------------------------------------ November build
def _stand_in_build(month):
    """A layer built for the tests only: the conservation audit is stubbed (the
    interim certifications wait on H-RES-62's seed confirmation)."""
    from scripts import build_monthly_data_layer as b
    orig = b._conservation_audit_block
    b._conservation_audit_block = lambda *a, **k: {"stub": True}
    try:
        return b, b.build(month)
    finally:
        b._conservation_audit_block = orig


@pytest.fixture(scope="module")
def november():
    return _stand_in_build("2026-11")


@pytest.fixture(scope="module")
def august():
    return _stand_in_build("2026-08")


def _withdrawn_pin_paths(layer):
    out = []

    def walk(o, p):
        if isinstance(o, dict):
            for k, v in o.items():
                walk(v, f"{p}.{k}")
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, f"{p}[{i}]")
        elif (isinstance(o, float) and abs(o - 680.40) < 1e-3) or (isinstance(o, str) and "680.4" in o):
            out.append(p)
    walk(layer, "")
    return out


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
        assert r["rank"] in range(1, 6) and "closed; pilot data" in r["label"]
        pts = layer["charts"]["equity_curve"]["series"][r["model"]]
        assert pts[-1]["date"] == "2026-11-05"


def test_november_venue_epoch_starts_from_its_own_inception(november):
    _, layer = november
    rows = {r["model"]: r for r in layer["leaderboard"]}
    for book in me.SNAPSHOTS:
        key = f"{book}@2026-11-06..2026-12-04"
        r = rows[key]
        assert r["rank"] in range(1, 6) and r["epoch"]["inception_value_usd"] == 2000.0
        assert r["monthly_return"] == r["cumulative_return_epoch"]   # the epoch starts in November
        pts = layer["charts"]["equity_curve"]["series"][key]
        assert pts[0] == {"date": "2026-11-06", "point": "inception", "portfolio_value": 2000.0,
                          "indexed_return": 100.0}
        assert layer["performance"][key]["return_base"]["kind"] == "epoch_inception"
        assert r["cumulative_return_clean"]["source"] == "not_applicable"
    # h_res_59_60_64 section 4: the paper epoch to 11-05 and the venue epoch from
    # 11-06 are each their own ranked group; DeepSeek and SPY are unranked.
    for start in ("2026-04-09", "2026-11-06"):
        grp = [r for r in layer["leaderboard"] if r["group"] == me.GROUP_PILOT
               and r["epoch"]["start"] == start and r["book"] != "spy_benchmark"]
        assert len({r["rank_group"] for r in grp}) == 1
        assert sorted(r["rank"] for r in grp) == [1, 2, 3, 4, 5]
        by_rank = sorted(grp, key=lambda r: r["rank"])
        assert [r["monthly_return"] for r in by_rank] == sorted(
            (r["monthly_return"] for r in grp), reverse=True)
    assert rows["deepseek@2026-04-09.."]["rank"] is None
    assert set(layer["cash_defect_flags"]["books"]) == {f"{b}@2026-11-06..2026-12-04" for b in me.SNAPSHOTS}
    spy = rows["spy_benchmark|Pilot arms|2026-11-06"]
    assert spy["epoch"]["spy_anchor"]["benchmark_value"] == 735.47998046875


def test_november_alpha_uses_each_books_own_anchor(november):
    _, layer = november
    rows = {r["model"]: r for r in layer["leaderboard"]}
    spy_last = layer["charts"]["equity_curve"]["series"]["spy_benchmark|Pilot arms|2026-04-09"][-1]
    for book in me.SNAPSHOTS:
        r = rows[f"{book}@2026-04-09..2026-11-05"]
        own = r["epoch"]["spy_anchor"]
        assert own["benchmark_value"] == me.first_tick_anchor(book, "2026-04-09")["benchmark_value"]
        spy_cum = spy_last["benchmark_value"] / own["benchmark_value"] - 1.0
        assert r["spy_relative_alpha_epoch"] == pytest.approx(r["cumulative_return_epoch"] - spy_cum,
                                                              abs=1e-12)
    assert rows["claude@2026-04-09..2026-11-05"]["epoch"]["spy_anchor"]["tick_commit"] \
        .startswith(SONNET_TICK)
    assert _withdrawn_pin_paths(layer) == []


def test_november_carries_the_clean_window_comparison_beside_the_04_09_one(november):
    # h_res_59_60_64 section 2.3: book and SPY both from the first qualifying tick
    # of 2026-04-23 (e3c5bad1c, SPY 709.87); the layer carries both, leads unset.
    _, layer = november
    rows = {r["model"]: r for r in layer["leaderboard"]}
    keys = [f"{b}@2026-04-09..2026-11-05" for b in me.SNAPSHOTS] + ["deepseek@2026-04-09.."]
    for key in keys:
        sc = rows[key]["spy_comparison"]
        c, f = sc["clean_window"], sc["from_epoch_start"]
        assert c["from"] == "2026-04-23" and c["tick_commit"].startswith("e3c5bad1c")
        assert c["spy_anchor"] == 709.8699951171875
        assert c["alpha"] == pytest.approx(c["book_return"] - c["spy_return"], abs=1e-12)
        assert f["book_return"] == rows[key]["cumulative_return_epoch"]
        assert f["alpha"] == rows[key]["spy_relative_alpha_epoch"]
        assert sc["leads"] is None and "Reports" in sc["leads_rule"]
    assert all("spy_comparison" not in r for r in layer["leaderboard"]
               if r["epoch"]["start"] != "2026-04-09")


def test_november_tables_anchor_spy_at_the_earliest_tick_and_name_later_books(november):
    _, layer = november
    pilot = next(t for t in layer["leaderboard_tables"]
                 if t["group"] == me.GROUP_PILOT and t["epoch_start"] == "2026-04-09")
    assert pilot["spy_anchor"]["benchmark_value"] == 679.8900146484375
    assert pilot["spy_anchor"]["tick_commit"].startswith(FIRST_TICK)
    assert [x["book"] for x in pilot["books_started_later"]] == ["claude"]
    assert "claude (2026-04-09T23:20:49Z, 679.87)" in pilot["note"]
    rows = {r["model"]: r for r in layer["leaderboard"]}
    assert rows[pilot["spy_row"]]["epoch"]["spy_anchor"]["benchmark_value"] == 679.8900146484375
    for t in layer["leaderboard_tables"]:
        assert t["columns"] == ["monthly_return", "cumulative_return_epoch"]
        ranked = t["group"] == me.GROUP_PILOT                  # both pilot epochs (section 4)
        assert (t["ranked_by"] == "monthly_return") == ranked == (t["rank_group"] is not None)


def test_venue_books_carry_the_regime_facts_in_force_on_their_dates(november):
    """h_res_61 section 3: the 2026-11-06 books inherit no book status from
    their pilot books, and carry every model and configuration fact in force."""
    _, layer = november
    rows = {r["model"]: r for r in layer["leaderboard"]}
    di = layer["methodology_data_integrity_rq"]["data_integrity"]
    facts = di["regime_facts"]
    for book in me.SNAPSHOTS:
        key = f"{book}@2026-11-06..2026-12-04"
        got = {(f["id"], f.get("value")) for f in facts[key]}
        assert ("sdk_automatic_retries", "off") in got                    # from 2026-11-30
        if book in ("claude", "claude_opus"):
            assert ("anthropic_api_version", "2026-10-21") in got
            assert ("sdk_automatic_retries", "sdk_default") in got        # until 2026-11-30
        assert rows[key]["data_confidence"] == "estimable"                # no corrupt-book carry
    assert rows["claude@2026-04-09..2026-11-05"]["data_confidence"] == "non_estimable_corrupt_book"
    assert ("client_timeout", 300) in {(f["id"], f.get("value"))
                                       for f in facts["grok@2026-04-09..2026-11-05"]}
    assert rows["deepseek@2026-04-09.."]["cumulative_return_clean"]["model_spliced"] is True
    # fingerprint history is the model's: the venue epoch's count is seeded across the boundary
    assert "grok@2026-11-06..2026-12-04" in di["fingerprint_transitions"]["per_arm"]


def test_the_caption_is_section_7_verbatim(november):
    from scripts import build_monthly_data_layer as b
    text = (RULINGS / H_RES_61[0]).read_text(encoding="utf-8")
    quoted = re.search(r"^> (Each curve is indexed.*)$", text, re.M).group(1).strip()
    assert b.EPOCH_EQUITY_CURVE_CAPTION == quoted
    assert november[1]["charts"]["equity_curve"]["caption"] == quoted


# ------------------------------------------- H-RES-61 section 4: August on
def test_the_epoch_rule_starts_at_the_first_unpublished_month():
    from scripts import build_monthly_data_layer as b
    assert b.EPOCH_RULE_FROM == b._first_unpublished_month() == "2026-08"


def test_august_is_built_under_the_epoch_rule_with_the_published_figures_note(august):
    b, layer = august
    ok, report = b._self_validate(layer)
    assert ok, report
    assert {r["model"] for r in layer["leaderboard"] if r["book"] != "spy_benchmark"} == \
        {f"{k}@2026-04-09..2026-11-05" for k in me.SNAPSHOTS} | {"deepseek@2026-04-09.."}
    # h_res_59_60_64 section 4: the five pilot arms ranked by the month's return;
    # DeepSeek shown, unranked, labelled exploratory.
    rows = {r["model"]: r for r in layer["leaderboard"]}
    pilot = [rows[f"{k}@2026-04-09..2026-11-05"] for k in me.SNAPSHOTS]
    assert sorted(r["rank"] for r in pilot) == [1, 2, 3, 4, 5]
    assert len({r["rank_group"] for r in pilot}) == 1
    ds = rows["deepseek@2026-04-09.."]
    assert ds["rank"] is None and ds["rank_group"] is None and "exploratory" in ds["label"]
    table = next(t for t in layer["leaderboard_tables"] if t["group"] == me.GROUP_PILOT)
    assert table["ranked_by"] == "monthly_return"
    note = layer["report_meta"]["published_figures_note"]
    assert note["published_layers"] == ["2026-05", "2026-06", "2026-07"]
    may_spy = next(r for r in note["anchor_withdrawal"] if r["month"] == "2026-05"
                   and r["figure"].startswith("report_meta.spy_benchmark"))
    assert may_spy["anchor"]["current"] == 679.8900146484375
    # SPY since inception moves by (1 + published) x (680.40 / 679.89 - 1)
    assert may_spy["change"] == pytest.approx(
        (1 + may_spy["published"]) * (680.4000244140625 / 679.8900146484375 - 1), abs=1e-12)
    jul = {r["path"]: r for r in note["current_builder"] if r["month"] == "2026-07"}
    rq2 = jul[".methodology_data_integrity_rq.rq_update.point_estimates.RQ2.pooled_disposition_difference"]
    assert rq2["change"] == pytest.approx(rq2["current"] - rq2["published"])
    assert all(r["month"] != "2026-05" for r in note["current_builder"])    # May reproduces
    # 680.40 appears only as the withdrawn value inside the note
    assert all(".published_figures_note.anchor_withdrawal" in p for p in _withdrawn_pin_paths(layer))


def test_only_the_first_newly_built_layer_carries_the_note(november):
    assert "published_figures_note" not in november[1]["report_meta"]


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
