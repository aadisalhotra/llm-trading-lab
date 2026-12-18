"""Read-only. Builds the configuration verification record (H-OPS-148 item 1)
from the committed decision logs. Run from the repository root:

    python -I docs/ops/config_verification_2026-12-17/build_record.py [last_cycle_id]

Writes config_verification_record_2026-12-17.md beside this file (LF).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIRST_DATE = "2026-12-07"                       # first session after the 2026-12-06 handover
LAST = sys.argv[1] if len(sys.argv) > 1 else "20261217T203245Z"
LAST_LABEL = "15:30 ET tick of 2026-12-17"
EVENT = "20261215T190323Z"                      # first cycle that returned gemini-4-carbon
NORMAL = {"end_turn", "stop", "STOP"}

ANTH = "`anthropic` 2.3.0; API version `2026-10-21` (the SDK's default `anthropic-version` header); Messages API"
OAI = "`openai` 3.37.0; no dated API version is sent; Chat Completions, path `/v1`"
XAI = "`requests` 2.34.2, no provider SDK; no dated API version is sent; `https://api.x.ai/v1/chat/completions`"
GOO = "`google-genai` 2.33.0; API version `v1beta` (the SDK's default); `generateContent`"
DSK = "`requests` 2.34.2, no provider SDK; no dated API version is sent; `https://api.deepseek.com/v1/chat/completions`"
# key, label, identifier, group, client, reasoning field sent, output cap, what the cap covers
ARMS = [
    ("cb_sonnet", "Claude Sonnet 5.5", "claude-sonnet-5-5", "confirmatory", ANTH,
     "`thinking: adaptive`, `output_config.effort: high`", 20480, "thinking and answer"),
    ("cb_opus", "Claude Opus 5.5", "claude-opus-5-5", "confirmatory", ANTH,
     "`thinking: adaptive`, `output_config.effort: medium`", 20480, "thinking and answer"),
    ("cb_astra", "GPT-6 Astra", "gpt-6-astra", "confirmatory", OAI,
     "`reasoning_effort: medium`", 20480, "reasoning and answer"),
    ("cb_grok", "Grok 4.7", "grok-4.7", "confirmatory", XAI,
     "`reasoning_effort: high`", 16384, "the answer only"),
    ("cb_argon", "Gemini 4 Argon", "gemini-4-argon", "confirmatory", GOO,
     "`thinking_level: MEDIUM`", 20480, "thinking and answer"),
    ("claude", "Claude Sonnet 4.6", "claude-sonnet-4-6", "snapshot", ANTH, "none", 16384, "the answer"),
    ("claude_opus", "Claude Opus 4.6", "claude-opus-4-6", "snapshot", ANTH, "none", 16384, "the answer"),
    ("gpt", "GPT-5.4", "gpt-5.4-2026-03-05", "snapshot", OAI, "none", 16384, "reasoning and answer"),
    ("gemini", "Gemini 3.1 Pro", "gemini-3.1-pro-preview", "snapshot", GOO, "none", 16384,
     "thinking and answer"),
    ("grok", "Grok 4.20 Reasoning", "grok-4.20-0309-reasoning", "snapshot", XAI, "none", 16384, None),
    ("deepseek", "DeepSeek v4-pro", "deepseek-v4-pro", "exploratory", DSK,
     "`reasoning_effort: high`, `thinking: enabled`", 16384, "reasoning and answer"),
]


def load(key):
    path = ROOT / "data" / "trades" / f"{key}_2026-12.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    rows = [r for r in rows if r["date"] >= FIRST_DATE and r["cycle_id"] <= LAST]
    assert len({r["cycle_id"] for r in rows}) == len(rows), key
    return rows


def legs(rows):
    """(leg, named, finish, thoughts) for every call that was made. A row refused on
    the screening leg made no decision call; its decision fields copy the screening's."""
    for r in rows:
        refused = r["identity_leg"] == "screening"
        yield ("screening", r["screening_model_version_raw"] or r["screening_model_returned"],
               r["screening_finish_reason"], r["screening_thoughts_tokens"])
        if not refused:
            raw = r["model_version_raw"] if r["provider"] == "google" else r["model_id_returned"]
            yield ("decision", raw, r["api_finish_reason"], r["thoughts_tokens"])


