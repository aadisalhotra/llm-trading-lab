"""The pinned venue account and probe cash by account (Batch 4 item (f); H-OPS-44)."""
from __future__ import annotations

import copy
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.execution import account_pin as ap  # noqa: E402
from src.execution import administrative as adm  # noqa: E402
from src.execution import executor as ex  # noqa: E402

SHIPPED = json.loads((ROOT / "config" / "settings.json").read_text(encoding="utf-8"))
NEW = "PAFAKE00001"
ENV = "VENUE_ACCOUNT_BROKER_PAPER"


def pinned(since: str | None = "2026-12-05T14:00:00+00:00") -> dict:
    s = copy.deepcopy(SHIPPED)
    s["venue_account"]["broker_paper"] = {"since": since}
    return s


class FakeBroker:
    reads = 0

    def __init__(self, mode, **kw):
        self.mode, self.base_url, self.fill_deadline_seconds = mode, "https://paper-api.example", 300
        self.number = FakeBroker.number

    def get_account(self):
        FakeBroker.reads += 1
        return {"account_number": self.number, "cash": "1"}


@pytest.fixture
def broker(monkeypatch):
    FakeBroker.reads, FakeBroker.number = 0, NEW
    monkeypatch.setattr(ex, "BrokerClient", FakeBroker)
    monkeypatch.setenv(ENV, NEW)
    return FakeBroker


def test_the_shipped_settings_pin_nothing_yet_and_hold_no_identifier():
    assert SHIPPED["venue_account"]["broker_paper"] == {"since": None}
    assert ap.since(SHIPPED, "broker_paper") is None


