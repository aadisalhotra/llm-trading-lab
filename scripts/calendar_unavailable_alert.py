"""One CRITICAL "Market calendar unavailable" per ET day, for the chain gate.

Hub H-OPS-43 / H-OPS-57 (b). The chain gate (scripts/check_trading_day.py) keeps
dispatching when it cannot read the NYSE calendar, and the pipeline's own market
check skips the tick when IT cannot. Both page under one dedup key,
src.nyse_calendar.calendar_dedup_key(), at most once per ET day.

The pipeline records the key in data/alerts/state.json through the normal alert
path (src/alerts/events.py), and the tick's commit carries it to origin. The
gate job commits nothing, so this script, run by the workflow's
`calendar-alert` job after `run`, does the gate's half:

  1. fetch origin/main and read data/alerts/state.json there;
  2. if today's bucket already holds the key, stop: someone has paged today;
  3. otherwise CLAIM the key: commit it to main on top of origin/main and push;
  4. only a claim that pushed sends the email. A push rejected because main
     moved is re-read from step 1, so two runs racing cannot both send.

The claim commit changes data/alerts/state.json only. If the email then fails,
the run goes red (exit 1); the key stays claimed, which errs towards one missed
duplicate rather than a page loop.

Stdlib plus src.alerts.email_alerts, which is stdlib-only, so a dependency fault
in this job cannot silence it.

Run:  python scripts/calendar_unavailable_alert.py --source gate --detail "<text>"
Exit: 0 = sent, or already paged today; 1 = could not claim or could not send.
"""
from __future__ import annotations

import argparse
import json
import logging
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.nyse_calendar import (  # noqa: E402
    CALENDAR_ALERT_TITLE, EASTERN, calendar_dedup_key,
)

logger = logging.getLogger("llmlab.calendar_alert")

STATE_PATH = "data/alerts/state.json"
ATTEMPTS = 5


def _default_daily(date_str: str) -> dict:
    # Same shape as src.alerts.alert_state._default_daily (kept in step by a test).
    return {"date": date_str, "sent_count": 0, "dedup_keys": [], "overflow": [],
            "continuing": [], "digest_sent": False, "fired_log": []}


def already_paged(state: dict, key: str, et_day: str) -> bool:
    daily = state.get("daily") or {}
    return daily.get("date") == et_day and key in (daily.get("dedup_keys") or [])


def with_claim(state: dict, key: str, et_day: str, fired_at: str, source: str) -> dict:
    """state with the key recorded in today's bucket (rolled if the day changed)."""
    state = json.loads(json.dumps(state))
    daily = state.get("daily") or {}
    if daily.get("date") != et_day:
        daily = _default_daily(et_day)
    for k, v in _default_daily(et_day).items():
        daily.setdefault(k, v)
    daily["dedup_keys"].append(key)
    daily["sent_count"] = int(daily.get("sent_count") or 0) + 1
    daily["fired_log"].append({"kind": "calendar_unavailable", "severity": "CRITICAL",
                               "dedup_key": key, "fired_at": fired_at, "source": source})
    state["daily"] = daily
    return state


def _git(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=check)


def git_claim(key: str, et_day: str, fired_at: str, source: str) -> str:
    """'claimed', 'already', or 'failed'."""
    for attempt in range(1, ATTEMPTS + 1):
        try:
            _git("fetch", "--quiet", "origin", "main")
            raw = _git("show", f"origin/main:{STATE_PATH}", check=False)
            state = json.loads(raw.stdout) if raw.returncode == 0 and raw.stdout.strip() else {}
            if not isinstance(state, dict):
                state = {}
            if already_paged(state, key, et_day):
                return "already"
            _git("checkout", "--quiet", "-B", "calendar-alert-claim", "origin/main")
            (ROOT / STATE_PATH).parent.mkdir(parents=True, exist_ok=True)
            (ROOT / STATE_PATH).write_text(
                json.dumps(with_claim(state, key, et_day, fired_at, source), indent=2, default=str),
                encoding="utf-8")
            _git("add", "--", STATE_PATH)
            _git("commit", "--quiet", "-m", f"calendar-unavailable alert {et_day} ({source})",
                 "--", STATE_PATH)
            push = _git("push", "origin", "HEAD:main", check=False)
            if push.returncode == 0:
                return "claimed"
            logger.warning("claim push rejected (attempt %d/%d); re-reading main", attempt, ATTEMPTS)
        except (subprocess.CalledProcessError, OSError, json.JSONDecodeError) as e:
            logger.warning("claim attempt %d/%d failed: %s", attempt, ATTEMPTS, e)
    return "failed"


def email_send(title: str, body: str) -> bool:
    """Same path as the slot watcher's page (scripts/check_slot_cycle.py)."""
    import re
    from src.alerts.email_alerts import send_email
    from src.alerts.events import render_event_html
    from src.config_loader import load_env, load_settings
    load_env()
    settings = load_settings()
    now_et = datetime.now(EASTERN).strftime("%Y-%m-%d %H:%M ET")
    html = render_event_html("calendar_unavailable", "CRITICAL", title, body, None, now_et)
    return bool(send_email(f"[ALERT] {title}", html, text_body=re.sub(r"<[^>]+>", "", body),
                           alert_type="event", trigger="calendar_unavailable", settings=settings))


def run(source: str, detail: str, now: datetime,
        claim: Callable[[str, str, str, str], str] = git_claim,
        send: Callable[[str, str], bool] = email_send) -> int:
    et_now = now.astimezone(EASTERN)
    et_day = et_now.date().isoformat()
    key = calendar_dedup_key(et_now)
    outcome = claim(key, et_day, et_now.strftime("%Y-%m-%d %H:%M ET"), source)
    if outcome == "already":
        logger.info("%s already paged today; nothing sent", key)
        return 0
    if outcome != "claimed":
        logger.error("could not claim %s on origin/main; nothing sent", key)
        return 1
    body = (f"The NYSE calendar could not be read by the chain gate at "
            f"{et_now:%Y-%m-%d %H:%M} ET: {detail or 'no detail'}. The gate failed open: the "
            f"chain keeps dispatching slots. The pipeline's own market check skips any tick "
            f"whose calendar it cannot read (no model call, no order). This alert is sent "
            f"once per ET day.")
    if not send(CALENDAR_ALERT_TITLE, body):
        logger.error("CRITICAL %s claimed but the email failed", key)
        return 1
    logger.info("CRITICAL sent: %s", key)
    return 0


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(stream=sys.stdout, level=logging.INFO, format="%(levelname)s %(message)s")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--source", default="gate")
    ap.add_argument("--detail", default="")
    args = ap.parse_args(argv)
    return run(args.source, args.detail, datetime.now(EASTERN))


if __name__ == "__main__":
    sys.exit(main())
