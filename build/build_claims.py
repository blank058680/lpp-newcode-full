"""Build the Fraud Victim Compensation Tracker from data/claims.json.

Run from the site root:  python3 build/build_claims.py
Writes: claims/index.html, claims/<id>.html, claims/embed.html, data/claims.csv
"""
import csv, json, os, sys, datetime as dt
sys.path.insert(0, os.path.dirname(__file__))
from toollib import page, esc, BASE

D = json.load(open("data/claims.json", encoding="utf-8"))
P = D["programmes"]
BUILD = dt.date.fromisoformat(D["last_updated"])
ORDER = {"open": 0, "unconfirmed": 1, "closed": 2, "completed": 3}
STATUS = {"open": "Open for petitions", "unconfirmed": "Status not published", "closed": "Closed to new petitions", "completed": "Completed"}
TYPE = {"crypto-investment": "Crypto investment", "romance": "Romance", "bec-wire": "Business email / wire", "securities": "Securities",
        "money-transfer": "Money transfer", "mlm": "MLM / pyramid", "ponzi": "Ponzi", "other": "Other"}
PAY = {"bank-wire": "Bank wire", "crypto": "Crypto", "money-transfer": "Money transfer service", "card": "Card", "cash": "Cash", "gift-card": "Gift card", "other": "Other / not published"}


def fmt(d):
    return dt.date.fromisoformat(d).strftime("%-d %b %Y") if d else None


def days_left(d):
    return (dt.date.fromisoformat(d) - BUILD).days if d else None


def sort_key(p):
    dl = p["filing_deadline"]
    future = dl and dt.date.fromisoformat(dl) >= BUILD
    return (ORDER[p["status"]], 0 if future else 1, dl or "9999")


P.sort(key=sort_key)
open_p = [p for p in P if p["status"] == "open"]
upcoming = sorted((p for p in open_p if p["filing_deadline"]), key=lambda p: p["filing_deadline"])
next_days = days_left(upcoming[0]["filing_deadline"]) if upcoming else None


def deadline_html(p):
    if p["filing_deadline"]:
        n = days_left(p["filing_deadline"])
        urgent = p["status"] == "open" and 0 <= n < 14
        if p["status"] == "open" and n >= 0:
            left = f'{n} day{"s" if n != 1 else ""} left' if n else "closes today"
        else:
            left = "deadline passed"
        return (f'<div class="deadline{" urgent" if urgent else ""}" data-deadline="{p["filing_deadline"]}" data-status="{p["status"]}">'
                f'Deadline: {fmt(p["filing_deadline"])} <span class="left">({left})</span></div>')
    return '<div class="deadline">Deadline: <span class="left">Not published</span></div>'


def official_html(p):
    if not p["official_site"]:
        return "No official website for this matter. Known victims are contacted directly by the administrator."
    return (f'<span class="official-addr"><code>{esc(p["official_site"])}</code>'
            f'<button class="copy-btn" type="button" data-copy="{esc(p["official_site"])}">Copy address</button></span>'
            '<br><small>Type this address into your browser. Filing there is free.</small>')


def card(p, detail_link=True):
    name = f'<a href="/claims/{p["id"]}.html">{esc(p["case_name"])}</a>' if detail_link else esc(p["case_name"])
    docs = ", ".join(p["documents_needed"]) or "None (process complete)"
    rows = [
        ("Who qualifies", esc(p["who_qualifies"])),
        ("File at", official_html(p)),
    ]
    if p["official_phone"]:
        rows.append(("Phone", esc(p["official_phone"])))
    rows += [
        ("Administrator", f'{esc(p["administrator_name"])}<br><small>Named by the Department of Justice on its Large Remission Matters page (updated {fmt(D["doj_list_updated"])}).</small>'),
        ("Documents needed", esc(docs)),
    ]
    if p["amount_available"]:
        rows.append(("Funds", esc(p["amount_available"])))
    if p["deadline_note"]:
        rows.append(("Deadline notes", esc(p["deadline_note"])))
    rows.append(("Scam type", esc(", ".join(TYPE[t] for t in p["scam_types"]))))
    meta = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in rows)
    return f'''<article class="claim-card" data-status="{p["status"]}" data-types="{" ".join(p["scam_types"])}" data-pay="{" ".join(p["payment_methods"])}" data-text="{esc((p["case_name"] + " " + p["who_qualifies"] + " " + p["administrator_name"]).lower())}">
  <div class="claim-top">
    <h3>{name}</h3>
    <div class="badges"><span class="badge agency">{esc(p["agency"])} remission</span><span class="badge {p["status"]}">{STATUS[p["status"]]}</span></div>
  </div>
  {deadline_html(p)}
  <dl class="claim-meta">{meta}</dl>
  <div class="claim-foot">Last checked {fmt(p["last_checked"])}</div>
</article>'''


