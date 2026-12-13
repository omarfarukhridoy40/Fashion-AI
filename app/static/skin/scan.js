/*
 * SC-2: label scan. The photo is read here, in the browser, with Tesseract.js (English); it is never sent anywhere.
 * The read text goes into the "Edit text" box, and only that text is posted when the user presses Check.
 * Tesseract is loaded only when a photo is chosen (self-hosted under /static/vendor/tesseract/ once fetched, else the CDN).
 */
(function () {
  "use strict";
  var box = document.getElementById("sc-scan");
  var input = document.getElementById("sc-photo");
  var text = document.getElementById("sc-text");
  var status = document.getElementById("sc-status");
  if (!box || !input || !text || !status) return;
  var loading = null;

  function say(message) { status.textContent = message || ""; }

  function loadTesseract() {
    if (window.Tesseract) return Promise.resolve(window.Tesseract);
    if (loading) return loading;
    loading = new Promise(function (resolve, reject) {
      var script = document.createElement("script");
      script.src = box.dataset.script;
      script.async = true;
      script.onload = function () { window.Tesseract ? resolve(window.Tesseract) : reject(new Error("no Tesseract")); };
      script.onerror = function () { loading = null; reject(new Error("load failed")); };
      document.head.appendChild(script);
    });
    return loading;
  }

  function tidy(raw) {
    // Line breaks inside a printed list are just wrapping: join them; keep the commas the label has.
    return raw.replace(/-\n/g, "").replace(/\s*\n\s*/g, " ").replace(/\s{2,}/g, " ").trim();
  }

  input.addEventListener("change", function () {
    var file = input.files && input.files[0];
    if (!file) return;
    say(box.dataset.reading);
    loadTesseract().then(function (Tesseract) {
      return Tesseract.recognize(file, "eng", {
        workerPath: box.dataset.worker,
        corePath: box.dataset.core,
        langPath: box.dataset.lang
      }).then(function (result) {
        text.value = tidy((result && result.data && result.data.text) || "");
        say(box.dataset.done);
        text.focus();
      }, function () { say(box.dataset.failed); });
    }, function () { say(box.dataset.offline); }).then(function () {
      input.value = "";        // the photo is not kept on the page either
    });
  });
})();
