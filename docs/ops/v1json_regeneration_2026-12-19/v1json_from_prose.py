"""Patch data/pre_registration/v1.json from the final docs/PRE_REGISTRATION.md.

Specification: docs/ops/research_rulings/v1_json_values_ruling_2026-12-16.md (e59c1811...).
H-RES-115 (h_res_115_v1_json_field_check_2026-12-19.md, 3ddea372...) settles status, the paper
capital, the identity_event pointer, the Reasoning definition and section 3.12's reference.
Prose values are read from the prose by anchor, never retyped here; the only values written in
this file are the literals the ruling itself fixes (section 1's table, 1.1's model table, 2(f)).
Markdown emphasis, code marks, links and list markers are stripped; the wording is unchanged.

Run from the repository root:  python -I <this file> [--write]
Without --write it checks and prints only. It stops on any hash, anchor or proof failure.
Outputs with --write: v1.json and field_check.md beside this file. The base is v1.json before this
patch (925a2741...), so to reproduce it, restore that file first: git show eb6e3edbc:data/pre_registration/v1.json
"""
import hashlib, json, re, sys
from json.decoder import scanstring
from pathlib import Path

V1, PRE = Path("data/pre_registration/v1.json"), Path("docs/PRE_REGISTRATION.md")
RULING = Path("docs/ops/research_rulings/v1_json_values_ruling_2026-12-16.md")
EXPECT = {V1: "925a27411a1e4e275524aa54556627d4b8a94be63baf8c09a1127418f2c26520",
          PRE: "4b6f027fa5d8d405ed34224dee0e2728872b8b9ecb7f89b4c750b36d70fb40b5",
          RULING: "e59c181164bc0d1ca496dc408d501e31a02b9a8cb6dbfeb8bf658dc828c19e88"}

def lf(path):
    b = path.read_bytes().replace(b"\r\n", b"\n")
    got = hashlib.sha256(b).hexdigest()
    if got != EXPECT[path]: sys.exit(f"STOP {path}: {got}")
    return b.decode("utf-8")

old_text, pre, _ = lf(V1), lf(PRE), lf(RULING)
lines = pre.split("\n")

def plain(s):
    s = re.sub(r"\[([^\]]+)\]\((?:[^)]+)\)", r"\1", s)          # links
    s = s.replace("`", "").replace("**", "")
    s = re.sub(r"(?<![\w\\*])\*(?=\S)([^*\n]+?)(?<=\S)\*(?![\w*])", r"\1", s)   # single-asterisk emphasis
    return re.sub(r"\s+", " ", s.replace("\\*", "*")).strip()

def one(pattern, text=pre, flags=re.S):
    m = re.findall(pattern, text, flags)
    if len(m) != 1: sys.exit(f"STOP anchor matched {len(m)} times: {pattern[:70]}")
    return m[0]

def section(head, level):
    return one(rf"(?m)^{re.escape(level)} {re.escape(head)}[^\n]*\n(.*?)(?=^#{{1,{len(level)}}} |\Z)", flags=re.S | re.M)

def table(text, nth=0):
    rows = [[plain(c) for c in l.strip()[1:-1].split(" | ")] for l in text.split("\n") if l.startswith("|")]
    starts = [i for i, r in enumerate(rows) if i and set("".join(r)) <= set("-|")]
    i = starts[nth]; end = starts[nth+1]-1 if nth+1 < len(starts) else len(rows)
    head, body = rows[i-1], rows[i+1:end]
    if any(len(r) != len(head) for r in body): sys.exit("STOP ragged table")
    return head, body

rq1, rq5, rq6 = (section(h, "###") for h in ("RQ1 —", "RQ5 —", "RQ6 —"))
s1, s33 = section("1. Experiment overview", "##"), section("3.3 ", "###")
s37, s38, s39, s310 = (section(h, "###") for h in ("3.7 ", "3.8 ", "3.9 ", "3.10 "))

