"""Build the US Fraud Loss Map from data/ic3-<year>-states.json.

Run from the site root:  python3 build/build_map.py
Writes: fraud-losses-by-state/index.html, fraud-losses-by-state/<state>.html (51),
        fraud-losses-by-state/embed.html, data/state-losses.csv
Only published FBI IC3 figures are used. Ranks and year-on-year change are computed here.
"""
import csv, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from toollib import page, esc, BASE

CUR = json.load(open("data/ic3-2025-states.json"))
PRE = json.load(open("data/ic3-2024-states.json"))
Y, YP = CUR["year"], PRE["year"]
prev = {s["state"]: s for s in PRE["states"]}
S = CUR["states"]

# Tile grid positions (row, col): a standard square tile map of the 50 states + DC
GRID = {"AK": (0, 0), "ME": (0, 10), "WI": (1, 5), "VT": (1, 9), "NH": (1, 10),
        "WA": (2, 0), "ID": (2, 1), "MT": (2, 2), "ND": (2, 3), "MN": (2, 4), "IL": (2, 5), "MI": (2, 6), "NY": (2, 8), "MA": (2, 9),
        "OR": (3, 0), "NV": (3, 1), "WY": (3, 2), "SD": (3, 3), "IA": (3, 4), "IN": (3, 5), "OH": (3, 6), "PA": (3, 7), "NJ": (3, 8), "CT": (3, 9), "RI": (3, 10),
        "CA": (4, 0), "UT": (4, 1), "CO": (4, 2), "NE": (4, 3), "MO": (4, 4), "KY": (4, 5), "WV": (4, 6), "VA": (4, 7), "MD": (4, 8), "DE": (4, 9),
        "AZ": (5, 1), "NM": (5, 2), "KS": (5, 3), "AR": (5, 4), "TN": (5, 5), "NC": (5, 6), "SC": (5, 7), "DC": (5, 8),
        "OK": (6, 3), "LA": (6, 4), "MS": (6, 5), "AL": (6, 6), "GA": (6, 7),
        "HI": (7, 0), "TX": (7, 3), "FL": (7, 8)}
assert len(GRID) == 51 and set(GRID) == {s["state"] for s in S}

MEASURES = {
    "losses_per_100k": ("Losses per 100,000 people", "money"),
    "losses": ("Total reported losses", "money"),
    "complaints_per_100k": ("Complaints per 100,000 people", "rate"),
    "over60_losses": ("Losses reported by people aged 60+", "money"),
    "crypto_losses": ("Cryptocurrency losses", "money"),
}
LOW = {"over60_losses": "over60_complaints", "crypto_losses": "crypto_complaints"}  # count behind each sub-measure
LOW_THRESHOLD = 100
PALETTE = ["#f6e3d6", "#eebf9f", "#df9268", "#c4633a", "#8c3b1e"]
slug = lambda name: re.sub(r"[^a-z]+", "-", name.lower()).strip("-")


def money(v, short=False):
    if short:
        if v >= 1e9: return f"${v/1e9:.2f} billion"
        if v >= 1e6: return f"${v/1e6:.1f} million"
    return f"${v:,.0f}"


def fmtv(k, v):
    return f"{v:,.1f}" if MEASURES.get(k, ("", "money"))[1] == "rate" else money(v)


def ranks(key, rows):
    order = sorted(rows, key=lambda r: r[key], reverse=True)
    return {r["state"]: i + 1 for i, r in enumerate(order)}


R = {k: ranks(k, S) for k in list(MEASURES) + ["complaints"]}
for s in S:
    p = prev[s["state"]]
    s["yoy_losses_pct"] = round((s["losses"] - p["losses"]) / p["losses"] * 100, 1)
    s["slug"] = slug(s["state_name"])


def bins(key):
    vals = sorted(s[key] for s in S)
    return [vals[int(len(vals) * q) - 1] for q in (0.2, 0.4, 0.6, 0.8)]


def color(key, v, b):
    return PALETTE[sum(v > t for t in b)]


