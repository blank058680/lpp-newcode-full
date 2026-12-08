"""Build the Federal Crypto Seizure Tracker from data/seizures.json.

Run from the site root:  python3 build/build_seizures.py
Writes: crypto-seizures.html, data/seizures.csv

Counting rules (from the brief):
- Values are as announced on the announcement date; nothing is revalued.
- Seized / sought, forfeited and returned are separate statuses and are never added together.
- Records that share a case_id are counted once (largest announced amount for that stage).
- Records with no stated amount are excluded from totals and counted separately.
"""
import csv, json, os, sys, datetime as dt
sys.path.insert(0, os.path.dirname(__file__))
from toollib import page, esc, BASE

D = json.load(open("data/seizures.json", encoding="utf-8"))
R = sorted(D["records"], key=lambda r: r["announcement_date"], reverse=True)
START = dt.date.fromisoformat(D["start_date"])

ACTION = {"seizure": "Seized", "civil-forfeiture-complaint": "Forfeiture complaint filed", "forfeiture-order": "Forfeited (court order)",
          "return-announced": "Return to victims announced", "returned-to-victims": "Returned to victims"}
SCAM = {"crypto-investment": "Crypto investment (pig butchering)", "romance": "Romance", "tech-support": "Tech support",
        "bec-wire": "Business email / wire", "account-takeover": "Account takeover / SIM swap", "impersonation": "Impersonation / crypto ATM",
        "other-investment": "Other investment fraud", "scam-laundering": "Scam money laundering", "other": "Other fraud"}
ASSET = {"BTC": "Bitcoin", "USDT": "Tether (USDT)", "USDC": "USDC", "ETH": "Ether", "other": "Other / not stated"}
SOUGHT = ("seizure", "civil-forfeiture-complaint")
RETURNED = ("return-announced", "returned-to-victims")
OUTLIER = "2025-10-edny-20"  # Prince Group, 127,271 BTC (~$15 billion as announced)


def money(v, short=False):
    if v is None: return "Not stated"
    if short:
        if v >= 1e9: return f"${v/1e9:.2f} billion"
        if v >= 1e6: return f"${v/1e6:.1f} million"
    return f"${v:,.0f}" if v == int(v) else f"${v:,.2f}"


def per_case(records, actions):
    best = {}
    for r in records:
        if r["action"] in actions and r["amount_usd_as_announced"] is not None:
            best[r["case_id"]] = max(best.get(r["case_id"], 0), r["amount_usd_as_announced"])
    return best


sought = per_case(R, SOUGHT)
forfeited = per_case(R, ("forfeiture-order",))
returned = per_case(R, RETURNED)
unknown = [r for r in R if r["amount_usd_as_announced"] is None]
cases = {r["case_id"] for r in R}
T_SOUGHT, T_FORF, T_RET = sum(sought.values()), sum(forfeited.values()), sum(returned.values())
ic3 = {x["year"]: x for x in D["ic3_crypto_losses"]}
latest_ic3 = ic3[max(ic3)]

# ---- by year (sought, counted once per case, in the year first announced)
first_year = {}
for r in sorted(R, key=lambda r: r["announcement_date"]):
    if r["action"] in SOUGHT:
        first_year.setdefault(r["case_id"], int(r["announcement_date"][:4]))
by_year = {}
for cid, amt in sought.items():
    by_year[first_year[cid]] = by_year.get(first_year[cid], 0) + amt

# ---- monthly chart (sought, excluding the Prince Group outlier)
months = []
d = START
end = dt.date.fromisoformat(D["last_updated"])
while d <= end:
    months.append(d.strftime("%Y-%m"))
    d = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
monthly = {m: 0 for m in months}
seen_case = set()
for r in sorted(R, key=lambda r: r["announcement_date"]):
    if r["action"] in SOUGHT and r["amount_usd_as_announced"] is not None and r["id"] != OUTLIER and r["case_id"] not in seen_case:
        monthly[r["announcement_date"][:7]] += sought[r["case_id"]]
        seen_case.add(r["case_id"])