# --- values from the prose
op1 = one(r"- \*\*Operationalization\.\*\* (.*?)(?=\n- \*\*Metric definition)", rq1)
op1 = plain(re.sub(r"\n\s+- ", " ", op1))
dep5 = plain(one(r"- \*Dependent variable — [^*]*\* ([^\n]*)", rq5))
pool = plain(one(r"(The eligible pool is the decision points,.*?_ruling\.md`\)\.)", rq6))
metric6 = plain(one(r"- \*\*Metric\.\*\* (Per context c:.*?over the M contexts\.)", rq6))
note6 = plain(one(r"\n(Pin class: D = [^\n]*)", rq6))
head6, rows6a = table(rq6, 0); head6b, rows6b = table(rq6, 1)
assert head6 == head6b and len(rows6a) == 6 and len(rows6b) == 5
asrun = one(r"\*\*Phase A configuration, as run\.\*\*(.*?)(?=\n\*\*Gemini snapshot)", s39)
headA, rowsA = table(asrun); assert len(rowsA) == 6
defs = {r[0]: r[1] for r in table(s37)[1]}
prov = one(r"^\n?(Decisions, executions, and EOD snapshots .*)", s38.strip())
immut, freeze = re.fullmatch(r"(.*) (This pre-registration and the dataset .*)", plain(prov)).groups()
trials = plain(one(r"(The number of trials is the number of model books.*?is not an additional trial\.)", s33))
n_trials = int(re.search(r"5 \+ 1 \+ 1 = (\d+)", trials).group(1))
expo = {r[0]: r for r in table(s310, 0)[1]}["gemini-4-argon"]
log = table(section("5. Amendment log", "##"))[1]

risk = one(r"### Portfolio and risk rules\n(.*?)(?=\n### Phases)", s1)
B = dict(re.findall(r"- \*\*([^*]+)\.\*\* ([^\n]*)", risk)); SRC = "docs/PRE_REGISTRATION.md section 1, Portfolio and risk rules, "
def rule(name, bullet, pat, conv=float, unit=None, group=1):
    """One rule: its sentence verbatim, and the value parsed out of that sentence."""
    sents = re.split(r"(?<=[.;]) (?=[A-Za-z])", plain(B[bullet])); hit = [s for s in sents if re.search(pat, s)]
    if len(hit) != 1: sys.exit(f"STOP rule {name}: {len(hit)} sentences")
    v = re.search(pat, hit[0]).group(group) if conv else True
    out = {"rule": name, "value": conv(v) if conv else v}
    if unit: out["unit"] = unit
    return {**out, "text": hit[0], "source": SRC + bullet}
pct = lambda s: round(int(s) / 100, 4)
rules = [
    rule("max_positions", "Positions and trades", r"At most (\d+) positions", int, "positions"),
    rule("max_position_weight", "Positions and trades", r"at most (\d+)% of the book's value in one name", pct, "fraction of book value"),
    rule("max_trades_per_day", "Positions and trades", r"at most (\d+) trades per book per day", int, "trades per book per day"),
    rule("no_options", "Positions and trades", r"No options", None),
    rule("long_position_stop", "Position stops", r"A long position is closed at a (\d+)% loss", pct, "fractional loss"),
    rule("short_position_stop_phase_a", "Position stops", r"a short position was closed at a (\d+)% loss", pct, "fractional loss"),
    rule("stop_sweep_every_cycle", "Position stops", r"The stop sweep runs on every cycle", None),
    rule("long_only_cash_account", "Account", r"long-only in a cash account", None),
    {"rule": "drawdown_halt", "value": pct(re.search(r"at or below (\d+)% of its running peak", plain(B["Drawdown halt"])).group(1)),
     "unit": "fraction of the book's running peak of total value", "administrative_class": one(r"registered administrative class `(\w+)`", B["Drawdown halt"]),
     "text": plain(B["Drawdown halt"]), "source": SRC + "Drawdown halt"}]
assert set(B) == {"Positions and trades", "Position stops", "Account", "Drawdown halt"}

