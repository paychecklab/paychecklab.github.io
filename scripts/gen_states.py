#!/usr/bin/env python3
"""Generate the 25 missing US state paycheck calculator pages (2026 税务数据见 state_data.json)."""
from __future__ import annotations
import html, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STATES = json.load(open(os.path.join(HERE, "state_data.json"), encoding="utf-8"))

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
    parts = ", ".join(f"{r*100:.2f}% above {money(u)}" for u, r in s["brackets"][:-1])
    top = max(rates) * 100
    return (f"{n} uses a graduated schedule: {parts}, with a top rate of "
            f"<strong>{top:.2f}%</strong> above {money(s['brackets'][-2][0])}, "
            f"after a standard deduction of <strong>{money(s.get('std',0))}</strong>.")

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

def build(slug, s):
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
    return (TEMPLATE
            .replace("{{NAME}}", s["name"])
            .replace("{{SLUG}}", slug)
            .replace("{{ROWS}}", "\n".join(rows))
            .replace("{{LEAD}}", lead_text(s))
            .replace("{{QCDATA}}", json.dumps({"brackets": s["brackets"] if not s.get("none") else [[999999999,0.0]], "std": s.get("std",0)}, separators=(",",":")))
            .replace("{{STATE_DETAIL}}", state_detail(s))
            .replace("{{NOTE}}", html.escape(s["note"]))
            .replace("{{STD_DEDUCT}}", money(STD_DEDUCT_SINGLE))
            .replace("{{SS_BASE}}", money(SS_WAGE_BASE))
            .replace("{{EXTRA_THRESHOLD}}", money(MED_EXTRA_THRESHOLD))
            .replace("{{LD}}", json.dumps(ld, separators=(",",":"), ensure_ascii=False)))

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

