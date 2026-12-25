"""A venue book that places no order must not hold the others (hub H-OPS-88;
h_res_45_rulings_2026-12-07.md section 1, option (a)).

2026-12-07, 09:30 tick: cb_argon's decision call failed (503, API_ERROR), so
run_one_model returned before execute_decisions and the book never registered
with the cycle barrier. The four other venue books waited out
barrier_registration_timeout_seconds (300 s): their calls had all returned by
+162.9 s, their orders went in at +328.8 s, and nothing in the record showed it.

The fix (section 1.2): every path that skips execute_decisions abstains (an
empty plan, registered without blocking, as executor.py does for an empty
plan), the thread wrapper's finally included; a book registers once per cycle
and a repeat is a logged no-op; a plan still built by the registration timeout
is tagged on the held books' rows as BARRIER_REGISTRATION_TIMEOUT, naming the
books that never registered, and raises one WARN per cycle.

The section 1.4 demonstrations are named by number in each test's docstring.
They drive the real run_one_model through the real thread wrapper
(_guarded_model_run), one thread per book, against a real CycleBarrier. Only
I/O and the model calls are stubbed; the executor stub registers with the
barrier exactly as Executor._submit_and_poll does.
"""
from __future__ import annotations

import hashlib
import importlib.util
import inspect
import json
import logging
import random
import sys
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
from src.execution import barrier as new_barrier
from src.execution.barrier import (BARRIER_REGISTRATION_TIMEOUT_TAG, CycleBarrier,
                                   Intent, submission_order)
from src.execution.executor import Executor
from src.portfolio.portfolio import Holding, IntradayState, Portfolio

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"
ET = ZoneInfo("America/New_York")
RUN = datetime(2026, 12, 7, 9, 33, tzinfo=ET)
CYCLE = "20261207T143312Z"
BARRIER_LOG = "llmlab.execution.barrier"

# Long enough that a hold to it is unmistakable, short enough to keep the suite fast.
TIMEOUT = 4.0
SLOW_OK = 0.4      # the slowest successful book's call
FAST_OK = 0.05
PROMPT = SLOW_OK + 1.0   # "released by the slowest successful registration", well inside TIMEOUT


