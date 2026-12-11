// S8-1: unit tests for static/skin/camera/preload.js (the camera files warmed on the start page).
// Run: node --test app/skin/tests/js/preload.test.js
"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const path = require("node:path");

const P = require(path.join(__dirname, "..", "..", "..", "static", "skin", "camera", "preload.js"));

const holder = (data) => ({ dataset: data });
const URLS = { mpBundle: "/static/vendor/mediapipe/0.10.14/vision_bundle.mjs", mpWasm: "/static/vendor/mediapipe/0.10.14/wasm",
  mpModel: "/static/vendor/mediapipe/0.10.14/face_landmarker.task" };

function fakeWindow({ saveData = false, readyState = "complete", elements = {} } = {}) {
  const fetched = [];
  const listeners = {};
  const win = {
    navigator: { connection: { saveData } },
    document: { readyState, getElementById: (id) => elements[id] || null },
    fetch(url, options) {
      fetched.push({ url, options });
      return Promise.resolve({ ok: true, arrayBuffer: () => Promise.resolve(new ArrayBuffer(1)) });
    },
    requestIdleCallback(fn) { win.idle = fn; },
    addEventListener(name, fn) { listeners[name] = fn; },
    setTimeout(fn) { win.idle = fn; },
  };
  return { win, fetched, listeners };
}

const settle = async (n = 12) => { for (let i = 0; i < n; i++) await new Promise((resolve) => setImmediate(resolve)); };

test("urlsFrom lists the bundle, the SIMD wasm pair and the model", () => {
  assert.deepEqual(P.urlsFrom(holder(URLS)), [
    URLS.mpBundle, URLS.mpWasm + "/vision_wasm_internal.js", URLS.mpWasm + "/vision_wasm_internal.wasm", URLS.mpModel,
  ]);
});

test("urlsFrom handles a trailing slash and missing data", () => {
  assert.equal(P.urlsFrom(holder({ ...URLS, mpWasm: "https://cdn.example/wasm/" }))[1], "https://cdn.example/wasm/vision_wasm_internal.js");
  assert.deepEqual(P.urlsFrom(null), []);
  assert.deepEqual(P.urlsFrom(holder({ mpBundle: "x" })), []);
});

test("nothing is fetched before the page has loaded and the browser is idle", async () => {
  const { win, fetched, listeners } = fakeWindow({ readyState: "loading", elements: { mpPreload: holder(URLS) } });
  P.start(win);
  assert.equal(fetched.length, 0);
  listeners.load();
  assert.equal(fetched.length, 0, "waits for idle time after load");
  win.idle();
  await settle();
  assert.equal(fetched.length, 4);
  assert.ok(fetched.every((f) => f.options.priority === "low"));
});

test("Save-Data turns the pre-load off", async () => {
  const { win, fetched } = fakeWindow({ saveData: true, elements: { mpPreload: holder(URLS) } });
  P.start(win);
  assert.equal(win.idle, undefined);
  await settle();
  assert.equal(fetched.length, 0);
});

test("the skin start page reuses the camera step's URLs", async () => {
  const { win, fetched } = fakeWindow({ elements: { cameraStep: holder(URLS) } });
  P.start(win);
  win.idle();
  await settle();
  assert.equal(fetched.map((f) => f.url)[3], URLS.mpModel);
});

test("files download one after another, and a failure never throws", async () => {
  let active = 0, most = 0;
  const fetchFn = (url) => {
    active += 1; most = Math.max(most, active);
    return new Promise((resolve, reject) => setImmediate(() => {
      active -= 1;
      if (url.endsWith(".wasm")) reject(new Error("offline")); else resolve({ ok: url !== "b", arrayBuffer: () => Promise.resolve(null) });
    }));
  };
  const count = await P.warm(["a", "b", "c.wasm", "d"], fetchFn);
  assert.equal(count, 2, "only a and d loaded: b was not ok, c.wasm failed");
  assert.equal(most, 1);
});

test("files the service worker already holds are not downloaded again", async () => {
  const fetched = [];
  const fetchFn = (url) => { fetched.push(url); return Promise.resolve({ ok: true, arrayBuffer: () => Promise.resolve(null) }); };
  const count = await P.warm(["a", "b"], fetchFn, (url) => Promise.resolve(url === "a"));
  assert.equal(count, 2);
  assert.deepEqual(fetched, ["b"]);
});

test("a 2G link turns the pre-load off; 3G and 4G keep it", () => {
  assert.equal(P.saveData({ connection: { effectiveType: "slow-2g" } }), true);
  assert.equal(P.saveData({ connection: { effectiveType: "2g" } }), true);
  assert.equal(P.saveData({ connection: { effectiveType: "3g" } }), false);
  assert.equal(P.saveData({}), false);
});

test("bodies are streamed to the end, not held whole", async () => {
  let reads = 0;
  const chunks = [{ done: false }, { done: false }, { done: true }];
  const response = { ok: true, body: { getReader: () => ({ read: () => Promise.resolve(chunks[reads++]) }) },
    arrayBuffer: () => { throw new Error("not used"); } };
  assert.equal(await P.drain(response), true);
  assert.equal(reads, 3);
  assert.equal(await P.drain({ ok: false }), false);
});

test("without requestIdleCallback the pre-load waits a second instead", () => {
  const { win } = fakeWindow({ elements: { mpPreload: holder(URLS) } });
  delete win.requestIdleCallback;
  P.start(win);
  assert.equal(typeof win.idle, "function");
});
