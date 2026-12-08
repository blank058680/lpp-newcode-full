/* Scam loss tax deduction checker. Runs entirely in the browser: answers are not stored or sent.
   Encodes the IRS Chief Counsel memo 202511015 examples. General information, not tax advice. */
(function () {
  "use strict";
  var form = document.querySelector("[data-tax-form]");
  if (!form) return;
  var steps = [].slice.call(form.querySelectorAll(".tax-step"));
  var back = form.querySelector("[data-back]"), next = form.querySelector("[data-next]");
  var prog = form.querySelector("[data-progress]"), out = document.querySelector("[data-tax-result]");
  var i = 0;
  form.classList.add("js-steps");

  var val = function (n) { var el = form.querySelector('[name="' + n + '"]:checked') || form.querySelector('[name="' + n + '"]:not([type=radio])'); return el ? el.value : ""; };
  var num = function (n) { var v = parseFloat(val(n)); return isFinite(v) && v > 0 ? v : 0; };
  var usd = function (n) { return "$" + Math.round(n).toLocaleString("en-US"); };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };

  var EXAMPLE = {
    "fake-investment": "the pig-butchering (fake investment platform) example, which the IRS said is deductible",
    "account-compromise": "the compromised-account example, which the IRS said is deductible",
    "phishing": "the phishing example, which the IRS said is deductible",
    "romance": "the romance scam example, which the IRS said is not deductible",
    "kidnapping": "the fake kidnapping example, which the IRS said is not deductible"
  };

  function show(n) {
    i = Math.max(0, Math.min(steps.length - 1, n));
    steps.forEach(function (s, k) { s.hidden = k !== i; });
    back.disabled = i === 0;
    next.textContent = i === steps.length - 1 ? "See my result" : "Next";
    prog.textContent = "Question " + (i + 1) + " of " + steps.length;
  }

  function result() {
    var sc = val("scenario"), rs = val("reason");
    var profit = ["fake-investment", "account-compromise", "phishing"].indexOf(sc) > -1 || ["invest", "protect"].indexOf(rs) > -1;
    var kind;
    if (["romance", "kidnapping"].indexOf(sc) > -1 || ["help", "threatened"].indexOf(rs) > -1) kind = "no";
    else if (profit) kind = "yes";
    else kind = "unclear";

    var amount = num("amount"), recovered = num("recovered"), recovery = val("recovery");
    var deductible = Math.max(0, amount - recovered);
    var bracket = parseFloat(val("bracket"));
    var head = { yes: "Likely deductible", no: "Likely not deductible", unclear: "Unclear: talk to a tax professional" }[kind];
    var lead = {
      yes: "Your situation looks like the scams the IRS said can be deducted, because the money was handed over or moved with a profit motive.",
      no: "Your situation looks like the scams the IRS said cannot be deducted under current law, because the money was sent for personal reasons or under threat.",
      unclear: "Your answers don't clearly match any of the IRS examples. Whether you can deduct the loss depends on details a tax professional should look at."
    }[kind];

    var html = '<div class="tax-card ' + kind + '">';
    html += "<h3>" + head + "</h3><p>" + lead + "</p>";
    if (EXAMPLE[sc]) html += "<p><b>Closest IRS example:</b> " + EXAMPLE[sc] + " (IRS Chief Counsel memo 202511015).</p>";
    if (kind === "yes" && amount) {
      html += "<p><b>Loss figure that would be used:</b> " + usd(deductible) + (recovered ? " (" + usd(amount) + " lost, minus " + usd(recovered) + " recovered or expected)" : "") + ".</p>";
      if (isFinite(bracket) && deductible) html += "<p><b>Rough value:</b> at a " + bracket + "% bracket, this could reduce federal tax by about " + usd(deductible * bracket / 100) + ". This is a rough figure only.</p>";
    }
    if (recovery === "unsure" || recovery === "yes") html += "<p><b>Recovery:</b> if there is still a reasonable chance of getting money back, the deduction may have to wait until that is settled, or be reduced by what you expect to recover.</p>";
    html += "<p><b>Timing:</b> a theft loss belongs to the tax year you discovered it (you chose " + esc(val("year")) + "), not the year the money left your account.</p>";
    if (val("retire") === "yes" || num("retireAmount")) html += "<p><b>Retirement money:</b> money taken from an IRA or 401(k) to pay a scammer is usually still taxable income, and an early-withdrawal penalty may apply." + (kind === "yes" ? " A deductible theft loss can offset some of it, but the discovery year may differ from the withdrawal year." : "") + "</p>";
    if (val("state") === "CA") html += "<p><b>California:</b> California did not adopt the federal limit on personal theft losses, so you may be able to deduct more on your state return. Confirm with a preparer.</p>";
    if (kind === "yes" && val("itemize") !== "yes") html += "<p><b>Itemizing:</b> this kind of loss is reported on Form 4684 and claimed as an itemized deduction on Schedule A, so it only helps if your itemized deductions add up to more than your standard deduction.</p>";
    html += '<p><b>Next steps:</b> gather the records listed below and take them to a tax preparer. If you can\'t pay for one, the IRS Taxpayer Advocate Service lists free Low Income Taxpayer Clinics.</p>';
    html += '<p class="tax-disclaimer">This is general information, not tax advice. Level Plain Pro is not a tax adviser. Your answers were not stored or sent anywhere.</p>';
    html += '<button type="button" class="btn btn-outline btn-sm" data-restart>Start again</button></div>';
    out.innerHTML = html;
    out.hidden = false;
    form.hidden = true;
    out.focus();
    out.querySelector("[data-restart]").addEventListener("click", function () { out.hidden = true; form.hidden = false; show(0); });
  }

  next.addEventListener("click", function () {
    if (i === 0 && !val("scenario")) { prog.textContent = "Pick the closest option to continue."; return; }
    if (i === steps.length - 1) result(); else show(i + 1);
  });
  back.addEventListener("click", function () { show(i - 1); });
  show(0);
})();