def _ok() -> DecisionResult:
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
    """Stubs run_one_model's I/O. Records each book's row, each alert, the
    order of events, and when each venue book's registration returned.

    behaviour[book]: ("ok", delay) | an ERROR_CLASS_* string (a failed call) |
    "SCREEN_IDENTITY" | "RAISE" (the call raises: an unhandled error before
    execute_decisions) | ("hang", event) (the call does not return until the
    event is set) | "REGISTER_THEN_RAISE" (registers, then raises)."""

    def __init__(self, monkeypatch, behaviour: dict[str, object], venue: set[str],
                 halted: frozenset[str] = frozenset(),
                 holdings: dict[str, dict[str, Holding]] | None = None):
        self.rows: dict[str, dict] = {}
        self.released: dict[str, float] = {}
        self.alerts: list[dict] = []
        self.events: list[tuple[str, str]] = []
        self.lock = threading.Lock()
        self.barrier: CycleBarrier | None = None
        sp = monkeypatch.setattr

        def note(book, what):
            with self.lock:
                self.events.append((book, what))

        def adapter_for(book):
            b = behaviour[book]

            def decide(s, u, images=None):
                note(book, "decision_call")
                if isinstance(b, tuple) and b[0] == "ok":
                    time.sleep(b[1])
                    return _ok()
                if isinstance(b, tuple) and b[0] == "hang":
                    b[1].wait(timeout=TIMEOUT * 4)
                    return _ok()
                if b == "RAISE":
                    raise RuntimeError("unhandled, before execute_decisions")
                if b == "REGISTER_THEN_RAISE":
                    return _ok()
                return _failed(b)

            def screen(s, u):
                if b == "SCREEN_IDENTITY":
                    raise IdentityMismatch("named another model", {"model_named": "x"})
                return ("{}", 0.01, {})
            return SimpleNamespace(supports_vision=False, generate_raw=screen,
                                   generate_decision=decide, provider_name="fake", model=book)

        # The book key reaches get_adapter as cfg["model"].
        sp(pipeline, "get_adapter", lambda provider, model: adapter_for(model))
        sp(pipeline, "load_portfolio", lambda k: Portfolio(
            model_key=k, cash=2000.0, inception_value=2000.0, inception_date="2026-12-01",
            halted=k in halted, holdings=dict((holdings or {}).get(k, {})),
            intraday=IntradayState(session_date="2026-12-07", runs_today=0)))
        for name, fn in {
            "save_portfolio": lambda p: None,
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
            "evaluate_portfolio_stop": lambda *a: None,
            "alarm_unclassified_skips": lambda *a, **k: None,
            "alarm_fill_overruns": lambda *a, **k: None,
            "effective_mode": lambda k, s: "broker_paper" if k in venue else "paper",
            "handover_rules_apply": lambda *a: True,
        }.items():
            sp(pipeline, name, fn)
        sp(pipeline, "send_alert", lambda sev, title, body, ctx=None, **k:
           self.alerts.append({"severity": sev, "title": title, "context": ctx, **k}))
        sp(pipeline, "log_decision_run", lambda **k: self.rows.__setitem__(k["model_key"], k))

        def execute(portfolio, accepted, prices, run_date=None, barrier=None):
            # As Executor: a venue book registers its intents and blocks until
            # the plan is built; a paper book never touches the barrier.
            book = portfolio.model_key
            if barrier is not None and book in venue:
                note(book, "register")
                barrier.register(book, [Intent(book=book, ticker="KO", action="BUY")])
                self.released[book] = time.monotonic()
            if behaviour.get(book) == "REGISTER_THEN_RAISE":
                raise RuntimeError("raised after registering")
            return []

        def force_liquidate(portfolio, tickers, prices, reason="RISK_STOP", run_date=None):
            # The real signature (no barrier parameter). Records whether the
            # book had registered with the barrier when its stop executed.
            book = portfolio.model_key
            registered = book in getattr(self.barrier, "_registered", {})
            note(book, f"force_liquidate:{','.join(tickers)}:registered={registered}")
            out = []
            for t in tickers:
                portfolio.holdings.pop(t, None)
                out.append(SimpleNamespace(ticker=t, side="SELL", executed=True,
                                           constraint="POSITION_STOP", stop_unprotected=False))
            return out
        self.executor = SimpleNamespace(cycle_id=CYCLE, execute_decisions=execute,
                                        force_liquidate=force_liquidate)

    def run(self, books: list[str], barrier: CycleBarrier) -> float:
        """Every book in its own thread through the production thread wrapper;
        returns the monotonic start."""
        self.barrier = barrier
        settings = pipeline.load_settings()
        log = logging.getLogger("test_barrier_failed_book")
        crashed: list[BaseException] = []
        self.results: dict[str, dict] = {}

        def one(book):
            try:
                self.results[book] = pipeline._guarded_model_run(
                    book, barrier, lambda: pipeline.run_one_model(
                        book, {"provider": "fake", "model": book}, {}, {"KO": 60.0},
                        self.executor, RUN, settings, log, is_eod=False, barrier=barrier),
                    log)
            except BaseException as e:    # the wrapper must not let anything out
                crashed.append(e)
        t0 = time.monotonic()
        self.threads = [threading.Thread(target=one, args=(b,), daemon=True) for b in books]
        for t in self.threads:
            t.start()
        return t0

    def join(self):
        for t in self.threads:
            t.join(timeout=TIMEOUT * 4)
        assert not any(t.is_alive() for t in self.threads)

    def run_all(self, books, barrier) -> float:
        t0 = self.run(books, barrier)
        self.join()
        return t0

    def timeout_warns(self) -> list[dict]:
        return [a for a in self.alerts if a.get("kind") == "barrier_registration_timeout"]


def _barrier(venue: set[str]) -> CycleBarrier:
    return CycleBarrier(expected_books=venue, t=0, registration_timeout=TIMEOUT,
                        release_timeout=TIMEOUT)