W, H, PADL, PADB, PADT = 760, 260, 58, 34, 14
bw = (W - PADL - 10) / len(months)
vmax = max(monthly.values()) or 1
running, run_pts = 0, []
rmax = sum(monthly.values()) or 1
bars, labels = [], []
for i, m in enumerate(months):
    v = monthly[m]
    h = (H - PADB - PADT) * v / vmax
    x = PADL + i * bw
    if v:
        bars.append(f'<rect x="{x + 1.5:.1f}" y="{H - PADB - h:.1f}" width="{bw - 3:.1f}" height="{h:.1f}" rx="2" fill="#c4633a"><title>{dt.date.fromisoformat(m + "-01").strftime("%B %Y")}: {money(v)}</title></rect>')
    running += v
    run_pts.append(f"{x + bw / 2:.1f},{H - PADB - (H - PADB - PADT) * running / rmax:.1f}")
    if m.endswith("-01"):
        labels.append(f'<text x="{x + 2:.1f}" y="{H - 12}" class="ax">{m[:4]}</text><line x1="{x:.1f}" x2="{x:.1f}" y1="{PADT}" y2="{H - PADB}" class="grid"/>')
ticks = "".join(f'<text x="{PADL - 6}" y="{H - PADB - (H - PADB - PADT) * f + 4:.1f}" class="ax" text-anchor="end">{money(vmax * f, True).replace(" million", "M").replace(" billion", "B")}</text>' for f in (0, .5, 1))
chart = f'''<figure class="seiz-chart">
  <svg viewBox="0 0 {W} {H}" role="img" aria-label="Bar chart of announced crypto seizures and forfeiture complaints by month since January 2024, excluding the Prince Group complaint. The case table below lists every value.">
    {"".join(labels)}{ticks}{"".join(bars)}
    <polyline points="{" ".join(run_pts)}" fill="none" stroke="#1f1814" stroke-width="1.6" stroke-dasharray="4 3"/>
  </svg>
  <figcaption>Bars: amount announced as seized or sought in forfeiture each month (left scale). Dashed line: running total, scaled to the top of the chart ({money(rmax, True)} by {end.strftime("%B %Y")}). <b>Excludes the Prince Group complaint</b> (127,271 bitcoin, announced at about $15 billion in October 2025), which would dwarf every other month.</figcaption>
</figure>'''

# ---- comparison strip
comp = "".join(f'''<div class="cmp-row"><b>{y}</b>
  <span>Announced seized or sought: <strong>{money(by_year.get(y, 0), True)}</strong></span>
  <span>Crypto losses reported to the FBI: <strong>{money(ic3[y]["crypto_losses_usd"], True)}</strong><small>{esc(ic3[y]["source"])}</small></span></div>''' for y in sorted(ic3))

# ---- Strike Force running totals (never added to the totals above)
sf = "".join(f'<li><b>{dt.date.fromisoformat(x["date"]).strftime("%-d %b %Y")}:</b> {esc(x["wording"])} {esc(x["measure"])}<small>{esc(x["source_url"])}</small></li>' for x in D["strike_force_totals"])

# ---- table
opt = lambda m: "".join(f'<option value="{k}">{esc(v)}</option>' for k, v in m.items() if any(k in (r["scam_types"] if m is SCAM else r["asset_types"] if m is ASSET else [r["action"]]) for r in R))
years = sorted({r["announcement_date"][:4] for r in R}, reverse=True)
rows = []
for r in R:
    flags = " · counted once with a linked record" if sum(1 for x in R if x["case_id"] == r["case_id"]) > 1 else ""
    rows.append(f'''<tr data-action="{r["action"]}" data-scam="{" ".join(r["scam_types"])}" data-asset="{" ".join(r["asset_types"])}" data-year="{r["announcement_date"][:4]}" data-text="{esc((r["case_name"] + " " + r["district"] + " " + r["amount_native"]).lower())}">
  <td data-label="Date">{dt.date.fromisoformat(r["announcement_date"]).strftime("%-d %b %Y")}</td>
  <td data-label="Case"><b>{esc(r["case_name"])}</b><small>{esc(", ".join(SCAM[s] for s in r["scam_types"]))}{(" · " + esc(r["victims"])) if r["victims"] else ""}</small></td>
  <td data-label="District">{esc(r["district"])}<small>{esc(", ".join(r["agency_lead"]))}</small></td>
  <td data-label="Action"><span class="badge act-{r["action"]}">{ACTION[r["action"]]}</span></td>
  <td data-label="Amount as announced"><b>{money(r["amount_usd_as_announced"])}</b><small>{esc(r["amount_native"])}</small></td>
  <td data-label="Source"><details><summary>Source and quote</summary><q>{esc(r["source_quote"])}</q><small>{esc(r["source_url"])}</small>{("<small>Note: " + esc(r["notes"]) + flags + "</small>") if (r["notes"] or flags) else ""}</details></td>
</tr>''')
table = f'''<div class="table-wrap"><table class="seiz-table"><caption>{len(R)} announcements since {START.strftime("%-d %B %Y")}, newest first. Values as announced.</caption>
<thead><tr><th>Date</th><th>Case</th><th>District</th><th>Action</th><th>Amount as announced</th><th>Source</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'''

