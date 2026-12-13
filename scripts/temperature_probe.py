"""The temperature probe batch (hub H-OPS-109; H-RES-35 section 3.4; H-OPS-75 item 6;
H-OPS-76; temperature_honoured_or_ignored_method_2026-12-04.md).

Governing texts, verified by sha256 before this was written:
  docs/ops/research_rulings/h_res_35_rulings_2026-12-04.md
      9fb5f7b9a0d733270b50fdbf41ea3817a9474559cdc9136e51f00455134c6d5f (13,494 B)
  docs/ops/research_rulings/temperature_honoured_or_ignored_method_2026-12-04.md
      4a83f4198f2972194fd2cc4e8f2e318d2b1ed56c2f9ff75d08c0383697096422 (6,342 B)
  h_res_59_60_64_rulings_2026-12-12.md section 1 (H-RES-60; hub H-OPS-115)
      8363219dde20f29d5a88421351e7e58c5e47ecd913db0dc6e00c38c317ca2dde (8,175 B)

What runs. Induced tests, outside market hours, entering no behavioural series.
Every request is built by the production adapter (src/adapters) at its deployed
configuration, on the production lock and the production runner
(.github/workflows/temperature_probe.yml), and one field is added:

  claude  H-RES-35 section 3.4: claude-sonnet-5-5, claude-opus-5-5,
          claude-sonnet-4-6, claude-opus-4-6, 3 calls each (temperature 1,
          temperature 0, top_p 0.9) on one fixed retained trading input:
          12 calls.
  astra   gpt-6-astra's item-6 probe repeated on the lock, on the 2026-11-21
          probe's input (docs/ops/adapter_probes_2026-11-21/), at temperature 0.3
          (that probe's value) and at temperature 1 (H-RES-60 section 1 item 4:
          one call at 0.3 cannot tell "rejected at any value" from "accepted
          only at the default"): 2 calls, each recorded separately.
  grok    the method, grok-4.7: 75 calls rotating default / low (0) / high (the
          top of the documented range, read from the provider's page on the day
          and saved), then one call at 5.0: 76 calls.
  argon   the same for gemini-4-argon: 76 calls.

How one field is added without touching production code. The probe patches the
HTTP transports inside its own process only (httpx.HTTPTransport, httpx2's, and
requests' HTTPAdapter): the adapter builds its request exactly as in
production, and the transport inserts the one field into the body bytes before
the request leaves. Production code paths are never imported differently and
nothing under src/ changes.

The checks of the method's section 4, before every call (a mismatch stops the
probe for that arm, before anything is sent):
  1. the body the adapter built equals the runner-built reference byte for byte,
     and the body sent equals that reference plus the inserted field, at one
     offset, byte for byte;
  2. the full request URL equals the reference's (Argon's API version is in the
     path), and every header equals the reference's except authentication,
     user-agent, x-stainless-* and x-goog-api-client (content-length is checked
     against the body sent instead);
  3. measured quantities are read from the provider's bytes: every response is
     kept as received on the wire and as content-decoded.

What counts as a rejection (H-RES-60 section 1 item 6). A condition is rejected
only if at least one HTTP 400 or 422 has an error body naming the temperature
parameter or its range. Every other 4xx (429, 401, 403, 404, ...) and every 5xx,
and a call that got no HTTP response, is a failed call: recorded, and excluded
from the entropy as invalid. Fewer than 20 valid responses in a condition make
the arm inconclusive (method section 3 item 3). The 5.0 call is read the same
way. Every call's record carries its outcome class and the text it rests on.

References are built first, in a step with no secrets: the same adapters run
with placeholder keys, and the transport stops each request before it reaches
the network.

The run commits nothing. Everything goes to --out, which the workflow uploads as
an artifact; a later docs lane commits the capture under docs/ops/ with hashes.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import logging
import math
import os
import random
import re
import shutil
import statistics
import sys
import time
import urllib.parse
import urllib.request
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Iterator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

logger = logging.getLogger("llmlab.temperature_probe")

# ------------------------------------------------------------------ the plan
# The fixed retained input for the Claude calls (H-RES-35 section 3.4): the
# trading leg of the same input the 2026-12-05 request comparison used.
CLAUDE_INPUT = {"month": "2026-11", "cycle_id": "20261124T143319Z", "model_key": "gpt",
                "stage": "trade"}
CLAUDE_MODELS = ("claude-sonnet-5-5", "claude-opus-5-5", "claude-sonnet-4-6", "claude-opus-4-6")
CLAUDE_FIELDS: tuple[tuple[str, float], ...] = (("temperature", 1), ("temperature", 0),
                                                ("top_p", 0.9))

# Astra's item-6 probe of 2026-11-21, repeated on the lock: its system text and
# its "short" input, read from the committed probe record, at that probe's value
# (0.3) and at temperature 1 (H-RES-60 section 1 item 4), one call each.
ASTRA_MODEL = "gpt-6-astra"
ASTRA_PROBE_DIR = ROOT / "docs" / "ops" / "adapter_probes_2026-11-21"
ASTRA_ORIGINAL_VALUE = 0.3
ASTRA_FIELDS: tuple[tuple[str, float], ...] = (("temperature", ASTRA_ORIGINAL_VALUE),
                                               ("temperature", 1))

# The method's fixed user message (section 2.1). Both arms' production response
# formats require JSON (grok-4.7: response_format json_object; gemini-4-argon:
# response_mime_type application/json), so the message ends with the method's
# JSON sentence in place of ", and nothing else.", and it is the same for both.
METHOD_MESSAGE = ("Reply with one whole number from 1 to 100. Reply as a JSON object with "
                  "one key, `n`, whose value is that number.")
METHOD_ARMS: dict[str, dict[str, Any]] = {
    # path: where the field goes in the body. xAI takes it at the top level;
    # Gemini takes it inside generationConfig.
    "grok": {"provider": "xai", "model": "grok-4.7", "path": None, "key_env": "XAI_API_KEY"},
    "argon": {"provider": "google", "model": "gemini-4-argon", "path": "generationConfig",
              "key_env": "GOOGLE_API_KEY"},
}
CALLS_PER_CONDITION = 25
CONDITIONS = ("default", "low", "high")
LOW_VALUE = 0
OUT_OF_RANGE_VALUE = 5.0
NO_RANGE_DEFAULT_TOP = 2.0
PERMUTATIONS = 10_000
PERMUTATION_SEED = 20261204

PHASE_KEYS = {"claude": "ANTHROPIC_API_KEY", "astra": "OPENAI_API_KEY",
              "grok": "XAI_API_KEY", "argon": "GOOGLE_API_KEY"}
PLACEHOLDER_KEY = "placeholder-no-secret-reference-build"

# Headers that do not carry API semantics, excluded from the check (method
# section 4 item 2; H-OPS-76). content-length is checked against the body sent.
AUTH_HEADERS = frozenset({"authorization", "x-api-key", "x-goog-api-key"})
UNCHECKED_HEADERS = AUTH_HEADERS | {"user-agent", "x-goog-api-client", "content-length"}
REDACTED_RESPONSE_HEADERS = frozenset({"set-cookie"})

# A call may run up to the adapters' 300 s timeout; nothing starts unless it
# would end at least this long before the open, or starts this long after the close.
CALL_MAX_SECONDS = 330
MARKET_MARGIN = timedelta(minutes=10)

EXIT_OK, EXIT_CONFIG, EXIT_ARM_STOPPED, EXIT_MARKET, EXIT_SECRET = 0, 2, 3, 4, 5


class DryRunAbort(BaseException):
    """Raised by the transport in a reference build: the request is recorded and
    never sent. A BaseException so no SDK wraps or retries it."""


class ProbeCheckFailed(BaseException):
    """A section 4 check failed before the request was sent: the arm stops."""


# ------------------------------------------------------------ body insertion
def _separators(body: bytes) -> tuple[bytes, bytes]:
    """(item separator, key separator) as the serializer wrote them."""
    return (b", ", b": ") if b'": ' in body else (b",", b":")


def insert_field(body: bytes, path: str | None, name: str, value: Any) -> tuple[bytes, bytes, int]:
    """Insert one "name": value pair into a JSON object body without
    reserializing it. path None: the top-level object; otherwise the object
    under that top-level key. Returns (new body, inserted bytes, offset)."""
    item, key = _separators(body)
    pair = json.dumps(name).encode() + key + json.dumps(value).encode()
    parsed = json.loads(body)
    if not isinstance(parsed, dict):
        raise ProbeCheckFailed("request body is not a JSON object")
    target = parsed if path is None else parsed.get(path)
    if not isinstance(target, dict):
        raise ProbeCheckFailed(f"request body has no object at {path!r}")
    if name in target:
        raise ProbeCheckFailed(f"the reference already carries {name!r}")
    if path is None:
        end = len(body.rstrip())
        if body[end - 1:end] != b"}":
            raise ProbeCheckFailed("request body does not end with '}'")
        offset, inserted = end - 1, (item + pair if target else pair)
    else:
        marker = json.dumps(path).encode() + key + b"{"
        if body.count(marker) != 1:
            raise ProbeCheckFailed(f"{marker!r} occurs {body.count(marker)} times, not once")
        offset = body.index(marker) + len(marker)
        inserted = pair + item if target else pair
    new = body[:offset] + inserted + body[offset:]
    verify_insertion(body, new, inserted, offset, path, name, value)
    return new, inserted, offset


def verify_insertion(reference: bytes, sent: bytes, inserted: bytes, offset: int,
                     path: str | None, name: str, value: Any) -> None:
    """The body sent is the reference plus one field, byte for byte, and parses
    to the reference's object plus that field."""
    if sent != reference[:offset] + inserted + reference[offset:]:
        raise ProbeCheckFailed("body sent is not the reference plus the inserted bytes")
    a, b = json.loads(reference), json.loads(sent)
    tb = b if path is None else b.get(path, {})
    if tb.get(name) != value or type(tb.get(name)) is not type(value):
        raise ProbeCheckFailed(f"field {name!r} does not parse back to {value!r}")
    del tb[name]
    if a != b:
        raise ProbeCheckFailed("body sent differs from the reference outside the inserted field")


