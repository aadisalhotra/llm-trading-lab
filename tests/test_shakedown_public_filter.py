"""The cb_* shakedown (12-01..12-04) never reaches a public surface (hub
H-OPS-07 ruling 1, H-OPS-44): the raw data is committed as usual, and every
publication filters it, the period builders included."""
from __future__ import annotations

import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import config_loader as cl  # noqa: E402
from src.reports import monthly_report as mr  # noqa: E402

SETTINGS = json.loads((ROOT / "config" / "settings.json").read_text(encoding="utf-8"))
CB = [k for k in SETTINGS["models"] if k.startswith("cb_")]
SNAPS = ["claude", "claude_opus", "gpt", "gemini", "grok", "deepseek"]


def test_the_november_publications_list_no_cb_book_even_built_on_12_01():
    keys = cl.window_public_keys(SETTINGS, date(2026, 11, 30))
    assert set(keys) == set(SNAPS) and not set(CB) & set(keys)


def test_the_december_publications_list_every_book():
    keys = cl.window_public_keys(SETTINGS, date(2026, 12, 31))
    assert set(CB) <= set(keys) and set(SNAPS) <= set(keys)


def test_a_cb_book_shows_from_its_public_date_only():
    assert {cl.public_date_floor(k, SETTINGS) for k in CB} == {"2026-12-07"}
    assert all(cl.public_date_floor(k, SETTINGS) is None for k in SNAPS)


def test_the_monthly_report_drops_shakedown_records(tmp_path, monkeypatch):
    rows = [{"timestamp": "2026-12-02T15:00:00+00:00", "date": "2026-12-02",
             "executions": [{"executed": True, "side": "BUY", "ticker": "F"}]},
            {"timestamp": "2026-12-08T15:00:00+00:00", "date": "2026-12-08",
             "executions": [{"executed": True, "side": "BUY", "ticker": "F"}]}]
    for key in ("cb_sonnet", "gpt"):
        (tmp_path / f"{key}_2026-12.jsonl").write_text(
            "".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    monkeypatch.setattr(mr, "TRADES_DIR", tmp_path)
    start, end = mr._month_bounds(datetime(2026, 12, 15, tzinfo=timezone.utc))
    assert [r["date"] for r in mr._walk_records_for_month("cb_sonnet", start, end)] == ["2026-12-08"]
    assert len(mr._walk_trades_for_month("cb_sonnet", start, end)) == 1
    assert len(mr._walk_records_for_month("gpt", start, end)) == 2


def test_every_period_publication_reads_the_window_public_keys():
    builder = (ROOT / "scripts" / "build_monthly_data_layer.py").read_text(encoding="utf-8")
    assert "window_public_keys(settings, date(" in builder
    assert "get_model_keys(" not in builder
    # The two readers that open the trade files themselves filter too, on the
    # key's book (an epoch key from the November 2026 layer, H-OPS-100).
    assert builder.count("floor = public_date_floor(book_of(key), settings)") == 2
    report = (ROOT / "src" / "reports" / "monthly_report.py").read_text(encoding="utf-8")
    assert "model_keys = window_public_keys(settings, date(" in report
    assert "model_keys=model_keys," in report


def test_the_research_metrics_for_a_report_drop_shakedown_records(monkeypatch):
    from src.analytics import research_metrics as rm
    seen = {}

    def fake_load(k):
        return [{"date": "2026-12-02"}, {"date": "2026-12-08"}]

    class Stop(Exception):
        pass

    def capture(dates, with_regime):
        raise Stop

    monkeypatch.setattr(rm, "load_decision_records", fake_load)
    monkeypatch.setattr(rm, "_collect_dates", lambda recs: seen.update(recs) or [])
    monkeypatch.setattr(rm, "_build_regime_map", capture)
    try:
        rm.compute_all_research_metrics(settings=SETTINGS, model_keys=["cb_sonnet", "gpt"])
    except Stop:
        pass
    assert [r["date"] for r in seen["cb_sonnet"]] == ["2026-12-08"]
    assert len(seen["gpt"]) == 2
