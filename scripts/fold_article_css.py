#!/usr/bin/env python3
"""Fold the small leftover inline style on about/contact/privacy/terms into site.css."""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
site = os.path.join(ROOT, "assets", "site.css")
css = open(site, encoding="utf-8").read()

EXTRA = """
/* long-form legal / info pages */
article{max-width:760px;margin:0 auto;padding:32px 20px 64px;line-height:1.65}
article h1{font-size:1.9rem;line-height:1.25;margin:.2em 0 .6em}
article h2{font-size:1.2rem;margin:1.8em 0 .5em}
article p,article li{color:var(--ink-2)}
article a{color:var(--accent)}
"""

if "article{max-width:760px" not in css:
    css = css.rstrip() + EXTRA
    open(site, "w", encoding="utf-8").write(css)
    print("appended article rules")

for p in ["about", "contact", "privacy", "terms"]:
    f = os.path.join(ROOT, p, "index.html")
    s = open(f, encoding="utf-8").read()
    s2 = re.sub(r"<style>\s*article\{max-width:760px.*?\.back\{[^}]*\}\s*</style>", "", s, flags=re.S)
    if s2 != s:
        open(f, "w", encoding="utf-8").write(s2)
        print("cleaned", p)