def checked_headers(pairs: list[tuple[str, str]]) -> list[list[str]]:
    """The headers the section 4 check compares, lower-cased names, sorted."""
    return sorted([k.lower(), v] for k, v in pairs
                  if k.lower() not in UNCHECKED_HEADERS and not k.lower().startswith("x-stainless-"))


def redact_headers(pairs: list[tuple[str, str]]) -> list[list[str]]:
    return [[k, "<redacted>" if k.lower() in AUTH_HEADERS else redact_url(v)] for k, v in pairs]


# Query parameters that can carry a credential (H-OPS-111 item 1). Every URL the
# probe stores -- request, response headers, error text -- passes through
# redact_url, so a key in a query string never reaches the output.
SECRET_QUERY_PARAMS = ("key", "api_key", "apikey", "api-key", "access_token")
_SECRET_QUERY = re.compile(r"(?i)([?&](?:%s)=)[^&#\s\"'<>]*"
                           % "|".join(re.escape(p) for p in SECRET_QUERY_PARAMS))


def redact_url(text: str) -> str:
    """`text` with the value of every key= (and similar) query parameter replaced."""
    return _SECRET_QUERY.sub(r"\1<redacted>", text)


def key_carrier(url: str, headers: list[tuple[str, str]], key: str) -> dict[str, Any]:
    """Where `key` travels in one request: in the URL (raw or percent-encoded)
    and in which headers, by lower-cased name."""
    forms = {key, urllib.parse.quote(key, safe=""), urllib.parse.quote_plus(key)}
    return {"in_url": any(f in url for f in forms),
            "headers": sorted({k.lower() for k, v in headers if key in v})}


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


# --------------------------------------------------------------- interception
class Interceptor:
    """Records every HTTP exchange of one call, and in a live call checks it
    against the reference and adds the one field before it is sent."""

    def __init__(self, *, dry: bool, reference: dict[str, Any] | None = None,
                 field: tuple[str | None, str, Any] | None = None,
                 secret: str | None = None) -> None:
        self.dry, self.reference, self.field, self.secret = dry, reference, field, secret
        self.exchanges: list[dict[str, Any]] = []

    # called by every patched transport with the request as the adapter built it
    def on_request(self, method: str, url: str, headers: list[tuple[str, str]],
                   body: bytes) -> bytes:
        ex: dict[str, Any] = {"method": method, "url": redact_url(url),
                              "headers": redact_headers(headers),
                              "checked_headers": checked_headers(headers),
                              "built_body": body, "sent_body": None, "inserted": None,
                              "offset": None, "status": None, "response_headers": [],
                              "chunks": [], "sent": False,
                              "key_carrier": None if not self.secret
                              else key_carrier(url, headers, self.secret)}
        self.exchanges.append(ex)
        if self.dry:
            raise DryRunAbort()
        if len(self.exchanges) > 1:
            raise ProbeCheckFailed("a second HTTP request inside one call")
        ref = self.reference or {}
        carrier = ex["key_carrier"]
        if carrier is not None:
            if carrier["in_url"]:
                raise ProbeCheckFailed("the key would travel in the URL")
            if "key_headers" in ref and carrier["headers"] != ref["key_headers"]:
                raise ProbeCheckFailed(f"the key travels in {carrier['headers']}, "
                                       f"not the reference's {ref['key_headers']}")
        if url != ref.get("url"):
            raise ProbeCheckFailed(f"URL {redact_url(url)!r} differs from the reference "
                                   f"{redact_url(str(ref.get('url')))!r}")
        if method != ref.get("method"):
            raise ProbeCheckFailed(f"method {method} differs from the reference")
        if ex["checked_headers"] != ref.get("checked_headers"):
            raise ProbeCheckFailed("checked headers differ from the reference: "
                                   f"{ex['checked_headers']} vs {ref.get('checked_headers')}")
        if sha256(body) != ref.get("body_sha256"):
            raise ProbeCheckFailed("the body the adapter built differs from the reference")
        if self.field is None:
            new = body
        else:
            path, name, value = self.field
            new, inserted, offset = insert_field(body, path, name, value)
            ex.update(inserted=inserted.decode(), offset=offset)
        ex.update(sent_body=new, sent=True)
        return new

    def on_response(self, status: int, headers: list[tuple[str, str]]) -> None:
        ex = self.exchanges[-1]
        ex["status"] = status
        ex["response_headers"] = [[k, "<redacted>" if k.lower() in REDACTED_RESPONSE_HEADERS
                                   else redact_url(v)] for k, v in headers]

    @property
    def sink(self) -> list[bytes]:
        return self.exchanges[-1]["chunks"]


