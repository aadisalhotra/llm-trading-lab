"""The temperature probe (scripts/temperature_probe.py, .github/workflows/temperature_probe.yml).

Hub H-OPS-109; H-RES-35 section 3.4; temperature_honoured_or_ignored_method_2026-12-04.md.
Pinned here, with the network faked at the transports the production adapters
really use (httpx/httpx2 HTTPTransport, requests' HTTPAdapter):

  * every request is built by the production adapter, and the probe adds
    exactly one field: the body sent is the runner-built reference plus the
    inserted bytes at one offset, and parses back to the reference's object
    plus that field (method section 4 item 1);
  * a body, URL or checked header that differs from the reference stops the
    arm BEFORE anything is sent; a second request in one call stops it too;
  * the excluded headers are exactly authentication, user-agent, x-stainless-*
    and x-goog-api-client (H-OPS-76), with content-length checked separately;
  * responses are kept as received on the wire and content-decoded, and the
    measured fields are read from those bytes;
  * the method's plan (25 per condition rotated default/low/high, then 5.0),
    its parse rule, entropy, seeded permutation test and decision rule;
  * the market-hours guard, the per-step key isolation and the secret scan;
  * the workflow is dispatch-only, contents: read, installs the lock, gives
    each provider key to one step only, and commits nothing. Workflows are read
    as text, because PyYAML is not in the lock.
"""
from __future__ import annotations

import gzip
import importlib.util
import io
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "temperature_probe.py"
WORKFLOW = ROOT / ".github" / "workflows" / "temperature_probe.yml"
ET = ZoneInfo("America/New_York")
KEY = "sk-test-SECRET-0123456789"


def load():
    spec = importlib.util.spec_from_file_location("temperature_probe", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["temperature_probe"] = mod
    spec.loader.exec_module(mod)
    return mod


tp = load()


# ------------------------------------------------------------- fake network
class FakeNet:
    """Stands in for the network under all three transports. `respond(req)`
    returns (status, headers, body bytes); the body goes out gzip-encoded."""

    def __init__(self, monkeypatch, respond):
        self.sent: list[dict] = []
        self.respond = respond
        import requests.adapters
        import urllib3
        for name in ("httpx", "httpx2"):
            mod = pytest.importorskip(name)

            def handle(transport, request, _mod=mod):
                body = request.read()
                self.sent.append({"url": str(request.url), "body": body,
                                  "headers": {k.lower(): v for k, v in request.headers.items()}})
                status, headers, payload = self.respond(self.sent[-1])
                h = [(k, v) for k, v in headers.items()] + [("content-encoding", "gzip")]
                return _mod.Response(status, headers=h, stream=_mod.ByteStream(gzip.compress(payload)))
            monkeypatch.setattr(mod.HTTPTransport, "handle_request", handle)

        def send(adapter, request, *args, **kwargs):
            body = request.body.encode() if isinstance(request.body, str) else request.body
            self.sent.append({"url": request.url, "body": body,
                              "headers": {k.lower(): v for k, v in request.headers.items()}})
            status, headers, payload = self.respond(self.sent[-1])
            raw = urllib3.HTTPResponse(body=io.BytesIO(gzip.compress(payload)),
                                       headers={**headers, "Content-Encoding": "gzip"},
                                       status=status, preload_content=False, decode_content=True)
            return requests.adapters.HTTPAdapter().build_response(request, raw)
        monkeypatch.setattr(requests.adapters.HTTPAdapter, "send", send)


def sse(model: str, text: str, stop: str = "end_turn") -> bytes:
    events = [
        {"type": "message_start", "message": {"id": "msg_1", "type": "message", "role": "assistant",
                                              "model": model, "content": [], "stop_reason": None,
                                              "stop_sequence": None,
                                              "usage": {"input_tokens": 11, "output_tokens": 1}}},
        {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}},
        {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": text}},
        {"type": "content_block_stop", "index": 0},
        {"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": None},
         "usage": {"output_tokens": 9, "output_tokens_details": {"thinking_tokens": 4}}},
        {"type": "message_stop"},
    ]
    return "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events).encode()


def chat(model: str, text: str, reasoning: int = 7) -> bytes:
    return json.dumps({"id": "c1", "object": "chat.completion", "created": 1, "model": model,
                       "choices": [{"index": 0, "finish_reason": "stop",
                                    "message": {"role": "assistant", "content": text, "refusal": None}}],
                       "usage": {"prompt_tokens": 20, "completion_tokens": 5, "total_tokens": 25,
                                 "completion_tokens_details": {"reasoning_tokens": reasoning}}}).encode()


def gemini(text: str, thoughts: int = 30) -> bytes:
    return json.dumps({"candidates": [{"content": {"parts": [{"text": text}], "role": "model"},
                                       "finishReason": "STOP"}],
                       "usageMetadata": {"promptTokenCount": 20, "candidatesTokenCount": 5,
                                         "thoughtsTokenCount": thoughts, "totalTokenCount": 55},
                       "modelVersion": "gemini-4-argon"}).encode()


JSON_CT = {"content-type": "application/json"}


