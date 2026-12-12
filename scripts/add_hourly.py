#!/usr/bin/env python3
"""Generate '$X an hour is how much a year' pages."""
import json, os, re, sys, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://paychecklab.app"

STD_DEDUCTION = 16100
BRACKETS = [
    (12400, .10), (50400, .12), (105700, .22), (201775, .24),
    (256225, .32), (640600, .35), (float("inf"), .37),
]
SS_RATE, SS_BASE = .062, 184500
MED_RATE, MED_EXTRA, MED_THRESH = .0145, .009, 200000


def fed_tax(taxable):
    tax, prev = 0.0, 0.0
    for cap, rate in BRACKETS:
        if taxable <= prev:
            break
        tax += (min(taxable, cap) - prev) * rate
        prev = cap
    return tax


def take_home(annual):
    taxable = max(0.0, annual - STD_DEDUCTION)
    f = fed_tax(taxable)
    ss = min(annual, SS_BASE) * SS_RATE
    med = annual * MED_RATE + max(0.0, annual - MED_THRESH) * MED_EXTRA
    return annual - f - ss - med


def money(v):
    return "$%s" % format(round(v), ",d")


HOURS = [20, 25, 30, 35, 40, 45, 50]


SCRIPT = "<script>\n(function(){\n  var d=document.getElementById('qc-data'); if(!d) return;\n  var C=JSON.parse(d.textContent);\n  var rEl=document.getElementById('qc-rate'), hEl=document.getElementById('qc-hours');\n  var aEl=document.getElementById('qc-annual'), nEl=document.getElementById('qc-net');\n  var FED=[[12400,.10],[50400,.12],[105700,.22],[201775,.24],[256225,.32],[640600,.35],[Infinity,.37]];\n  var STD=C.std||16100, SS=.062, SSCAP=184500, MED=.0145, ADDT=.009, ADDTH=200000;\n  function fed(t){var x=0,p=0;for(var i=0;i<FED.length;i++){var c=FED[i][0],r=FED[i][1];if(t>p){x+=(Math.min(t,c)-p)*r;p=c;}else break;}return x;}\n  function money(n){return '$'+Math.round(n).toLocaleString('en-US');}\n  function calc(){\n    var r=parseFloat(rEl.value), h=parseFloat(hEl.value);\n    if(!isFinite(r)||r<0||!isFinite(h)||h<=0){aEl.textContent='-';nEl.textContent='-';return;}\n    var g=r*h*52;\n    var f=fed(Math.max(0,g-STD));\n    var ss=Math.min(g,SSCAP)*SS, me=g*MED+Math.max(0,g-ADDTH)*ADDT;\n    aEl.textContent=money(g); nEl.textContent=money(g-f-ss-me);\n  }\n  rEl.addEventListener('input',calc); hEl.addEventListener('input',calc); calc();\n})();\n</script>"


def _seed(label):
    return sum(ord(c) for c in label)


def _pick(label, seq):
    return seq[_seed(label) % len(seq)]


def table_lede(rate, label):
    a40 = rate * 40 * 52
    a50 = rate * 50 * 52
    return _pick(label, [
        "Same rate, different weeks. Take-home assumes a single filer taking the standard deduction in a "
        "state with no income tax. A 20-hour week at $%s brings %s gross, a 50-hour week %s."
        % (label, money(rate * 20 * 52), money(a50)),
        "The table holds the hourly rate fixed at $%s and changes only the hours, so every column is the "
        "same wage on a different schedule. Annual gross runs from %s at 20 hours to %s at 50."
        % (label, money(rate * 20 * 52), money(a50)),
        "Hours, not rate, drive this table. At $%s an hour the yearly figure moves from %s on a part-time "
        "20-hour week to %s on a 50-hour week, with take-home shown after federal tax and FICA only."
        % (label, money(rate * 20 * 52), money(a50)),
        "Every row uses the same $%s hourly rate; only the hours change. A standard 40-hour week grosses "
        "%s, and the 50-hour row is %s before tax." % (label, money(a40), money(a50)),
    ])


def capture_line(label):
    return _pick(label + "c", [
        "One email when the new brackets and FICA caps are published, plus what it changes for a rate of "
        "$%s an hour." % label,
        "Get told once when the IRS publishes next year's tables, with the net difference at $%s an hour."
        % label,
        "The 2027 tables in a single message: new brackets, new FICA cap, and the effect on $%s an hour."
        % label,
        "No newsletter - one message when the brackets change, with the take-home maths for $%s an hour."
        % label,
    ])


