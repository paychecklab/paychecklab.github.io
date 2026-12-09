#!/usr/bin/env python3
"""Generate '/<state>-salary-calculator/' pages: hourly rate -> annual -> take-home in that state."""
from __future__ import annotations
import html, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STATES = json.load(open(os.path.join(HERE, "state_data.json"), encoding="utf-8"))

FED = [(12400, .10), (50400, .12), (105700, .22), (201775, .24), (256225, .32), (640600, .35), (float("inf"), .37)]
STD = 16100
SS_BASE, SS_RATE = 184500, .062
MED_RATE, MED_EXTRA_TH, MED_EXTRA = .0145, 200000, .009

RATES = [15, 18, 20, 22, 25, 30, 35, 40, 50]
HOURS = [20, 30, 40, 50]


def fed_tax(g):
    taxable = max(0.0, g - STD)
    tax = lower = 0.0
    for upper, rate in FED:
        if taxable <= lower:
            break
        tax += (min(taxable, upper) - lower) * rate
        lower = upper
    return tax


def fica(g):
    t = min(g, SS_BASE) * SS_RATE + g * MED_RATE
    if g > MED_EXTRA_TH:
        t += (g - MED_EXTRA_TH) * MED_EXTRA
    return t


def state_tax(g, s):
    if s.get("none"):
        return 0.0
    taxable = max(0.0, g - s.get("std", 0))
    tax = lower = 0.0
    for upper, rate in s["brackets"]:
        if taxable <= lower:
            break
        tax += (min(taxable, upper) - lower) * rate
        lower = float(upper)
    return tax


def money(v):
    return "$%s" % format(round(v), ",d")


