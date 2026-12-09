/*
 * FA-2: show only the fields for the chosen clothing set and shape method.
 * Progressive enhancement: without this script every field shows and the
 * server ignores the ones that don't apply.
 *
 * Hiding never clears an answer, except when the user switches clothing set:
 * then a silhouette or persona from the other set is cleared (the server
 * would refuse it). The shape-method groups are only hidden (review H1).
 */
(function () {
  "use strict";

  var form = document.getElementById("fashionProfileForm");
  var genders = document.getElementById("fashionPersonaGenders");
  if (!form || !genders) return;
  var personaGenders;
  try {
    personaGenders = JSON.parse(genders.textContent);
  } catch (error) {
    return;
  }

  function checked(name) {
    var input = form.querySelector('input[name="' + name + '"]:checked');
    return input ? input.value : "";
  }

  function show(attribute, value, clearHidden) {
    form.querySelectorAll("[" + attribute + "]").forEach(function (element) {
      var hide = Boolean(value) && element.getAttribute(attribute) !== value;
      element.hidden = hide;
      if (hide && clearHidden) {
        element.querySelectorAll('input[name="picked_shape"]').forEach(function (input) { input.checked = false; });
      }
    });
  }

  function markSelected() {
    form.querySelectorAll(".fashion-silhouette-card, .fashion-option").forEach(function (label) {
      var input = label.querySelector('input[type="radio"], input[type="checkbox"]');
      label.classList.toggle("is-selected", Boolean(input && input.checked));
    });
  }

  function sync(genderChanged) {
    var gender = checked("gender");
    show("data-gender", gender, genderChanged);
    show("data-method", checked("shape_method"), false);
    form.querySelectorAll('input[name="persona"]').forEach(function (input) {
      var fits = !gender || personaGenders[input.value] === "any" || personaGenders[input.value] === gender;
      var option = input.closest("label") || input.parentNode;
      option.hidden = !fits;
      if (!fits && genderChanged) input.checked = false;
    });
    markSelected();
  }

  form.addEventListener("change", function (event) {
    if (event.target.name === "gender" || event.target.name === "shape_method") {
      sync(event.target.name === "gender");
    } else {
      markSelected();
    }
  });
  window.addEventListener("pageshow", function () { sync(false); });
  sync(false);
})();