TRUST = '''<div class="trust-grid">
  <div class="trust-note free"><b>Filing is free. You don't need a lawyer.</b>The Department of Justice says there is no fee to file a petition for remission, and you do not need an attorney to file one. (DOJ, Frequently Asked Questions: Compensating Victims With Forfeited Assets.)</div>
  <div class="trust-note warn"><b>Beware fake "recovery law firms."</b>The FBI has warned that fraudsters pose as lawyers and government partners to target scam victims a second time (FBI IC3 public service announcements, June 2024 and August 2025). Official administrators never ask for payment. <a href="/guides/recovery-scams.html">How to spot a recovery scam</a>.</div>
  <div class="trust-note who"><b>Who we are.</b>Level Plain Pro is not an administrator for any programme listed here and does not file claims on your behalf through this page. File directly with the official administrator.</div>
</div>'''

closed_note = sum(1 for p in P if p["status"] in ("closed", "completed"))
summary = (f'<div class="summary-bar"><span><b>{len(open_p)}</b> open for petitions</span>'
           + (f'<span>Next deadline in&nbsp;<b>{next_days}</b>&nbsp;days</span>' if next_days is not None else "")
           + f'<span><b>{len(P)}</b> DOJ programmes tracked</span><span>Last updated {fmt(D["last_updated"])}</span></div>')

type_opts = "".join(f'<option value="{k}">{v}</option>' for k, v in TYPE.items() if any(k in p["scam_types"] for p in P))
pay_opts = "".join(f'<option value="{k}">{v}</option>' for k, v in PAY.items() if any(k in p["payment_methods"] for p in P))
filters = f'''<form class="tool-filters" role="search" onsubmit="return false" data-claims-filters>
  <label>Search by scam, company or defendant<input type="search" name="q" placeholder="e.g. Western Union, OneCoin" autocomplete="off"></label>
  <label>Scam type<select name="type"><option value="">All types</option>{type_opts}</select></label>
  <label>How you paid<select name="pay"><option value="">Any method</option>{pay_opts}</select></label>
  <label>Show<select name="status"><option value="active">Open and unconfirmed</option><option value="open">Open only</option><option value="all">All, including closed</option></select></label>
</form>
<p class="result-count" aria-live="polite" data-claims-count></p>'''

active = [p for p in P if p["status"] in ("open", "unconfirmed")]
archive = [p for p in P if p["status"] in ("closed", "completed")]
excluded = "".join(f"<li><b>{esc(x['case_name'])}:</b> {esc(x['reason'])}</li>" for x in D["excluded"])

