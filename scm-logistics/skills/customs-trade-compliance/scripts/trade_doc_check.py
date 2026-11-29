#!/usr/bin/env python3
"""Pre-filing check of commercial invoice / customs lines for completeness and obvious errors.

Part of scm-agent-skills (MIT). Standard library only.

Input CSV columns:
  shipment_id, line, hs_code, description, origin_country, destination_country, incoterm,
  declared_value, currency, quantity, uom, party_screened (yes|no)
Optional: duty_rate_pct (from YOUR verified tariff lookup; the script never invents a rate)

Checks:
  HS code is 6 to 10 digits (dots and spaces removed); classification correctness is NOT checked
  Incoterm is one of the 11 Incoterms 2020 rules
  origin and destination look like ISO 3166 alpha-2 codes; currency looks like ISO 4217
  declared value and quantity are positive
  description is specific (not only generic words such as parts, goods, samples, items)
  restricted-party screening recorded as done
Duty estimate = declared_value * duty_rate_pct / 100 when a rate is supplied (ESTIMATE).

Usage:
  python trade_doc_check.py --demo
  python trade_doc_check.py --input lines.csv --json
"""
import argparse
import csv
import io
import json
import re
from collections import defaultdict

INCOTERMS_2020 = {"EXW", "FCA", "CPT", "CIP", "DAP", "DPU", "DDP", "FAS", "FOB", "CFR", "CIF"}
GENERIC = {"parts", "goods", "samples", "items", "materials", "accessories", "spares", "merchandise", "products"}

DEMO_CSV = """shipment_id,line,hs_code,description,origin_country,destination_country,incoterm,declared_value,currency,quantity,uom,party_screened,duty_rate_pct
EXP-01,1,8482.10.50,Ball bearings steel 25mm bore,DE,US,FCA,18400,EUR,4000,pcs,yes,9.0
EXP-01,2,8483.40,Gear reducer assembly,DE,US,FCA,9600,EUR,40,pcs,yes,2.8
EXP-02,1,3926.90,Parts,CN,US,FOB,5200,USD,1300,pcs,no,
EXP-02,2,39269099,Plastic cable clips nylon,CN,US,FOB,0,USD,5000,pcs,no,5.3
EXP-03,1,84713,Laptop computers 14 inch,VN,GB,DDU,42000,USD,60,pcs,yes,
EXP-03,2,8504.40,Laptop power adapters,VN,GB,DAP,1800,US,60,pcs,yes,0
"""


def load_rows(path=None, text=None):
    handle = open(path, newline="", encoding="utf-8-sig") if path else io.StringIO(text)
    with handle:
        return list(csv.DictReader(handle))


def num(value, default=None):
    try:
        s = str(value).replace(",", "").strip()
        return float(s) if s else default
    except (TypeError, ValueError):
        return default


def analyze(rows):
    lines, by_ship = [], defaultdict(list)
    for r in rows:
        issues = []
        hs = re.sub(r"[.\s]", "", r.get("hs_code") or "")
        if not hs.isdigit() or not 6 <= len(hs) <= 10:
            issues.append(f"HS code '{r.get('hs_code')}' is not 6 to 10 digits")
        inc = (r.get("incoterm") or "").strip().upper()
        if inc not in INCOTERMS_2020:
            issues.append(f"incoterm '{inc}' is not an Incoterms 2020 rule")
        for f in ("origin_country", "destination_country"):
            if not re.fullmatch(r"[A-Z]{2}", (r.get(f) or "").strip()):
                issues.append(f"{f.replace('_', ' ')} is not a 2-letter ISO code")
        if not re.fullmatch(r"[A-Z]{3}", (r.get("currency") or "").strip()):
            issues.append(f"currency '{r.get('currency')}' is not a 3-letter ISO code")
        val, qty = num(r.get("declared_value")), num(r.get("quantity"))
        if not val or val <= 0:
            issues.append("declared value missing or zero")
        if not qty or qty <= 0:
            issues.append("quantity missing or zero")
        words = re.findall(r"[a-z]+", (r.get("description") or "").lower())
        if len(words) < 3 or set(words) <= GENERIC:
            issues.append("description too vague for classification")
        if (r.get("party_screened") or "").strip().lower() != "yes":
            issues.append("restricted-party screening not recorded")
        rate = num(r.get("duty_rate_pct"))
        duty = round(val * rate / 100, 2) if (val and rate is not None) else None
        line = {"shipment_id": r["shipment_id"], "line": r["line"], "hs_digits": hs, "incoterm": inc, "issues": issues,
                "duty_estimate": duty, "duty_rate_source": "user supplied" if rate is not None else "missing: look up in tariff schedule"}
        lines.append(line)
        by_ship[r["shipment_id"]].append(line)
    shipments = [{"shipment_id": s, "lines": len(ls), "lines_with_issues": sum(1 for l in ls if l["issues"]),
                  "status": "READY_FOR_BROKER_REVIEW" if all(not l["issues"] for l in ls) else "NEEDS_FIXES"}
                 for s, ls in by_ship.items()]
    return {
        "skill": "customs-trade-compliance",
        "label": "FACT: format and completeness checks. ESTIMATE: duty from user-supplied rates. UNKNOWN: classification correctness, licensing, origin rules",
        "shipments": shipments,
        "lines": lines,
        "note": "Draft pre-filing check. Classification, valuation and filing decisions belong to the licensed customs broker or trade compliance officer; nothing is filed by this skill.",
    }


def to_markdown(res):
    out = ["# Trade document pre-check", f"Label: {res['label']}", "", "| Shipment | Lines | Lines with issues | Status |", "|---|---|---|---|"]
    out += [f"| {s['shipment_id']} | {s['lines']} | {s['lines_with_issues']} | {s['status']} |" for s in res["shipments"]]
    out += ["", "| Shipment | Line | HS digits | Incoterm | Duty ESTIMATE | Issues |", "|---|---|---|---|---|---|"]
    for l in res["lines"]:
        out.append(f"| {l['shipment_id']} | {l['line']} | {l['hs_digits']} | {l['incoterm']} | {l['duty_estimate']} | {'; '.join(l['issues']) or 'none'} |")
    out += ["", res["note"]]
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
