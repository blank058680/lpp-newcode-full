/* Federal crypto seizure tracker: table filters. The full table is already in the HTML. */
(function () {
  "use strict";
  var form = document.querySelector("[data-seiz-filters]");
  if (!form) return;
  var rows = [].slice.call(document.querySelectorAll(".seiz-table tbody tr"));
  var count = document.querySelector("[data-seiz-count]");
  var fold = function (s) { return (s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); };
  var has = function (list, v) { return !v || (" " + list + " ").indexOf(" " + v + " ") > -1; };
  function apply() {
    var q = fold(form.q.value).split(/\s+/).filter(Boolean), n = 0;
    rows.forEach(function (r) {
      var hay = fold(r.getAttribute("data-text"));
      var ok = has(r.getAttribute("data-action"), form.action.value) && has(r.getAttribute("data-scam"), form.scam.value) &&
        (!form.year.value || r.getAttribute("data-year") === form.year.value) && q.every(function (w) { return hay.indexOf(w) > -1; });
      r.hidden = !ok; if (ok) n++;
    });
    count.textContent = n + " announcement" + (n === 1 ? "" : "s") + " shown";
  }
  form.addEventListener("input", apply); form.addEventListener("change", apply); apply();
})();
