"""Check that the broker_paper keys reach the account VENUE_ACCOUNT_BROKER_PAPER names.

For the handover (Batch 4 item (f); hub H-OPS-44, H-OPS-80 step 4): after the
PI puts the new paper account's keys and identifier in .env and in the GitHub
secrets, this confirms the two agree before venue_account.broker_paper.since is
committed and the transition runs. Locally it reads .env; in CI
(.github/workflows/venue_account_check.yml) it reads the secrets, once with the
intraday job's environment and once with the barrier probe's.

READ-ONLY BY CONSTRUCTION. It makes exactly one request, GET /v2/account on the
paper endpoint, with the standard library. It imports neither the broker
client (src/execution/broker.py, which holds the order calls) nor anything
under the src.execution package, whose __init__ imports the executor: the
account-pin helpers are loaded from their file. No code path here can submit,
replace or cancel an order. tests/test_venue_account_check.py pins this, and
pins the endpoint and the credential order to the broker client's own.

It prints the last 4 characters of each identifier and the verdict, nothing more.
Usage: python scripts/venue_account_check.py
Exit: 0 MATCH, 1 MISMATCH, 2 secret unset, no credentials, or no account number,
      3 the account could not be read.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config_loader import force_utf8_console, load_env  # noqa: E402

MODE = "broker_paper"
# The paper endpoint and the credential pairs in the broker client's order of
# precedence (src/execution/broker.py _ENDPOINTS / _CREDENTIALS; a test keeps
# them equal). Never read from ALPACA_BASE_URL.
PAPER_ENDPOINT = "https://paper-api.alpaca.markets"
CREDENTIALS = (("ALPACA_PAPER_KEY", "ALPACA_PAPER_SECRET"), ("ALPACA_API_KEY", "ALPACA_SECRET_KEY"))
PATH = "/v2/account"


def _account_pin():
    """src/execution/account_pin.py, loaded from its file so the package
    __init__ (executor, broker) is never imported."""
    spec = importlib.util.spec_from_file_location(
        "venue_account_pin", ROOT / "src" / "execution" / "account_pin.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def credentials(environ=os.environ) -> tuple[str, str, str] | None:
    """(key, secret, key variable) of the first complete pair, as the broker
    client resolves them; None if no pair is set."""
    for key_var, secret_var in CREDENTIALS:
        key, secret = environ.get(key_var), environ.get(secret_var)
        if key and secret:
            return key, secret, key_var
    return None


def read_account(key: str, secret: str, opener=urllib.request.urlopen) -> dict:
    """The one request: GET /v2/account."""
    req = urllib.request.Request(PAPER_ENDPOINT + PATH, method="GET",
                                 headers={"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": secret,
                                          "Accept": "application/json"})
    with opener(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main(opener=urllib.request.urlopen) -> int:
    force_utf8_console()
    load_env()
    pin = _account_pin()
    want = pin.expected_account(MODE)
    if want is None:
        sys.stderr.write(f"{pin.env_name(MODE)} is not set\n")
        return 2
    creds = credentials()
    if creds is None:
        sys.stderr.write("no broker_paper key pair is set\n")
        return 2
    key, secret, key_var = creds
    try:
        number = (read_account(key, secret, opener) or {}).get("account_number")
    except (urllib.error.URLError, OSError, ValueError) as e:
        # Never echo the error body or URL details beyond the class: nothing secret leaves.
        sys.stderr.write(f"the account could not be read: {type(e).__name__}\n")
        return 3
    if not number:
        sys.stderr.write("the account object names no account number\n")
        return 2
    ok = pin.matches(number, want)
    sys.stdout.write(f"keys {key_var}: {pin.env_name(MODE)} {pin.tail(want)}; keys reach "
                     f"{pin.tail(number)}: {'MATCH' if ok else 'MISMATCH'}\n")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
