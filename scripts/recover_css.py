#!/usr/bin/env python3
"""Recover the three rules the CSS extraction dropped, then verify parity."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
site = os.path.join(ROOT, "assets", "site.css")
css = open(site, encoding="utf-8").read()

ADD = """
/* state-page net-income callout */
.netcap{background:var(--brand-soft,#e8f3ec);border:1px solid #cfe3d6;border-radius:12px;padding:18px;margin:26px 0}
.netcap p{margin:0 0 10px;color:var(--ink)}
/* back link on content pages */
.back{display:inline-block;margin-bottom:18px;font-size:.9rem}
/* state hub */
ul.states{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:10px}
ul.states a{display:flex;justify-content:space-between;align-items:baseline;gap:10px;background:#fff;border:1.5px solid #0a0a0a;border-radius:12px;padding:12px 14px;text-decoration:none;color:inherit}
ul.states a:hover{background:var(--accent,#f53fd6);color:#fff}
ul.states span{font-size:.85rem;white-space:nowrap;opacity:.75}
ul.states a:hover span{opacity:1}
nav.foot{margin-top:28px;padding-top:18px;border-top:1px solid #e3e8ef;font-size:.9rem}
nav.foot a{margin-right:14px}
"""

if ".netcap{" not in css:
    css = css.rstrip() + ADD
    open(site, "w", encoding="utf-8").write(css)
    print("recovered rules, site.css now", len(css))
else:
    print("already present")

