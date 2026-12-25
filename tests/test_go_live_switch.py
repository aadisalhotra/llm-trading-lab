"""Paper until the go-live slot AND a committed Go record; the books that end there (H-OPS-206/207/210/237)."""
from __future__ import annotations

import json
from datetime import date, datetime, timezone
from pathlib import Path

import pytest

from src import config_loader as cl

ROOT = Path(__file__).resolve().parents[1]
ET = cl.EASTERN
SLOT = "2027-01-04T09:30"
FIVE = ["cb_sonnet", "cb_opus", "cb_astra", "cb_grok", "gemini"]
FOUR = FIVE[:4]
ENDED = {"claude", "claude_opus", "gpt", "grok", "cb_argon"}
GO = {"decision": "GO", "from_slot": SLOT, "decided_on": "2027-01-02", "authority": "test",
      "idle_cash_usd": "0.00"}
GO4 = GO | {"cohort": FOUR, "idle_cash_usd": "2000.00"}
FALLBACK = {"cb_sonnet": "claude", "cb_opus": "claude_opus", "cb_astra": "gpt", "cb_grok": "grok"}


def swap(*targets):
    """The five with these arms on their fallbacks."""
    return [FALLBACK[k] if k in targets else k for k in FIVE]


REAL_LOAD = [cl.load_settings]          # in a list: conftest replaces a plain binding with the simulator's
RAW = json.loads((ROOT / "config" / "settings.json").read_text(encoding="utf-8"))

BEFORE = [datetime(2026, 12, 28, 9, 30), datetime(2026, 12, 31, 15, 30), datetime(2026, 12, 31, 16, 5),
          datetime(2026, 12, 31, 23, 50), datetime(2027, 1, 1, 12, 0), datetime(2027, 1, 2, 20, 0),
          datetime(2027, 1, 4, 0, 0), datetime(2027, 1, 4, 9, 29, 59)]
AFTER = [datetime(2027, 1, 4, 9, 30), datetime(2027, 1, 4, 9, 41), datetime(2027, 1, 4, 16, 5),
         datetime(2027, 1, 4, 21, 45), datetime(2027, 1, 5, 9, 30), datetime(2027, 7, 6, 9, 30)]


def load(at, record=None, block=None):
    """The real load, from the committed settings, for a run that started at `at` (ET)."""
    settings = json.loads(json.dumps(RAW))
    if block is not None:
        settings["go_live"] = settings["go_live"] | block
    if record is not None:
        cl.GO_LIVE_RECORD.parent.mkdir(parents=True, exist_ok=True)
        cl.GO_LIVE_RECORD.write_text(record if isinstance(record, str) else json.dumps(record), encoding="utf-8")
    return cl._apply_go_live(settings, at.replace(tzinfo=ET))


def problem(settings):
    return (settings.get("_go_live") or {}).get("problem")


# --------------------------------------------------------------- the switch
@pytest.mark.parametrize("at", BEFORE, ids=str)
def test_before_the_slot_not_a_byte_changes_even_with_a_go(at):
    assert load(at, GO) == RAW
    assert load(at, "not json") == RAW


@pytest.mark.parametrize("at", AFTER, ids=str)
def test_from_the_slot_with_a_go_the_lab_is_live(at):
    s = load(at, GO)
    assert s["mode"] == "live" and s["phase"] == "Phase B - Live Trading" and problem(s) is None
    assert cl.live_cohort_keys(s) == FIVE and cl.live_cohort_book_count(s) == 5
    assert cl.registered_capital_base(s) == 10000 and cl.reserve_master(s) == 500
    assert cl.reconciliation_params(s)["unallocated_cash_usd"] == 500
    active = cl.active_model_keys(s, at)
    assert set(active) == set(FIVE) | {"deepseek"}
    assert cl.venue_book_keys(active, s) == [k for k in s["models"] if k in FIVE]
    assert cl.effective_mode("deepseek", s) == "paper" and cl.effective_mode("cb_argon", s) == "paper"
    assert all(cl.book_inception_capital(k, s) == 2000 for k in FIVE)