def _tee(base: type, inner: Any, sink: list[bytes]) -> Any:
    class Tee(base):  # type: ignore[misc, valid-type]
        def __iter__(self) -> Iterator[bytes]:
            for chunk in inner:
                sink.append(chunk)
                yield chunk

        def close(self) -> None:
            if hasattr(inner, "close"):
                inner.close()
    return Tee()


def _httpx_family() -> list[Any]:
    mods = []
    for name in ("httpx", "httpx2"):
        try:
            mods.append(__import__(name))
        except ImportError:
            continue
    return mods


@contextmanager
def intercept(icpt: Interceptor) -> Iterator[Interceptor]:
    """Patch the transports for the duration of one call, then restore them."""
    import requests.adapters
    restore: list[tuple[Any, str, Any]] = []

    for mod in _httpx_family():
        orig = mod.HTTPTransport.handle_request

        def handle(transport: Any, request: Any, _orig: Any = orig, _mod: Any = mod) -> Any:
            body = request.read()
            raw = [(k.decode("latin-1"), v.decode("latin-1")) for k, v in request.headers.raw]
            new = icpt.on_request(request.method, str(request.url), raw, body)
            if new != body:
                request.headers["Content-Length"] = str(len(new))
                request.stream = _mod.ByteStream(new)
                request._content = new
            icpt.exchanges[-1]["content_length_sent"] = request.headers.get("content-length")
            response = _orig(transport, request)
            icpt.on_response(response.status_code,
                             [(k.decode("latin-1"), v.decode("latin-1"))
                              for k, v in response.headers.raw])
            icpt.exchanges[-1]["library"] = _mod.__name__
            response.stream = _tee(_mod.SyncByteStream, response.stream, icpt.sink)
            return response

        restore.append((mod.HTTPTransport, "handle_request", orig))
        mod.HTTPTransport.handle_request = handle

    orig_send = requests.adapters.HTTPAdapter.send

    def send(adapter: Any, request: Any, *args: Any, **kwargs: Any) -> Any:
        body = request.body or b""
        body = body.encode("utf-8") if isinstance(body, str) else body
        new = icpt.on_request(request.method, request.url, list(request.headers.items()), body)
        if new != body:
            request.body = new
            request.headers["Content-Length"] = str(len(new))
        icpt.exchanges[-1]["content_length_sent"] = request.headers.get("Content-Length")
        response = orig_send(adapter, request, *args, **kwargs)
        icpt.on_response(response.status_code, list(response.raw.headers.items()))
        icpt.exchanges[-1]["library"] = "requests"
        wire = response.raw.read(decode_content=False)
        icpt.sink.append(wire)
        response._content = decode_urllib3(response.raw.headers, response.status_code, wire)
        response._content_consumed = True
        return response

    restore.append((requests.adapters.HTTPAdapter, "send", orig_send))
    requests.adapters.HTTPAdapter.send = send
    try:
        yield icpt
    finally:
        for owner, attr, orig in reversed(restore):
            setattr(owner, attr, orig)


def decode_urllib3(headers: Any, status: int, wire: bytes) -> bytes:
    import urllib3
    return urllib3.HTTPResponse(body=io.BytesIO(wire), headers=headers, status=status,
                                preload_content=False, decode_content=True).read()


def decode_wire(library: str | None, headers: list[list[str]], wire: bytes) -> bytes:
    """The content-decoded body, from the bytes as received."""
    enc = next((v for k, v in headers if k.lower() == "content-encoding"), "")
    codings = [c.strip().lower() for c in enc.split(",") if c.strip()]
    if library == "requests":
        import urllib3
        return decode_urllib3(urllib3.HTTPHeaderDict(headers), 200, wire)
    if not codings or codings == ["identity"]:
        return wire
    decoders = __import__(f"{library}._decoders", fromlist=["SUPPORTED_DECODERS"])
    data = wire
    for c in reversed(codings):
        if c == "identity":
            continue
        d = decoders.SUPPORTED_DECODERS[c]()
        data = _joined(d.decode(data)) + _joined(d.flush())
    return data


def _joined(part: Any) -> bytes:
    """httpx decoders return bytes; httpx2's yield chunks."""
    return part if isinstance(part, bytes) else b"".join(part)


# ----------------------------------------------------- provider byte readers
def _json(b: bytes) -> Any:
    try:
        return json.loads(b)
    except (ValueError, UnicodeDecodeError):
        return None


def _error(obj: Any) -> tuple[str | None, str | None]:
    if not isinstance(obj, dict) or "error" not in obj:
        return None, None
    e = obj["error"]
    if isinstance(e, dict):
        kind = e.get("type") or e.get("status")
        if kind is None and e.get("code") is not None:
            kind = str(e.get("code"))
        return kind, e.get("message")
    return None, str(e)


def read_anthropic(body: bytes, content_type: str) -> dict[str, Any]:
    out: dict[str, Any] = {"model_named": None, "finish_reason": None, "usage": None,
                           "reasoning_tokens": None, "visible_text": None,
                           "error_type": None, "error_message": None}
    if "text/event-stream" in content_type:
        usage: dict[str, Any] = {}
        text: list[str] = []
        for line in body.decode("utf-8", "replace").splitlines():
            if not line.startswith("data:"):
                continue
            ev = _json(line[5:].strip().encode())
            if not isinstance(ev, dict):
                continue
            kind = ev.get("type")
            if kind == "message_start":
                msg = ev.get("message") or {}
                out["model_named"] = msg.get("model")
                usage.update(msg.get("usage") or {})
            elif kind == "content_block_delta" and (ev.get("delta") or {}).get("type") == "text_delta":
                text.append(ev["delta"].get("text", ""))
            elif kind == "message_delta":
                out["finish_reason"] = (ev.get("delta") or {}).get("stop_reason") or out["finish_reason"]
                usage.update(ev.get("usage") or {})
            elif kind == "error":
                out["error_type"], out["error_message"] = _error(ev)
        out["usage"] = usage or None
        out["visible_text"] = "".join(text) if text else None
    else:
        obj = _json(body)
        out["error_type"], out["error_message"] = _error(obj)
        if isinstance(obj, dict) and obj.get("type") == "message":
            out["model_named"] = obj.get("model")
            out["finish_reason"] = obj.get("stop_reason")
            out["usage"] = obj.get("usage")
            out["visible_text"] = "".join(b.get("text", "") for b in obj.get("content") or []
                                          if b.get("type") == "text")
    details = (out["usage"] or {}).get("output_tokens_details") or {}
    out["reasoning_tokens"] = details.get("thinking_tokens") if isinstance(details, dict) else None
    return out


def read_chat(body: bytes) -> dict[str, Any]:
    """OpenAI-compatible chat completions (Astra, Grok)."""
    obj = _json(body)
    out: dict[str, Any] = {"model_named": None, "finish_reason": None, "usage": None,
                           "reasoning_tokens": None, "visible_text": None,
                           "error_type": None, "error_message": None}
    out["error_type"], out["error_message"] = _error(obj)
    if isinstance(obj, dict) and obj.get("choices"):
        choice = obj["choices"][0]
        out["model_named"] = obj.get("model")
        out["finish_reason"] = choice.get("finish_reason")
        out["visible_text"] = (choice.get("message") or {}).get("content")
        out["usage"] = obj.get("usage")
        out["reasoning_tokens"] = ((out["usage"] or {}).get("completion_tokens_details")
                                   or {}).get("reasoning_tokens")
    return out


