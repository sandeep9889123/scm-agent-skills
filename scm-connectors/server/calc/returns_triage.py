#!/usr/bin/env python3
"""Returns triage: disposition by rule, recovery value, return-reason analysis.

Part of scm-agent-skills (MIT). Standard library only.

Input CSV columns:
  rma, sku, reason, condition (new|opened|defective|damaged), days_since_purchase, unit_cost, resale_value,
  vendor_rtv_eligible (yes|no)

Disposition rules (rates are ASSUMPTIONS; replace them with your recovery history):
  RESTOCK      condition new and days_since_purchase <= restock_window_days; recovery = resale_value
  OPEN_BOX     condition opened; recovery = resale_value * open_box_rate - unit_cost * refurb_cost_rate
  RTV          condition defective and vendor_rtv_eligible; recovery = unit_cost (vendor credit)
  LIQUIDATE    defective without RTV, damaged, or new outside the window; recovery = resale_value * liquidation_rate
  SCRAP        when the liquidation recovery is below scrap_floor
Fraud or policy-abuse signals are NOT detected here; route suspicious patterns to loss prevention.

Usage:
  python returns_triage.py --demo
  python returns_triage.py --input returns.csv --restock-window-days 30 --json
"""
import argparse
import csv
import io
import json
from collections import Counter

DEMO_CSV = """rma,sku,reason,condition,days_since_purchase,unit_cost,resale_value,vendor_rtv_eligible
RMA-1,SKU-A,changed mind,new,12,40,79,no
RMA-2,SKU-A,wrong size,opened,20,40,79,no
RMA-3,SKU-B,defective,defective,45,120,229,yes
RMA-4,SKU-B,defective,defective,200,120,229,no
RMA-5,SKU-C,damaged in transit,damaged,5,8,15,no
RMA-6,SKU-D,changed mind,new,60,55,99,no
RMA-7,SKU-A,wrong size,opened,9,40,79,no
RMA-8,SKU-E,damaged in transit,damaged,3,200,349,no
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


def analyze(rows, restock_window_days=30, open_box_rate=0.70, refurb_cost_rate=0.10, liquidation_rate=0.20, scrap_floor=5.0):
    out = []
    for r in rows:
        cond = (r.get("condition") or "").strip().lower()
        days, cost, resale = num(r["days_since_purchase"]), num(r["unit_cost"]), num(r["resale_value"])
        rtv = (r.get("vendor_rtv_eligible") or "").strip().lower() == "yes"
        if cond == "new" and days <= restock_window_days:
            disp, rec = "RESTOCK", resale
        elif cond == "opened":
            disp, rec = "OPEN_BOX", resale * open_box_rate - cost * refurb_cost_rate
        elif cond == "defective" and rtv:
            disp, rec = "RTV", cost
        else:
            disp, rec = "LIQUIDATE", resale * liquidation_rate
            if rec < scrap_floor:
                disp, rec = "SCRAP", 0.0
        out.append({"rma": r["rma"], "sku": r["sku"], "reason": r["reason"].strip(), "condition": cond, "disposition": disp,
                    "recovery_value": round(rec, 2), "recovery_pct_of_cost": round(rec / cost * 100, 1) if cost else None})
    reasons = Counter(o["reason"] for o in out)
    disp = Counter(o["disposition"] for o in out)
    by_sku = Counter(o["sku"] for o in out)
    total_cost = sum(num(r["unit_cost"]) for r in rows) or 1
    total_rec = sum(o["recovery_value"] for o in out)
    return {
        "skill": "returns-disposition",
        "label": "FACT: rule outcomes on supplied returns. ASSUMPTION: recovery rates (open box, refurb, liquidation, scrap floor)",
        "parameters": {"restock_window_days": restock_window_days, "open_box_rate": open_box_rate, "refurb_cost_rate": refurb_cost_rate,
                       "liquidation_rate": liquidation_rate, "scrap_floor": scrap_floor},
        "summary": {"returns": len(out), "dispositions": dict(disp), "recovery_value": round(total_rec, 2),
                    "recovery_pct_of_cost": round(total_rec / total_cost * 100, 1),
                    "top_reasons": reasons.most_common(3), "repeat_skus": [s for s, c in by_sku.items() if c > 1]},
        "returns": out,
        "note": "Draft dispositions. Refunds, vendor RTV claims, scrapping stock and write-offs need returns supervisor or finance approval.",
    }


def to_markdown(res):
    s = res["summary"]
    out = ["# Returns triage", f"Label: {res['label']}", "",
           f"Returns {s['returns']} | {s['dispositions']} | Recovery {s['recovery_value']} ({s['recovery_pct_of_cost']}% of cost) | "
           f"Top reasons {s['top_reasons']} | Repeat SKUs {', '.join(s['repeat_skus']) or 'none'}", "",
           "| RMA | SKU | Reason | Condition | Disposition | Recovery | % of cost |", "|---|---|---|---|---|---|---|"]
    for o in res["returns"]:
        out.append(f"| {o['rma']} | {o['sku']} | {o['reason']} | {o['condition']} | {o['disposition']} | {o['recovery_value']} | {o['recovery_pct_of_cost']} |")
    out += ["", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--restock-window-days", type=int, default=30)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.input and not a.demo:
        ap.error("use --input FILE or --demo")
    rows = load_rows(a.input) if a.input else load_rows(text=DEMO_CSV)
    res = analyze(rows, a.restock_window_days)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