@pytest.fixture
def refs(tmp_path, monkeypatch):
    """The real reference step, run with no secrets."""
    for env in tp.PHASE_KEYS.values():
        monkeypatch.delenv(env, raising=False)
    assert tp.cmd_references(tmp_path) == tp.EXIT_OK
    for env in tp.PHASE_KEYS.values():
        monkeypatch.delenv(env, raising=False)
    return tmp_path


def ref(out: Path, arm: str) -> tuple[dict, bytes]:
    return (json.loads((out / "references" / f"{arm}.json").read_text(encoding="utf-8")),
            (out / "references" / f"{arm}.body.bin").read_bytes())


# ----------------------------------------------------------------- insertion
def test_insert_top_level_compact_and_spaced():
    for body, want in ((b'{"a":1,"b":{"c":2}}', b'{"a":1,"b":{"c":2},"temperature":0}'),
                       (b'{"a": 1, "b": {"c": 2}}', b'{"a": 1, "b": {"c": 2}, "temperature": 0}')):
        new, inserted, offset = tp.insert_field(body, None, "temperature", 0)
        assert new == want and new == body[:offset] + inserted + body[offset:]


def test_insert_inside_generation_config():
    body = b'{"contents": [], "generationConfig": {"maxOutputTokens": 20480}}'
    new, inserted, offset = tp.insert_field(body, "generationConfig", "temperature", 2.0)
    assert new == b'{"contents": [], "generationConfig": {"temperature": 2.0, "maxOutputTokens": 20480}}'
    assert json.loads(new)["generationConfig"]["temperature"] == 2.0


def test_insert_refuses_a_field_already_present_or_an_ambiguous_marker():
    with pytest.raises(tp.ProbeCheckFailed):
        tp.insert_field(b'{"temperature":1}', None, "temperature", 0)
    with pytest.raises(tp.ProbeCheckFailed):
        tp.insert_field(b'{"generationConfig": {"a": 1}, "x": {"generationConfig": {"b": 2}}}',
                        "generationConfig", "temperature", 0)


def test_verify_insertion_catches_any_other_change():
    ref_body = b'{"a":1,"b":2}'
    with pytest.raises(tp.ProbeCheckFailed):
        tp.verify_insertion(ref_body, b'{"a":1,"b":3,"t":0}', b',"t":0', 12, None, "t", 0)
    with pytest.raises(tp.ProbeCheckFailed):     # 1 and 1.0 are not the same field value
        tp.verify_insertion(ref_body, b'{"a":1,"b":2,"t":1.0}', b',"t":1.0', 12, None, "t", 1)


def test_checked_headers_exclude_exactly_the_named_ones():
    pairs = [("Authorization", "Bearer x"), ("x-api-key", "k"), ("x-goog-api-key", "k"),
             ("User-Agent", "u"), ("x-stainless-os", "Linux"), ("x-goog-api-client", "g"),
             ("Content-Length", "9"), ("anthropic-version", "2026-10-21"),
             ("anthropic-beta", "b"), ("X-Server-Timeout", "300"), ("Accept-Encoding", "gzip")]
    assert tp.checked_headers(pairs) == [["accept-encoding", "gzip"], ["anthropic-beta", "b"],
                                         ["anthropic-version", "2026-10-21"],
                                         ["x-server-timeout", "300"]]
    red = dict((k, v) for k, v in tp.redact_headers(pairs))
    assert red["Authorization"] == red["x-api-key"] == red["x-goog-api-key"] == "<redacted>"


# ---------------------------------------------------------------- references
def test_references_cover_every_arm_and_refuse_a_real_key(refs, monkeypatch, tmp_path):
    names = {p.name for p in (refs / "references").glob("*.json")}
    assert names == {f"{a['arm']}.json" for a in tp.arms_plan()} | {"inputs.json"}
    r, body = ref(refs, "gemini-4-argon")
    assert r["url"].endswith("/v1beta/models/gemini-4-argon:generateContent")
    assert b'"temperature"' not in body and b"systemInstruction" not in body
    r, body = ref(refs, "grok-4.7")
    assert json.loads(body)["messages"][0] == {"role": "system", "content": ""}
    assert json.loads(body)["messages"][1]["content"] == tp.METHOD_MESSAGE
    for arm in tp.arms_plan():
        r, body = ref(refs, arm["arm"])
        assert r["body_sha256"] == tp.sha256(body)
        assert not any(k in json.loads(body) for k in ("temperature", "top_p", "top_k"))
        assert all(v == "<redacted>" for k, v in r["headers"] if k.lower() in tp.AUTH_HEADERS)
        # H-OPS-111 item 1: each arm's key travels in a header, never in the URL
        assert r["key_headers"] and set(r["key_headers"]) <= tp.AUTH_HEADERS
        assert tp.PLACEHOLDER_KEY not in r["url"] and "key=" not in r["url"].lower()
        assert tp.PLACEHOLDER_KEY not in json.dumps(r)
    monkeypatch.setenv("OPENAI_API_KEY", KEY)
    assert tp.cmd_references(tmp_path / "x") == tp.EXIT_CONFIG


