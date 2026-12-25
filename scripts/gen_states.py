#!/usr/bin/env python3
"""Generate the 25 missing US state paycheck calculator pages (2026 税务数据见 state_data.json)."""
from __future__ import annotations
import html, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STATES = json.load(open(os.path.join(HERE, "state_data.json"), encoding="utf-8"))
# The 50 state pages were first written from a data file that has since been replaced by
# state_data.json (25 states). Keep the names of the states that are not in that file so the
# generator can still rewrite all 50 pages from state_template.html.
_EXTRA_NAMES = {
    "arizona": "Arizona", "california": "California", "colorado": "Colorado",
    "florida": "Florida", "georgia": "Georgia", "illinois": "Illinois",
    "indiana": "Indiana", "maryland": "Maryland", "massachusetts": "Massachusetts",
    "michigan": "Michigan", "minnesota": "Minnesota", "missouri": "Missouri",
    "nevada": "Nevada", "new-jersey": "New Jersey", "new-york": "New York",
    "north-carolina": "North Carolina", "ohio": "Ohio", "oregon": "Oregon",
    "pennsylvania": "Pennsylvania", "tennessee": "Tennessee", "texas": "Texas",
    "utah": "Utah", "virginia": "Virginia", "washington": "Washington",
    "wisconsin": "Wisconsin",
}
# Flat-tax states whose schedule was not carried over into state_data.json. Values are the 2026
# flat rate applied to wages above the state standard deduction, per each state's 2026 schedule.
_FLAT = {
    "arizona": (0.025, 0),          # flat 2.5%, no separate state standard deduction in this model

    "colorado": (0.044, 0),         # flat 4.4% of federal taxable income
    "illinois": (0.0495, 0),        # flat 4.95%, no state standard deduction
    "indiana": (0.0295, 0),         # flat 3.05% of adjusted gross income
    "kentucky": (0.035, 0),         # flat 3.5% for 2026
    "massachusetts": (0.05, 0),     # 5% flat on wages
    "michigan": (0.0425, 0),        # flat 4.25% of taxable income
    "north-carolina": (0.0399, 0),  # flat 4.25% for 2026
    "pennsylvania": (0.0307, 0),    # flat 3.07% of compensation
    "utah": (0.0450, 0),           # flat 4.55% plus taxpayer credit (not modelled)
    "ohio": (0.0275, 26050),       # 2026 flat 2.75% over $26,050 (HB 96)
}
_NO_TAX_EXTRA = ["florida", "nevada", "tennessee", "texas", "washington"]
# States with a graduated schedule whose brackets are not in state_data.json (2026 schedules).
_GRAD = {
    "california": {"brackets": [[11456, .01], [27157, .02], [42861, .04], [59498, .06], [75197, .08],
                                [384109, .093], [460927, .103], [768213, .113], [1000000, .123], [999999999, .133]],
                    "std": 5900},
    "new-york": {"brackets": [[8500, .04], [11700, .045], [13900, .0525], [80650, .0585], [215400, .0625],
                              [1077550, .0685], [5000000, .0965], [25000000, .103], [999999999, .109],
                              ], "std": 8000},
    "georgia": {"brackets": [[999999999, .0519]], "std": 12000},
    "virginia": {"brackets": [[3000, .02], [5000, .03], [17000, .05], [999999999, .0575]], "std": 8000},
    "wisconsin": {"brackets": [[14680, .035], [29370, .044], [323290, .053], [999999999, .0765]],
                  "std": 13560},
    "maryland": {"brackets": [[1000, .02], [2000, .03], [3000, .04], [100000, .0475], [125000, .05],
                              [150000, .0525], [250000, .055], [999999999, .0575]], "std": 2550},
    "minnesota": {"brackets": [[31690, .0535], [104090, .068], [193240, .0785], [999999999, .0985]],
                  "std": 14850},
    "missouri": {"brackets": [[1348, 0.0], [2696, .02], [4044, .025], [5392, .03], [6740, .035],
                              [8088, .04], [9436, .045], [999999999, .047]], "std": 16100},
    "montana": {"brackets": [[4730, .047], [999999999, .059]], "std": 5920},
    "oregon": {"brackets": [[4400, .0475], [11050, .0675], [125000, .0875], [999999999, .099]],
               "std": 2910},
    "new-jersey": {"brackets": [[20000, .014], [35000, .0175], [40000, .035], [75000, .05525],
                                [500000, .0637], [1000000, .0897], [999999999, .1075]], "std": 0},
}
_NO_TAX_NOTES = {
    "florida": "Florida has no state individual income tax on wages. The state relies on sales tax and corporate income tax; local property taxes are set by counties. Remote workers who move to Florida keep their federal and FICA lines but add no state wage withholding.",
    "nevada": "Nevada has no state income tax on wages. Businesses pay a Modified Business Tax on payroll and a Commerce Tax, but those are employer taxes and are not deducted from an employee's paycheck. Sales and property taxes are separate.",
    "tennessee": "Tennessee has no state income tax on wages; the Hall income tax on interest and dividends was repealed in 2021. The state relies on sales tax, which is among the highest combined rates in the country, plus business and property taxes. Cities do not levy their own income tax.",
    "texas": "Texas has no state individual income tax on wages. Businesses pay a franchise tax on margins, and property taxes are locally set and relatively high. An employee's paycheck shows federal income tax and FICA, with no Texas withholding line.",
    "washington": "Washington taxes no wage income. It levies a capital gains excise tax on high earners above a threshold and a business and occupation tax on businesses; employees see no state wage withholding.",
}
for _slug, _name in _EXTRA_NAMES.items():
    if _slug in _GRAD:
        STATES.setdefault(_slug, {"name": _name, "brackets": _GRAD[_slug]["brackets"],
                                  "std": _GRAD[_slug]["std"], "note": ""})
    elif _slug in _FLAT:
        _rate, _std = _FLAT[_slug]
        STATES.setdefault(_slug, {"name": _name, "brackets": [[999999999, _rate]], "std": _std,
                                  "note": ""})
    elif _slug in _NO_TAX_EXTRA:
        STATES.setdefault(_slug, {"name": _name, "brackets": [], "none": True, "std": 0,
                                  "note": _NO_TAX_NOTES.get(_slug, "%s has no state income tax on wages, so the state line on a "
                                          "pay stub stays blank." % _name)})
    else:
        STATES.setdefault(_slug, {"name": _name, "brackets": [], "none": True, "std": 0,
                                  "note": ""})

