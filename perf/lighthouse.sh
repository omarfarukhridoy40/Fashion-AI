#!/bin/sh
# HD-3: Lighthouse mobile (its default: simulated slow 4G, 4x CPU, Moto G Power screen) on the five pages.
# Signed-in pages get the seeded session cookie. Summary in perf/out/lighthouse.json; full reports in perf/out/lh-*.json.
set -e
BASE=${PERF_BASE:-http://localhost:8001}
SESSION=$(python3 -c "import json;print(json.load(open('/perf/out/accounts.json'))['accounts'][0]['session'])")
DOCTOR=$(python3 -c "import json;print(json.load(open('/perf/out/accounts.json'))['doctors'][0])")
CHROME_PATH=$(python3 -c "from playwright.sync_api import sync_playwright as s; p=s().start(); print(p.chromium.executable_path); p.stop()")
export CHROME_PATH
for entry in "start /" "quiz /skin/?mode=quiz" "result /skin/my-routine/" "fashion /fashion/" "booking /doctors/$DOCTOR/"; do
  name=${entry%% *}; path=${entry#* }
  lighthouse "$BASE$path" --quiet --output=json --output-path="/perf/out/lh-$name.json" \
    --only-categories=performance,accessibility,best-practices \
    --extra-headers="{\"Cookie\": \"sessionid=$SESSION; django_language=en\"}" \
    --chrome-flags="--headless=new --no-sandbox --disable-dev-shm-usage" || echo "lighthouse failed on $name"
done
python3 - <<'PY'
import json, glob, os
out = {}
for f in sorted(glob.glob("/perf/out/lh-*.json")):
    r = json.load(open(f)); a = r["audits"]
    out[os.path.basename(f)[3:-5]] = {
        "url": r["finalDisplayedUrl"],
        "performance": round(r["categories"]["performance"]["score"] * 100),
        "accessibility": round(r["categories"]["accessibility"]["score"] * 100),
        "best_practices": round(r["categories"]["best-practices"]["score"] * 100),
        "fcp_s": round(a["first-contentful-paint"]["numericValue"] / 1000, 2),
        "lcp_s": round(a["largest-contentful-paint"]["numericValue"] / 1000, 2),
        "tbt_ms": round(a["total-blocking-time"]["numericValue"]),
        "cls": round(a["cumulative-layout-shift"]["numericValue"], 3),
        "kb": round(a["total-byte-weight"]["numericValue"] / 1024),
        "render_blocking": [i["url"].split("/")[-1][:50] for i in a.get("render-blocking-resources", {}).get("details", {}).get("items", [])],
    }
json.dump(out, open("/perf/out/lighthouse.json", "w"), indent=1)
print(json.dumps(out, indent=1))
PY
