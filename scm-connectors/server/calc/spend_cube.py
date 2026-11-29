#!/usr/bin/env python3
"""Spend cube: classify spend, Pareto, fragmentation, tail spend, off-PO, savings ranges.

Part of scm-agent-skills (MIT). Standard library only.

Input CSV columns: supplier, description, amount
Optional: business_unit, po_number (blank = off-PO), category (pre-classified; overrides rules)

Outputs:
  FACT      totals, category shares, supplier counts, Pareto, off-PO share, unclassified share
  INFERENCE category assigned by keyword rule (shown per line with the rule that fired)
  ESTIMATE  savings ranges. The lever rates below are ASSUMPTIONS, replace them with your own
            benchmarks before any number leaves the analyst's desk.

Usage:
  python spend_cube.py --demo
  python spend_cube.py --input ap_lines.csv --json
"""
import argparse
import csv
import io
import json
from collections import defaultdict

RULES = {
    "IT hardware and software": ["laptop", "server", "license", "software", "saas", "monitor", "cloud"],
    "MRO": ["bearing", "lubricant", "valve", "tool", "spare", "maintenance", "pump"],
    "Logistics": ["freight", "shipping", "courier", "warehouse", "trucking", "drayage"],
    "Packaging": ["carton", "pallet", "film", "label", "packaging", "corrugated"],
    "Professional services": ["consulting", "audit", "legal", "advisory", "training"],
    "Facilities": ["cleaning", "security", "janitorial", "utilities", "rent"],
    "Raw materials": ["steel", "resin", "aluminum", "copper", "chemical", "polymer"],
    "Marketing": ["advertising", "print", "media", "event", "promo"],
    "Travel": ["hotel", "airfare", "travel", "taxi"],
}

# Lever assumptions (low, high) as share of the base they apply to. ASSUMPTION: replace with your benchmarks.
LEVERS = {
    "consolidation": (0.03, 0.08),   # categories with 3+ suppliers
    "tail_rationalization": (0.05, 0.10),  # spend with tail suppliers
    "compliance_off_po": (0.02, 0.05),     # off-PO spend moved to contract
}

DEMO_CSV = """supplier,description,amount,business_unit,po_number
Acme Steel,Hot rolled steel coil,182000,Plant 1,PO-1001
Acme Steel,Steel plate,96000,Plant 2,PO-1002
Nordic Metals,Steel bar stock,64000,Plant 1,PO-1003
Delta Resins,PP resin pellets,121000,Plant 1,PO-1004
Polychem,Polymer additive,38000,Plant 2,
FastFreight,Inbound freight,54000,Plant 1,PO-1005
QuickShip,Courier and parcel shipping,12500,HQ,
RoadLink,Trucking LTL,22000,Plant 2,PO-1006
BoxCo,Corrugated cartons,47000,Plant 1,PO-1007
PackRight,Stretch film and pallet wrap,15500,Plant 2,
LabelHub,Product labels,6400,Plant 2,
TechSource,Laptop refresh,41000,HQ,PO-1008
CloudNine,SaaS subscription license,28000,HQ,
BearingWorld,Bearing and spare parts,9800,Plant 1,
ValveDirect,Valve maintenance kit,7200,Plant 2,
ToolMart,Hand tool purchase,3100,Plant 1,
Smith Advisory,Consulting engagement,60000,HQ,PO-1009
CleanPro,Janitorial cleaning services,18000,Plant 1,PO-1010
Event Masters,Trade show event,14500,HQ,
Grand Hotel,Hotel stay sales team,4200,HQ,
Misc Vendor 1,Miscellaneous items,1900,Plant 1,
Misc Vendor 2,General supplies,1200,Plant 2,
"""


def load_rows(path=None, text=None):
    handle = open(path, newline="", encoding="utf-8-sig") if path else io.StringIO(text)
    with handle:
        return list(csv.DictReader(handle))


def num(value, default=0.0):
    try:
        return float(str(value).replace(",", "").strip())
    except (TypeError, ValueError):
        return default


def classify(description):
    text = (description or "").lower()
    for category, words in RULES.items():
        for w in words:
            if w in text:
                return category, w
    return "Unclassified", None


