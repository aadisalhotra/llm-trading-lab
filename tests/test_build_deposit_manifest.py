"""scripts/build_deposit_manifest.py: the checks that must fail closed (H-RES-108 section 2.3, H-RES-109)."""
import base64
import importlib.util
import io
import subprocess
import sys
import tarfile
import urllib.parse
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_deposit_manifest", ROOT / "scripts/build_deposit_manifest.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

VALUE = b"Zq7+not/a-real=key_0123"
PAGES = ["docs/ops/pages/"]


@pytest.mark.parametrize("blob", [VALUE, urllib.parse.quote_from_bytes(VALUE, safe="").encode(),
                                  *[base64.b64encode(b"x" * n + VALUE + b"tail") for n in range(6)],
                                  *[base64.urlsafe_b64encode(b"x" * n + VALUE) for n in range(6)]])
def test_secret_scan_stops_on_every_encoding_and_never_prints_the_value(blob):
    with pytest.raises(m.Stop) as e:
        m.secret_scan({"a.txt": b"before " + blob + b" after"}, {"SOME_KEY": VALUE}, PAGES)
    assert "a.txt (SOME_KEY)" in str(e.value) and VALUE.decode() not in str(e.value)


def test_secret_scan_lists_page_keys_and_stops_on_a_key_shape_elsewhere():
    shape = b"AIza" + b"A" * 35
    assert m.secret_scan({"docs/ops/pages/p.html": shape, "b": b""}, {"K": VALUE}, PAGES) == (["docs/ops/pages/p.html"], [])
    for path in ("docs/ops/pages/p.json", "docs/p.html"):
        with pytest.raises(m.Stop):
            m.secret_scan({path: shape}, {"K": VALUE}, PAGES)
    with pytest.raises(m.Stop):
        m.secret_scan({"a": b""}, {}, PAGES)


def test_only_the_public_endpoint_is_exempt_by_name_and_it_is_reported():
    url = b"https://endpoint.example/v2"
    assert m.EXEMPT == ("ALPACA_BASE_URL",)
    assert m.secret_scan({"led.json": b"x " + url}, {"ALPACA_BASE_URL": url, "K": VALUE}, PAGES) == ([], [("led.json", "ALPACA_BASE_URL")])
    for values in ({"HEARTBEAT_URL": url}, {"ALPACA_BASE_URL": url, "OTHER": url}):
        with pytest.raises(m.Stop):
            m.secret_scan({"led.json": url}, values, PAGES)


@pytest.mark.parametrize("value", ["https://paper-api.alpaca.markets", "https://api.alpaca.markets/v2", "https://alpaca.markets"])
def test_exempt_value_must_be_the_public_endpoint(value):
    assert m.check_exemption({"ALPACA_BASE_URL": value.encode()}).endswith("passed")


@pytest.mark.parametrize("value", ["PKSECRET0123456789ABCD", "https://example.com/alpaca.markets", "https://notalpaca.markets",
                                   "https://alpaca.markets.example.com", "http://paper-api.alpaca.markets", "https://u:p@paper-api.alpaca.markets",
                                   "https://paper-api.alpaca.markets/?key=abc", "https://[bad"])
def test_any_other_value_under_the_exempt_name_stops_and_is_not_printed(value):
    with pytest.raises(m.Stop) as e:
        m.check_exemption({"ALPACA_BASE_URL": value.encode()})
    assert value not in str(e.value)
    with pytest.raises(m.Stop):
        m.check_exemption({"OTHER": b"x" * 20})


def test_the_may_pdf_and_the_assembly_rulings_are_listed_not_attached():
    by_path = {p: (n, why) for n, paths, why in m.NOT_DEPOSITED for p in paths}
    may = "reports/monthly/2026-05/"
    assert by_path[may + "May_2026_Monthly_Report_rev2.pdf"] == by_path[may + "data_layer.json"]
    assert by_path[may + "data_layer.json"][0] == 11
    assembly = [p for p, (n, why) in by_path.items() if n >= 14 and why == m.ASSEMBLY]
    assert [p.split("/")[-1][:9] for p in assembly] == ["h_res_108", "h_res_109", "h_res_110", "h_res_115", "h_res_116", "h_res_118"]
    attached = {*m.TEXTS, *m.DERIVED, *m.RELIED}
    assert not attached & set(by_path)


@pytest.mark.parametrize("text,hit", [(b"C:" + rb"\Users\someone\x", True), (b'"C:' + rb'\\Users\\someone\\x"', True), (b"c:" + b"/Users/someone", True),
                                      (b"C:/Windows/System32", False), (b"/home/runner/work", False), (b"AC:Users", False)])
def test_user_path_pattern(text, hit):
    assert bool(m.USER_PATH.search(text)) is hit


def test_env_values_compare_short_account_numbers_but_not_other_short_values(tmp_path):
    f = tmp_path / "env"
    f.write_text("# c\nVENUE_ACCOUNT=AB12345\nSMTP_PORT=587\nSHORT=abc12345\nLIST=one@example.com,two@example.com\n", encoding="utf-8")
    # a list is compared whole and item by item; LIST's items are 15 characters, under the limit of 16
    assert set(m.env_values(f)) == {"VENUE_ACCOUNT", "LIST"}


def _tar(files):
    b = io.BytesIO()
    with tarfile.open(fileobj=b, mode="w") as t:
        for name, data in files:
            i = tarfile.TarInfo(name)
            i.size = len(data)
            t.addfile(i, io.BytesIO(data))
    return b.getvalue()


def test_archive_members_must_equal_the_rows():
    rows = {"a": m.sha(b"1\n"), "b": m.sha(b"2\n")}
    m.check_tar("t", _tar([("a", b"1\n"), ("b", b"2\n")]), rows)
    for files in ([("a", b"1\n")], [("a", b"1\r\n"), ("b", b"2\n")], [("a", b"1\n"), ("b", b"2\n"), ("c", b"3")],
                  [("a", b"1\n"), ("a", b"1\n"), ("b", b"2\n")]):
        with pytest.raises(m.Stop):
            m.check_tar("t", _tar(files), rows)


def test_table_rejects_a_row_it_cannot_read():
    good = "### T\n\n| Path | Title | sha256 |\n|---|---|---|\n| `docs/a.md` | A | b | `" + "0" * 64 + "` |\n\n## Next\n| `docs/z.md` | Z | `" + "1" * 64 + "` |\n"
    assert m.table(good, "### T") == {"docs/a.md": "0" * 64}
    with pytest.raises(m.Stop):
        m.table(good.replace("0" * 64, "0" * 63), "### T")


def test_citations_skip_urls_and_ellipses_and_resolve_links():
    class Tree:
        oid, dirs = {"docs/a.md": "", "src/x.py": ""}, {"docs", "src"}
    text = "`docs/a.md` `src/x.py:12` `docs/gone.md` `docs/…/b.md` `https://x.y/docs/a.md` [l](../src/x.py) `v9.json` `a b/c.md`"
    assert m.citations("docs/t.md", text, Tree) == ({"docs/a.md", "src/x.py", "docs/gone.md"}, {"v9.json"})


def test_v1_hash_is_required():
    r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts/build_deposit_manifest.py"), "--generated-utc", "2026-12-20T00:00:00Z",
                        "--env", "x", "--out", "y"], capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 2 and "--v1-sha256" in r.stderr