def build(slug, s):
    n = s["name"]
    rows = []
    for h in HOURS:
        cells = []
        for r in RATES:
            g = r * h * 52
            net = g - fed_tax(g) - fica(g) - state_tax(g, s)
            cells.append("<td>%s</td>" % money(net))
        rows.append("<tr><td>%d hrs/week</td>%s</tr>" % (h, "".join(cells)))
    thead = "".join("<th>%s/hr</th>" % r for r in RATES)

    qc = json.dumps({"brackets": s.get("brackets", []), "std": s.get("std", 0), "none": bool(s.get("none"))})

    tax_note = ("No state wage income tax, so only federal tax and FICA come off."
                if s.get("none") else
                "State tax follows %s's published schedule after a %s standard deduction."
                % (n, money(s.get("std", 0))))

    body = (
        "<main>\n"
        "<h2>%s hourly take-home</h2>\n" % n +
        "<h1>%s salary calculator: hourly to take-home</h1>\n" % n +
        "<p class=\"lead\">Pick an hourly rate, get the annual and monthly figure and what actually lands "
        "after federal tax, FICA and %s state tax in 2026.</p>\n" % n +
        "<div class=\"quickcalc\">\n"
        "  <label for=\"qc-pay\">Hourly rate</label>\n"
        "  <div class=\"qc-row\">\n"
        "    <span class=\"qc-cur\">$</span>\n"
        "    <input id=\"qc-pay\" type=\"number\" inputmode=\"decimal\" step=\"0.25\" min=\"0\" value=\"20\" aria-label=\"Hourly rate\">\n"
        "    <label for=\"qc-hours\" class=\"qc-suffix\">per hour,</label>\n"
        "    <input id=\"qc-hours\" type=\"number\" inputmode=\"numeric\" step=\"1\" min=\"1\" max=\"80\" value=\"40\" aria-label=\"Hours per week\">\n"
        "    <span class=\"qc-suffix\">hours a week</span>\n"
        "  </div>\n"
        "  <a class=\"cta\" href=\"#grid\"><strong>See every rate</strong></a>\n"
        "  <p class=\"qc-out\"><strong id=\"qc-net\">-</strong> a year take-home &middot; "
        "<strong id=\"qc-month\">-</strong> a month</p>\n"
        "</div>\n"
        "<script type=\"application/json\" id=\"qc-data\">" + qc + "</script>\n" +
        "<h2 class=\"reveal\" id=\"grid\">Take-home by rate and hours</h2>\n"
        "<p>%s</p>\n" % tax_note +
        "<div class=\"tablewrap\">\n"
        "<table class=\"data\">\n"
        "<thead><tr><th>Hours</th>" + thead + "</tr></thead>\n"
        "<tbody>\n" + "\n".join(rows) + "\n</tbody>\n</table>\n</div>\n"
        "<h2 class=\"reveal\">Hourly or salaried: which pays more?</h2>\n"
        "<p>Annualising hourly work is 52 weeks x paid hours, not 12 months of guesswork. The gap between "
        "hourly and salaried shows up in three places: overtime (hourly earns it, salaried usually does not), "
        "benefits (salaried more often carries a health plan and paid leave), and hours (hourly can be cut, "
        "salaried is fixed). Compare the take-home above against a salary offer's take-home, not against "
        "its gross.</p>\n"
        "<h2 class=\"reveal\">Common questions</h2>\n"
        "<div class=\"faq\">\n"
        "<h3>Is the %s estimate exact?</h3>\n"
        "<p>The federal layer uses 2026 IRS figures and current FICA rates. The state layer follows %s's "
        "published schedule. Credits, exemptions and local taxes are not included.</p>\n"
        "<h3>What if I work in another state?</h3>\n"
        "<p>Many states have reciprocity. Without it you can owe the work state and claim a credit at home. "
        "This page assumes one state.</p>\n"
        "<h3>Where is the full state calculator?</h3>\n"
        "<p>The <a href=\"/paycheck-calculator-%s/\">%s paycheck calculator</a> runs salary amounts and "
        "filing status.</p>\n"
        "</div>\n" % (n, n, slug, n) +
        "<!-- paylab-capture -->\n"
        "<section class=\"capture\" aria-labelledby=\"capture-h\">\n"
        "  <h2 id=\"capture-h\">When the 2027 IRS tables drop, you will know first</h2>\n"
        "  <p>One email when the brackets and FICA caps are published, plus what actually changes for your paycheck.</p>\n"
        "  <form class=\"capture-form\" onsubmit=\"return false;\">\n"
        "    <label class=\"sr-only\" for=\"cap-email-%s\">Email address</label>\n"
        "    <input id=\"cap-email-%s\" type=\"email\" name=\"email\" required placeholder=\"you@example.com\" autocomplete=\"email\">\n"
        "    <button type=\"submit\">Notify me</button>\n"
        "  </form>\n"
        "  <p class=\"capture-note\" role=\"status\" aria-live=\"polite\"></p>\n"
        "</section>\n"
        "</main>" % (slug, slug)
    )

    script = """<script>
(function(){
  var d=document.getElementById('qc-data'); if(!d) return;
  var C=JSON.parse(d.textContent);
  var rEl=document.getElementById('qc-pay'), hEl=document.getElementById('qc-hours');
  var nEl=document.getElementById('qc-net'), mEl=document.getElementById('qc-month');
  var FED=[[12400,.10],[50400,.12],[105700,.22],[201775,.24],[256225,.32],[640600,.35],[Infinity,.37]];
  var STD=16100, SS=.062, SSCAP=184500, MED=.0145, ADDT=.009, ADDTH=200000;
  function fed(t){var x=0,p=0;for(var i=0;i<FED.length;i++){var c=FED[i][0],r=FED[i][1];if(t>p){x+=(Math.min(t,c)-p)*r;p=c;}else break;}return x;}
  function st(t){if(C.none)return 0;t=Math.max(0,t-(C.std||0));var x=0,p=0;for(var i=0;i<C.brackets.length;i++){var c=C.brackets[i][0],r=C.brackets[i][1];if(t>p){x+=(Math.min(t,c)-p)*r;p=c;}else break;}return Math.max(0,x);}
  function money(n){return '$'+Math.round(n).toLocaleString('en-US');}
  function calc(){
    var r=parseFloat(rEl.value), h=parseFloat(hEl.value);
    if(!isFinite(r)||r<0||!isFinite(h)||h<=0){nEl.textContent='-';mEl.textContent='-';return;}
    var g=r*h*52;
    var net=g-fed(g)-st(g)-Math.min(g,SSCAP)*SS-(g*MED+Math.max(0,g-ADDTH)*ADDT);
    nEl.textContent=money(net); mEl.textContent=money(net/12);
    try{var k=location.pathname.replace(/\/$/,'')||'home';var l=JSON.parse(localStorage.getItem('paylab_calc')||'{}');l[k]={rate:r,hours:h};localStorage.setItem('paylab_calc',JSON.stringify(l));}catch(e){}
  }
  rEl.addEventListener('input',calc); hEl.addEventListener('input',calc); calc();
})();
</script>"""

    tpl = open(os.path.join(HERE, "state_template.html"), encoding="utf-8").read()
    body_start = tpl.index("<body>")
    head = tpl[:body_start]
    title = "%s Salary Calculator 2026 - Hourly to Take-Home" % n
    desc = ("Convert an hourly rate in %s to annual and monthly take-home for 2026, after federal "
            "tax, FICA and %s state income tax. Live calculator plus a full rate grid." % (n, n))
    canon = "https://paychecklab.app/%s-salary-calculator/" % slug
    import re
    head = re.sub(r"<title>[^<]*</title>", "<title>" + html.escape(title) + "</title>", head, count=1)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  '<meta name="description" content="' + html.escape(desc) + '">', head, count=1)
    for prop in ("og:title",):
        head = re.sub(r'<meta property="%s" content="[^"]*">' % prop,
                      '<meta property="%s" content="%s">' % (prop, html.escape(title)), head, count=1)
    head = re.sub(r'<meta property="og:url" content="[^"]*">',
                  '<meta property="og:url" content="%s">' % canon, head, count=1)
    head = re.sub(r'<meta property="og:description" content="[^"]*">',
                  '<meta property="og:description" content="' + html.escape(desc) + '">', head, count=1)
    head = re.sub(r'<link rel="canonical" href="[^"]*">',
                  '<link rel="canonical" href="%s">' % canon, head, count=1)
    ld = {"@context": "https://schema.org", "@type": "WebApplication",
          "name": title, "url": canon, "applicationCategory": "FinanceApplication",
          "operatingSystem": "Any", "isAccessibleForFree": True,
          "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}
    head = head.replace("{{LD}}", json.dumps(ld))

    header = tpl[tpl.index("<header>", body_start):tpl.index("</header>") + len("</header>")]
    footer = tpl[tpl.index("<footer"):]
    footer = footer.replace("{{NAME}}", n)
    return head + "\n<body>\n<div class=\"wrap\">\n" + header + "\n" + body + "\n" + script + "\n" + footer


def main():
    made = []
    for slug, s in STATES.items():
        d = os.path.join(ROOT, "%s-salary-calculator" % slug)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w").write(build(slug, s))
        made.append(slug)
    print("wrote", len(made), "state salary pages")


if __name__ == "__main__":
    main()
