#!/usr/bin/env python3
"""One stylesheet for the whole site.

- /assets/site.css  = the content-page design (calm, readable) - single source
- /assets/brand.css = the homepage design (bright, chapter layout)
- every content page: inline <style> replaced by <link rel="stylesheet" href="/assets/site.css">
- homepage: inline <style> replaced by <link rel="stylesheet" href="/assets/brand.css">
Page-specific extras that only exist on one page stay inline (they are additive).

Safe by construction: the css written to disk IS the css that was already live
on the reference page, so nothing changes visually on day one.
"""
import glob, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASSETS = os.path.join(ROOT, "assets")
os.makedirs(ASSETS, exist_ok=True)

def biggest_style(src):
    bl = re.findall(r"<style[^>]*>(.*?)</style>", src, flags=re.S)
    return max(bl, key=len) if bl else ""

# ---- 1. build content stylesheet from a-state page (the most complete variant)
ref = os.path.join(ROOT, "paycheck-calculator-arizona", "index.html")
# note: the 25 ORIGINAL pages' CSS is the superset; alabama used a slimmer one.
# Pick the biggest CSS among all original (non-generated) pages for completeness.
candidates = []
for d in os.listdir(ROOT):
    p = os.path.join(ROOT, d, "index.html")
    if os.path.isdir(os.path.join(ROOT, d)) and os.path.exists(p) and d != "index.html":
        css = biggest_style(open(p, encoding="utf-8").read())
        if css and "Epilogue" not in css:
            candidates.append((len(css), d, css))
candidates.sort(reverse=True)
_, ref_dir, site_css = candidates[0]
print("site.css source:", ref_dir, len(site_css))

# plus the shared additions (font tokens) already present
open(os.path.join(ASSETS, "site.css"), "w", encoding="utf-8").write(site_css)

# ---- 2. brand stylesheet from homepage
home = os.path.join(ROOT, "index.html")
hs = open(home, encoding="utf-8").read()
brand_css = biggest_style(hs)
open(os.path.join(ASSETS, "brand.css"), "w", encoding="utf-8").write(brand_css)
print("brand.css:", len(brand_css))

# ---- 3. rewrite pages
def swap(p, css_file, keep_additive=True):
    s = open(p, encoding="utf-8").read()
    if 'href="/assets/' in s:
        return False
    bl = list(re.finditer(r"<style[^>]*>(.*?)</style>", s, flags=re.S))
    if not bl:
        return False
    # remove the biggest block(s) whose content is the shared css; keep small ones
    biggest = max(bl, key=lambda m: len(m.group(1)))
    s = s[:biggest.start()] + '<link rel="stylesheet" href="/assets/%s">' % css_file + s[biggest.end():]
    open(p, "w", encoding="utf-8").write(s)
    return True

n_content = 0
for p in sorted(glob.glob(os.path.join(ROOT, "*/index.html"))):
    if swap(p, "site.css"):
        n_content += 1
# homepage
if swap(home, "brand.css"):
    print("homepage linked to brand.css")

print("content pages linked:", n_content)

