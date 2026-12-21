"""Public text after the OSF filing of 2026-12-20 (H-OPS-196).

Makes Reports' filing-day checks permanent. The deposit was filed on
2026-12-20 (DOI 10.17605/OSF.IO/KX9N5), so README.md and dashboard/index.html
must no longer carry the pre-filing wording, the retired GitHub Pages address,
or template brackets, and the README must carry the project identifier line
and the non-affiliation line (Reports' item 1g).
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")
HTML = (ROOT / "dashboard" / "index.html").read_text(encoding="utf-8")

DOI_URL = "https://doi.org/10.17605/OSF.IO/KX9N5"

# Regular expressions, as Reports' 12-20 checks list them.
RETIRED = (
    r"being pre-registered",
    r"to be frozen",
    r"will be frozen",
    r"pre--registration_filing",
    r"github\.io/llm-trading-lab",
    r"on GitHub &rarr;",
)

IDENTIFIER_LINE = (
    '<p align="center"><strong>llmtradinglab.ai</strong> · repository '
    "<code>aadisalhotra/llm-trading-lab</code> · pre-registration "
    f'<a href="{DOI_URL}">doi:10.17605/OSF.IO/KX9N5</a></p>'
)
NON_AFFILIATION_LINE = (
    '<p align="center"><sub>Not affiliated with the similarly named repository '
    "<code>LuckyOne7777/LLM-Trading-Lab</code>.</sub></p>"
)


def test_no_pre_filing_or_retired_wording():
    for pat in RETIRED:
        assert not re.search(pat, README), ("README.md", pat)
        assert not re.search(pat, HTML), ("dashboard/index.html", pat)


def test_no_template_brackets():
    assert "⟨" not in README
    assert "⟨" not in HTML


def test_readme_carries_the_identifier_line():
    assert IDENTIFIER_LINE in README.splitlines()


def test_readme_carries_the_non_affiliation_line():
    assert NON_AFFILIATION_LINE in README.splitlines()