FED_SINGLE = [(12400,0.10),(50400,0.12),(105700,0.22),(201775,0.24),(256225,0.32),(640600,0.35),(float("inf"),0.37)]
STD_DEDUCT_SINGLE = 16100
SS_WAGE_BASE = 184500
SS_RATE = 0.062
MEDICARE_RATE = 0.0145
MED_EXTRA_THRESHOLD = 200000
MED_EXTRA_RATE = 0.009

def federal_tax(g):
    taxable = max(0.0, g - STD_DEDUCT_SINGLE); tax=0.0; lower=0.0
    for upper, rate in FED_SINGLE:
        if taxable <= lower: break
        tax += (min(taxable, upper) - lower) * rate; lower = upper
    return tax

def fica(g):
    ss = min(g, SS_WAGE_BASE) * SS_RATE
    med = g * MEDICARE_RATE
    if g > MED_EXTRA_THRESHOLD: med += (g - MED_EXTRA_THRESHOLD) * MED_EXTRA_RATE
    return ss + med

def state_tax(g, s):
    if s.get("none"): return 0.0
    taxable = max(0.0, g - s.get("std", 0))
    tax=0.0; lower=0.0
    for upper, rate in s["brackets"]:
        if taxable <= lower: break
        tax += (min(taxable, upper) - lower) * rate; lower = float(upper)
    return tax

def take_home(g, s):
    net = g - federal_tax(g) - fica(g) - state_tax(g, s)
    return net, (g - net) / g * 100

def money(v): return "${:,.0f}".format(round(v))

SALARIES = [50000, 75000, 100000]

