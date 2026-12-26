"""The live account read back before the first live order (H-RES-126 section 1.3; Go/No-Go item 3)."""
from __future__ import annotations

import importlib.util
import io
import json
import sys
from pathlib import Path

import pytest

from src.execution import live_baseline as lb

ROOT = Path(__file__).resolve().parents[1]
NUMBER = "987654321"
FIVE = ["cb_sonnet", "cb_opus", "cb_astra", "cb_grok", "gemini"]
SETTINGS = {"mode": "live", "starting_capital": {"live": 2000},
            "capital_structure": {"live_cohort_book_count": 5, "live_cohort_keys": FIVE, "reserve_master_usd": 500}}
FOUR = SETTINGS | {"capital_structure": {"live_cohort_book_count": 4, "live_cohort_keys": FIVE[:4],
                                         "reserve_master_usd": 500, "idle_cash_usd": 2000.0}}


def venue(**changes):
    v = {"/v2/account": {"id": "uuid-1", "account_number": NUMBER, "status": "ACTIVE", "currency": "USD",
                         "cash": "10500", "multiplier": "1", "shorting_enabled": False, "trading_blocked": False,
                         "account_blocked": False, "trade_suspended_by_user": False,
                         "options_trading_level": 0, "options_approved_level": 0},
         "/v2/account/configurations": {"fractional_trading": True, "no_shorting": True, "suspend_trade": False,
                                        "max_margin_multiplier": "1", "max_options_trading_level": 0},
         "/v2/orders": [], "/v2/positions": []}
    for k, x in changes.items():
        for path in ("/v2/account", "/v2/account/configurations"):
            if k in v[path]:
                v[path][k] = x
                break
        else:
            v[f"/v2/{k}"] = x
    return v


class Broker:
    def __init__(self, answers):
        self.answers, self.calls = answers, []

    def _request(self, method, path, params=None):
        self.calls.append((method, path))
        if isinstance(self.answers, Exception):
            raise self.answers
        return self.answers[path]


def gate(answers, settings=SETTINGS):
    alerts, broker = [], Broker(answers)
    try:
        out = lb.require_baseline(broker, settings, lambda *a, **k: alerts.append((a, k)), slot="2027-01-04T09:30")
    except Exception as e:  # noqa: BLE001
        out = e
    return out, alerts, broker


@pytest.fixture(autouse=True)
def folder():
    lb.RECORD.parent.mkdir(parents=True, exist_ok=True)


def test_a_registered_account_is_recorded_once_without_an_identifier():
    out, alerts, broker = gate(venue())
    assert out["cash_difference_usd"] == "0.00" and out["books"] == FIVE and not alerts
    text = lb.RECORD.read_text(encoding="utf-8")
    assert json.loads(text) == out and NUMBER not in text and "uuid-1" not in text
    assert {m for m, _ in broker.calls} == {"GET"}
    assert gate(venue(positions=[{}]))[0] is None                       # the record exists: nothing is read


@pytest.mark.parametrize("change", [
    {"positions": [{"symbol": "AAPL"}]}, {"orders": [{"id": "o"}]}, {"multiplier": "2"}, {"multiplier": None},
    {"shorting_enabled": True}, {"no_shorting": False}, {"no_shorting": None}, {"fractional_trading": False},
    {"status": "ACCOUNT_UPDATED"}, {"trading_blocked": True}, {"account_blocked": True}, {"cash": None},
    {"trade_suspended_by_user": True}, {"suspend_trade": True}, {"positions": {"message": "x"}},
    {"cash": "10499.99"}, {"cash": "10500.01"}, {"cash": "8500"}, {"cash": "10000"}, {"cash": "12500"}], ids=str)
def test_anything_else_stops_the_run_before_an_order(change):
    out, alerts, _ = gate(venue(**change))
    assert isinstance(out, lb.LiveBaselineError) and not lb.RECORD.exists()
    assert len(alerts) == 1 and alerts[0][0][0] == "CRITICAL"


