#!/usr/bin/env python3
"""Now that /assets/site.css is the single stylesheet, normalise the 25 pages that
were generated with a slimmer CSS variant so every state page uses it fully.

The generated pages were missing (compared with the original 25):
  - .badge / .card / .faq / .big result-card rules
  - mobile table rules
They already inherit all of that from site.css now, so the only thing left is to
confirm no page relies on a rule that only existed inline. This script reports.
"""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
css = open(os.path.join(ROOT, "assets", "site.css"), encoding="utf-8").read()

# every class used in markup vs every class defined in the stylesheet
defined = set(re.findall(r"\.([a-zA-Z][\w-]*)", css))
missing = {}
for p in sorted(glob.glob(os.path.join(ROOT, "*/index.html"))) + [os.path.join(ROOT, "index.html")]:
    s = open(p, encoding="utf-8").read()
    body = re.sub(r"<script.*?</script>", "", s, flags=re.S)
    used = set()
    for m in re.findall(r'class="([^"]+)"', body):
        used.update(m.split())
    gap = sorted(c for c in used if c not in defined)
    if gap:
        missing[os.path.relpath(p, ROOT)] = gap

print("pages with undefined classes:", len(missing))
for k, v in list(missing.items())[:12]:
    print(" ", k, v[:8])

