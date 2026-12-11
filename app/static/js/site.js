/*
 * ARC-3: small site-wide behaviour, kept out of inline attributes so the
 * Content-Security-Policy can forbid inline script.
 *
 * - <form data-confirm="..."> asks before submitting.
 * - <button data-alert="..."> shows a message.
 * - HD-5: <form data-busy="Sending…" data-slow="..."> (the booking flow): offline, it isn't sent and its
 *   [data-offline-msg] shows; otherwise the button says it is sending (and, after 10 s, that a slow connection
 *   takes a while) and can't be pressed twice. Back/forward restores the button.
 * - Registers the service worker (/sw.js), which caches static files only
 *   (network first, so a deploy never mixes old JS with new markup).
 */
(function () {
  "use strict";

  document.addEventListener("submit", function (event) {
    var form = event.target;
    if (form && form.dataset && form.dataset.confirm && !window.confirm(form.dataset.confirm)) {
      event.preventDefault();
      return;
    }
    if (form && form.dataset && form.dataset.busy && !event.defaultPrevented) busy(form, event);
  });

  var GIVE_UP_MS = 90000;   // HD-5 review M4: a send that never navigates (Stop pressed, cancelled) frees the button again

  function busy(form, event) {
    var note = form.querySelector("[data-offline-msg]");
    if (navigator.onLine === false) {
      event.preventDefault();
      if (note) { note.hidden = false; note.setAttribute("tabindex", "-1"); note.focus(); }
      return;
    }
    if (note) note.hidden = true;
    var button = form.querySelector("button[type=submit]");
    if (!button) return;
    if (button.dataset.sending) { event.preventDefault(); return; }    // no double booking from a double tap
    button.dataset.sending = "1";
    // A later submit handler may still cancel the send: then it isn't sending, so don't show it as busy.
    setTimeout(function () {
      if (event.defaultPrevented) { delete button.dataset.sending; return; }
      button.dataset.label = button.textContent;
      button.textContent = form.dataset.busy;
      button.setAttribute("aria-busy", "true");
      button.classList.add("is-busy");
      var started = Date.now();
      form.dataset.timer = String(setInterval(function () {
        var waited = Date.now() - started;
        if (waited >= GIVE_UP_MS) reset(button);
        else if (waited >= 10000 && form.dataset.slow) button.textContent = form.dataset.slow;
      }, 1000));
    }, 0);
  }

  function reset(button) {
    if (!button.dataset.sending) return;
    clearInterval(Number(button.form && button.form.dataset.timer));
    if (button.dataset.label) button.textContent = button.dataset.label;
    delete button.dataset.sending;
    button.removeAttribute("aria-busy");
    button.classList.remove("is-busy");
  }

  // Coming back to the page (back button, bfcache): the form can be sent again.
  window.addEventListener("pageshow", function () {
    document.querySelectorAll("form[data-busy] button[data-sending]").forEach(reset);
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