def counts(calls, leg):
    t = [c[3] for c in calls if c[0] == leg and c[1] is not None]
    pos = [v for v in t if v]
    return dict(n=len(t), pos=len(pos), zero=sum(v == 0 for v in t), none=sum(v is None for v in t),
                lo=min(pos, default=0), hi=max(pos, default=0))


def describe(c):
    if c["none"] == c["n"]:
        return f"no count reported on {c['n']} of {c['n']}"
    s = f"above zero on {c['pos']} of {c['n']}"
    if c["pos"]:
        s += f" ({c['lo']:,})" if c["lo"] == c["hi"] else f" ({c['lo']:,} to {c['hi']:,})"
    if c["zero"]:
        s += f", reported as 0 on {c['zero']}"
    if c["none"]:
        s += f", field absent on {c['none']}"
    return s


out, summary, cells, request = [], [], [], []
data = {}
for key, label, ident, group, client, field, cap, covers in ARMS:
    rows = load(key)
    assert all(r["model_id_configured"] == ident for r in rows), key
    n, ok = len(rows), sum(r["api_success"] for r in rows)
    calls = list(legs(rows))
    answered = [c for c in calls if c[1] is not None]
    match = sum(c[1] == ident for c in answered)
    stops = [c for c in answered if c[2] not in NORMAL]
    assert not stops, (key, stops)
    dec, scr = counts(calls, "decision"), counts(calls, "screening")
    data[key] = (rows, calls)
    sessions = len({r["date"] for r in rows})
    verdict = "PASS" if ok / n >= 0.80 else "BELOW 0.80"
    ident_s = f"{match} of {len(answered)}" + ("" if match == len(answered) else " — FAILED")
    summary.append(f"| {label} | `{ident}` | {n} ({sessions}) | {ok} of {n} = {ok/n:.3f} {verdict} | {ident_s} "
                   f"| Decision: {describe(dec)}. Screening: {describe(scr)} | {len(stops)} of {len(answered)} | {client} |")
    request.append(f"| {label} | {field} | {cap:,} tokens"
                   + (f" ({covers})" if covers else "") + " | none |")
    if key != "cb_argon":
        cells.append(f"- **{label}.** Verified on {n} production records, {sessions} sessions, 2026-12-07 through the "
                     f"{LAST_LABEL}. (1) Completeness {ok/n:.3f} ({ok} of {n}). (2) The response named `{ident}` on "
                     f"{match} of {len(answered)} calls. (3) Reasoning tokens: decision calls, {describe(dec)}; "
                     f"screening calls, {describe(scr)}. (4) Budget stops: {len(stops)} of {len(answered)} calls.")

# --- Argon, split at the provider's routing event
rows, calls = data["cb_argon"]
pre = [r for r in rows if r["cycle_id"] < EVENT]
post = [r for r in rows if r["cycle_id"] >= EVENT]
preok = sum(r["api_success"] for r in pre)
assert not any(r["api_success"] for r in post)
assert all(r["api_error_class"] == "IDENTITY_MISMATCH" for r in post)
fails = [r for r in pre if not r["api_success"]]
precalls = list(legs(pre))
pa = [c for c in precalls if c[1] is not None]
pm = sum(c[1] == "gemini-4-argon" for c in pa)
assert pm == len(pa)
residual = {"absent_zero": 0, "absent_other": 0, "count_equal": 0, "count_other": 0}
for r in pre:
    for p in ("", "screening_"):
        if r[p + "total_token_count"] is None:
            continue
        gap = r[p + "total_token_count"] - r[p + "prompt_token_count"] - (r[p + "candidates_token_count"] or 0)
        t = r[p + "thoughts_tokens"]
        residual[("absent_zero" if gap == 0 else "absent_other") if t is None
                 else ("count_equal" if gap == t else "count_other")] += 1
assert residual["absent_other"] == residual["count_other"] == 0
answered = [c for c in calls if c[1] is not None]
match = sum(c[1] == "gemini-4-argon" for c in answered)
d, s = counts(precalls, "decision"), counts(precalls, "screening")
n, ok = len(rows), sum(r["api_success"] for r in rows)
cells.insert(4, f"- **Gemini 4 Argon.** Items 1 and 2 are not met. {n} production records, "
             f"{len({r['date'] for r in rows})} sessions, 2026-12-07 through the {LAST_LABEL}. (1) Completeness "
             f"{ok/n:.3f} ({ok} of {n}), below 0.80; {preok/len(pre):.3f} ({preok} of {len(pre)}) through the 13:30 ET tick "
             f"of 2026-12-15, and 0 of {len(post)} from the 14:00 ET tick. (2) Failed from 14:00 ET on 2026-12-15, when the "
             f"provider routed the identifier to `gemini-4-carbon`: the response named `gemini-4-argon` on {pm} of {len(pa)} "
             f"calls before that tick, and on {match} of {len(answered)} over the whole window. Every record from that tick is an "
             f"`IDENTITY_MISMATCH`, and the arm abstained. (3) Reasoning tokens before the event: decision calls, {describe(d)}; "
             f"screening calls, {describe(s)}. Where the field is absent, total minus prompt minus answer tokens is 0 on "
             f"{residual['absent_zero']} of {residual['absent_zero']} calls. (4) Budget stops: 0 of {len(answered)} calls.")