def test_claude_input_is_the_fixed_retained_input_with_its_hashes():
    x = tp.claude_input()
    assert x["input_id"] == "20261124T143319Z:gpt:trade" and len(x["images"]) == 1
    assert tp.sha256(x["system"].encode()) == x["system_sha256"]


def test_astra_repeats_the_original_probe_input_and_value():
    x = tp.astra_input()
    assert x["original_probe"]["sent"]["temperature"] == tp.ASTRA_ORIGINAL_VALUE == 0.3
    assert x["user"] == "What is 17 * 23? Output json only."


# ------------------------------------------------------------- one live call
@pytest.mark.parametrize("arm,field", [("claude-sonnet-5-5", ("temperature", 0)),
                                       ("claude-opus-4-6", ("top_p", 0.9))])
def test_claude_call_sends_reference_plus_one_field(refs, monkeypatch, tmp_path, arm, field):
    monkeypatch.setenv("ANTHROPIC_API_KEY", KEY)
    streamed = arm.endswith("5-5")

    def respond(req):
        if streamed:
            return 200, {"content-type": "text/event-stream"}, sse(arm, '{"decisions": []}')
        return 200, JSON_CT, json.dumps({
            "id": "m", "type": "message", "role": "assistant", "model": arm,
            "content": [{"type": "text", "text": '{"decisions": []}'}], "stop_reason": "end_turn",
            "stop_sequence": None, "usage": {"input_tokens": 3, "output_tokens": 4}}).encode()
    net = FakeNet(monkeypatch, respond)
    r, body = ref(refs, arm)
    call = {"arm": arm, "provider": "anthropic", "model": arm, "path": None,
            "condition": "x", "field": (None, *field), "input": "claude"}
    rec = tp.run_one(call, tp.claude_input(), r, tmp_path, 0)
    assert len(net.sent) == 1 and rec["requests"] == 1
    sent = net.sent[0]["body"]
    off = rec["request"]["offset"]
    assert sent == body[:off] + rec["request"]["inserted"].encode() + body[off:]
    assert json.loads(sent)[field[0]] == field[1]
    assert net.sent[0]["headers"]["content-length"] == str(len(sent))
    h = net.sent[0]["headers"]                                     # the key reached the wire ...
    assert KEY in (h.get("x-api-key"), h.get("authorization"), (h.get("authorization") or "")[7:])
    assert KEY not in json.dumps(rec)                              # ... and not the record
    assert rec["http_status"] == 200 and rec["finish_reason"] == "end_turn"
    from src.adapters.base import FINISH_NORMAL
    assert rec["finish_class"] == FINISH_NORMAL
    assert (tmp_path / rec["files"]["request"]).read_bytes() == sent
    assert gzip.decompress((tmp_path / rec["files"]["response_wire"]).read_bytes()) == \
        (tmp_path / rec["files"]["response"]).read_bytes()


def test_claude_rejection_is_recorded_from_the_bytes(refs, monkeypatch, tmp_path):
    monkeypatch.setenv("ANTHROPIC_API_KEY", KEY)
    err = {"type": "error", "error": {"type": "invalid_request_error",
                                      "message": "temperature is not supported"}}
    FakeNet(monkeypatch, lambda req: (400, JSON_CT, json.dumps(err).encode()))
    r, _ = ref(refs, "claude-sonnet-5-5")
    call = {"arm": "claude-sonnet-5-5", "provider": "anthropic", "model": "claude-sonnet-5-5",
            "path": None, "condition": "temperature=1", "field": (None, "temperature", 1),
            "input": "claude"}
    rec = tp.run_one(call, tp.claude_input(), r, tmp_path, 3)
    assert rec["http_status"] == 400 and rec["error_type"] == "invalid_request_error"
    assert rec["error_message"] == "temperature is not supported" and not rec["adapter"]["ok"]


def test_astra_call(refs, monkeypatch, tmp_path):
    monkeypatch.setenv("OPENAI_API_KEY", KEY)
    net = FakeNet(monkeypatch, lambda req: (200, JSON_CT, chat("gpt-6-astra", '{"answer": 391}')))
    r, body = ref(refs, "gpt-6-astra")
    rec = tp.run_one(tp.plan_calls("astra")[0], tp.astra_input(), r, tmp_path, 0)
    assert json.loads(net.sent[0]["body"]) == {**json.loads(body), "temperature": 0.3}
    assert rec["reasoning_tokens"] == 7 and rec["model_named"] == "gpt-6-astra"


def test_grok_call_through_requests(refs, monkeypatch, tmp_path):
    monkeypatch.setenv("XAI_API_KEY", KEY)
    net = FakeNet(monkeypatch, lambda req: (200, JSON_CT, chat("grok-4.7", '{"n": 42}')))
    r, body = ref(refs, "grok-4.7")
    call = tp.plan_calls("grok", {"grok": 2.0})[2]               # the first "high"
    rec = tp.run_one(call, tp.method_input(), r, tmp_path, 2)
    assert call["condition"] == "high"
    assert json.loads(net.sent[0]["body"]) == {**json.loads(body), "temperature": 2.0}
    assert net.sent[0]["headers"]["content-length"] == str(len(net.sent[0]["body"]))
    assert rec["parsed_n"] == 42 and rec["valid"] and rec["response"]["library"] == "requests"
    assert gzip.decompress((tmp_path / rec["files"]["response_wire"]).read_bytes()) == \
        (tmp_path / rec["files"]["response"]).read_bytes()


