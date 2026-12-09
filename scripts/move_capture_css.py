#!/usr/bin/env python3
"""Move the email-capture CSS out of every page and into /assets/site.css."""
import glob, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CSS = os.path.join(ROOT, "assets", "site.css")

caps = set()
pages = sorted(glob.glob(os.path.join(ROOT, "*/index.html"))) + [os.path.join(ROOT, "index.html")]

for p in pages:
    s = open(p, encoding="utf-8").read()
    m = re.search(r"<style>\s*\n?\.sr-only\{[^<]*</style>", s)
    if not m:
        continue
    body = m.group(0)
    body = re.sub(r"^<style>|</style>$", "", body).strip()
    caps.add(body)
    s = s[:m.start()] + s[m.end():]
    open(p, "w", encoding="utf-8").write(s)

print("capture css variants found:", len(caps))
css = open(CSS, encoding="utf-8").read()
block = max(caps, key=len) if caps else ""
if block and ".capture-form" not in css:
    css = css.rstrip() + "\n\n/* newsletter capture block */\n" + block + "\n"
    open(CSS, "w", encoding="utf-8").write(css)
    print("appended capture css, total", len(css))

# report
left = [p for p in pages if ".sr-only{" in open(p).read()]
print("pages still carrying capture css:", left)

