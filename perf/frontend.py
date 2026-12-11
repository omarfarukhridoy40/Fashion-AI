"""
HD-3: what a phone on "Fast 4G" sees, against the production-like perfapp. For each page: bytes transferred and load
time cold (empty cache) and on a repeat visit; and the camera, from tapping "camera" to the first live face hint,
the first time and again (service worker and HTTP cache warm).
Fast 4G as Chrome DevTools defines it: 9 Mbps down, 1.5 Mbps up, 165 ms round trip (60 ms x 2.75 packet-level factor),
CPU slowed 4x (a mid-range Android phone).
Run: docker compose --profile perf run --rm perftools python /perf/frontend.py
"""
import json
import os
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = os.environ.get("PERF_BASE", "http://localhost:8001")    # localhost: a secure context, like https
OUT = Path("/perf/out")
SEED = json.loads((OUT / "accounts.json").read_text())
FAST_4G = {"offline": False, "latency": 165, "downloadThroughput": 9_000_000 / 8, "uploadThroughput": 1_500_000 / 8}
PAGES = [("start", "/"), ("quiz", "/skin/?mode=quiz"), ("result", "/skin/my-routine/"), ("fashion", "/fashion/"),
         ("booking", f"/doctors/{SEED['doctors'][0]}/")]
PHONE = {"viewport": {"width": 360, "height": 800}, "device_scale_factor": 2, "is_mobile": True, "has_touch": True}
READY = "() => { const h = document.querySelector('#camHint'); return h && h.textContent && !/Loading/.test(h.textContent); }"
START_READ_MS = int(os.environ.get("PERF_START_READ_MS", "10000"))   # S8-1: time spent on the start page
FAKE = ["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"]


def throttled(context, page):
    cdp = context.new_cdp_session(page)
    cdp.send("Network.enable")
    cdp.send("Network.emulateNetworkConditions", FAST_4G)
    cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    sizes = {"bytes": 0, "requests": {}, "log": []}

    def received(e):
        r = e["response"]
        sizes["requests"][e["requestId"]] = (r["url"].split("/")[-1][:40], r.get("fromServiceWorker"), r.get("fromDiskCache"),
                                             (r.get("headers") or {}).get("content-encoding", ""))

    def finished(e):
        sizes["bytes"] += e.get("encodedDataLength", 0)
        name, sw, disk, enc = sizes["requests"].get(e["requestId"], ("?", None, None, ""))
        if e.get("encodedDataLength", 0) > 50_000 or sw or disk:
            sizes["log"].append(f"{name} {round(e.get('encodedDataLength', 0) / 1024)}KB sw={sw} disk={disk} {enc}")
    cdp.on("Network.responseReceived", received)
    cdp.on("Network.loadingFinished", finished)
    return sizes


def load(page, sizes, path):
    sizes["bytes"] = 0
    page.goto(BASE + path, wait_until="load")
    page.wait_for_timeout(300)
    timing = page.evaluate("() => { const n = performance.getEntriesByType('navigation')[0]; "
                           "return {load: n.loadEventEnd, fcp: (performance.getEntriesByName('first-contentful-paint')[0] || {}).startTime}; }")
    return {"load_ms": round(timing["load"]), "fcp_ms": round(timing["fcp"] or 0), "kb": round(sizes["bytes"] / 1024)}


def context_for(browser, account, **options):
    context = browser.new_context(**PHONE, **options)
    context.add_cookies([{"name": "sessionid", "value": account["session"], "url": BASE},
                         {"name": "django_language", "value": "en", "url": BASE}])
    return context


def main():
    account = SEED["accounts"][-1]
    results = {"profile": "Fast 4G (9/1.5 Mbps, 165 ms RTT), CPU 4x, 360x800 phone", "pages": {}, "camera": {}}
    with sync_playwright() as p:
        browser = p.chromium.launch(args=FAKE)
        for name, path in PAGES:
            context = context_for(browser, account)
            page = context.new_page()
            sizes = throttled(context, page)
            cold = load(page, sizes, path)
            repeat = load(page, sizes, path)
            results["pages"][name] = {"path": path, "cold": cold, "repeat": repeat}
            context.close()

        # Camera: from the tap on "camera" to the first live hint (model loaded, video playing, first frame checked).
        # First time: service worker blocked, so every byte crosses the throttled network (a service worker's own
        # downloads bypass the page's throttling and its byte count). Repeat: service worker on and already warm.
        def camera(context, warm):
            page = context.new_page()
            sizes = throttled(context, page)
            if warm:
                page.goto(BASE + "/skin/", wait_until="load")
                page.wait_for_timeout(1500)                # the service worker installs and takes control
                page.click('[data-mode="camera"]')
                page.wait_for_function(READY, timeout=120000)
            page.goto(BASE + "/skin/", wait_until="load")
            sizes["bytes"], sizes["log"] = 0, []
            started = time.monotonic()
            page.click('[data-mode="camera"]')
            page.wait_for_function(READY, timeout=120000)
            result = {"ready_ms": round((time.monotonic() - started) * 1000), "kb": round(sizes["bytes"] / 1024),
                      "hint": page.text_content("#camHint"), "big_or_cached": sizes["log"],
                      "self_hosted": "/static/vendor/" in (page.get_attribute("#cameraStep", "data-mp-wasm") or "")}
            context.close()
            return result

        # S8-1: a first visit that opens the skin start page, reads it for START_READ_MS, then taps "camera".
        # "before" emulates Save-Data, which turns the pre-load off (the behaviour before S8-1); "after" lets
        # preload.js warm the files while the start page is open. Service worker blocked in both (its downloads would skip the
        # page's throttling), so the pre-load lands in the HTTP cache; on a real phone it lands in the service worker's cache.
        def camera_after_start(context, preload):
            if not preload:
                context.add_init_script("Object.defineProperty(navigator, 'connection', {value: {saveData: true}});")
            page = context.new_page()
            sizes = throttled(context, page)
            page.goto(BASE + "/skin/", wait_until="load")
            page.wait_for_timeout(START_READ_MS)
            sizes["bytes"], sizes["log"] = 0, []
            started = time.monotonic()
            page.click('[data-mode="camera"]')
            page.wait_for_function(READY, timeout=120000)
            result = {"ready_ms": round((time.monotonic() - started) * 1000), "kb_after_tap": round(sizes["bytes"] / 1024),
                      "start_page_read_ms": START_READ_MS}
            context.close()
            return result

        results["camera"]["start_page_before_s8_1"] = camera_after_start(context_for(browser, account, service_workers="block"), preload=False)
        results["camera"]["start_page_after_s8_1"] = camera_after_start(context_for(browser, account, service_workers="block"), preload=True)
        results["camera"]["first"] = camera(context_for(browser, account, service_workers="block"), warm=False)
        results["camera"]["repeat"] = camera(context_for(browser, account), warm=True)
        browser.close()
    OUT.mkdir(exist_ok=True)
    (OUT / "frontend.json").write_text(json.dumps(results, indent=1))
    json.dump(results, sys.stdout, indent=1)


if __name__ == "__main__":
    main()