def test_argon_call_puts_the_field_in_generation_config(refs, monkeypatch, tmp_path):
    monkeypatch.setenv("GOOGLE_API_KEY", KEY)
    net = FakeNet(monkeypatch, lambda req: (200, JSON_CT, gemini('{"n": 7}')))
    r, body = ref(refs, "gemini-4-argon")
    call = tp.plan_calls("argon", {"argon": 2.0})[1]              # the first "low"
    rec = tp.run_one(call, tp.method_input(), r, tmp_path, 1)
    sent = json.loads(net.sent[0]["body"])
    assert sent["generationConfig"]["temperature"] == 0
    del sent["generationConfig"]["temperature"]
    assert sent == json.loads(body) and net.sent[0]["url"] == r["url"]
    assert rec["parsed_n"] == 7 and rec["reasoning_tokens"] == 30 and rec["finish_reason"] == "STOP"


def test_default_condition_sends_the_reference_unchanged(refs, monkeypatch, tmp_path):
    monkeypatch.setenv("GOOGLE_API_KEY", KEY)
    net = FakeNet(monkeypatch, lambda req: (200, JSON_CT, gemini('{"n": 7}')))
    r, body = ref(refs, "gemini-4-argon")
    rec = tp.run_one(tp.plan_calls("argon", {"argon": 2.0})[0], tp.method_input(), r, tmp_path, 0)
    assert net.sent[0]["body"] == body and rec["request"]["inserted"] is None


@pytest.mark.parametrize("tamper", ["body_sha256", "url", "checked_headers"])
def test_a_mismatch_stops_the_arm_before_anything_is_sent(refs, monkeypatch, tmp_path, tamper):
    monkeypatch.setenv("XAI_API_KEY", KEY)
    net = FakeNet(monkeypatch, lambda req: (200, JSON_CT, chat("grok-4.7", '{"n": 1}')))
    r, _ = ref(refs, "grok-4.7")
    r = {**r, tamper: [["x-other", "1"]] if tamper == "checked_headers" else "tampered"}
    rec = tp.run_one(tp.plan_calls("grok", {"grok": 2.0})[1], tp.method_input(), r, tmp_path, 1)
    assert "check_failed" in rec and net.sent == []


# ------------------------------------------------------------------ the plan
def test_plan_counts_and_rotation():
    assert len(tp.plan_calls("claude")) == 12 and len(tp.plan_calls("astra")) == 2
    for phase in ("grok", "argon"):
        calls = tp.plan_calls(phase, {phase: 2.0})
        assert len(calls) == 76
        assert [c["condition"] for c in calls[:6]] == ["default", "low", "high"] * 2
        assert sum(c["condition"] == "high" and c["field"][2] == 2.0 for c in calls) == 25
        assert calls[0]["field"] is None and calls[1]["field"][2] == 0
        assert calls[-1]["condition"] == "out_of_range" and calls[-1]["field"][2] == 5.0
    claude = tp.plan_calls("claude")
    assert {c["model"] for c in claude} == set(tp.CLAUDE_MODELS)
    assert [c["field"][1:] for c in claude[:3]] == [("temperature", 1), ("temperature", 0),
                                                     ("top_p", 0.9)]


def test_parse_top():
    assert tp.parse_top("2") == (2.0, "read from the provider's page on the day of the probe")
    assert tp.parse_top("none")[0] == 2.0
    with pytest.raises(SystemExit):
        tp.parse_top("5")


@pytest.mark.parametrize("text,n", [('{"n": 42}', 42), (' {"n": 1} ', 1), ('{"n": 100.0}', 100),
                                    ('{"n": 0}', None), ('{"n": 101}', None), ('{"n": 4.5}', None),
                                    ('{"n": "42"}', None), ('{"n": true}', None), ("42", None),
                                    ("```json\n{\"n\": 4}\n```", None), (None, None)])
def test_parse_n(text, n):
    assert tp.parse_n(text)[0] == n


# --------------------------------------------------------------- the analysis
def test_entropy():
    assert tp.entropy_bits([5] * 10) == 0
    assert tp.entropy_bits([1, 2, 3, 4]) == pytest.approx(2.0)


def test_permutation_test_is_seeded_and_one_sided():
    low, high = [37] * 25, list(range(1, 26))
    a, b = tp.permutation_test(low, high), tp.permutation_test(low, high)
    assert a == b and a["seed"] == tp.PERMUTATION_SEED and a["p"] < 0.01
    rev = tp.permutation_test(high, low)
    assert rev["p"] > 0.5


