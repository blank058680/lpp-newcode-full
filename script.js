/* Level Plain Pro — editorial UI layer.
   Progressive enhancement only: every page is fully readable without it. */
(function () {
  "use strict";

  var root = document.documentElement;
  root.classList.add("js");
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var clamp = function (v, a, b) { return Math.max(a, Math.min(b, v)); };
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var fold = function (s) { return (s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); };

  /* ---------- split a heading into animatable words ---------- */
  function splitWords(el, stagger) {
    if (!el) return [];
    var words = [];
    (function walk(node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (n) {
        if (n.nodeType === 3) {
          var frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach(function (part) {
            if (!part) return;
            if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(part)); return; }
            var w = document.createElement("span"); w.className = "lp-w";
            var wi = document.createElement("span"); wi.className = "lp-wi";
            wi.style.setProperty("--d", (words.length * stagger) + "s");
            wi.textContent = part; w.appendChild(wi); frag.appendChild(w); words.push(wi);
          });
          n.parentNode.replaceChild(frag, n);
        } else if (n.nodeType === 1) { walk(n); }
      });
    })(el);
    return words;
  }

  /* ---------- mobile menu: add the consultation button (hidden in the bar on phones) ---------- */
  var navEl = $("#primaryNav"), ctaLink = $(".header-cta .btn-primary");
  if (navEl && ctaLink && !$(".nav-extra", navEl)) {
    var extra = document.createElement("a");
    extra.className = "nav-extra"; extra.href = ctaLink.getAttribute("href");
    extra.textContent = ctaLink.textContent.replace(/\s*→\s*$/, "").trim() + " →";
    navEl.appendChild(extra);
  }

  /* ---------- header: transparent pill over the hero, frosted after ---------- */
  var header = $(".site-header");
  var heroBand = $(".lp-hero") || $(".hero-band");
  function updateHeader() {
    if (!header) return;
    var past = heroBand ? heroBand.getBoundingClientRect().bottom < 90 : window.scrollY > 40;
    header.setAttribute("data-compact", past ? "true" : "false");
  }

  /* ---------- scroll reveals ---------- */
  if (!document.body.classList.contains("home")) {
    var sel = ".section-head, .svc, .feature-card, .compare-card, .step, .article, .person, .resource-card, .case-row-card, .tcard, .stat, .faq details, .safety-box, .intake, .reassure-card";
    var counts = new Map();
    $$(sel).forEach(function (el) {
      if (el.getBoundingClientRect().top < window.innerHeight * 0.92) return;
      var p = el.parentNode, n = counts.get(p) || 0; counts.set(p, n + 1);
      el.style.setProperty("--rv-d", (Math.min(n, 5) * 0.07) + "s");
      el.classList.add("rv");
    });
  }
  var rvEls = $$(".rv");
  var settle = function (el) {
    el.classList.add("in");
    setTimeout(function () { el.classList.remove("rv", "in"); el.style.removeProperty("--rv-d"); }, 1400);
  };
  if (reduce || !("IntersectionObserver" in window)) {
    rvEls.forEach(function (el) { el.classList.remove("rv"); });
  } else {
    var rvIO = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { settle(e.target); rvIO.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    rvEls.forEach(function (el) { rvIO.observe(el); });
  }

  /* ---------- hero: words rise, photo opens, folds back on scroll ---------- */
  var hero = $(".lp-hero");
  var heroFrame = hero && $(".lp-hero-frame", hero);
  var heroImg = hero && $(".lp-hero-img", hero);
  var heroCopy = hero && $(".lp-hero-copy", hero);
  if (hero) {
    splitWords($("[data-split]", hero), 0.055);
    if (reduce) { hero.classList.add("ready"); }
    else {
      heroFrame.style.setProperty("--hc", "18px"); heroFrame.style.setProperty("--hr", "32px");
      heroFrame.style.transition = "clip-path 1.3s cubic-bezier(.2,.8,.2,1)";
      var opened = false;
      var openHero = function () {
        if (opened) return; opened = true;
        hero.classList.add("ready");
        heroFrame.style.setProperty("--hc", "0px"); heroFrame.style.setProperty("--hr", "0px");
        setTimeout(function () { heroFrame.style.transition = ""; updateHero(); }, 1350);
      };
      requestAnimationFrame(function () { requestAnimationFrame(openHero); });
      setTimeout(openHero, 400); // fallback if frames are throttled
    }
  }
  function updateHero() {
    if (!hero || reduce || heroFrame.style.transition) return;
    var p = clamp(window.scrollY / hero.offsetHeight, 0, 1);
    var inset = Math.min(window.innerWidth * 0.025, 28) * p;
    heroFrame.style.setProperty("--hc", inset.toFixed(1) + "px");
    heroFrame.style.setProperty("--hr", (p * 40).toFixed(1) + "px");
    heroImg.style.setProperty("--hy", (p * 8).toFixed(2) + "%");
    heroImg.style.setProperty("--hs", (1 + p * 0.06).toFixed(3));
    heroCopy.style.setProperty("--cy", (-p * 90).toFixed(1) + "px");
    heroCopy.style.setProperty("--co", clamp(1 - p * 1.4, 0, 1).toFixed(2));
  }

  /* ---------- pinned three-step walkthrough ---------- */
  var plan = $("[data-plan]");
  var planTabs = plan ? $$(".lp-tab", plan) : [];
  var planPanes = plan ? $$(".lp-pane", plan) : [];
  var planScreens = plan ? $$(".lp-scr", plan) : [];
  var planInd = plan && $(".lp-tab-ind", plan);
  var planBars = plan ? $$(".lp-plan-progress i", plan) : [];
  var planIdx = -1;
  var pinned = function () { return plan && !reduce && window.innerWidth > 960; };

  function setTab(i, frac) {
    if (i !== planIdx) {
      planIdx = i;
      planTabs.forEach(function (t, j) { t.setAttribute("aria-selected", j === i ? "true" : "false"); t.tabIndex = j === i ? 0 : -1; });
      planPanes.forEach(function (p, j) { p.setAttribute("data-on", j === i ? "true" : "false"); });
      planScreens.forEach(function (s, j) { s.setAttribute("data-on", j === i ? "true" : "false"); });
      var t = planTabs[i];
      planInd.style.left = t.offsetLeft + "px"; planInd.style.width = t.offsetWidth + "px";
    }
    planInd.style.setProperty("--tp", frac.toFixed(3));
    planBars.forEach(function (b, j) { b.style.setProperty("--p", j < i ? 1 : j === i ? frac.toFixed(3) : 0); });
  }
  function planRange() {
    var sticky = $(".lp-plan-sticky", plan);
    return { top: plan.getBoundingClientRect().top + window.scrollY - 76, dist: plan.offsetHeight - sticky.offsetHeight };
  }
  function updatePlan() {
    if (!pinned()) return;
    var r = planRange();
    var p = clamp((window.scrollY - r.top) / Math.max(r.dist, 1), 0, 0.9999);
    var i = Math.floor(p * planTabs.length);
    setTab(i, p * planTabs.length - i);
  }
  if (plan) {
    setTab(0, pinned() ? 0 : 1);
    planTabs.forEach(function (t, i) {
      t.addEventListener("click", function () {
        if (pinned()) {
          var r = planRange();
          window.scrollTo({ top: r.top + r.dist * ((i + 0.08) / planTabs.length), behavior: "smooth" });
        } else { setTab(i, 1); }
      });
      t.addEventListener("keydown", function (e) {
        var k = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
        if (!k) return;
        e.preventDefault();
        var n = (i + k + planTabs.length) % planTabs.length;
        planTabs[n].focus(); planTabs[n].click();
      });
    });
    $$(".lp-check", plan).forEach(function (b) {
      b.addEventListener("click", function () { b.setAttribute("aria-pressed", b.getAttribute("aria-pressed") === "true" ? "false" : "true"); });
    });
    window.addEventListener("resize", function () { var i = planIdx; planIdx = -1; setTab(Math.max(i, 0), pinned() ? 0 : 1); updatePlan(); });
  }

  /* ---------- outcomes coverflow ---------- */
  var flow = $("[data-flow]");
  if (flow) (function () {
    var cards = $$(".lp-card", flow), n = cards.length;
    var caption = $("[data-caption]"), dotsWrap = $("[data-dots]"), pager = $("[data-pager]");
    var pos = 0, cur = 0, spread = reduce ? 1 : 0, visible = false, hover = false, dragging = null, timer = null;
    var DUR = 5000;
    flow.style.perspective = "1400px";

    var offset = function (i, p) { var d = ((i - p) % n + n) % n; return d > n / 2 ? d - n : d; };
    function layout() {
      var cw = cards[0].offsetWidth, unit = cw * 0.66;
      cards.forEach(function (c, i) {
        var d = offset(i, pos), a = Math.abs(d), s = Math.sign(d);
        var x = s * (a <= 1 ? a * unit * 1.08 : unit * 1.08 + (a - 1) * unit * 0.7) * spread;
        var rot = -clamp(d, -1.6, 1.6) * 24 * spread;
        var sc = 1 - Math.min(a, 3) * 0.09 * spread;
        c.style.transform = "translate3d(" + x.toFixed(1) + "px,0," + (-a * 110 * spread).toFixed(1) + "px) rotateY(" + rot.toFixed(2) + "deg) scale(" + sc.toFixed(3) + ")";
        c.style.zIndex = String(100 - Math.round(a * 10));
        c.style.setProperty("--fade", clamp((a - 1.6) * 0.55, 0, 0.85).toFixed(2));
        c.style.opacity = a > 3.3 ? "0" : "1";
        c.style.pointerEvents = a > 3.3 ? "none" : "";
        c.setAttribute("data-center", Math.round(a * 100) === 0 ? "true" : "false");
        c.setAttribute("aria-hidden", Math.round(a * 100) === 0 ? "false" : "true");
        $$("button", c).forEach(function (b) { b.tabIndex = Math.round(a * 100) === 0 ? 0 : -1; });
      });
    }
    function renderMeta() {
      var c = cards[cur];
      caption.innerHTML = "";
      var h = document.createElement("h3"); h.textContent = c.getAttribute("data-title");
      var row = document.createElement("div");
      [c.getAttribute("data-tag"), c.getAttribute("data-sub")].forEach(function (txt) {
        var s = document.createElement("span"); s.className = "lp-chip"; s.textContent = txt; row.appendChild(s);
      });
      caption.appendChild(h); caption.appendChild(row);
      dotsWrap.innerHTML = "";
      cards.forEach(function (_, i) {
        var b = document.createElement("button"); b.type = "button"; b.className = "lp-pd";
        b.setAttribute("aria-label", "Show case " + (i + 1) + " of " + n);
        if (i === cur) { b.setAttribute("aria-current", "true"); b.style.setProperty("--dur", DUR + "ms"); b.appendChild(document.createElement("i")); }
        b.addEventListener("click", function () { go(i); });
        dotsWrap.appendChild(b);
      });
    }
    function go(i) {
      // move the shortest way round the ring
      var target = pos + offset(((i % n) + n) % n, pos);
      pos = Math.round(target); cur = ((pos % n) + n) % n;
      layout(); renderMeta(); schedule();
    }
    function schedule() {
      clearTimeout(timer);
      var paused = reduce || !visible || hover || dragging || document.body.classList.contains("modal-open");
      pager.setAttribute("data-paused", paused ? "true" : "false");
      if (!paused) timer = setTimeout(function () { go(cur + 1); }, DUR);
    }

    flow.addEventListener("pointerdown", function (e) {
      if (e.button !== 0) return;
      dragging = { x: e.clientX, pos: pos, moved: 0, id: e.pointerId };
      flow.classList.add("dragging"); schedule();
    });
    flow.addEventListener("pointermove", function (e) {
      if (!dragging) return;
      var dx = e.clientX - dragging.x; dragging.moved = Math.max(dragging.moved, Math.abs(dx));
      if (dragging.moved > 6 && !flow.hasPointerCapture(e.pointerId)) flow.setPointerCapture(e.pointerId);
      pos = dragging.pos - dx / (cards[0].offsetWidth * 0.75); layout();
    });
    var end = function (e) {
      if (!dragging) return;
      var moved = dragging.moved; dragging = null; flow.classList.remove("dragging");
      if (moved > 6) { go(Math.round(pos)); return; }
      var card = e.target.closest && e.target.closest(".lp-card");
      if (!card || e.target.closest(".lp-card-open")) { pos = Math.round(pos); layout(); schedule(); return; }
      var i = cards.indexOf(card);
      if (i === cur) { $(".lp-card-open", card).click(); } else { go(i); }
    };
    flow.addEventListener("pointerup", end);
    flow.addEventListener("pointercancel", function () { if (dragging) { dragging = null; flow.classList.remove("dragging"); go(Math.round(pos)); } });
    flow.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") { e.preventDefault(); go(cur + 1); }
      if (e.key === "ArrowLeft") { e.preventDefault(); go(cur - 1); }
    });
    $("[data-prev]").addEventListener("click", function () { go(cur - 1); });
    $("[data-next]").addEventListener("click", function () { go(cur + 1); });
    [flow, pager].forEach(function (el) {
      el.addEventListener("mouseenter", function () { hover = true; schedule(); });
      el.addEventListener("mouseleave", function () { hover = false; schedule(); });
      el.addEventListener("focusin", function () { hover = true; schedule(); });
      el.addEventListener("focusout", function () { hover = false; schedule(); });
    });
    document.addEventListener("lp:modal", schedule);
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        visible = entries[0].isIntersecting;
        if (visible && spread === 0) { spread = 1; layout(); }
        schedule();
      }, { threshold: 0.35 }).observe(flow);
    } else { visible = true; spread = 1; }
    window.addEventListener("resize", layout);
    layout(); renderMeta(); schedule();
  })();

  /* ---------- bento: find your situation ---------- */
  var findInput = $("[data-find]");
  if (findInput) (function () {
    var DATA = [
      { t: "Crypto & digital asset recovery", k: "Service", h: "services-crypto.html", i: "svc-crypto-240.webp", f: "crypto", w: "bitcoin btc ethereum eth usdt usdc stablecoin wallet exchange stolen theft hack seed coin token" },
      { t: "Investment fraud recovery", k: "Service", h: "services-investment.html", i: "svc-investment-240.webp", f: "investment", w: "ponzi advance fee romance signal group trading platform broker returns fund pig butchering" },
      { t: "Wire transfer fraud help", k: "Service", h: "services-wire.html", i: "svc-wire-240.webp", f: "wire", w: "wire swift bank transfer recall escrow closing email invoice redirect business email compromise ach zelle" },
      { t: "Corporate asset recovery", k: "Service", h: "services-corporate.html", i: "svc-corporate-240.webp", f: "business", w: "business company embezzlement employee shareholder dispute judgment vendor invoice enforcement" },
      { t: "Debt consultation", k: "Service", h: "services-debt.html", i: "svc-debt-240.webp", f: "business", w: "debt collections collector loan restructure creditor negotiate" },
      { t: "Reputation & records", k: "Service", h: "services-reputation.html", i: "svc-reputation-240.webp", f: "", w: "credit report records sanctions screening filing reputation identity" },
      { t: "Zelle scam refund: what your bank must, and doesn't have to, do", k: "Guide · 8 min", h: "/guides/zelle-scam-refund.html", i: "svc-wire-240.webp", f: "wire guide", w: "zelle refund bank scam imposter unauthorized regulation e reimbursement p2p payment app venmo" },
      { t: "How do I recover my stolen cryptocurrency?", k: "Guide · 8 min", h: "blog-recover-stolen-cryptocurrency.html", i: "case-crypto-240.webp", f: "crypto guide", w: "stolen crypto bitcoin wallet exchange recover hacked" },
      { t: "How fake brokerage apps drain accounts in 4 days", k: "Guide · 5 min", h: "blog-fake-brokerage.html", i: "case-broker-240.webp", f: "investment crypto guide", w: "trading app withdraw withdrawal fee tax clearance broker platform usdt" },
      { t: "How I recovered $40,000 USDT from an investment scammer", k: "Case story · 8 min", h: "blog-recovered-40000-usdt.html", i: "case-crypto-240.webp", f: "crypto investment guide", w: "usdt tether investment scammer recovered" },
      { t: "Wire-transfer recall: the first 24 hours decide", k: "Explainer · 6 min", h: "blog-wire-recall.html", i: "widget-240.webp", f: "wire guide", w: "wire recall swift 24 hours bank freeze" },
      { t: "Are you still secretly contacting your scammer?", k: "Personal story · 9 min", h: "blog-secretly-contacting-scammer.html", i: "case-app-240.webp", f: "guide", w: "romance scammer contact messages relationship" },
      { t: "USDT scam alerts: what changed in Q1", k: "Alert · 4 min", h: "blog-usdt-alerts.html", i: "svc-wire-240.webp", f: "crypto guide", w: "usdt tether alert scam tron" },
      { t: "Navigating your finances in this world of dark technology", k: "Guide · 7 min", h: "blog-dark-technology-finances.html", i: "hero-800.webp", f: "guide", w: "deepfake ai phishing technology finances" }
    ];
    var out = $("[data-find-results]"), chips = $$("[data-find-filters] .lp-chip");
    function render() {
      var q = fold(findInput.value).split(/\s+/).filter(function (s) { return s.length > 1; });
      var active = chips.filter(function (c) { return c.getAttribute("aria-pressed") === "true"; }).map(function (c) { return c.getAttribute("data-f"); });
      var hits = DATA.filter(function (d) {
        var hay = fold(d.t + " " + d.k + " " + d.w + " " + d.f);
        var tagOk = active.every(function (a) { return (" " + d.f + " ").indexOf(" " + a + " ") > -1; });
        // a query word matches if it appears anywhere; most words should match
        var hit = q.filter(function (w) { return hay.indexOf(w) > -1 || hay.indexOf(w.replace(/s$/, "")) > -1; }).length;
        return tagOk && (q.length === 0 || hit >= Math.max(1, Math.ceil(q.length * 0.5)));
      });
      out.innerHTML = "";
      if (!hits.length) {
        out.innerHTML = '<div class="lp-empty"><span>No exact match. <a href="contact.html" style="color:var(--accent);text-decoration:underline">tell us what happened</a> and we\'ll point you the right way.</span></div>';
        return;
      }
      hits.forEach(function (d, k) {
        var a = document.createElement("a"); a.className = "lp-result"; a.href = d.h; a.style.animationDelay = (k * 0.03) + "s";
        a.innerHTML = '<span class="lp-pic"><img src="assets/img/' + d.i + '" alt="" loading="lazy"></span><span><b></b><small></small></span><span aria-hidden="true">→</span>';
        $("b", a).textContent = d.t; $("small", a).textContent = d.k;
        out.appendChild(a);
      });
    }
    findInput.addEventListener("input", render);
    chips.forEach(function (c) { c.addEventListener("click", function () { c.setAttribute("aria-pressed", c.getAttribute("aria-pressed") === "true" ? "false" : "true"); render(); }); });
    render();
  })();

  /* ---------- bento: pain / approach switch ---------- */
  var sw = $("[data-sw]");
  if (sw) (function () {
    var list = $("[data-sw-list]"), pain = list.innerHTML, gain = $("[data-sw-gain]").innerHTML;
    sw.addEventListener("click", function () {
      var on = sw.getAttribute("aria-checked") !== "true";
      sw.setAttribute("aria-checked", on ? "true" : "false");
      sw.setAttribute("aria-label", on ? "Show what clients face" : "Show how Level Plain Pro responds");
      $("[data-sw-l]").setAttribute("data-on", on ? "false" : "true");
      $("[data-sw-r]").setAttribute("data-on", on ? "true" : "false");
      list.setAttribute("data-mode", on ? "gain" : "pain");
      list.innerHTML = on ? gain : pain;
      $$("li", list).forEach(function (li, k) { li.style.animationDelay = (k * 0.05) + "s"; });
    });
  })();

  /* ---------- count-up numbers ---------- */
  var nums = $$("[data-count]");
  if (nums.length && !reduce && "IntersectionObserver" in window) {
    var fmt = function (el, v) { el.textContent = (el.getAttribute("data-prefix") || "") + Math.round(v).toLocaleString("en-US") + (el.getAttribute("data-suffix") || ""); };
    nums.forEach(function (el) { fmt(el, 0); });
    var cIO = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        cIO.unobserve(e.target);
        var el = e.target, to = +el.getAttribute("data-count"), t0 = performance.now();
        (function tick(t) {
          var k = clamp((t - t0) / 1400, 0, 1), ease = 1 - Math.pow(1 - k, 3);
          fmt(el, to * ease); if (k < 1) requestAnimationFrame(tick);
        })(t0);
      });
    }, { threshold: 0.6 });
    nums.forEach(function (el) { cIO.observe(el); });
  }

  /* ---------- resources: filter by kind ---------- */
  var kinds = $$("[data-kinds] .lp-kind");
  if (kinds.length) {
    var arts = $$("[data-articles] .lp-article");
    kinds.forEach(function (k) {
      k.addEventListener("click", function () {
        var on = k.getAttribute("aria-pressed") !== "true";
        kinds.forEach(function (o) { o.setAttribute("aria-pressed", "false"); });
        k.setAttribute("aria-pressed", on ? "true" : "false");
        var want = on ? k.getAttribute("data-kind") : null, n = 0;
        arts.forEach(function (a) {
          var show = !want || a.getAttribute("data-kind") === want;
          a.style.display = show ? "" : "none";
          if (show) { a.style.animation = "none"; void a.offsetWidth; a.style.animation = ""; a.style.animationDelay = (n++ * 0.05) + "s"; }
        });
      });
    });
  }

  /* ---------- CTA: words light up, plates drift ---------- */
  var cta = $("[data-cta]");
  var ctaWords = cta ? splitWords($("[data-light]", cta), 0) : [];
  var orbits = cta ? $$(".lp-orbit", cta) : [];
  function updateCta() {
    if (!cta) return;
    var r = cta.getBoundingClientRect(), vh = window.innerHeight;
    if (r.bottom < 0 || r.top > vh) return;
    var p = reduce ? 1 : clamp((vh * 0.85 - r.top) / (r.height * 0.55), 0, 1);
    ctaWords.forEach(function (w, j) {
      var lit = clamp(p * ctaWords.length - j, 0, 1);
      w.style.setProperty("--lit", (18 + 82 * lit).toFixed(0) + "%");
    });
    if (reduce) return;
    var mid = r.top + r.height / 2 - vh / 2;
    orbits.forEach(function (o) {
      var s = parseFloat(o.getAttribute("data-speed")) || 0;
      o.style.setProperty("--oy", (mid * s).toFixed(1) + "px");
      o.style.setProperty("--or", (mid * s * 0.12).toFixed(1) + "deg");
    });
  }

  /* ---------- rotating headline word ---------- */
  $$("[data-rotate]").forEach(function (el) {
    var words = el.getAttribute("data-rotate").split(",").map(function (w) { return w.trim(); }).filter(Boolean);
    if (words.length < 2 || reduce) return;
    // Screen readers get the full list once; the animated word is hidden from them
    var sr = document.createElement("span"); sr.className = "sr-only"; sr.textContent = words.join(", ");
    var word = document.createElement("span"); word.className = "rotator-word"; word.setAttribute("aria-hidden", "true");
    word.textContent = words[0];
    el.textContent = ""; el.appendChild(sr); el.appendChild(word);
    var i = 0;
    var measure = function (txt) { var t = word.textContent; word.textContent = txt; var w = word.offsetWidth; word.textContent = t; return w; };
    el.style.width = word.offsetWidth + "px";
    setInterval(function () {
      if (document.hidden) return;
      i = (i + 1) % words.length;
      var next = words[i];
      word.classList.add("out");
      setTimeout(function () {
        el.style.width = measure(next) + "px";
        word.classList.remove("out"); word.classList.add("in"); word.textContent = next;
        void word.offsetWidth; word.classList.remove("in");
      }, 420);
    }, 2400);
    window.addEventListener("resize", function () { el.style.width = ""; el.style.width = word.offsetWidth + "px"; });
  });

  /* ---------- one scroll loop ---------- */
  var ticking = false;
  function frame() { ticking = false; updateHeader(); updateHero(); updatePlan(); updateCta(); }
  window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(frame); } }, { passive: true });
  window.addEventListener("resize", frame);
  frame();
})();