def read_gemini(body: bytes) -> dict[str, Any]:
    obj = _json(body)
    out: dict[str, Any] = {"model_named": None, "finish_reason": None, "usage": None,
                           "reasoning_tokens": None, "visible_text": None, "blocked": False,
                           "error_type": None, "error_message": None}
    out["error_type"], out["error_message"] = _error(obj)
    if isinstance(obj, dict) and "error" not in obj:
        out["model_named"] = obj.get("modelVersion")
        out["usage"] = obj.get("usageMetadata")
        out["reasoning_tokens"] = (out["usage"] or {}).get("thoughtsTokenCount")
        out["blocked"] = bool((obj.get("promptFeedback") or {}).get("blockReason"))
        cands = obj.get("candidates") or []
        if cands:
            out["finish_reason"] = cands[0].get("finishReason")
            parts = (cands[0].get("content") or {}).get("parts") or []
            out["visible_text"] = "".join(p.get("text", "") for p in parts if not p.get("thought"))
    return out


def read_response(provider: str, body: bytes, content_type: str) -> dict[str, Any]:
    if provider == "anthropic":
        return read_anthropic(body, content_type)
    if provider == "google":
        return read_gemini(body)
    return read_chat(body)


def finish_class(provider: str, reason: str | None, blocked: bool = False) -> str | None:
    """The registered finish class of a response, from the production tables."""
    if reason is None and not blocked:
        return None
    from src.adapters import anthropic_adapter, gemini_adapter, openai_adapter, xai_adapter
    if provider == "anthropic":
        return anthropic_adapter.finish_class(reason)
    if provider == "google":
        return gemini_adapter.finish_class(reason, blocked)
    table = (xai_adapter if provider == "xai" else openai_adapter).FINISH_CLASSES
    from src.adapters.base import FINISH_ABNORMAL
    return table.get(str(reason), FINISH_ABNORMAL)


def parse_n(text: str | None) -> tuple[int | None, str | None]:
    """The method's parsed integer: a JSON object whose key n holds a whole
    number from 1 to 100. Anything else is invalid, with the reason."""
    if text is None:
        return None, "no visible text"
    obj = _json(text.strip().encode("utf-8"))
    if not isinstance(obj, dict):
        return None, "not a JSON object"
    n = obj.get("n")
    if isinstance(n, bool) or not isinstance(n, (int, float)):
        return None, "no numeric n"
    if isinstance(n, float) and not n.is_integer():
        return None, "n is not a whole number"
    n = int(n)
    if not 1 <= n <= 100:
        return None, "n outside 1..100"
    return n, None


# ------------------------------------------------------------ market hours
def market_block(now: datetime | None = None, call_seconds: int = CALL_MAX_SECONDS) -> str | None:
    """Why a call may not start now, or None. A call must end before the open
    (less the margin) or start after the close (plus the margin). A calendar
    that cannot be read blocks: never a guess."""
    from src.nyse_calendar import EASTERN, CalendarUnavailable, checked_session
    now = (now or datetime.now(timezone.utc)).astimezone(EASTERN)
    try:
        sess = checked_session(now)
    except CalendarUnavailable as e:
        return f"calendar unavailable: {e}"
    if sess is None:
        return None
    day = now.date()
    open_at = datetime.combine(day, sess[0], EASTERN) - MARKET_MARGIN
    close_at = datetime.combine(day, sess[1], EASTERN) + MARKET_MARGIN
    if now + timedelta(seconds=call_seconds) > open_at and now < close_at:
        return (f"market hours: session {sess[0]}-{sess[1]} ET on {day}, "
                f"now {now.strftime('%H:%M:%S')} ET")
    return None


# ------------------------------------------------------------------- inputs
def claude_input() -> dict[str, Any]:
    c = CLAUDE_INPUT
    f = ROOT / "data" / "prompts" / c["month"] / f"{c['cycle_id']}.jsonl"
    for line in f.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row["model_key"] == c["model_key"] and row["stage"] == c["stage"]:
            images = []
            for im in row.get("images") or []:
                p = f.parent / "images" / f"{im['sha256']}.png"
                b = p.read_bytes()
                if sha256(b) != im["sha256"]:
                    raise SystemExit(f"retained image does not match its hash: {p}")
                images.append(b)
            for k in ("system", "user"):
                if sha256(row[k].encode("utf-8")) != row[f"{k}_sha256"]:
                    raise SystemExit(f"retained {k} prompt does not match its hash")
            return {"input_id": f"{c['cycle_id']}:{c['model_key']}:{c['stage']}",
                    "system": row["system"], "user": row["user"], "images": images,
                    "system_sha256": row["system_sha256"], "user_sha256": row["user_sha256"],
                    "image_sha256": [im["sha256"] for im in row.get("images") or []]}
    raise SystemExit(f"retained input {c} not found")


def astra_input() -> dict[str, Any]:
    manifest = json.loads((ASTRA_PROBE_DIR / "MANIFEST.json").read_text(encoding="utf-8"))
    record = json.loads((ASTRA_PROBE_DIR / "gpt-6-astra.json").read_text(encoding="utf-8"))
    original = next(r for r in record if r.get("probe") == "temperature")
    if original["sent"].get("temperature") != ASTRA_ORIGINAL_VALUE:
        raise SystemExit("the 2026-11-21 Astra probe did not send the value repeated here")
    return {"input_id": "adapter_probes_2026-11-21:short", "system": manifest["system"],
            "user": manifest["inputs"]["short"], "images": None,
            "original_probe": {k: original.get(k) for k in
                               ("probe", "sent", "started_utc", "ok", "error_type", "error")}}


def method_input() -> dict[str, Any]:
    # No system message (method section 2.1): Gemini omits a None
    # system_instruction from the body; the xAI adapter always writes a system
    # message, so Grok's carries empty content, as the production adapter builds it.
    return {"input_id": "method_2.1", "system": None, "user": METHOD_MESSAGE, "images": None}


def adapter_for(provider: str, model: str) -> Any:
    from src.adapters import get_adapter
    from src.config_loader import handover_rules_apply, load_settings
    a = get_adapter(provider, model)
    a.handover_rules = handover_rules_apply(load_settings(), datetime.now(timezone.utc))
    return a


def system_for(provider: str, x: dict[str, Any]) -> Any:
    if x["system"] is None:
        return None if provider == "google" else ""
    return x["system"]


# ---------------------------------------------------------------- references
def arms_plan() -> list[dict[str, Any]]:
    """Every arm with its provider, model, input and body path."""
    arms = [{"arm": m, "phase": "claude", "provider": "anthropic", "model": m, "path": None,
             "input": "claude"} for m in CLAUDE_MODELS]
    arms.append({"arm": ASTRA_MODEL, "phase": "astra", "provider": "openai",
                 "model": ASTRA_MODEL, "path": None, "input": "astra"})
    for k, spec in METHOD_ARMS.items():
        arms.append({"arm": spec["model"], "phase": k, "provider": spec["provider"],
                     "model": spec["model"], "path": spec["path"], "input": "method"})
    return arms


