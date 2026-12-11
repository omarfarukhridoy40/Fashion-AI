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

  // Save-Data, or a 2G link where the download would compete with the page itself (the owner: data cost is not a concern).
  function saveData(nav) {
    var c = nav && nav.connection;
    return !!(c && (c.saveData || /(^|-)2g$/.test(c.effectiveType || "")));
  }

  // Read the body to the end so the HTTP cache keeps it, without holding several MB in memory at once.
  function drain(response) {
    if (!response || !response.ok) return Promise.resolve(false);
    if (response.body && typeof response.body.getReader === "function") {
      var reader = response.body.getReader();
      var next = function () { return reader.read().then(function (r) { return r.done ? true : next(); }); };
      return next();
    }
    return response.arrayBuffer().then(function () { return true; });
  }

  // Download one file after another (low priority), so the page's own requests always come first.
  // Files the service worker already holds are skipped. Resolves to the number of files now warm.
  function warm(urls, fetchFn, cached) {
    var ok = 0;
    var have = cached || function () { return Promise.resolve(false); };
    return urls.reduce(function (chain, url) {
      return chain.then(function () {
        return have(url).then(function (hit) {
          if (hit) return true;
          return fetchFn(url, { priority: "low" }).then(drain);
        }).then(function (done) { if (done) ok += 1; }, function () { /* a later download covers it */ });
      });
    }, Promise.resolve()).then(function () { return ok; });
  }

  function start(win) {
    if (!win || !win.document || typeof win.fetch !== "function") return;
    if (saveData(win.navigator)) return;
    var run = function () {
      // The home page has a hidden #mpPreload holder; the skin start page reuses the camera step's own URLs.
      var doc = win.document;
      var urls = urlsFrom(doc.getElementById("mpPreload") || doc.getElementById("cameraStep"));
      var cached = win.caches && typeof win.caches.match === "function"
        ? function (url) { return win.caches.match(url).then(Boolean, function () { return false; }); }
        : null;
      if (urls.length) warm(urls, win.fetch.bind(win), cached);
    };
    var idle = function () {
      if (typeof win.requestIdleCallback === "function") win.requestIdleCallback(run, { timeout: 3000 });
      else win.setTimeout(run, 1000);
    };
    if (win.document.readyState === "complete") idle();
    else win.addEventListener("load", idle, { once: true });
  }

  return { urlsFrom: urlsFrom, saveData: saveData, drain: drain, warm: warm, start: start };
});
