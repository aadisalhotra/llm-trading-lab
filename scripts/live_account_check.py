"""Read the live account back against the registered settings, before 2027-01-04 (Go/No-Go item 3).

READ-ONLY BY CONSTRUCTION, as scripts/venue_account_check.py: GET requests to the
live endpoint with the standard library. It imports neither the broker client nor
the executor, so no code path here can place, replace or cancel an order. The
checks are the ones the first live run makes (src/execution/live_baseline.py).

It prints the last 4 characters of the account number, each field read, and what
does not match. It writes no file.

Usage: python scripts/live_account_check.py [--lineup cb_sonnet,cb_opus,cb_astra,cb_grok,gemini] [--idle-cash 0.00]
The lineup and the idle cash are those of the Go record: one choice for each arm,
in order, its target, its fallback or "excluded" (hub H-OPS-248).
Exit: 0 all match, 1 something differs, 2 a secret is unset or the
arguments do not agree, 3 the account could
not be read.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config_loader import (  # noqa: E402
    force_utf8_console, go_idle_cash, go_lineup, load_env, load_settings, reserve_master, starting_capital)

LIVE_ENDPOINT = "https://api.alpaca.markets"
CREDENTIALS = ("ALPACA_LIVE_KEY", "ALPACA_LIVE_SECRET")


def _module(name: str):
    """A src/execution module loaded from its file, so the package (executor, broker) is not."""
    spec = importlib.util.spec_from_file_location(name, ROOT / "src" / "execution" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def getter(key: str, secret: str, opener):
    def get(path: str, params: dict | None = None):
        url = LIVE_ENDPOINT + path + (f"?{urllib.parse.urlencode(params)}" if params else "")
        req = urllib.request.Request(url, method="GET", headers={
            "APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": secret, "Accept": "application/json"})
        with opener(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    return get


def main(argv: list[str] | None = None, opener=urllib.request.urlopen) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--lineup", help="default: the registered five")
    ap.add_argument("--idle-cash", default="0.00", help="as the Go record will state it: 2000.00 for each arm left out and funded")
    args = ap.parse_args(argv)
    force_utf8_console()
    load_env()
    pin, baseline = _module("account_pin"), _module("live_baseline")
    key, secret = (os.environ.get(v) for v in CREDENTIALS)
    want = pin.expected_account("live")
    unset = [v for v, x in ((*zip(CREDENTIALS, (key, secret)),) + ((pin.env_name("live"), want),)) if not x]
    if unset:
        sys.stderr.write(f"not set: {', '.join(unset)}\n")
        return 2
    settings = load_settings()
    try:
        books = go_lineup(args.lineup or ",".join(settings["go_live"]["cohort"]), settings)
        idle = go_idle_cash(args.idle_cash, len(books), settings)
    except ValueError as e:
        sys.stderr.write(f"{e}\n")
        return 2
    get = getter(key, secret, opener)
    try:
        number = (get("/v2/account") or {}).get("account_number")
        reading = baseline.read_live_account(get)
    except (urllib.error.URLError, OSError, ValueError, RuntimeError) as e:
        # The class only: nothing from the response leaves.
        sys.stderr.write(f"the live account could not be read: {type(e).__name__}\n")
        return 3
    result = baseline.evaluate(reading, books_cash=len(books) * starting_capital(settings, "live"),
                               reserve=reserve_master(settings), idle=idle)
    problems = result["blocking"] + result["noted"]
    if not pin.matches(number, want):
        problems.insert(0, f"the live keys reach {pin.tail(number)}, not {pin.env_name('live')} {pin.tail(want)}")
    sys.stdout.write(f"account {pin.tail(number)}\n{json.dumps(reading, indent=2)}\n")
    names = ", ".join(books)
    sys.stdout.write(f"expected cash {result['expected_cash_usd']}: {len(books)} books ({names}) {result['books_cash_usd']}, "
                     f"reserve {result['reserve_usd']}, idle {result['idle_cash_usd']}\n")
    sys.stdout.write("ALL MATCH\n" if not problems else "DIFFERS:\n" + "".join(f"- {p}\n" for p in problems))
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
