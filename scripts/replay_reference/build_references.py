"""Reference requests for the H-RES-28 replay, built on the production runner.

replay_environment_ruling_2026-12-03.md section 1; hub H-OPS-69. With the
production adapter and a dummy key, build every request the replay sends:
117 per Claude arm (39 P-send and 39 P-omit at 20,480, 39 U at 128,000) on the
39 registered send-subset inputs, trading leg. Each request goes to a loopback
endpoint that records its bytes and headers and answers 400; nothing leaves the
runner. Writes one body file per request and manifest.json (each body's sha256,
anthropic-version, any anthropic-beta, content-type) into the output folder.

Same construction as the local bodies (scratchpad replay_claude.py verify):
  P-send: level sent (production), max_tokens 20,480
  P-omit: adapter.level_sent = False, max_tokens 20,480
  U:      level sent, max_tokens 128,000 (anthropic_adapter.REFRESHED_MAX_TOKENS)
File names: <arm>__<set>__<input_id with ':' -> '_'>.json

Usage: python scripts/replay_reference/build_references.py <out_dir>
"""
from __future__ import annotations

import hashlib
import http.server
import importlib.util
import json
import os
import platform
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

SESSIONS = ["2026-11-23", "2026-11-24", "2026-11-25"]
ARMS = {"cb_sonnet": "claude-sonnet-5-5", "cb_opus": "claude-opus-5-5"}
CAP_P, CAP_U = 20_480, 128_000
D_SECONDS = 840.0
CHECKED = ("anthropic-version", "anthropic-beta", "content-type")

captured: dict = {}


class Loopback(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        captured["body"] = self.rfile.read(n)
        captured["headers"] = {k.lower(): v for k, v in self.headers.items()}
        msg = b'{"type":"error","error":{"type":"invalid_request_error","message":"captured"}}'
        self.send_response(400)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(msg)))
        self.end_headers()
        self.wfile.write(msg)

    def log_message(self, *a):
        pass


def main() -> int:
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Loopback)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    os.environ["ANTHROPIC_BASE_URL"] = f"http://127.0.0.1:{srv.server_address[1]}"
    os.environ["ANTHROPIC_API_KEY"] = "sk-dummy-reference"

    spec = importlib.util.spec_from_file_location(
        "calib", ROOT / "scripts" / "calibration" / "calibrate_refreshed_arms.py")
    calib = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(calib)
    import anthropic
    from src.adapters import anthropic_adapter as aa
    from src.adapters import get_adapter

    inputs = calib.send_subset(calib.load_common_set(ROOT / "data" / "prompts", SESSIONS))
    assert len(inputs) == 39, len(inputs)
    for arm in ARMS:   # the same 39 inputs and tick numbers as calibration's sent calls
        cal = [json.loads(l) for l in (ROOT / "docs/ops/calibration_2026-11-25" /
                                       f"{arm}_calls.jsonl").read_text(encoding="utf-8").splitlines()
               if l.strip()]
        sent = {(r["input_id"], r["tick_index"]) for r in cal
                if r["leg"] == "trade" and r["setting"] == "send"}
        assert sent == {(x["input_id"], x["tick_index"]) for x in inputs}, arm

    OUT.mkdir(parents=True, exist_ok=True)
    manifest = []
    for arm, model in ARMS.items():
        for x in inputs:
            for set_name, level, cap in (("P-send", True, CAP_P), ("P-omit", False, CAP_P),
                                         ("U", True, CAP_U)):
                captured.clear()
                aa.REFRESHED_MAX_TOKENS = cap
                a = get_adapter("anthropic", model)
                a.level_sent = level
                a.deadline_at = time.monotonic() + D_SECONDS
                try:
                    a._bounded_call(x["trade"]["system"], x["trade"]["user"], calib.load_images(x))
                except Exception:  # noqa: BLE001 -- the loopback's 400 is expected
                    pass
                body = captured["body"]
                name = f"{arm}__{set_name}__{x['input_id'].replace(':', '_')}.json"
                (OUT / name).write_bytes(body)
                hdr = captured["headers"]
                manifest.append({"arm": arm, "set": set_name, "input_id": x["input_id"],
                                 "file": name, "sha256": hashlib.sha256(body).hexdigest(),
                                 "bytes": len(body),
                                 "headers": {h: hdr.get(h) for h in CHECKED}})
    aa.REFRESHED_MAX_TOKENS = CAP_P
    srv.shutdown()
    env = {"python": platform.python_version(), "anthropic": anthropic.__version__,
           "platform": platform.platform(), "commit": os.environ.get("GITHUB_SHA"),
           "run_id": os.environ.get("GITHUB_RUN_ID")}
    (OUT / "manifest.json").write_text(json.dumps({"environment": env, "requests": manifest},
                                                  indent=1), encoding="utf-8")
    counts = {arm: sum(1 for m in manifest if m["arm"] == arm) for arm in ARMS}
    print(json.dumps({"environment": env, "requests_per_arm": counts}, indent=1))
    return 0 if all(v == 117 for v in counts.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
