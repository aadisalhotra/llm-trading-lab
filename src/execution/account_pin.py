"""The pinned venue account: the order path trades only on the registered account.

Why (Batch 4 item (f); hub 2026-11-21, venue clearing). The handover of
2026-12-05/06 moves the venue path to a new paper account, which comes with new
keys. Until now nothing on the order path checked WHICH account the keys
reach: only the demo gate compared account numbers. A stale or swapped secret
would have the books trade, and reconcile, against the wrong account, and the
first sign would be a cash reconciliation failure after the orders had gone in.

The expected account (hub H-OPS-44). The identifier lives in the environment
only, never in the repo, not even hashed: the repo is public and the
identifier space is small enough to brute-force a hash. In CI it is the GitHub
secret VENUE_ACCOUNT_BROKER_PAPER, which the PI sets at the handover with the
new account; locally it is the same name in .env (the test account's
identifier stays in .env only). Logs and messages show the last 4 characters,
never more.

When the check binds. `venue_account.<mode>.since` in config/settings.json is
the instant the pinned account starts serving the venue path, committed under
review at the handover. With `since` set, Executor() reads the account once
(GET /v2/account) before any book runs. A mismatch, an account object without
a number, or a missing secret raises VenueAccountMismatch: the tick stops
before its first order, the pipeline pages CRITICAL, and the workflow's
fail-stop runs as for any failed tick. A missing secret is a refusal, not a
pass: once the repo says the venue is pinned, an unset secret cannot switch
the check off. With `since` null nothing is read and nothing changes, whether
or not the secret is set. Never a fallback to the simulator: a venue book on
the wrong account does not trade anywhere.

`since` also scopes the probe's residual cash and positions, so probe runs on
the old account stop counting against the new one
(administrative.administrative_cash_usd / administrative_positions).
"""
from __future__ import annotations

import hmac
import os
from datetime import datetime
from typing import Any


class VenueAccountMismatch(RuntimeError):
    """The broker keys reach an account other than the pinned one, or the
    pinned account cannot be checked."""


def env_name(mode: str) -> str:
    """The environment variable (GitHub secret in CI, .env locally) holding
    the expected account identifier for `mode`."""
    return f"VENUE_ACCOUNT_{mode.upper()}"


def tail(identifier: Any) -> str:
    """The only form an identifier may take in a log or message: its last 4
    characters."""
    s = str(identifier or "")
    return f"...{s[-4:]}" if s else "(none)"


def since(settings: dict[str, Any], mode: str) -> datetime | None:
    """The pinned account's start for `mode`, or None when unpinned."""
    block = ((settings.get("venue_account") or {}).get(mode) or {})
    extra = set(block) - {"since"}
    if extra:
        # The pin is never in the repo (H-OPS-44); a key here is a mistake.
        raise ValueError(f"venue_account.{mode} holds only `since`; found {sorted(extra)}")
    raw = block.get("since")
    if raw is None:
        return None
    parsed = datetime.fromisoformat(raw)
    if parsed.tzinfo is None:
        raise ValueError(f"venue_account.{mode}.since must carry a UTC offset, got {raw!r}")
    return parsed


def expected_account(mode: str, environ: dict[str, str] | None = None) -> str | None:
    value = (environ if environ is not None else os.environ).get(env_name(mode), "")
    return value.strip() or None


def matches(number: Any, expected: str | None) -> bool:
    if not number or not expected:
        return False
    return hmac.compare_digest(str(number).strip().encode("utf-8"), expected.encode("utf-8"))


def check_venue_account(client: Any, settings: dict[str, Any], mode: str,
                        environ: dict[str, str] | None = None) -> dict[str, Any]:
    """Read the account and compare it with the expected identifier. Returns
    {"pinned": bool, "matches": bool | None, "account": last-4 form}. Raises
    VenueAccountMismatch when pinned and the secret is missing, the account
    object has no number, or the two differ."""
    if since(settings, mode) is None:
        return {"pinned": False, "matches": None, "account": None}
    want = expected_account(mode, environ)
    if want is None:
        raise VenueAccountMismatch(
            f"venue_account.{mode}.since is set but {env_name(mode)} is not: the "
            f"pinned account cannot be checked; no order is placed")
    acct = client.get_account()
    number = (acct or {}).get("account_number")
    if not number:
        raise VenueAccountMismatch("the venue account object names no account number")
    if not matches(number, want):
        raise VenueAccountMismatch(
            f"the {mode} keys reach account {tail(number)}, not the pinned "
            f"{tail(want)} ({env_name(mode)}); no order is placed")
    return {"pinned": True, "matches": True, "account": tail(number)}
