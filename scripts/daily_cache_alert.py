"""The one CRITICAL email of the daily cache job (H-OPS-236/238).

scripts/build_daily_cache.py sends it when a build fails. The workflow runs this file
when the job failed and that email did not go out: the packages did not install, the
build was cut off, or the commit or push failed. So it imports only what the alert
code needs, none of the pipeline's data packages.

Usage: python scripts/daily_cache_alert.py "what failed"
"""
from __future__ import annotations

import os
import re
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def email(settings: dict | None, session: date | None, reason: str) -> bool:
    from src.alerts.email_alerts import send_email
    from src.alerts.events import render_event_html
    title = f"Daily cache for {session.isoformat() if session else 'the next session'} needs a person"
    body = (f"{reason}<br>Runs start at 06:15, 07:00 and 08:04 ET. If the 08:04 run leaves no valid "
            "cache on main: python scripts/build_daily_cache.py --allow-new-fill (it retries the "
            "vendor and fills a session from SIP only if the vendor still lacks it), on main before "
            "09:00 ET. Required on 2026-12-28 to 12-31, optional from 2027-01-04. From 09:00 ET "
            "write nothing: the first tick builds its own.")
    now_et = datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d %H:%M ET")
    sent = send_email(f"[ALERT] {title}",
                      render_event_html("daily_cache", "CRITICAL", title, body, None, now_et),
                      text_body=re.sub(r"<[^>]+>", "\n", body), alert_type="event",
                      trigger="daily_cache", settings=settings)
    out = os.getenv("GITHUB_OUTPUT")
    if sent and out:                                  # the workflow then does not send it again
        with open(out, "a", encoding="utf-8") as f:
            f.write("alerted=true\n")
    return sent


if __name__ == "__main__":
    raise SystemExit(0 if email(None, None, " ".join(sys.argv[1:]) or "The job failed") else 1)