@pytest.mark.parametrize("at", AFTER, ids=str)
def test_from_the_slot_without_a_go_the_lab_stays_on_paper(at):
    s = load(at)
    assert s["mode"] == "broker_paper" and problem(s) is None and s["_go_live"]["live"] is False
    s.pop("_go_live")
    assert s == RAW
    active = cl.active_model_keys(s, at)
    assert set(active) == set(FIVE) | {"deepseek"}                      # H-OPS-237: ended on paper too
    assert cl.venue_book_keys(active, s) == FOUR


def test_the_record_alone_selects_four():
    s = load(AFTER[0], GO4)
    assert s["mode"] == "live" and cl.live_cohort_keys(s) == FOUR
    assert cl.registered_capital_base(s) == 8000
    assert set(cl.active_model_keys(s, AFTER[0])) == set(FOUR) | {"deepseek"}
    assert cl.account_book_keys(s, AFTER[0].replace(tzinfo=ET)) == FOUR
    assert "gemini" in cl.window_public_keys(s, date(2026, 12, 31))      # December still shows it
    assert load(AFTER[0], GO | {"cohort": FIVE})["capital_structure"]["live_cohort_keys"] == FIVE


def check_lineup(s, lineup, at=AFTER[0]):
    """Live on exactly `lineup`: each a $2,000 live book, every other arm's book ended at the slot."""
    at = at.replace(tzinfo=ET)
    assert s["mode"] == "live" and problem(s) is None and cl.live_cohort_keys(s) == lineup
    assert cl.registered_capital_base(s) == 2000 * len(lineup)
    assert set(cl.active_model_keys(s, at)) == {*lineup, "deepseek"} == set(cl.public_model_keys(s, at))
    assert cl.account_book_keys(s, at) == lineup and set(cl.venue_book_keys(cl.active_model_keys(s, at), s)) == set(lineup)
    for k in s["models"]:
        in_lineup = k in lineup
        assert cl.effective_mode(k, s) == ("live" if in_lineup else "paper")
        assert cl.book_ended(k, s, at) is (not in_lineup and k != "deepseek")
        assert s["models"][k]["cohort"] == "refreshed" or not in_lineup                     # one peer group
        # Its December stays whole: every book ran up to the slot and is in that month's publications.
        assert cl.book_active(k, s, BEFORE[1].replace(tzinfo=ET)) and k in cl.window_public_keys(s, date(2026, 12, 31))
    assert all(cl.book_inception_capital(k, s) == 2000 for k in lineup)


@pytest.mark.parametrize("target", FALLBACK)
def test_an_arm_enters_on_its_registered_fallback(target):
    s = load(AFTER[0], GO | {"cohort": swap(target)})
    check_lineup(s, swap(target))
    assert cl.idle_cash(s) == 0 and s["models"][target]["ends_at_slot"] == SLOT
    # Before the slot the same record changes nothing, and without it the fallback ends (a No-Go).
    assert load(BEFORE[-1], GO | {"cohort": swap(target)}) == RAW
    assert cl.book_ended(FALLBACK[target], RAW, AFTER[0].replace(tzinfo=ET))


@pytest.mark.parametrize("lineup, idles", [
    (FIVE[1:], ("0.00", "2000.00")), (["cb_sonnet", "cb_opus", "cb_grok", "gemini"], ("0.00", "2000.00")),
    (swap(*FALLBACK), ("0.00",)), (["claude", "gpt", "cb_grok"], ("0.00", "2000.00", "4000.00")),
    (["grok"], ("0.00", "2000.00", "4000.00", "6000.00", "8000.00"))])
def test_any_arm_can_be_left_out_or_substituted(lineup, idles):
    for idle in idles:
        s = load(AFTER[0], GO | {"cohort": lineup, "idle_cash_usd": idle})
        check_lineup(s, lineup)
        assert cl.idle_cash(s) == float(idle) and cl.reconciliation_params(s)["unallocated_cash_usd"] == 500


