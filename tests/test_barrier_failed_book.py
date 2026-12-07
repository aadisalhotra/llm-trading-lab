"""A venue book that places no order must not hold the others (hub H-OPS-88).

2026-12-07, 09:30 tick: cb_argon's decision call failed (503, API_ERROR), so
run_one_model returned before execute_decisions and the book never registered
with the cycle barrier. The four other venue books waited out
barrier_registration_timeout_seconds (300 s): their calls had all returned by
+162.9 s, their orders went in at +328.8 s, and nothing in the record showed it.

The fix: every path that skips execute_decisions abstains (an empty plan,
registered without blocking, as executor.py does for an empty plan), and a plan
still built by the registration timeout is tagged on the held books' rows as
BARRIER_REGISTRATION_TIMEOUT, naming the books that never registered.

These tests drive the real run_one_model, one thread per book, against a real
CycleBarrier. Only I/O and the model calls are stubbed; the executor stub
registers with the barrier exactly as Executor._submit_and_poll does.
"""
from __future__ import annotations

import threading
import time
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest

import src.pipeline as pipeline
from src.adapters import base
from src.adapters.base import DecisionResult, IdentityMismatch
from src.execution.barrier import (BARRIER_REGISTRATION_TIMEOUT_TAG, CycleBarrier,
                                   Intent, submission_order)
from src.portfolio.portfolio import IntradayState, Portfolio

ROOT = Path(__file__).resolve().parents[1]
ET = ZoneInfo("America/New_York")
RUN = datetime(2026, 12, 7, 9, 33, tzinfo=ET)

# Long enough that a hold to it is unmistakable, short enough to keep the suite fast.
TIMEOUT = 4.0
SLOW_OK = 0.4      # the slowest successful book's call
FAST_OK = 0.05


def _ok(model_key: str) -> DecisionResult:
    return DecisionResult(
        provider="fake", model_id_configured="m", model_id_returned="m",
        decisions=[{"action": "BUY", "ticker": "KO", "target_weight": 0.05,
                    "confidence": 0.6, "summary": "s", "reasoning": "r"}],
        overall_reasoning="", raw_response="{}", latency_seconds=0.1, success=True,
        metadata={"finish_reason": "end_turn"})


def _failed(error_class: str) -> DecisionResult:
    return DecisionResult(
        provider="fake", model_id_configured="m", model_id_returned="m", decisions=[],
        overall_reasoning="", raw_response="", latency_seconds=0.8, success=False,
        error=f"{error_class}: stubbed", error_class=error_class, metadata={"attempt": 1})


# Every class a failed decision can carry (src/adapters/base.py ERROR_CLASS_*);
# they all return through run_one_model's one failure branch.
FAILURE_CLASSES = [
    base.ERROR_CLASS_API_ERROR, base.ERROR_CLASS_TIMEOUT, base.ERROR_CLASS_TICK_DEADLINE,
    base.ERROR_CLASS_PARSE_FAILURE, base.ERROR_CLASS_IDENTITY_MISMATCH,
    base.ERROR_CLASS_DECISION_TRUNCATED, base.ERROR_CLASS_REFUSAL,
    base.ERROR_CLASS_ABNORMAL_FINISH, base.ERROR_CLASS_STREAM_INCOMPLETE,
    base.ERROR_CLASS_ACCOUNT_STATE,
]


