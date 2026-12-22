"""Demonstrations (iii) and (iv), rerun against the production tests of (V).

Governing text: h_res_132_133_rulings_2026-12-20.md section 1 (the reruns run
"with its production tests unmodified. The harness may stand in for the venue.
It may not stand in for any test function in the check") and
tick_admission_guards_ruling.md rev. 5 section 3 condition 4.

What differs from admission_demos.py (2026-11-19). That harness passed its own
`quantity_test` to `run_check`. This one passes nothing: it calls the pipeline's
own entry point, `run_shadow_check(settings, books, now, scope, boundary)`, and
every test function, `reconcile`, the book loader, the reconciliation parameters
and the administrative terms are the production ones. Only what they READ is
the demonstration's: a throwaway checkout of the commit under test, whose data/
holds two demo books and whose config/settings.json names them, with this
account's own unallocated cash. The checkout's code is proven unmodified
(`git diff -- src` is empty) and every src file the process loaded is recorded
with the sha256 of its committed blob, as is admission_demos.py, whose account
gate, flatness check and fake venue this harness imports. The reruns do not run
the pipeline, so the record also shows that src/pipeline.py at the commit under
test still calls `run_shadow_check` and `withheld_books`; if either call is
missing, nothing is placed and the run fails (H-OPS-212).

Venues: `fake` (rehearsal, in memory, places nothing) and `test` (the separate
TEST paper account; what counts). The safety order is admission_demos.py's: the
client must resolve to an account other than the validation account, configured
like it, and flat, before anything is placed. No email is sent: the mail
variables are removed from this process. Every scenario ends flat.

The slots. The same-slot re-run carries the killed run's slot and the next
slot's run carries the next one. Both run within seconds of each other, so the
second is the next slot's identifier, not a 30-minute wait: the check uses the
slot only to choose shadow or enforcing, and never a clock beyond its query
window.

Usage (repo root):
  python scripts/demos/venue_check_reruns.py --venue fake|test --commit SHA
         --env PATH_TO_.env --out FILE
"""
from __future__ import annotations

import argparse
import ast
import copy
import hashlib
import json
import logging
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
MARKER = ".venue_check_rerun_checkout"
CHECK_PATH = "src/logging/venue_check.py"
PIPELINE_PATH = "src/pipeline.py"
DEMOS_PATH = "scripts/demos/admission_demos.py"          # account gate, flatness check, fake venue
PIPELINE_CALLS = ("run_shadow_check", "withheld_books")  # what makes the pipeline use the check
BOOKS = ("DEMOA", "DEMOB")
BOOK_CASH = 100.0
MAIL_VARS = ("GMAIL_ADDRESS", "GMAIL_APP_PASSWORD", "ALERT_RECIPIENTS", "COMPETITOR_ALERT_TO")
logger = logging.getLogger("reruns")


def git(*args: str, cwd: Path, binary: bool = False) -> Any:
    out = subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True).stdout
    return out if binary else out.decode("utf-8").strip()


# ------------------------------------------------------------------ outer: the checkout
def launch(a: argparse.Namespace) -> int:
    """Check out the commit under test in a new temp folder, run there, remove it."""
    commit = git("rev-parse", f"{a.commit}^{{commit}}", cwd=ROOT)
    base = Path(tempfile.mkdtemp(prefix="venue_check_rerun_"))
    tree = base / "tree"
    git("worktree", "add", "--detach", str(tree), commit, cwd=ROOT)
    try:
        (tree / MARKER).write_text(commit, encoding="utf-8")
        demos = tree / "scripts" / "demos"
        demos.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(HERE, demos / HERE.name)
        cmd = [sys.executable, str(demos / HERE.name), "--inner", "--venue", a.venue,
               "--commit", commit, "--symbol", a.symbol, "--out", str(a.out.resolve())]
        if a.env:
            cmd += ["--env", str(a.env.resolve())]
        return subprocess.run(cmd, cwd=tree).returncode
    finally:
        git("worktree", "remove", "--force", str(tree), cwd=ROOT)
        shutil.rmtree(base, ignore_errors=True)


# ------------------------------------------------------------------ inner: the demonstrations
def current_slots(fake: bool) -> tuple[tuple[str, str], tuple[str, str]]:
    """(this slot, the next slot) as the pipeline's boundary keys, both on the grid."""
    now = datetime.now(ZoneInfo("America/New_York"))
    day = now.strftime("%Y-%m-%d")
    if fake:
        return (day, "10:00"), (day, "10:30")
    minute = now.hour * 60 + (30 if now.minute >= 30 else 0)
    if not 9 * 60 + 30 <= minute <= 15 * 60:
        sys.exit("Run between 09:30 and 15:29 ET, so this slot and the next are both on the grid.")
    return ((day, f"{minute // 60:02d}:{minute % 60:02d}"),
            (day, f"{(minute + 30) // 60:02d}:{(minute + 30) % 60:02d}"))