def test_the_scripts_choice_for_each_arm():
    assert cl.go_lineup(",".join(FIVE), RAW) == FIVE
    assert cl.go_lineup("claude, excluded, gpt, grok, excluded", RAW) == ["claude", "gpt", "grok"]
    for bad in ("", ",".join(FOUR), ",".join([*FIVE, "deepseek"]), "claude_opus,cb_opus,cb_astra,cb_grok,gemini",
                "cb_opus,cb_sonnet,cb_astra,cb_grok,gemini", "cb_sonnet,cb_opus,cb_astra,cb_grok,cb_argon",
                ",".join(["excluded"] * 5)):
        with pytest.raises(ValueError):
            cl.go_lineup(bad, RAW)


@pytest.mark.parametrize("record", [
    "not json", "[]", "{}", json.dumps(GO | {"decision": "NO-GO"}), json.dumps(GO | {"decision": "go"}),
    json.dumps(GO | {"from_slot": "2027-01-05T09:30"}), json.dumps(GO | {"authority": " "}),
    json.dumps(GO | {"decided_on": "soon"}), json.dumps(GO | {"extra": 1}),
    json.dumps({k: v for k, v in GO.items() if k != "authority"}),
    json.dumps(GO | {"cohort": [*FOUR, "cb_argon"]}),
    # Another arm's fallback, a target with its own fallback, a wrong order (hub H-OPS-248).
    json.dumps(GO | {"cohort": ["claude_opus", *FIVE[1:]]}), json.dumps(GO | {"cohort": ["claude", *FIVE]}),
    json.dumps(GO | {"cohort": ["cb_sonnet", "claude", *FIVE[2:]]}), json.dumps(GO | {"cohort": [*FIVE[1:], "claude"]}),
    json.dumps(GO | {"cohort": [*FIVE[1:], "cb_sonnet"]}), json.dumps(GO | {"cohort": ["deepseek", *FIVE[1:]]}),
    json.dumps(GO | {"cohort": [["claude"], *FIVE[1:]]}),
    json.dumps(GO | {"cohort": [*FIVE, "deepseek"]}), json.dumps(GO | {"cohort": []}),
    json.dumps(GO | {"cohort": FOUR + ["cb_grok"]}), json.dumps(GO | {"cohort": None}),
    json.dumps(GO | {"cohort": "gemini"}),
    # Idle cash: only the capital of a book left out, or nothing (H-RES-151 section 2).
    json.dumps(GO | {"idle_cash_usd": "2000.00"}), json.dumps(GO4 | {"idle_cash_usd": "2500.00"}),
    json.dumps(GO4 | {"idle_cash_usd": "1999.99"}), json.dumps(GO4 | {"idle_cash_usd": "4000.00"}),
    json.dumps(GO4 | {"idle_cash_usd": 2000.0}), json.dumps(GO | {"idle_cash_usd": None}),
    json.dumps(GO | {"cohort": swap("cb_grok"), "idle_cash_usd": "2000.00"}),
    json.dumps(GO | {"cohort": FIVE[2:], "idle_cash_usd": "6000.00"}), json.dumps(GO | {"cohort": FIVE[2:], "idle_cash_usd": "3000.00"}),
    json.dumps(GO4 | {"idle_cash_usd": []}), json.dumps(GO | {"idle_cash_usd": "500.00"}),
    json.dumps({k: v for k, v in GO4.items() if k != "idle_cash_usd"}),
])
def test_an_invalid_record_stays_on_paper_and_says_so(record):
    s = load(AFTER[0], record)
    assert s["mode"] == "broker_paper" and problem(s)
    s.pop("_go_live")
    assert s == RAW


@pytest.mark.parametrize("block", [
    {"from_slot": "2027-01-04"}, {"from_slot": "2027-01-04T09:15"}, {"from_slot": None}, {"extra": 1},
    {"cohort": [*FOUR, "cb_argon"]}, {"cohort": None}, {"cohort": []}, {"fallbacks": None}, {"may_leave_out": ["gemini"]},
    {"fallbacks": {"cb_argon": "gemini"}}, {"fallbacks": FALLBACK | {"cb_grok": "gemini"}},
    {"fallbacks": FALLBACK | {"cb_grok": "gpt"}}])
def test_an_invalid_block_stays_on_paper_and_says_so(block):
    s = load(AFTER[0], GO, block)
    assert s["mode"] == "broker_paper" and problem(s)


