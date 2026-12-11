/*
 * ARC-3: the service worker (served at /sw.js so it covers the whole site).
 *
 * It caches static files only. Pages and API answers are never cached: they
 * hold the user's health data.
 * - /static/vendor/ (self-hosted MediaPipe, versioned paths, several MB):
 *   cache first, so the camera is quick the second time.
 * - Other static files: network first, the cache only when offline, so a
 *   deploy never runs old JS against new markup (names aren't always hashed).
 * - HD-5: a page (navigation) that can't load shows /offline/, the one page
 *   kept at install. It is the same for everyone and holds no user data.
 *   Pages are still never stored.
 */
"use strict";

var CACHE = "fashion-ai-static-v3";
var OFFLINE_URL = "/offline/";
var OFFLINE_CACHE = "fashion-ai-offline-v1";   // the offline page and its stylesheet, never trimmed
var MAX_ENTRIES = 80;  // old hashed names are trimmed, oldest first

// The offline page and its own stylesheet (a hashed name), so it looks right with no network.
function keepOfflinePage() {
  return caches.open(OFFLINE_CACHE).then(function (cache) {
    return fetch(new Request(OFFLINE_URL, { cache: "reload" })).then(function (response) {
      if (!cacheable(response)) throw new Error("offline page " + response.status);
      return response.clone().text().then(function (html) {
        var sheets = (html.match(/href="\/static\/[^"]+\.css"/g) || []).map(function (m) { return m.slice(6, -1); });
        return cache.put(OFFLINE_URL, response).then(function () { return cache.addAll(sheets); });
      });
    });
  });
}

self.addEventListener("install", function (event) {
  event.waitUntil(keepOfflinePage().catch(function () { /* kept later, on the next page that loads */ })
    .then(function () { return self.skipWaiting(); }));
});

self.addEventListener("activate", function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.filter(function (k) { return k !== CACHE && k !== OFFLINE_CACHE; }).map(function (k) { return caches.delete(k); }));
    }).then(function () { return self.clients.claim(); })
  );
});

function cacheable(response) {
  // Full same-origin answers only (a 206 range answer can't be stored).
  return response && response.status === 200 && response.type === "basic";
}

function store(request, response) {
  return caches.open(CACHE).then(function (cache) {
    return cache.put(request, response).then(function () {
      return cache.keys().then(function (keys) {
        var extra = keys.length - MAX_ENTRIES;
        var old = keys.filter(function (k) { return k.url.indexOf("/static/vendor/") === -1; }).slice(0, Math.max(0, extra));
        return Promise.all(old.map(function (k) { return cache.delete(k); }));
      });
    });
  }).catch(function () { /* a full or failing cache only costs a download next time */ });
}

self.addEventListener("fetch", function (event) {
  var request = event.request;
  if (request.method !== "GET" || request.headers.has("range")) return;
  var url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  if (request.mode === "navigate") {
    // Always the network; the kept offline page only when there is none. HD-5 review M3: if it wasn't kept at
    // install (a failed fetch then), keep it now, after a page has loaded.
    event.respondWith(fetch(request).then(function (response) {
      event.waitUntil(caches.match(OFFLINE_URL).then(function (hit) { return hit || keepOfflinePage(); }).catch(function () {}));
      return response;
    }, function () {
      return caches.match(OFFLINE_URL).then(function (hit) { return hit || Response.error(); });
    }));
    return;
  }
  if (url.pathname.indexOf("/static/") !== 0) return;

  if (url.pathname.indexOf("/static/vendor/") === 0) {
    event.respondWith(caches.match(request).then(function (hit) {
      if (hit) return hit;
      return fetch(request).then(function (response) {
        if (cacheable(response)) event.waitUntil(store(request, response.clone()));
        return response;
      });
    }).catch(function () { return Response.error(); }));
    return;
  }

  event.respondWith(fetch(request).then(function (response) {
    if (cacheable(response)) event.waitUntil(store(request, response.clone()));
    return response;
  }).catch(function () {
    return caches.match(request).then(function (hit) { return hit || Response.error(); });
  }));
});
