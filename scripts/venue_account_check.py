"""Check that the broker_paper keys reach the account VENUE_ACCOUNT_BROKER_PAPER names.

For the handover (Batch 4 item (f); hub H-OPS-44): after the PI puts the new
paper account's keys and identifier in .env (and the identifier in the GitHub
secret of the same name), this confirms the two agree before
venue_account.broker_paper.since is committed and the transition runs. It
prints the last 4 characters of each identifier and the verdict, nothing more.

Read-only: one GET /v2/account.
Usage: python scripts/venue_account_check.py
Exit: 0 match, 1 mismatch, 2 secret unset or no account number.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config_loader import force_utf8_console, load_env  # noqa: E402
from src.execution.account_pin import env_name, expected_account, matches, tail  # noqa: E402

MODE = "broker_paper"


def main() -> int:
    force_utf8_console()
    load_env()
    want = expected_account(MODE)
    if want is None:
        sys.stderr.write(f"{env_name(MODE)} is not set\n")
        return 2
    from src.execution.broker import BrokerClient
    number = (BrokerClient(MODE).get_account() or {}).get("account_number")
    if not number:
        sys.stderr.write("the account object names no account number\n")
        return 2
    ok = matches(number, want)
    sys.stdout.write(f"{env_name(MODE)} {tail(want)}; keys reach {tail(number)}: "
                     f"{'MATCH' if ok else 'MISMATCH'}\n")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