def test_live_is_refused_with_the_account_unpinned():
    settings = json.loads(json.dumps(RAW))
    settings["venue_account"].pop("live")
    load(AFTER[0], GO)
    s = cl._apply_go_live(settings, AFTER[0].replace(tzinfo=ET))
    assert s["mode"] == "broker_paper" and "unchecked" in problem(s)


def test_idle_cash_is_apart_from_the_reserve_and_in_no_denominator():
    five, four, unfunded = (load(AFTER[0], r) for r in (GO, GO4, GO4 | {"idle_cash_usd": "0.00"}))
    for s, base, idle in ((five, 10000, 0), (four, 8000, 2000), (unfunded, 8000, 0)):
        assert s["mode"] == "live" and cl.idle_cash(s) == idle
        assert cl.registered_capital_base(s) == base and cl.reserve_master(s) == 500
        assert cl.reconciliation_params(s)["unallocated_cash_usd"] == 500
        assert cl.reconciliation_params(s).get("idle_cash_usd", 0) == idle
        assert all(cl.book_inception_capital(k, s) == 2000 for k in cl.live_cohort_keys(s))
    assert cl.idle_cash(RAW) == 0 and "idle_cash_usd" not in cl.reconciliation_params(RAW)      # paper: unchanged


@pytest.mark.parametrize("idle, cash, clean", [
    ("2000.00", 10500.0, True), ("2000.00", 8500.0, False), ("2000.00", 10501.01, False),
    ("0.00", 8500.0, True), ("0.00", 10500.0, False)])
def test_v_and_reconciliation_on_four_books(monkeypatch, tmp_path, idle, cash, clean):
    """H-RES-151 section 2 item 3, through the production quantity test and its committed parameters."""
    from src.execution import reconciliation as rec
    from src.logging import venue_check as vc
    from src.portfolio.portfolio import Portfolio
    s = load(AFTER[0], GO4 | {"idle_cash_usd": idle})
    monkeypatch.setattr(cl, "load_settings", lambda: s)

    class Venue:
        def _request(self, method, path, params=None, body=None):
            return []

        def get_account(self):
            return {"cash": str(cash)}

        def get_positions(self):
            return []

    def books(keys):
        return [Portfolio(model_key=k, cash=2000.0, holdings={}, halted=False, inception_value=2000.0,
                          inception_date="2027-01-04", last_updated="", inception_epoch="live") for k in keys]
    keys = cl.account_book_keys(s, AFTER[0].replace(tzinfo=ET))
    assert keys == FOUR
    rows = vc.run_check(Venue(), keys, AFTER[0].replace(tzinfo=ET), scope=vc.SCOPE_INTRADAY, trades_dir=tmp_path,
                        repairs_path=tmp_path / "none", verdict_dir=tmp_path / "vc", load_portfolios=books, enforced=True)
    assert [r["book"] for r in rows] == FOUR
    assert {r["verdict"] == vc.PROCEED for r in rows} == {clean}
    r = rec.reconcile(books(keys), Venue(), "c", **cl.reconciliation_params(s))
    assert r.clean is clean and r.unallocated_cash == 500 and r.idle_cash == float(idle)


def test_the_committed_block_is_the_registered_one():
    b = RAW["go_live"]
    assert (b["from_slot"], b["cohort"], b["fallbacks"]) == (SLOT, FIVE, FALLBACK)
    assert RAW["phase_b_start_date"] == SLOT[:10] and RAW["mode"] == "broker_paper"
    # The paper cohort is untouched; live mode does not read it.
    assert RAW["capital_structure"]["live_cohort_keys"] == [*FOUR, "cb_argon"]


def test_a_run_keeps_the_slot_it_started_in():
    """A run started at 09:29:59 stays on paper however long it lasts, and one process has one answer."""
    load(AFTER[0], GO)
    cl.set_run_instant(datetime(2027, 1, 4, 9, 29, 59, tzinfo=ET))
    real = REAL_LOAD[0]
    assert real()["mode"] == "broker_paper"
    cl.set_run_instant(datetime(2027, 1, 4, 14, 30, tzinfo=timezone.utc))     # 09:30 ET
    assert real()["mode"] == "live"
    with pytest.raises(ValueError):
        cl.set_run_instant(datetime(2027, 1, 4, 9, 30))