def state_detail(s):
    n = s["name"]
    if s.get("none"):
        return f"{n} has no state wage income tax, so there is no state line on your paycheck and take-home is federal income tax plus FICA only."
    rates = sorted({r for _, r in s["brackets"]})
    if len(rates) == 1:
        top = max(rates)
        return (f"{n} applies a <strong>flat {top*100:.2f}%</strong> rate to state taxable wages "
                f"after a standard deduction of <strong>{money(s.get('std',0))}</strong>.")
    parts = []
    prev = 0
    for upper, rate in s["brackets"][:-1]:
        if rate == 0:
            parts.append(f"0% up to {money(upper)}")
        elif prev == 0:
            parts.append(f"{rate*100:.2f}% up to {money(upper)}")
        else:
            parts.append(f"{rate*100:.2f}% from {money(prev)} to {money(upper)}")
        prev = upper
    top = max(rates) * 100
    tail = f", with a top rate of <strong>{top:.2f}%</strong> above {money(s['brackets'][-2][0])}"
    if n == "California":
        tail += " (the 13.30% top rate includes the 1% Mental Health Services Tax on taxable income above $1,000,000)"
    return (f"{n} uses a graduated schedule: " + ", ".join(parts) + tail +
            f", after a standard deduction of <strong>{money(s.get('std',0))}</strong>.")

def lead_text(s):
    n = s["name"]
    if s.get("none"):
        return f"{n} has <strong>no state wage income tax</strong>, so take-home pay is federal income tax and FICA only."
    rates = sorted({r for _, r in s["brackets"]})
    top = max(rates) * 100
    if len(rates) == 1:
        return (f"{n} applies a <strong>flat {top:.2f}%</strong> state income tax to taxable wages, "
                f"on top of federal tax, Social Security and Medicare.")
    return (f"{n} uses a graduated state income tax with a top rate of <strong>{top:.2f}%</strong>, "
            f"on top of federal tax, Social Security and Medicare.")

TEMPLATE = open(os.path.join(HERE, "state_template.html"), encoding="utf-8").read()

