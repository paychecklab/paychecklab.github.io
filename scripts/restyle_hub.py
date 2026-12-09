#!/usr/bin/env python3
"""Apply the homepage design language (Epilogue + bright field colours) to the state hub."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

HEAD_OLD = '<style>\n:root{--ink:#0d1b2a;--ink-2:#425466;--line:#e3e8ef;--bg:#f7f9fc;--accent:#0f5132}'
HEAD_NEW = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
 '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
 '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Epilogue:wght@400;500;700;900&display=swap">\n'
 '<style>\n:root{--ink:#0a0a0a;--ink-2:#425466;--line:#e3e8ef;--bg:#ffd249;'
 '--field-2:#e8f3ec;--field-3:#e6eefc;--field-4:#fff5e1;--accent:#f53fd6}')

BODY_OLD = ('body{margin:0;background:var(--bg);color:var(--ink);'
 'font:16px/1.65 -apple-system,BlinkMacSystemFont,\"Segoe UI\",Roboto,Helvetica,Arial,sans-serif}')
BODY_NEW = ('body{margin:0;background:var(--bg);color:var(--ink);'
 'font-family:Epilogue,ui-sans-serif,system-ui,-apple-system,\"Segoe UI\",sans-serif;'
 'line-height:1.65;-webkit-font-smoothing:antialiased}')

MORE_CSS = """
main{max-width:900px;margin:0 auto;padding:36px 20px 80px}
h1{font-weight:900;letter-spacing:-.03em;font-size:clamp(2rem,5vw,3rem);line-height:1.08}
ul.states a{background:#fff;border:1.5px solid #0a0a0a;border-radius:12px}
ul.states a:hover{background:var(--accent);color:#fff}
ul.states a:hover span{color:#fff}
header{border-bottom:1.5px solid #0a0a0a;background:var(--bg)}
header a{font-family:Epilogue,ui-sans-serif,sans-serif;font-weight:900;letter-spacing:-.02em}
"""

path = os.path.join(ROOT, "paycheck-calculator", "index.html")
s = open(path, encoding="utf-8").read()
before = s
s = s.replace(HEAD_OLD, HEAD_NEW, 1).replace(BODY_OLD, BODY_NEW, 1)
s = s.replace("</style>", MORE_CSS + "</style>", 1)
open(path, "w", encoding="utf-8").write(s)
print("changed:", s != before, "| epilogue:", "Epilogue" in s, "| pink:", "f53fd6" in s)

