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
    the check with each venue job's exact environment.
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
def test_the_workflow_is_dispatch_only_read_only_and_runs_both_environments():
    import yaml
    wf = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    on = wf.get("on", wf.get(True))
    assert list(on) == ["workflow_dispatch"]
    assert wf["permissions"] == {"contents": "read"}
    steps = wf["jobs"]["check"]["steps"]
    runs = [s for s in steps if s.get("run", "").strip() == "python scripts/venue_account_check.py"]
    assert len(runs) == 2 and runs[1].get("if") == "${{ always() }}"
    install = next(s["run"] for s in steps if s.get("name") == "Install dependencies")
    assert "pip install --no-deps -r requirements.txt" in install and "pip check" in install
    secret_names = lambda env: sorted(k for k in env)  # noqa: E731

    def job_env(path, step_name):
        w = yaml.safe_load((ROOT / ".github" / "workflows" / path).read_text(encoding="utf-8"))
        for job in w["jobs"].values():
            for s in job.get("steps", []):
                if s.get("name") == step_name:
                    return {k for k in s.get("env", {}) if k.startswith(("ALPACA_", "VENUE_"))}
        raise AssertionError(step_name)
    assert set(secret_names(runs[0]["env"])) == job_env("intraday.yml", "Run pipeline")
    assert set(secret_names(runs[1]["env"])) == job_env("barrier_probe.yml", "Run barrier probe")
    assert "git push" not in WORKFLOW.read_text(encoding="utf-8")