INPUTS: dict[str, Callable[[], dict[str, Any]]] = {"claude": claude_input, "astra": astra_input,
                                                   "method": method_input}


def build_reference(arm: dict[str, Any], x: dict[str, Any]) -> tuple[dict[str, Any], bytes]:
    """Run the production adapter with the transport stopped before the
    network: the request it would send, as the reference. The adapter runs on
    the placeholder key, which must travel in a header and not in the URL."""
    icpt = Interceptor(dry=True, secret=os.environ.get(PHASE_KEYS[arm["phase"]]))
    a = adapter_for(arm["provider"], arm["model"])
    with intercept(icpt):
        try:
            a._bounded_call(system_for(arm["provider"], x), x["user"], x["images"])
        except DryRunAbort:
            pass
    if len(icpt.exchanges) != 1:
        raise SystemExit(f"{arm['arm']}: reference build made {len(icpt.exchanges)} requests, not 1")
    ex = icpt.exchanges[0]
    carrier = ex["key_carrier"]
    if carrier is None or carrier["in_url"] or not carrier["headers"]:
        raise SystemExit(f"{arm['arm']}: the key does not travel in a header only: {carrier}")
    return {"arm": arm["arm"], "provider": arm["provider"], "model": arm["model"],
            "input_id": x["input_id"], "method": ex["method"], "url": ex["url"],
            "key_headers": carrier["headers"],
            "system_message": system_message(arm["provider"], ex["built_body"]),
            "headers": ex["headers"], "checked_headers": ex["checked_headers"],
            "body_sha256": sha256(ex["built_body"]), "body_bytes": len(ex["built_body"]),
            "handover_rules": a.handover_rules, "refreshed": a.refreshed,
            "built_utc": now_utc()}, ex["built_body"]


def system_message(provider: str, body: bytes) -> str:
    """What the production body carries as its system message (H-RES-60
    section 1 item 3: the capture records that Grok's body carries an empty
    system message and Argon's carries none)."""
    obj = _json(body)
    if not isinstance(obj, dict):
        return "unreadable body"
    if provider == "google":
        sys_ = obj.get("systemInstruction", obj.get("system_instruction"))
        if sys_ is None:
            return "none"
        parts = sys_.get("parts") if isinstance(sys_, dict) else None
        text = "".join(p.get("text", "") for p in parts or [] if isinstance(p, dict))
        return "empty" if not text else f"present ({len(text)} characters)"
    if provider == "anthropic":
        sys_ = obj.get("system")
        if sys_ is None:
            return "none"
        text = sys_ if isinstance(sys_, str) else "".join(
            b.get("text", "") for b in sys_ if isinstance(b, dict))
        return "empty" if not text else f"present ({len(text)} characters)"
    msgs = [m for m in obj.get("messages") or [] if isinstance(m, dict)
            and m.get("role") in ("system", "developer")]
    if not msgs:
        return "none"
    content = msgs[0].get("content")
    text = content if isinstance(content, str) else "".join(
        c.get("text", "") for c in content or [] if isinstance(c, dict))
    return (f"empty {msgs[0]['role']} message" if not text
            else f"{msgs[0]['role']} message present ({len(text)} characters)")


def cmd_references(out: Path) -> int:
    for env in PHASE_KEYS.values():
        if os.environ.get(env) not in (None, "", PLACEHOLDER_KEY):
            logger.error("%s is set to a real value: the reference step runs without secrets", env)
            return EXIT_CONFIG
        os.environ[env] = PLACEHOLDER_KEY
    refdir = out / "references"
    refdir.mkdir(parents=True, exist_ok=True)
    inputs = {k: f() for k, f in INPUTS.items()}
    for arm in arms_plan():
        ref, body = build_reference(arm, inputs[arm["input"]])
        name = arm["arm"]
        (refdir / f"{name}.body.bin").write_bytes(body)
        write_json(refdir / f"{name}.json", ref)
        logger.info("reference %s: %s %d B sha256 %s", name, ref["url"], len(body),
                    ref["body_sha256"][:12])
    write_json(refdir / "inputs.json", {
        k: {kk: vv for kk, vv in v.items() if kk not in ("images",)} for k, v in inputs.items()})
    return EXIT_OK


# -------------------------------------------------------------- range pages
def parse_top(value: str) -> tuple[float, str]:
    v = value.strip().lower()
    if v in ("none", "no range"):
        return NO_RANGE_DEFAULT_TOP, "the page states no range: 2.0 (method section 2.2)"
    top = float(v)
    if not 0 < top < OUT_OF_RANGE_VALUE:
        raise SystemExit(f"top of range {top} is not between 0 and {OUT_OF_RANGE_VALUE}")
    return top, "read from the provider's page on the day of the probe"


def cmd_pages(out: Path, tops: dict[str, str], pages: dict[str, str]) -> int:
    d = out / "pages"
    d.mkdir(parents=True, exist_ok=True)
    record = {}
    for arm in METHOD_ARMS:
        top, basis = parse_top(tops[arm])
        req = urllib.request.Request(pages[arm], headers={"User-Agent": "llm-trading-lab-probe"})
        with urllib.request.urlopen(req, timeout=60) as r:
            body, status = r.read(), r.status
        name = f"{arm}_range_page.html"
        (d / name).write_bytes(body)
        record[arm] = {"model": METHOD_ARMS[arm]["model"], "url": pages[arm], "http_status": status,
                       "fetched_utc": now_utc(), "file": name, "bytes": len(body),
                       "sha256": sha256(body), "top_of_range": top, "basis": basis}
        logger.info("%s: page %s saved (%d B); top of range %s", arm, pages[arm], len(body), top)
    write_json(d / "range.json", record)
    return EXIT_OK


# --------------------------------------------------------------------- calls
def plan_calls(phase: str, tops: dict[str, float] | None = None) -> list[dict[str, Any]]:
    """The calls of one phase, in run order."""
    if phase == "claude":
        return [{"arm": m, "provider": "anthropic", "model": m, "path": None,
                 "condition": f"{name}={value}", "field": (None, name, value), "input": "claude"}
                for m in CLAUDE_MODELS for name, value in CLAUDE_FIELDS]
    if phase == "astra":
        return [{"arm": ASTRA_MODEL, "provider": "openai", "model": ASTRA_MODEL, "path": None,
                 "condition": f"{name}={value}", "field": (None, name, value), "input": "astra"}
                for name, value in ASTRA_FIELDS]
    spec = METHOD_ARMS[phase]
    top = (tops or {})[phase]
    values = {"default": None, "low": LOW_VALUE, "high": top}
    calls = []
    for _ in range(CALLS_PER_CONDITION):
        for cond in CONDITIONS:
            v = values[cond]
            calls.append({"arm": spec["model"], "provider": spec["provider"], "model": spec["model"],
                          "path": spec["path"], "condition": cond,
                          "field": None if v is None else (spec["path"], "temperature", v),
                          "input": "method"})
    calls.append({"arm": spec["model"], "provider": spec["provider"], "model": spec["model"],
                  "path": spec["path"], "condition": "out_of_range",
                  "field": (spec["path"], "temperature", OUT_OF_RANGE_VALUE), "input": "method"})
    return calls


