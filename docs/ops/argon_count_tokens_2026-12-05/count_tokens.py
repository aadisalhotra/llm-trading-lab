"""H-RES-40 section 1.2 (hub H-OPS-80 item (b)): three countTokens requests on
the lock, input 20261124T143319Z:gpt, trading leg.

  B  the contents exactly as the lock's adapter built them (main's Gemini
     adapter, google-genai 2.33.0; reqcap3/prod_cb_argon_trade.json): the image
     part spelled inlineData.mime_type
  A  B with that one key spelled as calibration's client did, inlineData.mimeType
  C  B with the image part removed

Sent as raw HTTP with the lock's httpx, because the SDK would re-serialize the
body and normalize A's spelling away. countTokens generates nothing.

Checks before any request (temperature_honoured_or_ignored_method section 4):
the URL's base and API version equal the lock SDK's own defaults for this
model (the production generateContent URL differs only in the method suffix);
A and B are byte-identical apart from the one key; C equals B with the image
part removed and nothing else. Authentication (x-goog-api-key) is never
recorded; user-agent and x-goog-api-client are telemetry and excluded.

Usage: python count_tokens.py <prod capture json> <out dir>
"""
import copy, hashlib, json, sys
from datetime import datetime, timezone
from pathlib import Path
REPO = Path(r"C:\Users\Aadi\projects\llm-trading-lab")
sys.path.insert(0, str(REPO))
from src.config_loader import load_env
import httpx
from google import genai
from google.genai import _api_client

cap, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
prod = json.loads(cap.read_text(encoding="utf-8"))
assert prod["mode"] == "prod" and prod["arm"] == "cb_argon" and prod["leg"] == "trade" \
    and prod["input_id"] == "20261124T143319Z:gpt" and prod["sdk"]["google-genai"] == genai.__version__
contents = prod["parsed"]["contents"]

def dump(o):
    return json.dumps(o, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

B = {"contents": contents}
img = [(i, j) for i, c in enumerate(contents) for j, p in enumerate(c["parts"]) if "inlineData" in p]
assert len(img) == 1, img
i, j = img[0]
assert set(contents[i]["parts"][j]["inlineData"]) == {"mime_type", "data"}
A = copy.deepcopy(B)
d = A["contents"][i]["parts"][j]["inlineData"]
A["contents"][i]["parts"][j]["inlineData"] = {("mimeType" if k == "mime_type" else k): v for k, v in d.items()}
C = copy.deepcopy(B)
del C["contents"][i]["parts"][j]
bA, bB, bC = dump(A), dump(B), dump(C)
# Proof: A differs from B by the one key, nothing else.
assert bB.count(b'"mime_type"') == 1 and bA.count(b'"mimeType"') == 1
assert bA.replace(b'"mimeType"', b'"mime_type"') == bB
# Proof: C is B without the image part, nothing else.
part = dump(B["contents"][i]["parts"][j])
assert bB.replace(part + b",", b"", 1) == bC or bB.replace(b"," + part, b"", 1) == bC
assert len(C["contents"][i]["parts"]) == len(B["contents"][i]["parts"]) - 1

# The URL: base and API version from the lock SDK's own defaults.
http_opts = _api_client.BaseApiClient(api_key="unused-for-url")._http_options
base, version = http_opts.base_url.rstrip("/"), http_opts.api_version
url = f"{base}/{version}/models/gemini-4-argon:countTokens"
assert url == "https://generativelanguage.googleapis.com/v1beta/models/gemini-4-argon:countTokens", url
assert prod["path"] == f"/{version}/models/gemini-4-argon:generateContent"

load_env()
import os
key = os.environ["GOOGLE_API_KEY"]
results = {}
with httpx.Client(timeout=120) as client:
    for name, body in (("A", bA), ("B", bB), ("C", bC)):
        sent_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        req = client.build_request("POST", url, content=body,
                                   headers={"Content-Type": "application/json", "x-goog-api-key": key})
        r = client.send(req)
        recorded = {k: v for k, v in req.headers.items()
                    if k.lower() not in ("x-goog-api-key", "user-agent", "x-goog-api-client")}
        (out / f"request_{name}.json").write_bytes(body)
        (out / f"response_{name}.json").write_bytes(r.content)
        results[name] = {"sent_utc": sent_at, "url": str(req.url), "method": req.method,
                         "headers_recorded": recorded, "status": r.status_code,
                         "request_sha256": hashlib.sha256(body).hexdigest(), "request_bytes": len(body),
                         "response": r.json() if r.headers.get("content-type", "").startswith("application/json") else r.text[:500]}
tot = {n: (v["response"] or {}).get("totalTokens") if isinstance(v["response"], dict) else None for n, v in results.items()}
rule = ("1: A == B and C < both -> section 4.1, no replay" if tot["A"] == tot["B"] and None not in tot.values() and tot["C"] < tot["B"]
        else "2: A != B -> STOP" if tot["A"] != tot["B"]
        else "3: C == B -> STOP (blind)" if tot["C"] == tot["B"] else "other -> STOP")
summary = {"rule": "h_res_40_argon_and_comparison_ruling_2026-12-05.md section 1.2",
           "input_id": prod["input_id"], "environment": {"python": sys.version.split()[0],
           "google-genai (URL defaults)": genai.__version__, "httpx": httpx.__version__},
           "url": url, "production_generate_path": prod["path"],
           "checks": {"A_differs_from_B_only_in_the_key": True, "C_is_B_without_the_image_part": True,
                      "url_base_and_version_from_lock_sdk": True},
           "requests": results, "totals": tot, "outcome": rule}
(out / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
print(json.dumps({"totals": tot, "status": {n: v["status"] for n, v in results.items()},
                  "details": {n: (v["response"] or {}).get("promptTokensDetails") if isinstance(v["response"], dict) else v["response"] for n, v in results.items()},
                  "outcome": rule}, indent=1))
