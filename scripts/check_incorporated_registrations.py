"""Check (or emit) the incorporated-registrations table of docs/PRE_REGISTRATION.md, section 3.11.

The table lists every Markdown file under docs/amendments/ and docs/registrations/ with its first
level-1 heading and its sha256. This script recomputes all three from the tree.

usage:
  check_incorporated_registrations.py REPO           verify the table against the tree; exit 1 on any difference
  check_incorporated_registrations.py REPO --emit    print the table rows the tree implies

Standard library only. Reads files; writes nothing.
"""
import hashlib
import pathlib
import sys

DIRS = ("docs/amendments", "docs/registrations")
HEADING = "### 3.11 Incorporated registrations"
PREREG = "docs/PRE_REGISTRATION.md"


def title_of(text: str) -> str:
    for line in text.split("\n"):
        if line.startswith("# "):
            return line[2:].strip()
    raise ValueError("no level-1 heading")


def tree_rows(repo: pathlib.Path) -> list[tuple[str, str, str]]:
    rows = []
    for d in DIRS:
        for path in sorted((repo / d).glob("*.md")):
            data = path.read_bytes()
            rows.append((f"{d}/{path.name}", title_of(data.decode("utf-8")), hashlib.sha256(data).hexdigest()))
    return rows


def render(rows: list[tuple[str, str, str]]) -> str:
    out = ["| Path | Title | sha256 |", "|---|---|---|"]
    out += [f"| `{p}` | {t} | `{h}` |" for p, t, h in rows]
    return "\n".join(out)


def table_rows(repo: pathlib.Path) -> list[tuple[str, str, str]]:
    text = (repo / PREREG).read_text(encoding="utf-8")
    if text.count(HEADING) != 1:
        raise SystemExit(f"{PREREG}: expected exactly one '{HEADING}', found {text.count(HEADING)}")
    rows = []
    for line in text.split(HEADING, 1)[1].split("\n"):
        if line.startswith("## ") or line.startswith("### ") or line.strip() == "---":
            break
        if not line.startswith("| `docs/"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
        if len(cells) != 3:
            raise SystemExit(f"unparseable table row: {line[:80]}")
        rows.append((cells[0].strip("`"), cells[1], cells[2].strip("`")))
    return rows


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    repo = pathlib.Path(sys.argv[1])
    tree = tree_rows(repo)
    if "--emit" in sys.argv[2:]:
        print(render(tree))
        return 0
    table = table_rows(repo)
    in_tree = {p: (t, h) for p, t, h in tree}
    in_table = {p: (t, h) for p, t, h in table}
    problems = []
    if len(in_table) != len(table):
        problems.append("a path is listed more than once")
    for p in sorted(set(in_tree) - set(in_table)):
        problems.append(f"not in the table: {p}")
    for p in sorted(set(in_table) - set(in_tree)):
        problems.append(f"in the table, not in the tree: {p}")
    for p in sorted(set(in_tree) & set(in_table)):
        if in_tree[p][1] != in_table[p][1]:
            problems.append(f"sha256 differs: {p} (tree {in_tree[p][1][:16]}, table {in_table[p][1][:16]})")
        if in_tree[p][0] != in_table[p][0]:
            problems.append(f"title differs: {p}")
    if [p for p, _, _ in table] != sorted(in_table):
        problems.append("rows are not in path order")
    for line in problems:
        print("FAIL  " + line)
    print(f"{len(table)} rows in the table, {len(tree)} files in the tree, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
