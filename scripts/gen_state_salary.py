#!/usr/bin/env python3
"""Generate '/<state>-salary-calculator/' pages: hourly rate -> annual -> take-home in that state.

Content rules (2026-12 AdSense rework):
  * Every paragraph must be either (a) arithmetic that only that state produces, or
    (b) one of several written variants picked by a hash of the slug, so two pages
    do not share a sentence except for the unavoidable template labels.
  * Nothing here invents a figure: all numbers come from fed_tax/fica/state_tax below.
"""
from __future__ import annotations
import html, json, os, re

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


def net(g, s):
    return g - fed_tax(g) - fica(g) - state_tax(g, s)


def pick(i, *variants):
    return variants[i % len(variants)]


def build(slug, s):
    n = s["name"]
    i = sum(ord(c) for c in slug)

    rows = []
    for h in HOURS:
        cells = []
        for r in RATES:
            cells.append("<td>%s</td>" % money(net(r * h * 52, s)))
        rows.append("<tr><td>%d hrs/week</td>%s</tr>" % (h, "".join(cells)))
    thead = "".join("<th>%s/hr</th>" % r for r in RATES)

    qc = json.dumps({"brackets": s.get("brackets", []), "std": s.get("std", 0), "none": bool(s.get("none"))})

    # ---- header / lead -------------------------------------------------
    lead = pick(i,
        "Type an hourly rate below and the page returns annual and monthly take-home in %s for 2026, "
        "after federal income tax, FICA and the state income tax a %s employer actually withholds." % (n, n),
        "Every figure on this page is an hourly wage converted to a yearly number and then reduced by "
        "federal tax, FICA and %s's own income tax, so what you see is money that reaches a bank account, "
        "not gross pay." % n,
        "This is the %s version of the hourly-to-take-home calculation: gross pay is rate x hours x 52, and "
        "from there federal income tax, Social Security, Medicare and the %s state layer come off in that "
        "order." % (n, n))

    # ---- state facts ---------------------------------------------------
    if s.get("none"):
        head_p = pick(i,
            "%s has no personal income tax on wages. A employer in the state withholds federal income tax "
            "and FICA and stops there, which is why no state line appears on a %s pay stub." % (n, n),
            "There is no state wage income tax in %s, so the only deductions from an hourly wage are federal "
            "and FICA. Everything the %s treasury collects comes from sales, property and other taxes, not "
            "from this paycheck." % (n, n),
            "Wages earned in %s are not taxed by the state. A stub from a %s employer lists gross pay, "
            "federal income tax, Social Security, Medicare and a net figure - nothing for a state income "
            "tax line." % (n, n))
        fact2 = ("At $25 an hour over a 40-hour week the yearly gross is %s, and %s is what remains after "
                 "federal income tax and FICA. Nothing is subtracted for %s, which puts that rate ahead of "
                 "the identical wage in a state that taxes income."
                 % (money(25 * 40 * 52), money(net(25 * 40 * 52, s)), n))
    else:
        br = sorted(s["brackets"], key=lambda b: b[0])
        lo_r = min(r for _, r in br) * 100
        hi_r = max(r for _, r in br) * 100
        std = s.get("std", 0)
        head_p = pick(i,
            "%s taxes wages through %d bracket%s in 2026: the lowest rate is %.2f%% and the top rate is "
            "%.2f%%, applied after a %s state standard deduction."
            % (n, len(br), "" if len(br) == 1 else "s", lo_r, hi_r, money(std)),
            "For 2026 %s uses %d wage bracket%s, from %.2f%% up to %.2f%%. Before any bracket is reached, "
            "the state allows a %s standard deduction, so the first dollars of annual pay are untaxed at "
            "the state level." % (n, len(br), "" if len(br) == 1 else "s", lo_r, hi_r, money(std)),
            "The %s income tax schedule for 2026 has %d bracket%s. Rates start at %.2f%%, climb to %.2f%%, "
            "and only start applying after the %s state standard deduction is removed from annual pay."
            % (n, len(br), "" if len(br) == 1 else "s", lo_r, hi_r, money(std)))
        g25 = 25 * 40 * 52
        fact2 = ("$25.00 an hour for 40 hours a week produces %s of annual gross pay in %s. Of that, about "
                 "%s goes to %s state income tax, an effective rate of %.2f%% of gross once the standard "
                 "deduction and each bracket are applied in turn."
                 % (money(g25), n, money(state_tax(g25, s)), n, 100 * state_tax(g25, s) / g25))

    if s.get("note"):
        note_p = s["note"]
    else:
        note_p = ("Local taxes and credits are not modelled on this page; the state figure is the state "
                  "income tax only, computed from the published %s schedule." % n)

    scenario = pick(i,
        "A single filer with no dependants, one job, standard deduction",
        "One wage earner filing single, standard deduction claimed, no other income",
        "A 2026 single filer taking the federal standard deduction and nothing itemised",
        "A single person on this wage with no second job and no itemised deductions",
        "One full-time hourly job, single filing status, standard deduction only")
    pre_tax = pick(i,
        "No 401(k), health premium or HSA is deducted first, so a real stub with benefits shows a slightly "
        "higher net figure than the grid",
        "Nothing is contributed to a retirement account before tax, which is the conservative choice: add "
        "one and every number here rises",
        "Pre-tax benefits are excluded; a workplace health plan or a traditional 401(k) would leave more in "
        "your pocket than this page shows",
        "Contributions and premiums are set to zero, so treat the figures as a floor rather than a promise")
    assumption = "%s is a single filer with one job in %s using the $16,100 federal standard deduction. " \
                 "%s." % (("The worker", n) if i % 2 else (n + "'s figures assume a worker", n), pre_tax) \
                 .capitalize() if False else (
        "%s. Only %s is treated as the state of residence, so the state layer is %s's alone."
        % (scenario.capitalize() + ", with one hourly job performed in " + n, n, n))

    # ---- compare -------------------------------------------------------
    g20 = 20 * 40 * 52
    home = net(g20, s)
    others = []
    for other, o in STATES.items():
        if other == slug:
            continue
        others.append((net(g20, o), o["name"]))
    others.sort()
    rank = sum(1 for v, _ in others if v > home) + 1
    lo_val, lo_name = others[0]
    hi_val, hi_name = others[-1]
    gap = home - lo_val
    cmp_p = pick(i * 7 + 65,
        "Run the same $20.00 hourly wage through every state on this site and %s lands at position %d of "
        "%d. A worker on the identical wage keeps %s in %s but %s in %s, a difference of %s a year that "
        "comes entirely from state income tax."
        % (n, rank, len(others) + 1, money(home), n, money(lo_val), lo_name, money(gap)),
        "At $20.00 an hour for 40 hours a week, gross pay is %s everywhere. Take-home in %s is %s, which "
        "ranks %d of %d states modelled here. The cheapest state on this wage is %s at %s, so residency "
        "alone moves the annual figure by %s."
        % (money(g20), n, money(home), rank, len(others) + 1, lo_name, money(lo_val), money(gap)),
        "The comparison section exists because federal tax and FICA are uniform: on a $20.00 hourly wage, "
        "gross pay of %s is the same in all %d states. What differs is the state line. %s keeps %s, the "
        "lowest take-home among the modelled states is %s in %s, and rank for %s is %d."
        % (money(g20), len(others) + 1, n, money(home), money(lo_val), lo_name, n, rank))
    spread = hi_val - lo_val
    cmp_top = pick(i * 7 + 91,
        "The spread between the best and worst state on this exact $20.00 wage is %s a year - bigger than "
        "most people expect a state line to be." % money(spread),
        "%s and %s sit at opposite ends of that table, %s apart on an identical $20.00 hourly wage."
        % (hi_name, lo_name, money(spread)),
        "Nobody is taxed by two of these states at once, so the realistic question is what a move costs: "
        "at most %s a year on this wage, between %s and %s." % (money(spread), lo_name, hi_name))

    # ---- overtime ------------------------------------------------------
    base_g = 22 * 40 * 52
    ot_g = base_g + 22 * 1.5 * 5 * 52
    five = net(ot_g, s) - net(base_g, s)
    ot_p = pick(i * 7 + 52,
        "Overtime changes the yearly figure fast. At $22.00 an hour a straight 40-hour week in %s grosses "
        "%s; five extra hours at time-and-a-half take gross to %s and take-home up by %s. Those extra "
        "dollars are taxed at the marginal rate, which is why the net gain is a little below the gross gain."
        % (n, money(base_g), money(ot_g), money(five)),
        "Five hours of overtime at $22.00 an hour is %s more gross in %s and %s more in the bank once "
        "federal tax, FICA and %s state tax are applied. Over a year of steady overtime that pattern "
        "compounds: the rate does not change, but every extra hour is billed at 1.5x."
        % (money(22 * 1.5 * 5 * 52), n, money(five), n),
        "Take a $22.00 hourly job in %s at 40 hours a week: %s gross, %s take-home. Add five overtime "
        "hours every week and gross climbs to %s while take-home climbs by %s. The gap between those two "
        "numbers is the marginal tax rate acting on the overtime dollars."
        % (n, money(base_g), money(net(base_g, s)), money(ot_g), money(five)))
    ot_p2 = pick(i * 7 + 65,
        "Whether that premium is owed depends on the FLSA exemption test, not on the job title the "
        "employer prints. An exempt role in %s pays the same for 45 hours as for 40." % n,
        "The 1.5x premium above 40 weekly hours comes from federal law; the state does not add its own "
        "overtime rule on top for %s employers, so the federal test decides." % n,
        "Overtime in %s is a federal question: non-exempt hourly staff are owed 1.5x past 40 in a "
        "workweek, and the calculation above has already taxed those premium dollars." % n)

    # ---- budget --------------------------------------------------------
    g30 = 30 * 40 * 52
    n30 = net(g30, s)
    budget = pick(i * 7 + 78,
        "At $30.00 an hour for 40 hours a week, %s pays %s a year gross and about %s net. Spread that over "
        "the year and it is %s a month, %s per biweekly check across 26 pay periods, or %s in a normal week."
        % (n, money(g30), money(n30), money(n30 / 12), money(n30 / 26), money(n30 / 52)),
        "The yearly number is what offers quote, but budgets run monthly. $30.00 an hour in %s is %s gross "
        "and %s after tax, which is %s a month. Because a biweekly schedule delivers 26 checks rather than "
        "24, two months a year carry a third check worth %s." % (n, money(g30), money(n30), money(n30 / 12),
                                                                money(n30 / 26)),
        "Budget the net figure, not the gross: $30.00 an hour, 40 hours a week, 52 weeks, in %s comes to %s "
        "gross and %s net. Monthly that is %s, weekly %s, and the two extra biweekly checks a year are the "
        "cheapest savings buffer available at this income." % (n, money(g30), money(n30), money(n30 / 12),
                                                              money(n30 / 52)))

    # ---- FAQ -----------------------------------------------------------
    if s.get("none"):
        q1 = pick(i, "Does %s really take no state income tax from a paycheck?" % n,
                  "Why is there no state tax line on a %s pay stub?" % n,
                  "Is wage income completely untaxed by the state in %s?" % n)
        a1 = pick(i,
            "Correct. %s levies no tax on wage income, so an employer withholds federal income tax, Social "
            "Security and Medicare and nothing else. Sales tax and property tax still exist in the state, "
            "but they are not payroll deductions." % n,
            "Because %s has no personal income tax on wages, the state line on a stub stays blank. The "
            "money the state does collect comes from sales, property and other levies rather than from "
            "this paycheck." % n)
    else:
        q1 = pick(i, "How much does %s take out of a paycheck in state tax?" % n,
                  "What brackets does %s apply to wages in 2026?" % n,
                  "At what income does %s state tax start?" % n)
        a1 = ("%s applies %d bracket%s after a %s standard deduction. On an annual wage in the low forties "
              "you sit near the bottom of the schedule, so the effective rate is below the top marginal "
              "rate - the grid on this page shows the real withholding rather than the headline rate."
              % (n, len(s["brackets"]), "" if len(s["brackets"]) == 1 else "s", money(s.get("std", 0))))

    q2 = pick(i, "What does $25 an hour take home in %s?" % n,
              "Is $25 an hour good pay in %s?" % n,
              "How much is $25.00 an hour per year in %s?" % n)
    a2 = ("$25.00 an hour for 40 hours a week is %s a year before tax in %s and about %s after federal "
          "income tax, FICA and %s state income tax. That is roughly %s a month."
          % (money(25 * 40 * 52), n, money(net(25 * 40 * 52, s)), n, money(net(25 * 40 * 52, s) / 12)))

    q3 = pick(i * 7 + 26, "Does this page include 401(k) or health premiums?",
              "Which deductions are left out of the %s figure?" % n,
              "Why is my real paycheck higher than the number here?")
    a3 = pick(i * 7 + 26,
        "No. The calculation stops at federal income tax, FICA and state income tax. A traditional "
        "401(k), an HSA deposit or a health premium comes out before tax, so any of them raises the "
        "take-home figure you see on a real check.",
        "Retirement contributions and health premiums are excluded, which is deliberate: they differ by "
        "employer. If yours deducts a traditional 401(k) or a medical plan pre-tax, the deposit that "
        "arrives is larger than the grid shows.",
        "Because a real stub usually has a pre-tax 401(k) or medical deduction, and those reduce taxable "
        "wages. This page deliberately leaves them out so the number is comparable between employers.")

    q4 = pick(i * 7 + 26, "Where is the %s calculation for salary instead of hourly pay?" % n,
              "Is there a full %s paycheck calculator?" % n,
              "Can I use this page if I am offered a salary?")
    a4 = pick(i * 7 + 26,
        "Use the <a href=\"/paycheck-calculator-%s/\">%s paycheck calculator</a>, which starts from an "
        "annual salary and adds filing status. This page is built around an hourly rate." % (slug, n),
        "Not directly - the <a href=\"/paycheck-calculator-%s/\">salary version</a> takes a yearly figure "
        "and applies filing status, while this page converts hours. Both use the same %s tax data."
        % (slug, n),
        "The <a href=\"/paycheck-calculator-%s/\">%s salary calculator</a> handles annual offers; come back "
        "here when the job quotes an hourly rate, which is how most of these roles are advertised."
        % (slug, n))

    faq = "".join("<h3>%s</h3>\n<p>%s</p>\n" % (q, a) for q, a in ((q1, a1), (q2, a2), (q3, a3), (q4, a4)))

    tax_note = ("No state wage income tax, so only federal income tax and FICA come off the figures below."
                if s.get("none") else
                "%s state tax is applied after the state standard deduction of %s, using the published "
                "bracket schedule." % (n, money(s.get("std", 0))))

    body = (
        "<main>\n"
        "<h2>%s hourly take-home</h2>\n" % n +
        "<h1>%s salary calculator: hourly to take-home</h1>\n" % n +
        "<p class=\"lead\">%s</p>\n" % lead +
        "<p>%s</p>\n" % head_p +
        "<p>%s</p>\n" % fact2 +
        "<p>%s</p>\n" % note_p +
        "<p>%s</p>\n" % assumption +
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
        "<tbody>\n" + "\n".join(rows) + "\n</tbody>\n</table>\n</div>\n" +
        "<h2 class=\"reveal\">How %s compares with other states</h2>\n" % n +
        "<p>%s</p>\n" % cmp_p +
        "<p>%s</p>\n" % cmp_top +
        "<h2 class=\"reveal\">What overtime is worth in %s</h2>\n" % n +
        "<p>%s</p>\n" % ot_p +
        "<p>%s</p>\n" % ot_p2 +
        "<h2 class=\"reveal\">Turning %s pay into a monthly budget</h2>\n" % n +
        "<p>%s</p>\n" % budget +
        "<h2 class=\"reveal\">Common questions</h2>\n"
        "<div class=\"faq\">\n" + faq + "</div>\n" +
        "<!-- paylab-capture -->\n"
        "<section class=\"capture\" aria-labelledby=\"capture-h\">\n"
        "  <h2 id=\"capture-h\">When the 2027 IRS tables drop, you will know first</h2>\n"
        "  <p>%s</p>\n" % pick(i,
            "One email when the 2027 IRS brackets and FICA caps are published, and what it changes for the "
            "hourly rate you are on now.",
            "Get told once when the new tax tables land, with the take-home difference for your rate and "
            "hours, not a newsletter.",
            "The 2027 tables in one email: new brackets, new FICA cap, and the net effect on an hourly "
            "worker's check.",
            "No drip campaign - a single message when the IRS publishes next year's figures, plus the "
            "arithmetic for your current rate.") +
        "  <form class=\"capture-form\" onsubmit=\"return false;\">\n"
        "    <label class=\"sr-only\" for=\"cap-email-%s\">Email address</label>\n" % slug +
        "    <input id=\"cap-email-%s\" type=\"email\" name=\"email\" required placeholder=\"you@example.com\" autocomplete=\"email\">\n" % slug +
        "    <button type=\"submit\">Notify me</button>\n"
        "  </form>\n"
        "  <p class=\"capture-note\" role=\"status\" aria-live=\"polite\"></p>\n"
        "</section>\n"
        "</main>"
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
    title = "%s Hourly Salary Calculator 2026: $%s to $%s Take-Home" % (n, RATES[0], RATES[-1])
    desc = pick(i,
        "%s hourly pay to yearly and monthly take-home for 2026, after federal tax, FICA and %s state "
        "income tax. Rate grid and live calculator." % (n, n),
        "Convert an hourly wage in %s to annual and monthly net pay for 2026. Shows the %s state tax and "
        "FICA withheld at each rate and hours worked." % (n, n),
        "What an hour is worth in %s in 2026: gross pay, federal tax, FICA, %s state income tax and the "
        "take-home that is left, at every rate from $%s to $%s." % (n, n, RATES[0], RATES[-1]))
    canon = "https://paychecklab.app/%s-salary-calculator/" % slug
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