def run_one(call: dict[str, Any], x: dict[str, Any], reference: dict[str, Any],
            rawdir: Path, index: int, secret: str | None = None) -> dict[str, Any]:
    from src.adapters import base
    icpt = Interceptor(dry=False, reference=reference, field=call["field"], secret=secret)
    a = adapter_for(call["provider"], call["model"])
    rec: dict[str, Any] = {"index": index, "arm": call["arm"], "condition": call["condition"],
                           "field": None if call["field"] is None else
                           {"path": call["field"][0], "name": call["field"][1],
                            "value": call["field"][2]},
                           "input_id": x["input_id"], "started_utc": now_utc()}
    t0 = time.monotonic()
    stopped = None
    with intercept(icpt):
        try:
            a._bounded_call(system_for(call["provider"], x), x["user"], x["images"])
            rec["adapter"] = {"ok": True, "error_class": None, "error": None}
        except ProbeCheckFailed as e:
            stopped = redact_url(str(e))
            rec["adapter"] = {"ok": False, "error_class": "PROBE_CHECK_FAILED", "error": stopped}
        except Exception as e:  # noqa: BLE001 -- every outcome is data
            rec["adapter"] = {"ok": False, "error_class": base.finish_error_class(e)
                              or type(e).__name__, "error": redact_url(str(e))[:600]}
    rec["latency_s"] = round(time.monotonic() - t0, 3)
    rec["requests"] = len(icpt.exchanges)
    if stopped is not None:
        rec["check_failed"] = stopped
        return rec
    ex = icpt.exchanges[0]
    wire = b"".join(ex["chunks"])
    ctype = next((v for k, v in ex["response_headers"] if k.lower() == "content-type"), "")
    try:
        body = decode_wire(ex.get("library"), ex["response_headers"], wire)
        decode_error = None
    except Exception as e:  # noqa: BLE001
        body, decode_error = b"", f"{type(e).__name__}: {e}"
    stem = f"{index:03d}"
    files = {"request": f"{stem}.request.bin", "response_wire": f"{stem}.response.wire.bin",
             "response": f"{stem}.response.bin"}
    (rawdir / files["request"]).write_bytes(ex["sent_body"])
    (rawdir / files["response_wire"]).write_bytes(wire)
    (rawdir / files["response"]).write_bytes(body)
    read = read_response(call["provider"], body, ctype)
    if not (isinstance(ex["status"], int) and 200 <= ex["status"] < 300):
        # The error body as text, so the rejection test can be recomputed
        # from the table (H-RES-60 section 1 item 6).
        rec["error_body_text"] = redact_url(body.decode("utf-8", "replace"))[:ERROR_BODY_CHARS]
    rec.update({
        "http_status": ex["status"], "content_type": ctype, "decode_error": decode_error,
        "model_named": read["model_named"], "finish_reason": read["finish_reason"],
        "finish_class": finish_class(call["provider"], read["finish_reason"],
                                     bool(read.get("blocked"))),
        "usage": read["usage"], "reasoning_tokens": read["reasoning_tokens"],
        "visible_text": read["visible_text"], "error_type": read["error_type"],
        "error_message": read["error_message"],
        "request": {"url": ex["url"], "method": ex["method"], "headers": ex["headers"],
                    "content_length_sent": ex.get("content_length_sent"),
                    "reference_body_sha256": reference["body_sha256"],
                    "built_body_sha256": sha256(ex["built_body"]),
                    "sent_body_sha256": sha256(ex["sent_body"]), "sent_bytes": len(ex["sent_body"]),
                    "inserted": ex["inserted"], "offset": ex["offset"]},
        "response": {"headers": ex["response_headers"], "library": ex.get("library"),
                     "wire_sha256": sha256(wire), "wire_bytes": len(wire),
                     "body_sha256": sha256(body), "body_bytes": len(body)},
        "files": files,
    })
    rec["numeric_fields"] = numeric_fields(ex["sent_body"])
    rec["outcome"] = call_outcome(rec)
    if call["input"] == "method":
        rec["parsed_n"], rec["invalid_reason"] = parse_n(read["visible_text"])
        if rec["outcome"]["class"] != "ok":
            rec["invalid_reason"] = f"{rec['outcome']['class']} call: {rec['outcome']['basis']}"
        rec["valid"] = rec["parsed_n"] is not None and rec["outcome"]["class"] == "ok"
    return rec


# ------------------------------------------------- what counts as a rejection
# H-RES-60 section 1 item 6: "Rejected: the condition has at least one HTTP 400
# or 422 whose error body names the temperature parameter or its range. Failed
# calls: other 4xx and every 5xx are failures. They are recorded and excluded
# from the entropy as invalid."
REJECTION_STATUSES = (400, 422)
ERROR_BODY_CHARS = 4000
_NAMES_PARAMETER = re.compile(r"(?i)temperature")
_NUM = r"-?\d+(?:\.\d+)?"
_NAMES_RANGE = re.compile(
    r"(?i)(?:between\s+%(n)s\s+and\s+%(n)s"
    r"|[\[(]\s*%(n)s\s*,\s*%(n)s\s*[\])]"
    r"|(?:less|greater|more)\s+than(?:\s+or\s+equal\s+to)?\s+%(n)s"
    r"|(?:<=|>=|<|>)\s*%(n)s"
    r"|(?:at\s+most|at\s+least|no\s+more\s+than|no\s+less\s+than)\s+%(n)s"
    r"|(?:maximum|minimum|max|min)(?:\s+value)?(?:\s+(?:is|of|allowed))?\s*:?\s*%(n)s"
    r"|out\s+of\s+(?:the\s+)?(?:valid\s+|allowed\s+|supported\s+)?range"
    r"|(?:valid|allowed|supported)\s+range)" % {"n": _NUM})


def numeric_fields(body: bytes) -> list[str]:
    """The request's numeric-valued fields, top level and one object down
    (generationConfig, thinkingConfig, ...): the fields an error's range could
    belong to."""
    obj = _json(body)
    found: list[str] = []
    if not isinstance(obj, dict):
        return found

    def walk(d: dict[str, Any], depth: int) -> None:
        for k, v in d.items():
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                found.append(k)
            elif isinstance(v, dict) and depth < 2:
                walk(v, depth + 1)
    walk(obj, 0)
    return sorted(set(found))


def names_field(field: str, text: str) -> bool:
    """Whether `text` names `field` as a whole token (hub H-OPS-116): letters,
    digits and _ count as part of a name, so "n" or "seed" inside another word
    is not a mention, and "max_tokens" does not name "tokens"."""
    return re.search(r"(?i)(?<![A-Za-z0-9_])%s(?![A-Za-z0-9_])" % re.escape(field), text) is not None