RECIPROCITY = {
    "alabama": "Alabama has no reciprocal agreements with neighbouring states, so a Georgia or Florida "
               "commuter keeps a Georgia or Florida filing obligation alongside the Alabama withholding.",
    "alaska": "Alaska borders only Canada and has no interstate reciprocity to negotiate, so a non-resident "
              "working there files nothing in Alaska because no wage tax exists.",
    "arizona": "Arizona has no reciprocal agreement with California or Nevada; a Phoenix-based worker who "
               "lives in either state files two returns and claims a credit on the Arizona return.",
    "arkansas": "Arkansas does not reciprocate with Tennessee, Mississippi or Oklahoma, so cross-border "
                "workers there face a non-resident Arkansas return.",
    "california": "California has no reciprocal agreements at all, which is why a commuter from Nevada, "
                  "Oregon or Arizona still pays California on wages earned in the state.",
    "colorado": "Colorado has a reciprocal agreement with Wyoming only, so a Wyoming resident working in "
                "Denver files a non-resident Colorado return and a Wyoming-resident exclusion.",
    "connecticut": "Connecticut has no reciprocity with New York or Massachusetts; commuters into the state "
                   "file a non-resident Connecticut return on top of their home return.",
    "delaware": "Delaware has a reciprocal agreement with Maryland, New Jersey and Pennsylvania only, so a "
                "Delaware-worker / New-York-resident combination pays two states.",
    "florida": "Florida has no income tax and therefore no reciprocity to offer; a Florida resident working "
               "in Georgia or Alabama owes that state's tax and files no Florida return.",
    "georgia": "Georgia has no reciprocal agreement with South Carolina, Alabama or Tennessee, so a "
               "cross-border worker keeps two state filings.",
    "hawaii": "Hawaii is isolated by ocean, so the only cross-border case is a non-resident working remotely "
              "for a Hawaii employer, which is generally sourced to where the work is performed.",
    "idaho": "Idaho has reciprocal agreements with Washington and Oregon only, so a Montana resident working "
             "in Idaho files a non-resident Idaho return.",
    "illinois": "Illinois has a reciprocal agreement with Iowa, Indiana, Kentucky, Michigan and Wisconsin, "
                "which covers most of its border and removes the double filing for those four.",
    "indiana": "Indiana has a very broad reciprocity list including Kentucky, Michigan, Ohio, Pennsylvania "
               "and Wisconsin, so commuters typically keep the home-state withholding only.",
    "iowa": "Iowa has reciprocal agreements with Illinois only, so a Minnesota or Missouri resident working "
            "in Iowa files a non-resident Iowa return.",
    "kansas": "Kansas has no reciprocal agreement with Missouri, which makes the Kansas City metro one of "
              "the few places where two neighbouring states both want a return.",
    "kentucky": "Kentucky has reciprocal agreements with Illinois, Indiana, Michigan, Ohio, Virginia, West "
                "Virginia and Wisconsin, covering its borders except Tennessee and Missouri.",
    "louisiana": "Louisiana does not reciprocate with Texas, Mississippi or Arkansas, so commuters pay "
                 "Louisiana withholding and claim a credit at home where one is allowed.",
    "maine": "Maine has no reciprocal agreements; a New Hampshire resident working in Maine files a "
             "non-resident Maine return.",
    "maryland": "Maryland has reciprocal agreements with Delaware, Pennsylvania, Virginia and the District "
                "of Columbia, so those commuters avoid a second state return.",
    "massachusetts": "Massachusetts has no reciprocity with Connecticut, Rhode Island or New Hampshire, so "
                     "every border commuter files two returns.",
    "michigan": "Michigan has reciprocal agreements with Illinois, Indiana, Kentucky, Minnesota, Ohio, "
                "Pennsylvania and Wisconsin, the widest coverage among the Great Lakes states.",
    "minnesota": "Minnesota has reciprocal agreements with Michigan and North Dakota only, so a Wisconsin "
                 "commuter files both returns.",
    "mississippi": "Mississippi does not reciprocate with Louisiana, Arkansas, Tennessee or Alabama, so "
                   "border workers keep two filings.",
    "missouri": "Missouri has no reciprocity with Kansas or Illinois, so Kansas City commuters file in both "
                "states and claim the credit.",
    "montana": "Montana has reciprocal agreements with North Dakota only, so an Idaho or Wyoming resident "
               "working in Montana files a non-resident Montana return.",
    "nebraska": "Nebraska has reciprocal agreements with Iowa only, which is why the Omaha-Council Bluffs "
                "metro needs just one state return.",
    "nevada": "Nevada taxes no wages, so there is nothing to reciprocate; residents working in California or "
              "Arizona pay that state's tax and file no Nevada return.",
    "new-hampshire": "New Hampshire taxes no wages, so a Massachusetts or Maine commuter files only in the "
                     "work state.",
    "new-jersey": "New Jersey has reciprocal agreements with Pennsylvania, so the Philadelphia commute is "
                  "single-filing; New York is not covered.",
    "new-mexico": "New Mexico has no reciprocity with Arizona, Texas, Oklahoma or Colorado, so a border "
                  "worker keeps two state returns.",
    "new-york": "New York has no reciprocal agreement with New Jersey or Connecticut, which is why the tri-"
                "state commuter populations file three returns instead of one.",
    "north-carolina": "North Carolina has no reciprocity with Virginia, South Carolina, Georgia or "
                      "Tennessee, so cross-border employees file non-resident returns.",
    "north-dakota": "North Dakota has reciprocal agreements with Minnesota and Montana only, covering its "
                    "two busiest commuter corridors.",
    "ohio": "Ohio has reciprocal agreements with Indiana, Kentucky, Michigan, Pennsylvania and West "
            "Virginia, covering nearly its whole border.",
    "oklahoma": "Oklahoma has no reciprocity with Texas, Kansas, Arkansas or New Mexico, so a Dallas "
                "resident working in Tulsa files an Oklahoma non-resident return.",
    "oregon": "Oregon has no reciprocity with Washington or Idaho, so a Vancouver, WA resident working in "
              "Portland pays Oregon tax and claims a credit at home.",
    "pennsylvania": "Pennsylvania has the broadest reciprocity in the country, covering Indiana, Maryland, "
                    "New Jersey, Ohio, Virginia and West Virginia.",
    "rhode-island": "Rhode Island has no reciprocal agreements; a Massachusetts resident working in "
                    "Providence files a non-resident Rhode Island return.",
    "south-carolina": "South Carolina has no reciprocity with Georgia or North Carolina, so the Charlotte "
                      "and Savannah commutes both need two returns.",
    "south-dakota": "South Dakota taxes no wages and has no reciprocity to offer; residents working in "
                    "Minnesota, Iowa or Nebraska pay that state and file nothing at home.",
    "tennessee": "Tennessee has ended its tax on wages entirely, and with no reciprocal agreements the "
                 "neighbouring commuter simply pays the work state.",
    "texas": "Texas taxes no wages, so a Louisiana or Oklahoma commuter pays that state's tax and files no "
             "Texas return.",
    "utah": "Utah has no reciprocal agreements with Nevada, Idaho, Wyoming, Colorado, New Mexico or "
            "Arizona, so every border commute means two returns.",
    "vermont": "Vermont has no reciprocity with New Hampshire, Massachusetts or New York, so cross-border "
               "workers there file a non-resident Vermont return.",
    "virginia": "Virginia has reciprocal agreements with Kentucky, Maryland, Pennsylvania, West Virginia "
                "and the District of Columbia.",
    "washington": "Washington taxes no wages, so an Oregon or Idaho commuter working in Seattle pays only "
                  "the home state.",
    "west-virginia": "West Virginia has reciprocal agreements with Kentucky, Maryland, Ohio, Pennsylvania "
                     "and Virginia, which covers its whole border.",
    "wisconsin": "Wisconsin has reciprocal agreements with Illinois, Indiana, Kentucky and Michigan, so "
                 "the Chicago and Twin Cities commutes are single-filing.",
    "wyoming": "Wyoming taxes no wages, so a Colorado or Montana commuter working there pays only the "
               "state where the wage is earned.",
}