VENUE = {"v_fast", "v_slow", "v_fail"}
BEHAVIOUR = {"v_fast": ("ok", FAST_OK), "v_slow": ("ok", SLOW_OK)}


def _released_promptly(h: _Harness, t0: float) -> None:
    assert set(h.released) == {"v_fast", "v_slow"}
    for book, at in h.released.items():
        assert at - t0 < PROMPT < TIMEOUT, (book, at - t0)
    for book in ("v_fast", "v_slow"):
        assert h.rows[book]["barrier_registration_timeout"] is None
    assert h.timeout_warns() == []


# ---------------------------------------------------------- (1)-(3): the fix
@pytest.mark.parametrize("failure", FAILURE_CLASSES + ["SCREEN_IDENTITY"])
def test_1_a_failed_call_registers_empty_at_once(monkeypatch, failure):
    """Demonstration (1): a failed call on one venue book. It registers empty
    at once, the plan is built without waiting (at the slowest successful
    registration), and no hold tag appears. Every failure class."""
    h = _Harness(monkeypatch, {**BEHAVIOUR, "v_fail": failure}, VENUE)
    barrier = _barrier(VENUE)
    t0 = h.run_all(sorted(VENUE), barrier)
    _released_promptly(h, t0)
    assert barrier.abstained() == frozenset({"v_fail"})
    assert barrier._registered["v_fail"] == []
    assert h.rows["v_fail"]["decision_result"].success is False
    assert h.results["v_fail"]["status"] == "API_FAIL"


def test_2_a_halted_book_registers_empty_at_once(monkeypatch):
    """Demonstration (2): a halted venue book. The same: empty registration at
    once, plan built without waiting, no hold tag."""
    h = _Harness(monkeypatch, {**BEHAVIOUR, "v_fail": ("ok", 0.0)}, VENUE,
                 halted=frozenset({"v_fail"}))
    barrier = _barrier(VENUE)
    t0 = h.run_all(sorted(VENUE), barrier)
    _released_promptly(h, t0)
    assert "v_fail" not in h.rows                     # a halted book writes no decision row
    assert h.results["v_fail"]["status"] == "HALTED"
    assert barrier.abstained() == frozenset({"v_fail"})


def test_3_an_exception_before_execute_decisions_registers_by_the_wrapper(monkeypatch):
    """Demonstration (3): an exception before execute_decisions. The same, by
    way of the thread wrapper (_guarded_model_run): the except abstains before
    the CRITICAL alert, and the finally behind it."""
    h = _Harness(monkeypatch, {**BEHAVIOUR, "v_fail": "RAISE"}, VENUE)
    barrier = _barrier(VENUE)
    t0 = h.run_all(sorted(VENUE), barrier)
    _released_promptly(h, t0)
    assert h.results["v_fail"]["status"] == "ERROR"
    assert barrier.abstained() == frozenset({"v_fail"})
    assert [a["kind"] for a in h.alerts if a["severity"] == "CRITICAL"] == ["pipeline_error"]


def test_3_the_finally_alone_registers_a_book_that_raises_past_the_except(monkeypatch):
    """Demonstration (3), the finally on its own: a BaseException the except
    does not catch still leaves the book registered."""
    b = _barrier({"a", "b"})
    with pytest.raises(KeyboardInterrupt):
        pipeline._guarded_model_run("a", b, lambda: (_ for _ in ()).throw(KeyboardInterrupt()),
                                    logging.getLogger("t"))
    assert b.abstained() == frozenset({"a"})


