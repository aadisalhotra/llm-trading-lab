"""The nightly venue record (H-OPS-205): B5 on a schedule, and the fee and fill capture."""
from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts import nightly_venue_record as nv  # noqa: E402

b5 = nv.b5
ACCT, ACCT_ID = "PA3XYZ9QWERT", "11111111-2222-3333-4444-555555555555"
DAY = date(2026, 12, 21)
CYC = "20261221T150000Z"
SETTINGS = {"mode": "broker_paper", "models": {"cb_opus": {}, "cb_grok": {}},
            "venue_account": {"broker_paper": {"since": "2026-12-06T00:00:00-05:00"}}}


def order(oid, coid, at="2026-12-21T15:01:00Z"):
    return {"id": oid, "client_order_id": coid, "symbol": "AAPL", "side": "sell",
            "status": "filled", "submitted_at": at}


def fill(aid, oid, side="sell", qty="2", price="10.5", at="2026-12-21T15:01:01Z"):
    return {"id": aid, "activity_type": "FILL", "type": "fill", "order_id": oid, "side": side,
            "qty": qty, "price": price, "symbol": "AAPL", "transaction_time": at}


def fee(aid, sub="REG", amount="-0.03", day="2026-12-21"):
    return {"id": aid, "activity_type": "FEE", "activity_sub_type": sub, "net_amount": amount,
            "date": day, "description": f"{sub} fee for proceed of $21 on {day} by {ACCT}"}


class Venue:
    """The client's surface. Records every call."""

    def __init__(self, orders=(), activities=(), number=ACCT):
        self.orders, self.activities, self.number, self.calls = list(orders), list(activities), number, []

    def get_account(self):
        return self._request("GET", "/v2/account")

    def _request(self, method, path, params=None, timeout=None, body=None):
        self.calls.append((method, path))
        if path == "/v2/account":
            return {"id": ACCT_ID, "account_number": self.number, "cash": "92333.36"}
        return self.orders if path == "/v2/orders" else self.activities


@pytest.fixture(autouse=True)
def pinned(monkeypatch):
    monkeypatch.setenv("VENUE_ACCOUNT_BROKER_PAPER", ACCT)


def run_capture(venue, tmp_path, stamp="2026-12-22T02:45:00+00:00"):
    return nv.capture(venue, SETTINGS, DAY, tmp_path, stamp)


# --------------------------------------------------------------- which session
@pytest.mark.parametrize("now, expected", [
    ("2026-12-22T02:45:00+00:00", date(2026, 12, 21)),   # the primary run
    ("2026-12-22T08:15:00+00:00", date(2026, 12, 21)),   # the backup
    ("2026-12-22T21:30:00+00:00", date(2026, 12, 21)),   # after the close, before the fees post
    ("2026-12-25T02:45:00+00:00", date(2026, 12, 24)),   # early close
    ("2026-12-26T02:45:00+00:00", date(2026, 12, 24)),   # Christmas night repeats it
    ("2027-01-05T02:45:00+00:00", date(2027, 1, 4)),
])
def test_the_session_is_the_last_one_whose_fees_have_posted(now, expected):
    assert nv.last_finished_session(datetime.fromisoformat(now)) == expected


# --------------------------------------------------------------------- capture
def test_every_activity_type_is_kept_and_fills_carry_their_book(tmp_path):
    v = Venue([order("o1", f"cb_opus-{CYC}-00-a0"), order("o2", f"FORCED_PROBE_X-{CYC}-00-a0")],
              [fill("f1", "o1"), fill("f2", "o2", "buy"), fee("r1"), fee("c1", "CAT", "-0.01"),
               {"id": "d1", "activity_type": "DIV", "net_amount": "0.11", "date": "2026-12-21"}])
    row = run_capture(v, tmp_path)
    rows = {r["activity"]["id"]: r for r in nv.read_rows(tmp_path, "activities")}
    assert set(rows) == {"f1", "f2", "r1", "c1", "d1"}
    assert rows["f1"]["book"] == "cb_opus" and rows["f2"]["book"] == "FORCED_PROBE_X"
    assert rows["f1"]["activity"] == v.activities[0]                 # raw
    assert row["postings"] == {"DIV": "0.11", "FEE/CAT": "-0.01", "FEE/REG": "-0.03"}
    assert row["fills_by_book"]["cb_opus"] == {"sell_proceeds": "21.0", "shares_sold": "2",
                                               "executed_shares": "2", "executed_fills": 1, "sell_fills": 1}
    assert row["fills_by_book"]["FORCED_PROBE_X"]["sell_proceeds"] == "0"
    assert row["fills_by_book"]["FORCED_PROBE_X"]["sell_fills"] == 0
    assert row["clean"] and not row["fee_posting_absent"]
    assert {m for m, _ in v.calls} == {"GET"}


