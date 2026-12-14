"""Regenerate only the v1.json fields the corrected prose changes (hub Part 2; splice §5 item 2).

Fields: experiment.models[deepseek].display_name (:27); RQ3.operationalization (:94);
RQ6.parameters K/M (:173); RQ6.per_model_api_configuration (:175 on);
methodological_commitments.locked_definitions.closed_trade (:231).

Surgical text replacement (each anchor exactly once), never json.load -> dumps.
Proofs before the write: (1) reparse; (2) deep-equal outside the edited fields, by
restoring each edited field to its original value and comparing whole parses;
(3) every line outside the edited ones is byte-identical. CRLF preserved.
"""
import copy
import json
import sys

PATH = sys.argv[1] + "/data/pre_registration/v1.json"
NL = "\r\n"

# Canonical table, regenerated from docs/PRE_REGISTRATION.md (RQ6 entry) as committed in 33a6b4a7a.
GROK_EFFORT = ("Not established from primary sources: xAI documents reasoning_effort for Grok 4.5-4.7 "
               "only, and the default for grok-4.20-0309-reasoning is undocumented. The pipeline sends "
               "none; reasoning tokens are present on every successful November record (151 of 151 "
               "through 2026-11-17), so reasoning is on at an undocumented provider-default level.")
NEW_CONFIG = {
    "note": ("Regenerated from the canonical Per-Model API Configuration table in the RQ6 entry of "
             "docs/PRE_REGISTRATION.md. Pin class: D = dated immutable snapshot id; C = the provider's "
             "canonical undated id, the most specific callable identifier, with no dated snapshot id "
             "confirmed beneath it; P = preview alias. All six identifiers are the ids sent and echoed "
             "on every November record (ledger cohort_as_run_2026_10_26). Cells in the four "
             "configuration columns are filled by the per-model API-configuration verification (a hard "
             "pre-deposit dependency of RQ6); DeepSeek's row is verified."),
    "columns": ["model", "provider", "pinned_identifier_class", "thinking_reasoning_mode",
                "reasoning_effort_provider_standard", "temperature_behavior", "temperature_value_used"],
    "rows": [
        ["Claude Sonnet 4.6", "Anthropic", "claude-sonnet-4-6 (C)", "[VERIFY]", "[VERIFY]", "[VERIFY]", "[VERIFY]"],
        ["Claude Opus 4.6", "Anthropic", "claude-opus-4-6 (C)", "[VERIFY]", "[VERIFY]", "[VERIFY]", "[VERIFY]"],
        ["GPT-5.4", "OpenAI", "gpt-5.4-2026-03-05 (D; config/settings.json models.gpt.model)", "[VERIFY]", "[VERIFY]", "[VERIFY]", "[VERIFY]"],
        ["Gemini 3.1 Pro", "Google", "gemini-3.1-pro-preview (P)", "[VERIFY]", "[VERIFY]", "[VERIFY]", "[VERIFY]"],
        ["Grok 4.20 Reasoning", "xAI", "grok-4.20-0309-reasoning (D; config/settings.json models.grok.model)", "[VERIFY]", GROK_EFFORT, "[VERIFY]", "[VERIFY]"],
        ["DeepSeek v4-pro", "DeepSeek", "deepseek-v4-pro (C)", "Enabled", "high", "Silently ignored (inoperative in thinking mode)", "n/a (inoperative)"],
    ],
}
RQ3_OP_OLD = "A position is closed ONLY on full exit (residual shares < 0.01);"
RQ3_OP_NEW = ("A position is closed ONLY on full exit (residual notional < $1.00 at that fill's price; the "
              "behavioural-position floor, docs/registrations/ghost_position_ruling.md section 5; Phase A "
              "pilot figures published before that ruling's output-version recomputation used a 0.01-share "
              "constant);")
CT_OLD = "Closed only on full exit (residual shares < 0.01)."
CT_NEW = ("Closed only on full exit (residual notional < $1.00 at the closing fill's price; "
          "docs/registrations/ghost_position_ruling.md section 5).")


def dumps_inline(v):
    return json.dumps(v, ensure_ascii=False)


def main():
    raw = open(PATH, "rb").read()
    text = raw.decode("utf-8")
    original = json.loads(text)

    # Locate the config block exactly as it stands.
    start = text.index('      "per_model_api_configuration": {')
    end = text.index("      }" + NL + "    }" + NL + "  ]," + NL + '  "methodological_commitments"', start)
    old_block = text[start:end + len("      }")]
    new_block = ('      "per_model_api_configuration": {' + NL
                 + '        "note": ' + dumps_inline(NEW_CONFIG["note"]) + "," + NL
                 + '        "columns": ' + dumps_inline(NEW_CONFIG["columns"]) + "," + NL
                 + '        "rows": [' + NL
                 + ("," + NL).join("          " + dumps_inline(r) for r in NEW_CONFIG["rows"]) + NL
                 + "        ]" + NL
                 + "      }")

    edits = [
        ('{"key": "deepseek", "display_name": "DeepSeek Reasoner",',
         '{"key": "deepseek", "display_name": "DeepSeek v4-pro",'),
        (RQ3_OP_OLD, RQ3_OP_NEW),
        ('"parameters": { "K": null, "M": null, "B": 10000 },',
         '"parameters": { "K": 10, "M": 30, "B": 10000 },'),
        (old_block, new_block),
        (CT_OLD, CT_NEW),
    ]
    new = text
    for old, rep in edits:
        assert text.count(old) == 1 and new.count(old) == 1, f"anchor not unique: {old[:60]!r}"
        new = new.replace(old, rep, 1)

    # Proof 1: reparse.
    parsed = json.loads(new)
    # Proof 2: deep-equal outside the edited fields.
    restored = copy.deepcopy(parsed)
    m = next(x for x in restored["experiment"]["models"] if x["key"] == "deepseek")
    m["display_name"] = "DeepSeek Reasoner"
    rqs = {r["id"]: r for r in restored["research_questions"]}
    rqs["RQ3"]["operationalization"] = rqs["RQ3"]["operationalization"].replace(RQ3_OP_NEW, RQ3_OP_OLD)
    rqs["RQ6"]["parameters"]["K"] = None
    rqs["RQ6"]["parameters"]["M"] = None
    orig_rqs = {r["id"]: r for r in original["research_questions"]}
    rqs["RQ6"]["per_model_api_configuration"] = orig_rqs["RQ6"]["per_model_api_configuration"]
    restored["methodological_commitments"]["locked_definitions"]["closed_trade"] = CT_OLD + \
        original["methodological_commitments"]["locked_definitions"]["closed_trade"][len(CT_OLD):]
    assert restored == original, "structure changed outside the edited fields"
    # Proof 3: lines outside the edits are byte-identical (prefix up to the first edit, suffix after the last).
    first = min(text.index(o) for o, _ in edits)
    assert new[:first] == text[:first]
    last_old = text.index(CT_OLD) + len(CT_OLD)
    tail = text[last_old:]
    assert new.endswith(tail)
    assert "\n" not in new.replace(NL, ""), "bare LF introduced"

    open(PATH, "wb").write(new.encode("utf-8"))
    print("v1.json rewritten:", len(raw), "->", len(new.encode("utf-8")), "bytes")
    print("K, M =", parsed["research_questions"][5]["parameters"])


main()
