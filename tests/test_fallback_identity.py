"""IDENTITY_MISMATCH for the fallback arms from the handover (h_res_26_rulings_2026-12-01.md section 2).

The five snapshots and DeepSeek come under the identity check from the first
tick of their new series after the handover, as the refreshed arms are from
their first session. Each accepts its configured identifier plus any other
string its responses returned from 2026-12-01 to the close of 2026-12-04; none
returned another, so each list is the configured identifier only. A name not on
the list, or no name, is a failed decision: not parsed, not executed, not
retried. Before the handover the snapshots are not checked (unchanged).

The adapters pass the name AS RETURNED. Every snapshot record's
model_id_returned falls back to the configured identifier when the response
names none, so the check must never read that field: an absent name fails
closed. No provider is contacted.
"""
from __future__ import annotations

from types import SimpleNamespace

import anthropic
import openai
import pytest
import requests
from google import genai

from src.adapters import deepseek_adapter as da
from src.adapters import get_adapter
from src.adapters.base import IdentityMismatch

DECISION = '{"decisions": [], "overall_reasoning": "x"}'
FALLBACKS = {
    "claude": ("anthropic", "claude-sonnet-4-6"),
    "claude_opus": ("anthropic", "claude-opus-4-6"),
    "gpt": ("openai", "gpt-5.4-2026-03-05"),
    "grok": ("xai", "grok-4.20-0309-reasoning"),
    "gemini": ("google", "gemini-3.1-pro-preview"),
    "deepseek": ("deepseek", "deepseek-v4-pro"),
}


def _fake(monkeypatch, provider, named):
    """Patch the provider's client so its snapshot path returns `named`."""
    calls = []
    if provider == "anthropic":
        monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
        msg = SimpleNamespace(model=named, stop_reason="end_turn", stop_sequence=None, stop_details=None,
                              usage=SimpleNamespace(input_tokens=1, output_tokens=2,
                                                    cache_read_input_tokens=0,
                                                    cache_creation_input_tokens=0,
                                                    service_tier="standard"),
                              content=[SimpleNamespace(type="text", text=DECISION)])
        monkeypatch.setattr(anthropic, "Anthropic", lambda **k: SimpleNamespace(
            messages=SimpleNamespace(create=lambda **kw: calls.append(kw) or msg)))
    elif provider == "openai":
        monkeypatch.setenv("OPENAI_API_KEY", "k")
        usage = SimpleNamespace(prompt_tokens=1, completion_tokens=1, completion_tokens_details=None,
                                prompt_tokens_details=None)
        resp = SimpleNamespace(model=named, usage=usage, system_fingerprint="fp", service_tier="default",
                               choices=[SimpleNamespace(message=SimpleNamespace(content=DECISION, refusal=None),
                                                        finish_reason="stop")])
        monkeypatch.setattr(openai, "OpenAI", lambda **k: SimpleNamespace(chat=SimpleNamespace(
            completions=SimpleNamespace(create=lambda **kw: calls.append(kw) or resp))))
    elif provider in ("xai", "deepseek"):
        monkeypatch.setenv("XAI_API_KEY", "k")
        monkeypatch.setenv("DEEPSEEK_API_KEY", "k")
        data = {"choices": [{"message": {"content": DECISION}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 1, "completion_tokens": 1}}
        if named is not None:
            data["model"] = named
        monkeypatch.setattr(requests, "post", lambda *a, **k: calls.append(k) or SimpleNamespace(
            ok=True, status_code=200, json=lambda: data, text=""))
    elif provider == "google":
        monkeypatch.setenv("GOOGLE_API_KEY", "k")
        usage = SimpleNamespace(prompt_token_count=1, candidates_token_count=1, thoughts_token_count=0,
                                cached_content_token_count=None)
        resp = SimpleNamespace(text=DECISION, model_version=named, usage_metadata=usage,
                               prompt_feedback=None,
                               candidates=[SimpleNamespace(finish_reason=SimpleNamespace(name="STOP"),
                                                           finish_message=None)])
        monkeypatch.setattr(genai, "Client", lambda **k: SimpleNamespace(models=SimpleNamespace(
            generate_content=lambda **kw: calls.append(kw) or resp)))
    return calls


def _adapter(provider, model, handover=True):
    a = get_adapter(provider, model)
    a.handover_rules = handover
    return a


def test_the_measured_names_are_the_accepted_lists():
    for provider, model in FALLBACKS.values():
        assert get_adapter(provider, model).accepted_names() == (model,), model


@pytest.mark.parametrize("book", sorted(FALLBACKS))
def test_from_the_handover_only_the_configured_name_is_a_decision(monkeypatch, book):
    provider, model = FALLBACKS[book]
    _fake(monkeypatch, provider, model)
    assert _adapter(provider, model).generate_decision("S", "U").success
    for bad in (model + "-latest", model.upper(), "some-other-model", None):
        calls = _fake(monkeypatch, provider, bad)
        r = _adapter(provider, model).generate_decision("S", "U")
        assert r.success is False and r.error_class == "IDENTITY_MISMATCH", (book, bad)
        assert r.decisions == [] and r.raw_response == ""
        assert len(calls) == 1, "a mismatch is never retried"
        assert r.metadata["model_named"] == bad


@pytest.mark.parametrize("book", sorted(FALLBACKS))
def test_the_screening_leg_is_checked_too(monkeypatch, book):
    provider, model = FALLBACKS[book]
    _fake(monkeypatch, provider, "some-other-model")
    with pytest.raises(IdentityMismatch):
        _adapter(provider, model).generate_raw("S", "U")


@pytest.mark.parametrize("book", sorted(FALLBACKS))
def test_before_the_handover_nothing_changes(monkeypatch, book):
    provider, model = FALLBACKS[book]
    _fake(monkeypatch, provider, "some-other-model")
    assert _adapter(provider, model, handover=False).generate_decision("S", "U").success


def test_the_claude_snapshots_are_checked_on_the_message_not_a_stream(monkeypatch):
    # The snapshots are not streamed, so there are no stream facts: the check
    # must read the Message's own model, or every snapshot decision would read
    # as "no name" and fail.
    calls = _fake(monkeypatch, "anthropic", "claude-opus-4-6")
    r = _adapter("anthropic", "claude-opus-4-6").generate_decision("S", "U")
    assert r.success and r.model_id_returned == "claude-opus-4-6"
    assert "thinking" not in calls[0] and "output_config" not in calls[0]


def test_deepseek_has_its_own_accepted_list():
    assert da.ACCEPTED_NAMES == {"deepseek-v4-pro": ("deepseek-v4-pro",)}
