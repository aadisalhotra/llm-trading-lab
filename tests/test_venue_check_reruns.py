"""The rerun harness's pipeline check (H-OPS-212): real calls only, and it fails
when either call is gone from src/pipeline.py."""
from pathlib import Path

import pytest

from scripts.demos.venue_check_reruns import PIPELINE_CALLS, pipeline_calls

SOURCE = (Path(__file__).resolve().parents[1] / "src" / "pipeline.py").read_text(encoding="utf-8")


def test_the_pipeline_calls_both():
    assert all(pipeline_calls(SOURCE)[name] for name in PIPELINE_CALLS)


@pytest.mark.parametrize("name", PIPELINE_CALLS)
def test_a_removed_call_is_seen_though_the_import_remains(name):
    calls = pipeline_calls(SOURCE.replace(f"{name}(", "other("))
    assert calls[name] == []
    assert name in SOURCE.replace(f"{name}(", "other(")      # the import is still there


def test_a_comment_or_a_string_is_not_a_call():
    assert pipeline_calls('# run_shadow_check(x)\ny = "withheld_books(x)"\n') == {
        "run_shadow_check": [], "withheld_books": []}