def _stats(d, l, h, errs=(0, 0, 0), valid=(25, 25, 25)):
    return {c: {"entropy_bits": e, "valid": v, "rejected": x}
            for c, e, v, x in zip(tp.CONDITIONS, (d, l, h), valid, errs)}


def test_decision_rule_order():
    assert tp.method_decision(_stats(2, 0, 3, errs=(0, 25, 25)), {"p": 0.5})["outcome"] == "rejected"
    assert tp.method_decision(_stats(2, 0, 3, errs=(0, 0, 3)), {"p": 0.5})["outcome"] == \
        "constrained to a range"
    assert tp.method_decision(_stats(2, 0, 3, valid=(25, 19, 25)), {"p": 0.001})["outcome"] == \
        "inconclusive"
    assert tp.method_decision(_stats(2, 0.2, 3), {"p": 0.001})["outcome"] == "honoured"
    assert tp.method_decision(_stats(2, 1.9, 2.1), {"p": 0.4})["outcome"] == "ignored"
    assert tp.method_decision(_stats(0.8, 0.7, 0.9), {"p": 0.4})["outcome"] == "inconclusive"
    assert tp.method_decision(_stats(2, 1.9, 2.1), {"p": 0.1})["outcome"] == "inconclusive"


# ------------------------------- H-RES-60 section 1 items 3, 4 and 6 (H-OPS-115)
def test_astra_makes_two_calls_each_with_its_own_record(refs, monkeypatch):
    monkeypatch.setattr(tp, "market_block", lambda *a, **k: None)
    monkeypatch.setenv("OPENAI_API_KEY", KEY)
    net = FakeNet(monkeypatch, lambda req: (200, JSON_CT, chat("gpt-6-astra", '{"answer": 3}')))
    assert tp.cmd_run(refs, "astra") == tp.EXIT_OK
    rows = tp.read_table(refs / "astra" / "calls.jsonl")
    assert [r["condition"] for r in rows] == ["temperature=0.3", "temperature=1"]
    assert [r["field"]["value"] for r in rows] == [0.3, 1]
    assert [json.loads(s["body"])["temperature"] for s in net.sent] == [0.3, 1]
    _, body = ref(refs, "gpt-6-astra")
    for s in net.sent:                                  # the production body plus one field
        sent = json.loads(s["body"])
        del sent["temperature"]
        assert sent == json.loads(body)
    assert len({r["files"]["request"] for r in rows}) == 2
    assert all(r["outcome"]["class"] == "ok" for r in rows)


def _grok_once(refs, monkeypatch, tmp_path, status, payload):
    monkeypatch.setenv("XAI_API_KEY", KEY)
    FakeNet(monkeypatch, lambda req: (status, JSON_CT, payload))
    r, _ = ref(refs, "grok-4.7")
    call = tp.plan_calls("grok", {"grok": 2.0})[1]                # the first "low"
    return tp.run_one(call, tp.method_input(), r, tmp_path, 1)


@pytest.mark.parametrize("status,payload,klass", [
    (400, {"error": {"message": "temperature must be between 0 and 2"}}, "rejected"),
    (422, {"error": {"message": "Value must be between 0 and 2"}}, "rejected"),
    (400, {"error": {"message": "Invalid request: the body could not be parsed"}}, "failed"),
    (429, {"error": {"message": "Rate limit reached for temperature requests"}}, "failed"),
    (503, {"error": {"message": "Service unavailable"}}, "failed"),
    (401, {"error": {"message": "Incorrect API key"}}, "failed"),
])
def test_only_a_400_or_422_naming_temperature_or_its_range_is_a_rejection(
        refs, monkeypatch, tmp_path, status, payload, klass):
    rec = _grok_once(refs, monkeypatch, tmp_path, status, json.dumps(payload).encode())
    assert rec["http_status"] == status and rec["outcome"]["class"] == klass
    assert rec["valid"] is False and rec["invalid_reason"].startswith(klass)
    assert payload["error"]["message"] in rec["error_body_text"]
    # recomputable from the stored record alone
    assert tp.call_outcome(rec) == rec["outcome"]


def test_a_range_naming_another_field_is_not_a_rejection():
    rec = {"http_status": 400, "error_message": "max_tokens must be <= 4096",
           "numeric_fields": ["max_tokens", "temperature"]}
    assert tp.call_outcome(rec)["class"] == "failed"
    assert tp.call_outcome({**rec, "error_message": "must be <= 2"})["class"] == "rejected"


def test_a_short_field_name_inside_another_word_does_not_count():
    # H-OPS-116: whole-token matching. "n" and "seed" occur inside "must",
    # "between" and "exceeded" only; the range is temperature's.
    rec = {"http_status": 400, "numeric_fields": ["n", "seed", "top_k", "temperature"],
           "error_message": "Value must be between 0 and 2; limit exceeded"}
    o = tp.call_outcome(rec)
    assert o["class"] == "rejected" and "no other field" in o["basis"]
    # named as a token, the field takes the range
    assert tp.call_outcome({**rec, "error_message": "n must be between 1 and 8"})["class"] == "failed"
    assert tp.call_outcome({**rec, "error_message": "top_k: must be <= 40"})["class"] == "failed"
    # "_" is part of a name: max_tokens does not name "tokens"
    assert not tp.names_field("tokens", "max_tokens must be <= 4096")
    assert tp.names_field("max_tokens", "Max_Tokens must be <= 4096")