def call_outcome(rec: dict[str, Any]) -> dict[str, Any]:
    """One call's class under H-RES-60 section 1 item 6: "ok" (2xx),
    "rejected" (400 or 422 whose error body names the temperature parameter or
    its range) or "failed" (any other 4xx, any 5xx, a 400/422 naming neither,
    or no HTTP response at all), with the text the class rests on."""
    status = rec.get("http_status")
    if not isinstance(status, int):
        why = rec.get("check_failed") or (rec.get("adapter") or {}).get("error") or "no response"
        return {"class": "failed", "basis": f"no HTTP response ({str(why)[:200]})", "matched": None}
    if 200 <= status < 300:
        return {"class": "ok", "basis": f"HTTP {status}", "matched": None}
    if status in REJECTION_STATUSES:
        text = " ".join(str(t) for t in (rec.get("error_type"), rec.get("error_message"),
                                         rec.get("error_body_text")) if t)
        m = _NAMES_PARAMETER.search(text)
        if m:
            return {"class": "rejected",
                    "basis": f"HTTP {status}; the error body names the temperature parameter",
                    "matched": m.group(0)}
        m = _NAMES_RANGE.search(text)
        # A range is temperature's only when the body names no other numeric
        # field of the request (max_tokens, top_p, maxOutputTokens, ...): the
        # request differs from production by the temperature field alone, but
        # a range naming another field is that field's.
        others = [f for f in rec.get("numeric_fields") or []
                  if f.lower() != "temperature" and names_field(f, text)]
        if m and not others:
            return {"class": "rejected",
                    "basis": f"HTTP {status}; the error body names a range and no other field",
                    "matched": m.group(0)}
        if m:
            return {"class": "failed",
                    "basis": f"HTTP {status}; the range it names belongs to {others}",
                    "matched": m.group(0)}
        return {"class": "failed",
                "basis": f"HTTP {status}; the error body names neither the temperature "
                         "parameter nor its range", "matched": None}
    return {"class": "failed", "basis": f"HTTP {status}: not a rejection "
                                        "(only a 400 or 422 naming temperature or its range is)",
            "matched": None}


def cmd_run(out: Path, phase: str) -> int:
    key_env = PHASE_KEYS[phase]
    key = os.environ.get(key_env) or ""
    if not key or key == PLACEHOLDER_KEY:
        logger.error("%s is not set", key_env)
        return EXIT_CONFIG
    others = [e for e in PHASE_KEYS.values() if e != key_env and os.environ.get(e)]
    if others:
        logger.error("other providers' keys are set in this step: %s", others)
        return EXIT_CONFIG
    tops = None
    if phase in METHOD_ARMS:
        rng = json.loads((out / "pages" / "range.json").read_text(encoding="utf-8"))
        tops = {phase: float(rng[phase]["top_of_range"])}
    calls = plan_calls(phase, tops)
    x = INPUTS[calls[0]["input"]]()
    refs = {c["arm"]: json.loads((out / "references" / f"{c['arm']}.json").read_text(encoding="utf-8"))
            for c in calls}
    d = out / phase
    clean = False
    try:
        status = _run_calls(d, calls, x, refs, key)
    finally:
        # Runs on every exit, an unhandled exception included, so the
        # always-run upload never sees an unscanned phase directory
        # (H-OPS-111 item 1). An exception still propagates: the step fails.
        clean = scan_phase_output(d, key, key_env)
    return status if clean else EXIT_SECRET


def _run_calls(d: Path, calls: list[dict[str, Any]], x: dict[str, Any],
               refs: dict[str, dict[str, Any]], key: str) -> int:
    rawdir = d / "raw"
    rawdir.mkdir(parents=True, exist_ok=True)
    table = d / "calls.jsonl"
    stopped_arms: dict[str, str] = {}
    status = EXIT_OK
    with table.open("w", encoding="utf-8", newline="\n") as fh:
        for i, call in enumerate(calls):
            if call["arm"] in stopped_arms:
                continue
            block = market_block()
            if block:
                logger.error("stopping before call %d: %s", i, block)
                write_json(d / "stopped.json", {"before_call": i, "reason": block, "at_utc": now_utc()})
                status = EXIT_MARKET
                break
            rec = run_one(call, x, refs[call["arm"]], rawdir, i, secret=key)
            fh.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")
            fh.flush()
            if "check_failed" in rec:
                stopped_arms[call["arm"]] = rec["check_failed"]
                logger.error("%s stopped at call %d: %s", call["arm"], i, rec["check_failed"])
                status = EXIT_ARM_STOPPED
            else:
                logger.info("call %d %s %s: HTTP %s finish %s%s", i, call["arm"], call["condition"],
                            rec["http_status"], rec["finish_reason"],
                            f" n={rec.get('parsed_n')}" if "parsed_n" in rec else "")
    if stopped_arms:
        write_json(d / "arms_stopped.json", stopped_arms)
    return status


def scan_phase_output(d: Path, key: str, key_env: str) -> bool:
    """True when the phase directory holds no trace of the key. Otherwise --
    or when the scan itself fails -- the whole directory is removed and the
    answer is False. Fails closed."""
    if not d.exists():
        return True
    try:
        found = secret_in(d, key)
    except Exception:  # noqa: BLE001 -- an unreadable output is not a clean one
        logger.exception("the scan of %s failed: removing it", d)
        found = True
    if not found:
        return True
    logger.error("the %s value appears in the phase's output: removing it", key_env)
    shutil.rmtree(d)
    return False


def secret_in(d: Path, key: str) -> bool:
    raw = key.encode()
    needles = {raw, base64.b64encode(raw), urllib.parse.quote(key, safe="").encode(),
               urllib.parse.quote_plus(key).encode()}
    return any(n in p.read_bytes() for p in d.rglob("*") if p.is_file() for n in needles)


# ----------------------------------------------------------------- summaries
def entropy_bits(values: list[int]) -> float:
    if not values:
        return float("nan")
    n = len(values)
    counts: dict[int, int] = {}
    for v in values:
        counts[v] = counts.get(v, 0) + 1
    return -sum((c / n) * math.log2(c / n) for c in counts.values())


def permutation_test(low: list[int], high: list[int], n: int = PERMUTATIONS,
                     seed: int = PERMUTATION_SEED) -> dict[str, Any]:
    """One-sided test of entropy(high) - entropy(low) > 0 (method section 3):
    the labels of the valid low and high responses permuted n times with a
    fixed seed. p = (1 + count of permuted statistics >= observed) / (1 + n)."""
    observed = entropy_bits(high) - entropy_bits(low)
    pooled = list(low) + list(high)
    rng = random.Random(seed)
    ge = 0
    for _ in range(n):
        rng.shuffle(pooled)
        stat = entropy_bits(pooled[len(low):]) - entropy_bits(pooled[:len(low)])
        if stat >= observed - 1e-12:
            ge += 1
    return {"observed": observed, "permutations": n, "seed": seed, "count_ge": ge,
            "p": (1 + ge) / (1 + n), "p_formula": "(1 + count_ge) / (1 + permutations)"}


def condition_stats(recs: list[dict[str, Any]]) -> dict[str, Any]:
    vals = [r["parsed_n"] for r in recs if r.get("valid")]
    counts: dict[int, int] = {}
    for v in vals:
        counts[v] = counts.get(v, 0) + 1
    mode = max(sorted(counts), key=lambda k: counts[k]) if counts else None
    reasoning = [r["reasoning_tokens"] for r in recs if r.get("reasoning_tokens") is not None]
    statuses: dict[str, int] = {}
    for r in recs:
        statuses[str(r.get("http_status"))] = statuses.get(str(r.get("http_status")), 0) + 1
    classes = [call_outcome(r)["class"] for r in recs]
    return {"calls": len(recs), "valid": len(vals), "invalid": len(recs) - len(vals),
            "http_status_counts": statuses,
            "rejected": classes.count("rejected"), "failed": classes.count("failed"),
            "entropy_bits": entropy_bits(vals) if vals else None,
            "distinct_values": len(counts), "modal_value": mode,
            "modal_share": counts[mode] / len(vals) if vals else None,
            "median_reasoning_tokens": statistics.median(reasoning) if reasoning else None,
            "values": vals}