out.append(f"""# Configuration verification record, 2026-12-17 (H-OPS-148 item 1)

- **As of:** the {LAST_LABEL} (cycle `{LAST}`, commit `6e1686cb8bd818d2654cc35c2e3b48c144b6fb0a`), the last decision tick of the session. The end-of-day pass makes no model call, so no figure here changes after it.
- **Window:** from 2026-12-07 09:30 ET, for all eleven rows. For the five confirmatory arms it is their first validated session. For the snapshots and DeepSeek it is the first session after the handover of 2026-12-06. The shakedown of 2026-12-01 to 12-04 is not included.
- **Denominator:** 9 sessions of 13 ticks, 117 records per arm. No tick was missed. Each record has a screening call and a decision call, 234 in all.
- **Source:** `data/trades/<arm>_2026-12.jsonl`. Built by `build_record.py` in this folder; nothing was typed by hand from the logs.

## 1. The record, one row per arm

| Model | Identifier | Records (sessions) | (1) Completeness, gate 0.80 | (2) Calls whose response named the identifier | (3) Reasoning tokens | (4) Budget stops | Client library and API version on the lock |
|---|---|--:|---|---|---|--:|---|""")
out += summary
out.append("""
**How each column is counted**

1. Completeness is the registered definition: `api_success` over records.
2. Both calls of each record are counted, on the name the provider returned and never on the configured identifier. Calls that returned no name are left out: one, Argon's 503 below.
3. Counts are as the provider reported them. "Reported as 0" and "field absent" are different and are kept apart. Anthropic reports no count for the two 4.6 models.
4. A budget stop is a finish reason of `max_tokens`, `length` or `MAX_TOKENS`. Every call that returned a response ended on `end_turn`, `stop` or `STOP`.

## 2. Cell text, one entry per arm
""")
out += cells
out.append(f"""
## 3. What Research should check before pasting

1. **Argon fails completeness as well as identity** over the whole window: {ok} of {n}. Of its {n-ok} failed records, {len(post)} are the identity mismatches from 2026-12-15 14:00 ET, and one is a provider error (`503 UNAVAILABLE`, cycle `{fails[0]['cycle_id']}`).
2. **Reasoning is on, but several calls report 0 reasoning tokens.** `cohort_refresh_ruling.md` §7 item 3 asks that reasoning tokens be "present on those records, where the provider reports a count". A count is present on every record of Sonnet 5.5, Opus 5.5 and Astra, but it is 0 on many of them, and on every Sonnet 5.5 screening call. Whether a reported 0 meets item 3 is Research's reading to make.
3. **Numbering.** H-OPS-148 numbers the items completeness, identity, reasoning, budget. §7 of `cohort_refresh_ruling.md` has the request fields as its item 1. They are in section 4 below, so both lists are covered.

## 4. Request fields, read from the adapters

Read at `6e1686cb8`. `src/adapters/` last changed on 2026-12-05 (`ecdc67ed7`), before the window opened, and `requirements.txt` did not change in the window, so one configuration governs every record above.

| Model | Reasoning field sent | Output cap sent | Sampling parameter sent |
|---|---|---|---|""")
out += request
out.append("""
All arms: 300-second timeout per call, cut to the time left before the tick deadline of 810 seconds; no client retries. Grok 4.20's adapter does not state whether its reasoning counts against the cap, so the table leaves that blank. The library versions are the pins in `requirements.txt`. The two API versions (`2026-10-21`, `v1beta`) are the defaults read from those installed package versions; the adapters set neither.
""")
text = "\n".join(out)
(HERE / "config_verification_record_2026-12-17.md").write_bytes(text.encode("utf-8"))
print(text)
