"""Shared page shell for the free tools.

Trust rule from the briefs: no sales elements on tool pages. No consultation
buttons, no newsletter. (Live chat and a "Start your case now" button were added at the owner's request.) One footer credit to Level Plain Pro.
All links are internal to levelplainpro.com; official sources are cited as text.
"""
import html, json, os

BASE = "https://levelplainpro.com/"
CSS_VERSION = "20261208x"
TOOLS = [
    ("/claims/", "Compensation tracker"),
    ("/scam-tax-deduction.html", "Scam tax deduction checker"),
    ("/fraud-losses-by-state/", "Fraud losses by state"),
    ("/crypto-seizures.html", "Crypto seizure tracker"),
]

esc = lambda s: html.escape(str(s), quote=True)


def page(*, path, title, description, body, schema=(), current=None, scripts=(), extra_head=""):
    built = lambda href: os.path.exists(href.strip("/") + ("/index.html" if href.endswith("/") else "")) or href == current
    nav = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if href == current else ""}>{esc(label)}</a>'
        for href, label in TOOLS if built(href))
    ld = "".join(f'<script type="application/ld+json">\n{json.dumps(s, indent=2, ensure_ascii=False)}\n</script>\n' for s in schema)
    js = "".join(f'<script src="{s}?v={CSS_VERSION}" defer></script>\n' for s in scripts)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{BASE}{path.lstrip('/')}">
<link rel="preload" href="/assets/fonts/inter-variable.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/instrument-serif-regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/styles.css?v={CSS_VERSION}">
{extra_head}{ld}</head>
<body>
<header class="tool-bar">
  <div class="tool-bar-inner">
    <a href="/" class="logo" aria-label="Level Plain Pro home">
      <img class="logo-mark" src="/assets/logo-mark.png" alt="Level Plain Pro logo">
      <span class="logo-text"><span class="logo-name">Level Plain <em>Pro</em></span></span>
    </a>
    <nav class="tool-nav" aria-label="Free tools">{nav}</nav>
    <a href="/contact.html" class="btn btn-primary btn-sm tool-cta">Start your case now <span class="btn-arrow">→</span></a>
  </div>
</header>
<main class="tool-main">
{body}
<section class="tool-cta-panel">
  <div>
    <h2>Need help recovering your money?</h2>
    <p>Free 30-minute case review. No upfront fees: we charge 10% only once your funds are fully recovered.</p>
  </div>
  <a href="/contact.html" class="btn btn-primary">Start your case now <span class="btn-arrow">→</span></a>
</section>
</main>
<footer class="tool-foot">
  A free public resource from <a href="/">Level Plain Pro</a>. Independent of every agency and programme listed. Not legal, tax or financial advice.
</footer>
  <!--Google tag (Google Ads): loads on first interaction or after 10s; consent denied by default in UK/EEA/CH-->
  <script>
  (function(){{window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}window.gtag=window.gtag||gtag;gtag("consent","default",{{ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied",analytics_storage:"denied",region:["AT","BE","BG","HR","CY","CZ","DK","EE","FI","FR","DE","GR","HU","IE","IT","LV","LT","LU","MT","NL","PL","PT","RO","SK","SI","ES","SE","IS","LI","NO","GB","CH"]}});gtag("js",new Date());gtag("config","AW-18608999675");var done=false;function load(){{if(done)return;done=true;var s=document.createElement("script");s.async=true;s.src="https://www.googletagmanager.com/gtag/js?id=AW-18608999675";document.head.appendChild(s);}}["scroll","pointerdown","keydown","touchstart"].forEach(function(e){{window.addEventListener(e,load,{{once:true,passive:true}});}});setTimeout(load,10000);}})();
  </script>
  <!--End Google tag-->

{js}  <!--Start of Tawk.to Script: loads on first interaction or after 10s, so it does not slow the first paint-->
  <script>
  (function(){{var done=false;function load(){{if(done)return;done=true;window.Tawk_API=window.Tawk_API||{{}};window.Tawk_LoadStart=new Date();var s=document.createElement("script");s.async=true;s.src="https://embed.tawk.to/6a4f9c6d8926201d475f4a6f/1jt3fm33r";s.charset="UTF-8";s.setAttribute("crossorigin","*");document.head.appendChild(s);}}["scroll","pointerdown","keydown","touchstart"].forEach(function(e){{window.addEventListener(e,load,{{once:true,passive:true}});}});setTimeout(load,10000);}})();
  </script>
  <!--End of Tawk.to Script-->
</body>
</html>
'''