class _Harness:
    """Stubs run_one_model's I/O; records each book's row, and when each venue
    book's barrier registration returned (its plan was built)."""

    def __init__(self, monkeypatch, behaviour: dict[str, object],
                 venue: set[str], halted: set[str] = frozenset()):
        self.rows: dict[str, dict] = {}
        self.released: dict[str, float] = {}
        self.registered: list[str] = []
        self.lock = threading.Lock()
        sp = monkeypatch.setattr

        def adapter_for(book):
            b = behaviour[book]

            def decide(s, u, images=None):
                if isinstance(b, tuple):            # ("ok", delay)
                    time.sleep(b[1])
                    return _ok(book)
                return _failed(b)

            def screen(s, u):
                if b == "SCREEN_IDENTITY":
                    raise IdentityMismatch("named another model", {"model_named": "x"})
                return ("{}", 0.01, {})
            return SimpleNamespace(supports_vision=False, generate_raw=screen,
                                   generate_decision=decide, provider_name="fake", model=book)

        # model_key reaches get_adapter only through cfg["model"] (the book key here).
        sp(pipeline, "get_adapter", lambda provider, model: adapter_for(model))
        sp(pipeline, "load_portfolio", lambda k: Portfolio(
            model_key=k, cash=2000.0, inception_value=2000.0, inception_date="2026-12-01",
            halted=k in halted,
            intraday=IntradayState(session_date="2026-12-07", runs_today=0)))
        for name, fn in {
            "save_portfolio": lambda p: None,
            "_position_stop_sweep": lambda *a, **k: ([], []),
            "build_screening_prompt": lambda *a, **k: ("S", "U"),
            "build_prompts": lambda *a, **k: ("S", "U", "v4", []),
            "hash_inputs": lambda *a: "h",
            "parse_screening_response": lambda *a: ["KO"],
            "read_recent_decisions": lambda *a, **k: [],
            "read_last_action_per_ticker": lambda *a, **k: {},
            "retain_call_inputs": lambda *a: {},
            "alert_if_flagged": lambda *a: False,
            "alert_if_account_state": lambda *a: None,
            "detect_memory_hit": lambda *a: False,
            "record_observation": lambda *a, **k: None,
            "detect_version_transition": lambda *a: None,
            "_compute_agreement_counts": lambda *a: {},
            "log_intraday_snapshot": lambda **k: None,
            "log_daily_snapshot": lambda *a, **k: None,
            "send_alert": lambda *a, **k: None,
            "evaluate_portfolio_stop": lambda *a: None,
            "alarm_unclassified_skips": lambda *a, **k: None,
            "alarm_fill_overruns": lambda *a, **k: None,
            "effective_mode": lambda k, s: "broker_paper" if k in venue else "paper",
            "handover_rules_apply": lambda *a: True,
        }.items():
            sp(pipeline, name, fn)
        sp(pipeline, "log_decision_run", lambda **k: self.rows.__setitem__(k["model_key"], k))

        def execute(portfolio, accepted, prices, run_date=None, barrier=None):
            # As Executor: a venue book registers its intents and blocks until
            # the plan is built; a paper book never touches the barrier.
            book = portfolio.model_key
            if barrier is not None and book in venue:
                with self.lock:
                    self.registered.append(book)
                barrier.register(book, [Intent(book=book, ticker="KO", action="BUY")])
                self.released[book] = time.monotonic()
            return []
        self.executor = SimpleNamespace(cycle_id="20261207T143312Z", execute_decisions=execute)

    def run(self, books: list[str], barrier: CycleBarrier) -> float:
        """Every book in its own thread; returns the monotonic start."""
        settings = pipeline.load_settings()
        log = pipeline.logging.getLogger("test_barrier_failed_book")
        errors: list[BaseException] = []

        def one(book):
            try:
                pipeline.run_one_model(book, {"provider": "fake", "model": book},
                                       {}, {"KO": 60.0}, self.executor, RUN, settings, log,
                                       is_eod=False, barrier=barrier)
            except BaseException as e:    # surfaced below, never swallowed
                errors.append(e)
        t0 = time.monotonic()
        threads = [threading.Thread(target=one, args=(b,)) for b in books]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=TIMEOUT * 3)
        assert not errors, errors
        return t0


def _barrier(venue: set[str]) -> CycleBarrier:
    return CycleBarrier(expected_books=venue, t=0, registration_timeout=TIMEOUT,
                        release_timeout=TIMEOUT)


