/*
 * FA-10 Suit Studio: clicking an option changes the picture. Every variant is
 * already in the SVG with a data-when rule ("group=value,value;group=value");
 * this script shows the layers whose rules match the form and paints the
 * cloth, shade and shoe colours of the chosen swatch. Without it the server
 * still draws the saved or suggested suit, and the form still works.
 * The pure rules are exported for node tests (fashion/tests/js/suit.test.js).
 */
(function (root, factory) {
  var rules = factory();
  if (typeof module === "object" && module.exports) {
    module.exports = rules;
  } else if (root.document) {
    rules.start(root.document, root);
  }
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  var HEX = /^#[0-9A-Fa-f]{6}$/;

  // "breasting=single;buttons=two,three" -> true when every clause matches valueOf(group).
  function matches(rule, valueOf) {
    if (!rule) return true;
    return rule.split(";").every(function (clause) {
      var parts = clause.split("=");
      return parts.length === 2 && parts[1].split(",").indexOf(valueOf(parts[0])) !== -1;
    });
  }

  function isHex(colour) {
    return HEX.test(colour || "");
  }

  // RS-4c: a double-breasted jacket has a peak lapel (the server refuses notch).
  function lapelFor(breasting, lapel) {
    return breasting === "double_6x2" && lapel === "notch" ? "peak" : lapel;
  }

  function start(doc, win) {
    var form = doc.getElementById("suitForm");
    if (!form) return;
    var figures = doc.querySelectorAll("[data-suit-figure]");

    function value(name) {
      var input = form.querySelector('input[name="' + name + '"]:checked');
      if (input) return input.value;
      var select = form.querySelector('select[name="' + name + '"]');
      return select ? select.value : "";
    }

    function paint(role, colour) {
      if (!isHex(colour)) return;
      figures.forEach(function (svg) {
        svg.querySelectorAll('[data-role="' + role + '"]').forEach(function (shape) { shape.setAttribute("fill", colour); });
      });
    }

    function sync() {
      figures.forEach(function (svg) {
        svg.querySelectorAll("[data-when]").forEach(function (layer) {
          if (matches(layer.getAttribute("data-when"), value)) {
            layer.removeAttribute("display");
          } else {
            layer.setAttribute("display", "none");
          }
        });
      });
      var swatch = form.querySelector('input[name="colour"]:checked');
      if (swatch) {
        paint("cloth", swatch.getAttribute("data-hex"));
        paint("shade", swatch.getAttribute("data-shade"));
        paint("shoe", swatch.getAttribute("data-shoe"));
      }
      var pieces = value("pieces");
      form.querySelectorAll("[data-pieces]").forEach(function (field) {
        field.hidden = field.getAttribute("data-pieces") !== pieces;
      });
      form.querySelectorAll(".suit-option, .suit-swatch").forEach(function (label) {
        var input = label.querySelector("input");
        label.classList.toggle("is-selected", Boolean(input && input.checked));
      });
    }

    form.addEventListener("change", function (event) {
      if (event.target.name === "breasting") {
        var lapel = lapelFor(event.target.value, value("lapel"));
        var input = form.querySelector('input[name="lapel"][value="' + lapel + '"]');
        if (input) input.checked = true;
      }
      sync();
    });
    win.addEventListener("pageshow", sync);
    sync();
  }

  return { matches: matches, isHex: isHex, lapelFor: lapelFor, start: start };
});
