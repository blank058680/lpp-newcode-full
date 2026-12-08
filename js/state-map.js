/* US fraud loss map: switch measure (recolour tiles, rebuild ranked table) and jump to a state page.
   The default map and table are already in the HTML; this only changes the view. */
(function () {
  "use strict";
  var raw = document.getElementById("map-data");
  var form = document.querySelector("[data-map-controls]");
  if (!raw || !form) return;
  var D = JSON.parse(raw.textContent);
  var map = document.querySelector("[data-map]"), tbl = document.querySelector("[data-table]");
  var money = function (v) { return "$" + Math.round(v).toLocaleString("en-US"); };
  var fmt = function (k, v) { return k === "complaints_per_100k" ? v.toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 }) : money(v); };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };

  function draw(key) {
    var vals = D.states.map(function (s) { return s[key]; }).sort(function (a, b) { return a - b; });
    var cuts = [0.2, 0.4, 0.6, 0.8].map(function (q) { return vals[Math.floor(vals.length * q) - 1]; });
    map.querySelectorAll("a[data-st]").forEach(function (a) {
      var s = D.states.filter(function (x) { return x.state === a.getAttribute("data-st"); })[0];
      var i = cuts.filter(function (t) { return s[key] > t; }).length;
      a.querySelector("rect").setAttribute("fill", D.palette[i]);
      a.querySelector("text").setAttribute("fill", i >= 3 ? "#fff" : "#1f1814");
      a.querySelector("title").textContent = s.state_name + ": " + fmt(key, s[key]);
    });
    map.querySelector("svg").setAttribute("aria-label", "Tile map of US states coloured by " + D.measures[key].toLowerCase() + ". The table below lists every value.");
    var order = D.states.slice().sort(function (a, b) { return b[key] - a[key]; });
    var rows = order.map(function (s, i) {
      var low = D.low[key] && s[D.low[key]] < D.lowThreshold ? ' <span class="lowflag" title="Fewer than ' + D.lowThreshold + ' complaints">low count</span>' : "";
      var y = (s.yoy_losses_pct > 0 ? "+" : "") + s.yoy_losses_pct.toFixed(1) + "%";
      return "<tr><td>" + (i + 1) + '</td><td><a href="/fraud-losses-by-state/' + s.slug + '.html">' + esc(s.state_name) + "</a></td><td>" + fmt(key, s[key]) + low + "</td><td>" + y + "</td></tr>";
    }).join("");
    tbl.innerHTML = '<div class="table-wrap"><table class="rank-table"><caption>' + D.measures[key] + ", " + D.year + ". Source: FBI IC3 " + D.year +
      " Internet Crime Report, page " + D.pages[key] + ".</caption><thead><tr><th>Rank</th><th>State</th><th>" + D.measures[key] +
      "</th><th>Change in total losses vs " + D.prevYear + "</th></tr></thead><tbody>" + rows + "</tbody></table></div>";
  }
  form.measure.addEventListener("change", function () { draw(form.measure.value); });
  form.state.addEventListener("change", function () { if (form.state.value) location.href = "/fraud-losses-by-state/" + form.state.value + ".html"; });
})();
