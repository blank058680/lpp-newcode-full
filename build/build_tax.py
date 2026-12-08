"""Build the Scam Loss Tax Deduction Checker page.

Run from the site root:  python3 build/build_tax.py
Writes: scam-tax-deduction.html   (logic lives in js/tax-checker.js)
Review the RULES section with a CPA or enrolled agent each January.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from toollib import page, BASE

REVIEWED = "8 December 2026"

EXAMPLES = [
    ("Compromised-account scam", "Someone posing as a fraud specialist said the victim's accounts were compromised and told them to move savings to a new account the scammer controlled.", "Deductible", "Moving funds to protect and reinvest them showed a profit motive."),
    ("Pig-butchering (fake investment platform)", "The victim was persuaded to invest through a fake trading platform that showed made-up gains.", "Deductible", "The money was handed over to earn a return."),
    ("Phishing scam", "After a phishing message or call, the victim's funds were moved to a supposedly \"safe\" account.", "Deductible", "As with the compromised-account example, the money was moved to keep it safe and invested, which the IRS treated as a profit motive."),
    ("Romance scam", "The victim sent money to help someone they believed was a romantic partner.", "Not deductible", "The money was sent for personal reasons, with no profit motive."),
    ("Fake kidnapping (extortion)", "The victim paid because they were told a relative had been kidnapped.", "Not deductible", "The payment was made under threat, with no profit motive."),
]

ex_rows = "".join(f"<tr><td><b>{a}</b><br><small>{b}</small></td><td><span class=\"badge {'open' if c == 'Deductible' else 'closed'}\">{c}</span></td><td>{d}</td></tr>" for a, b, c, d in EXAMPLES)

FORM = '''<form class="tax-form" data-tax-form novalidate>
  <fieldset class="tax-step" data-step="1">
    <legend>1. What happened? Pick the closest.</legend>
    <label class="opt"><input type="radio" name="scenario" value="fake-investment"> I invested on a platform or app that turned out to be fake</label>
    <label class="opt"><input type="radio" name="scenario" value="account-compromise"> Someone said my account was hacked and told me to move my money to keep it safe</label>
    <label class="opt"><input type="radio" name="scenario" value="phishing"> I clicked a link or got a call, and my money was moved to a "safe" account</label>
    <label class="opt"><input type="radio" name="scenario" value="romance"> I sent money to someone I was in a relationship with online</label>
    <label class="opt"><input type="radio" name="scenario" value="kidnapping"> I paid because I was told a family member was kidnapped or in danger</label>
    <label class="opt"><input type="radio" name="scenario" value="other"> Something else (fake job, fake purchase, tech support, government impersonation)</label>
  </fieldset>
  <fieldset class="tax-step" data-step="2">
    <legend>2. Why did you send or move the money?</legend>
    <label class="opt"><input type="radio" name="reason" value="invest"> To invest or earn a return</label>
    <label class="opt"><input type="radio" name="reason" value="protect"> To protect my savings</label>
    <label class="opt"><input type="radio" name="reason" value="help"> To help someone</label>
    <label class="opt"><input type="radio" name="reason" value="threatened"> Because I was threatened</label>
    <label class="opt"><input type="radio" name="reason" value="buy"> To buy something</label>
  </fieldset>
  <fieldset class="tax-step" data-step="3">
    <legend>3. Which tax year did you discover the loss?</legend>
    <select name="year" aria-label="Tax year you discovered the loss"><option value="2024">2024</option><option value="2025">2025</option><option value="2026" selected>2026</option><option value="2027">2027</option></select>
    <legend class="sub">4. How much did you lose, in US dollars?</legend>
    <input type="number" name="amount" min="0" step="1" inputmode="numeric" placeholder="e.g. 25000" aria-label="Amount lost in US dollars">
  </fieldset>
  <fieldset class="tax-step" data-step="4">
    <legend>5. Did any of the money come from a retirement account (IRA or 401(k))?</legend>
    <label class="opt"><input type="radio" name="retire" value="yes"> Yes</label>
    <label class="opt"><input type="radio" name="retire" value="no"> No</label>
    <label class="opt"><input type="radio" name="retire" value="unsure"> Not sure</label>
    <input type="number" name="retireAmount" min="0" step="1" inputmode="numeric" placeholder="Amount from retirement (optional)" aria-label="Amount taken from retirement accounts">
  </fieldset>
  <fieldset class="tax-step" data-step="5">
    <legend>6. Have you recovered any of it, or is there a real chance you will? (bank refund, insurance, lawsuit, remission claim)</legend>
    <label class="opt"><input type="radio" name="recovery" value="yes"> Yes</label>
    <label class="opt"><input type="radio" name="recovery" value="no"> No</label>
    <label class="opt"><input type="radio" name="recovery" value="unsure"> Not sure</label>
    <input type="number" name="recovered" min="0" step="1" inputmode="numeric" placeholder="Amount recovered or expected (if known)" aria-label="Amount recovered or expected">
  </fieldset>
  <fieldset class="tax-step" data-step="6">
    <legend>7. Which state do you live in?</legend>
    <select name="state" aria-label="State of residence"><option value="">Choose a state</option><option value="CA">California</option><option value="other">Another state</option></select>
    <legend class="sub">8. Do you itemize deductions on your federal return?</legend>
    <label class="opt"><input type="radio" name="itemize" value="yes"> Yes</label>
    <label class="opt"><input type="radio" name="itemize" value="no"> No, I take the standard deduction</label>
    <label class="opt"><input type="radio" name="itemize" value="unsure"> Not sure</label>
    <legend class="sub">9. Optional: your top federal tax bracket</legend>
    <select name="bracket" aria-label="Federal tax bracket"><option value="">Skip</option><option>10</option><option>12</option><option>22</option><option>24</option><option>32</option><option>35</option><option>37</option></select>
  </fieldset>
  <div class="tax-nav">
    <button type="button" class="btn btn-outline btn-sm" data-back>Back</button>
    <span class="tax-progress" data-progress aria-live="polite"></span>
    <button type="button" class="btn btn-primary btn-sm" data-next>Next</button>
  </div>
</form>
<div class="tax-result" data-tax-result hidden tabindex="-1"></div>
<noscript><p class="lead">The checker needs JavaScript. The full rules are explained below.</p></noscript>'''

body = f'''<nav class="tool-crumbs" aria-label="breadcrumb"><a href="/">Home</a><span>/</span><span>Scam loss tax deduction checker</span></nav>
<h1>Is my scam loss tax deductible?</h1>
<p class="lead">Answer a few questions to see whether your loss looks like the scams the IRS said can be deducted on a US federal return, what figure would be used, and what to take to a tax preparer. Based on IRS Chief Counsel Advice memo 202511015. Last reviewed {REVIEWED}.</p>
<div class="trust-grid">
  <div class="trust-note who"><b>General information, not tax advice.</b>Level Plain Pro is not a tax adviser. Use this to prepare for a conversation with a tax professional.</div>
  <div class="trust-note free"><b>Nothing is stored or sent.</b>Your answers stay in your browser. They are not saved, and they are not sent to us or anyone else.</div>
  <div class="trust-note warn"><b>No help? Free clinics exist.</b>Low Income Taxpayer Clinics, listed by the IRS Taxpayer Advocate Service, help people who can't pay a preparer.</div>
</div>
<section class="tool-section tax-tool" aria-label="Deduction checker">
{FORM}
</section>

<section class="tool-section" id="rules">
  <h2>When can a scam loss be deducted?</h2>
  <p>For individuals, the tax code allows a theft loss deduction in three situations: the loss happened in a trade or business, in a <b>transaction entered into for profit</b>, or it was a personal loss caused by a federally declared disaster (from 2026, state-declared disasters count too).</p>
  <p>The Tax Cuts and Jobs Act limited personal theft losses for 2018 to 2025, and the One Big Beautiful Bill Act (July 2025) made that limit permanent. So for most scam victims in 2026 and later, the question is still whether the money was handed over with a profit motive.</p>
  <p>According to the IRS Taxpayer Advocate Service, three conditions must be met: the loss must come from conduct that counts as theft under state law, there must be no reasonable prospect of getting the money back, and the loss must come from a transaction entered into for profit.</p>

  <h3>The five IRS examples</h3>
  <p>In March 2025 the IRS Office of Chief Counsel released memo 202511015, which walked through five scams:</p>
  <div class="table-wrap"><table class="tax-table"><thead><tr><th>Scam</th><th>IRS answer</th><th>Why</th></tr></thead><tbody>{ex_rows}</tbody></table></div>

  <h3>Which year to claim it</h3>
  <p>A theft loss is treated as happening in the year you <b>discover</b> it, not the year the money left your account. If there is still a reasonable chance of getting money back (a bank claim, insurance, a lawsuit or a government remission claim), the deduction may have to wait, or be reduced by what you expect to recover.</p>

  <h3>If the money came from an IRA or 401(k)</h3>
  <p>Money withdrawn from a retirement account to pay a scammer is usually still taxable income, and an early-withdrawal penalty may apply. Where the theft loss is deductible, it can offset some of that income, but the discovery year may differ from the withdrawal year. The Taxpayer Advocate has flagged this as a gap in the law.</p>

  <h3>California residents</h3>
  <p>California did not adopt the federal limit on personal theft losses, so more Californian victims may be able to deduct a loss on their state return. This comes from secondary sources, including a California Lawyers Association paper; confirm it with a preparer.</p>

  <h3>Could the law change?</h3>
  <p>The Tax Relief for Fraud Victims Act would make qualifying fraud losses deductible and ease the tax on retirement withdrawals taken by scammers. H.R. 6999 was introduced on 9 January 2026. A bill with the same name, H.R. 9500, was approved 39 to 0 by the House Ways and Means Committee in July 2026, and news reports say the full House passed it in September 2026. <b>As of {REVIEWED}, it is not law.</b> We update this checker if it becomes law.</p>

  <h3>Records to keep</h3>
  <ul>
    <li>Bank, exchange and wallet statements showing each payment, with dates and amounts</li>
    <li>Screenshots of the platform, app or website, and every message with the scammer</li>
    <li>Reports you filed with the police, the FBI (IC3) or the FTC, and their reference numbers</li>
    <li>Any letters from your bank or exchange about refund claims, and records of anything recovered</li>
    <li>Retirement account withdrawal statements (Form 1099-R) if money came from an IRA or 401(k)</li>
  </ul>
  <p>Losses are reported on IRS Form 4684 (Casualties and Thefts) and claimed as an itemized deduction on Schedule A, so they only help if itemizing beats your standard deduction. A preparer can confirm how this applies to you.</p>
</section>

<section class="tool-section" id="sources">
  <h2>Sources</h2>
  <ul>
    <li>IRS Office of Chief Counsel, Chief Counsel Advice memorandum 202511015 (released 14 March 2025)</li>
    <li>National Taxpayer Advocate, "IRS Chief Counsel Advice on Theft Loss Deductions for Scam Victims" (April 2025)</li>
    <li>IRS, Instructions for Form 4684 (2025), "Losses From Financial Scams" and "Limitation on personal casualty and theft losses"</li>
    <li>IRS, "Casualty loss deduction expanded and made permanent" (One Big Beautiful Bill Act, P.L. 119-21)</li>
    <li>H.R. 6999 and H.R. 9500, Tax Relief for Fraud Victims Act, 119th Congress</li>
    <li>California Lawyers Association, "A Proposal for Fair and Consistent Tax Treatment for Online Scam Victims" (November 2026)</li>
  </ul>
  <div class="cite-box" style="margin-top:16px"><b>Cite this page</b><code>Level Plain Pro, "Scam loss tax deduction checker," last reviewed {REVIEWED}, levelplainpro.com/scam-tax-deduction.html</code></div>
</section>'''

faq = [
    ("Is a scam loss tax deductible?", "Sometimes. Under current federal law an individual can usually deduct a scam loss only if the money was handed over in a transaction entered into for profit, such as a fake investment, or was moved to protect and reinvest savings. Personal scams such as romance or fake-kidnapping scams are generally not deductible."),
    ("Which IRS guidance covers scam losses?", "IRS Chief Counsel Advice memorandum 202511015, released on 14 March 2025, walks through five scam examples. It found compromised-account, pig-butchering and phishing scams deductible, and romance and fake-kidnapping scams not deductible."),
    ("Which year do I claim a scam loss in?", "A theft loss is treated as sustained in the year you discover it, as long as there is no reasonable prospect of recovering the money."),
    ("Is the Tax Relief for Fraud Victims Act law?", f"No. As of {REVIEWED}, the Tax Relief for Fraud Victims Act has not become law."),
]
schema = [
    {"@context": "https://schema.org", "@type": "WebApplication", "name": "Scam loss tax deduction checker", "url": BASE + "scam-tax-deduction.html",
     "applicationCategory": "FinanceApplication", "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
     "creator": {"@type": "Organization", "name": "Level Plain Pro", "url": BASE}},
    {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
]
open("scam-tax-deduction.html", "w", encoding="utf-8").write(page(
    path="scam-tax-deduction.html", current="/scam-tax-deduction.html",
    title="Is My Scam Loss Tax Deductible? Free Checker | Level Plain Pro",
    description="Free checker for US scam victims: see whether your loss looks like the scams the IRS said are deductible (memo 202511015), what to claim, and records to keep.",
    body=body, schema=schema, scripts=["/js/tax-checker.js"]))
print("built scam-tax-deduction.html")