def tile_map(key):
    b, size, gap = bins(key), 46, 4
    tiles = []
    for s in S:
        r, c = GRID[s["state"]]
        x, y = c * (size + gap), r * (size + gap)
        fill = color(key, s[key], b)
        dark = PALETTE.index(fill) >= 3
        tiles.append(f'<a href="/fraud-losses-by-state/{s["slug"]}.html" data-st="{s["state"]}"><title>{esc(s["state_name"])}: {fmtv(key, s[key])}</title>'
                     f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="8" fill="{fill}"/>'
                     f'<text x="{x + size/2}" y="{y + size/2 + 5}" text-anchor="middle" fill="{"#fff" if dark else "#1f1814"}">{s["state"]}</text></a>')
    w, h = 11 * (size + gap), 8 * (size + gap)
    legend = "".join(f'<span><i style="background:{c}"></i>{lab}</span>' for c, lab in zip(PALETTE, ["Lowest fifth", "", "", "", "Highest fifth"]))
    return (f'<figure class="tile-map"><svg viewBox="0 0 {w} {h}" role="img" aria-label="Tile map of US states coloured by {MEASURES[key][0].lower()}. The table below lists every value.">{"".join(tiles)}</svg>'
            f'<figcaption class="map-legend">{legend}</figcaption></figure>')


def table(key):
    order = sorted(S, key=lambda s: s[key], reverse=True)
    rows = []
    for i, s in enumerate(order, 1):
        flag = ""
        if key in LOW and s[LOW[key]] < LOW_THRESHOLD:
            flag = ' <span class="lowflag" title="Fewer than 100 complaints">low count</span>'
        yoy = f'{s["yoy_losses_pct"]:+.1f}%'
        rows.append(f'<tr><td>{i}</td><td><a href="/fraud-losses-by-state/{s["slug"]}.html">{esc(s["state_name"])}</a></td>'
                    f'<td>{fmtv(key, s[key])}{flag}</td><td>{yoy}</td></tr>')
    return (f'<div class="table-wrap"><table class="rank-table"><caption>{MEASURES[key][0]}, {Y}. Source: FBI IC3 {Y} Internet Crime Report, page {CUR["pages"][key]}.</caption>'
            f'<thead><tr><th>Rank</th><th>State</th><th>{MEASURES[key][0]}</th><th>Change in total losses vs {YP}</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>')


N = CUR["national"]
measure_opts = "".join(f'<option value="{k}">{v[0]}</option>' for k, v in MEASURES.items())
DATA = {"states": [{k: s[k] for k in ["state", "state_name", "slug", "complaints", "losses", "complaints_per_100k", "losses_per_100k",
                                       "over60_complaints", "over60_losses", "crypto_complaints", "crypto_losses", "yoy_losses_pct"]} for s in S],
        "measures": {k: v[0] for k, v in MEASURES.items()}, "pages": CUR["pages"], "year": Y, "prevYear": YP, "palette": PALETTE, "low": LOW, "lowThreshold": LOW_THRESHOLD}
notes = "".join(f"<li>{esc(n)}</li>" for n in CUR["notes"] + PRE["notes"])

body = f'''<nav class="tool-crumbs" aria-label="breadcrumb"><a href="/">Home</a><span>/</span><span>Fraud losses by state</span></nav>
<h1>Fraud losses by state, {Y}</h1>
<p class="lead">How much fraud every US state reported to the FBI in {Y}, in total and per 100,000 residents, with the ranking and the change from {YP}. Figures come straight from the FBI's Internet Crime Complaint Center (IC3) annual report.</p>
<div class="summary-bar"><span><b>{N["complaints"]:,}</b>&nbsp;complaints to IC3 in {Y}</span><span><b>{money(N["losses_usd"], True)}</b>&nbsp;reported losses</span><span>Losses up <b>&nbsp;{N["loss_change_pct"]}%&nbsp;</b> on {YP}</span><span>People 60+: <b>&nbsp;{money(N["over60_losses_usd"], True)}</b></span></div>
<div class="trust-grid" style="grid-template-columns:1fr 1fr">
  <div class="trust-note warn"><b>Reported losses only.</b>These are losses people reported to the FBI. Real losses are higher, because most victims never report.</div>
  <div class="trust-note who"><b>One source, as published.</b>Every figure is copied from the FBI IC3 report and cites its page. We don't estimate or combine sources.</div>
</div>
<section class="tool-section" aria-label="Map">
  <form class="tool-filters map-controls" onsubmit="return false" data-map-controls>
    <label>Show<select name="measure">{measure_opts}</select></label>
    <label>Find a state<select name="state"><option value="">Choose a state</option>{"".join(f'<option value="{s["slug"]}">{esc(s["state_name"])}</option>' for s in sorted(S, key=lambda s: s["state_name"]))}</select></label>
  </form>
  <div data-map>{tile_map("losses_per_100k")}</div>
  <div data-table>{table("losses_per_100k")}</div>
</section>

<section class="tool-section" id="for-journalists">
  <h2>For journalists</h2>
  <div class="cite-box">
    <b>Cite this page</b>
    <code>Level Plain Pro, "Fraud losses by state, {Y}," based on FBI IC3 {Y} Internet Crime Report, levelplainpro.com/fraud-losses-by-state/</code>
    <div class="data-links"><a class="btn btn-outline btn-sm" href="/data/state-losses.csv" download>Download CSV</a><a class="btn btn-outline btn-sm" href="/data/ic3-{Y}-states.json">JSON ({Y})</a><a class="btn btn-outline btn-sm" href="/data/ic3-{YP}-states.json">JSON ({YP})</a></div>
  </div>
  <p>Each state has its own page with a ready-to-quote summary line and an embed code.</p>
</section>

<section class="tool-section" id="methodology">
  <h2>Methodology</h2>
  <ul>
    <li><b>Source:</b> {esc(CUR["title"])} and {esc(PRE["title"])}. Each table cites the report page it comes from.</li>
    <li><b>Per-person figures</b> are the FBI's own, published in the report and based on Census population estimates for the same year.</li>
    <li><b>Ranks</b> cover the 50 states and the District of Columbia. US territories are in the FBI report but not ranked here.</li>
    <li><b>Year-on-year change</b> compares total reported losses in {Y} with {YP}.</li>
    <li><b>Low counts:</b> where a figure rests on fewer than {LOW_THRESHOLD} complaints, it is marked "low count" and should be treated as unreliable.</li>
    <li><b>Not yet included:</b> the FTC Consumer Sentinel view. FTC and FBI data count different things and will be shown separately, never combined.</li>
  </ul>
  <h3>Data notes</h3>
  <ul>{notes}</ul>
</section>
<script type="application/json" id="map-data">{json.dumps(DATA)}</script>'''

