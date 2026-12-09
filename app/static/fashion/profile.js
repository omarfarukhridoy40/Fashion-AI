/*
 * FA-2: show only the fields for the chosen clothing set and shape method.
 * Progressive enhancement: without this script every field shows and the
 * server ignores the ones that don't apply.
 */
(function () {
  "use strict";

  var form = document.getElementById("fashionProfileForm");
  var genders = document.getElementById("fashionPersonaGenders");
  if (!form || !genders) return;
  var personaGenders = JSON.parse(genders.textContent);

  function checked(name) {
    var input = form.querySelector('input[name="' + name + '"]:checked');
    return input ? input.value : "";
  }

  function showFor(attribute, value) {
    form.querySelectorAll("[" + attribute + "]").forEach(function (element) {
      var hide = Boolean(value) && element.getAttribute(attribute) !== value;
      element.hidden = hide;
      if (hide) {
        element.querySelectorAll('input[type="radio"]').forEach(function (input) { input.checked = false; });
      }
    });
  }

  function sync() {
    var gender = checked("gender");
    showFor("data-gender", gender);
    showFor("data-method", checked("shape_method"));
    form.querySelectorAll('input[name="persona"]').forEach(function (input) {
      var fits = !gender || personaGenders[input.value] === "any" || personaGenders[input.value] === gender;
      var option = input.closest("label") || input.parentNode;
      option.hidden = !fits;
      if (!fits) input.checked = false;
    });
  }

  form.addEventListener("change", function (event) {
    if (event.target.name === "gender" || event.target.name === "shape_method") sync();
  });
  sync();
})();