def test_no_http_response_is_a_failed_call():
    o = tp.call_outcome({"adapter": {"ok": False, "error": "Read timed out"}})
    assert o["class"] == "failed" and "no HTTP response" in o["basis"]


def _recs(cond, ok, failed, status=503):
    good = [{"condition": cond, "http_status": 200, "valid": True, "parsed_n": 10 + i % 30}
            for i in range(ok)]
    bad = [{"condition": cond, "http_status": status, "valid": False, "parsed_n": None,
            "error_message": "Service unavailable"} for _ in range(failed)]
    return good + bad


def test_six_failures_out_of_25_make_the_arm_inconclusive():
    stats = {"default": tp.condition_stats(_recs("default", 25, 0)),
             "low": tp.condition_stats(_recs("low", 19, 6)),
             "high": tp.condition_stats(_recs("high", 25, 0))}
    assert stats["low"]["valid"] == 19 and stats["low"]["failed"] == 6
    assert stats["low"]["rejected"] == 0
    d = tp.method_decision(stats, {"p": 0.001})
    assert d["outcome"] == "inconclusive" and "low" in d["rule"]
    # five failures leave 20 valid: the floor is met and the rule moves on
    stats["low"] = tp.condition_stats(_recs("low", 20, 5))
    assert "fewer than 20" not in tp.method_decision(stats, {"p": 0.5})["rule"]


def test_failed_calls_never_make_a_rejection():
    stats = {"default": tp.condition_stats(_recs("default", 25, 0)),
             "low": tp.condition_stats(_recs("low", 0, 25, status=429)),
             "high": tp.condition_stats(_recs("high", 0, 25, status=429))}
    assert tp.method_decision(stats, None)["outcome"] == "inconclusive"


def test_the_5_0_call_is_read_by_the_same_definition(refs, monkeypatch):
    values = iter(range(1, 100))
    _method_run(refs, monkeypatch, lambda req: (
        (429, JSON_CT, b'{"error": "temperature: too many requests"}')
        if json.loads(req["body"]).get("temperature") == 5.0
        else (200, JSON_CT, chat("grok-4.7", json.dumps({"n": next(values)})))))
    assert tp.cmd_run(refs, "grok") == tp.EXIT_OK
    assert tp.cmd_summarize(refs) == tp.EXIT_OK
    five = json.loads((refs / "summary.json").read_text(encoding="utf-8"))["grok"]["temperature_5_0"]
    assert five["outcome"]["class"] == "failed" and five["reading"].startswith("undetermined")


def test_the_capture_records_each_bodys_system_message(refs):
    assert ref(refs, "grok-4.7")[0]["system_message"] == "empty system message"
    assert ref(refs, "gemini-4-argon")[0]["system_message"] == "none"
    assert tp.cmd_summarize(refs) == tp.EXIT_OK
    facts = json.loads((refs / "summary.json").read_text(encoding="utf-8"))["references"]
    assert {k: facts["grok-4.7"][k] for k in ("key_headers", "system_message")} == \
        {"key_headers": ["authorization"], "system_message": "empty system message"}
    assert {k: facts["gemini-4-argon"][k] for k in ("key_headers", "system_message")} == \
        {"key_headers": ["x-goog-api-key"], "system_message": "none"}
    for arm, f in facts.items():                      # H-OPS-116: listed per arm
        _, body = ref(refs, arm)
        assert f["numeric_fields"] == tp.numeric_fields(body)
        assert "temperature" not in f["numeric_fields"]


# ---------------------------------------------------------------- the guards
@pytest.mark.parametrize("when,blocked", [
    (datetime(2026, 12, 14, 10, 0, tzinfo=ET), True),     # Monday, in session
    (datetime(2026, 12, 14, 9, 17, tzinfo=ET), True),     # a 330 s call would reach 09:20
    (datetime(2026, 12, 14, 9, 10, tzinfo=ET), False),
    (datetime(2026, 12, 14, 16, 5, tzinfo=ET), True),     # inside close + 10 min
    (datetime(2026, 12, 14, 16, 11, tzinfo=ET), False),
    (datetime(2026, 12, 12, 11, 0, tzinfo=ET), False),    # Saturday
    (datetime(2026, 12, 25, 11, 0, tzinfo=ET), False),    # Christmas
])
def test_market_block(when, blocked):
    pytest.importorskip("pandas_market_calendars")
    assert (tp.market_block(when) is not None) == blocked


def test_market_block_fails_closed_on_an_unreadable_calendar(monkeypatch):
    import src.nyse_calendar as cal

    def broken(*a, **k):
        raise cal.CalendarUnavailable("no calendar")
    monkeypatch.setattr(cal, "checked_session", broken)
    assert "calendar unavailable" in tp.market_block(datetime(2026, 12, 12, 11, 0, tzinfo=ET))