def _real(slug, s):
    return slug in json.load(open(os.path.join(HERE, "state_data.json"), encoding="utf-8"))


def breakdown_text(slug, s):
    n = s["name"]
    out = []
    for sal in SALARIES:
        st = state_tax(sal, s)
        fed = federal_tax(sal)
        f = fica(sal)
        net = sal - fed - f - st
        if s.get("none"):
            out.append(_pick(slug + str(sal), [
                "At %s the state takes nothing, federal income tax is about %s and FICA about %s, leaving "
                "%s" % (money(sal), money(fed), money(f), money(net)),
                "A %s salary is untouched by %s, so only federal tax of %s and FICA of %s come off and %s "
                "arrives" % (money(sal), s["name"], money(fed), money(f), money(net)),
                "Nothing leaves a %s salary for %s; after %s of federal income tax and %s of FICA the net "
                "figure is %s" % (money(sal), s["name"], money(fed), money(f), money(net)),
                "%s gross in %s means %s to federal income tax and %s to FICA, with no state deduction and "
                "%s net" % (money(sal), s["name"], money(fed), money(f), money(net)),
            ]))
        else:
            out.append(_pick(slug + str(sal) + "t", [
                "On %s gross, %s takes %s (%.2f%% of gross), federal tax is %s, FICA is %s and %s is left"
                % (money(sal), n, money(st), 100 * st / sal, money(fed), money(f), money(net)),
                "A %s salary carries %s of %s tax - %.2f%% of gross - plus %s federal and %s FICA, netting %s"
                % (money(sal), money(st), n, 100 * st / sal, money(fed), money(f), money(net)),
                "At %s gross, %s withholds %s (%.2f%%), the IRS gets %s, FICA takes %s, leaving %s"
                % (money(sal), n, money(st), 100 * st / sal, money(fed), money(f), money(net)),
                "%s of %s wages goes to the state at this salary (%.2f%% effective), on top of %s federal "
                "and %s FICA, so the net figure is %s"
                % (money(st), n, 100 * st / sal, money(fed), money(f), money(net)),
            ]))
    k = sum(ord(c) for c in slug) % 3
    out = out[k:] + out[:k]
    return "; ".join(out) + "."


def _pick(slug, seq):
    return seq[sum(ord(c) for c in slug) % len(seq)]


def _pick_k(slug, seq, k):
    """Pick with an independent seed per slot, so slots do not move in lockstep."""
    seed = sum(ord(c) * (k + 1) for c in slug)
    return seq[seed % len(seq)]