# ---------------------------------------------- (4): the timeout, tagged, WARN
def test_4_a_hung_book_releases_the_others_at_the_timeout_tagged_and_warned(monkeypatch):
    """Demonstration (4): a book that hangs and never returns. The others are
    released at the registration timeout, their rows carry the hold tag naming
    the book, and one WARN is raised for the cycle (dedup key
    barrier_registration_timeout:<cycle_id>)."""
    hang = threading.Event()
    venue = {"v_fast", "v_slow", "v_hang"}
    h = _Harness(monkeypatch, {**BEHAVIOUR, "v_hang": ("hang", hang)}, venue)
    barrier = _barrier(venue)
    t0 = h.run(sorted(venue), barrier)
    deadline = time.monotonic() + TIMEOUT * 3
    while not ({"v_fast", "v_slow"} <= h.rows.keys()) and time.monotonic() < deadline:
        time.sleep(0.05)
    try:
        for book in ("v_fast", "v_slow"):
            assert TIMEOUT - 0.2 < h.released[book] - t0 < TIMEOUT + 1.0, book
            tag = h.rows[book]["barrier_registration_timeout"]
            assert tag["tag"] == BARRIER_REGISTRATION_TIMEOUT_TAG == "BARRIER_REGISTRATION_TIMEOUT"
            assert tag["missing_books"] == ["v_hang"]
            assert tag["registration_timeout_seconds"] == TIMEOUT and tag["plan_built_at"]
        assert "v_hang" not in h.rows                  # still hung: the others did not wait for it
        warns = h.timeout_warns()
        assert len(warns) == 1, warns                  # one per cycle, though two books were held
        assert warns[0]["severity"] == "WARN"
        assert warns[0]["dedup_key"] == f"barrier_registration_timeout:{CYCLE}"
        assert warns[0]["context"]["missing_books"] == ["v_hang"]
        assert "v_hang" in warns[0]["title"]
        pipeline._warn_registration_timeout(barrier, CYCLE)   # run_pipeline's backstop
        assert len(h.timeout_warns()) == 1
    finally:
        hang.set()
        h.join()
    # Once it returns, the hung book registers late: not held, so not tagged.
    assert h.rows["v_hang"]["barrier_registration_timeout"] is None
    assert barrier.abstained() == frozenset()


def test_4_the_timeout_record_names_only_books_that_never_registered():
    """Demonstration (4), at the barrier: held = registered and waiting; an
    abstained book is never held, and the record is handed out once."""
    b = CycleBarrier(expected_books={"a", "b", "c"}, t=0, registration_timeout=0.3)
    b.abstain("b")
    b.register("a", [])                                # c never comes: times out
    rec = b.registration_timeout_record("a")
    assert rec["missing_books"] == ["c"] and rec["tag"] == "BARRIER_REGISTRATION_TIMEOUT"
    assert b.registration_timeout_record("b") is None  # abstained: never held
    assert b.registration_timeout_record("c") is None  # never registered
    rec["missing_books"].append("x")                   # a copy, not the barrier's own
    assert b.registration_timeout_record("a")["missing_books"] == ["c"]
    assert b.claim_timeout_alert()["missing_books"] == ["c"]
    assert b.claim_timeout_alert() is None


def test_4_no_warn_when_the_plan_is_built_by_the_last_registration():
    b = _barrier({"a"})
    b.register("a", [])
    assert b.claim_timeout_alert() is None and b.registration_timeout_record("a") is None


# ------------------------------------- (5): every book registers, plan unchanged
def _old_barrier_module():
    """The barrier as it stood on main before the fix (25cbf0a72), frozen as a
    fixture. Its identity is checked as the git blob of that commit's file."""
    path = FIXTURES / "barrier_pre_h_ops_88.py"
    lf = path.read_bytes().replace(b"\r\n", b"\n")
    blob = hashlib.sha1(b"blob %d\0" % len(lf) + lf).hexdigest()
    assert blob == "4688a24a1e7518769b7ecaaf367998c9ec37e1a9"   # 25cbf0a72:src/execution/barrier.py
    name = "barrier_pre_h_ops_88"
    if name not in sys.modules:                # a dataclass module must be registered to exec
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