news = one(r"(\*\*News coverage\.\*\* .*?)(?=\n\n### Portfolio)", s1)
cut = plain(one(r"\n\(1\) ([^\n]*)", news)); brk = plain(one(r"\n\(2\) ([^\n]*)", news))
names = re.search(r"pass the limit: ([A-Z, ]+)\.", cut).group(1).split(", ")
assert len(names) == int(re.search(r"The (\d+) names after", cut).group(1)) == 19
newsblock = {"request_cutoff": int(re.search(r"after the (\d+)th", cut).group(1)), "cutoff": cut, "names_after_cutoff": names, "brk_b": brk,
             "no_news_presentation": plain(one(r"(\*\*A name for which no news was fetched .*?fetched\.\*\*)", news)),
             "source": "docs/PRE_REGISTRATION.md section 1, News coverage"}
status = plain(one(r"(?m)^\*\*Status:\*\* ([^\n]+)$", pre.split("\n## ", 1)[0], re.M))
phase = {r[0]: r for r in table(one(r"### Phases\n(.*)", s1))[1]}
capital = phase["A — Paper"][table(one(r"### Phases\n(.*)", s1))[0].index("Capital")]
POINTER, RESOLVED = "(Identity event, below)", "(pre-registration §3.10, Identity event)"
assert expo[3].count(POINTER) == 1 and one(r"\n(\*\*Identity event, `gemini-4-argon`\.\*\*)", s310)
refs = [f"docs/PRE_REGISTRATION.md section {plain(one(rf'(?m)^### ({n} [^\n]*)', flags=re.M))}" for n in (r"3\.9", r"3\.10", r"3\.11", r"3\.12")]

# --- literals the ruling fixes
M = [l.split("|")[1:-1] for l in lf(RULING).split("\n") if re.match(r"\| (cb_|claude|gpt|grok|gemini|deepseek)", l)]
cfg = json.loads(Path("config/settings.json").read_text(encoding="utf-8"))["models"]; models = []
for r in M:
    k, disp, prov_, ident, role, fb = (c.strip() for c in r)
    if (cfg[k]["model"], cfg[k]["provider"]) != (ident, prov_): sys.exit(f"STOP settings.json differs on {k}")
    e = {"key": k, "display_name": disp, "provider": prov_, "identifier": ident, "role": role}
    if fb != "—": e["fallback_for"] = fb
    if k == "cb_argon": e["identity_event"] = expo[3].replace(POINTER, RESOLVED)
    models.append(e)
assert len(models) == 11 and set(cfg) >= {m["key"] for m in models}
T1 = {}
for l in lf(RULING).split("\n"):
    m = re.match(r"\| `([\w.\[\]]+)` \| (.*) \|$", l)
    if m: T1[m.group(1)] = m.group(2)
assert len(T1) == 6, T1

