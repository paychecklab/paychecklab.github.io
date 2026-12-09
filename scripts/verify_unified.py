#!/usr/bin/env python3
"""Final check: every page links exactly one stylesheet, no inline design CSS left,
and both stylesheets exist on disk."""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = []
for p in sorted(glob.glob(os.path.join(ROOT, "*/index.html"))) + [os.path.join(ROOT, "index.html")]:
    rel = os.path.relpath(p, ROOT)
    s = open(p, encoding="utf-8").read()
    links = re.findall(r'href="(/assets/[a-z]+\.css)"', s)
    inline = [len(b) for b in re.findall(r"<style[^>]*>(.*?)</style>", s, re.S) if len(b) > 200]
    disk_ok = all(os.path.exists(os.path.join(ROOT, l.lstrip("/"))) for l in links)
    if len(links) != 1 or not disk_ok or inline:
        bad.append((rel, links, inline))

print("pages:", len(glob.glob(os.path.join(ROOT, "*/index.html"))) + 1)
print("bad:", len(bad))
for b in bad[:10]:
    print(" ", b)
print("site.css bytes:", os.path.getsize(os.path.join(ROOT, "assets", "site.css")))
print("brand.css bytes:", os.path.getsize(os.path.join(ROOT, "assets", "brand.css")))