/* Level Plain Pro — minimal enhancement layer.
   Pages render fully without JS; this adds the mobile menu + small touches. */
(function () {
  "use strict";

  var btn = document.getElementById("menuToggle");
  var nav = document.getElementById("primaryNav");
  if (btn && nav) {
    btn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
    nav.addEventListener("click", function (e) {
      if (e.target.tagName === "A" && nav.classList.contains("open")) {
        nav.classList.remove("open");
        btn.setAttribute("aria-expanded", "false");
      }
    });
  }

  var newsletters = document.querySelectorAll(".newsletter");
  newsletters.forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var b = form.querySelector("button");
      if (b) { b.textContent = "Subscribed ✓"; b.disabled = true; }
    });
  });

  var stepper = document.querySelector("[data-stepper]");
  if (stepper) {
    stepper.addEventListener("click", function (e) {
      var pill = e.target.closest(".pill");
      if (!pill) return;
      stepper.querySelectorAll(".pill").forEach(function (p) { p.classList.remove("active"); });
      pill.classList.add("active");
    });
  }

  // Forms submit to Formspree (https://formspree.io) via the form's own action URL.
  // JS here just upgrades the submit to AJAX so we can show the inline success/error
  // states instead of a full-page redirect; the form still works without JS.
  var bindFormspreeForm = function (config) {
    var form = document.getElementById(config.formId);
    if (!form) return;

    var successEl = document.getElementById(config.successId);
    var errorEl = document.getElementById(config.errorId);
    var submitBtn = form.querySelector('button[type="submit"]');
    var submitBtnDefaultHTML = submitBtn ? submitBtn.innerHTML : "Submit";

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (errorEl) errorEl.style.display = "none";
      if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.textContent = "Sending...";
      }

      fetch(form.action, {
        method: "POST",
        body: new FormData(form),
        headers: { "Accept": "application/json" }
      }).then(function (response) {
        if (!response.ok) throw new Error("Formspree responded with " + response.status);
        if (successEl) successEl.hidden = false;
        form.hidden = true;
        if (config.onSuccess) { try { config.onSuccess(); } catch (err) {} }
      }).catch(function (error) {
        if (submitBtn) {
          submitBtn.disabled = false;
          submitBtn.innerHTML = submitBtnDefaultHTML;
        }
        if (errorEl) errorEl.style.display = "block";
        console.error("Formspree error:", error);
      });
    });
  };

  // Google Ads conversion for a submitted enquiry. Fires only once the conversion
  // label from Google Ads (Goals > Conversions) is set below; the Google tag itself
  // is loaded by the inline snippet in each page.
  var ADS_CONVERSION_LABEL = "OIN3CMOS9s8dEPuZu6lF";
  bindFormspreeForm({
    formId: "intakeForm",
    successId: "intakeSuccess",
    errorId: "intakeError",
    onSuccess: function () {
      if (ADS_CONVERSION_LABEL && typeof window.gtag === "function") {
        window.gtag("event", "conversion", { send_to: "AW-18608999675/" + ADS_CONVERSION_LABEL });
      }
    }
  });

  bindFormspreeForm({
    formId: "grantForm",
    successId: "grantSuccess",
    errorId: "grantError"
  });

  var caseStories = {
    "1": {
      tag: "Wire Fraud",
      amount: "$2.4M",
      sub: "Recovered · 9 weeks",
      title: "SME wire fraud: closing redirect",
      body: [
        "Two days before a $2.6M commercial property closing, the client's finance team received an email, apparently from the escrow agent, asking that wiring instructions be updated. The sending domain was one character off from the real one. The transfer went out that afternoon.",
        "The client called our after-hours line within four hours of the wire settling. We opened the case immediately, filed a same-day SWIFT recall request through the sending bank, and contacted the receiving bank's fraud desk directly to request an administrative freeze before any funds could move further.",
        "The receiving account belonged to a shell entity that had already begun moving money to two downstream accounts. Because the freeze request landed inside the receiving bank's same-business-day window, 92% of the funds ($2.4M) were frozen before they could be dispersed any further."
      ],
      highlights: [
        "SWIFT recall filed same day, before end of business",
        "Direct escalation to the receiving bank's fraud desk",
        "92% of funds frozen before further dispersal"
      ]
    },
    "2": {
      tag: "Crypto Fraud",
      amount: "$840K",
      sub: "Recovered · 14 weeks",
      title: "Crypto pig-butchering across two jurisdictions",
      body: [
        "The client was cultivated over four months through a messaging-app relationship that steadily steered them toward a fraudulent trading platform. Deposits were made in USDT across a dozen transactions before withdrawal requests were denied and the platform went dark.",
        "Our blockchain analysts traced the funds on-chain as they moved through three intermediary wallets and settled on two regulated exchanges in separate jurisdictions. We filed law-enforcement referrals in both jurisdictions alongside direct compliance requests to each exchange.",
        "Both exchanges confirmed the deposits matched active law-enforcement holds and froze the remaining balances. A civil claim was then filed to secure release of the funds to the client, returning $840K of the original $1.02M lost."
      ],
      highlights: [
        "On-chain tracing across three intermediary wallets",
        "Coordinated freeze requests at two regulated exchanges",
        "Civil claim filed to secure release of frozen funds"
      ]
    },
    "3": {
      tag: "Embezzlement",
      amount: "$5.1M",
      sub: "Recovered · 11 months",
      title: "Internal embezzlement at a manufacturer",
      body: [
        "A mid-sized manufacturer noticed margins slipping for two consecutive years without an obvious cause. A routine audit flagged a vendor whose invoices didn't match any physical deliveries. That vendor didn't exist.",
        "Our forensic accounting team rebuilt four years of accounts-payable history and identified a phantom-vendor scheme run by a senior finance employee, using shell invoices routed through an account they controlled indirectly through a relative.",
        "We coordinated a criminal referral with law enforcement while simultaneously pursuing civil restitution against the individual's traceable assets, including a property and two investment accounts. The combined action recovered $5.1M of the $6.8M diverted over four years."
      ],
      highlights: [
        "Four years of accounts-payable records reconstructed",
        "Parallel criminal referral and civil restitution tracks",
        "Recovery against real estate and investment assets"
      ]
    },
    "4": {
      tag: "Investment Fraud",
      amount: "$1.7M",
      sub: "Recovered · 6 months",
      title: "Investment Ponzi: class action joined",
      body: [
        "The client had invested across three years in a private fund promising steady above-market returns. When redemption requests stopped being honored, it became clear that new investor deposits were being used to pay out earlier ones.",
        "Rather than pursue an isolated claim, we identified and joined a coordinated group of 47 other victims, which strengthened the collective claim against the fund's remaining assets and gave the group priority standing once an estate administrator was appointed.",
        "The estate administrator's court-supervised distribution process returned 73% of principal to participating claimants. The client recovered $1.7M of their original $2.3M investment."
      ],
      highlights: [
        "Joined a coordinated claim of 47 other victims",
        "Priority standing in estate-administrator proceedings",
        "73% of principal returned through court-supervised distribution"
      ]
    },
    "5": {
      tag: "APP Scam",
      amount: "£420K",
      sub: "Recovered · 5 weeks",
      title: "APP scam, bank reimbursement secured",
      body: [
        "The client was persuaded, over a series of convincing phone calls impersonating their bank's fraud team, to move funds into a 'safe account' during a purported security incident. The funds were gone within hours.",
        "The client's bank initially denied reimbursement, arguing the payments were client-authorized. We built a case under the UK's APP scam voluntary reimbursement code, documenting the impersonation tactics and the bank's own gaps in transaction-risk warnings.",
        "After the initial denial, we escalated the complaint to the Financial Ombudsman Service with a full evidentiary submission. The Ombudsman ruled in the client's favor, and the bank issued full repayment of the £420K lost."
      ],
      highlights: [
        "Case built under the UK APP scam voluntary code",
        "Formal escalation to the Financial Ombudsman Service",
        "Full reimbursement secured after initial denial"
      ]
    },
    "6": {
      tag: "Judgment Enforcement",
      amount: "$3.2M",
      sub: "Recovered · 18 months",
      title: "Cross-border judgment enforcement",
      body: [
        "The client held a US court judgment worth $3.9M against a former business partner, but two years on it remained unenforced. The debtor had moved money and residency offshore and stopped responding entirely.",
        "Our asset-tracing team followed the money through a chain of holding entities into the UAE and the British Virgin Islands, identifying real property, a brokerage account, and an operating business interest tied to the debtor.",
        "We secured Mareva-style freezing orders in both jurisdictions to prevent further dissipation, then pursued local enforcement proceedings to recognize the US judgment. The combined action recovered $3.2M across the traced assets."
      ],
      highlights: [
        "Assets traced across two offshore jurisdictions",
        "Mareva-style freezing orders secured in both",
        "US judgment recognized and enforced locally"
      ]
    },
    "7": {
      tag: "Platform Fraud",
      amount: "$680K",
      sub: "Recovered · 10 weeks",
      title: "Fake brokerage app: withdrawal extortion",
      body: [
        "The client was directed to a professional-looking trading app that showed steadily growing paper profits. When they attempted to withdraw, the platform demanded an escalating series of 'tax' and 'clearance' fees before any funds would be released.",
        "We identified the app as a known fraud pattern and traced the deposit flow to an operating entity based in Southeast Asia, along with the exchange accounts used to cash out victim deposits.",
        "A civil claim was filed against the identified entity while we engaged directly with the exchanges holding remaining balances. The combined pressure returned $680K of the client's $765K principal, an 89% recovery."
      ],
      highlights: [
        "Fraud pattern identified and operator entity traced",
        "Direct engagement with exchanges holding balances",
        "89% of principal returned via civil claim and exchange pressure"
      ]
    }
  };

  var caseOverlay = document.getElementById("caseModalOverlay");
  if (caseOverlay) {
    var caseModal = caseOverlay.querySelector(".case-modal");
    var caseCloseBtn = document.getElementById("caseModalClose");
    var caseTagEl = document.getElementById("caseModalTag");
    var caseAmountEl = document.getElementById("caseModalAmount");
    var caseSubEl = document.getElementById("caseModalSub");
    var caseTitleEl = document.getElementById("caseModalTitle");
    var caseBodyEl = document.getElementById("caseModalBody");
    var caseLastFocused = null;

    var openCase = function (id) {
      var data = caseStories[id];
      if (!data) return;

      caseTagEl.textContent = data.tag;
      caseAmountEl.textContent = data.amount;
      caseSubEl.textContent = data.sub;
      caseTitleEl.textContent = data.title;

      var html = data.body.map(function (p) { return "<p>" + p + "</p>"; }).join("");
      if (data.highlights && data.highlights.length) {
        html += "<h4>At a glance</h4><ul class=\"case-modal-list\">" +
          data.highlights.map(function (h) { return "<li>" + h + "</li>"; }).join("") +
          "</ul>";
      }
      caseBodyEl.innerHTML = html;

      caseLastFocused = document.activeElement;
      caseOverlay.hidden = false;
      requestAnimationFrame(function () { caseOverlay.classList.add("open"); });
      document.body.classList.add("modal-open");
      document.dispatchEvent(new Event("lp:modal"));
      caseModal.focus();
    };

    var closeCase = function () {
      caseOverlay.classList.remove("open");
      document.body.classList.remove("modal-open");
      document.dispatchEvent(new Event("lp:modal"));
      setTimeout(function () { caseOverlay.hidden = true; }, 250);
      if (caseLastFocused) caseLastFocused.focus();
    };

    document.querySelectorAll("[data-case]").forEach(function (card) {
      card.addEventListener("click", function () {
        openCase(card.getAttribute("data-case"));
      });
    });

    caseCloseBtn.addEventListener("click", closeCase);
    caseOverlay.addEventListener("click", function (e) {
      if (e.target === caseOverlay) closeCase();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && caseOverlay.classList.contains("open")) closeCase();
    });
  }
})();