VENUE = {"v_fast", "v_slow", "v_fail"}
BEHAVIOUR = {"v_fast": ("ok", FAST_OK), "v_slow": ("ok", SLOW_OK)}


# ---------------------------------------------------------------- the fix
@pytest.mark.parametrize("failure", FAILURE_CLASSES + ["SCREEN_IDENTITY"])
def test_a_failed_venue_book_does_not_hold_the_others(monkeypatch, failure):
    """Each failure class: the plan is built when the slowest SUCCESSFUL book
    registers, not at the registration timeout."""
    h = _Harness(monkeypatch, {**BEHAVIOUR, "v_fail": failure}, VENUE)
    barrier = _barrier(VENUE)
    t0 = h.run(sorted(VENUE), barrier)
    assert set(h.released) == {"v_fast", "v_slow"}
    for book, at in h.released.items():
        # Released by v_slow's registration (its call is SLOW_OK), far inside the timeout.
        assert at - t0 < SLOW_OK + 1.0 < TIMEOUT, (book, at - t0)
    assert barrier.abstained() == frozenset({"v_fail"})
    # The failed book's row is its failure row; no row carries the timeout tag.
    assert h.rows["v_fail"]["decision_result"].success is False
    for book in ("v_fast", "v_slow"):
        assert h.rows[book]["barrier_registration_timeout"] is None


def test_a_halted_venue_book_does_not_hold_the_others(monkeypatch):
    h = _Harness(monkeypatch, {**BEHAVIOUR, "v_fail": ("ok", 0.0)}, VENUE, halted={"v_fail"})
    barrier = _barrier(VENUE)
    t0 = h.run(sorted(VENUE), barrier)
    assert "v_fail" not in h.rows                     # a halted book writes no decision row
    assert max(h.released.values()) - t0 < SLOW_OK + 1.0
    assert barrier.abstained() == frozenset({"v_fail"})


def test_the_failed_book_counts_as_registered_like_an_empty_plan():
    """Rotation n is over every registered book, an empty plan included
    (executor.py's empty registration); an abstaining venue book is one."""
    b = _barrier({"a", "b", "c"})
    b.abstain("b")
    threading.Thread(target=b.register, args=("c", []), daemon=True).start()
    b.register("a", [Intent("a", "KO", "BUY")])
    assert sorted(b._registered) == ["a", "b", "c"]
    assert submission_order(sorted(b._registered), 1) == ["b", "c", "a"]
    assert b.registration_timeout_record("a") is None


def test_abstain_never_blocks_and_is_idempotent():
    b = _barrier({"a", "b"})
    t0 = time.monotonic()
    b.abstain("a")
    b.abstain("a")
    assert time.monotonic() - t0 < 0.5
    assert b.abstained() == frozenset({"a"})
    b.abstain("b")                                     # the last one builds the plan
    assert b._plan_ready.is_set()


def test_abstain_after_registering_changes_nothing():
    b = _barrier({"a", "b"})
    threading.Thread(target=b.register, args=("a", [Intent("a", "KO", "BUY")]),
                     daemon=True).start()
    time.sleep(0.1)
    b.abstain("a")                                     # the wrapper's finally, after a normal run
    assert b._registered["a"] == [Intent("a", "KO", "BUY")]
    assert b.abstained() == frozenset()


# ---------------------------------------------- the timeout path, still tagged
def test_the_registration_timeout_still_releases_and_is_tagged(monkeypatch):
    """A venue book whose call outlasts the timeout still cannot hold the
    others past it; the held books' rows name it. The late book is not tagged."""
    late = TIMEOUT + 0.5
    venue = {"v_fast", "v_late"}
    h = _Harness(monkeypatch, {"v_fast": ("ok", FAST_OK), "v_late": ("ok", late)}, venue)
    barrier = _barrier(venue)
    t0 = h.run(sorted(venue), barrier)
    assert TIMEOUT - 0.2 < h.released["v_fast"] - t0 < TIMEOUT + 1.0
    tag = h.rows["v_fast"]["barrier_registration_timeout"]
    assert tag["tag"] == BARRIER_REGISTRATION_TIMEOUT_TAG == "BARRIER_REGISTRATION_TIMEOUT"
    assert tag["missing_books"] == ["v_late"]
    assert tag["registration_timeout_seconds"] == TIMEOUT
    assert tag["plan_built_at"]
    assert h.rows["v_late"]["barrier_registration_timeout"] is None
    assert barrier.abstained() == frozenset()