def method_decision(stats: dict[str, dict[str, Any]], test: dict[str, Any] | None) -> dict[str, Any]:
    """The method's section 3 rule, applied in its order. Provisional:
    Research recomputes from the per-call table and writes the cell."""
    # Section 3.4 as amended by H-RES-60 section 1 item 6: only a rejection
    # (a 400 or 422 naming temperature or its range) counts; failed calls are
    # invalid and reach the rule through the 20-valid floor below.
    low_err, high_err = stats["low"]["rejected"] > 0, stats["high"]["rejected"] > 0
    if low_err and high_err:
        return {"outcome": "rejected", "rule": "3.4: a rejection at temperature 0 and at the top"}
    if low_err or high_err:
        return {"outcome": "constrained to a range",
                "rule": f"3.4: a rejection at {'0' if low_err else 'the top'} only"}
    short = [c for c in CONDITIONS if stats[c]["valid"] < 20]
    if short or test is None:
        return {"outcome": "inconclusive", "rule": f"3.3: fewer than 20 valid in {short}"}
    hd, hl, hh = (stats[c]["entropy_bits"] for c in CONDITIONS)
    if test["p"] < 0.01 and (hl < hd or hh > hd):
        return {"outcome": "honoured", "rule": "3.1"}
    gap = max(hd, hl, hh) - min(hd, hl, hh)
    if test["p"] >= 0.20 and hd >= 1.0 and gap < 0.5:
        return {"outcome": "ignored", "rule": "3.2", "largest_gap_bits": gap}
    return {"outcome": "inconclusive", "rule": "3.3", "largest_gap_bits": gap}


def read_table(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def summarize_method(phase: str, out: Path) -> dict[str, Any] | None:
    recs = [r for r in read_table(out / phase / "calls.jsonl") if "check_failed" not in r]
    if not recs:
        return None
    by = {c: [r for r in recs if r["condition"] == c] for c in CONDITIONS}
    stats = {c: condition_stats(by[c]) for c in CONDITIONS}
    test = None
    if all(stats[c]["valid"] for c in ("low", "high")):
        test = permutation_test(stats["low"]["values"], stats["high"]["values"])
    oor = [r for r in recs if r["condition"] == "out_of_range"]
    five = None
    if oor:
        o = call_outcome(oor[0])
        five = {"http_status": oor[0].get("http_status"), "error_type": oor[0].get("error_type"),
                "error_message": oor[0].get("error_message"), "outcome": o,
                "reading": {"rejected": "accepted within a validated range",
                            "ok": "accepted without range validation"}.get(
                                o["class"], f"undetermined: a failed call ({o['basis']})")}
    return {"arm": METHOD_ARMS[phase]["model"], "calls": len(recs),
            "complete": len(recs) == 3 * CALLS_PER_CONDITION + 1, "conditions": stats,
            "permutation_test": test, "temperature_5_0": five,
            "provisional_outcome": method_decision(stats, test)}


def summarize_simple(phase: str, out: Path) -> list[dict[str, Any]]:
    return [{**{k: r.get(k) for k in ("index", "arm", "condition", "http_status", "error_type",
                                      "error_message", "finish_reason", "finish_class", "usage",
                                      "model_named", "check_failed", "adapter")},
             "outcome": call_outcome(r)}
            for r in read_table(out / phase / "calls.jsonl")]


def reference_facts(out: Path) -> dict[str, Any]:
    """Per arm, from the references: how the key travels (H-OPS-113 item 1),
    what the body carries as its system message (H-RES-60 section 1 item 3),
    and its numeric fields (H-OPS-116)."""
    d = out / "references"
    facts = {}
    for p in sorted(d.glob("*.json")) if d.exists() else []:
        if p.name == "inputs.json":
            continue
        r = json.loads(p.read_text(encoding="utf-8"))
        body = d / f"{r['arm']}.body.bin"
        facts[r["arm"]] = {"key_headers": r.get("key_headers"),
                           "system_message": r.get("system_message"),
                           # the fields an error's range could belong to (item 6's guard)
                           "numeric_fields": numeric_fields(body.read_bytes())
                           if body.exists() else None}
    return facts


def cmd_summarize(out: Path) -> int:
    summary: dict[str, Any] = {"generated_utc": now_utc(), "environment": environment(),
                               "references": reference_facts(out),
                               "claude": summarize_simple("claude", out),
                               "astra": summarize_simple("astra", out)}
    for phase in METHOD_ARMS:
        summary[phase] = summarize_method(phase, out)
    for phase in PHASE_KEYS:
        for name in ("stopped.json", "arms_stopped.json"):
            p = out / phase / name
            if p.exists():
                summary.setdefault("stops", {})[f"{phase}/{name}"] = json.loads(p.read_text(encoding="utf-8"))
    write_json(out / "summary.json", summary)
    files = sorted(p for p in out.rglob("*") if p.is_file() and p.name != "MANIFEST.json")
    write_json(out / "MANIFEST.json", {
        "generated_utc": now_utc(),
        "files": [{"file": p.relative_to(out).as_posix(), "bytes": p.stat().st_size,
                   "sha256": sha256(p.read_bytes())} for p in files]})
    logger.info("summary and manifest written: %d files", len(files))
    return EXIT_OK


def environment() -> dict[str, Any]:
    from importlib import metadata
    pk = {}
    for name in ("anthropic", "openai", "google-genai", "requests", "urllib3", "httpx", "httpx2",
                 "httpcore", "httpcore2"):
        try:
            pk[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            pk[name] = None
    return {"python": sys.version.split()[0], "packages": pk,
            "github_sha": os.environ.get("GITHUB_SHA"), "run_id": os.environ.get("GITHUB_RUN_ID"),
            "runner_os": os.environ.get("RUNNER_OS"), "runner_name": os.environ.get("RUNNER_NAME")}


# ------------------------------------------------------------------- helpers
def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def write_json(path: Path, obj: Any) -> None:
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
                    encoding="utf-8", newline="\n")


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("command", choices=("references", "pages", "run", "summarize"))
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--phase", choices=tuple(PHASE_KEYS))
    p.add_argument("--grok-top")
    p.add_argument("--argon-top")
    p.add_argument("--grok-page")
    p.add_argument("--argon-page")
    a = p.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    if a.command == "references":
        return cmd_references(a.out)
    if a.command == "pages":
        if not all((a.grok_top, a.argon_top, a.grok_page, a.argon_page)):
            p.error("pages needs --grok-top, --argon-top, --grok-page and --argon-page")
        return cmd_pages(a.out, {"grok": a.grok_top, "argon": a.argon_top},
                         {"grok": a.grok_page, "argon": a.argon_page})
    if a.command == "run":
        if not a.phase:
            p.error("run needs --phase")
        block = market_block()
        if block:
            logger.error("not started: %s", block)
            return EXIT_MARKET
        return cmd_run(a.out, a.phase)
    return cmd_summarize(a.out)


if __name__ == "__main__":
    sys.exit(main())