def test_partial_fills_of_one_order_count_singly(tmp_path):
    v = Venue([order("o1", f"cb_opus-{CYC}-00-a0")], [fill("f1", "o1", qty="1"), fill("f2", "o1", qty="1")])
    book = run_capture(v, tmp_path)["fills_by_book"]["cb_opus"]
    assert (book["executed_fills"], book["sell_fills"], book["shares_sold"]) == (2, 2, "2")


def test_a_second_run_adds_nothing_and_a_late_fee_is_picked_up(tmp_path):
    v = Venue([order("o1", f"cb_opus-{CYC}-00-a0")], [fill("f1", "o1")])
    assert run_capture(v, tmp_path)["fee_posting_absent"]
    assert run_capture(v, tmp_path)["new_rows"] == 0
    v.activities.append(fee("r1"))
    late = run_capture(v, tmp_path, "2026-12-22T08:15:00+00:00")
    assert late["new_rows"] == 1 and late["postings"] == {"FEE/REG": "-0.03"}
    assert len(nv.read_rows(tmp_path, "activities")) == 2


def test_a_changed_or_vanished_activity_is_a_finding_and_the_first_row_survives(tmp_path):
    v = Venue([], [fee("r1"), fee("r2", "CAT", "-0.01")])
    run_capture(v, tmp_path)
    v.activities = [fee("r1", amount="-0.05")]
    row = run_capture(v, tmp_path)
    assert row["revised"] == ["r1"] and row["recorded_but_gone_at_venue"] == ["r2"] and not row["clean"]
    amounts = [r["activity"]["net_amount"] for r in nv.read_rows(tmp_path, "activities")
               if r["activity"]["id"] == "r1"]
    assert amounts == ["-0.03", "-0.05"]


def test_a_fill_whose_order_is_unknown_is_a_finding(tmp_path):
    row = run_capture(Venue([], [fill("f1", "nowhere")]), tmp_path)
    assert row["fills_without_a_book_tag"] == ["f1"] and not row["clean"]


def test_the_account_number_is_in_no_file(tmp_path):
    a = fee("r1") | {"account_id": ACCT_ID}
    run_capture(Venue([], [a]), tmp_path)
    text = "".join(p.read_text(encoding="utf-8") for p in tmp_path.glob("*"))
    assert ACCT not in text and ACCT_ID not in text and "[account]" in text


def test_a_credential_in_the_data_stops_the_write(tmp_path, monkeypatch):
    monkeypatch.setenv("ALPACA_LIVE_SECRET", "s3cr3tvalue")
    with pytest.raises(Exception, match="nothing written"):
        run_capture(Venue([], [fee("r1") | {"note": "s3cr3tvalue"}]), tmp_path)
    assert not list(tmp_path.glob("*"))


# -------------------------------------------------------------- set difference
def compare(orders, recorded=(), uncovered=(), cycles=(CYC,)):
    return b5.compare(orders, cycles={"cb_opus": set(cycles)}, recorded_ids={"cb_opus": set(recorded)},
                      probe_records={CYC}, uncovered=list(uncovered))


GOOD = f"cb_opus-{CYC}-00-a0"


def test_a_matched_order_is_clean():
    assert compare([order("o1", GOOD)], [GOOD])["clean"]


@pytest.mark.parametrize("key, kwargs", [
    ("unaccounted", dict(orders=[order("o1", GOOD)], cycles=())),
    ("recorded_not_at_venue", dict(orders=[], recorded=[GOOD])),
    ("unknown_segment", dict(orders=[order("o1", "whoknows")])),
    ("probe_cycles_unrecorded", dict(orders=[order("o1", "FORCED_PROBE_X-20261221T160000Z-00-a0")])),
    ("outside_session", dict(orders=[order("o1", GOOD, "2026-12-24T18:05:00Z")])),   # 13:05, early close
    ("books_without_a_session_record", dict(orders=[], uncovered=["cb_opus"])),
])
def test_each_finding_is_named_and_not_clean(key, kwargs):
    out = compare(**kwargs)
    assert [k for k in b5.FINDINGS if out[k]] == [key] and not out["clean"]


def test_the_wrong_account_is_unreadable_never_clean(tmp_path):
    row = nv.set_difference(Venue(number="PA0OTHER0000"), SETTINGS, DAY, tmp_path, "t")
    assert row["outcome"] == "unreadable" and row["error"] == "VenueAccountMismatch"
    assert nv.read_rows(tmp_path, "set_difference") == [row]


def test_an_unpinned_mode_is_unreadable(tmp_path):
    live = SETTINGS | {"mode": "live"}
    assert nv.set_difference(Venue(), live, DAY, tmp_path, "t")["outcome"] == "unreadable"
    with pytest.raises(RuntimeError, match="not set"):
        nv.capture(Venue(), live, DAY, tmp_path, "t")


def test_a_session_with_no_committed_record_is_not_covered(monkeypatch):
    rec = json.dumps({"date": "2026-12-21", "execution_mode": "broker_paper"})
    monkeypatch.setattr(b5, "git_show", lambda p: rec if "cb_opus" in p else None)
    assert b5.books_without_a_record(DAY, ["cb_opus", "cb_grok"], "broker_paper") == ["cb_grok"]
    assert b5.books_without_a_record(DAY, ["cb_opus"], "live") == ["cb_opus"]