@pytest.mark.parametrize("change", [{"options_trading_level": 3}, {"max_margin_multiplier": "2"}], ids=str)
def test_an_inert_difference_is_recorded_and_the_by_hand_check_names_it(monkeypatch, capsys, change):
    out, alerts, _ = gate(venue(**change))
    assert len(out["noted"]) == 1 and out["blocking"] == [] and not alerts
    assert run_check(monkeypatch, venue(**change))[0] == 1 and next(iter(change)) in capsys.readouterr().out


def test_an_unreadable_account_stops_the_run():
    out, alerts, _ = gate(OSError("down"))
    assert isinstance(out, OSError) and len(alerts) == 1 and not lb.RECORD.exists()


def test_four_books_never_funded_for_the_fifth_hold_8500():
    unfunded = FOUR | {"capital_structure": FOUR["capital_structure"] | {"idle_cash_usd": 0.0}}
    assert gate(venue(cash="8500"), unfunded)[0]["cash_difference_usd"] == "0.00"
    lb.RECORD.unlink()
    assert isinstance(gate(venue(), unfunded)[0], lb.LiveBaselineError)


@pytest.mark.parametrize("settings, books, idle", [(SETTINGS, "10000.00", "0.00"), (FOUR, "8000.00", "2000.00")])
def test_the_account_holds_10500_with_five_books_or_four(settings, books, idle):
    out, alerts, _ = gate(venue(), settings)
    assert not alerts and lb.RECORD.exists() and out["expected_cash_usd"] == "10500.00"
    assert (out["books_cash_usd"], out["reserve_usd"], out["idle_cash_usd"]) == (books, "500.00", idle)


@pytest.mark.parametrize("cash, diff", [("8500", "-2000.00"), ("10500.01", "0.01"), ("10510", "10.00")])
def test_any_other_total_stops_four_books_too_and_names_the_difference(cash, diff):
    out, alerts, _ = gate(venue(cash=cash), FOUR)
    assert isinstance(out, lb.LiveBaselineError) and not lb.RECORD.exists()
    assert len(alerts) == 1 and f"difference {diff}" in alerts[0][0][2] and "idle 2000.00" in alerts[0][0][2]


@pytest.mark.parametrize("mode", ["paper", "broker_paper"])
def test_paper_reads_nothing(mode):
    out, alerts, broker = gate(venue(), SETTINGS | {"mode": mode})
    assert (out, alerts, broker.calls) == (None, [], [])


def test_the_pipeline_reads_back_before_any_book_starts():
    src = (ROOT / "src" / "pipeline.py").read_text(encoding="utf-8")
    assert src.index("executor = Executor()") < src.index("require_baseline(executor.broker") \
        < src.index("pool.submit(_run_model_threadsafe")