def _method_run(refs, monkeypatch, respond, per_condition=2):
    monkeypatch.setattr(tp, "CALLS_PER_CONDITION", per_condition)
    monkeypatch.setattr(tp, "market_block", lambda *a, **k: None)
    (refs / "pages").mkdir(exist_ok=True)
    tp.write_json(refs / "pages" / "range.json", {"grok": {"top_of_range": 2.0}})
    monkeypatch.setenv("XAI_API_KEY", KEY)
    return FakeNet(monkeypatch, respond)


def test_a_phase_run_writes_the_table_and_the_summary(refs, monkeypatch):
    values = iter(range(1, 100))
    _method_run(refs, monkeypatch, lambda req: (
        (400, JSON_CT, b'{"error": "temperature out of range"}')
        if json.loads(req["body"]).get("temperature") == 5.0
        else (200, JSON_CT, chat("grok-4.7", json.dumps({"n": next(values)})))))
    assert tp.cmd_run(refs, "grok") == tp.EXIT_OK
    rows = tp.read_table(refs / "grok" / "calls.jsonl")
    assert [r["condition"] for r in rows] == ["default", "low", "high"] * 2 + ["out_of_range"]
    assert tp.cmd_summarize(refs) == tp.EXIT_OK
    s = json.loads((refs / "summary.json").read_text(encoding="utf-8"))["grok"]
    assert s["temperature_5_0"]["reading"] == "accepted within a validated range"
    assert s["provisional_outcome"]["outcome"] == "inconclusive"     # 2 valid per condition
    manifest = json.loads((refs / "MANIFEST.json").read_text(encoding="utf-8"))
    assert all(tp.sha256((refs / f["file"]).read_bytes()) == f["sha256"] for f in manifest["files"])


def test_a_key_in_the_output_deletes_it_and_fails(refs, monkeypatch):
    _method_run(refs, monkeypatch, lambda req: (200, JSON_CT, chat("grok-4.7", f'{{"n": 1, "k": "{KEY}"}}')),
                per_condition=1)
    assert tp.cmd_run(refs, "grok") == tp.EXIT_SECRET
    assert not (refs / "grok").exists() or not any(p.is_file() for p in (refs / "grok").rglob("*"))


def test_an_exception_mid_phase_is_still_scanned_and_removed(refs, monkeypatch):
    # H-OPS-111 item 1: call 0 writes the key into the output, call 1 raises.
    _method_run(refs, monkeypatch, lambda req: (200, JSON_CT, chat("grok-4.7", f'{{"n": 1, "k": "{KEY}"}}')),
                per_condition=1)
    real = tp.run_one

    def flaky(call, x, reference, rawdir, index, secret=None):
        if index == 1:
            raise RuntimeError("unhandled, mid-phase")
        return real(call, x, reference, rawdir, index, secret=secret)
    monkeypatch.setattr(tp, "run_one", flaky)
    with pytest.raises(RuntimeError):            # uncaught in main: the step exits non-zero
        tp.main(["run", "--phase", "grok", "--out", str(refs)])
    assert not (refs / "grok").exists()


def test_an_exception_with_a_clean_output_keeps_the_scanned_directory(refs, monkeypatch):
    _method_run(refs, monkeypatch, lambda req: (200, JSON_CT, chat("grok-4.7", '{"n": 1}')),
                per_condition=1)
    real = tp.run_one

    def flaky(call, x, reference, rawdir, index, secret=None):
        if index == 1:
            raise RuntimeError("unhandled, mid-phase")
        return real(call, x, reference, rawdir, index, secret=secret)
    monkeypatch.setattr(tp, "run_one", flaky)
    with pytest.raises(RuntimeError):
        tp.cmd_run(refs, "grok")
    assert len(tp.read_table(refs / "grok" / "calls.jsonl")) == 1


def test_a_failed_scan_removes_the_directory(tmp_path, monkeypatch):
    d = tmp_path / "grok"
    (d / "raw").mkdir(parents=True)
    (d / "raw" / "000.request.bin").write_bytes(b"{}")

    def broken(*a, **k):
        raise OSError("unreadable")
    monkeypatch.setattr(tp, "secret_in", broken)
    assert tp.scan_phase_output(d, KEY, "XAI_API_KEY") is False and not d.exists()


@pytest.mark.parametrize("form", ["raw", "percent"])
def test_the_scan_finds_the_key_in_any_stored_form(tmp_path, form):
    import urllib.parse
    d = tmp_path / "p"
    d.mkdir()
    k = KEY + "/+="
    (d / "f").write_text("x" + (k if form == "raw" else urllib.parse.quote(k, safe="")))
    assert tp.secret_in(d, k)


def test_redact_url_removes_every_key_query_value():
    url = ("https://generativelanguage.googleapis.com/v1beta/models/m:generateContent"
           f"?alt=sse&key={KEY}&API_KEY={KEY}#f")
    out = tp.redact_url(url)
    assert KEY not in out and out.count("<redacted>") == 2
    assert out.startswith("https://generativelanguage.googleapis.com/v1beta/models/m:generateContent?alt=sse&key=")
    assert tp.redact_url("https://api.x.ai/v1/chat/completions?monkey=1") == \
        "https://api.x.ai/v1/chat/completions?monkey=1"
    assert tp.redact_headers([("Location", f"https://h/p?key={KEY}")]) == \
        [["Location", "https://h/p?key=<redacted>"]]


