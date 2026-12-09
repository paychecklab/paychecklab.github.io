#!/usr/bin/env python3
"""Extract the CONTENT pages' shared CSS into /assets/site.css, then replace the
inline <style> in every content page with a <link>. Homepage keeps its own
brand CSS. This makes the site one stylesheet, not 60 copies of near-identical CSS.
"""
import glob, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

BRAND = {"index.html"}  # homepage stays as-is

pages = sorted(glob.glob(os.path.join(ROOT, "*/index.html"))) + [os.path.join(ROOT, "index.html")]
pages = [p for p in pages if os.path.relpath(p, ROOT) not in BRAND]

# find the largest common inline style block across content pages
def blocks(p):
    s = open(p, encoding="utf-8").read()
    return re.findall(r"<style[^>]*>(.*?)</style>", s, flags=re.S), s

key_pages = ["about", "25-an-hour-is-how-much-a-year", "paycheck-calculator-arizona", "paycheck-calculator-iowa"]
texts = {}
for k in key_pages:
    p = os.path.join(ROOT, k, "index.html")
    if os.path.exists(p):
        bl, _ = blocks(p)
        texts[k] = max(bl, key=len) if bl else ""

base = max(texts.values(), key=len)
print("base css from", [k for k, v in texts.items() if v == base], "len", len(base))

# normalise whitespace for comparison
def norm(t):
    return re.sub(r"\s+", " ", t).strip()

base_n = norm(base)
same = diff = 0
out_css = base

for p in pages:
    bl, src = blocks(p)
    if not bl:
        diff += 1
        continue
    biggest = max(bl, key=len)
    if norm(biggest) == base_n:
        same += 1
    else:
        diff += 1
        print("DIFFERS:", os.path.relpath(p, ROOT), len(biggest))

print("identical:", same, "differing:", diff)
open(os.path.join(HERE, "_css_probe.txt"), "w").write("\n".join(sorted(k for k in texts)))