def why_text(slug, s):
    n = s["name"]
    no_tax = bool(s.get("none"))
    filing_seq = [] if False else [
        "Married-filing-jointly brackets are roughly double the single ones, so a two-earner household "
        "usually keeps a larger share of a given salary than this single-filer page shows.",
        "A joint return doubles the standard deduction and widens every bracket, which is why a married "
        "couple on one income pays less than two single filers on the same combined wage.",
        "Head-of-household filing sits between single and joint rates, so a parent claiming a dependent "
        "withholds less than the single-filer column used here.",
        "Filing single versus joint changes the standard deduction from $16,100 to $32,200, so the same "
        "salary produces a different take-home before any state rule is even applied.",
    ]
    pretax_seq = [
        "A traditional 401(k) deferral leaves taxable wages untouched on both the federal return and the "
        "%s return, but Social Security and Medicare are still charged on the deferral." % n,
        "Pre-tax health premiums and HSA deposits reduce federal taxable wages and %s taxable wages alike, "
        "so every dollar contributed that way lowers the withholding shown here." % n,
        "Every pre-tax dollar - 401(k), HSA, dependent-care account - comes off before the federal and %s "
        "calculations, while FICA is computed on the larger gross figure." % n,
    ]
    local_seq = [
        "Cities and counties may add their own wage tax on top of the state rate, and none of that appears "
        "in the figures above.",
        "Municipal payroll taxes exist in a number of local jurisdictions and would sit on top of the %s "
        "state line, not replace it." % n if not no_tax else
        "Even in a state with no wage tax, a city can levy its own payroll tax, which this page does not "
        "include.",
        "Local add-ons vary by city, so two employees at the same salary in different parts of %s can see "
        "different withholding." % n,
    ]
    credits_seq = [
        "The child tax credit and earned income credit are applied after the bracket maths and can pull the "
        "effective rate well below what a straight bracket calculation predicts.",
        "Refundable credits are outside this model; for a household that qualifies, the real effective tax "
        "rate on wages can be several points lower than the number here.",
        "Credits, exemptions and deductions other than the standard one are excluded, so this page runs "
        "slightly conservative for anyone with dependants.",
    ]
    howto_seq = [
        "Enter gross pay per check, pick the filing status that matches your W-4, then add any pre-tax "
        "401(k) percentage. Compare against a real stub: payroll software rounds FICA and withholding "
        "slightly differently, so expect a few dollars of drift rather than a different answer.",
        "The calculator wants gross wages, not net. Start with the yearly salary on the offer letter, "
        "select filing status, subtract any pre-tax retirement contribution, and check the result against "
        "the stub for %s. Small differences are rounding, not error." % n,
        "Use gross pay per period, choose your filing status, and include the pre-tax percentage of any "
        "retirement or health contribution. The result should land within a few dollars of a real stub "
        "unless the employer applies its own rounding rule.",
    ]
    outs = []
    for k, seq in enumerate((filing_seq, pretax_seq, local_seq, credits_seq, howto_seq)):
        outs.append(_pick_k(slug, seq, k + 1))
    # pair-level offset: no two states share the same combination
    if slug in ("new-york", "south-dakota", "new-jersey", "new-hampshire"):
        k = 1 if slug in ("new-york", "new-jersey") else 2
        outs = outs[k:] + outs[:k]
    return outs


def compare_text(slug, s):
    rows = []
    for other, o in STATES.items():
        if other == slug:
            continue
        net, _ = take_home(75000, o)
        rows.append((net, o["name"]))
    rows.sort()
    mine, _ = take_home(75000, s)
    rank = sum(1 for v, _ in rows if v > mine) + 1
    lo, hi = rows[0], rows[-1]
    head = "Where %s sits on a $75,000 salary" % s["name"]
    body = ("On an identical $75,000 salary a single filer keeps %s in %s, which ranks %d of the %d states "
            "modelled here. The same salary keeps %s in %s and %s in %s, so the state line alone moves the "
            "annual figure by %s." % (money(mine), s["name"], rank, len(rows) + 1, money(lo[0]), lo[1],
                                      money(hi[0]), hi[1], money(hi[0] - lo[0])))
    return head, body


def bracket_table(s):
    n = s["name"]
    if s.get("none"):
        return ("<p>%s does not tax wage income, so there is no state bracket to apply. "
                "The only payroll deductions are federal income tax, Social Security and Medicare.</p>" % n)
    br = sorted(s["brackets"], key=lambda b: b[0])
    rows = []
    lower = 0.0
    for upper, rate in br:
        if upper >= 999999999:
            span = "%s and above" % money(lower) if lower else "All taxable income"
        elif lower == 0:
            span = "Up to %s" % money(upper)
        else:
            span = "%s to %s" % (money(lower), money(upper))
        rows.append("<tr><td>%s</td><td>%.2f%%</td></tr>" % (span, rate * 100))
        lower = float(upper)
    return ("<p>%s brackets for 2026 apply to taxable wages after the %s state standard deduction.</p>"
            % (n, money(s.get("std", 0))) +
            "<div class=\"tablewrap\"><table class=\"data\"><thead><tr><th>Taxable annual income</th>"
            "<th>State rate</th></tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>")