schema = [{"@context": "https://schema.org", "@type": "Dataset", "name": f"US fraud losses by state, {Y} (FBI IC3)",
           "description": f"Fraud complaints and reported losses for every US state in {Y} and {YP}, in total and per 100,000 residents, from the FBI IC3 Internet Crime Reports.",
           "url": BASE + "fraud-losses-by-state/", "dateModified": "2026-12-08", "temporalCoverage": f"{YP}/{Y}",
           "license": "https://creativecommons.org/licenses/by/4.0/", "creator": {"@type": "Organization", "name": "Level Plain Pro", "url": BASE},
           "isBasedOn": [CUR["url"], PRE["url"]],
           "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": BASE + "data/state-losses.csv"}]}]
os.makedirs("fraud-losses-by-state", exist_ok=True)
open("fraud-losses-by-state/index.html", "w", encoding="utf-8").write(page(
    path="fraud-losses-by-state/", current="/fraud-losses-by-state/", title=f"Fraud Losses by State {Y}: Ranking per Person | Level Plain Pro",
    description=f"Interactive map and ranking of fraud losses reported to the FBI in {Y} for every US state, in total and per 100,000 residents, with change from {YP}.",
    body=body, schema=schema, scripts=["/js/state-map.js"]))

# ---- one page per state
for s in S:
    p = prev[s["state"]]
    line = (f'{s["state_name"]} residents reported {money(s["losses"], True)} in losses to the FBI\'s Internet Crime Complaint Center in {Y}, '
            f'about {money(s["losses_per_100k"], True)} per 100,000 people, ranking #{R["losses_per_100k"][s["state"]]} of 51 per person '
            f'and #{R["losses"][s["state"]]} for total losses.')
    stats = [
        ("Total reported losses", money(s["losses"]), f'Rank #{R["losses"][s["state"]]}', "losses"),
        ("Losses per 100,000 people", money(s["losses_per_100k"]), f'Rank #{R["losses_per_100k"][s["state"]]}', "losses_per_100k"),
        ("Complaints", f'{s["complaints"]:,.0f}', f'Rank #{R["complaints"][s["state"]]}', "complaints"),
        ("Complaints per 100,000 people", f'{s["complaints_per_100k"]:,.1f}', f'Rank #{R["complaints_per_100k"][s["state"]]}', "complaints_per_100k"),
        ("Losses reported by people 60+", money(s["over60_losses"]), f'{s["over60_complaints"]:,.0f} complaints', "over60_losses"),
        ("Cryptocurrency losses", money(s["crypto_losses"]), f'{s["crypto_complaints"]:,.0f} complaints', "crypto_losses"),
    ]
    cards = "".join(f'<div class="stat-tile"><small>{a}</small><b>{b}</b><span>{c}</span><em>IC3 {Y}, p. {CUR["pages"][k]}</em></div>' for a, b, c, k in stats)
    change = s["yoy_losses_pct"]
    body = f'''<nav class="tool-crumbs" aria-label="breadcrumb"><a href="/">Home</a><span>/</span><a href="/fraud-losses-by-state/">Fraud losses by state</a><span>/</span><span>{esc(s["state_name"])}</span></nav>
<h1>Fraud losses in {esc(s["state_name"])}, {Y}</h1>
<p class="lead">{esc(line)}</p>
<div class="stat-tiles">{cards}</div>
<section class="tool-section">
  <h2>Change from {YP}</h2>
  <p>Total reported losses in {esc(s["state_name"])} went from {money(p["losses"])} in {YP} to {money(s["losses"])} in {Y}, a change of <b>{change:+.1f}%</b>. Complaints went from {p["complaints"]:,.0f} to {s["complaints"]:,.0f}.</p>
  <div class="cite-box"><b>Quote this</b><code>{esc(line)} (Source: FBI IC3 {Y} Internet Crime Report, via Level Plain Pro.)</code></div>
  <h3>Embed this state</h3>
  <code class="embed-code">&lt;iframe src="https://levelplainpro.com/fraud-losses-by-state/embed.html#{s["state"]}" title="Fraud losses in {esc(s["state_name"])}, {Y}" width="100%" height="220" style="border:0"&gt;&lt;/iframe&gt;</code>
  <p>Reported losses only: most victims never report, so real losses are higher. See how {esc(s["state_name"])} compares on the <a href="/fraud-losses-by-state/">full map and ranking</a>.</p>
</section>'''
    open(f'fraud-losses-by-state/{s["slug"]}.html', "w", encoding="utf-8").write(page(
        path=f'fraud-losses-by-state/{s["slug"]}.html', current="/fraud-losses-by-state/",
        title=f'{s["state_name"]} Fraud Losses {Y}: Ranking and Data | Level Plain Pro'[:70],
        description=line[:158], body=body, scripts=[],
        schema=[{"@context": "https://schema.org", "@type": "WebPage", "name": f'Fraud losses in {s["state_name"]}, {Y}', "dateModified": "2026-12-08",
                 "isPartOf": {"@type": "Dataset", "name": f"US fraud losses by state, {Y} (FBI IC3)", "url": BASE + "fraud-losses-by-state/"}}]))

