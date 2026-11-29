#!/usr/bin/env python3
"""Supplier scorecard: on-time, in-full, OTIF, quality PPM, price variance, weighted score.

Part of scm-agent-skills (MIT). Standard library only.

Input CSV columns:
  supplier, po_line, promised_date, delivered_date, qty_ordered, qty_received, qty_rejected, po_price, invoice_price

Definitions:
  on_time   delivered_date <= promised_date + grace_days
  in_full   qty_received >= qty_ordered * (1 - qty_tolerance)
  OTIF %    share of lines both on time and in full
  PPM       qty_rejected / qty_received * 1,000,000
  Price var % = sum((invoice_price - po_price) * qty_received) / sum(po_price * qty_received) * 100
Score (0-100) uses weights that are ASSUMPTIONS and should be agreed with the business:
  otif 50, quality 30 (100 - PPM/100, floor 0), price 20 (100 - |price var %| * 10, floor 0)

Usage:
  python supplier_scorecard.py --demo
  python supplier_scorecard.py --input deliveries.csv --grace-days 1 --json
"""
import argparse
import csv
import io
import json
from collections import defaultdict
from datetime import date

DEMO_CSV = """supplier,po_line,promised_date,delivered_date,qty_ordered,qty_received,qty_rejected,po_price,invoice_price
Alpha Components,PO1-1,2026-09-01,2026-09-01,500,500,0,10.00,10.00
Alpha Components,PO1-2,2026-09-15,2026-09-16,500,500,2,10.00,10.00
Alpha Components,PO1-3,2026-10-01,2026-10-01,500,495,0,10.00,10.00
Alpha Components,PO1-4,2026-10-15,2026-10-15,500,500,0,10.00,10.20
Beta Castings,PO2-1,2026-09-05,2026-09-12,200,200,6,55.00,55.00
Beta Castings,PO2-2,2026-09-20,2026-09-22,200,180,4,55.00,56.10
Beta Castings,PO2-3,2026-10-05,2026-10-05,200,200,10,55.00,56.10
Gamma Plastics,PO3-1,2026-09-03,2026-09-03,1000,1000,0,2.50,2.50
Gamma Plastics,PO3-2,2026-09-17,2026-09-17,1000,1000,1,2.50,2.50
Gamma Plastics,PO3-3,2026-10-01,2026-10-02,1000,1000,0,2.50,2.45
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


def analyze(rows, grace_days=0, qty_tolerance=0.0, weights=(50, 30, 20), tier_cutoffs=(90, 75)):
    agg = defaultdict(lambda: {"lines": 0, "on_time": 0, "in_full": 0, "otif": 0, "received": 0.0,
                               "rejected": 0.0, "po_value": 0.0, "price_delta": 0.0})
    for r in rows:
        a = agg[r["supplier"].strip()]
        promised = date.fromisoformat(r["promised_date"].strip())
        delivered = date.fromisoformat(r["delivered_date"].strip())
        ordered, received = num(r["qty_ordered"]), num(r["qty_received"])
        on_time = (delivered - promised).days <= grace_days
        in_full = received >= ordered * (1 - qty_tolerance)
        a["lines"] += 1
        a["on_time"] += on_time
        a["in_full"] += in_full
        a["otif"] += on_time and in_full
        a["received"] += received
        a["rejected"] += num(r["qty_rejected"])
        a["po_value"] += num(r["po_price"]) * received
        a["price_delta"] += (num(r["invoice_price"]) - num(r["po_price"])) * received
    w_otif, w_q, w_p = weights
    out = []
    for s, a in sorted(agg.items()):
        otif = a["otif"] / a["lines"] * 100
        ppm = a["rejected"] / a["received"] * 1_000_000 if a["received"] else 0
        pv = a["price_delta"] / a["po_value"] * 100 if a["po_value"] else 0
        q_score = max(0.0, 100 - ppm / 100)
        p_score = max(0.0, 100 - abs(pv) * 10)
        total = (w_otif * otif + w_q * q_score + w_p * p_score) / sum(weights)
        tier = "A" if total >= tier_cutoffs[0] else ("B" if total >= tier_cutoffs[1] else "C")
        out.append({"supplier": s, "lines": a["lines"],
                    "on_time_pct": round(a["on_time"] / a["lines"] * 100, 1),
                    "in_full_pct": round(a["in_full"] / a["lines"] * 100, 1),
                    "otif_pct": round(otif, 1), "ppm": round(ppm, 0), "price_variance_pct": round(pv, 2),
                    "score": round(total, 1), "tier": tier})
    out.sort(key=lambda x: -x["score"])
    return {
        "skill": "supplier-performance-scorecard",
        "label": "FACT: metrics from delivery lines. ASSUMPTION: score weights and tier cut-offs",
        "parameters": {"grace_days": grace_days, "qty_tolerance": qty_tolerance, "weights_otif_quality_price": weights,
                       "tier_cutoffs_A_B": tier_cutoffs},
        "suppliers": out,
        "note": "Draft scorecard for the business review. Sharing scores with suppliers, changing allocation or issuing corrective action requests needs category manager approval.",
    }


def to_markdown(res):
    out = ["# Supplier scorecard", f"Label: {res['label']}", "",
           "| Supplier | Lines | On-time % | In-full % | OTIF % | PPM | Price var % | Score | Tier |",
           "|---|---|---|---|---|---|---|---|---|"]
    for s in res["suppliers"]:
        out.append(f"| {s['supplier']} | {s['lines']} | {s['on_time_pct']} | {s['in_full_pct']} | {s['otif_pct']} | {s['ppm']:.0f} | "
                   f"{s['price_variance_pct']} | {s['score']} | {s['tier']} |")
    out += ["", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--grace-days", type=int, default=0)
    ap.add_argument("--qty-tolerance", type=float, default=0.0)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.input and not a.demo:
        ap.error("use --input FILE or --demo")
    rows = load_rows(a.input) if a.input else load_rows(text=DEMO_CSV)
    res = analyze(rows, a.grace_days, a.qty_tolerance)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
