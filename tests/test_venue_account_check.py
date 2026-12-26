"""The handover's account check (hub H-OPS-80 step 4): read-only, one GET, last 4 only.

scripts/venue_account_check.py confirms that the broker_paper keys reach the
account VENUE_ACCOUNT_BROKER_PAPER names, locally and, through
.github/workflows/venue_account_check.yml, with the CI secrets of the intraday
job and of the barrier probe. Pinned here:

  * no code path can place, replace or cancel an order: in a clean interpreter
    the script imports neither the broker client nor the executor (nor the
    src.execution package at all), and it calls nothing but one urlopen;
  * the one request is GET /v2/account on the paper endpoint;
  * MATCH exits 0, MISMATCH 1, an unset secret or missing number 2, an
    unreadable account 3; output shows the last 4 characters only;
  * the endpoint and the credential order equal the broker client's own;
  * the workflow is dispatch-only, contents: read, installs the lock, and runs
    the check with each venue job's exact environment. The workflows are read
    as structured text, because PyYAML is not in the lock.
"""
from __future__ import annotations

import ast
import importlib.util
import io
import json
import re
import subprocess
import sys
import urllib.error
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "venue_account_check.py"
WORKFLOW = ROOT / ".github" / "workflows" / "venue_account_check.yml"
ENV = "VENUE_ACCOUNT_BROKER_PAPER"
PINNED, OTHER = "PA3TESTPIN0001", "PA3OTHERACT0002"


