"""Generate docs/DEPOSIT_MANIFEST.md and the ten files the filer uploads.

Specification (docs/ops/research_rulings/):
  h_res_108_manifest_and_cohort_options_2026-12-17.md         4e1a1140b1d5684b1939f62c4de39bfa3374e6b5d591de1a14bc9abfc473cae0  section 2
  h_res_109_upload_set_conditions_2026-12-17.md               9f607c96616367a318d8aafcfd27bede374611da323eb22e2dc3cdb7c5df169d
  h_res_110_assembly_entries_and_barrier_ledger_wording_2026-12-17.md
                                                              126f7ab3713492835bbb30792d90cc8b6a9279cc2e9842dffd335421e6dfb013  section 1
  h_res_116_may_report_and_key_exemption_2026-12-19.md  56e6ece8b6b0bf0dc0a1ebf6e6b59aaf8df0855e381babec930b29e9cb94bce8  (the May report PDF;
    the ALPACA_BASE_URL exemption; a correction to H-RES-108 section 2.3(5))
  h_res_117_manifest_generator_review_2026-12-19.md     06d782b611c04e8aa3b796a761ceaabc23a1f7844397f06d426c03480a400e7a  (every ruling
    incorporated or listed; check 7)
  h_res_120_check_7_first_parent_2026-12-19.md          c5b34bd2d99fcd1c736b852d34b217068c758effd9fd8d2c279ec0563b05eb23  (check 7's form;
    C must be on main)
Hub: H-OPS-155, 156, 158, 160, 172 to 174, 176 to 180.

Every byte is read from git objects at C = HEAD, never from the checkout. Every check runs before
anything is written; on any failure it writes nothing and exits 1. It writes docs/DEPOSIT_MANIFEST.md
and a new --out folder, in binary mode, and nothing else. The same arguments on the same commit give
identical files. Secret values are compared in process; only variable names and paths are printed.

It fetches origin/main first and stops unless C is on it. --trial skips only that condition: the manifest
and the checklist are marked, --out must have TRIAL in its name, and docs/DEPOSIT_MANIFEST.md is not written.

usage: python -I scripts/build_deposit_manifest.py --v1-sha256 HEX --generated-utc 2026-12-20T18:00:00Z
                                                   --env PATH --out NEW_FOLDER_OUTSIDE_THE_REPOSITORY [--trial]
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import posixpath
import re
import subprocess
import sys
import tarfile
import tempfile
import urllib.parse
from pathlib import Path

REPO_URL = "https://github.com/aadisalhotra/llm-trading-lab"
SELF, OUTPUT = "scripts/build_deposit_manifest.py", "docs/DEPOSIT_MANIFEST.md"
RR, OPS = "docs/ops/research_rulings/", "docs/ops/"
V1, PREREG, CHECKER = "data/pre_registration/v1.json", "docs/PRE_REGISTRATION.md", "scripts/check_incorporated_registrations.py"
V1_BASE = "925a27411a1e4e275524aa54556627d4b8a94be63baf8c09a1127418f2c26520"   # pre-patch; never deposited

SPEC = {RR + "h_res_108_manifest_and_cohort_options_2026-12-17.md": "4e1a1140b1d5684b1939f62c4de39bfa3374e6b5d591de1a14bc9abfc473cae0",
        RR + "h_res_109_upload_set_conditions_2026-12-17.md": "9f607c96616367a318d8aafcfd27bede374611da323eb22e2dc3cdb7c5df169d",
        RR + "h_res_110_assembly_entries_and_barrier_ledger_wording_2026-12-17.md": "126f7ab3713492835bbb30792d90cc8b6a9279cc2e9842dffd335421e6dfb013"}
AMENDED = (RR + "h_res_116_may_report_and_key_exemption_2026-12-19.md", RR + "h_res_117_manifest_generator_review_2026-12-19.md",
           RR + "h_res_120_check_7_first_parent_2026-12-19.md")   # their hashes are enforced on the not-deposited list
TEXTS = {PREREG: "4b6f027fa5d8d405ed34224dee0e2728872b8b9ecb7f89b4c750b36d70fb40b5",
         "docs/METHODOLOGY.md": "876473fcb7ccd58f220cb8c63ffd90ebe74e50db284fd2e567768b324defc3f1",
         "docs/RQ5-RQ6-specification.md": "6f43ed0411c25ae03cd6d4150989d0f8fd284ea2d05ac62dfe7a2735133faa2b",
         "docs/prereg/tier1_novel_sections.md": "cc1eee7433cedc29e1e83520d02301d7c1748506167a764778a30cf9e6834c3f",
         "docs/prereg/tier2_novel_sections.md": "8f5275b46766de771bcf4bc89a1f22d446a8021087529da35933e6f5c60462a6"}
DERIVED = [V1, "data/pre_registration/prompt_golden_reference_v4.json"]
FM = OPS + "freeze_material_2026-12/"
RELIED = {"docs/Gemini-selection-bias-characterization-and-per-RQ-handling.md": "8720013eea43513430431f895064b5fb3d69f9fc8d564f74981a138577570e00",
          CHECKER: "e802dba24b55630cd1c9b2e44d5a1ab2e3e1a1078fb8cae43cd07171ee6237c1",
          "scripts/phase_a_integrity_ledger.json": None,
          "prompts/v4.txt": "fbba04e1a558bab43cb35a52a22f5935dc16e5ddbf9e514889fdcc56f331e703",
          "config/settings.json": None, "config/universe.json": None, "requirements.txt": None,
          "docs/broker/broker_confirmations_2026-08.md": None,
          FM + "replay_calls.csv": "f7d5ee2296e75e8813eabd4f89674e813bb765ab4d93eca6bbf19824d62ab2b0",
          FM + "raw_usage_hashes.txt": None, FM + "replay_summary.redacted.json": None,
          FM + "shakedown_per_call_2026-12-01_04.csv": None, FM + "shakedown_per_call_2026-12-01_04.README.md": None,
          FM + "build_shakedown_per_call.py": None, OPS + "config_verification_2026-12-17/build_record.py": None}
EVIDENCE = [OPS + d + "/" for d in (
    "provider_pages_2026-11-21", "provider_pages_2026-12-15", "provider_pages_2026-12-16", "provider_pages_2026-12-17",
    "anthropic_docs_2026-11-18", "anthropic_fable5_launch_2026-11-18", "o2_2026-11-14", "o3_2026-11-16",
    "adapter_probes_2026-11-21", "xai_redirect_probe_2026-11-22", "calibration_2026-11-25", "grok_cap_demo_2026-11-26",
    "temperature_probe_2026-12-13")]
EVIDENCE_FIXED = {OPS + "provider_pages_2026-12-15/MANIFEST.json": "351afbf89f7143d83433592f204817ea73dd9be6d8650fe0812308c317c1306b",
                  OPS + "provider_pages_2026-12-16/MANIFEST.json": "b4587ff6a965146c022cfbcb5c5ef6f49d6299b3c9e6684993122ae6b5c20451",
                  OPS + "provider_pages_2026-12-17/MANIFEST.json": "dd94ad3ababa13712d42db5cbd30e9c13dcef9bb1a1853708f61f2ad7cff800d"}
COUNTS = (5, 2, 36, 48, 15, 698)
NAMES = ("Registered texts", "Machine-readable derivations", "Incorporated registrations, PRE section 3.11",
         "Incorporated rulings and records, PRE section 3.12", "Files the registered texts rely on", "Evidence directories, every file")
TARS = ("deposit_registrations_and_rulings.tar", "deposit_evidence.tar")

PRESENTATION = "Public presentation only (PRE section 3.12, last sentence)"
ASSEMBLY = "Assembly of the deposit"
SESSION_10 = ("Applies registered rules (H-RES-24 §3.2–3.6; slot-identity guard §3.2) to the session-10 occurrence of 2026-12-18, after the registered texts "
              "were frozen. Not incorporated; the facts are in the integrity ledger (section 5).")   # H-RES-117 section 2.1, verbatim
TRIAL = "TRIAL — NOT FOR FILING"
OPTIONS = ("cohort_options_ruling_2026-11-21.md", "396bc1332d457448a0b244d0b7e8db667691986b9b6c136449df2fccbcfe9baa", 24201)
# H-RES-108 section 2.4, in its order: (number, {path: expected sha256 or None}, reason); a path ending in "/" is every file in it.
NOT_DEPOSITED = [
    (2, {RR + "dashboard_lane_scope_ruling_2026-12-09.md": "f1e47d4200a6b105e45cb367d010959185a3faa9abeb4e53ba154f009c42fea1"}, PRESENTATION),
    (3, {RR + "epoch_label_wording_2026-12-10.md": "354dd27b4ccddc8ea05622e7be43976617e1b75ac245d2665d86fee7dda4ce9e"}, PRESENTATION),
    (4, {RR + "epoch_label_wording_amendment_2026-12-10.md": "2bc7b74ce58e9fb347cde3f14ce46aa9509eb70cff4fc7a86d8a38d1e838b4c1"}, PRESENTATION),
    (5, {RR + "h_res_61_monthly_builder_rulings_2026-12-12.md": "cda3f2f71c1fbaad29f7d9788e1dc12368ec8efceb7cafd2ec89a01f46e01001"}, PRESENTATION),
    (6, {RR + "deposit_base_and_seed_rulings_2026-12-14.md": "8f550821547a3ee6c77766c0c72d0e7fdc48e9841fd23833e545566479eff983"},
     "Assembly of the deposit (PRE section 3.12, last sentence). Its seed ruling is carried by h_res_59_60_64 and h_res_65, both incorporated"),
    (7, {RR + "selection_bias_and_v1_json_bases_2026-12-14.md": "18d3bb4c1ff3884a0ff7f96148f4b86f53ec620ecb2ba4d9f4ccd70603d21c13"}, ASSEMBLY),
    (8, {OPS + "freeze_splice_2026-12/": None}, "Assembly. Their effect is the registered texts. Byte-identical to Research's delivered files"),
    (9, {OPS + "freeze_inputs_2026-12-17/freeze_splice_part2_inputs_2026-12-17.md": "73a252d9ce317acde76e1e40a3ab5db0bfeddbdec9c15cdbdff3eaf9e454e619"},
     "Assembly input. Its facts are in PRE and in the section 6 pages"),
    (10, dict.fromkeys(("docs/RQ5-RQ6-spec-completion.md", "docs/RQ6-forced-change-reconciliation-package.md", "docs/RQ6-rationale-correction.md",
                        "docs/RQ5-pilot-window-and-Phase-A-data-integrity.md")),
     "Working packages whose content was spliced into the registered texts (H-RES-84 for the first two). The texts name them as history or as a pointer, and the spliced text governs"),
    (11, dict.fromkeys(("CORRECTIONS.md", "README.md", "docs/BACKTEST_HARNESS_SCOPE.md", "docs/RESEARCH_QUESTIONS.md", "docs/MODEL_CHANGELOG.md",
                        "docs/RQ2-paper-leg-contamination.md", "docs/broker/broker_selection_research.md", "docs/v4_landing_checklist.md",
                        "prompts/v2.txt", "reports/monthly/2026-05/data_layer.json",
                        "reports/monthly/2026-05/May_2026_Monthly_Report_rev2.pdf")),
     "Named as the source of a past check or as a living document. Available at the deposit commit"),
] + [(14 + i, {p: h}, ASSEMBLY) for i, (p, h) in enumerate(SPEC.items())] + [   # H-RES-110 section 1
    (17, {RR + "h_res_111_session_10_missed_slot_ruling_2026-12-18.md": "3374fee31a4dc832a8efcb7c01a637e218095e00dd78d2025b31eb90046cb988",
          RR + "h_res_112_eod_occurrence_and_h_res_111_correction_2026-12-18.md": "189d2257e13644f7c3151858940b75c93a0ef8505f29e19064f5ee16648651d0",
          RR + "h_res_113_correction_to_h_res_112_2026-12-18.md": "733e36e55424ead69507b415a6fba8d3426dc1ce9aae7337f468c01ea9e1099f"}, SESSION_10),
] + [(18 + i, {p: h}, ASSEMBLY) for i, (p, h) in enumerate({   # H-RES-116 section 4, H-RES-117 section 2, H-RES-119 section 2, H-OPS-179
    RR + "h_res_115_v1_json_field_check_2026-12-19.md": "3ddea372fafe248b6c8fd18930f41ac836a06fe4f41bf335357cce4946829081",
    RR + "h_res_116_may_report_and_key_exemption_2026-12-19.md": "56e6ece8b6b0bf0dc0a1ebf6e6b59aaf8df0855e381babec930b29e9cb94bce8",
    RR + "h_res_117_manifest_generator_review_2026-12-19.md": "06d782b611c04e8aa3b796a761ceaabc23a1f7844397f06d426c03480a400e7a",
    RR + "h_res_118_v1_json_sign_off_2026-12-19.md": "03f9663ef653ca6b9f6e0d4c6b6bf78fdcb1bc429b6c338f33ba6b29a45f30ef",
    RR + "h_res_119_generator_ac0af1055_note_2026-12-19.md": "7ff0d6c3363a105db554bb681934b3da768011cb63a22535b15b00d7bcdaaee3",
    RR + "h_res_120_check_7_first_parent_2026-12-19.md": "c5b34bd2d99fcd1c736b852d34b217068c758effd9fd8d2c279ec0563b05eb23"}.items())]
SPLICE_FILES = 11
RULES = [(12, "data/trades/, data/performance/", "Append-only logs: pilot data and exploratory. Fixed by the commit, not attached"),
         (13, "src/, tests/, scripts/ except the checker, .github/",
          "Code is deposited by the commit, not attached. The two builders in section 5 are the only exceptions, because each regenerates an attached file")]
RULE_PREFIXES = ("data/trades/", "data/performance/", "src/", "tests/", "scripts/", ".github/")
KEY_SHAPES = re.compile(rb"AIza[0-9A-Za-z_\-]{35}|sk-[A-Za-z0-9_\-]{20,}|xai-[A-Za-z0-9]{20,}")
EXEMPT = ("ALPACA_BASE_URL",)   # by name only: the venue's public endpoint, not a credential (H-RES-116 section 2)
PATH_BASE = "4d580b0ca4c6916c8a9af0a968d71c27cda44d6c"   # files added or changed after it are checked for a Windows user path
USER_PATH = re.compile(rb"[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s\"']+", re.I)
IDENTIFYING = re.compile(r"ACCOUNT|PASSWORD|USER|EMAIL")   # compared from 6 characters, not 16


class Stop(Exception):
    """A failed check: nothing is written."""


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def git(*args: str, data: bytes | None = None) -> bytes:
    r = subprocess.run(["git", *args], input=data, capture_output=True)
    if r.returncode:
        raise Stop(f"git {args[0]} failed: {r.stderr.decode('utf-8', 'replace').strip()[:300]}")
    return r.stdout


class Commit:
    """Blobs of one commit, read through git cat-file."""

    def __init__(self, commit: str):
        self.id, self.cache, self.oid = commit, {}, {}
        for rec in git("ls-tree", "-r", "-z", commit).split(b"\0")[:-1]:
            meta, path = rec.split(b"\t", 1)
            mode, kind, oid = meta.decode().split()
            if kind == "blob" and mode in ("100644", "100755"):
                self.oid[path.decode("utf-8")] = oid
        self.dirs = {p.rsplit("/", i)[0] for p in self.oid for i in range(1, p.count("/") + 1)}

    def load(self, paths) -> None:
        want = [p for p in dict.fromkeys(paths) if p not in self.cache]
        missing = [p for p in want if p not in self.oid]
        if missing:
            raise Stop("not in the tree at C: " + ", ".join(missing[:10]))
        out, at = git("cat-file", "--batch", data="".join(self.oid[p] + "\n" for p in want).encode()), 0
        for p in want:
            end = out.index(b"\n", at)
            size = int(out[at:end].split()[2])
            self.cache[p] = out[end + 1:end + 1 + size]
            at = end + size + 2

    def __getitem__(self, path: str) -> bytes:
        self.load([path])
        return self.cache[path]

    def under(self, prefix: str) -> list[str]:
        return sorted(p for p in self.oid if p.startswith(prefix))


def check_landed(commit: str, trial: bool) -> str:
    """C must be on origin/main, freshly fetched (H-RES-120 section 2). --trial skips this and nothing else."""
    if trial:
        return "skipped (--trial)"
    git("fetch", "--quiet", "origin", "+refs/heads/main:refs/remotes/origin/main")
    r = subprocess.run(["git", "merge-base", "--is-ancestor", commit, "origin/main"], capture_output=True)
    if r.returncode:
        raise Stop(f"C ({commit[:9]}) is not on origin/main")
    return "yes"


def changed_since_landing(commit: str, paths) -> list[str]:
    """Commits on the first-parent history that modified, deleted, renamed or retyped a file under the paths (H-RES-120 section 1)."""
    if git("rev-parse", "--is-shallow-repository").strip() != b"false":
        raise Stop("check 7 needs the full history, and this clone is shallow")
    out = git("log", "--first-parent", "--diff-merges=first-parent", "--format=%H", "--diff-filter=MDRT", commit, "--", *paths)
    # --diff-merges also prints the patches; patch lines never start with a bare commit id
    ids = re.findall(r"(?m)^[0-9a-f]{40}$", out.decode("utf-8", "replace"))
    return ids or (["unreadable git log output"] if out.strip() else [])


def unclassified(rulings, incorporated, listed) -> list[str]:
    """Rulings in the tree that are neither a section 3.12 row nor a not-deposited entry (H-RES-117 section 2.3)."""
    return sorted(set(rulings) - set(incorporated) - set(listed))


def check_out(out: Path, root: Path, trial: bool) -> None:
    if out.is_relative_to(root) or (out.exists() and any(out.iterdir())):
        raise Stop("--out must be a new or empty folder outside the repository")
    if ("TRIAL" in out.name) != trial:
        raise Stop("--out must have TRIAL in its folder name with --trial, and only then")


def table(text: str, heading: str) -> dict[str, str]:
    """Path -> sha256 from the table under one of PRE's headings."""
    if text.count(heading) != 1:
        raise Stop(f"{PREREG}: '{heading}' occurs {text.count(heading)} times")
    body = re.split(r"\n#{2,3} ", text.split(heading, 1)[1], maxsplit=1)[0]
    lines = [l for l in body.split("\n") if l.startswith("| `")]
    rows = [re.fullmatch(r"\| `([^`]+)` \| .* \| `([0-9a-f]{64})` \|", l) for l in lines]
    if not all(rows) or len({m[1] for m in rows}) != len(rows):
        raise Stop(f"{heading}: an unparseable or repeated row")
    return {m[1]: m[2] for m in rows}