# ---------------------------------------------------------------------- reader
class Flaky:
    def __init__(self, *statuses):
        self.statuses, self.calls = list(statuses), 0

    def _request(self, method, path, params=None, timeout=None):
        self.calls += 1
        if self.statuses:
            raise nv.BrokerAPIError("down", status=self.statuses.pop(0))
        return {"ok": True}


def test_a_transient_failure_is_retried_and_a_refusal_is_not(monkeypatch):
    monkeypatch.setattr(nv._time, "sleep", lambda s: None)
    c = Flaky(0, 503, 429)
    assert nv.Reader(c).get_account() == {"ok": True} and c.calls == 4
    for statuses, calls in (((0, 0, 0, 0), 4), ((403,), 1)):
        c = Flaky(*statuses)
        with pytest.raises(nv.BrokerAPIError):
            nv.Reader(c).get_account()
        assert c.calls == calls


def test_the_reader_refuses_anything_but_a_get():
    c = Flaky()
    with pytest.raises(ValueError):
        nv.Reader(c)._request("POST", "/v2/orders")
    assert c.calls == 0


# ------------------------------------------------------------------------ main
def _main(monkeypatch, tmp_path, diff, cap):
    sent = []
    monkeypatch.setattr(nv, "load_env", lambda: None)
    monkeypatch.setattr(nv, "load_settings", lambda: SETTINGS)
    monkeypatch.setattr(nv, "BrokerClient", lambda mode: Venue())
    monkeypatch.setattr(nv, "set_difference", lambda *a: diff)

    def capture(*a):
        if isinstance(cap, Exception):
            raise cap
        return cap
    monkeypatch.setattr(nv, "capture", capture)
    monkeypatch.setattr(nv, "email", lambda s, d, lines: sent.append(lines) or True)
    return nv.main(["--out", str(tmp_path)]), sent


CLEAN_DIFF = {"outcome": "clean", "clean": True} | {k: [] for k in b5.FINDINGS}
CLEAN_CAP = {"clean": True, "revised": [], "recorded_but_gone_at_venue": [],
             "fills_without_a_book_tag": [], "fee_posting_absent": False}


@pytest.mark.parametrize("diff, cap, code", [
    (CLEAN_DIFF, CLEAN_CAP, 0),
    (CLEAN_DIFF | {"clean": False, "outcome": "finding", "unaccounted": [{}]}, CLEAN_CAP, 1),
    ({"outcome": "unreadable", "clean": False, "error": "X"}, CLEAN_CAP, 2),
    (CLEAN_DIFF, CLEAN_CAP | {"clean": False, "revised": ["r1"]}, 1),
    (CLEAN_DIFF, RuntimeError("down"), 2),
])
def test_exit_code_and_one_alert(monkeypatch, tmp_path, diff, cap, code):
    got, sent = _main(monkeypatch, tmp_path, diff, cap)
    assert got == code and len(sent) == (1 if code else 0)


# ------------------------------------------------------- workflow and template
WF = (ROOT / ".github/workflows/nightly_venue.yml").read_text(encoding="utf-8")


def test_the_workflow_runs_after_the_fees_post_and_commits_only_its_folder():
    # Read as text: PyYAML is not in the production lock.
    crons = re.findall(r'^    - cron: "(.+)"$', WF, re.M)
    assert crons == ["45 2 * * 2-6", "15 8 * * 2-6"]
    for c in crons:
        minute, hour = c.split()[:2]
        run = datetime(2026, 12, 22, int(hour), int(minute), tzinfo=timezone.utc)
        assert nv.last_finished_session(run) == DAY
    assert re.findall(r"git add (\S+)", WF) == ["data/venue_nightly/"]
    assert re.findall(r"^  group: (.+)$", WF, re.M) == ["nightly-venue"]
    for name in ("ALPACA_LIVE_KEY", "ALPACA_LIVE_SECRET", "VENUE_ACCOUNT_LIVE", "VENUE_ACCOUNT_BROKER_PAPER"):
        assert "          %s: ${{ secrets.%s }}\n" % (name, name) in WF


def test_the_external_start_is_there_with_the_schedule_as_backup():
    """A duplicate start is harmless: runs queue in one group, and
    test_a_second_run_adds_nothing_and_a_late_fee_is_picked_up covers the capture."""
    assert "types: [nightly-kick]" in WF
    assert 'cron: "45 2 * * 2-6"' in WF and 'cron: "15 8 * * 2-6"' in WF
    assert "group: nightly-venue" in WF and "cancel-in-progress: false" in WF


def test_the_template_names_the_fields_the_capture_writes(tmp_path):
    text = (ROOT / "docs/ops/nightly_reconciliation_template.md").read_text(encoding="utf-8")
    row = run_capture(Venue(), tmp_path)
    for field in ("captured_at", "account_cash", "fee_posting_absent"):
        assert f"`{field}`" in text and field in row
