#!/usr/bin/env python3
"""Replace the repeated top <nav> on all pages with a nav that includes the state hub."""
import glob, re, os

NAV_OLD_PATTERNS = [
  # state pages: calculator / about / privacy / terms / contact
  ('<nav style="max-width:760px;margin:0 auto;padding:18px 20px 0;font-size:.88rem">'
   '<a href="/">Calculator</a> &middot; <a href="/about/">About</a> &middot; '
   '<a href="/privacy/">Privacy</a> &middot; <a href="/terms/">Terms</a> &middot; '
   '<a href="/contact/">Contact</a></nav>',),
]

def main():
    changed = 0
    for path in sorted(glob.glob("paycheck-calculator-*/index.html")) + sorted(glob.glob("*/index.html")):
        s = open(path, encoding="utf-8").read()
        if ">All states<" in s or 'href="/paycheck-calculator/"' in s:
            continue
        new_nav = ('<nav style="max-width:760px;margin:0 auto;padding:18px 20px 0;font-size:.88rem">'
                   '<a href="/">Calculator</a> &middot; <a href="/paycheck-calculator/">All states</a> &middot; '
                   '<a href="/about/">About</a> &middot; <a href="/contact/">Contact</a></nav>')
        done = False
        for tup in NAV_OLD_PATTERNS:
            if tup[0] in s:
                s = s.replace(tup[0], new_nav, 1); done = True; break
        if done:
            open(path, "w", encoding="utf-8").write(s); changed += 1
    print("nav updated on", changed, "pages")

if __name__ == "__main__":
    main()