def test_the_repo_never_holds_the_identifier_or_a_hash_of_it():
    s = copy.deepcopy(SHIPPED)
    s["venue_account"]["broker_paper"]["account_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="holds only `since`"):
        ap.since(s, "broker_paper")


def test_unpinned_the_executor_reads_nothing_even_with_the_secret_set(broker):
    e = ex.Executor(settings=SHIPPED)
    assert e.broker_enabled and broker.reads == 0


@pytest.mark.parametrize("secret", [None, "", "   "])
def test_unpinned_an_unset_or_empty_secret_changes_nothing(broker, monkeypatch, secret):
    """Hub H-OPS-64 (a): before the handover (since null) the order path runs
    exactly as today whatever the secret holds: no account read, no refusal,
    no exception. The check binds only once the handover commits `since`."""
    if secret is None:
        monkeypatch.delenv(ENV, raising=False)
    else:
        monkeypatch.setenv(ENV, secret)
    e = ex.Executor(settings=SHIPPED)
    assert e.broker_enabled and broker.reads == 0
    assert ap.check_venue_account(FakeBroker("broker_paper"), SHIPPED, "broker_paper") == {
        "pinned": False, "matches": None, "account": None}
    assert broker.reads == 0


def test_pinned_the_executor_accepts_the_expected_account(broker):
    ex.Executor(settings=pinned())
    assert broker.reads == 1


def test_pinned_the_executor_refuses_another_account_showing_last_four_only(broker):
    broker.number = "PAOLD000009"
    with pytest.raises(ap.VenueAccountMismatch) as e:
        ex.Executor(settings=pinned())
    msg = str(e.value)
    assert "PAOLD000009" not in msg and NEW not in msg
    assert "...0009" in msg and "...0001" in msg


def test_pinned_with_the_secret_unset_is_a_refusal_not_a_pass(broker, monkeypatch):
    monkeypatch.delenv(ENV)
    with pytest.raises(ap.VenueAccountMismatch, match="is not: the pinned account cannot be checked"):
        ex.Executor(settings=pinned())
    assert broker.reads == 0


def test_a_blank_secret_counts_as_unset(broker, monkeypatch):
    monkeypatch.setenv(ENV, "   ")
    with pytest.raises(ap.VenueAccountMismatch):
        ex.Executor(settings=pinned())


def test_an_account_without_a_number_is_not_a_match(broker):
    broker.number = None
    with pytest.raises(ap.VenueAccountMismatch, match="names no account number"):
        ex.Executor(settings=pinned())


def test_a_since_without_offset_raises():
    with pytest.raises(ValueError, match="UTC offset"):
        ap.since(pinned("2026-12-05T14:00:00"), "broker_paper")


def test_the_tail_shows_four_characters_at_most():
    assert ap.tail("PA1234567890") == "...7890" and ap.tail(None) == "(none)"
    assert not ap.matches("PA1", None) and not ap.matches(None, "PA1") and ap.matches(" PA1 ", "PA1")


def test_the_paper_mode_never_reads_an_account(broker):
    s = pinned()
    s["mode"] = "paper"
    ex.Executor(settings=s)
    assert broker.reads == 0


def test_both_order_workflows_pass_the_secret():
    for wf in ("intraday.yml", "barrier_probe.yml"):
        src = (ROOT / ".github" / "workflows" / wf).read_text(encoding="utf-8")
        assert f"{ENV}: ${{{{ secrets.{ENV} }}}}" in src, wf


# ------------------------------------------------------- probe cash by account

def _probe(tmp_path, rows):
    d = tmp_path / "barrier_probe"
    d.mkdir()
    (d / "2026-12.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    return d


def _run(started, cash, delta=None):
    return {"phase": "FINISHED", "mode": "broker_paper", "started_utc": started,
            "residual_cash_usd": cash, "position_delta": delta or {}, "cycle_id": started}


def test_probe_cash_and_positions_count_from_the_pinned_account_start(tmp_path):
    d = _probe(tmp_path, [_run("2026-11-27T15:37:31+00:00", -3.01, {"F": 1.0}),
                          _run("2026-12-07T15:37:31+00:00", -0.10),
                          _run("2026-12-08T15:37:31+00:00", -0.07, {"F": 2.0})])
    since = datetime(2026, 12, 5, 14, tzinfo=timezone.utc)
    assert adm.administrative_cash_usd("broker_paper", d) == pytest.approx(-3.18)
    assert adm.administrative_cash_usd("broker_paper", d, since=since) == pytest.approx(-0.17)
    assert adm.administrative_positions("broker_paper", d) == {"F": 3.0}
    assert adm.administrative_positions("broker_paper", d, since=since) == {"F": 2.0}


def test_a_probe_record_without_a_start_cannot_be_scoped(tmp_path):
    rec = _run("2026-12-07T15:37:31+00:00", -0.1)
    del rec["started_utc"]
    d = _probe(tmp_path, [rec])
    with pytest.raises(ValueError, match="started_utc"):
        adm.administrative_cash_usd("broker_paper", d, since=datetime(2026, 12, 5, tzinfo=timezone.utc))


def test_both_reconciliation_callers_scope_probe_terms_by_the_pin():
    for rel in ("src/execution/reconciliation.py", "src/logging/venue_check.py"):
        src = (ROOT / rel).read_text(encoding="utf-8")
        assert "administrative_cash_usd(mode, since=start)" in src, rel
        assert "administrative_positions(mode, since=start)" in src, rel


def test_the_pipeline_pages_and_stops_on_a_mismatch():
    src = (ROOT / "src" / "pipeline.py").read_text(encoding="utf-8")
    i = src.index("executor = Executor()")
    block = src[i - 40:i + 600]
    assert "except VenueAccountMismatch" in block and '"CRITICAL"' in block and "raise" in block
    # The guard sits before any book runs.
    assert i < src.index("ThreadPoolExecutor(max_workers")


def test_the_check_helper_prints_last_four_and_the_verdict(monkeypatch, capsys):
    sys.path.insert(0, str(ROOT / "scripts"))
    import venue_account_check as vc

    class C:
        number = NEW

        def __init__(self, mode):
            pass

        def get_account(self):
            return {"account_number": C.number}
    monkeypatch.setattr("src.execution.broker.BrokerClient", C)
    monkeypatch.setattr(vc, "load_env", lambda: None)
    monkeypatch.setenv(ENV, NEW)
    assert vc.main() == 0
    out = capsys.readouterr().out
    assert "MATCH" in out and "...0001" in out and NEW not in out
    C.number = "PAOTHER0002"
    assert vc.main() == 1
    out = capsys.readouterr().out
    assert "MISMATCH" in out and "PAOTHER0002" not in out
    monkeypatch.delenv(ENV)
    assert vc.main() == 2