def analyze(rows, pareto_share=0.80):
    lines = []
    for r in rows:
        given = (r.get("category") or "").strip()
        cat, rule = (given, "provided") if given else classify(r.get("description"))
        lines.append({
            "supplier": r["supplier"].strip(),
            "description": r.get("description", ""),
            "amount": num(r["amount"]),
            "category": cat,
            "rule": rule,
            "off_po": not (r.get("po_number") or "").strip(),
        })
    total = sum(l["amount"] for l in lines) or 1.0
    by_supplier = defaultdict(float)
    for l in lines:
        by_supplier[l["supplier"]] += l["amount"]
    ranked = sorted(by_supplier.items(), key=lambda kv: -kv[1])
    cum, head = 0.0, []
    for s, amt in ranked:
        if cum / total < pareto_share:
            head.append(s)
        cum += amt
    tail = [s for s, _ in ranked if s not in head]
    tail_spend = sum(by_supplier[s] for s in tail)
    off_po = sum(l["amount"] for l in lines if l["off_po"])
    cats = defaultdict(lambda: {"amount": 0.0, "suppliers": defaultdict(float)})
    for l in lines:
        cats[l["category"]]["amount"] += l["amount"]
        cats[l["category"]]["suppliers"][l["supplier"]] += l["amount"]
    categories = []
    cons_low = cons_high = 0.0
    for c, v in sorted(cats.items(), key=lambda kv: -kv[1]["amount"]):
        n = len(v["suppliers"])
        top = max(v["suppliers"].values())
        lever = None
        if n >= 3 and c != "Unclassified":
            lo, hi = LEVERS["consolidation"]
            lever = {"lever": "consolidation", "low": round(v["amount"] * lo, 0), "high": round(v["amount"] * hi, 0)}
            cons_low += lever["low"]
            cons_high += lever["high"]
        categories.append({
            "category": c,
            "amount": round(v["amount"], 2),
            "share_pct": round(v["amount"] / total * 100, 1),
            "supplier_count": n,
            "top_supplier_share_pct": round(top / v["amount"] * 100, 1),
            "savings_estimate": lever,
        })
    t_lo, t_hi = LEVERS["tail_rationalization"]
    c_lo, c_hi = LEVERS["compliance_off_po"]
    savings = {
        "consolidation": [cons_low, cons_high],
        "tail_rationalization": [round(tail_spend * t_lo), round(tail_spend * t_hi)],
        "compliance_off_po": [round(off_po * c_lo), round(off_po * c_hi)],
    }
    savings["total_range_not_additive_check_overlap"] = [sum(v[0] for v in savings.values()), sum(v[1] for v in savings.values())]
    unclassified = cats["Unclassified"]["amount"] if "Unclassified" in cats else 0.0
    return {
        "skill": "spend-analysis",
        "label": "FACT: totals and shares from input. INFERENCE: keyword classification. ESTIMATE: savings ranges using ASSUMPTION lever rates",
        "lever_assumptions": LEVERS,
        "summary": {
            "total_spend": round(total, 2),
            "lines": len(lines),
            "suppliers": len(by_supplier),
            "pareto_suppliers": len(head),
            "pareto_share_target_pct": pareto_share * 100,
            "tail_suppliers": len(tail),
            "tail_spend": round(tail_spend, 2),
            "off_po_spend": round(off_po, 2),
            "off_po_pct": round(off_po / total * 100, 1),
            "unclassified_pct": round(unclassified / total * 100, 1),
        },
        "categories": categories,
        "savings_estimate": savings,
        "lines": lines,
        "note": "Draft. Savings figures are hypotheses for category managers to validate; no supplier is contacted or switched without approval.",
    }


def to_markdown(res):
    s = res["summary"]
    out = [
        "# Spend cube",
        f"Label: {res['label']}",
        "",
        f"Total {s['total_spend']} | Suppliers {s['suppliers']} | {s['pareto_suppliers']} suppliers make {s['pareto_share_target_pct']:.0f}% of spend | "
        f"Tail {s['tail_suppliers']} suppliers, {s['tail_spend']} | Off-PO {s['off_po_pct']}% | Unclassified {s['unclassified_pct']}%",
        "",
        "| Category | Spend | Share % | Suppliers | Top supplier % | Consolidation ESTIMATE |",
        "|---|---|---|---|---|---|",
    ]
    for c in res["categories"]:
        est = c["savings_estimate"]
        est_txt = f"{est['low']:.0f} to {est['high']:.0f}" if est else "n/a"
        out.append(f"| {c['category']} | {c['amount']} | {c['share_pct']} | {c['supplier_count']} | {c['top_supplier_share_pct']} | {est_txt} |")
    out += ["", "Savings ranges (ESTIMATE, levers overlap so do not add them blindly):"]
    for k, v in res["savings_estimate"].items():
        out.append(f"- {k}: {v[0]:.0f} to {v[1]:.0f}")
    out += ["", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--pareto-share", type=float, default=0.80)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.input and not a.demo:
        ap.error("use --input FILE or --demo")
    rows = load_rows(a.input) if a.input else load_rows(text=DEMO_CSV)
    res = analyze(rows, a.pareto_share)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
