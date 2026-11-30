"""No adapter retries a failed request on its own (hub H-OPS-46).

calibration_outcomes_record_2026-11-26.md section 5: the registered policy is
that HTTP, network and authentication errors are not retried; only a parse
failure is retried, once. The Anthropic and OpenAI SDKs default to two
automatic retries, which gave the Claude and GPT arms free retries the other
arms did not get, let one call run to about three times its per-attempt
bound, and could bill a second model call.

Required (section 5 item 2): per adapter, an induced connection error and an
induced 5xx each produce exactly one request and a failed call of the right
class. Run through generate_decision, the path production takes, on every
configured identifier: the snapshots, DeepSeek and the refreshed arms.

The transport is replaced at Client.send on every installed httpx-family
client (the CI lock's anthropic and openai send through httpx2; google-genai
through httpx) and at requests.Session.send for xAI and DeepSeek. Outbound
socket connects are refused, so a send that escapes the fakes fails the test
instead of reaching a provider.
"""
from __future__ import annotations

import socket
import sys
import time
from pathlib import Path

import httpx
import pytest
import requests

try:  # the CI lock's anthropic/openai transport; absent on older installs
    import httpx2
except ImportError:  # pragma: no cover - depends on the installed SDKs
    httpx2 = None

HTTPX_FAMILY = [m for m in (httpx, httpx2) if m is not None]

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.adapters import get_adapter  # noqa: E402

ARMS = [
    ("anthropic", "claude-sonnet-4-6"), ("anthropic", "claude-opus-4-6"),
    ("anthropic", "claude-sonnet-5-5"), ("anthropic", "claude-opus-5-5"),
    ("openai", "gpt-5.4-2026-03-05"), ("openai", "gpt-6-astra"),
    ("google", "gemini-3.1-pro-preview"), ("google", "gemini-4-argon"),
    ("xai", "grok-4.20-0309-reasoning"), ("xai", "grok-4.7"),
    ("deepseek", "deepseek-v4-pro"),
]
ENV_KEYS = ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GOOGLE_API_KEY",
            "XAI_API_KEY", "DEEPSEEK_API_KEY")


@pytest.fixture
def failing(monkeypatch):
    """install(mode) -> list of sent requests; every send fails per `mode`."""
    sent: list[str] = []

    def install(mode: str):
        def make_httpx_send(lib):
            def send(self, request, *args, **kwargs):
                sent.append(str(request.url))
                if mode == "connect":
                    raise lib.ConnectError("induced connection error", request=request)
                return lib.Response(503, json={"error": {"code": 503, "message": "induced 5xx",
                                                         "status": "UNAVAILABLE",
                                                         "type": "overloaded_error"}},
                                    request=request)
            return send

        def requests_send(self, prepared, **kwargs):
            sent.append(prepared.url)
            if mode == "connect":
                raise requests.ConnectionError("induced connection error")
            resp = requests.Response()
            resp.status_code = 503
            resp._content = b'{"error": {"message": "induced 5xx"}}'
            resp.headers["Content-Type"] = "application/json"
            resp.url, resp.request = prepared.url, prepared
            return resp

        def refuse_connect(self, *a, **kw):
            raise OSError("test_no_automatic_retry: outbound connect refused")

        for lib in HTTPX_FAMILY:
            monkeypatch.setattr(lib.Client, "send", make_httpx_send(lib))
        monkeypatch.setattr(requests.Session, "send", requests_send)
        monkeypatch.setattr(socket.socket, "connect", refuse_connect)
        for k in ENV_KEYS:
            monkeypatch.setenv(k, "test-key-not-real")
        return sent
    return install


@pytest.mark.parametrize("mode", ["connect", "5xx"])
@pytest.mark.parametrize("provider,model", ARMS, ids=[m for _, m in ARMS])
def test_one_request_and_a_failed_call(failing, provider, model, mode):
    sent = failing(mode)
    started = time.monotonic()
    r = get_adapter(provider, model).generate_decision("SYSTEM", "USER")
    assert len(sent) == 1, f"{model} {mode}: {len(sent)} requests: {sent}"
    assert not r.success and not r.decisions
    assert r.error_class == "API_ERROR", (model, mode, r.error_class, r.error)
    # No SDK back-off either: a retry with back-off would take seconds.
    assert time.monotonic() - started < 5


def test_the_sdk_clients_are_built_without_retries():
    src = {n: (ROOT / "src" / "adapters" / f"{n}_adapter.py").read_text(encoding="utf-8")
           for n in ("anthropic", "openai", "gemini")}
    assert "max_retries=0" in src["anthropic"] and "max_retries=0" in src["openai"]
    code = [ln for ln in src["gemini"].splitlines()
            if "retry_options=None" in ln and not ln.strip().startswith("#")]
    assert len(code) == 3        # the client and both request configs
