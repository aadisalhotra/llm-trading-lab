"""Go records for the tests: a lineup, and nine books' gate results that give it (H-RES-152)."""
from __future__ import annotations

FALLBACK = {"cb_sonnet": "claude", "cb_opus": "claude_opus", "cb_astra": "gpt", "cb_grok": "grok"}
SNAPSHOTS = [*FALLBACK.values(), "gemini"]
SNAPSHOT_PASS = {"slots_decided": 281, "slots_scheduled": 286, "book_uncorrupted": True, "identity_stable": True}
TARGET_PASS = SNAPSHOT_PASS | {"slots_decided": 233, "slots_scheduled": 234, "validated_sessions": 18,
                               "execution_integrity": True}
FAILED = {"identity_stable": False}


def gates(**changed) -> dict:
    """Every book passed, except what `changed` says of one: gates(cb_opus=FAILED)."""
    out = {b: dict(TARGET_PASS) for b in FALLBACK} | {b: dict(SNAPSHOT_PASS) for b in SNAPSHOTS}
    for book, results in changed.items():
        out[book] |= results
    return out


def gates_for(lineup: list[str]) -> dict:
    """Gate results that give `lineup`: what it leaves out has failed."""
    failed = {}
    for target, fallback in FALLBACK.items():
        if target not in lineup:
            failed[target] = FAILED
            if fallback not in lineup:
                failed[fallback] = FAILED
    if "gemini" not in lineup:
        failed["gemini"] = FAILED
    return gates(**failed)