class World:
    """One scenario in the throwaway checkout: fresh data/, demo books and config."""

    def __init__(self, client: Any, symbol: str, price_fn: Any, fake: bool, base_settings: dict):
        from src import config_loader as cl
        from src.portfolio.portfolio import Portfolio, save_portfolio
        self.client, self.symbol, self.price_fn, self.fake, self.cl = client, symbol, price_fn, fake, cl
        self.save_portfolio = save_portfolio
        shutil.rmtree(cl.DATA_DIR)                       # the throwaway checkout's own data/
        for d in (cl.TRADES_DIR, cl.STATE_DIR, cl.INTRADAY_DIR):
            d.mkdir(parents=True)
        self.slot, self.next_slot = current_slots(fake)
        s = copy.deepcopy(base_settings)
        proto = s["models"][s["capital_structure"]["live_cohort_keys"][0]]
        s["models"] = {b: copy.deepcopy(proto) for b in BOOKS}
        s["capital_structure"].update(live_cohort_keys=list(BOOKS), live_cohort_book_count=len(BOOKS))
        s["reconciliation"]["unallocated_cash_usd"]["broker_paper"] = round(
            float(client.get_account()["cash"]) - BOOK_CASH * len(BOOKS), 2)
        s["venue_check"] = {"enforced": True, "enforced_from": "T".join(self.slot)}
        (cl.CONFIG_DIR / "settings.json").write_text(json.dumps(s, indent=2), encoding="utf-8")
        self.settings = cl.load_settings()
        self.books = {b: Portfolio(model_key=b, cash=BOOK_CASH, inception_value=BOOK_CASH,
                                   inception_date=self.slot[0], inception_epoch="broker_paper")
                      for b in BOOKS}
        for b in BOOKS:
            self.save(b)

    def executor(self, cycle_id: str) -> Any:
        from src.execution.executor import Executor
        from scripts.demos.admission_demos import FLAT_BOOK
        ex = Executor(cycle_id, settings=self.settings, venue_books=set(BOOKS) | {FLAT_BOOK})
        if self.fake:
            ex.broker = self.client
        return ex

    def buy(self, ex: Any, book: str) -> dict:
        from scripts.demos.admission_demos import NOTIONAL
        price = self.price_fn()
        pl = ex._place(book, self.symbol, round(NOTIONAL / price, 4), "buy", price)
        if pl.moved:
            self.books[book].buy(self.symbol, pl.filled_qty, pl.fill_price, venue_confirmed=True)
        return {"order_id": pl.order_id, "filled_qty": pl.filled_qty, "fill_price": pl.fill_price,
                "moved": pl.moved, "status": pl.order.status if pl.order else None, "error": pl.error}

    def save(self, book: str) -> None:
        self.save_portfolio(self.books[book])

    def commit_row(self, book: str, cycle_id: str, executions: list[dict]) -> None:
        """The committed decision row, minimal: what the id test reads is `cycle_id`."""
        d = f"{cycle_id[:4]}-{cycle_id[4:6]}-{cycle_id[6:8]}"
        row = {"cycle_id": cycle_id, "model_key": book, "date": d, "api_success": True,
               "timestamp": datetime.now(timezone.utc).isoformat(),
               "execution_mode": "broker_paper", "provider": "demo", "executions": executions}
        with open(self.cl.TRADES_DIR / f"{book}_{d[:7]}.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")

    def normal_tick(self) -> str:
        from scripts.demos.admission_demos import cyc
        c = cyc()
        ex = self.executor(c)
        for b in BOOKS:
            r = self.buy(ex, b)
            if not r["moved"]:
                raise RuntimeError(f"baseline order did not fill: {r}")
            self.commit_row(b, c, [r])
            self.save(b)
        return c

    def v(self, boundary: tuple[str, str]) -> dict[str, dict]:
        """(V), through the pipeline's entry point, with no seam used on the test account."""
        from src.logging import venue_check as vc
        kw = {"broker": self.client} if self.fake else {}
        rows = vc.run_shadow_check(self.settings, list(BOOKS), datetime.now(timezone.utc),
                                   scope=vc.SCOPE_INTRADAY, boundary=boundary, **kw)
        self.withheld = vc.withheld_books(rows)
        return {r["book"]: r for r in rows}

    def flatten(self) -> None:
        from src.execution.broker import from_venue_symbol
        from scripts.demos.admission_demos import FLAT_BOOK, cyc
        ex = self.executor(cyc())
        for p in self.client.get_positions():
            if float(p["qty"]) > 1e-9:
                ex._place(FLAT_BOOK, from_venue_symbol(p["symbol"]), float(p["qty"]), "sell",
                          self.price_fn())


