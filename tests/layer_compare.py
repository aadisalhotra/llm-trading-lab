"""Comparing a rebuilt monthly data layer with its committed file.

Shared by the reproduce-May gate (tests/test_reproduce_may_data_layer.py) and
the June check (tests/test_monthly_epochs.py), so both use one comparison.

EXACT LOCALLY, 1e-12 RELATIVE IN CI (hub ruling 2026-10-24, ledger
reproduce_may_ci_tolerance_1e12; extended to the June check by hub H-OPS-112):

  * everywhere except GitHub Actions, every leaf must be equal;
  * in GitHub Actions a float pair passes if |a - b| <= 1e-12 * |b|, and the
    caller reports every tolerated field as a warning. Integers, strings,
    booleans, keys and list lengths stay exact there too.

Not a test module (no test_ prefix): pytest does not collect it.
"""
from __future__ import annotations

import math
import os
import warnings
from typing import Callable

# Relative tolerance for float leaves, in CI only; exact (None) everywhere else.
CI_REL_TOL = 1e-12
REL_TOL = CI_REL_TOL if os.environ.get("GITHUB_ACTIONS") == "true" else None


def tolerable(a, b) -> bool:
    """True if a differing pair is a float pair within REL_TOL (CI only). bool is
    an int subclass, so it is excluded explicitly; two ints are never tolerated."""
    if REL_TOL is None:
        return False
    if isinstance(a, bool) or isinstance(b, bool):
        return False
    if not (isinstance(a, (int, float)) and isinstance(b, (int, float))):
        return False
    if not (isinstance(a, float) or isinstance(b, float)):
        return False
    return math.isclose(a, b, rel_tol=REL_TOL, abs_tol=0.0)


def diff(a, b, path: str, out: list, tolerated: list | None = None,
         excluded: Callable[[str], bool] | None = None) -> None:
    """Recursive structural diff (order-independent for dicts). Records every path
    where candidate `a` and committed `b` disagree, skipping paths `excluded`
    accepts. Float leaves within REL_TOL (CI only) go to `tolerated` instead of
    `out`."""
    if excluded is not None and excluded(path):
        return
    if isinstance(a, dict) and isinstance(b, dict):
        for k in a:
            if k not in b:
                out.append(("ONLY_CANDIDATE", path + "." + str(k)))
        for k in b:
            if k not in a:
                out.append(("ONLY_COMMITTED", path + "." + str(k)))
            else:
                diff(a[k], b[k], path + "." + str(k), out, tolerated, excluded)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(("LISTLEN", path, len(a), len(b)))
        else:
            for i in range(len(a)):
                diff(a[i], b[i], f"{path}[{i}]", out, tolerated, excluded)
    else:
        if a != b:
            if tolerable(a, b):
                if tolerated is not None:
                    tolerated.append((path, a, b, abs(a - b) / abs(b)))
            else:
                out.append(("CHANGED", path, a, b))


def warn_tolerated(name: str, tolerated: list) -> None:
    """Report the float fields that passed only under the CI tolerance."""
    if tolerated:
        worst = max(t[3] for t in tolerated)
        warnings.warn(f"{name} NOT EXACT: {len(tolerated)} float field(s) passed "
                      f"under the CI tolerance (rel {REL_TOL:g}), max relative {worst:.3g}; "
                      f"first: {tolerated[0][0]}")