def load():
    spec = importlib.util.spec_from_file_location("venue_account_check", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Opener:
    """Records every request; answers with an account object."""
    def __init__(self, number=PINNED, fail=False):
        self.requests, self.number, self.fail = [], number, fail

    def __call__(self, req, timeout=None):
        self.requests.append(req)
        if self.fail:
            raise urllib.error.URLError("unreachable")
        body = json.dumps({"account_number": self.number, "cash": "100000"}).encode()

        class R(io.BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False
        return R(body)


@pytest.fixture
def vc(monkeypatch):
    mod = load()
    monkeypatch.setattr(mod, "load_env", lambda: None)
    for k in ("ALPACA_PAPER_KEY", "ALPACA_PAPER_SECRET", "ALPACA_API_KEY", "ALPACA_SECRET_KEY", ENV):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("ALPACA_API_KEY", "key-api")
    monkeypatch.setenv("ALPACA_SECRET_KEY", "secret-api")
    monkeypatch.setenv(ENV, PINNED)
    return mod


# ---------------------------------------------------------- read-only
def test_the_script_never_imports_the_broker_client_or_the_executor():
    # A clean interpreter: import the script, then list what got loaded.
    code = (f"import importlib.util,sys;s=importlib.util.spec_from_file_location('v',r'{SCRIPT}');"
            "m=importlib.util.module_from_spec(s);s.loader.exec_module(m);m._account_pin();"
            "print(sorted(k for k in sys.modules if k.startswith(('src.execution','requests','alpaca'))))")
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=ROOT, check=True)
    assert out.stdout.strip() == "[]", out.stdout


def test_the_source_calls_one_urlopen_with_get_and_nothing_order_shaped():
    src = SCRIPT.read_text(encoding="utf-8")
    tree = ast.parse(src)
    imported = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    imported |= {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    assert not any(m and m.startswith(("src.execution", "requests")) for m in imported), imported
    calls = [n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")
             for n in ast.walk(tree) if isinstance(n, ast.Call)]
    assert not any(re.search(r"submit|cancel|replace|order|post|delete|patch", c, re.I) for c in calls), calls
    assert 'method="GET"' in src and src.count("Request(") == 1
    assert '"POST"' not in src and '"DELETE"' not in src and '"PATCH"' not in src


def test_exactly_one_get_of_the_account(vc):
    op = Opener()
    assert vc.main(op) == 0
    assert len(op.requests) == 1
    req = op.requests[0]
    assert req.get_method() == "GET"
    assert req.full_url == "https://paper-api.alpaca.markets/v2/account"
    assert req.data is None


# ----------------------------------------------------------- verdicts
def test_match_prints_last_four_only(vc, capsys):
    assert vc.main(Opener(PINNED)) == 0
    out = capsys.readouterr()
    assert "MATCH" in out.out and "MISMATCH" not in out.out and "...0001" in out.out
    assert PINNED not in out.out + out.err and "key-api" not in out.out + out.err


def test_mismatch_exits_nonzero(vc, capsys):
    assert vc.main(Opener(OTHER)) == 1
    out = capsys.readouterr().out
    assert "MISMATCH" in out and "...0002" in out and OTHER not in out and PINNED not in out


def test_unset_secret_no_keys_no_number_and_unreadable(vc, monkeypatch, capsys):
    assert vc.main(Opener(None)) == 2                          # the account names no number
    assert vc.main(Opener(fail=True)) == 3                     # unreadable: class name only
    assert "URLError" in capsys.readouterr().err
    monkeypatch.delenv("ALPACA_API_KEY")
    assert vc.main(Opener()) == 2                              # no key pair
    monkeypatch.delenv(ENV)
    op = Opener()
    assert vc.main(op) == 2 and op.requests == []              # no secret: nothing is read


def test_the_probes_pair_wins_as_in_the_broker_client(vc, monkeypatch):
    monkeypatch.setenv("ALPACA_PAPER_KEY", "key-paper")
    monkeypatch.setenv("ALPACA_PAPER_SECRET", "secret-paper")
    op = Opener()
    assert vc.main(op) == 0
    assert op.requests[0].get_header("Apca-api-key-id") == "key-paper"


def test_endpoint_and_credential_order_equal_the_broker_clients():
    from src.execution import broker
    vc = load()
    assert vc.PAPER_ENDPOINT == broker._ENDPOINTS[broker.MODE_BROKER_PAPER]
    assert tuple(vc.CREDENTIALS) == tuple(broker._CREDENTIALS[broker.MODE_BROKER_PAPER])


# ------------------------------------------------------------ workflow
# PyYAML is not in the lock (requirements.txt), so the workflows are read as
# structured text: block-style YAML as these files are written, by indentation.
# Comments and blank lines are skipped. Anything the reader does not recognise
# fails the assertions; it never passes by default.
def _lines(text):
    """(indent, stripped) for each content line; comments and blanks dropped."""
    out = []
    for raw in text.splitlines():
        s = raw.strip()
        if s and not s.startswith("#"):
            out.append((len(raw) - len(raw.lstrip(" ")), s))
    return out


def _block(lines, i):
    """The lines nested under lines[i]: those after it, indented deeper."""
    ind, out = lines[i][0], []
    for line in lines[i + 1:]:
        if line[0] <= ind:
            break
        out.append(line)
    return out


def _keys(block):
    """The mapping keys at the block's own (shallowest) indent."""
    if not block:
        return []
    top = min(ind for ind, _ in block)
    return [s.split(":", 1)[0] for ind, s in block if ind == top and ":" in s]


def _top(lines, key):
    i = next(i for i, (ind, s) in enumerate(lines) if ind == 0 and s.split(":", 1)[0] == key)
    return lines[i], _block(lines, i)


def _steps(text):
    """Each step as {"name", "if", "run", "env"} (env: {name: value})."""
    lines, steps = _lines(text), []
    for i, (ind, s) in enumerate(lines):
        if not s.startswith("- name:"):
            continue
        step = {"name": s[len("- name:"):].strip(), "if": None, "run": None, "env": None}
        body = _block(lines, i)
        field_ind = ind + 2                       # "- " then the step's own keys
        for j, (bind, bs) in enumerate(body):
            if bind != field_ind:
                continue
            key, _, val = bs.partition(":")
            val = val.strip()
            if key == "if":
                step["if"] = val
            elif key == "env":
                env = _block(body, j)
                top = min(x[0] for x in env)
                step["env"] = {k.strip(): v.strip() for k, _, v in
                               (x[1].partition(":") for x in env if x[0] == top)}
            elif key == "run":
                step["run"] = "\n".join(x[1] for x in _block(body, j)) if val == "|" else val
        steps.append(step)
    return steps


def _venue_env(path, step_name):
    steps = [s for s in _steps((ROOT / ".github" / "workflows" / path).read_text(encoding="utf-8"))
             if s["name"] == step_name]
    assert len(steps) == 1, (path, step_name)
    return {k for k in steps[0]["env"] if k.startswith(("ALPACA_", "VENUE_"))}


def test_the_workflow_reader_reads_these_files():
    # The reader against what the files plainly say, so a misread cannot pass
    # the real test below by producing empty sets.
    text = WORKFLOW.read_text(encoding="utf-8")
    names = [s["name"] for s in _steps(text)]
    assert names == ["Checkout", "Set up Python", "Install dependencies",
                     "Check with the intraday pipeline's environment",
                     "Check with the barrier probe's environment"]
    pipeline = _venue_env("intraday.yml", "Run pipeline")
    assert {"ALPACA_API_KEY", "ALPACA_SECRET_KEY", "VENUE_ACCOUNT_BROKER_PAPER"} <= pipeline
    probe = _venue_env("barrier_probe.yml", "Run barrier probe")
    assert {"ALPACA_PAPER_KEY", "ALPACA_PAPER_SECRET"} <= probe
    # Keys after a comment inside env: are still read (intraday.yml has them).
    full = next(s for s in _steps((ROOT / ".github" / "workflows" / "intraday.yml").read_text(
        encoding="utf-8")) if s["name"] == "Run pipeline")
    assert "HEARTBEAT_URL" in full["env"] and "python -m src.pipeline $ARGS" in full["run"]


def test_the_workflow_is_dispatch_only_read_only_and_runs_both_environments():
    text = WORKFLOW.read_text(encoding="utf-8")
    lines = _lines(text)
    (_, on_line), on_block = _top(lines, "on")
    assert on_line in ("on:", '"on":') and _keys(on_block) == ["workflow_dispatch"]
    assert [s for _, s in on_block] == ["workflow_dispatch:"]          # no inputs, no schedule
    (_, perm_line), perm_block = _top(lines, "permissions")
    assert perm_line == "permissions:" and [s for _, s in perm_block] == ["contents: read"]
    assert [s.split(":", 1)[0] for ind, s in lines if ind == 0] == ["name", "on", "permissions", "jobs"]

    steps = _steps(text)
    runs = [s for s in steps if s["run"] == "python scripts/venue_account_check.py"]
    assert len(runs) == 2
    assert runs[0]["if"] is None and runs[1]["if"] == "${{ always() }}"
    install = next(s["run"] for s in steps if s["name"] == "Install dependencies")
    assert "pip install --no-deps -r requirements.txt" in install and "pip check" in install
    # The paper half of the pipeline's: the live half is live_account_check.yml's.
    live = {"ALPACA_LIVE_KEY", "ALPACA_LIVE_SECRET", "VENUE_ACCOUNT_LIVE"}
    assert _venue_env("intraday.yml", "Run pipeline") - set(runs[0]["env"]) == live
    assert set(runs[0]["env"]) == _venue_env("intraday.yml", "Run pipeline") - live
    assert set(runs[1]["env"]) == _venue_env("barrier_probe.yml", "Run barrier probe")
    # Every env value is a secret reference, by its own name.
    for s in runs:
        for k, v in s["env"].items():
            assert v == f"${{{{ secrets.{k} }}}}", (s["name"], k)
    assert "git push" not in text