headline = (f"US authorities have announced {money(T_SOUGHT, True)} in cryptocurrency seized or sought in forfeiture in scam and fraud cases "
            f"since {START.strftime('%-d %B %Y')}, against {money(latest_ic3['crypto_losses_usd'], True)} in crypto losses victims reported to the FBI in {latest_ic3['year']}.")

body = f'''<nav class="tool-crumbs" aria-label="breadcrumb"><a href="/">Home</a><span>/</span><span>Federal crypto seizure tracker</span></nav>
<h1>Federal crypto seizure tracker</h1>
<p class="lead">{esc(headline)} Every figure comes from a Justice Department announcement and is shown as announced, case by case.</p>
<div class="stat-tiles">
  <div class="stat-tile"><small>Seized or sought in forfeiture</small><b>{money(T_SOUGHT, True)}</b><span>{len(sought)} cases, announced value</span><em>Includes the Prince Group complaint ({money(sought.get(OUTLIER, 0), True)})</em></div>
  <div class="stat-tile"><small>Forfeited by court order</small><b>{money(T_FORF, True)}</b><span>{len(forfeited)} cases</span><em>Shown separately, never added to the figure on the left</em></div>
  <div class="stat-tile"><small>Returned, or return announced, to victims</small><b>{money(T_RET, True)}</b><span>{len(returned)} cases</span><em>Shown separately</em></div>
</div>
<div class="summary-bar"><span><b>{len(R)}</b>&nbsp;announcements</span><span><b>{len(cases)}</b>&nbsp;cases</span><span><b>{len(unknown)}</b>&nbsp;with no dollar amount stated (excluded from totals)</span><span>Last updated {end.strftime("%-d %b %Y")}</span></div>
<div class="trust-grid" style="grid-template-columns:1fr 1fr">
  <div class="trust-note warn"><b>Seized is not returned.</b>A seizure or forfeiture complaint is an allegation the government must still prove in court. Money reaches victims only after forfeiture and a remission or return process.</div>
  <div class="trust-note who"><b>Values as announced.</b>Each amount is the value the Justice Department stated on the day it announced the action. We don't revalue crypto at today's prices.</div>
</div>

<section class="tool-section" aria-label="Monthly chart">
  <h2>Announced seizures by month</h2>
  {chart}
</section>

<section class="tool-section">
  <h2>Seizures against reported losses</h2>
  <p>Amount announced as seized or sought in forfeiture in each year, against the cryptocurrency losses people reported to the FBI that year. Seizures and losses don't match one-to-one: seized funds can relate to losses from earlier years.</p>
  <div class="cmp">{comp}</div>
</section>

<section class="tool-section">
  <h2>Scam Center Strike Force running totals</h2>
  <p>The U.S. Attorney's Office for the District of Columbia set up the Scam Center Strike Force in November 2025 to target Southeast Asian scam compounds. It reports a running total of crypto it has frozen, seized or restrained. These cumulative figures overlap with the individual cases below and with freezes by private companies, so they are listed here as reported and are <b>not added</b> to the totals above.</p>
  <ul class="sf-list">{sf}</ul>
</section>

<section class="tool-section" id="cases">
  <h2>Every case</h2>
  <form class="tool-filters" role="search" onsubmit="return false" data-seiz-filters>
    <label>Search case or district<input type="search" name="q" placeholder="e.g. Tether, Prince Group, Ohio" autocomplete="off"></label>
    <label>Action<select name="action"><option value="">All actions</option>{opt(ACTION)}</select></label>
    <label>Scam type<select name="scam"><option value="">All types</option>{opt(SCAM)}</select></label>
    <label>Year<select name="year"><option value="">All years</option>{"".join(f"<option>{y}</option>" for y in years)}</select></label>
  </form>
  <p class="result-count" aria-live="polite" data-seiz-count></p>
  {table}
</section>

<section class="tool-section" id="for-journalists">
  <h2>For journalists and researchers</h2>
  <div class="cite-box">
    <b>Cite this page</b>
    <code>Level Plain Pro, "Federal crypto seizure tracker," updated {end.strftime("%-d %B %Y")}, levelplainpro.com/crypto-seizures.html</code>
    <div class="data-links"><a class="btn btn-outline btn-sm" href="/data/seizures.csv" download>Download CSV</a><a class="btn btn-outline btn-sm" href="/data/seizures.json">JSON data</a></div>
  </div>
  <p>If the government has seized money in a case that affected you, check the <a href="/claims/">fraud victim compensation tracker</a> for an official, free compensation process.</p>
</section>

<section class="tool-section" id="methodology">
  <h2>Methodology</h2>
  <ul>
    <li><b>Start date:</b> {START.strftime("%-d %B %Y")}.</li>
    <li><b>Source:</b> Justice Department press releases (Office of Public Affairs and US Attorney's Offices), found through the Department's public press-release data service by searching titles for cryptocurrency, Tether, USDT, bitcoin, virtual currency, digital assets, pig butchering and Scam Center Strike Force. Every amount was checked against the release text, and the exact sentence is quoted with each record.</li>
    <li><b>In scope:</b> announcements that the government seized, sought forfeiture of, forfeited or returned cryptocurrency in a scam or fraud against people or businesses.</li>
    <li><b>Out of scope:</b> darknet mixers, hacks of exchanges and companies, ransomware, market manipulation, seizures of websites or domains only, and seizures by foreign governments.</li>
    <li><b>Counting:</b> seized or sought, forfeited, and returned are separate statuses and are never added together. When one case has several announcements, it is counted once, at its largest announced amount. Records without a stated dollar value are excluded from totals.</li>
    <li><b>Not yet covered:</b> IRS Criminal Investigation releases, forfeiture notices on forfeiture.gov, state and local seizures, and announcements whose titles don't mention crypto. Coverage is not complete.</li>
    <li><b>Comparison figures:</b> FBI Internet Crime Complaint Center annual reports for 2024 and 2025. The 2026 report is expected in spring 2027.</li>
  </ul>
</section>'''

