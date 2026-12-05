"""The refreshed arms' configuration as calibrated (hub H-OPS-47).

calibration_outcomes_record_2026-11-26.md (c2128549) section 3 and
grok_cap_and_argon_reasoning_ruling_2026-11-27.md (121db64a): caps 20,480 for
Sonnet, Opus, Astra and Argon (16,384 answer budget + the 4,096 floor
allowance, rung 1) and 16,384 for Grok (reasoning outside its cap, shown);
the cohort timeout 300 s; every level sent; D = 810 (840
until the recompute of 2026-12-04, hub H-OPS-77). One place states the
whole table, so a change to any cell shows up here.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import config_loader as cl  # noqa: E402
from src.adapters import anthropic_adapter as aa  # noqa: E402
from src.adapters import base  # noqa: E402
from src.adapters import gemini_adapter as ga  # noqa: E402
from src.adapters import get_adapter  # noqa: E402
from src.adapters import openai_adapter as oa  # noqa: E402
from src.adapters import xai_adapter as xa  # noqa: E402

SETTINGS = json.loads((ROOT / "config" / "settings.json").read_text(encoding="utf-8"))

# arm: (provider, cap, level sent)
TABLE = {
    "claude-sonnet-5-5": ("anthropic", 20_480, {"effort": "high"}),
    "claude-opus-5-5": ("anthropic", 20_480, {"effort": "medium"}),
    "gpt-6-astra": ("openai", 20_480, {"reasoning_effort": "medium"}),
    "grok-4.7": ("xai", 16_384, {"reasoning_effort": "high"}),
    "gemini-4-argon": ("google", 20_480, {"thinking_level": "MEDIUM"}),
}
CAPS = {"anthropic": aa.REFRESHED_MAX_TOKENS, "openai": oa.REFRESHED_MAX_COMPLETION_TOKENS,
        "xai": xa.REFRESHED_MAX_TOKENS, "google": ga.REFRESHED_MAX_OUTPUT_TOKENS}
LEVELS = {"anthropic": aa.REFRESHED_ARMS, "openai": oa.REFRESHED_ARMS,
          "xai": xa.REFRESHED_ARMS, "google": ga.REFRESHED_ARMS}


def test_caps_as_calibrated():
    for arm, (provider, cap, _) in TABLE.items():
        assert CAPS[provider] == cap, arm
    # Argon's cap sits inside its non-streaming limit (32,768).
    assert ga.REFRESHED_MAX_OUTPUT_TOKENS <= 32_768


def test_levels_as_calibrated_and_sent():
    for arm, (provider, _, level) in TABLE.items():
        assert LEVELS[provider][arm] == level, arm
        assert get_adapter(provider, arm).level_sent is True, arm


def test_timeout_and_deadline():
    assert base.API_CALL_TIMEOUT_SECONDS == 300
    assert cl.tick_deadline_seconds(SETTINGS) == 810