def withheld_checks(log: list, label: str, w: World, v: dict, lost: str, books: list[str]) -> None:
    """The registered outcome of (iii) and (iv), check by check."""
    from src.logging import venue_check as vc
    from scripts.demos.admission_demos import check
    detail = {b: {k: r.get(k) for k in ("verdict", "would_withhold_class", "unaccounted",
                                        "orders_examined", "quantity_test_clean", "quantity_events",
                                        "books_to_repair", "enforced", "boundary_slot", "check_error",
                                        "venue_error")} for b, r in v.items()}
    check(log, f"{label}: the id test names the lost cycle for {' and '.join(books)}, and no other book",
          all([u["cycle_id"] for u in v[b].get("unaccounted") or []] == ([lost] if b in books else [])
              for b in BOOKS), detail)
    check(log, f"{label}: the PRODUCTION quantity test fails",
          all(r.get("quantity_test_clean") is False and r.get("quantity_events") for r in v.values()))
    check(log, f"{label}: every venue book is withheld (TICK_WITHHELD_BOOKS_DIVERGED)",
          w.withheld == {b: vc.TICK_WITHHELD_BOOKS_DIVERGED for b in BOOKS}, dict(w.withheld))
    check(log, f"{label}: books_to_repair names {' and '.join(books)}",
          all(r.get("books_to_repair") == books for r in v.values()))


def baseline(log: list, w: World) -> None:
    from scripts.demos.admission_demos import check
    w.normal_tick()
    v = w.v(w.slot)
    check(log, "control: after a committed tick both production tests pass and every book proceeds",
          all(r["verdict"] == "proceed" and r["id_test_ok"] and r["quantity_test_clean"] is True
              for r in v.values()) and not w.withheld,
          {b: {k: r.get(k) for k in ("verdict", "id_test_ok", "quantity_test_clean",
                                     "orders_examined", "check_error")} for b, r in v.items()})


def demo_iii(w: World) -> list:
    """A run stopped after its first fill; then a same-slot re-run and the next slot's run."""
    from scripts.demos.admission_demos import check, cyc
    from src.portfolio.portfolio import load_portfolio
    log: list = []
    baseline(log, w)
    c2 = cyc()
    killed = w.buy(w.executor(c2), "DEMOA")              # first fill, then the runner dies
    check(log, "the killed run's first order filled", killed["moved"], killed)
    for label, slot in (("same-slot re-run", w.slot), ("next slot's run", w.next_slot)):
        withheld_checks(log, label, w, w.v(slot), c2, ["DEMOA"])
    check(log, "no halt flag set", not any(load_portfolio(b).halted for b in BOOKS))
    return log


def demo_iv(w: World) -> list:
    """A completed run whose push fails: nothing of it reaches the committed record."""
    from scripts.demos.admission_demos import check, cyc
    log: list = []
    baseline(log, w)
    c2 = cyc()
    ex = w.executor(c2)
    fills = {b: w.buy(ex, b) for b in BOOKS}
    check(log, "the lost run traded in both books", all(f["moved"] for f in fills.values()), fills)
    withheld_checks(log, "next run", w, w.v(w.next_slot), c2, list(BOOKS))
    return log


def blob_sha256(commit: str, path: str) -> str:
    return hashlib.sha256(git("cat-file", "blob", f"{commit}:{path}", cwd=ROOT,
                              binary=True)).hexdigest()


def pipeline_calls(source: str) -> dict[str, list[int]]:
    """Line numbers of each real call to PIPELINE_CALLS in `source`. Parsed, not
    searched as text: a comment, a string or an unused import is not a call."""
    out: dict[str, list[int]] = {name: [] for name in PIPELINE_CALLS}
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Call):
            name = getattr(node.func, "id", None) or getattr(node.func, "attr", None)
            if name in out:
                out[name].append(node.lineno)
    return {k: sorted(v) for k, v in out.items()}


def code_record(commit: str) -> dict:
    """Every src file this process loaded, with its committed blob's sha256."""
    files = {}
    for m in list(sys.modules.values()):
        f = getattr(m, "__file__", None)
        if f and Path(f).resolve().is_relative_to(ROOT / "src"):
            rel = Path(f).resolve().relative_to(ROOT).as_posix()
            files[rel] = blob_sha256(commit, rel)
    return dict(sorted(files.items()))