def overtime_answer(rate, label):
    g45 = rate * 40 + rate * 1.5 * 5
    a45 = g45 * 52
    return _pick(label + "o", [
        "No. Every number here is regular hours. Hours past 40 in a week are usually paid at 1.5x, so a "
        "45-hour week at $%s is %s a year gross rather than the %s a 40-hour week produces."
        % (label, money(a45), money(rate * 40 * 52)),
        "Regular hours only. Overtime is billed at time-and-a-half, which means five extra hours a week at "
        "$%s adds %s a year to gross pay before tax." % (label, money(rate * 1.5 * 5 * 52)),
        "The figures stop at straight time. With five hours of overtime a week at $%s the annual gross "
        "figure rises to %s, and federal tax and FICA are then applied on top." % (label, money(a45)),
        "Straight time only. An overtime hour at $%s is worth %s, so five such hours a week lift the yearly "
        "gross by %s." % (label, money(rate * 1.5), money(rate * 1.5 * 5 * 52)),
    ])


def render(rate):
    rate = float(rate)
    label = ("%g" % rate)
    annual40 = rate * 40 * 52
    net = take_home(annual40)
    monthly, weekly, daily = annual40 / 12, rate * 40, rate * 8

    rows = []
    for h in HOURS:
        a = rate * h * 52
        rows.append("<tr><td>%d hrs/week</td><td>%s</td><td>%s</td><td>%s</td></tr>"
                    % (h, money(rate * h), money(a), money(take_home(a))))
    rows = "\n".join(rows)

    title = "$%s an Hour Is How Much a Year? (2026 Take-Home)" % label
    desc = ("$%s an hour is %s a year before tax, about %s after federal tax and FICA "
            "in 2026. Full breakdown by hours worked, plus a live calculator."
            % (label, money(annual40), money(net)))

    faq = [
        ("Is $%s an hour good pay?" % label,
         "At 40 hours a week that is %s a year, which sits above the median US individual "
         "wage and below median household income. Whether it is good depends on your state, "
         "your housing cost and whether the job carries benefits - a health plan alone can be "
         "worth several dollars an hour." % money(annual40)),
        ("How much is $%s an hour after tax?" % label,
         "Roughly %s a year, or %s a month, for a single filer in a state with no income tax. "
         "State income tax and any 401(k) contribution come off on top."
         % (money(net), money(net / 12))),
        ("Does $%s an hour include overtime?" % label, overtime_answer(rate, label)),
        ("What is that per day?",
         "An 8-hour day before tax is %s. After tax it is closer to %s."
         % (money(rate * 8), money(net / 260))),
    ]
    faq_html = "\n".join("<h3>%s</h3>\n<p>%s</p>" % (html.escape(q), html.escape(a)) for q, a in faq)
    faq_ld = json.dumps({
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})

    qc = json.dumps({"rate": rate, "std": STD_DEDUCTION})
    email_id = "cap-email-" + label.replace(".", "-")

    body = (
        '<main>\n'
        '<h2>What is $' + label + ' an hour per year?</h2>\n'
        '<h1>$' + label + ' an hour is how much a year?</h1>\n'
        '<p class="lead">' + money(annual40) + ' a year at 40 hours a week. ' + money(monthly) + ' a month, ' + money(weekly) + ' a week, ' + money(daily) + ' a day - before tax.</p>\n'
        '<p class="lead">After federal tax and FICA that is about <strong>' + money(net) + '</strong> a year if you live in a state with no income tax. Change the rate below to run your own.</p>\n'
        '<div class="quickcalc">\n'
        '  <label for="qc-rate">Hourly rate</label>\n'
        '  <div class="qc-row">\n'
        '    <span class="qc-cur">$</span>\n'
        '    <input id="qc-rate" type="number" inputmode="decimal" step="0.25" min="0" value="' + ("%g" % rate) + '" aria-label="Hourly rate in dollars">\n'
        '    <span class="qc-suffix">per hour,</span>\n'
        '    <input id="qc-hours" type="number" inputmode="numeric" step="1" min="1" max="80" value="40" aria-label="Hours per week">\n'
        '    <span class="qc-suffix">hours a week</span>\n'
        '  </div>\n'
        '  <a class="cta" href="#grid-h"><strong>See the hour-by-hour table</strong></a>\n'
        '  <p class="qc-out"><strong id="qc-annual">-</strong> a year before tax &middot; '
        '<strong id="qc-net">-</strong> take-home</p>\n'
        '</div>\n'
        '<script type="application/json" id="qc-data">' + qc + '</script>\n'        + '\n' + SCRIPT + '\n'
        '<h2 class="reveal" id="grid-h">By hours worked</h2>\n'        '<div class="tablewrap">\n'
        '<p>' + table_lede(rate, label) + '</p>\n'
        '<table class="data">\n'
        '<thead><tr><th>Hours per week</th><th>Weekly</th><th>Annual</th><th>Take-home</th></tr></thead>\n'
        '<tbody>\n' + rows + '\n</tbody>\n</table>\n</div>\n'
        '<h2 class="reveal">What $' + label + ' an hour really buys</h2>\n'
        '<p>The annual figure is the headline, but the month is what a budget runs on. At 40 '
        'hours that is ' + money(monthly) + ' gross, or about ' + money(net / 12) + ' after tax. '
        'Rent, transport and food come out of the net figure, so comparing an hourly rate '
        'against a salaried offer means converting the salary the same way - 52 weeks of paid '
        'hours, not 48, unless the job gives you unpaid leave.</p>\n'
        '<h2 class="reveal" id="faq-h">Common questions</h2>\n'
        '<div class="faq">\n' + faq_html + '\n</div>\n'
        '<!-- paylab-capture -->\n'
        '<section class="capture" aria-labelledby="capture-h">\n'
        '  <h2 id="capture-h">When the 2027 IRS tables drop, you will know first</h2>\n'
        '  <p>' + capture_line(label) + '</p>\n'
        '  <form class="capture-form" onsubmit="return false;">\n'
        '    <label class="sr-only" for="' + email_id + '">Email address</label>\n'
        '    <input id="' + email_id + '" type="email" name="email" required placeholder="you@example.com" autocomplete="email">\n'
        '    <button type="submit">Notify me</button>\n'
        '  </form>\n'
        '  <p class="capture-note" role="status" aria-live="polite"></p>\n'
        '</section>\n'
        '</main>')

    tpl = open(os.path.join(ROOT, "scripts", "state_template.html")).read()
    head = tpl[:tpl.index("<body>")]
    head = re.sub(r"<title>[^<]*</title>", "<title>" + html.escape(title) + "</title>", head, count=1)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  '<meta name="description" content="' + html.escape(desc) + '">', head, count=1)
    head = re.sub(r'<meta property="og:title" content="[^"]*">',
                  '<meta property="og:title" content="' + html.escape(title) + '">', head, count=1)
    head = re.sub(r'<meta property="og:url" content="[^"]*">',
                  '<meta property="og:url" content="' + SITE + '/' + label + '-an-hour-is-how-much-a-year/">', head, count=1)
    head = re.sub(r'<meta property="og:description" content="[^"]*">',
                  '<meta property="og:description" content="' + html.escape(desc) + '">', head, count=1)
    head = re.sub(r'<link rel="canonical" href="[^"]*">',
                  '<link rel="canonical" href="' + SITE + '/' + label + '-an-hour-is-how-much-a-year/">', head, count=1)
    head = head.replace("{{LD}}", faq_ld)

    body_start = tpl.index("<body>")
    end = tpl.index("</header>") + len("</header>")
    header = tpl[tpl.index("<header>", body_start):end]
    tmpl_body = tpl[body_start:]
    m_start = tmpl_body.index("<main") if "<main" in tmpl_body else None

    footer = tpl[tpl.index('<footer>'):]
    footer = re.sub(r"\{\{[A-Z]+\}\}", "", footer)
    footer = footer.replace("{{NAME}}", "your state")

    return head + "\n<body>\n<div class=\"wrap\">\n" + header + "\n" + body + "\n" + footer


def main():
    rates = [float(x) for x in sys.argv[1:]] or [15, 18, 20, 22, 25, 30, 35, 40, 45, 50]
    for rate in rates:
        slug = "%g-an-hour-is-how-much-a-year" % rate
        d = os.path.join(ROOT, slug)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w").write(render(rate))
        print("wrote", slug)


if __name__ == "__main__":
    main()