def _plan_when_all_register(module, t: int, intents: dict[str, list[tuple[str, str]]], **seats):
    """Every book registers (concurrently, as the book threads do); returns
    the built plan: the rotation's base order, the winners, the held gates."""
    books = set(intents)
    b = module.CycleBarrier(expected_books=books, t=t, registration_timeout=TIMEOUT, **seats)
    threads = [threading.Thread(target=b.register, args=(
        book, [module.Intent(book=book, ticker=tk, action=side) for tk, side in ii]))
        for book, ii in intents.items()]
    for th in threads:
        th.start()
    for th in threads:
        th.join(timeout=TIMEOUT * 2)
    assert b._plan_ready.is_set()
    return {"base": module.submission_order(sorted(b._registered), t),
            "winners": dict(b._winners), "gates": sorted(b._gates), "plan": b.plan()}


def test_5_recorded_ticks_give_an_identical_plan_before_and_after_the_fix():
    """Demonstration (5), on RECORDED inputs: the 12 ordinary ticks of
    2026-12-07 (every venue book registered), each venue book's submitted
    (ticker, side) as its intents, t from the slot. The plan (order, winners,
    rotation) is identical under the pre-fix barrier and the fixed one. None
    of the 12 had a contended ticker, so the synthetic test below carries the
    contended cases."""
    old = _old_barrier_module()
    rec = json.loads((FIXTURES / "barrier_intents_2026-12-07.json").read_text(encoding="utf-8"))
    assert len(rec["ticks"]) == 12
    for tick in rec["ticks"]:
        assert set(tick["intents"]) == {"cb_argon", "cb_astra", "cb_grok", "cb_opus", "cb_sonnet"}
        before = _plan_when_all_register(old, tick["t"], tick["intents"])
        after = _plan_when_all_register(new_barrier, tick["t"], tick["intents"])
        assert before == after, tick["cycle_id"]


def test_5_synthetic_contended_ticks_give_an_identical_plan_before_and_after():
    """Demonstration (5), on SYNTHETIC inputs: 300 seeded ticks of five venue
    books over four tickers and all four actions, so most carry contended
    tickers, at 300 consecutive t (every rotation offset). Identical plan
    before and after the fix, winners included."""
    old = _old_barrier_module()
    rng = random.Random(20261207)
    books = ["cb_argon", "cb_astra", "cb_grok", "cb_opus", "cb_sonnet"]
    contended = 0
    for k in range(300):
        intents = {b: [(rng.choice(["KO", "LLY", "MA", "DIS"]),
                        rng.choice(["BUY", "SELL", "SHORT", "COVER"]))
                       for _ in range(rng.randint(0, 3))] for b in books}
        t = 11640 + k
        before = _plan_when_all_register(old, t, intents)
        after = _plan_when_all_register(new_barrier, t, intents)
        assert before == after, (t, intents)
        contended += bool(after["winners"])
    assert contended > 200


def test_5_an_abstaining_book_joins_the_rotation_as_an_empty_plan_does():
    """Section 1.2(4): the rotation runs over every registered book, so an
    abstaining venue book counts in n exactly as an empty registration does."""
    # KO contended (a and c sell, d buys): sell-side goes first, so the
    # rotation alone picks between a and c. At t=6, n=4 (b counted) gives base
    # [c, d, a, b] and c wins; n=3 (b left out, the old timeout path) would
    # give [a, c, d] and a.
    intents = {"a": [("KO", "SELL")], "b": [], "c": [("KO", "SELL")], "d": [("KO", "BUY")]}
    empty = _plan_when_all_register(new_barrier, 6, intents)
    assert empty["winners"] == {"KO": ("c", "SELL")}
    b = CycleBarrier(expected_books=set(intents), t=6, registration_timeout=TIMEOUT)
    b.abstain("b")
    threads = [threading.Thread(target=b.register, args=(k, [Intent(k, tk, s) for tk, s in v]))
               for k, v in intents.items() if k != "b"]
    for th in threads:
        th.start()
    for th in threads:
        th.join(timeout=TIMEOUT)
    assert submission_order(sorted(b._registered), 6) == empty["base"]
    assert dict(b._winners) == empty["winners"] and sorted(b._gates) == empty["gates"]