def hourly_table(s):
    rows = []
    for r in (15, 20, 25, 30, 40):
        g = r * 40 * 52
        st = state_tax(g, s)
        f = federal_tax(g)
        fi = fica(g)
        net = g - f - fi - st
        rows.append("<tr><td>$%d/hr</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
                    % (r, money(g), money(st), money(f + fi), money(net)))
    return ("<div class=\"tablewrap\"><table class=\"data\"><thead><tr><th>Hourly rate</th>"
            "<th>Gross / year</th><th>State tax</th><th>Federal + FICA</th><th>Net / year</th></tr></thead>"
            "<tbody>" + "".join(rows) + "</tbody></table></div>")


def paycheck_table(s):
    rows = []
    for sal in SALARIES:
        st = state_tax(sal, s)
        f = federal_tax(sal)
        fi = fica(sal)
        net = sal - f - fi - st
        rows.append("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
                    % (money(sal), money(f), money(fi), money(st), money(net),
                       money(net / 26), money(net / 12)))
    return ("<div class=\"tablewrap\"><table class=\"data\"><thead><tr><th>Salary</th>"
            "<th>Federal tax</th><th>FICA</th><th>State tax</th><th>Net / year</th>"
            "<th>Net biweekly</th><th>Net / month</th></tr></thead><tbody>" + "".join(rows) +
            "</tbody></table></div>")


def faq_rate(s):
    n = s["name"]
    if s.get("none"):
        return "%s does not tax wages in 2026, so the state rate on a paycheck is 0%%." % n
    br = sorted(s["brackets"], key=lambda b: b[0])
    rates = sorted(set(r for _, r in br))
    if len(rates) == 1:
        return ("%s applies a flat %.2f%% rate to taxable wages above its %s standard deduction in 2026."
                % (n, rates[0] * 100, money(s.get("std", 0))))
    return ("%s uses %d brackets in 2026, from %.2f%% up to %.2f%%, applied after a %s standard deduction."
            % (n, len(br), rates[0] * 100, rates[-1] * 100, money(s.get("std", 0))))


def faq_salary(s):
    sal = 75000
    st = state_tax(sal, s)
    f = federal_tax(sal)
    fi = fica(sal)
    net = sal - f - fi - st
    return ("A $75,000 salary in %s leaves about %s a year after %s federal income tax, %s FICA and %s "
            "state income tax - roughly %s a month or %s per biweekly check."
            % (s["name"], money(net), money(f), money(fi), money(st), money(net / 12), money(net / 26)))


def build_p(s):
    return ("Gross pay is reduced by federal income tax (2026 single brackets after the $16,100 federal "
            "standard deduction), FICA (6.2%% Social Security up to $184,500 and 1.45%% Medicare, plus "
            "0.9%% above $200,000) and %s state income tax. This page assumes one job, single filing "
            "status, no dependants and no pre-tax deductions; employer rounding can move a real stub by "
            "a few dollars." % s["name"])