schema = [{"@context": "https://schema.org", "@type": "Dataset", "name": "US government crypto seizures in scam and fraud cases",
           "description": "Case-by-case record of cryptocurrency seized, sought in forfeiture, forfeited or returned by the US Justice Department in scam and fraud cases since January 2024, with values as announced.",
           "url": BASE + "crypto-seizures.html", "dateModified": D["last_updated"], "temporalCoverage": f"{D['start_date']}/{D['last_updated']}",
           "license": "https://creativecommons.org/licenses/by/4.0/", "creator": {"@type": "Organization", "name": "Level Plain Pro", "url": BASE},
           "isBasedOn": sorted({r["source_url"] for r in R}),
           "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": BASE + "data/seizures.csv"},
                            {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": BASE + "data/seizures.json"}]}]
open("crypto-seizures.html", "w", encoding="utf-8").write(page(
    path="crypto-seizures.html", current="/crypto-seizures.html", title="Federal Crypto Seizure Tracker: Scam Cases | Level Plain Pro",
    description=f"Every Justice Department crypto seizure and forfeiture in scam cases since 2024, case by case, with values as announced. {money(T_SOUGHT, True)} seized or sought so far."[:158],
    body=body, schema=schema, scripts=["/js/seizures.js"]))

cols = ["id", "case_id", "announcement_date", "case_name", "district", "agency_lead", "action", "amount_usd_as_announced", "amount_native",
        "asset_types", "scam_types", "victims", "source_url", "source_quote", "notes", "last_checked"]
with open("data/seizures.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(cols)
    for r in R:
        w.writerow([("; ".join(r[c]) if isinstance(r[c], list) else ("" if r[c] is None else r[c])) for c in cols])
print(f"built crypto-seizures.html: {len(R)} records, {len(cases)} cases | sought {money(T_SOUGHT)} | forfeited {money(T_FORF)} | returned {money(T_RET)} | by year {by_year}")