# --------------------------------- (6): a triggered stop on a failing book
def test_6_a_failed_call_on_a_book_with_a_triggered_stop(monkeypatch):
    """Demonstration (6): a failed call on a venue book with a triggered stop.
    The real stop sweep runs before the call, its forced sale executes (and is
    on the failure row), the book had not registered with the barrier when the
    stop executed, and the others are not held."""
    stopped = {"KO": Holding(ticker="KO", shares=10.0, avg_cost=100.0)}   # KO at 60: -40%
    h = _Harness(monkeypatch, {**BEHAVIOUR, "v_fail": base.ERROR_CLASS_API_ERROR}, VENUE,
                 holdings={"v_fail": stopped})
    barrier = _barrier(VENUE)
    t0 = h.run_all(sorted(VENUE), barrier)
    _released_promptly(h, t0)
    mine = [what for book, what in h.events if book == "v_fail"]
    assert mine == ["force_liquidate:KO:registered=False", "decision_call"]
    forced = h.rows["v_fail"]["execution_results"]
    assert [(e.ticker, e.side, e.executed) for e in forced] == [("KO", "SELL", True)]
    assert any(a.get("kind") == "position_stop" for a in h.alerts)
    assert barrier.abstained() == frozenset({"v_fail"})


def test_6_force_liquidate_stays_ungated_by_the_barrier():
    """Demonstration (6), the regression guard: force_liquidate takes no
    barrier and never touches one, and the sweep hands it none."""
    assert "barrier" not in inspect.signature(Executor.force_liquidate).parameters
    assert "barrier" not in inspect.getsource(Executor.force_liquidate)
    sweep = inspect.getsource(pipeline._position_stop_sweep)
    assert "barrier" not in sweep and "executor.force_liquidate(" in sweep
    one = _src("src/pipeline.py")
    one = one[one.index("def run_one_model("):one.index("def _eod_skip_reason(")]
    assert one.index("_position_stop_sweep(") < one.index("adapter.generate_decision(")


# ------------------------------------- (7): a second registration is a no-op
def test_7_a_second_register_is_a_logged_no_op(caplog):
    """Demonstration (7): a second registration by the same book in one cycle
    is a no-op (the first plan stands, no second wait) and is logged at
    WARNING."""
    b = _barrier({"a"})
    b.register("a", [Intent("a", "KO", "BUY")])
    caplog.set_level(logging.DEBUG, logger=BARRIER_LOG)
    t0 = time.monotonic()
    b.register("a", [Intent("a", "LLY", "SELL")])
    assert time.monotonic() - t0 < 0.5
    assert b._registered["a"] == [Intent("a", "KO", "BUY")]
    rec = [r for r in caplog.records if "registered again" in r.getMessage()]
    assert [r.levelno for r in rec] == [logging.WARNING]


@pytest.mark.parametrize("first, routine, level", [
    ("register", True, logging.DEBUG),      # the wrapper's finally after a normal registration
    ("register", False, logging.WARNING),   # e.g. registered, then raised
    ("abstain", False, logging.WARNING),
    ("abstain", True, logging.DEBUG),
])
def test_7_a_repeat_abstain_is_a_logged_no_op(caplog, first, routine, level):
    """Demonstration (7), by abstain: a no-op, at DEBUG for the routine
    finally, at WARNING for any other repeat."""
    b = _barrier({"a", "b"})
    if first == "register":
        threading.Thread(target=b.register, args=("a", [Intent("a", "KO", "BUY")]),
                         daemon=True).start()
        time.sleep(0.1)
    else:
        b.abstain("a")
    before = dict(b._registered)
    caplog.set_level(logging.DEBUG, logger=BARRIER_LOG)
    b.abstain("a", routine=routine)
    assert dict(b._registered) == before
    assert b.abstained() == (frozenset({"a"}) if first == "abstain" else frozenset())
    rec = [r for r in caplog.records if "abstain is a no-op" in r.getMessage()]
    assert [r.levelno for r in rec] == [level]
    b.abstain("b")