def test_a_key_in_the_url_stops_the_arm_and_is_not_stored(refs, monkeypatch, tmp_path):
    monkeypatch.setenv("GOOGLE_API_KEY", KEY)
    net = FakeNet(monkeypatch, lambda req: (200, JSON_CT, gemini('{"n": 7}')))
    r, _ = ref(refs, "gemini-4-argon")
    icpt = tp.Interceptor(dry=False, reference=r, field=None, secret=KEY)
    with pytest.raises(tp.ProbeCheckFailed) as e:
        icpt.on_request("POST", r["url"] + f"?key={KEY}", [], b"{}")
    assert "URL" in str(e.value) and KEY not in str(e.value)
    assert icpt.exchanges[0]["url"] == r["url"] + "?key=<redacted>"
    assert net.sent == []


def test_the_reference_build_refuses_a_key_in_the_url(monkeypatch):
    import requests

    class InUrl:
        handover_rules = refreshed = None

        def _bounded_call(self, system, user, images):
            requests.post(f"https://example.invalid/v1/x?key={tp.PLACEHOLDER_KEY}", data=b"{}")
    monkeypatch.setattr(tp, "adapter_for", lambda provider, model: InUrl())
    monkeypatch.setenv("XAI_API_KEY", tp.PLACEHOLDER_KEY)
    arm = next(a for a in tp.arms_plan() if a["phase"] == "grok")
    with pytest.raises(SystemExit, match="header only"):
        tp.build_reference(arm, tp.method_input())


def test_a_phase_refuses_another_providers_key(refs, monkeypatch):
    monkeypatch.setenv("XAI_API_KEY", KEY)
    monkeypatch.setenv("GOOGLE_API_KEY", KEY)
    assert tp.cmd_run(refs, "grok") == tp.EXIT_CONFIG


def test_a_checked_mismatch_stops_only_that_arm(refs, monkeypatch):
    monkeypatch.setattr(tp, "market_block", lambda *a, **k: None)
    monkeypatch.setenv("ANTHROPIC_API_KEY", KEY)
    p = refs / "references" / "claude-opus-5-5.json"
    r = json.loads(p.read_text(encoding="utf-8"))
    r["body_sha256"] = "0" * 64
    tp.write_json(p, r)
    net = FakeNet(monkeypatch, lambda req: (400, JSON_CT, json.dumps(
        {"type": "error", "error": {"type": "invalid_request_error", "message": "no"}}).encode()))
    assert tp.cmd_run(refs, "claude") == tp.EXIT_ARM_STOPPED
    rows = tp.read_table(refs / "claude" / "calls.jsonl")
    assert sum("check_failed" in r for r in rows) == 1 and len(rows) == 10 and len(net.sent) == 9
    stopped = json.loads((refs / "claude" / "arms_stopped.json").read_text(encoding="utf-8"))
    assert list(stopped) == ["claude-opus-5-5"]


# ----------------------------------------------------------------- workflow
def wf() -> str:
    return WORKFLOW.read_text(encoding="utf-8")


def steps() -> list[str]:
    body = wf().split("\n    steps:\n", 1)[1]
    return re.split(r"\n      - ", "\n" + body)[1:]


def test_workflow_is_dispatch_only_read_only_and_commits_nothing():
    text = wf()
    on = text.split("\non:\n", 1)[1].split("\npermissions:", 1)[0]
    assert re.findall(r"^  (\w+):", on, re.M) == ["workflow_dispatch"]
    assert "\npermissions:\n  contents: read\n" in text
    assert "schedule" not in on and "push" not in on and "pull_request" not in on
    for forbidden in ("git push", "git commit", "contents: write", "secrets: inherit",
                      "toJSON(secrets)", "ACTIONS_STEP_DEBUG"):
        assert forbidden not in text
    assert 'pip install --no-deps -r requirements.txt' in text and "pip check" in text
    assert "actions/upload-artifact@v4" in text and "ref: main" in text
    checkout = next(s for s in steps() if "actions/checkout@" in s)
    assert "\n          persist-credentials: false\n" in checkout + "\n"


def test_each_provider_key_reaches_exactly_one_step():
    uses = re.findall(r"secrets\.(\w+)", wf())
    assert sorted(uses) == sorted(tp.PHASE_KEYS.values())
    for phase, env in tp.PHASE_KEYS.items():
        holders = [s for s in steps() if f"secrets.{env}" in s]
        assert len(holders) == 1
        step = holders[0]
        assert f"--phase {phase}" in step
        assert re.findall(r"secrets\.(\w+)", step) == [env]
        assert f"          {env}: ${{{{ secrets.{env} }}}}" in step
    for s in steps():
        if "secrets." not in s:
            assert not re.search(r"API_KEY", s)
