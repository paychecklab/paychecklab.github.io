#!/usr/bin/env python3
"""Build /paycheck-calculator/ — a state index hub listing all 50 states.

Every state page already exists at /paycheck-calculator-<slug>/. This adds one
crawlable, human-readable hub so visitors and Google both find all states from
a single URL, instead of relying on the homepage grid alone.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STATES = json.load(open(os.path.join(HERE, "state_data.json"), encoding="utf-8"))

NO_TAX = ["alaska", "florida", "nevada", "new-hampshire", "south-dakota",
          "tennessee", "texas", "washington", "wyoming"]

def rate_label(slug, s):
    if s.get("none") or slug in NO_TAX:
        return "No state income tax"
    rates = sorted({r for _, r in s["brackets"]})
    if len(rates) == 1:
        return f"Flat {max(rates)*100:.2f}%"
    return f"{min(rates)*100:.2f}% – {max(rates)*100:.2f}%"

# every state that has a page on the site (50 paid + 9 no-tax overlap handled by loop)
PAGES = {}
for d in sorted(os.listdir(ROOT)):
    if d.startswith("paycheck-calculator-") and os.path.isdir(os.path.join(ROOT, d)):
        PAGES[d[len("paycheck-calculator-"):]] = os.path.join(ROOT, d, "index.html")

def display(slug):
    if slug in STATES:
        return STATES[slug]["name"]
    return " ".join(w.capitalize() for w in slug.split("-"))

rows = []
for slug in sorted(PAGES, key=lambda x: display(x)):
    s = STATES.get(slug)
    if s:
        note = rate_label(slug, s)
    elif slug in NO_TAX:
        note = "No state income tax"
    else:
        note = "State income tax applies"
    rows.append(
        f'<li><a href="/paycheck-calculator-{slug}/"><strong>{display(slug)}</strong>'
        f'<span>{note}</span></a></li>'
    )

HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Paycheck Calculator by State - All 50 States, 2026 Rates | PaycheckLab</title>
<meta name="description" content="Pick your state and see 2026 take-home pay after federal tax, FICA and state income tax. All 50 states, real 2026 brackets, no sign-up.">
<link rel="canonical" href="https://paychecklab.app/paycheck-calculator/">
<meta name="robots" content="index,follow">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:title" content="Paycheck Calculator by State - All 50 States (2026)">
<meta property="og:description" content="See 2026 take-home pay by state after federal tax, FICA and state income tax.">
<meta property="og:url" content="https://paychecklab.app/paycheck-calculator/">
<meta property="og:type" content="website">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8212832228328571" crossorigin="anonymous"></script>
<style>
:root{--ink:#0d1b2a;--ink-2:#425466;--line:#e3e8ef;--bg:#f7f9fc;--accent:#0f5132}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header{padding:16px 20px;border-bottom:1px solid var(--line);background:#fff}
header a{color:var(--ink);text-decoration:none;font-weight:700;font-size:1.05rem}
main{max-width:900px;margin:0 auto;padding:28px 20px 60px}
h1{font-size:1.7rem;line-height:1.25;margin:0 0 10px}
p.lead{color:var(--ink-2);margin:0 0 24px}
ul.states{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:10px}
ul.states a{display:flex;justify-content:space-between;align-items:baseline;gap:10px;background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 14px;text-decoration:none;color:var(--ink)}
ul.states a:hover{border-color:var(--accent)}
ul.states span{color:var(--ink-2);font-size:.85rem;white-space:nowrap}
nav.foot{margin-top:28px;padding-top:18px;border-top:1px solid var(--line);font-size:.9rem}
nav.foot a{color:var(--ink-2);margin-right:14px}
</style>
</head>
<body>
<header><a href="/">PaycheckLab</a></header>
<main>
<h1>Paycheck calculator by state</h1>
<p class="lead">All 50 states, 2026 tax year. Each page shows what $50,000, $75,000 and $100,000 actually take home after federal income tax, Social Security, Medicare and that state's income tax.</p>
<ul class="states">
__ROWS__
</ul>
<p style="margin-top:26px"><a href="/"><strong>Run your own number</strong></a> - the full calculator with filing status and pre-tax deductions.</p>
<nav class="foot"><a href="/about/">About</a><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a><a href="/contact/">Contact</a></nav>
</main>
</body>
</html>
"""

os.makedirs(os.path.join(ROOT, "paycheck-calculator"), exist_ok=True)
open(os.path.join(ROOT, "paycheck-calculator", "index.html"), "w", encoding="utf-8").write(
    HTML.replace("__ROWS__", "\n".join(rows)))
print("wrote hub with", len(rows), "states")

