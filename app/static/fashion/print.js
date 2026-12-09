/* FA-10: the tailor sheet's Print button (no inline script under the CSP). */
(function () {
  "use strict";
  document.querySelectorAll("[data-print]").forEach(function (button) {
    button.hidden = false;   // hidden in the markup so it never shows without JS
    button.addEventListener("click", function () { window.print(); });
  });
})();