J = json.loads(old_text); R, C = "research_questions", "methodological_commitments"
rq4 = J[R][3]["decision_rule"]; tail4 = " Cross-regime loadings require the backtest harness."; assert rq4.endswith(tail4)
alt4 = J[R][3]["hypothesis"]["alternative"]; assert alt4.count("quality") == 1
SET = [  # (path, value, source)
    ((("title",)), "Pre-Registration — Autonomous LLM Trading Lab", "ruling 2(f); prose line 1"),
    (("planned_osf_deposit",), T1["planned_osf_deposit"], "ruling 1; prose header"),
    (("status",), status, "H-RES-115 2.1; prose header, Status"),
    (("experiment", "models"), models, "ruling 1.1; config/settings.json; identity_event: 3.10 exposure table, gemini-4-argon row"),
    (("experiment", "benchmark"), T1["experiment.benchmark"], "ruling 1"),
    (("phases", "paper", "window"), T1["phases.paper.window"], "ruling 1"),
    (("phases", "paper", "capital_usd"), capital, "H-RES-115 2.2; section 1, Phases, Phase A's Capital cell"),
    (("phases", "live", "window"), T1["phases.live.window"], "ruling 1"),
    ((R, 0, "operationalization"), op1, "RQ1, Operationalization"),
    ((R, 3, "hypothesis", "alternative"), alt4.replace("quality", "profitability"), "ruling 2(d); RQ4 H1"),
    ((R, 3, "decision_rule"), rq4[:-len(tail4)], "ruling 2, B69: the sentence already stands in data_window_required"),
    ((R, 4, "status"), one(r"- \*\*Status:\*\* (\w+)", rq5), "ruling 2(a); RQ5 Status"),
    ((R, 4, "headline_test", "dependent_variable_definition"), dep5, "RQ5, Dependent variable"),
    ((R, 4, "phase_a_pilot_window", "scope"), T1[R + "[4].phase_a_pilot_window.scope"], "ruling 1"),
    ((R, 4, "data_window_required"), T1[R + "[4].data_window_required"], "ruling 1"),
    ((R, 5, "metric_primary"), metric6, "ruling 2(c); RQ6, Metric"),
    ((R, 5, "per_model_api_configuration", "note"), note6, "RQ6, pin-class paragraph"),
    ((R, 5, "per_model_api_configuration", "columns"), head6, "RQ6 table header"),
    ((R, 5, "per_model_api_configuration", "rows"), rows6a + rows6b, "RQ6 tables: confirmatory and exploratory, then fallbacks"),
    ((C, "sharpe_reporting", "n_trials"), n_trials, "3.3"),
    ((C, "sharpe_reporting", "n_trials_note"), trials, "3.3"),
    ((C, "locked_definitions", "decision_unit"), defs["Decision unit (RQ1, RQ6)"], "3.7"),
    ((C, "locked_definitions", "identical_information_set"), defs["Identical information set (RQ1)"], "3.7"),
    ((C, "data_provenance", "logs"), [x for x in J[C]["data_provenance"]["logs"] if "determinism" not in x], "ruling 2(e); 3.8"),
    ((C, "data_provenance", "immutability"), immut, "3.8, all but its last sentence"),
    ((C, "data_provenance", "freeze"), freeze, "3.8, last sentence"),
    (("amendments",), [dict(zip(("date", "change", "rationale"), r)) for r in log], "5, every dated row"),
]
ADD = [  # (path, insert after sibling, value, source)
    (("experiment", "portfolio_rules"), "identical_input_guarantee", rules, "ruling 1.4.1; section 1, Portfolio and risk rules"),
    (("experiment", "news_coverage"), "portfolio_rules", newsblock, "ruling 1.4.2; section 1, News coverage"),
    ((R, 5, "parameters", "eligible_pool"), "B", pool, "ruling 1.4.3; RQ6, Parameters"),
    ((R, 5, "per_model_api_configuration_phase_a_as_run"), "per_model_api_configuration", {"columns": headA, "rows": rowsA}, "ruling 1.2.3; 3.9, Phase A configuration, as run"),
    ((C, "locked_definitions", "reasoning"), "identical_information_set", defs["Reasoning (all RQs)"], "H-RES-115 3.4; 3.7"),
    (("disclosures_ref",), "amendments", refs, "ruling 1.4.4; H-RES-115 3.4 (3.12)"),
]
ADD[3] = ((R, 5, "per_model_api_configuration_phase_a_as_run"),) + ADD[3][1:]

# --- surgical replacement on the original text
def spans(t):
    out, ws = {}, re.compile(r"[ \t\r\n]*")
    def val(i, p):
        i = ws.match(t, i).end(); s = i
        if t[i] == '"': _, i = scanstring(t, i + 1, True)
        elif t[i] in "{[":
            obj, i, n = t[i] == "{", i + 1, 0
            while True:
                i = ws.match(t, i).end()
                if t[i] in "}]": i += 1; break
                if t[i] == ",": i += 1; continue
                if obj: k, i = scanstring(t, i + 1, True); i = t.index(":", i) + 1
                else: k = n; n += 1
                i = val(i, p + (k,))
        else: i = re.compile(r"[^,\]\}\s]+").match(t, i).end()
        out[p] = (s, i); return i
    val(0, ()); return out

D = lambda o: json.dumps(o, ensure_ascii=False)
def fmt(v, pad):
    """The file's own style: scalars inline; a list of rows or of small objects one per line."""
    if isinstance(v, list) and v and isinstance(v[0], (list, dict)):
        if isinstance(v[0], dict) and "change" in v[0]:
            return "[\n" + ",\n".join(f"{pad}  {{\n" + ",\n".join(f"{pad}    {D(k)}: {D(x)}" for k, x in e.items()) + f"\n{pad}  }}" for e in v) + f"\n{pad}]"
        return "[\n" + ",\n".join(f"{pad}  {D(e)}" for e in v) + f"\n{pad}]"
    if isinstance(v, dict):
        return "{\n" + ",\n".join(f"{pad}  {D(k)}: {fmt(x, pad + '  ')}" for k, x in v.items()) + f"\n{pad}}}"
    return D(v)