def test_7_a_book_that_registered_then_raised(monkeypatch, caplog):
    """Demonstration (7), end to end: a venue book registers, then raises. The
    wrapper's except abstain is a no-op logged at WARNING, its finally a no-op
    at DEBUG; the first registration stands and nobody waits."""
    caplog.set_level(logging.DEBUG, logger=BARRIER_LOG)
    h = _Harness(monkeypatch, {**BEHAVIOUR, "v_fail": "REGISTER_THEN_RAISE"}, VENUE)
    barrier = _barrier(VENUE)
    t0 = h.run_all(sorted(VENUE), barrier)
    assert max(h.released.values()) - t0 < PROMPT
    assert barrier._registered["v_fail"] == [Intent("v_fail", "KO", "BUY")]
    assert barrier.abstained() == frozenset()
    assert h.results["v_fail"]["status"] == "ERROR"
    levels = [r.levelno for r in caplog.records
              if "v_fail already registered" in r.getMessage()]
    assert levels == [logging.WARNING, logging.DEBUG]


# ------------------------------------------------------ paper books unaffected
@pytest.mark.parametrize("paper_ok", [True, False])
def test_paper_books_are_unaffected(monkeypatch, paper_ok):
    """A paper book never enters the plan, failing or not, so it can neither
    hold the venue books nor change the rotation's n."""
    venue = {"v_fast", "v_slow"}
    behaviour = {**BEHAVIOUR, "p_book": ("ok", 0.0) if paper_ok else base.ERROR_CLASS_API_ERROR}
    h = _Harness(monkeypatch, behaviour, venue)
    barrier = _barrier(venue)
    t0 = h.run_all(["v_fast", "v_slow", "p_book"], barrier)
    assert sorted(barrier._registered) == ["v_fast", "v_slow"]
    assert barrier.abstained() == frozenset()
    assert max(h.released.values()) - t0 < PROMPT
    assert h.rows["p_book"].get("barrier_registration_timeout") is None
    assert h.rows["p_book"]["decision_result"].success is paper_ok
    assert ("p_book", "register") not in h.events


def test_abstain_ignores_a_book_the_barrier_does_not_expect(caplog):
    caplog.set_level(logging.DEBUG, logger=BARRIER_LOG)
    b = _barrier({"a"})
    b.abstain("paper")
    assert "paper" not in b._registered and b.abstained() == frozenset()
    assert not b._plan_ready.is_set()
    assert not [r for r in caplog.records if "paper" in r.getMessage()]


def test_abstain_never_blocks():
    b = _barrier({"a", "b"})
    t0 = time.monotonic()
    b.abstain("a")
    assert time.monotonic() - t0 < 0.5
    b.abstain("b")                                     # the last one builds the plan
    assert b._plan_ready.is_set()


# --------------------------------------------------- the abstained row field
def test_the_row_says_whether_the_book_abstained(monkeypatch, tmp_path):
    """H-OPS-90: `abstained` in the written row is true when the book registered
    through abstain, false through register, null with no barrier. The rows go
    through the real log_decision_run."""
    from src.logging import decision_log
    monkeypatch.setattr(decision_log, "TRADES_DIR", tmp_path)

    def written(h):
        for kwargs in h.rows.values():
            decision_log.log_decision_run(**kwargs)
        rows = {}
        for book in h.rows:
            path = tmp_path / f"{book}_2026-12.jsonl"
            rows[book] = json.loads(path.read_text(encoding="utf-8").splitlines()[-1])
        # Present on every row: an absent key means a row from before the field.
        return {book: row["abstained"] for book, row in rows.items()}

    behaviour = {"v_ok": ("ok", FAST_OK), "v_fail": base.ERROR_CLASS_API_ERROR,
                 "p_ok": ("ok", 0.0), "p_fail": base.ERROR_CLASS_API_ERROR}
    venue = {"v_ok", "v_fail"}
    with monkeypatch.context() as m:
        h = _Harness(m, behaviour, venue)
        h.run_all(sorted(behaviour), _barrier(venue))
        assert written(h) == {"v_ok": False, "v_fail": True, "p_ok": None, "p_fail": None}
    with monkeypatch.context() as m:               # no barrier at all: every row is null
        h = _Harness(m, behaviour, set())
        h.run_all(sorted(behaviour), None)
        assert written(h) == dict.fromkeys(behaviour)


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