body = f'''<nav class="tool-crumbs" aria-label="breadcrumb"><a href="/">Home</a><span>/</span><span>Fraud victim compensation tracker</span></nav>
<h1>Fraud victim compensation tracker</h1>
<p class="lead">Is there an official US government payout you can claim for a fraud loss, and when is the deadline? Every Department of Justice remission programme in one place, sorted by deadline, with who qualifies and the official place to file.</p>
{TRUST}
{summary}
{filters}
<div class="claim-list" data-claims-list>
{"".join(card(p) for p in active)}
</div>

<section class="tool-section" id="archive">
  <h2>Closed and completed programmes</h2>
  <p>These programmes no longer accept new petitions. They stay listed so you can check whether a case you remember has already closed.</p>
  <div class="claim-list" data-claims-archive>
  {"".join(card(p) for p in archive)}
  </div>
</section>

<section class="tool-section" id="how-remission-works">
  <h2>How DOJ remission works</h2>
  <p>When the government forfeits money or property connected to a crime, the Department of Justice can use it to compensate the victims of that crime. This is called remission. You apply by filing a petition, usually with a claims administrator the Department hires for large cases. The Department makes the final decision on every petition.</p>
  <p>Remission is not a general fund for all crime victims. It only pays victims of the specific crime connected to the forfeited assets, and only up to the net amount forfeited. If the forfeited funds are less than the total eligible losses, victims are usually paid a share.</p>
  <p>Communication about a remission process comes from the named administrator or from government representatives you have already dealt with. If someone else contacts you claiming to represent a programme, treat it as a likely scam.</p>
</section>

<section class="tool-section" id="for-journalists">
  <h2>For journalists and researchers</h2>
  <div class="cite-box">
    <b>Cite this page</b>
    <code>Level Plain Pro, "Fraud victim compensation tracker," updated {fmt(D["last_updated"])}, levelplainpro.com/claims</code>
    <div class="data-links"><a class="btn btn-outline btn-sm" href="/data/claims.csv" download>Download CSV</a><a class="btn btn-outline btn-sm" href="/data/claims.json">JSON data</a></div>
  </div>
  <h3>Embed the open programmes</h3>
  <p>Paste this on your site to show the programmes currently open for petitions. It updates when we update the tracker.</p>
  <code class="embed-code">&lt;iframe src="https://levelplainpro.com/claims/embed.html" title="Open fraud victim compensation programmes" width="100%" height="420" style="border:0"&gt;&lt;/iframe&gt;</code>
</section>

<section class="tool-section" id="methodology">
  <h2>Methodology</h2>
  <ul>
    <li><b>Source list:</b> the Department of Justice "Large Remission Matters" page (justice.gov/criminal/criminal-mnf/remission), last updated by the Department on {fmt(D["doj_list_updated"])}. Every administrator on this page is one the Department names there.</li>
    <li><b>Deadlines and eligibility:</b> taken from Department of Justice press releases and from each administrator's official site. Where we could not confirm a deadline on an official page, we show "Not published" and explain why in the deadline notes. We never estimate a deadline or an amount.</li>
    <li><b>Status "Status not published":</b> the Department lists the matter as active, but no petition window or deadline is published where we could check it.</li>
    <li><b>How often:</b> the source pages are checked weekly, and new programmes are added when the Department announces them.</li>
    <li><b>Not yet included:</b> SEC Fair Fund and distribution cases, court receiverships and forfeiture.gov petitions. These are being added.</li>
    <li><b>Excluded:</b></li>
  </ul>
  <ul>{excluded}</ul>
</section>'''