def citations(path: str, text: str, commit: Commit) -> tuple[set[str], set[str]]:
    """(repository paths, bare file names) cited in backticks or links. Ellipses and URLs are skipped."""
    tops = {p.split("/")[0] for p in commit.oid if "/" in p}
    paths, bare = set(), set()
    found = [(t, False) for t in re.findall(r"`([^`\n]+)`", text)] + [(t, True) for t in re.findall(r"\]\(([^)\s]+)\)", text)]
    for tok, link in found:
        if "://" in tok or "…" in tok or "..." in tok or re.search(r"\s", tok) or tok.startswith("#"):
            continue
        q = re.sub(r"(#.*|::.*|:[\d,\-–]+.*)$", "", tok)
        if link:
            q = posixpath.normpath(posixpath.join(posixpath.dirname(path), q))
        q = q.rstrip("/")
        if q in commit.oid or q in commit.dirs or ("/" in q and q.split("/")[0] in tops):
            paths.add(q)
        elif re.fullmatch(r"[\w.\-]+\.(md|jsonl?|py|txt|csv|ya?ml|html|pdf)", q):
            bare.add(q)
    return paths, bare


def env_values(path: Path) -> dict[str, bytes]:
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        name, value = name.strip(), value.strip().strip('"').strip("'")
        for i, part in enumerate(dict.fromkeys([value, *[x.strip() for x in value.split(",")]])):
            if len(part) >= (6 if IDENTIFYING.search(name) else 16):
                out[name if i == 0 else f"{name}[{i}]"] = part.encode()
    return out