def test_the_slot_is_the_boundary_ledgers():
    from src.logging.boundary_ledger import boundary_parts
    for at in BEFORE + AFTER:
        at = at.replace(tzinfo=ET)
        assert cl.slot_label(at) == "T".join(boundary_parts(at)) == cl.slot_label(at.astimezone(timezone.utc))


# ------------------------------------------------------------ books that end
def test_exactly_five_books_end_at_the_slot():
    assert {k for k, m in RAW["models"].items() if "ends_at_slot" in m} == ENDED
    assert {m["ends_at_slot"] for m in RAW["models"].values() if "ends_at_slot" in m} == {SLOT}


@pytest.mark.parametrize("at", BEFORE, ids=str)
def test_every_book_runs_up_to_the_slot(at):
    assert set(cl.active_model_keys(RAW, at.replace(tzinfo=ET))) == set(RAW["models"])


@pytest.mark.parametrize("at", AFTER, ids=str)
def test_the_ended_books_are_absent_from_the_slot(at):
    at = at.replace(tzinfo=ET)
    assert set(RAW["models"]) - set(cl.active_model_keys(RAW, at)) == ENDED
    assert not ENDED & set(cl.public_model_keys(RAW, at))


def test_a_bare_date_reads_as_its_first_slot():
    assert cl.book_active("claude", RAW, date(2026, 12, 31)) and not cl.book_active("claude", RAW, date(2027, 1, 4))
    # December's publications still show them.
    assert ENDED <= set(cl.window_public_keys(RAW, date(2026, 12, 31)))


@pytest.mark.parametrize("now", [BEFORE[0], AFTER[0], AFTER[-1]], ids=str)
@pytest.mark.parametrize("record", [None, GO, GO4, GO | {"cohort": swap("cb_opus")}], ids=["no-go", "go5", "go4", "fallback"])
def test_the_research_metrics_keep_every_book(monkeypatch, now, record):
    """A past month's figures must not change on the day a book stops."""
    from src.analytics import research_metrics as rm

    class Frozen(datetime):
        @classmethod
        def now(cls, tz=None):
            return now.replace(tzinfo=ET).astimezone(tz)
    s = load(now, record)
    monkeypatch.setattr(cl, "datetime", Frozen)
    assert rm.get_model_keys(s) == list(RAW["models"])


def test_a_malformed_end_is_an_error():
    s = {"models": {"x": {"enabled": True, "ends_at_slot": "2027-01-04"}}}
    with pytest.raises(ValueError):
        cl.book_active("x", s)


def test_an_ended_venue_book_stays_in_the_accounts_sum():
    """On a No-Go cb_argon stops trading, but its cash and shares stay in the paper account."""
    at = AFTER[0].replace(tzinfo=ET)
    s = load(AFTER[0])
    assert "cb_argon" not in cl.venue_book_keys(cl.active_model_keys(s, at), s)
    assert cl.account_book_keys(s, at) == [*FOUR, "cb_argon"]
    assert cl.account_book_keys(load(AFTER[0], GO), at) == FIVE           # not in the live account
    before = BEFORE[1].replace(tzinfo=ET)
    assert cl.account_book_keys(RAW, before) == [*FOUR, "cb_argon"]
    assert cl.account_book_keys(RAW | {"mode": "paper"}, before) == []


# ------------------------------------------------------------- the workflow
def test_live_secrets_reach_the_run_and_the_fail_stop_only():
    wf = (ROOT / ".github/workflows/intraday.yml").read_text(encoding="utf-8")
    run, fail_stop = wf.split("\n  fail-stop:\n")
    for name in ("ALPACA_LIVE_KEY", "ALPACA_LIVE_SECRET"):
        line = "          %s: ${{ secrets.%s }}\n" % (name, name)
        assert run.count(line) == 1 and fail_stop.count(line) == 1
    assert run.count("VENUE_ACCOUNT_LIVE: ${{ secrets.VENUE_ACCOUNT_LIVE }}") == 1
    probe = (ROOT / ".github/workflows/barrier_probe.yml").read_text(encoding="utf-8")
    assert "LIVE_" not in probe and "ACCOUNT_LIVE" not in probe