schema = [{
    "@context": "https://schema.org", "@type": "Dataset",
    "name": "US government compensation programmes for fraud victims",
    "description": "Department of Justice remission programmes for fraud victims, with deadlines, eligibility, administrators and official filing addresses.",
    "url": BASE + "claims/", "dateModified": D["last_updated"], "license": "https://creativecommons.org/licenses/by/4.0/",
    "creator": {"@type": "Organization", "name": "Level Plain Pro", "url": BASE},
    "isBasedOn": sorted({u for p in P for u in p["source_urls"]} | {D["doj_list_source"]}),
    "distribution": [
        {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": BASE + "data/claims.csv"},
        {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": BASE + "data/claims.json"}],
}]
os.makedirs("claims", exist_ok=True)
open("claims/index.html", "w", encoding="utf-8").write(page(
    path="claims/", current="/claims/", title="Fraud Victim Compensation Tracker | Level Plain Pro",
    description="Every open US Department of Justice compensation programme for fraud victims, with deadlines, who qualifies and where to file. Filing is free.",
    body=body, schema=schema, scripts=["/js/claims.js"]))

# ---- one page per programme (search landing pages)
for p in P:
    title = f"{p['case_name']} Remission Claim: Deadline and How to File | Level Plain Pro"
    if len(title) > 70:
        title = f"{p['case_name']} Remission: Deadline and How to File"
    desc = (f"{p['case_name']}: Department of Justice remission programme. Status: {STATUS[p['status']].lower()}. "
            f"Deadline: {fmt(p['filing_deadline']) or 'not published'}. Who qualifies and where to file for free.")[:158]
    body = f'''<nav class="tool-crumbs" aria-label="breadcrumb"><a href="/">Home</a><span>/</span><a href="/claims/">Compensation tracker</a><span>/</span><span>{esc(p["case_name"])}</span></nav>
<h1>{esc(p["case_name"])} remission claim</h1>
<p class="lead">The Department of Justice is using forfeited assets to compensate victims in the {esc(p["case_name"])} matter. Here is the deadline, who qualifies and where to file. Filing is free and you don't need a lawyer.</p>
{TRUST}
<div class="claim-list" style="margin-top:24px">{card(p, detail_link=False)}</div>
<section class="tool-section">
  <h2>Sources</h2>
  <ul>{"".join(f"<li>{esc(u)}</li>" for u in p["source_urls"])}</ul>
  <p>See every programme in the <a href="/claims/">fraud victim compensation tracker</a>.</p>
</section>'''
    open(f"claims/{p['id']}.html", "w", encoding="utf-8").write(page(
        path=f"claims/{p['id']}.html", current="/claims/", title=title, description=desc, body=body,
        schema=[{"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc, "dateModified": p["last_checked"],
                 "isPartOf": {"@type": "Dataset", "name": "US government compensation programmes for fraud victims", "url": BASE + "claims/"}}],
        scripts=["/js/claims.js"]))

# ---- embeddable widget (open programmes only)
rows = "".join(f'<li><a href="https://levelplainpro.com/claims/{p["id"]}.html" target="_top">{esc(p["case_name"])}</a>'
               f'<span>{"Deadline " + fmt(p["filing_deadline"]) if p["filing_deadline"] else "Deadline not published"}</span></li>' for p in open_p)
open("claims/embed.html", "w", encoding="utf-8").write(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex"><title>Open fraud victim compensation programmes</title>
<style>body{{margin:0;font:14px/1.5 Inter,system-ui,sans-serif;color:#1f1814;background:#fbfaf6}}.w{{padding:14px 16px}}h1{{font-size:16px;margin:0 0 8px}}ul{{list-style:none;margin:0;padding:0}}li{{display:flex;justify-content:space-between;gap:10px;padding:9px 0;border-top:1px solid rgba(31,24,20,.1)}}a{{color:#9c4528;font-weight:600}}p{{font-size:12px;color:#5c5e56;margin:10px 0 0}}</style></head>
<body><div class="w"><h1>Open fraud victim compensation programmes</h1><ul>{rows}</ul>
<p>Filing is free. Source: US Department of Justice. Updated {fmt(D["last_updated"])}. Full tracker: <a href="https://levelplainpro.com/claims/" target="_top">levelplainpro.com/claims</a></p></div></body></html>''')

# ---- CSV
cols = ["id", "case_name", "agency", "programme_type", "status", "filing_deadline", "deadline_note", "who_qualifies", "administrator_name",
        "official_site", "official_phone", "amount_available", "scam_types", "payment_methods", "named_on_gov_url", "source_urls", "last_checked"]
with open("data/claims.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(cols)
    for p in P:
        w.writerow([("; ".join(p[c]) if isinstance(p[c], list) else (p[c] if p[c] is not None else "")) for c in cols])

print(f"built tracker: {len(P)} programmes ({len(open_p)} open), {len(P)} detail pages, embed, CSV")