def inner(a: argparse.Namespace) -> int:
    if not (ROOT / MARKER).exists():
        sys.exit("--inner runs only in the throwaway checkout this script creates.")
    sys.path.insert(0, str(ROOT))
    logging.basicConfig(level=logging.INFO, stream=sys.stdout,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    if git("diff", "--name-only", "HEAD", "--", "src", DEMOS_PATH, cwd=ROOT):
        sys.exit(f"the checkout's src/ or {DEMOS_PATH} is modified. Nothing placed.")
    calls = pipeline_calls(git("cat-file", "blob", f"{a.commit}:{PIPELINE_PATH}", cwd=ROOT,
                               binary=True).decode("utf-8"))
    missing = [name for name, lines in calls.items() if not lines]
    if missing:
        sys.exit(f"{PIPELINE_PATH} at {a.commit} no longer calls {missing}. Nothing placed.")
    from scripts.demos import admission_demos as ad
    from src.config_loader import load_settings
    fake = a.venue == "fake"
    if fake:
        for k in ("ALPACA_PAPER_KEY", "ALPACA_PAPER_SECRET"):
            os.environ[k] = "fake-rehearsal-no-account"
        client, tail = ad.FakeVenue(11.25), "FAKE"
        os.environ["VENUE_ACCOUNT_BROKER_PAPER"] = client.account_number
        # Executor() reads the pinned account through the client it builds.
        from src.execution import executor as ex_mod
        ex_mod.BrokerClient = lambda *_a, **_k: client
        price_fn = lambda: client.price  # noqa: E731
    else:
        from dotenv import load_dotenv
        load_dotenv(a.env)
        client, tail = ad.gate_test_account()
        ad.assert_flat(client)
        # The production account pin, naming the test account in memory only.
        os.environ["VENUE_ACCOUNT_BROKER_PAPER"] = client.get_account()["account_number"]
        if not client._request("GET", "/v2/clock").get("is_open"):
            sys.exit("The market is closed. Nothing placed.")
        price_fn = lambda: ad_price(client, a.symbol)  # noqa: E731
    for k in MAIL_VARS:
        os.environ.pop(k, None)
    base_settings = load_settings()
    out: dict[str, Any] = {
        "record": "demonstrations (iii) and (iv), rerun (H-RES-132/133 section 1)",
        "venue": a.venue, "account": f"...{tail}", "symbol": a.symbol, "commit_under_test": a.commit,
        "venue_check_sha256": blob_sha256(a.commit, CHECK_PATH),
        "pipeline": {"sha256": blob_sha256(a.commit, PIPELINE_PATH), "call_lines": calls},
        "admission_demos": {"path": DEMOS_PATH, "sha256": blob_sha256(a.commit, DEMOS_PATH),
                            "git_blob": git("rev-parse", f"{a.commit}:{DEMOS_PATH}", cwd=ROOT)},
        "harness_sha256_lf": hashlib.sha256(HERE.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
        "entry_point": "src.logging.venue_check.run_shadow_check",
        "substituted_test_functions": [], "started_utc": datetime.now(timezone.utc).isoformat(),
        "demos": {}}
    for name, fn in (("iii", demo_iii), ("iv", demo_iv)):
        w = None
        try:
            w = World(client, a.symbol, price_fn, fake, base_settings)
            log = fn(w)
        except Exception as e:  # noqa: BLE001 — recorded as a failed demonstration
            logger.exception("demo %s raised", name)
            log = [{"check": "ran", "pass": False, "detail": f"{type(e).__name__}: {e}"}]
        finally:
            if w is not None:
                w.flatten()
        ad.assert_flat(client)
        out["demos"][name] = {"passed": all(c["pass"] for c in log), "checks": log,
                              "slot": "T".join(w.slot) if w else None}
    out["finished_utc"] = datetime.now(timezone.utc).isoformat()
    out["src_unmodified"] = not git("diff", "--name-only", "HEAD", "--", "src", DEMOS_PATH, cwd=ROOT)
    out["src_files_loaded"] = code_record(a.commit)
    out["account_flat_after"] = True                    # assert_flat exits otherwise
    out["all_passed"] = out["src_unmodified"] and all(d["passed"] for d in out["demos"].values())
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8", newline="\n")
    logger.info("%s -> %s", {k: d["passed"] for k, d in out["demos"].items()}, a.out)
    return 0 if out["all_passed"] else 1


def ad_price(client: Any, symbol: str) -> float:
    """Last trade; the market-data host times out intermittently here, so retry."""
    import time
    import requests
    for attempt in range(5):
        try:
            q = requests.get(f"https://data.alpaca.markets/v2/stocks/{symbol}/trades/latest",
                             headers=client.headers, timeout=20)
            q.raise_for_status()
            return float(q.json()["trade"]["p"])
        except requests.RequestException:
            if attempt == 4:
                raise
            time.sleep(3 * (attempt + 1))
    raise AssertionError("unreachable")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--venue", choices=("fake", "test"), required=True)
    ap.add_argument("--commit", required=True)
    ap.add_argument("--env", type=Path)
    ap.add_argument("--symbol", default="F")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--inner", action="store_true")
    a = ap.parse_args()
    if a.venue == "test" and not a.env:
        ap.error("--venue test needs --env")
    return inner(a) if a.inner else launch(a)


if __name__ == "__main__":
    raise SystemExit(main())