def test_the_timeout_record_names_only_books_that_never_registered():
    b = CycleBarrier(expected_books={"a", "b", "c"}, t=0, registration_timeout=0.3)
    b.abstain("b")
    b.register("a", [])                                # c never comes: times out
    rec = b.registration_timeout_record("a")
    assert rec["missing_books"] == ["c"] and rec["tag"] == "BARRIER_REGISTRATION_TIMEOUT"
    assert b.registration_timeout_record("b") is None  # abstained: never held
    assert b.registration_timeout_record("c") is None  # never registered
    rec["missing_books"].append("x")                   # a copy, not the barrier's own
    assert b.registration_timeout_record("a")["missing_books"] == ["c"]


# ------------------------------------------------------ paper books unaffected
@pytest.mark.parametrize("paper_ok", [True, False])
def test_paper_books_are_unaffected(monkeypatch, paper_ok):
    """A paper book never enters the plan, failing or not, so it can neither
    hold the venue books nor change the rotation's n."""
    venue = {"v_fast", "v_slow"}
    behaviour = {**BEHAVIOUR, "p_book": ("ok", 0.0) if paper_ok else base.ERROR_CLASS_API_ERROR}
    h = _Harness(monkeypatch, behaviour, venue)
    barrier = _barrier(venue)
    t0 = h.run(["v_fast", "v_slow", "p_book"], barrier)
    assert sorted(barrier._registered) == ["v_fast", "v_slow"]
    assert barrier.abstained() == frozenset()
    assert max(h.released.values()) - t0 < SLOW_OK + 1.0
    assert h.rows["p_book"].get("barrier_registration_timeout") is None
    assert h.rows["p_book"]["decision_result"].success is paper_ok
    assert h.registered.count("p_book") == 0


def test_abstain_ignores_a_book_the_barrier_does_not_expect():
    b = _barrier({"a"})
    b.abstain("paper")
    assert "paper" not in b._registered and b.abstained() == frozenset()
    assert not b._plan_ready.is_set()


# ------------------------------------------------------------ the wiring
def _src(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8").replace("\r\n", "\n")


def test_every_early_return_in_run_one_model_abstains_first():
    src = _src("src/pipeline.py")
    one = src[src.index("def run_one_model("):src.index("def _eod_skip_reason(")]
    halted = one[one.index("if portfolio.halted:"):]
    assert halted.index("_abstain_from_barrier(barrier, model_key)") < halted.index("return {")
    fail = one[one.index("if not decision_result.success:"):]
    first = fail.index("_abstain_from_barrier(barrier, model_key)")
    assert first < fail.index("send_alert(") < fail.index('"status": "API_FAIL"')


def test_the_thread_wrapper_abstains_on_an_unhandled_error_and_on_any_other_exit():
    src = _src("src/pipeline.py")
    wrap = src[src.index("def _run_model_threadsafe("):src.index("per_model_results: list")]
    exc = wrap[wrap.index("except Exception as e:"):wrap.index("finally:")]
    assert exc.index("_abstain_from_barrier(barrier, model_key)") < exc.index("send_alert(")
    assert "_abstain_from_barrier(barrier, model_key)" in wrap[wrap.index("finally:"):]


def test_the_row_carries_the_field():
    src = _src("src/logging/decision_log.py")
    assert "barrier_registration_timeout: dict[str, Any] | None = None," in src
    assert '"barrier_registration_timeout": barrier_registration_timeout,' in src