def test_the_pipeline_runs_every_book_through_the_wrapper_and_warns_once():
    src = _src("src/pipeline.py")
    run = src[src.index("def run_pipeline("):]
    thread = run[run.index("def _run_model_threadsafe("):run.index("per_model_results: list")]
    assert "return _guarded_model_run(model_key, barrier, lambda: run_one_model(" in thread
    wrap = src[src.index("def _guarded_model_run("):src.index("def run_one_model(")]
    exc = wrap[wrap.index("except Exception as e:"):wrap.index("finally:")]
    assert exc.index("_abstain_from_barrier(barrier, model_key)") < exc.index("send_alert(")
    assert "_abstain_from_barrier(barrier, model_key, routine=True)" in wrap[wrap.index("finally:"):]
    after = run[run.index("models_elapsed = time.monotonic() - models_start"):]
    assert after.index("_warn_registration_timeout(barrier, executor.cycle_id)") < 400


def test_the_row_carries_the_field():
    src = _src("src/logging/decision_log.py")
    assert "barrier_registration_timeout: dict[str, Any] | None = None," in src
    assert '"barrier_registration_timeout": barrier_registration_timeout,' in src


# ------------------------------------- the live lineups' turns (hub H-OPS-251 item 4)
LIVE_FIVE = ["cb_sonnet", "cb_opus", "cb_astra", "cb_grok", "gemini"]
LIVE_FALLBACKS = {"cb_sonnet": "claude", "cb_opus": "claude_opus", "cb_astra": "gpt", "cb_grok": "grok"}


def _live_seats(lineup):
    """What the pipeline passes the barrier for a live lineup, from the committed settings."""
    from src import config_loader as cl
    s = json.loads((Path(__file__).resolve().parents[1] / "config" / "settings.json").read_text(encoding="utf-8"))
    s["mode"] = "live"
    s["capital_structure"] |= {"live_cohort_keys": lineup, "live_cohort_book_count": len(lineup)}
    return cl.barrier_seats(s)


def _compare_turns(swapped: list[str], ticks: int) -> None:
    """The five targets under the old barrier, against the same intents with the
    `swapped` arms on their fallbacks under this one: the same turns at every tick."""
    old = _old_barrier_module()
    name = {b: LIVE_FALLBACKS[b] if b in swapped else b for b in LIVE_FIVE}
    seats = _live_seats([name[b] for b in LIVE_FIVE])
    assert seats == {LIVE_FALLBACKS[b]: b for b in swapped}
    rng, first = random.Random(20270104), set()
    for t in range(12000, 12000 + ticks):
        # Every book is on one contended ticker (three sellers, two buyers) and some are on others.
        sides = rng.sample(["SELL", "SHORT", "SELL", "BUY", "COVER"], 5)
        intents = {b: [("KO", side)] + [(rng.choice(["LLY", "MA"]), rng.choice(["BUY", "SELL", "SHORT", "COVER"]))
                                        for _ in range(rng.randint(0, 2))] for b, side in zip(LIVE_FIVE, sides)}
        before = _plan_when_all_register(old, t, intents)
        after = _plan_when_all_register(new_barrier, t, {name[b]: i for b, i in intents.items()}, seats=seats)
        assert after["winners"] == {tk: (name[b], a) for tk, (b, a) in before["winners"].items()}, t
        assert after["gates"] == sorted((tk, name[b], a) for tk, b, a in before["gates"]), t
        first.add(before["winners"]["KO"][0])
    assert first == set(LIVE_FIVE)                      # every book has gone first


def test_the_default_fives_turns_are_identical_before_and_after():
    _compare_turns([], 300)


@pytest.mark.parametrize("target", LIVE_FALLBACKS)
def test_a_fallback_takes_its_targets_turns_and_the_others_keep_theirs(target):
    _compare_turns([target], 100)


def test_all_four_fallbacks_take_their_targets_turns():
    _compare_turns(list(LIVE_FALLBACKS), 100)