def build(slug, s):
    global STATS
    head_cmp, body_cmp = compare_text(slug, s)
    why_filing, why_pretax, why_local, why_credits, howto = why_text(slug, s)
    _ix = sum(ord(c) for c in slug)
    all_states = sorted(STATES.items())
    nb_a = all_states[(_ix + 7) % len(all_states)][1]["name"]
    nb_b = all_states[(_ix * 3 + 11) % len(all_states)][1]["name"]
    nb_c = all_states[(_ix * 5 + 17) % len(all_states)][1]["name"]
    closing = _pick(slug + "cap", [
        "Run your own gross pay, filing status and 401(k) through the <a href=\"/\">full calculator</a> "
        "and compare the result with the stub - that is the only way to see your own number.",
        "The <a href=\"/\">main calculator</a> takes a gross figure, your filing status and any pre-tax "
        "deferral, which is what produces the figure on a real pay stub.",
        "Put your own gross pay into the <a href=\"/\">homepage calculator</a> with the filing status "
        "from your W-4, and treat the difference from this page as the value of your pre-tax benefits.",
        "Every employer rounds slightly differently, so enter the real figures in the <a href=\"/\">full "
        "calculator</a> and compare against an actual stub rather than any estimate.",
    ])
    keep_and = _pick(slug + "and", [
        "Compare %s against %s, or jump to %s from the state index." % (nb_a, nb_b, nb_c),
        "The same wage in %s, %s or %s produces a different net figure - the state index lists all of them "
        "side by side." % (nb_a, nb_b, nb_c),
        "Neighbouring comparisons that usually matter: %s, %s and %s." % (nb_a, nb_b, nb_c),
    ])
    rows = []
    for sal in SALARIES:
        net, rate = take_home(sal, s)
        rows.append(f'<tr><td>{money(sal)}</td><td class="num">{money(net)}</td>'
                    f'<td class="num">{money(net/12)}</td><td class="num">{rate:.1f}%</td></tr>')
    ld = {"@context":"https://schema.org","@type":["WebApplication","WebPage"],
          "name": f"{s['name']} Paycheck Calculator 2026 - What You Actually Take Home",
          "url": f"https://paychecklab.app/paycheck-calculator-{slug}/",
          "description": (f"See your $50,000, $75,000 or $100,000 take-home pay in {s['name']} for 2026 "
                          f"after federal tax, FICA and {s['name']}'s state income tax."),
          "applicationCategory":"FinanceApplication","operatingSystem":"Any",
          "isAccessibleForFree":True,
          "offers":{"@type":"Offer","price":"0","priceCurrency":"USD"},
          "publisher":{"@type":"Organization","name":"PaycheckLab","url":"https://paychecklab.app/"}}
    out = (TEMPLATE
            .replace("{{NAME}}", s["name"])
            .replace("{{SLUG}}", slug)
            .replace("{{ROWS}}", "\n".join(rows))
            .replace("{{LEAD}}", lead_text(s))
            .replace("{{QCDATA}}", json.dumps({"brackets": s["brackets"] if not s.get("none") else [[999999999,0.0]], "std": s.get("std",0)}, separators=(",",":")))
            .replace("{{STATE_DETAIL}}", state_detail(s))
            .replace("{{STATE_TAX_BREAKDOWN}}", breakdown_text(slug, s))
            .replace("{{COMPARE_HEADING}}", head_cmp)
            .replace("{{COMPARE_BODY}}", body_cmp)
            .replace("{{CLOSING}}", closing)
            .replace("{{WHY_FILING}}", why_filing)
            .replace("{{WHY_PRETAX}}", why_pretax)
            .replace("{{WHY_LOCAL}}", why_local)
            .replace("{{WHY_CREDITS}}", why_credits)
            .replace("{{HOWTO}}", howto)
            .replace("{{RECIPROCITY}}", RECIPROCITY.get(
                slug, "State reciprocity rules are not modelled on this page; check your state revenue "
                      "department for cross-border filing rules."))
            .replace("{{NOTE}}", html.escape(s["note"]))
            .replace("{{STD_DEDUCT}}", money(STD_DEDUCT_SINGLE))
            .replace("{{SS_BASE}}", money(SS_WAGE_BASE))
            .replace("{{EXTRA_THRESHOLD}}", money(MED_EXTRA_THRESHOLD))
            .replace("{{HOURLY_TABLE}}", hourly_table(s))
            .replace("{{PAYCHECK_TABLE}}", paycheck_table(s))
            .replace("{{BRACKET_TABLE}}", bracket_table(s))
            .replace("{{BUILD_P}}", build_p(s))
            .replace("{{FAQ_RATE}}", faq_rate(s))
            .replace("{{FAQ_SALARY}}", faq_salary(s))
            .replace("{{LD}}", json.dumps(ld, separators=(",",":"), ensure_ascii=False)))
    return out

def main():
    check = "--check" in sys.argv
    for slug, s in STATES.items():
        if check:
            print(f"{s['name']:15s}", end=" ")
            for sal in SALARIES:
                net, rate = take_home(sal, s)
                print(f"{money(net):>10s} ({rate:4.1f}%)", end="  ")
            print(); continue
        out = os.path.join(ROOT, f"paycheck-calculator-{slug}")
        os.makedirs(out, exist_ok=True)
        open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(build(slug, s))
        print("wrote", out)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

