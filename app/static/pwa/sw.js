/*
 * ARC-3: the service worker (served at /sw.js so it covers the whole site).
 *
 * It caches static files only. Pages and API answers are never cached: they
 * hold the user's health data.
 * - /static/vendor/ (self-hosted MediaPipe, versioned paths, several MB):
 *   cache first, so the camera is quick the second time.
 * - Other static files: network first, the cache only when offline, so a
 *   deploy never runs old JS against new markup (names aren't always hashed).
 */
"use strict";

var CACHE = "fashion-ai-static-v2";
var MAX_ENTRIES = 80;  // old hashed names are trimmed, oldest first

self.addEventListener("install", function () { self.skipWaiting(); });

self.addEventListener("activate", function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.filter(function (k) { return k !== CACHE; }).map(function (k) { return caches.delete(k); }));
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
  if (url.origin !== self.location.origin || url.pathname.indexOf("/static/") !== 0) return;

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
