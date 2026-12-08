/* Fraud victim compensation tracker: filters, live countdowns, copy buttons.
   The full list is already in the HTML; this only refines it. Nothing is sent anywhere. */
(function () {
  "use strict";
  var DAY = 864e5;

  // Live countdowns (deadline counts as the end of that day)
  var today = new Date(); today.setHours(0, 0, 0, 0);
  document.querySelectorAll(".deadline[data-deadline]").forEach(function (el) {
    var p = el.getAttribute("data-deadline").split("-");
    var d = new Date(+p[0], +p[1] - 1, +p[2]);
    var n = Math.round((d - today) / DAY);
    var open = el.getAttribute("data-status") === "open";
    var left = el.querySelector(".left");
    if (!left) return;
    if (open && n >= 0) {
      left.textContent = "(" + (n === 0 ? "closes today" : n + " day" + (n === 1 ? "" : "s") + " left") + ")";
      el.classList.toggle("urgent", n < 14);
    } else {
      left.textContent = "(deadline passed)";
      el.classList.remove("urgent");
    }
  });

  // Copy official address
  document.addEventListener("click", function (e) {
    var b = e.target.closest(".copy-btn");
    if (!b) return;
    var text = b.getAttribute("data-copy");
    var done = function () { var t = b.textContent; b.textContent = "Copied"; setTimeout(function () { b.textContent = t; }, 1600); };
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, function () {});
  });

  // Filters
  var form = document.querySelector("[data-claims-filters]");
  if (!form) return;
  var list = document.querySelector("[data-claims-list]");
  var archive = document.querySelector("[data-claims-archive]");
  var count = document.querySelector("[data-claims-count]");
  var cards = [].slice.call(document.querySelectorAll(".claim-card"));
  var fold = function (s) { return (s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); };

  function apply() {
    var q = fold(form.q.value).split(/\s+/).filter(Boolean);
    var type = form.type.value, pay = form.pay.value, st = form.status.value;
    var shown = 0;
    cards.forEach(function (c) {
      var s = c.getAttribute("data-status");
      var inArchive = archive && archive.contains(c);
      // the archive section always lists closed programmes; the status filter only narrows the main list
      var okStatus = inArchive || st === "all" || (st === "open" ? s === "open" : (s === "open" || s === "unconfirmed"));
      var hay = fold(c.getAttribute("data-text"));
      var ok = okStatus &&
        (!type || (" " + c.getAttribute("data-types") + " ").indexOf(" " + type + " ") > -1) &&
        (!pay || (" " + c.getAttribute("data-pay") + " ").indexOf(" " + pay + " ") > -1) &&
        q.every(function (w) { return hay.indexOf(w) > -1; });
      c.hidden = !ok;
      if (ok && !inArchive) shown++;
    });
    count.textContent = shown + " programme" + (shown === 1 ? "" : "s") + " shown";
  }
  form.addEventListener("input", apply);
  form.addEventListener("change", apply);
  apply();
})();
