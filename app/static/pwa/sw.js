/*
 * ARC-3: the service worker (served at /sw.js so it covers the whole site).
 *
 * It caches static files only: CSS, JS, icons and the self-hosted MediaPipe
 * files (several MB, so the camera is quick the second time). Pages and API
 * answers are never cached: they hold the user's health data.
 */
"use strict";

var CACHE = "fashion-ai-static-v1";

self.addEventListener("install", function () { self.skipWaiting(); });

self.addEventListener("activate", function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.filter(function (k) { return k !== CACHE; }).map(function (k) { return caches.delete(k); }));
    }).then(function () { return self.clients.claim(); })
  );
});

self.addEventListener("fetch", function (event) {
  var request = event.request;
  if (request.method !== "GET") return;
  var url = new URL(request.url);
  if (url.origin !== self.location.origin || url.pathname.indexOf("/static/") !== 0) return;

  if (url.pathname.indexOf("/static/vendor/") === 0) {
    // Versioned paths: cache first.
    event.respondWith(caches.open(CACHE).then(function (cache) {
      return cache.match(request).then(function (hit) {
        return hit || fetch(request).then(function (response) {
          if (response.ok) cache.put(request, response.clone());
          return response;
        });
      });
    }));
    return;
  }

  // Other static files: answer from the cache at once, refresh it in the background.
  event.respondWith(caches.open(CACHE).then(function (cache) {
    return cache.match(request).then(function (hit) {
      var refresh = fetch(request).then(function (response) {
        if (response.ok) cache.put(request, response.clone());
        return response;
      }).catch(function () { return hit; });
      return hit || refresh;
    });
  }));
});
