#!/usr/bin/env python3
"""Supplier risk register: composite risk score, spend exposure, single-source and concentration (HHI).

Part of scm-agent-skills (MIT). Standard library only.

Input CSV columns:
  supplier, category, annual_spend, single_source (yes|no), country_risk (1-5), financial_risk (1-5),
  otif_pct, cyber_risk (1-5), esg_issue (yes|no), alt_suppliers_qualified (integer)
Ratings 1 = low risk, 5 = high risk. Where a rating comes from a third-party index, cite it; where it
is an analyst judgment, label it ASSUMPTION.

Scoring (weights are an ASSUMPTION; agree them with the risk owner):
  delivery rating from OTIF: >=95 ->1, >=90 ->2, >=85 ->3, >=80 ->4, else 5
  esg rating: 5 if esg_issue else 1
  dependency rating: single source with 0 qualified alternatives ->5, single source ->4, 1 alternative ->3, else 1
  score = sum(w * (rating - 1) / 4) / sum(w) * 100   weights country 20, financial 25, delivery 20, cyber 15, esg 10, dependency 10
  tier  = HIGH >= 60, MEDIUM >= 35, else LOW
  exposure = annual_spend * score / 100 (a ranking aid, not a loss forecast)
  HHI per category = sum(share_pct^2); above 2,500 is commonly read as highly concentrated

Usage:
  python supplier_risk.py --demo
  python supplier_risk.py --input suppliers.csv --json
"""
import argparse
import csv
import io
import json
from collections import defaultdict

DEMO_CSV = """supplier,category,annual_spend,single_source,country_risk,financial_risk,otif_pct,cyber_risk,esg_issue,alt_suppliers_qualified
Acme Steel,Raw materials,1800000,no,2,2,96,2,no,2
Nordic Metals,Raw materials,450000,no,1,2,93,1,no,2
Delta Resins,Raw materials,1200000,yes,3,4,84,3,no,0
ChipCore,Electronics,2600000,yes,4,3,88,4,no,1
BoxCo,Packaging,300000,no,1,3,97,1,no,3
PackRight,Packaging,280000,no,2,2,91,2,yes,3
CloudNine,Software,500000,yes,1,2,99,5,no,1
"""
WEIGHTS = {"country": 20, "financial": 25, "delivery": 20, "cyber": 15, "esg": 10, "dependency": 10}


def load_rows(path=None, text=None):
    handle = open(path, newline="", encoding="utf-8-sig") if path else io.StringIO(text)
    with handle:
        return list(csv.DictReader(handle))


def num(value, default=0.0):
    try:
        return float(str(value).replace(",", "").strip())
    except (TypeError, ValueError):
        return default


def yes(v):
    return str(v).strip().lower() in ("yes", "y", "true", "1")


def delivery_rating(otif):
    for cut, rating in ((95, 1), (90, 2), (85, 3), (80, 4)):
        if otif >= cut:
            return rating
    return 5


def analyze(rows, weights=None):
    w = weights or WEIGHTS
    out, cat_spend = [], defaultdict(dict)
    for r in rows:
        alt = int(num(r.get("alt_suppliers_qualified")))
        single = yes(r.get("single_source"))
        ratings = {
            "country": num(r["country_risk"], 3), "financial": num(r["financial_risk"], 3),
            "delivery": delivery_rating(num(r["otif_pct"])), "cyber": num(r["cyber_risk"], 3),
            "esg": 5 if yes(r.get("esg_issue")) else 1,
            "dependency": 5 if (single and alt == 0) else (4 if single else (3 if alt == 1 else 1)),
        }
        score = sum(w[k] * (ratings[k] - 1) / 4 for k in w) / sum(w.values()) * 100
        spend = num(r["annual_spend"])
        drivers = sorted(ratings, key=lambda k: -w[k] * (ratings[k] - 1))[:2]
        out.append({"supplier": r["supplier"].strip(), "category": r["category"].strip(), "annual_spend": spend,
                    "ratings": ratings, "score": round(score, 1),
                    "tier": "HIGH" if score >= 60 else ("MEDIUM" if score >= 35 else "LOW"),
                    "exposure_index": round(spend * score / 100, 0), "top_drivers": drivers, "single_source": single})
        cat_spend[r["category"].strip()][r["supplier"].strip()] = spend
    hhi = {}
    for cat, sup in cat_spend.items():
        tot = sum(sup.values()) or 1
        hhi[cat] = round(sum((v / tot * 100) ** 2 for v in sup.values()), 0)
    out.sort(key=lambda x: -x["exposure_index"])
    return {
        "skill": "supplier-risk-monitoring",
        "label": "FACT: arithmetic on supplied ratings and spend. ASSUMPTION: weights, tier cut-offs and any analyst-judged ratings",
        "weights": w,
        "summary": {"suppliers": len(out), "high": [o["supplier"] for o in out if o["tier"] == "HIGH"],
                    "single_source_spend": sum(o["annual_spend"] for o in out if o["single_source"]),
                    "category_hhi": hhi, "highly_concentrated_categories": [c for c, v in hhi.items() if v > 2500]},
        "suppliers": out,
        "note": "Draft risk register. Mitigation spend, dual sourcing, safety stock changes and supplier communication need category manager and risk owner approval.",
    }


def to_markdown(res):
    s = res["summary"]
    out = ["# Supplier risk register", f"Label: {res['label']}", "",
           f"Suppliers {s['suppliers']} | High risk {', '.join(s['high']) or 'none'} | Single-source spend {s['single_source_spend']:.0f} | "
           f"Highly concentrated categories {', '.join(s['highly_concentrated_categories']) or 'none'}", "",
           "| Supplier | Category | Spend | Score | Tier | Exposure index | Top drivers |", "|---|---|---|---|---|---|---|"]
    for o in res["suppliers"]:
        out.append(f"| {o['supplier']} | {o['category']} | {o['annual_spend']:.0f} | {o['score']} | {o['tier']} | {o['exposure_index']:.0f} | {', '.join(o['top_drivers'])} |")
    out += ["", f"Category HHI: {s['category_hhi']}", "", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.input and not a.demo:
        ap.error("use --input FILE or --demo")
    rows = load_rows(a.input) if a.input else load_rows(text=DEMO_CSV)
    res = analyze(rows)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
