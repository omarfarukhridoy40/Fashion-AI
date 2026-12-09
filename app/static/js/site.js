/*
 * ARC-3: small site-wide behaviour, kept out of inline attributes so the
 * Content-Security-Policy can forbid inline script.
 *
 * - <form data-confirm="..."> asks before submitting.
 * - <button data-alert="..."> shows a message.
 * - Registers the service worker (/sw.js), which caches static files only
 *   (network first, so a deploy never mixes old JS with new markup).
 */
(function () {
  "use strict";

  document.addEventListener("submit", function (event) {
    var form = event.target;
    if (form && form.dataset && form.dataset.confirm && !window.confirm(form.dataset.confirm)) {
      event.preventDefault();
    }
  });

  document.addEventListener("click", function (event) {
    var el = event.target && event.target.closest ? event.target.closest("[data-alert]") : null;
    if (el) window.alert(el.dataset.alert);
  });

  if ("serviceWorker" in navigator && window.isSecureContext) {
    window.addEventListener("load", function () {
      navigator.serviceWorker.register("/sw.js").catch(function () { /* offline caching is optional */ });
    });
  }
})();