def encodings(value: bytes) -> set[bytes]:
    """The value raw, percent-encoded, and inside a base64 stream at each of the three alignments."""
    q = urllib.parse.quote_from_bytes(value, safe="").encode()
    forms = {value, q, re.sub(rb"%[0-9A-F]{2}", lambda m: m[0].lower(), q)}
    for pad in range(3):
        enc = base64.b64encode(b"\0" * pad + value)
        # only the characters whose six bits come wholly from the value
        core = enc[-(-pad * 8 // 6):(pad + len(value)) * 8 // 6]
        forms |= {core, core.replace(b"+", b"-").replace(b"/", b"_")}
    return {f for f in forms if len(f) >= 6}


def check_exemption(values: dict[str, bytes]) -> str:
    """Stops unless the exempt value is what it is exempt for, so a secret stored under its name by mistake is caught.
    The value is never printed."""
    name = EXEMPT[0]
    if name not in values:
        raise Stop(f"{name} is exempt but has no value to check")
    try:
        u = urllib.parse.urlsplit(values[name].decode("utf-8"))
        host = u.hostname or ""
        good = (u.scheme == "https" and (host == "alpaca.markets" or host.endswith(".alpaca.markets"))
                and "@" not in u.netloc and "?" not in values[name].decode("utf-8"))
    except ValueError:
        good = False
    if not good:
        raise Stop(f"{name} is exempt only as an https URL on alpaca.markets with no userinfo and no query string, and its value is not one")
    return "https URL, host on alpaca.markets, no userinfo, no query string: passed"


def secret_scan(blobs: dict[str, bytes], values: dict[str, bytes], page_prefixes) -> tuple[list[str], list[tuple[str, str]]]:
    """Stops on any of our values that is not exempt, or a key shape outside a saved page.
    Returns the pages with key shapes of their own, and each exempt match as (path, variable name)."""
    if not values:
        raise Stop("secret scan: no .env value long enough to compare")
    forms = [(n, f) for n, v in values.items() for f in encodings(v)]
    hits = sorted({(p, n) for p, b in blobs.items() for n, f in forms if f in b})
    exempt = [h for h in hits if h[1] in EXEMPT]
    hits = [h for h in hits if h[1] not in EXEMPT]
    if hits:
        raise Stop("secret scan: our own values found: " + "; ".join(f"{p} ({n})" for p, n in hits))
    shaped = sorted(p for p, b in blobs.items() if KEY_SHAPES.search(b))
    ours = [p for p in shaped if not (p.endswith(".html") and p.startswith(tuple(page_prefixes)))]
    if ours:
        raise Stop("secret scan: key-shaped string outside a saved provider page: " + ", ".join(ours))
    return shaped, exempt


def check_tar(name: str, data: bytes, rows: dict[str, str]) -> None:
    """Extract to a scratch folder, then re-hash every member from disk against its row."""
    with tempfile.TemporaryDirectory() as tmp, tarfile.open(fileobj=io.BytesIO(data), mode="r:") as tar:
        seen = []
        for i, m in enumerate(m for m in tar.getmembers() if not m.isdir()):
            if not m.isfile():
                raise Stop(f"{name}: {m.name} is not a regular file")
            out = Path(tmp, str(i))   # numbered: member paths can exceed Windows' length limit
            out.write_bytes(tar.extractfile(m).read())
            if sha(out.read_bytes()) != rows.get(m.name):
                raise Stop(f"{name}: {m.name} is not in the rows or differs from its row")
            seen.append(m.name)
    if len(seen) != len(set(seen)) or set(seen) != set(rows):
        raise Stop(f"{name}: {len(seen)} members, {len(rows)} rows")


def build(args) -> tuple[bytes, list[tuple[str, bytes]], dict]:
    root = Path(git("rev-parse", "--show-toplevel").decode().strip())
    if Path.cwd().resolve() != root.resolve():
        raise Stop("run from the repository root")
    dirty = [l for l in git("status", "--porcelain", "--untracked-files=all").decode().splitlines() if l[3:] != OUTPUT]
    if dirty:
        raise Stop("the tree is dirty: " + "; ".join(dirty[:5]))
    if not re.fullmatch(r"[0-9a-f]{64}", args.v1_sha256) or args.v1_sha256 == V1_BASE:
        raise Stop("--v1-sha256 must be the 64-character hash Research signed off, not the pre-patch base")
    if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", args.generated_utc):
        raise Stop("--generated-utc must look like 2026-12-20T18:00:00Z")
    check_out(Path(args.out).resolve(), root.resolve(), args.trial)

    C = Commit(git("rev-parse", "HEAD").decode().strip())
    if Path(__file__).read_bytes().replace(b"\r\n", b"\n") != C[SELF]:
        raise Stop("this script is not the one committed at C")
    landed = check_landed(C.id, args.trial)
    pre = C[PREREG].decode("utf-8")
    t311, t312 = table(pre, "### 3.11 Incorporated registrations"), table(pre, "### 3.12 Incorporated rulings and records")
    sections = [sorted(TEXTS), sorted(DERIVED), sorted(t311), sorted(t312), sorted(RELIED), sorted(p for d in EVIDENCE for p in C.under(d))]
    attached = [p for s in sections for p in s]
    if tuple(map(len, sections)) != COUNTS or len(set(attached)) != len(attached):
        raise Stop(f"section counts {tuple(map(len, sections))}, expected {COUNTS}, each file once")
    C.load(attached)
    H = {p: sha(C[p]) for p in attached}

    # Checks 1 and 2: expected hashes and PRE's two tables
    expected = {**SPEC, **TEXTS, V1: args.v1_sha256, **{p: h for p, h in RELIED.items() if h}, **EVIDENCE_FIXED, **t311, **t312}
    wrong = [p for p, h in expected.items() if sha(C[p]) != h]
    if wrong:
        raise Stop("hash differs from its expected value: " + ", ".join(wrong))
    with tempfile.TemporaryDirectory() as tmp:
        for p in [PREREG, CHECKER, *C.under("docs/registrations/"), *C.under("docs/amendments/")]:
            f = Path(tmp, p)
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(C[p])
        r = subprocess.run([sys.executable, "-I", str(Path(tmp, CHECKER)), tmp], capture_output=True, text=True)
    if r.returncode or r.stdout.strip() != "36 rows in the table, 36 files in the tree, 0 problems":
        raise Stop("registrations checker: " + r.stdout.strip()[-300:])

    # Check 3: directory manifests
    listed = 0
    for m in (p for p in sections[5] if p.endswith("/MANIFEST.json")):
        for e in json.loads(C[m]).get("files") or []:
            p = m.rsplit("/", 1)[0] + "/" + e["file"]
            if H.get(p) != e["sha256"]:
                raise Stop(f"{m}: {e['file']} is missing or differs")
            listed += 1

    # Not deposited: existence and hashes
    not_dep = []
    for num, paths, reason in NOT_DEPOSITED:
        for p, h in paths.items():
            files = C.under(p) if p.endswith("/") else [p]
            if p.endswith("freeze_splice_2026-12/") and len(files) != SPLICE_FILES:
                raise Stop(f"{p}: {len(files)} files, expected {SPLICE_FILES}")
            for f in files:
                if h and sha(C[f]) != h:
                    raise Stop(f"not-deposited list: {f} differs from its stated hash")
                not_dep.append((num, f, sha(C[f]), reason))
    both = {f for _, f, _, _ in not_dep} & set(attached)
    if both:
        raise Stop("both attached and not deposited: " + ", ".join(sorted(both)))

    loose_rulings = unclassified(C.under(RR), t312, (f for _, f, _, _ in not_dep))
    if loose_rulings:
        raise Stop("rulings neither incorporated nor listed as not deposited: " + ", ".join(loose_rulings))

    # Check 7: evidence is written once. The incorporated rulings' history is information; their hashes are pinned by PRE.
    edits = changed_since_landing(C.id, EVIDENCE)
    if edits:
        raise Stop("check 7: evidence changed since it landed, for Research to rule on: " + ", ".join(edits))
    ruling_edits = changed_since_landing(C.id, sorted(t312))

    # Checks 4 and 5: every hash and every path the five texts cite
    covered = set(attached) | {f for _, f, _, _ in not_dep} | {OUTPUT}
    ok = lambda p: p in covered or p.startswith(RULE_PREFIXES) or any(x.startswith(p + "/") for x in covered) or p + "/" in RULE_PREFIXES
    hashes, open_, cited, named = set(), set(), set(), set()
    for t in TEXTS:
        text = C[t].decode("utf-8")
        hashes |= set(re.findall(r"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])", text))
        paths, bare = citations(t, text, C)
        cited |= paths
        open_ |= {f"{p} (cited in {t})" for p in paths if not ok(p)}
        named |= {f"{b} ({t})" for b in bare if not any(ok(p) for p in C.oid if p.rsplit("/", 1)[-1] == b)}
    loose = hashes - set(H.values())
    if loose:
        raise Stop("hash closure: no attached file has " + ", ".join(sorted(loose)))
    if open_:
        raise Stop("citation closure: neither attached nor listed as not deposited: " + "; ".join(sorted(open_)))

    # Check 6
    values = env_values(Path(args.env))
    assertion = check_exemption(values)
    shaped, exempt = secret_scan({p: C[p] for p in attached}, values, EVIDENCE)

    # A warning, not a stop: a Windows user path in a file added or changed since PATH_BASE
    changed = git("diff", "--name-only", "-z", "--no-renames", "--diff-filter=d", PATH_BASE, C.id).decode("utf-8").split("\0")[:-1]
    user_paths = [p for p in changed if p in C.oid and USER_PATH.search(C[p])]

    home = [p for p in attached if USER_PATH.search(C[p])]   # information only (H-OPS-177)

    # Archives, from C, with no line-ending conversion
    archive = lambda paths: git("-c", "core.autocrlf=false", "-c", "core.eol=lf", "archive", "--format=tar", C.id, "--", *paths)
    tars = []
    for name, paths, secs in ((TARS[0], sections[2] + sections[3] + sections[4], (2, 3, 4)), (TARS[1], EVIDENCE, (5,))):
        data = archive(paths)
        check_tar(name, data, {p: H[p] for s in secs for p in sections[s]})
        tars.append((name, data))

    # The manifest
    size = lambda ps: sum(len(C[p]) for p in ps)
    singles = [p for s in sections[:2] for p in s]
    L = ([TRIAL, ""] if args.trial else []) + ["# Deposit manifest", "",
         f"- **Repository:** {REPO_URL}",
         "- **Hashes:** every sha256 is of the file in the tree at the commit that adds this manifest.",
         f"- **Source commit of the archives (C):** `{C.id}`. The commit that adds this manifest is the next one, and it changes only `{OUTPUT}`, so every other file is the same at both.",
         f"- **Generator:** `{SELF}`, sha256 `{sha(C[SELF])}`.",
         "- **Specification:** " + "; ".join(f"`{p}`, sha256 `{h}`" for p, h in SPEC.items())
         + "; with the rulings of " + ", ".join(f"`{p}`" for p in AMENDED) + ".",
         f"- **Generated:** {args.generated_utc}, with {git('version').decode().strip()}. All bytes are read from git objects at C.",
         f"- **Secret check:** every attached file was compared with the values of this project's credentials file. One variable is exempt, by name: `{EXEMPT[0]}`, "
         f"the venue's public endpoint, which is not a credential. Its value is asserted to be one ({assertion}). Any other match would have stopped the generator.",
         "- This manifest does not list itself. The OSF form names its commit.", "",
         "| Section | Files | Bytes |", "|---|--:|--:|"]
    L += [f"| {i}. {n} | {len(s)} | {size(s):,} |" for i, (n, s) in enumerate(zip(NAMES, sections), 1)]
    L += [f"| **Total** | **{len(attached)}** | **{size(attached):,}** |", "", "## Upload set", "",
          f"Ten files are uploaded. Nine are listed here, in upload order; this manifest is uploaded after the {len(singles)} single files and before the archives. "
          f"Archive `{TARS[0]}` holds sections 3 to 5 ({sum(COUNTS[2:5])} files), and `{TARS[1]}` holds section 6 ({COUNTS[5]} files), each built uncompressed with "
          "`git -c core.autocrlf=false -c core.eol=lf archive --format=tar`.", "",
          "| File | Source | Bytes | sha256 |", "|---|---|--:|---|"]
    L += [f"| `{p.rsplit('/', 1)[-1]}` | `{p}` | {len(C[p])} | `{H[p]}` |" for p in singles]
    L += [f"| `{n}` | `git archive` of C | {len(d)} | `{sha(d)}` |" for n, d in tars]
    for i, (n, s) in enumerate(zip(NAMES, sections), 1):
        L += ["", f"## {i}. {n}", "", f"{len(s)} files, {size(s):,} bytes.", "", "| Path | Bytes | sha256 |", "|---|--:|---|"]
        L += [f"| `{p}` | {len(C[p])} | `{H[p]}` |" for p in s]
    L += ["", "## Not deposited", "", "| # | Path or rule | sha256 | Reason |", "|--:|---|---|---|",
          f"| 1 | `{OPTIONS[0]}`, rev. 2, {OPTIONS[2]:,} B; not in the tree, held by Research | `{OPTIONS[1]}` | Record of the three options considered on 2026-11-21. "
          "Governing text: `docs/registrations/cohort_refresh_ruling.md` sections 1 to 6, which names it by this hash |"]
    rows = [(n, f"| {n} | `{f}` | `{h}` | {r} |") for n, f, h, r in not_dep] + [(n, f"| {n} | Rule: {p} | none | {r} |") for n, p, r in RULES]
    L += [r for _, r in sorted(rows, key=lambda x: x[0])]
    L += ["", "## Key-shaped strings in saved pages", "",
          "No attached file contains a credential of this project. These saved provider pages contain key-shaped strings that belong to the page's own front end:", ""]
    L += [f"- `{p}`" for p in shaped]
    manifest = ("\n".join(L) + "\n").encode("utf-8")
    if V1_BASE.encode() in manifest or b"\r" in manifest:
        raise Stop("the manifest names the pre-patch v1.json, or has CR line endings")
    uploads = [(p.rsplit("/", 1)[-1], C[p]) for p in singles] + [(OUTPUT.rsplit("/", 1)[-1], manifest)] + tars
    if len({n for n, _ in uploads}) != 10:
        raise Stop("upload names are not ten distinct names")
    facts = {"commit": C.id, "C is on origin/main": landed, "files in research_rulings/, each incorporated or listed": len(C.under(RR)),
             "check 7, evidence changes since landing": "none", "incorporated rulings changed since landing (information)": ", ".join(ruling_edits) or "none",
             "attached files with a Windows user path (information)": "; ".join(home) or "none", "files": len(attached), "bytes": size(attached), "hashes cited": len(hashes), "paths cited": len(cited),
             "directory-manifest rows": listed, "env names compared": len(values), "pages with key shapes": len(shaped),
             f"exemption {EXEMPT[0]}": assertion, "exempt matches": "; ".join(f"{p} ({n})" for p, n in exempt) or "none",
             f"WARNING, Windows user path in files changed since {PATH_BASE[:9]}" if user_paths else f"Windows user paths in the {len(changed)} files changed since {PATH_BASE[:9]}":
                 ", ".join(user_paths) or "none",
             "names cited without a path, neither attached nor listed (not a stop)": ", ".join(sorted(named)) or "none"}
    return manifest, uploads, facts


def main() -> int:
    ap = argparse.ArgumentParser(description="Build the deposit manifest and the upload set.")
    for a, h in (("--v1-sha256", "v1.json's hash as Research signed it off"), ("--generated-utc", "time stamped in the header"),
                 ("--env", "the .env whose values are searched for"), ("--out", "new folder for the ten upload files")):
        ap.add_argument(a, required=True, help=h)
    ap.add_argument("--trial", action="store_true", help="C need not be on origin/main; every output is marked")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        manifest, uploads, facts = build(args)
    except Stop as e:
        print(f"STOP, nothing written. {e}")
        return 1
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, data in uploads:
        with open(out / name, "wb") as f:
            f.write(data)
    if not args.trial:
        with open(OUTPUT, "wb") as f:
            f.write(manifest)
    print("All checks passed.\n  " + "\n  ".join(f"{k}: {v}" for k, v in facts.items()))
    print((TRIAL + "\n" if args.trial else "") + "Filer's checklist, re-read from the output folder, in upload order:")
    bad = 0
    for i, (name, data) in enumerate(uploads, 1):
        got = (out / name).read_bytes()
        bad += got != data
        print(f"{i:>2}  {name:<42} {len(got):>10}  {sha(got)}{'' if got == data else '  DIFFERS'}")
    if args.trial:
        print(TRIAL)
    return 1 if bad or (not args.trial and Path(OUTPUT).read_bytes() != manifest) else 0


if __name__ == "__main__":
    sys.exit(main())