# ---- embed (one page, state chosen by #hash)
emb = {s["state"]: f'{s["state_name"]}: {money(s["losses"], True)} reported to the FBI in {Y}, {money(s["losses_per_100k"], True)} per 100,000 people (rank #{R["losses_per_100k"][s["state"]]} of 51).' for s in S}
open("fraud-losses-by-state/embed.html", "w", encoding="utf-8").write(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>Fraud losses by state</title><style>body{{margin:0;font:15px/1.5 Inter,system-ui,sans-serif;color:#1f1814;background:#fbfaf6}}.w{{padding:16px}}b{{font-size:18px;display:block;margin-bottom:6px}}p{{margin:0 0 8px}}small{{color:#5c5e56}}a{{color:#9c4528}}</style></head>
<body><div class="w"><b>Fraud losses by state, {Y}</b><p id="t">Choose a state.</p><small>Reported losses only. Source: FBI IC3 {Y} Internet Crime Report. <a href="https://levelplainpro.com/fraud-losses-by-state/" target="_top">Full ranking at levelplainpro.com</a></small></div>
<script>var d={json.dumps(emb)};var k=(location.hash||"").slice(1).toUpperCase();if(d[k])document.getElementById("t").textContent=d[k];</script></body></html>''')

# ---- CSV
with open("data/state-losses.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["source", "year", "state", "state_name", "complaints", "losses_usd", "complaints_per_100k", "losses_per_100k_usd", "rank_losses_total",
                "rank_losses_per_100k", "over60_complaints", "over60_losses_usd", "crypto_complaints", "crypto_losses_usd", f"losses_{YP}_usd", "yoy_losses_pct", "source_report"])
    for s in sorted(S, key=lambda s: R["losses_per_100k"][s["state"]]):
        w.writerow(["IC3", Y, s["state"], s["state_name"], int(s["complaints"]), int(s["losses"]), s["complaints_per_100k"], int(s["losses_per_100k"]),
                    R["losses"][s["state"]], R["losses_per_100k"][s["state"]], int(s["over60_complaints"]), int(s["over60_losses"]),
                    int(s["crypto_complaints"]), int(s["crypto_losses"]), int(prev[s["state"]]["losses"]), s["yoy_losses_pct"], CUR["title"]])
print(f"built map: 51 state pages, embed, CSV. Top per-person: {min(S, key=lambda s: R['losses_per_100k'][s['state']])['state_name']}")