sp, edits = spans(old_text), []
indent = lambda i: re.match(r" *", old_text[old_text.rfind("\n", 0, i) + 1:]).group()
for p, v, _s in SET: a, b = sp[p]; edits.append((a, b, fmt(v, indent(a))))
tails = {}
for p, after, v, _s in ADD:
    sib = p[:-1] + (after,)
    pos, pad, inline = tails.get(sib) or (sp[sib][1], indent(sp[sib][0]), old_text[sp[p[:-1]][0]:sp[p[:-1]][1]].count("\n") == 0)
    edits.append((pos, pos, (", " if inline else ",\n" + pad) + f"{D(p[-1])}: {fmt(v, pad)}")); tails[p] = (pos, pad, inline)
order = sorted(range(len(edits)), key=lambda i: (edits[i][0], edits[i][1], i))
new, at, kept = [], 0, []
for i in order:
    a, b, s = edits[i]; assert a >= at; new += [old_text[at:a], s]; kept.append(old_text[at:a]); at = b
new.append(old_text[at:]); kept.append(old_text[at:]); text = "".join(new)

# --- proofs
def put(o, p, v):
    for k in p[:-1]: o = o[k]
    o[p[-1]] = v
def drop(o, p):
    for k in p[:-1]: o = o[k]
    return o.pop(p[-1])
N = json.loads(text); W = json.loads(old_text); X = json.loads(text)
for p, v, _s in SET: put(W, p, v)
for p, _a, v, _s in ADD: assert drop(X, p) == v
assert X == W, "deep-equal outside the named fields"
i = 0
for piece in kept: i = text.index(piece, i) + len(piece)
assert "[VERIFY" not in text and "\r" not in text and text.endswith("}\n")
assert all(n not in text for n in ("determinism/*", "2026-12-01 onward"))

get = lambda o, p: get(o[p[0]], p[1:]) if p else o
name = lambda p: "".join(f"[{k}]" if isinstance(k, int) else f".{k}" for k in p).lstrip(".")
sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
cell = lambda v: (v if isinstance(v, str) else D(v)).replace("|", "\\|").replace("\n", " ")
doc = ["# v1.json field check", "", f"- **Patched file:** `{V1.as_posix()}`, sha256 `{sha}`, {len(text.encode('utf-8'))} B (LF).",
       f"- **Base:** sha256 `{EXPECT[V1]}`. **Prose:** `{PRE.as_posix()}`, sha256 `{EXPECT[PRE]}`.",
       f"- **Specification:** `{RULING.as_posix()}`, sha256 `{EXPECT[RULING]}`.",
       f"- {len(SET)} fields replaced, {len(ADD)} added. Every other field is unchanged (deep-equal).",
       f"- **Resolved cross-reference, not a change of wording:** in `experiment.models[4].identity_event`, the prose's \"{POINTER}\" reads \"{RESOLVED}\" (H-RES-115, 3.1), as links are stripped elsewhere.", "", "## Replaced", "",
       "| Field | Was | Is | Source |", "|---|---|---|---|"]
doc += [f"| `{name(p)}` | {cell(get(J, p))} | {cell(v)} | {s} |" for p, v, s in SET]
doc += ["", "## Added", "", "| Field | Is | Source |", "|---|---|---|"] + [f"| `{name(p)}` | {cell(v)} | {s} |" for p, _a, v, s in ADD]
print("v1.json", sha, len(text.encode("utf-8")), "replaced", len(SET), "added", len(ADD), "amendments", len(log))
if "--write" in sys.argv:
    V1.write_bytes(text.encode("utf-8")); Path(__file__).with_name("field_check.md").write_bytes(("\n".join(doc) + "\n").encode("utf-8"))
