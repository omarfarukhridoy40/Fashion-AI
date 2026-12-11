/*
 * S8-1 (owner decision 1, 11 December 2026): warm the camera files on the start page.
 *
 * After the page has rendered and the browser is idle, download the MediaPipe bundle,
 * the wasm files and the face model in the background, at low priority, so the camera
 * starts faster when the user picks it. Self-hosted files land in the service worker's
 * cache (cache first for /static/vendor/); CDN files land in the browser's HTTP cache.
 * Skipped when the browser asks to save data (Save-Data / navigator.connection.saveData).
 * Nothing runs until the page is loaded, and a failure only means the camera downloads later.
 */
(function (root, factory) {
  var api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  else api.start(root);
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  // The files FilesetResolver and capture.js ask for (the SIMD build; every phone browser we support has SIMD).
  function urlsFrom(el) {
    if (!el) return [];
    var d = el.dataset || {};
    if (!d.mpBundle || !d.mpWasm || !d.mpModel) return [];
    var wasm = d.mpWasm.replace(/\/$/, "");
    return [d.mpBundle, wasm + "/vision_wasm_internal.js", wasm + "/vision_wasm_internal.wasm", d.mpModel];
  }

  function saveData(nav) {
    var c = nav && nav.connection;
    return !!(c && c.saveData);
  }

  // Download one file after another (low priority), so the page's own requests always come first.
  function warm(urls, fetchFn) {
    return urls.reduce(function (chain, url) {
      return chain.then(function () {
        return fetchFn(url, { priority: "low" })
          .then(function (response) { return response && response.ok ? response.arrayBuffer() : null; })
          .catch(function () { return null; });
      });
    }, Promise.resolve()).then(function () { return urls.length; });
  }

  function start(win) {
    if (!win || !win.document || typeof win.fetch !== "function") return;
    if (saveData(win.navigator)) return;
    var run = function () {
      // The home page has a hidden #mpPreload holder; the skin start page reuses the camera step's own URLs.
      var doc = win.document;
      var urls = urlsFrom(doc.getElementById("mpPreload") || doc.getElementById("cameraStep"));
      if (urls.length) warm(urls, win.fetch.bind(win));
    };
    var idle = function () {
      if (typeof win.requestIdleCallback === "function") win.requestIdleCallback(run, { timeout: 3000 });
      else win.setTimeout(run, 1000);
    };
    if (win.document.readyState === "complete") idle();
    else win.addEventListener("load", idle, { once: true });
  }

  return { urlsFrom: urlsFrom, saveData: saveData, warm: warm, start: start };
});
