"""Google's server deadline is TIMEOUT (h_res_40_argon_and_comparison_ruling_2026-12-05.md section 1.3).

With x-server-timeout at 300, Google's server may end a long Argon call with a
deadline error before the client times out. It is the same event, so it is
classed TIMEOUT, like every other arm's client timeout, not API_ERROR. Matched
by name only: HTTP 504, or status DEADLINE_EXCEEDED. Nothing else maps, and
no message text is read. It binds under the tick rules (Argon always, the
snapshot from the handover); before the handover the snapshot is unchanged.
No provider is contacted.
"""
from __future__ import annotations

from types import SimpleNamespace

import pytest
from google import genai
from google.genai import errors as genai_errors

from src.adapters import gemini_adapter as ga
from src.adapters import get_adapter


def error(code, status, message="x"):
    body = {"error": {"code": code, "message": message, "status": status}}
    cls = genai_errors.ServerError if code >= 500 else genai_errors.ClientError
    return cls(code, body, None)


def fake(monkeypatch, exc):
    monkeypatch.setenv("GOOGLE_API_KEY", "k")
    calls = []

    def generate_content(**kw):
        calls.append(kw)
        raise exc
    monkeypatch.setattr(genai, "Client", lambda **k: SimpleNamespace(
        models=SimpleNamespace(generate_content=generate_content)))
    return calls


def argon(handover=False):
    return get_adapter("google", "gemini-4-argon")


def snapshot(handover):
    a = get_adapter("google", "gemini-3.1-pro-preview")
    a.handover_rules = handover
    return a


@pytest.mark.parametrize("code,status", [(504, "DEADLINE_EXCEEDED"), (504, None),
                                         (499, "DEADLINE_EXCEEDED")])
def test_googles_deadline_is_timeout_for_argon(monkeypatch, code, status):
    calls = fake(monkeypatch, error(code, status))
    r = argon().generate_decision("S", "U")
    assert r.success is False and r.error_class == "TIMEOUT"
    assert r.metadata["timeout_source"] == "server_deadline"
    assert r.metadata["http_status"] == code
    assert len(calls) == 1, "a timeout is never retried"


@pytest.mark.parametrize("code,status,message", [
    (503, "UNAVAILABLE", "deadline exceeded while connecting"),   # message text is never read
    (500, "INTERNAL", "Deadline expired"),
    (429, "RESOURCE_EXHAUSTED", "quota"),
    (400, "INVALID_ARGUMENT", "DEADLINE_EXCEEDED"),
    (500, "DEADLINE_EXCEEDED_SOMETHING", "x"),                     # exact status only
])
def test_nothing_else_maps(monkeypatch, code, status, message):
    fake(monkeypatch, error(code, status, message))
    r = argon().generate_decision("S", "U")
    assert r.error_class == "API_ERROR", (code, status)
    assert "timeout_source" not in r.metadata


def test_the_snapshot_is_unchanged_before_the_handover_and_joins_after(monkeypatch):
    fake(monkeypatch, error(504, "DEADLINE_EXCEEDED"))
    assert snapshot(False).generate_decision("S", "U").error_class == "API_ERROR"
    fake(monkeypatch, error(504, "DEADLINE_EXCEEDED"))
    assert snapshot(True).generate_decision("S", "U").error_class == "TIMEOUT"


def test_the_screening_leg_raises_a_timeout(monkeypatch):
    fake(monkeypatch, error(504, "DEADLINE_EXCEEDED"))
    with pytest.raises(TimeoutError) as e:
        argon().generate_raw("S", "U")
    assert isinstance(e.value, ga.ServerDeadline)
    assert isinstance(e.value.__cause__, genai_errors.APIError)


def test_the_match_is_by_name():
    assert ga.is_server_deadline(error(504, "UNAVAILABLE"))
    assert ga.is_server_deadline(error(500, "DEADLINE_EXCEEDED"))
    assert not ga.is_server_deadline(error(503, "UNAVAILABLE", "deadline"))
    assert not ga.is_server_deadline(RuntimeError("504 DEADLINE_EXCEEDED"))
