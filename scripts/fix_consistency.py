#!/usr/bin/env python3
"""Two fixes:
1. Homepage state grid lists 25 states but claims "All 50 states" -> list all 50, keep order.
2. generated state pages + hub: align body/font-feature tokens with the existing pages.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STATES = json.load(open(os.path.join(HERE, "state_data.json"), encoding="utf-8"))
CURATED = ["arizona","california","colorado","florida","georgia","illinois","indiana",
 "maryland","massachusetts","michigan","minnesota","missouri","nevada","new-jersey",
 "new-york","north-carolina","ohio","oregon","pennsylvania","tennessee","texas","utah",
 "virginia","washington","wisconsin"]

def display(slug):
    if slug in STATES: return STATES[slug]["name"]
    return " ".join(w.capitalize() for w in slug.split("-"))

all_slugs = []
for d in sorted(os.listdir(ROOT)):
    if d.startswith("paycheck-calculator-") and os.path.isdir(os.path.join(ROOT, d)):
        all_slugs.append(d[len("paycheck-calculator-"):])

ordered = CURATED + sorted([s for s in all_slugs if s not in CURATED], key=display)

# --- 1. homepage grid ---
p = os.path.join(ROOT, "index.html")
s = open(p, encoding="utf-8").read()
new_links = "\n".join(
    f'      <a href="/paycheck-calculator-{slug}/">{display(slug)}<span>2026</span></a>'
    for slug in ordered)
s2 = re.sub(r'(<div class="statelist">)(.*?)(\n    </div>)',
            lambda m: m.group(1) + "\n" + new_links + m.group(3),
            s, count=1, flags=re.S)
if s2 != s:
    open(p, "w", encoding="utf-8").write(s2)
    print("homepage grid ->", len(ordered), "states")
else:
    print("homepage grid unchanged")

# --- 2. font-feature tokens on generated pages ---
TARGET = 'body{font-family:ui-sans-serif,-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,"Helvetica Neue",sans-serif;line-height:1.65;'
FIXED = ('body{font-family:ui-sans-serif,-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,"Helvetica Neue",sans-serif;'
         'font-feature-settings:"cv02","cv03","cv04","cv11";line-height:1.65;')
n = 0
for path in [os.path.join(ROOT, d, "index.html") for d in os.listdir(ROOT)
             if d.startswith("paycheck-calculator-") and os.path.isdir(os.path.join(ROOT, d))]:
    t = open(path, encoding="utf-8").read()
    if TARGET in t:
        open(path, "w", encoding="utf-8").write(t.replace(TARGET, FIXED, 1)); n += 1
print("font tokens aligned on", n, "pages")

