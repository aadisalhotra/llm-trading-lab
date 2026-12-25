"""Every tracked .py file compiles under production's Python, 3.11 (hub H-OPS-249).

GitHub runs 3.11. Under 3.11 compile() is the whole test. A newer Python also
accepts f-strings that 3.11 refuses (PEP 701), so there the f-strings are read
token by token as well: a local run on a newer Python must not pass such a file.
"""
from __future__ import annotations

import ast
import io
import re
import subprocess
import sys
import tokenize
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PRODUCTION = (3, 11)


def refused(source: bytes, name: str = "x.py") -> list[str]:
    """What Python 3.11 would refuse in `source`; empty when it compiles."""
    try:
        compile(source, name, "exec", dont_inherit=True)
        ast.parse(source, name, feature_version=PRODUCTION)
    except SyntaxError as e:
        return [f"{name}:{e.lineno}: {e.msg}"]
    out, quotes = [], []                         # quotes: those of the f-strings now open
    if sys.version_info[:2] > PRODUCTION:
        for t in tokenize.tokenize(io.BytesIO(source).readline):
            kind, why = tokenize.tok_name[t.type], None
            if quotes and kind in ("STRING", "FSTRING_START"):
                if any(q in t.string for q in quotes):
                    why = "reuses the quote of the f-string around it"
                elif "\\" in t.string:
                    why = "a backslash inside an f-string expression"
            elif quotes and kind == "COMMENT":
                why = "a comment inside an f-string expression"
            elif quotes and kind == "NL" and any(len(q) == 1 for q in quotes):
                why = "a line break inside an f-string expression"
            if why:
                out.append(f"{name}:{t.start[0]}: {why}")
            if kind == "FSTRING_START":
                quotes.append(re.sub(r"^\w+", "", t.string))
            elif kind == "FSTRING_END":
                quotes.pop()
    return out


def test_every_tracked_file_compiles_on_production_python():
    files = subprocess.run(["git", "ls-files", "-z", "--", "src", "scripts", "tests"], cwd=ROOT, check=True,
                           capture_output=True).stdout.decode("utf-8").split("\0")
    files = [f for f in files if f.endswith(".py")]
    assert len(files) > 200
    assert [r for f in files for r in refused((ROOT / f).read_bytes(), f)] == []


@pytest.mark.parametrize("source", [
    'f"{", ".join(x)}"', "f'{d['k']}'", 'f"{f"{x}"}"', r'''f"{'\n'.join(x)}"''', 'f"""{x["""a"""]}"""',
    'f"{\nx}"', 'f"""{x  # note\n}"""', "type X = int", "def f[T](x: T): ..."])
def test_what_3_11_refuses_is_found(source):
    assert refused(source.encode())


@pytest.mark.parametrize("source", [
    '''f"{', '.join(x)}"''', '''f'{d["k"]}\\n' ''', 'f"""{d["k"]}\n{x}"""', 'f"{x!r:>{w}}"', 'f"a" "b"',
    "try: ...\nexcept* ValueError: ...", "x = 'é'"])
def test_what_3_11_accepts_is_not(source):
    assert refused(source.encode()) == []


def test_the_workflows_run_the_version_named_here():
    text = "".join(p.read_text(encoding="utf-8") for p in (ROOT / ".github" / "workflows").glob("*.yml"))
    assert set(re.findall(r'python-version: "([\d.]+)"', text)) == {"%d.%d" % PRODUCTION}
