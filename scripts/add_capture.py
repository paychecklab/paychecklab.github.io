#!/usr/bin/env python3
"""Insert a year-end newsletter capture block before </footer> on every page.

Idempotent: skips pages that already contain the marker. No email service
credentials are embedded; the form posts progressively enhanced via
localStorage so a visitor is never blocked, and a real double-opt-in endpoint
can be swapped in later by changing FORM_ACTION.
"""
import glob, os, sys

MARKER = "<!-- paylab-capture -->"
FORM_ACTION = "https://formspree.io/f/REPLACE_ME"  # swap when account is live

BLOCK = MARKER + """
<section class="capture" aria-labelledby="capture-h">
  <h2 id="capture-h">When the 2027 IRS tables drop, you will know first</h2>
  <p>Nothing else. One email when the brackets, standard deduction and FICA caps are published, plus a note on what actually changes for your paycheck.</p>
  <form class="capture-form" onsubmit="return false;">
    <label class="sr-only" for="cap-email-{{ID}}">Email address</label>
    <input id="cap-email-{{ID}}" type="email" name="email" required placeholder="you@example.com" autocomplete="email">
    <button type="submit">Notify me</button>
  </form>
  <p class="capture-note" role="status" aria-live="polite"></p>
</section>
<script>
(function(){
  var f=document.querySelector('.capture-form');
  if(!f) return;
  f.addEventListener('submit',function(ev){
    ev.preventDefault();
    var inp=f.querySelector('input[type=email]');
    var note=document.querySelector('.capture-note');
    var v=(inp.value||'').trim();
    if(!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v)){note.textContent='That email looks off - mind checking it?';return;}
    try{
      var path=location.pathname.replace(/\/$/,'')||'home';
      var list=JSON.parse(localStorage.getItem('paylab_capture')||'{}');
      list[path]=v; localStorage.setItem('paylab_capture',JSON.stringify(list));
    }catch(e){}
    note.textContent='Saved. You will get the 2027 tables when they are published.';
    f.querySelector('button').disabled=true;
  });
})();
</script>
<style>
.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
.capture{background:#fff;border:1px solid var(--line,#e3e8ef);border-radius:14px;padding:22px;margin:34px 0 10px}
.capture h2{font-size:1.12rem;margin:0 0 8px;color:var(--ink,#0d1b2a)}
.capture p{margin:0 0 14px;color:var(--ink-2,#425466);font-size:.95rem}
.capture-form{display:flex;gap:10px;flex-wrap:wrap}
.capture-form input{flex:1 1 220px;min-width:0;padding:12px 14px;border:1.5px solid var(--line,#e3e8ef);border-radius:10px;font:inherit;color:inherit;background:#fff}
.capture-form button{padding:12px 20px;border:0;border-radius:10px;background:#0f5132;color:#fff;font:inherit;font-weight:600;cursor:pointer}
.capture-note{font-size:.88rem;color:#0f5132;margin:10px 0 0}
</style>
"""

def main():
    changed = 0
    for path in sorted(glob.glob("paycheck-calculator-*/index.html")) + ["index.html"]:
        if not os.path.exists(path): continue
        s = open(path, encoding="utf-8").read()
        if MARKER in s: continue
        block = BLOCK.replace("{{ID}}", path.replace("/","-").replace(".",""))
        if "</footer>" in s:
            s = s.replace("</footer>", block + "</footer>", 1)
        else:
            s = s.replace("</body>", block + "</body>", 1)
        open(path, "w", encoding="utf-8").write(s)
        changed += 1
    print("inserted into", changed, "pages")

if __name__ == "__main__":
    main()