# ------------------------------------------------------- the by-hand script
spec = importlib.util.spec_from_file_location("live_account_check", ROOT / "scripts" / "live_account_check.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


NO_GOOGLE = "cb_sonnet,cb_opus,cb_astra,cb_grok,excluded"


def run_check(monkeypatch, answers, *args, secrets=True, number=NUMBER):
    monkeypatch.setattr(check, "load_env", lambda: None)
    for k, v in (("ALPACA_LIVE_KEY", "k" * 8), ("ALPACA_LIVE_SECRET", "s3cret"), ("VENUE_ACCOUNT_LIVE", number)):
        monkeypatch.setenv(k, v) if secrets else monkeypatch.delenv(k, raising=False)
    seen = []

    def opener(req, timeout):
        seen.append((req.get_method(), req.full_url))
        if isinstance(answers, Exception):
            raise answers
        return io.BytesIO(json.dumps(answers[req.full_url.removeprefix(check.LIVE_ENDPOINT).split("?")[0]]).encode())
    return check.main(list(args), opener), seen


def test_the_check_reads_only_the_live_endpoint(monkeypatch, capsys):
    code, seen = run_check(monkeypatch, venue())
    out = capsys.readouterr()
    assert code == 0 and "ALL MATCH" in out.out and "...4321" in out.out
    assert {m for m, _ in seen} == {"GET"} and all(u.startswith("https://api.alpaca.markets/v2/") for _, u in seen)
    assert not any(x in out.out + out.err for x in (NUMBER, "uuid-1", "s3cret", "kkkkkkkk"))


@pytest.mark.parametrize("answers, args, number, code, text", [
    (venue(multiplier="2"), (), NUMBER, 1, "multiplier"), (venue(cash="10500.02"), (), NUMBER, 1, "0.02"),
    (venue(), ("--lineup", NO_GOOGLE, "--idle-cash", "2000.00"), NUMBER, 0, "reserve 500.00, idle 2000.00"), (venue(), (), NUMBER, 0, "idle 0.00"),
    (venue(cash="8500"), ("--lineup", NO_GOOGLE, "--idle-cash", "2000.00"), NUMBER, 1, "-2000.00"),
    (venue(cash="8500"), ("--lineup", NO_GOOGLE), NUMBER, 0, "idle 0.00"),
    (venue(), ("--lineup", "cb_sonnet,cb_opus,cb_astra,grok,gemini"), NUMBER, 0, "cb_astra, grok, gemini"),
    (venue(), ("--lineup", "cb_sonnet,cb_opus,excluded,excluded,excluded"), NUMBER, 2, "Research ruling"),
    (venue(), ("--lineup", "grok,cb_opus,cb_astra,cb_grok,gemini"), NUMBER, 2, "one choice for each arm"), (venue(), ("--idle-cash", "2000.00"), NUMBER, 2, ""),
    (venue(), (), "111112222", 1, "...2222"), (OSError("x"), (), NUMBER, 3, "OSError")])
def test_what_differs_is_named(monkeypatch, capsys, answers, args, number, code, text):
    assert run_check(monkeypatch, answers, *args, number=number)[0] == code
    out = capsys.readouterr()
    assert text in out.out + out.err and NUMBER not in out.out + out.err


def test_an_unset_secret_is_named_not_shown(monkeypatch, capsys):
    code, seen = run_check(monkeypatch, venue(), secrets=False)
    assert code == 2 and not seen and "ALPACA_LIVE_KEY, ALPACA_LIVE_SECRET, VENUE_ACCOUNT_LIVE" in capsys.readouterr().err


def test_the_check_cannot_order_and_its_workflow_only_reads():
    src = (ROOT / "scripts" / "live_account_check.py").read_text(encoding="utf-8")
    assert "import broker" not in src and "execution.broker" not in src and "POST" not in src
    from src.execution import broker
    assert broker._ENDPOINTS["live"] == check.LIVE_ENDPOINT
    assert list(broker._CREDENTIALS["live"]) == [check.CREDENTIALS]
    wf = (ROOT / ".github/workflows/live_account_check.yml").read_text(encoding="utf-8")
    assert "  contents: read\n" in wf and "write" not in wf and "schedule:" not in wf and "push:" not in wf
    # The form offers each arm exactly its own books, or none, in the script's order.
    # Read as text: the production lock has no YAML parser.
    import re
    from src import config_loader as cl
    form = re.findall(r"^      (\w+_arm):\n        description: .*\n        type: choice\n        options: (\[.*\])\n"
                      r"        default: \"(\w+)\"\n", wf, re.M)
    block = json.loads((ROOT / "config" / "settings.json").read_text(encoding="utf-8"))["go_live"]
    assert [json.loads(options) for _, options, _ in form] == [[*b, cl.EXCLUDED] for b in cl.arm_books(block)]
    assert [default for _, _, default in form] == block["cohort"]
    assert "          LINEUP: " + ",".join("${{ inputs.%s }}" % a for a, _, _ in form) + "\n" in wf
    assert sys.modules.get("live_baseline") is None                     # loaded from its file, not installed
